#!/usr/bin/env python3
"""Generate a timeline-directed narration with Doubao seed-audio-1.0.
API reference: https://docs.volcengine.com/docs/DoubaoVoice/audio-generation-http?lang=zh
Credentials are read from an explicit file outside the repository, never logged.
"""
import argparse
import base64
import binascii
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request
import uuid
import wave
import io

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, 'Redirect refused', headers, fp)


ENDPOINT = 'https://openspeech.bytedance.com/api/v3/tts/create'


def make_request(prompt, speaker=None, dialogue_speakers=None, speech_rate=0):
    if type(speech_rate) is not int or not -50 <= speech_rate <= 100:
        raise ValueError("speech_rate 必须为 [-50,100] 内的整数。")
    payload = {'model': 'seed-audio-1.0', 'text_prompt': prompt,
               'audio_config': {'format': 'wav', 'sample_rate': 48000,
                                'speech_rate': speech_rate, 'pitch_rate': 0,
                                'loudness_rate': 0, 'enable_subtitle': True}}
    if dialogue_speakers:
        payload['references'] = [{'speaker': voice} for voice in dialogue_speakers]
        payload['text_prompt'] = '主持A使用@音频1的音色，主持B使用@音频2的音色。保持角色与声音一一对应。\n' + prompt
    elif speaker:
        payload['references'] = [{'speaker': speaker}]
        payload['text_prompt'] = '使用@音频1的音色。\n' + prompt
    return payload


def decode_audio(response):
    encoded = response.get('audio')
    if not isinstance(encoded, str) or not encoded:
        raise ValueError('接口未返回音频；请检查控制台授权、额度和请求状态。')
    try:
        audio = base64.b64decode(encoded, validate=True)
        with wave.open(io.BytesIO(audio), 'rb') as source:
            if not source.getnframes() or source.getframerate() != 48000:
                raise ValueError('音频为空或采样率不符合请求。')
            duration = source.getnframes() / source.getframerate()
    except (binascii.Error, wave.Error, EOFError) as error:
        raise ValueError('响应不是有效的 Base64 WAV 音频。') from error
    return audio, duration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    auth = parser.add_mutually_exclusive_group()
    auth.add_argument('--key-file', type=Path, help='仓库外的私密 API Key 文件')
    auth.add_argument('--config', type=Path, help='仓库外的 JSON 配置：api_key 和可选 speaker')
    parser.add_argument('--prompt-file', type=Path, required=True, help='UTF-8 提示词文件，可包含台词及时间轴')
    parser.add_argument('--max-duration', type=float, help='验收时长上限；超限保留音频但返回退出码2，不裁剪')
    parser.add_argument('--speech-rate', type=int, default=0, help='语速调整 [-50,100]，默认0；新闻小样可先用12')
    voices = parser.add_mutually_exclusive_group()
    voices.add_argument('--speaker', help='可选：豆包2.0音色ID')
    voices.add_argument('--dialogue-speakers', nargs=2, metavar=('HOST_A', 'HOST_B'), help='原生双人生成：主持A、主持B的音色ID')
    parser.add_argument('--dry-run', action='store_true', help='只保存无凭证请求，不调用服务')
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    if args.max_duration is not None and (not 0 < args.max_duration <= 120):
        parser.error('--max-duration 必须在 0 到 120 秒之间。')
    if not -50 <= args.speech_rate <= 100:
        parser.error('--speech-rate 必须在 -50 到 100 之间。')
    config = {}
    repo = next((p for p in [Path.cwd(), *Path.cwd().parents] if (p / '.git').exists()), None)
    skill = Path(__file__).resolve().parents[1]
    def private_path(value):
        path = value.expanduser().resolve()
        if path.is_relative_to(skill) or (repo and path.is_relative_to(repo)):
            parser.error('凭证必须放在技能目录和当前 Git 仓库之外。')
        if path.stat().st_mode & 0o077:
            parser.error('凭证文件权限过宽；请先 chmod 600。')
        return path
    prompt = args.prompt_file.read_text(encoding='utf-8').strip()
    if not prompt or len(prompt) + (len('使用@音频1的音色。\n') if args.speaker else 0) > 3000:
        parser.error('提示词不能为空，且包含音色引用前缀后不得超过3000字符。')
    if args.config:
        config_path = private_path(args.config)
        config = json.loads(config_path.read_text())
        if not isinstance(config, dict):
            parser.error('配置必须是 JSON 对象。')
    speaker = None if args.dialogue_speakers else (args.speaker or config.get('speaker') or None)
    if args.dialogue_speakers and (len(set(args.dialogue_speakers)) != 2 or any(not v.strip() for v in args.dialogue_speakers)):
        parser.error('双人模式需要两个不同的非空音色ID。')
    if speaker is not None and (not isinstance(speaker, str) or not speaker.strip()):
        parser.error('speaker 必须是非空字符串。')
    payload = make_request(prompt, speaker, args.dialogue_speakers, args.speech_rate)
    if len(payload['text_prompt']) > 3000:
        parser.error('包含音色引用前缀后提示词超过3000字符。')
    output = args.output_dir.resolve()
    if output.exists() and any(output.iterdir()):
        parser.error('输出目录非空，请指定新目录，避免覆盖结果。')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'request.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n')
    if args.dry_run:
        print('已保存请求草稿，未调用豆包服务。')
        return
    if args.config:
        key = config.get('api_key', '')
        if not isinstance(key, str):
            parser.error('api_key 必须是字符串。')
        key = key.strip()
    elif args.key_file:
        key_path = private_path(args.key_file)
        key = key_path.read_text().strip()
    else:
        parser.error('请通过 --config 或 --key-file 指定仓库外的私密配置。')
    if not key or '\n' in key or '\r' in key:
        parser.error('API Key 文件必须包含一行有效密钥。')
    target = output / 'narration.wav'
    if target.exists():
        parser.error('输出已存在，请指定新的 --output-dir，避免覆盖和重复付费生成。')
    request_id = str(uuid.uuid4())
    (output / 'attempt.json').write_text(json.dumps({'request_id': request_id, 'status': 'started; outcome may be unknown'}))
    request = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json', 'X-Api-Key': key,
                 'X-Api-Request-Id': request_id}, method='POST')
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=300) as result:
            response = json.load(result)
        if not isinstance(response, dict) or not response.get('audio'):
            raise ValueError('接口未返回音频。')
        audio, duration = decode_audio(response)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f'豆包返回 HTTP {error.code}；未记录请求头或响应正文。') from None
    except (urllib.error.URLError, TimeoutError):
        raise RuntimeError('请求未完成。请先检查控制台调用记录再重试，避免重复计费。') from None
    target.write_bytes(audio)
    # Do not persist expiring remote URLs or the raw response containing Base64 audio.
    metadata = {'request_id': request_id, 'actual_duration': duration,
                'duration': response.get('duration'),
                'original_duration': response.get('original_duration'),
                'subtitle': response.get('subtitle')}
    (output / 'metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n')
    print(f'已生成旁白：{duration:.3f}秒。请检查字幕时间戳及试听后混音。')
    if args.max_duration and duration > args.max_duration:
        print('旁白超过指定时长上限，音频已保留，未截断；请检查时间轴后调整。')
        sys.exit(2)


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, ValueError) as error:
        # No traceback, HTTP body, header, or credential value is printed.
        print(f'生成未完成：{type(error).__name__}。请检查私密配置、网络或服务状态；请求若已发出，先查控制台记录再重试，避免重复计费。', file=sys.stderr)
        sys.exit(1)
