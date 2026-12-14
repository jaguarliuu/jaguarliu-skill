#!/usr/bin/env python3
"""Generate fixed-speaker dialogue turns, then assemble WAV and timed transcript."""
import argparse
import hashlib
import json
import subprocess
import sys
import wave
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def validate(data):
    roles, turns = data.get('roles'), data.get('turns')
    if not isinstance(roles, dict) or len(roles) != 2 or not isinstance(turns, list) or not turns:
        raise ValueError('需要两位角色和非空 turns。')
    voices = []
    for role in roles.values():
        if not isinstance(role, dict) or not isinstance(role.get('speaker'), str) or not role['speaker'].strip():
            raise ValueError('每位角色必须配置已核对的 speaker。')
        if not isinstance(role.get('direction', ''), str):
            raise ValueError('角色 direction 必须是字符串。')
        voices.append(role['speaker'])
    if len(set(voices)) != 2:
        raise ValueError('双人节目需要两种不同的音色。')
    for turn in turns:
        if not isinstance(turn, dict) or not isinstance(turn.get('role'), str) or turn['role'] not in roles:
            raise ValueError('台词的 role 必须引用已定义角色。')
        if not isinstance(turn.get('text'), str) or not turn['text'].strip():
            raise ValueError('台词不能为空。')
        if not isinstance(turn.get('direction', ''), str):
            raise ValueError('台词 direction 必须是字符串。')
        gap = turn.get('gap_after_ms', 180)
        if type(gap) is not int or not 0 <= gap <= 3000:
            raise ValueError('gap_after_ms 必须为0到3000之间的整数。')
        if len(prompt_for(turn, roles)) + len('使用@音频1的音色。\n') > 3000:
            raise ValueError('单段提示词过长，请按自然话轮拆分。')
    return roles, turns


def prompt_for(turn, roles):
    return ('这是双人新闻播客中的一段发言，只生成当前说话人的干净人声。'
            '无音乐、无音效，不读角色名或说明。语气自然，有语义重音和适当停顿，'
            '像在与熟悉的同事交流，不要机械播报或夸张广告腔。'
            '不要添加笑声、附和、台词或事实。开头结尾不要长时间留白。\n'
            + roles[turn['role']].get('direction', '') + '\n'
            + turn.get('direction', '') + '\n只朗读以下台词：\n' + turn['text'])


def stamp(ms):
    ms = round(ms)
    sec, milli = divmod(ms, 1000)
    minute, second = divmod(sec, 60)
    hour, minute = divmod(minute, 60)
    return f'{hour:02}:{minute:02}:{second:02},{milli:03}'


