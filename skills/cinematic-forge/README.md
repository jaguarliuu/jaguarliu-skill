# Cinematic Forge 2.0.0

中文 UE5 场景制作 skill。保留 v1 的 FULL、REALITY、LOOKDEV、CAMERA、FINISH、REVIEW 和七组风格方向，增加可玩关卡、资产接入、大世界、性能及构建流程。原有名称不变，升级时先保留旧副本，避免同名重复注册。

## 选择一个宿主入口

- **Codex** 将解压得到的整个 `cinematic-forge/` 放入个人技能目录（如 `~/.codex/skills/`）或宿主支持的项目技能目录。重新发现后用 `$cinematic-forge` 调用。也可直接让 Agent 读取当前目录的 [SKILL.md](SKILL.md)。
- **UE 5.9 Unreal MCP** 工程支持该实验性功能时，将目录放至与 .uproject 同级的 `Skills/cinematic-forge/`，确认注册表中出现对应项目 key。见 [官方说明](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor)。旧版本和第三方桥接按各自实际能力运行。
- 不要只拷贝入口文件。是否能编辑、运行 Python、读图、构建由宿主权限与实际 UE 环境决定。包内没有引擎、插件、贴图、预制关卡或已渲染样片。

## 直接试用

> 用 $cinematic-forge 做一个能试玩的临海车站样区，保留现有 Pawn。从出生点走到列车，门能开关，给出一组导视和地面材质，目标 60 fps。先测白盒与一跨成品，列出证据和没测到的内容。

> 用 $cinematic-forge 做 REALITY。只改列车门的塑料感，保持配色、镜头和时长。先做单槽测试，核对粗糙度与反射，给同帧对照和开门运动预览。

> 用 $cinematic-forge 排查打包后站台地面材质丢失，先只读分析已有配置和日志，区分导入、材质编译、引用和 Cook 问题。

## 验证

在技能目录执行 `python3 scripts/validate_skill.py`，用 Python 3.9+ 标准库做离线自检。工程预检与 UE 脚本入口见 [01](references/01-editor-workflow.md)，性能 CSV 格式见 [12](references/12-performance-build.md)。离线自检不验证 editor 注册、引擎脚本、项目编译、实机性能或画面。
