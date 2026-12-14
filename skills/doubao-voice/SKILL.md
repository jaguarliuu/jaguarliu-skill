---
name: doubao-voice
description: 使用火山引擎豆包语音制作旁白、双人对谈和新闻播客：将用户提供的新闻整理为对谈稿、视频分镜并配音，支持音色、字幕和时间轴。用于豆包音频接入、播客制作或替换机械配音；不用于实时语音聊天。
---

# 豆包语音

通过 HTTP 音频生成接口制作干净旁白；附带可执行的 Python 标准库脚本。默认输出 WAV 48 kHz 和字幕元数据，方便视频混音。支持原生双人生成和逐话轮配音拼接。它不负责渲染视频或自动发布文件。

## 新闻播客与双人对话

用户需要新闻播客、双人对谈、稿件加分镜与配音时，先读 [播客流程](references/podcast.md)。其中包含新闻核实、自然对谈写作、分镜、两种合成模式和验收。用户只要求扩展技能时，不制作节目或调用付费接口。

单人旁白沿用下方流程；双人原生合成使用 `generate.py --dialogue-speakers ID_A ID_B`，逐话轮长节目使用 `scripts/podcast.py`。原生双人模式忽略配置中的单人 speaker，角色绑定效果需实际试听。

## 语速与情绪

需要改善慢速、平淡或机械感时，读 [表演与语速](references/performance.md)。`generate.py --speech-rate 12` 可调整语速；情绪通过提示词控制，不能向当前接口塞入其他 TTS 接口的 emotion 字段。

## 工作流

1. 确认已有台词、用途、发音和目标时长；已有明确要求时直接沿用。把提示词写入 UTF-8 文本文件，参考 [提示词示例](assets/prompt-example.txt)。时间轴只是生成指导，实际时间以音频和返回字幕为准。
2. 复用用户已提供的仓库外配置路径。没有配置时，将 [配置模板](assets/config.example.json) 复制到 `~/.config/doubao-voice/config.json`，设置目录权限 700、文件权限 600，交给用户填写。不要覆盖已存在的配置。不要把真实密钥写入 skill、项目、命令参数、日志或聊天；不要打印配置内容。
3. 用户指定音色就保留；未指定可用自然语言描述声线，或选官方音色。此会话验证过的选项是流畅女声 2.0：`zh_female_liuchangnv_uranus_bigtts`，它是可选示例，不是所有任务默认女声。音色与 API 兼容性需按当前[官方资料](references/api.md)核对。
4. 用 `--dry-run` 在独立目录检查无凭证请求，再执行实际生成。每次使用新的输出目录。实际调用会向火山引擎发送提示词并可能计费；用户要求生成语音且已提供配置时可直接执行。仅安装或审查 skill 时不调用付费服务。

命令中的 `<skill-dir>` 替换为此 SKILL.md 所在目录；`python3` 需要 Python 3.9+：

```bash
python3 <skill-dir>/scripts/generate.py \
  --prompt-file /absolute/path/prompt.txt \
  --speaker zh_female_liuchangnv_uranus_bigtts \
  --output-dir /absolute/path/draft --dry-run

python3 <skill-dir>/scripts/generate.py \
  --config /absolute/path/private-config.json \
  --prompt-file /absolute/path/prompt.txt \
  --output-dir /absolute/path/take-01 --max-duration 26
```

也支持 `--key-file` 读取单行密钥；它与 `--config` 互斥。命令的 `--speaker` 优先于配置的 `speaker`。省略音色时使用自然语言定制声音。脚本使用非流式接口和 WAV 格式；双人新封装已做模拟测试，尚未付费试听。其他格式、参考音频或图片须先读 API 参考再扩展。

## 结果验收与失败处理

- `narration.wav` 是原始结果；`metadata.json` 包含实际时长、请求 ID、字幕句子及词时间戳；`request.json` 记录不含凭证的请求。台词本身也可能敏感，输出按用户项目的数据约束保存。
- 脚本验证 Base64、WAV、非空帧和采样率；`--max-duration` 超限返回退出码 2 并保留完整音频，不截断。成功返回 0，配置/请求失败返回非零。自然语言时长控制不保证严格落点。
- 用字幕核对遗漏、误读、每句起止是否落在镜头窗口内；试听音色、语气、呼吸、停顿及中英文缩写。没有听过就明确说明，不以字幕匹配代替听觉检查。
- 需要混音时检查人声与配乐比例、峰值和最终时长；不要为凑时长直接裁掉句尾。先调整台词或时间分配，再决定是否需要新一轮生成。
- 请求不自动重试。网络超时或未知结果时保留 `attempt.json` 中的请求 ID，先查控制台调用记录；服务端不保证请求 ID 幂等。鉴权、额度或音色错误先修正原因，避免重复提交。
- 不保存完整响应、Base64 或临时下载 URL。报错不输出请求头、密钥和原始响应。
