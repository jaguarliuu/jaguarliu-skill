---
name: cinematic-forge
description: >-
  在 Unreal Engine 5 / UE5 工程中制作、诊断和优化可玩关卡、游戏环境、过场与电影镜头。适用于虚幻引擎场景白盒、模块化搭建、Fab/扫描素材接入、PBR 与 Substrate 材质、灯光与气氛、做旧、Nanite、PCG、World Partition、Niagara、Sequencer/MRQ、场景性能及 Cook 打包排错。Use for UE5 environment art, playable level production, lookdev, cinematic shots and scene profiling. 仅有截图时可做只读评审。普通摄影调色、通用游戏代码或未指定 UE 的图片生成无需调用。
metadata:
  version: "2.0.0"
  language: "zh-CN"
---

# Cinematic Forge · UE5 游戏场景与镜头制作

用中文沟通，保留工程原名、英文属性和路径。先确定交付物，再选择最少的必要步骤。用户要实际制作且有对应权限时直接操作并验证。只要求调研、方案或评审时保持只读。沿用原作风格、交互、角色表演、时间轴、声轨和现有工具链，除非任务涉及它们。

## 先分清验收对象

- **可玩场景**以玩家相机、可达路线、交互、目标机帧时间和资源驻留为准。找出出生、决策点、最近观察、最坏视角、返程。指定平台或预算未知时先用工程设置做可逆小样，标注假设，保留目标机验收待测。
- **实时过场**同时走游戏与镜头两套检查。测正常进入、跳过、重播、玩家控制和流送恢复。离线高质量图不能证明游戏运行效果。
- **离线镜头**以实际 Camera Cut、帧段、色彩管线和输出序列为准。把细节预算集中在可见区域。若镜头资产共享给游戏，单独验证运行时影响。
- “构建场景”一般指搭建关卡。“构建版本、Cook、Package”指生产游戏包。Build Lighting、构建 HLOD、编译游戏代码及 MRQ 出片各有独立产物，只做请求涉及的部分。

## 按任务取用资料

模式可组合，用户不必输入模式名。仅加载匹配项。任何编辑先读 [01 工程操作](references/01-editor-workflow.md)。渲染能力不明、换平台或混用版本时读 [13 平台与路径](references/13-render-paths.md)。需要核对引擎行为时按 [08 官方与实战来源](references/08-ue-sources.md) 找对应版本。

| 用户目标 / 模式 | 先做什么 | 所需资料 |
|---|---|---|
| GAME 新关卡、改动线、可玩环境 | 真实 Pawn 走白盒，再做一段可玩的成品样区 | [09 生产流程](references/09-game-production.md)、[14 贯穿案例](references/14-station-slice.md) |
| ASSET 素材、导入、替换、重导 | 查项目库存、来源、规格、依赖和复用，试导一件 | [10 素材管线](references/10-assets.md)、[资产台账](assets/asset-register.csv) |
| WORLD 自然地形、城市、散布、分区 | 确认尺度与访问方式，测试跨区和重生成 | [11 世界搭建](references/11-world.md) |
| LOOKDEV 材质或灯光 | 辨别材质系统、渲染器和曝光，隔离变量 | [02 材质](references/02-lookdev-materials.md)、[03 光效](references/03-lighting-atmosphere.md) |
| REALITY 塑料感、太干净、缺少生活痕迹 | 先纠正尺度、材质响应和反射，再局部做旧 | [02 材质](references/02-lookdev-materials.md)、[04 风化与叙事](references/04-reality-pass.md) |
| FULL 全面美术制作或新镜头 | 按交付对象组合上述阶段，保持已有风格 | [美术预设](assets/look-presets.json) 仅供选方向，有镜头再走 CAMERA |
| CAMERA 运镜或过场 | 读回绑定、时间域、切镜和控制权 | [05 摄影](references/05-cinematography.md) |
| FINISH 渲染、调色、输出闪烁 | 锁定帧段和显示变换，复现问题 | [06 成片 QA](references/06-render-qa.md) |
| PERF / BUILD 卡顿、优化或打包 | 固定路径采样，分离编辑器、构建与运行期问题 | [12 性能与构建](references/12-performance-build.md) |
| REVIEW 截图诊断或评审 | 分开可见事实、可能原因和最小验证动作，禁止改工程 | [07 诊断](references/07-diagnosis-examples.md) |

## 每批制作

1. **确认现场。** 记录 UE 版本、关卡或镜头、硬件与 RHI、目标帧率与分辨率、现有插件、读写和观察能力。无编辑器时可用普通 Python 跑 [工程预检](scripts/project_probe.py)。编辑器内可用 [场景盘点](scripts/inspect_scene.py)。两者边界见 01。不能访问工程时，仍可交付针对用户素材的设计、资产清单、节点连接和验证步骤，明确哪些尚未执行。
2. **固定约束。** 一句话写清谁在何处做什么、第一眼要读到什么、光源与维护状态、哪些必须保留。对已有工程记录脏包、引用和可恢复版本。只在必要时询问无法推断且会改变交付的决定。
3. **留取基线。** 游戏固定路线、天气、画质和输入。镜头固定相机、帧、曝光、采样和色彩变换。新场景用白盒或首个有效版本作为起点。记录 P0 阻断运行或叙事、P1 主要目标、P2 润饰，先处理 P0。
4. **做最小代表样。** 写清假设、预期可见变化、成本和撤回方式。改一个材质槽、一组灯或一段路径，检查读回、编译、引用、画面与相关功能。脚本执行成功仅证明调用完成。证据相反时恢复该批并更换假设。无新证据或预算用尽时停止重复试验并说明限制。
5. **推广与回归。** 小样验证后按材质家族、模块或分区扩展，重跑原路径和相邻场景。只保存本次授权的包。游戏按 09/12 验收，可用 [帧时统计](scripts/frame_stats.py)。镜头按 06 验收。不能读取关联文件时报告缺失范围，勿猜 API 或测试结果。

交付时先说实际变化，再给证据、未测范围和恢复入口。按需裁剪 [报告模板](assets/run-report.md)。仅在本次范围的必要检查有证据时用 PASS。已有部分结果用 PARTIAL，仅有建议用 PLAN，纯评审用 REVIEW_ONLY，要求的执行完全受阻用 BLOCKED。未知项记 U，不适用记 N/A。
