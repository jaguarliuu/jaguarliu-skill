# 实时性能、资源构建与交付

## 先规定测量条件

确定目标设备与驱动、RHI、版本/提交、地图、Gameplay 状态、画质与 Device Profile、显示/内部分辨率、AA/超分、动态分辨率、限帧、VSync、帧生成、录制开销。记录路线、天气、相机、AI 数量、负载与时间窗。冷启动首次遍历和热缓存稳定段分开。手机还要测持续运行的温度和掉速。PIE 做快速定位，以目标机相同配置的包做验收。

帧预算 = 1000 ÷ fps。30 / 60 / 90 / 120 fps 约为 33.33 / 16.67 / 11.11 / 8.33 ms。用真实帧间隔，报告样本数、P50/P95/P99、最大、超预算占比与最差帧位置，单独记录加载时长、峰值内存、显存/共享内存和包体。验收阈值按项目，不把平均帧率或某个分位自动当通过。Epic [Lumen 性能指南](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine) 中的主机目标绑定特定内部分辨率与质量档，不能移植成通用预算。

## 证据到实验

1. 先在支持统计的开发版本用 `stat unit` 看 Frame / Game / Draw / GPU / RHIT 等可用列，`stat gpu` 或 GPU Visualizer 看阶段。CPU 与 GPU 工作重叠，不能把列相加。都低但 Frame 高时查等待、帧率锁、同步和调度。复现同帧前后区间再下结论。
2. 用项目支持的 Unreal Insights Trace 录制 CPU、GPU、Frame、加载或内存通道，核实所选通道确有事件。先小范围捕获，标记卡顿时间与玩家位置。开销高的通道分轮开。开发包缺失统计时记录工具限制，不能把空值填 0。
3. 只动一项做可逆 A/B，复测原路线和画质回归。分辨率降低能帮助定位像素成本，对几何、CPU 或同步问题不一定有效。先诊断再改项目设置。

| 现象 | 查什么 | 先试的改动 |
|---|---|---|
| Game 高 | Tick、蓝图、物理、寻路、生成销毁、同步加载、GC | 事件替代空转，批量生成分帧，减少重复查询。复测输入和交互延迟 |
| Draw / RHIT 高 | 可见物、材质槽、Pass、实例、阴影绘制与驱动等待 | 同组件策略下对比 ISM、合理合批和距离剔除，检查剔除粒度 |
| GPU 持续高 | BasePass、Shadow、Lumen、Translucency、Fog、TSR 等实际耗时 | 单独降低内部分辨率或隔离特效，测 VSM 失效、Masked/透明覆盖、材质层与反射 |
| 近看糊、显存峰值 | `stat streaming`、纹理组、wanted/resident mip、UV 密度、非流送纹理、其他 GPU 资源 | 查错用高分辨率/常驻、异常 bounds、虚拟纹理池。依据设备余量调整，避免先无限加池 |
| 首见卡，重走正常 | Trace 对齐异步加载、解压、PSO 创建、组件注册、PCG 与 GC | 验证异步预取、目标平台 PSO precaching 命中和缺口，分散激活。保留冷测，不用热跑掩盖 |
| 跨区或返程卡 | 流送源/层、硬引用、HLOD、内存回落、IO 与导航 | 缩小强依赖，按实测提前加载，查旧区卸载和重复对象 |

### 离线统计实测帧时

从项目统计工具导出**逐帧** CSV。用 [frame_stats.py](../scripts/frame_stats.py) 按列名读取毫秒值。默认列为 `frame_ms`，可用 `--column` 指定实际列。普通带表头 CSV，每行一帧。去除工具附带的非帧元数据并保留原文件，勿输入 FPS、累计时间、单个 GPU pass、平均值或二进制 trace。冷/热、不同路线与不同设备分开导出。以下行只展示格式。

```csv
frame_ms,marker
15.2,entry
18.4,turn
```

```sh
python3 scripts/frame_stats.py before.csv --fps 60 --after after.csv --column frame_ms
```

输出分位数采用 nearest rank，帧号为数据行从 1 开始。差值为 after 减 before。同时给出最长连续超预算帧数和首次出现的起始行，方便对照 Trace。少于 20 帧时 P95 与 P99 都等于最大值，少于 100 帧时 P99 等于最大值。采样不足时无法判断持续稳定性。脚本不会判定路线可比、自动剔除异常帧或代替瓶颈分析。

## 把可玩场景构建成游戏版本

| 阶段 | 要做的事 | 留下的证据 |
|---|---|---|
| 内容预检 | 确认目标平台 SDK、插件运行时模块、Game Target 与配置、Game Default Map、GameMode、入口到目标地图的跳转。地图/蓝图检查、材质目标平台编译、依赖和项目验证规则 | 版本、变更集、预检日志、有效地图与已知警告。编辑器启动地图不能代替游戏入口 |
| 派生内容 | 只重建受影响的预计算光、导航、反射捕获、PCG 输出与 HLOD，核对外部 Actor 和源控。动态 GI 不要求烘焙静态间接光 | 构建日志与修改包清单，PIE 功能测试 |
| Build | 由既有 CI、Project Launcher 或 UAT 驱动 UBT 编译目标可执行与模块，确认 Development / Test / Shipping 和平台工具链 | 编译产物、目标、首个失败模块。不要把 Editor Target 成功当作 Game Target 成功 |
| Cook | 转换目标平台资源及着色器，核对入口、关卡列表、Primary Asset / Label、动态软引用、配置与插件内容 | Cook 日志、包/清单和缺失警告。字符串拼出的资产路径可能未被发现 |
| Stage → Package | 将编译及 Cook 结果放入暂存区，再按平台打包。核对项目选择的 Pak / IoStore、分块、配置、非资产文件和输出路径 | 独立输出目录、版本、文件列表、包体与构建日志。Archive 是可选归档，签名、上传和发布依项目授权 |
| Deploy → Run | 目标机启动，无编辑器依赖进入默认图，再进样区、切区、交互、跳过过场、重载、退出。开发包定位，目标交付配置复验 | 设备日志、截图、帧时、回归路线、崩溃与缺失内容，单列未测平台 |

优先复用项目已验证的 BuildGraph / CI 或 Project Launcher 生成的命令。以下是 **Windows Development 示例**，需先替换路径、确认目标与当前版本帮助。macOS/Linux 查对应 RunUAT.sh 和可用目标。不要默认给项目强加容器格式、地图白名单或清理选项。不同开发环境不能任意跨平台构建。

```bat
UnrealEditor-Cmd.exe "D:\Game\Harbor.uproject" -run=DataValidation
RunUAT.bat BuildCookRun -Help
RunUAT.bat BuildCookRun -project="D:\Game\Harbor.uproject" -platform=Win64 -clientconfig=Development -build -cook -stage -package -archive -archivedirectory="D:\Builds\Harbor_Test01"
```

DataValidation 命令行默认只运行 C++ 规则，检查项目是否扩展。WP HLOD 批量生成会写包，先确认版本、范围与源控，再参考 [Builder 文档](https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-builder-commandlet-reference)。不要把派生数据缓存 DDC 当可发布包或唯一备份。

**失败定位**　找首个有因果关系的错误及上下文，不止看 UAT 最后的 Unknown Error。编译失败查模块和 SDK，Cook 失败查包路径、平台变体与重定向，Stage 失败查目录、权限和依赖，包能开但黑屏先查默认图、Pawn、Game Features 与层激活。仅打包后灰材质时查目标平台 shader 错误、Usage、Nanite 混合模式、软引用进包和运行时覆盖。修复后在独立输出重做失败阶段和下游验证，不默认删缓存或全量改配置。
