# 从关卡意图到可发布场景

这是一套可裁剪的制作顺序。多人可并行做白盒、材质样板和构建验证。每轮以可玩版本收敛，已有工程从第一个缺证据的阶段进入。引擎没有要求所有项目都用开放世界、PCG 或动态光。

## 1 · 把体验变成可测的场景规格

- 先写一条玩家动词链，例如“出站 → 认出换乘标识 → 穿过闸机 → 到车门 → 回头确认出口”。指定玩法镜头、最近观察距离、最快合法移动速度、可交互物、禁入区、关键反馈和最坏天气。确定主路径、可选支路和返回路线。
- 查项目与 World Settings 的 GameMode Override、实际 Experience / Game Feature、Pawn、PlayerController、PlayerStart、相机臂与 FOV。检查 PIE 用的是默认出生点还是编辑器相机，避免从错误入口得出通过结论。无现成逻辑时按用户授权用模板或测试蓝图搭最小交互，标清占位。
- 从运动组件与碰撞读取胶囊半径/半高、步高、可走坡度、跳跃或其他移动能力、相机探测、交互距离。灰盒先做一条尺寸标尺，测门净宽、转角、楼梯、扶梯、顶棚、边缘和回转。需要 NPC 时另测 Nav Agent。不要套通用“人高 180 所以门宽 90”。
- 确认平台、显存/内存与包体目标、显示与内部分辨率、目标帧时间、性能测试机和构建配置。先跑空图或同项目相似关卡，粗估可用余量，给照明、材质、阴影、特效、AI 等留空间。CPU 与 GPU 可并行，不把各项峰值直接相加。

## 2 · 白盒先可玩

| 阶段 | 具体操作与产物 | 如何决定下一步 |
|---|---|---|
| 空间草图 | 用顶视关系和高度剖面定地标、入口、出口、视线、遮挡、停留点。给每处决策点一个视觉提示 | 新视角能读懂目标，反向移动不会失去方向 |
| 灰盒 | 独立测试地图/隔离区域，基础体块、临时碰撞、占位交互、简单材质分区与主光。保持真实单位，建立网格吸附与轴心规则 | 实际 Pawn 在 PIE 走、跑、转身、贴墙、进出，检查相机缩臂、门净空、头顶、坠落和软锁 |
| 功能联调 | 给门、升降台、移动平台等定义状态、触发、碰撞响应、动画和声音反馈。交互 Trace 与 Pawn/Camera 通道单测，AI 需要时测寻路。按项目需要测重进、读档、多人同步 | 玩家在动画中靠近、离开、反复触发都能恢复。避免只播放 Timeline 却没有可玩的状态逻辑 |
| 白盒评审 | 从 PlayerStart 连续录到目标，再返回，记录迷路、等待、卡碰撞和帧时突变的位置 | 先修尺寸和节奏，标记玩法不可移动物与可装饰区域。保留一个可回归版本 |

## 3 · 只做一段成品，再扩展

1. 挑同时包含**决策点、复杂材质、交互和最坏视角**的代表区。大世界额外跨一个流送边界。定一张关键视图和一条连续玩法路线。提前尝试 Development 包，发现插件、引用或移动着色器问题。
2. 从白盒导出模块清单。直段、内外角、端盖、地面、门洞、楼梯、遮缝件先各做一件，单独管理可动门扇。用 [素材管线](10-assets.md) 约定尺寸、轴心、插槽、UV、碰撞、LOD、材质槽和再导入责任。拼一个闭环和一个高差，能对齐再铺设。
3. 用同一段分别试主材质家族、天光与主光、关键交互照明、标识、动效。静态结构先大中小形，再给受力、连接、排水、维护合理细节。英雄资产保轮廓，重复结构共用 trim、平铺材质和实例，背景按屏幕占比减成本。
4. 每一批用真实玩家镜头回测。重点看指路灯和高亮污渍谁更抢眼、暗适应会否遮掉出口、玻璃是否读成通道、动态门是否残留静态阴影、相机是否撞到新装饰。用 [性能与构建](12-performance-build.md) 记录同一路线前后差异。
5. 放行条件是玩法 P0 清零、设计意图能读、模块可复用、预算或超支去向明确、代表性包可验证。缺设备时仅扩展已验证的部分，呈现剩余风险。超支先做成因实验，别把问题复制到整图。

## 4 · 成批铺设与交付

按区域、资产家族和责任人拆变更。先定地形/建筑壳和动线，再加手工地标与规则化填充，最后处理局部特效、声音、摄影。项目用源控时遵循已有二进制锁和检出规则，避免同时改共享实例来源、主材质与关卡。按受影响数据重建导航、烘焙、HLOD 等，留出重复构建时间。

固定测试集覆盖出生与重载、最快路径、最慢近看、逆向、最大视距、最坏重叠和最低画质。按需增加多人、昼夜、传送、过场跳过、存档恢复。交付地图/入口、资产台账、构建号、问题与重现步骤、前后采样和可回滚变更。版面合格但玩家无法通过门，整段判失败。

## 制作依据与适用边界

| 公开案例 | 可借鉴的生产决策 |
|---|---|
| [Q.U.B.E. 2 美术总监复盘](https://www.unrealengine.com/developer-interviews/how-unreal-engine-helped-q-u-b-e-2-achieve-stunning-environments-and-level-design?lang=de) | UE4 历史案例。先在空房验证谜题，盒体加粗光迭代空间，再替换模块、布景和终灯。少量模块靠材质与光区分地域。迁移制作方法，渲染功能按本项目核对 |
| [光与影：33号远征队团队访谈](https://www.unrealengine.com/developer-interviews/clair-obscur-expedition-33-autonomy-creativity-and-community-key-to-sandfall-interactives-success) | 团队用蓝图缩短玩法迭代，介绍分区对跨区加载停顿的改善。以路线验证切换，单纯启用 WP 不能保证无卡顿 |
| [Fortnite 的 Nanite 实践](https://www.unrealengine.com/tech-blog/bringing-nanite-to-fortnite-battle-royale-in-chapter-4?lang=en-US) 与 [VSM 实践](https://www.unrealengine.com/tech-blog/virtual-shadow-maps-in-fortnite-battle-royale-chapter-4) | UE5.1 时期将传统素材经离线规则处理，按需计算建筑 WPO，并跟踪阴影缓存代价。移植的是实验设计，复测当前版本 |
| [Lyra](https://dev.epicgames.com/documentation/en-us/unreal-engine/lyra-sample-game-in-unreal-engine)、[City Sample](https://dev.epicgames.com/documentation/unreal-engine/city-sample-project-unreal-engine-demonstration)、[Electric Dreams](https://dev.epicgames.com/documentation/en-us/unreal-engine/electric-dreams-environment-in-unreal-engine) | Epic 样例分别适合检查玩法入口、城市数据到实例、手工与程序化混合。样例硬件负载和项目专用工具不能直接作为上线标准 |
