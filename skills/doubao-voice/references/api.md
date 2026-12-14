# 接口边界与资料

核对日期：2026-10-15。接口、音色与账户权限可能变化，出现不兼容时重新阅读官方文档。

- [音频生成 HTTP 文档](https://docs.volcengine.com/docs/DoubaoVoice/audio-generation-http?lang=zh)
- [官方音色列表](https://docs.volcengine.com/docs/DoubaoVoice/Tonelist-1?lang=zh)

本脚本仅实现 `POST https://openspeech.bytedance.com/api/v3/tts/create`，模型 `seed-audio-1.0`，新版控制台的 `X-Api-Key` 鉴权。旧版双头凭证不能直接填入本模板。

音色放在 `references: [{"speaker": "音色ID"}]` 内，并在 `text_prompt` 中用 `@音频1` 引用；不要写成顶层 speaker。脚本自动添加引用前缀。此接口文档指向语音合成 2.0 的音色，不可把音色表中的任意历史 ID 当成已验证兼容项。

当前提示词上限 3000 字符，单次最长生成 120 秒。脚本请求 WAV、48000 Hz、字幕开启。响应 `audio` 为 Base64 音频；`subtitle.sentences` 的时间是毫秒，媒体 `duration` 和 `original_duration` 是秒，后者用于计费。

扩展参考素材时注意：speaker/audio_data/audio_url 互斥；图片与音频参考不能混用。完整限制以官方文档为准。模板不嵌入任何账户标识或真实凭证。

## 双人对谈的证据与实现范围

上述音频生成文档的请求示例包含两名角色交替发言；支持以 @音频N 引用参考列表。本技能按该机制封装双音色提示词，需要实测角色绑定和台词遵循效果，不保证只靠提示词就有严格角色时间戳。长节目另有逐角色调用与本地拼接脚本。没有实现专用播客 WebSocket 协议或实时聊天接口。

语速与情绪控制见 [表演与语速](performance.md)，其中区分本接口的数值语速和自然语言表演提示。
