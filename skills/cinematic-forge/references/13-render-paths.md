# 能力判断 · 按项目与目标平台选路径

以下以 [UE 5.9](08-ue-sources.md) 为核对基准。版本未知、定制分支或旧项目先核对现场。记录编辑器宿主和最终设备两栏，Mac 上做 Windows 项目时不能混为一谈。

1. 从正在运行的引擎、启动日志、RHI 和 shader platform 核实版本、GPU、Feature Level。配置文件只提供声明，Device Profiles、Scalability、平台配置、启动参数、控制台覆盖与打包裁剪都会改变结果。
2. 查 Renderer、GI Method、Reflection Method、Shadow Map Method、Allow Static Lighting、硬件光追、Mesh Distance Fields、Substrate / GBuffer、Nanite、AA、内部分辨率和动态分辨率。再查相机、Post Process Volume、运行时蓝图覆盖。单个开关不足以证明功能生效。
3. 选择一块不透明墙、一片玻璃、一个运动物、一盏投影灯、一个最坏视角做能力小样。对照实际可视化、目标编译日志与目标设备截图。更改项目级路径前评估重启、shader 重编译、旧资产和资源开销，优先局部替代。

| 环境 | 可以先验证 | 风险与退路 |
|---|---|---|
| 桌面 Deferred / 支持的主机 | 按项目选动态 GI 或静态烘焙。支持时验证 Lumen 软件/硬件路径、Nanite、VSM、TSR | Lumen GI 不叠加静态 lightmap 间接光。反射方法单独查，某些烘焙项目可用独立 Lumen Reflections。低档验反射捕获、传统 LOD、阴影距离 |
| 桌面 Forward / 部分 VR | 评估 MSAA、静态或有限动态灯、反射捕获、材质高质量反射选择 | 无延迟 GBuffer 采样，不能依赖 Lumen、VSM、Nanite。检查双眼、镜片周边、文字和帧节奏，透明与屏幕效果单测 |
| 常规 Mobile Forward / Mobile Deferred | 按 Epic 移动矩阵核对 HDR、API、纹理格式、采样器和灯数。前向可评估 MSAA，移动延迟另选 AA | 两者都不以桌面 Nanite/Lumen 为基线，Mobile Deferred 不支持 MSAA。使用传统 LOD、简化材质/透明、受限动态阴影、项目支持的预计算或反射捕获。特殊桌面渲染器移动方案另核对 |
| macOS 编辑器或目标 | 5.9 Mac 要求表列出 M1+ 可验证软件 Lumen，M2+ 的 Nanite/VSM 标 Beta，硬件 Lumen 与 MegaLights 标 Experimental | 按具体引擎、Metal、系统与机型复核。避免把可开关等同于稳定支持，也不要用其他平台的驱动要求推断 Mac |
| 离线 MRQ | 优先现有实时路径。Path Tracer 需支持的硬件光追与项目设置，再按功能表测 | 比较毛发、水、半透明、雾、粒子、变形和曝光。无法运行或效果不等价时保留受支持路径并说明差异 |

**混合目标**　例如同一站台面向 PC 和手机，先定共用的轮廓、尺度、材质家族和交互，再分层处理几何回退、贴图档位、光照方案、特效数量。UE 的渲染路径与部分开关需在编译或 Cook 前配置，不能指望运行时调低画质自动提供所有回退。用目标平台预览发现早期问题，最终以对应包在目标机运行验证。