def assemble(output, turns):
    timeline, captions, warnings = [], [], []
    offset_frames = 0
    parameters = None
    target = output / 'podcast.wav'
    if target.exists():
        raise ValueError('podcast.wav 已存在，不覆盖。')
    # Validate every segment before writing the mix.
    for i in range(len(turns)):
        segment = output / f'turn-{i+1:03}'
        with wave.open(str(segment / 'narration.wav'), 'rb') as source:
            signature = (source.getnchannels(), source.getsampwidth(), source.getframerate(), source.getcomptype())
            if source.getnframes() == 0 or signature[2] != 48000 or signature[3] != 'NONE':
                raise ValueError('音频必须为非空48kHz PCM WAV。')
            if parameters and parameters != signature:
                raise ValueError('片段声道或位深不同，请先规范格式，禁止直接拼接。')
            parameters = signature
        if not (segment / 'metadata.json').is_file():
            raise ValueError('缺少片段元数据。')
    channels, width, rate, _ = parameters
    temp = output / 'podcast.partial.wav'
    with wave.open(str(temp), 'wb') as dest:
        dest.setnchannels(channels); dest.setsampwidth(width); dest.setframerate(rate)
        for i, turn in enumerate(turns):
            segment = output / f'turn-{i+1:03}'
            with wave.open(str(segment / 'narration.wav'), 'rb') as source:
                frames = source.getnframes()
                dest.writeframes(source.readframes(frames))
            start_ms = offset_frames * 1000 / rate
            end_ms = (offset_frames + frames) * 1000 / rate
            timeline.append({'turn': i+1, 'role': turn['role'], 'text': turn['text'],
                             'start_ms': round(start_ms, 3), 'end_ms': round(end_ms, 3),
                             'shot_ids': turn.get('shot_ids', []), 'source_ids': turn.get('source_ids', [])})
            subtitle = read(segment / 'metadata.json').get('subtitle') or {}
            sentences = subtitle.get('sentences') or []
            if not sentences:
                warnings.append(f'turn-{i+1:03}: 无服务端字幕，须人工对齐，不虚构时间戳。')
            for sentence in sentences:
                a, b = sentence.get('start_time'), sentence.get('end_time')
                if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or not 0 <= a < b <= frames * 1000 / rate + 50:
                    warnings.append(f'turn-{i+1:03}: 字幕时间无效，未写入SRT。')
                    continue
                captions.append((start_ms+a, start_ms+min(b,frames*1000/rate), turn['role'], sentence.get('text', '')))
            gap = turn.get('gap_after_ms', 180) if i < len(turns)-1 else 0
            gap_frames = round(gap * rate / 1000)
            dest.writeframes(bytes([128 if width == 1 else 0]) * (gap_frames * channels * width))
            offset_frames += frames + gap_frames
    temp.rename(target)
    save(output / 'timeline.json', {'duration_seconds':offset_frames/rate, 'turns':timeline, 'warnings':warnings})
    srt = '\n\n'.join(f'{n}\n{stamp(a)} --> {stamp(b)}\n{role}：{text}' for n,(a,b,role,text) in enumerate(captions,1))
    (output / 'podcast.srt').write_text(srt+'\n', encoding='utf-8')
    print(f'已合成 {offset_frames/rate:.2f} 秒；字幕警告 {len(warnings)} 项。请试听，并用 timeline.json 校正分镜。')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--manifest',type=Path,required=True)
    ap.add_argument('--config',type=Path)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--dry-run',action='store_true')
    ap.add_argument('--resume',action='store_true',help='仅复用成功片段；未知结果不自动重试')
    ap.add_argument('--assemble-only',action='store_true',help='仅拼接已经完成的片段，不调用API')
    args=ap.parse_args()
    data=read(args.manifest); roles,turns=validate(data)
    digest=hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    output=args.output_dir.resolve()
    if args.dry_run and (args.resume or args.assemble_only):
        ap.error('dry-run 不与 resume/assemble-only 混用。')
    if not args.dry_run and not args.assemble_only and args.config is None:
        ap.error('实际生成需要 --config。')
    if output.exists() and any(output.iterdir()):
        if not (args.resume or args.assemble_only):
            ap.error('输出目录非空；请使用新目录或 --resume。')
        plan=read(output/'plan.json')
        if plan.get('manifest_sha256') != digest or plan.get('dry_run'):
            ap.error('稿件已改变或目录是草稿，请使用新目录。')
    else:
        if args.resume or args.assemble_only: ap.error('没有可恢复的输出。')
        output.mkdir(parents=True,exist_ok=True)
        save(output/'plan.json',{'manifest_sha256':digest,'dry_run':args.dry_run,'manifest':data})
    if (output/'podcast.wav').exists(): ap.error('成品已存在，不重复生成。')
    if args.assemble_only:
        assemble(output,turns);return
    for i,turn in enumerate(turns):
        segment=output/f'turn-{i+1:03}'
        if args.resume and (segment/'narration.wav').exists() and (segment/'metadata.json').exists():
            continue
        if segment.exists():
            raise ValueError(f'{segment.name} 存在未完成记录，先查控制台结果，不能自动重试。')
        prompt=output/f'prompt-{i+1:03}.txt';prompt.write_text(prompt_for(turn,roles),encoding='utf-8')
        cmd=[sys.executable,str(Path(__file__).with_name('generate.py')),'--prompt-file',str(prompt),
             '--speaker',roles[turn['role']]['speaker'],'--output-dir',str(segment)]
        if args.dry_run:cmd.append('--dry-run')
        else:cmd.extend(['--config',str(args.config.expanduser().resolve())])
        subprocess.run(cmd,check=True)
    if not args.dry_run:assemble(output,turns)
    else:print(f'已生成 {len(turns)} 段请求草稿，没有调用服务。')


if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,TypeError,wave.Error,subprocess.CalledProcessError) as error:
        print(f'播客处理停止：{type(error).__name__}。保留已生成片段；检查输入或输出记录，未知请求结果先查控制台再重试。',file=sys.stderr)
        sys.exit(1)
