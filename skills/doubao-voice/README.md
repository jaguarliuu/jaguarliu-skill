# 豆包语音与播客

用火山引擎豆包语音制作中文旁白和双人对谈。也可以先把新闻素材整理成对谈稿、来源表和视频分镜，确认稿件后再配音。

```bash
npx skills add jaguarliuu/jaguarliu-skill --skill doubao-voice
```

## 先试一段

安装后，可以把这句话发给 Codex。

> 用 `$doubao-voice` 把这段产品介绍改成 15 秒旁白，标出停顿和重音。先给我台词和请求草稿，不调用语音服务。

脚本只依赖 Python 3.9+ 标准库。在本技能目录运行下方命令，即可用自带示例检查请求。无需 API Key，也不会生成音频。再次试跑时请换一个空的输出目录。

```bash
python3 scripts/generate.py --prompt-file assets/prompt-example.txt --output-dir ./voice-draft --dry-run
```

查看 `voice-draft/request.json`，确认台词、语速和时间要求。草稿包含完整台词，使用私人素材时请将输出目录设在仓库外。

## 选择制作方式

| 任务 | 工具 | 交付内容 |
| --- | --- | --- |
| 产品旁白、解说 | [单人示例](assets/prompt-example.txt) 与 `generate.py` | 48 kHz WAV 和元数据，包含服务返回的字幕信息 |
| 双人短对话 | [双人示例](assets/dialogue-prompt.txt) 与 `generate.py --dialogue-speakers` | 整段音频，需试听核对两位角色和音色 |
| 多轮新闻播客 | [分段模板](assets/podcast.example.json) 与 `podcast.py` | 每轮音频、合成 WAV、话轮时间轴和 SRT 校对稿 |

分段模板的两个 `speaker` 留空。试跑分段脚本前，先在模板副本中填入两个不同的音色 ID。缺少服务端字幕时，脚本会在时间轴中记录警告，字幕可能不完整。

## 启用实际配音

将 [空配置模板](assets/config.example.json) 复制到仓库和技能目录之外，例如 `~/.config/doubao-voice/config.json`。保留已有配置，在本地填写 `api_key`，按需设置 `speaker`。在 macOS 或 Linux 上将配置目录权限设为 `700`、文件权限设为 `600`。只提供配置文件路径，避免在提示词、命令行和仓库中暴露密钥。

**实际合成会将提示词和台词发送到火山引擎，可能产生费用。** 按 [技能说明](SKILL.md) 显式传入 `--config`，使用新的输出目录。分段配音按话轮分别请求，建议先试听短片段。超时后先核对调用记录，避免重复计费。

[接口与音色](references/api.md) · [语速和表演](references/performance.md) · [播客流程](references/podcast.md) · [分镜模板](assets/storyboard-template.md)
