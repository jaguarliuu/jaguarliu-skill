# 工程探查、工具选择与资产安全

## 能力适配

按任务选择已连接的原生场景、资产或截图工具。复杂节点与批量操作可用编辑器 Python。没有 MCP 时可使用实际可用的 Editor Scripting、Editor Utility、Blueprint/C++ 桥接。普通 shell/Python 不等于 UE Editor Python。不要在不具备引擎控制能力时伪造运行结果。

UE 5.9 的 Unreal MCP 为实验性能力。可发现的技能、编辑器工具集与 Python 执行取决于插件、项目和访问权限。先枚举工具 schema，读取实际 API 帮助。官方 Python 工具集若提供 search_symbols、get_symbol 或 grep_stubs，可按需查符号和签名。不要根据网上示例猜某个属性在本版本一定存在。官方 MCP Python 执行方式要求导入放在脚本顶层、不使用星号导入，并通过最终表达式获取结果。不同桥接实现可能不同。保留返回错误、编译日志与实际读回。

## 最小工程盘点

- UE 版本/项目路径（避免输出秘密）、当前 editor world/level、是否 World Partition/Level Instance、当前选中 Actor、Sequence 及镜头切换区间、帧率与帧编号规则。
- 镜头可见资产和材质实例，父材质、共享引用、网格 UV/LOD/Nanite、贴图来源及物理尺寸。材质实例可能没有独立参数，必须检查父材质的暴露参数及实际生效的覆盖值。
- 灯光/天空/雾、反射方式、曝光及 PPV 优先级、摄影机 PP blend、现有 MRQ/Movie Render Graph 配置、目标硬件与渲染路径。
- 按任务确认以下能力，包括读属性、写属性、创建资产、连材质节点、编译、设置网格/材质槽、修改序列、截图、渲染、保存和恢复。对各项记录 yes/no/unknown，不试探性执行破坏性操作。

## 修改与回滚

1. 记录用户原有未保存工作。不执行全项目保存、源控 reset/clean、直接复制或改写 .uasset、删除共享资产、全局替换材质、重启编辑器等未经授权操作。通过 UE Asset API 管理引用和资产。使用源控分支/变更清单或明确的可恢复副本。避免只依赖编辑器 Undo（某些操作不受事务保护）。
2. 新生成资产可放 `/Game/CinematicForge/<SceneOrShot>/...`。共享资产放 `/Game/CinematicForge/Shared/...`。使用已有项目命名规范优先。先查路径碰撞、已有同名资产和引用，再决定复用或版本后缀。避免重复运行无限生成资产。
3. 复制受影响序列并检查 bindings 与 Camera Cuts 仍正确。World Partition 外部 Actor、Level Instance、共享蓝图/CDO 和软/硬引用有额外风险，不假设复制地图能完全隔离。优先复制单个代表性 Actor/网格槽材质或局部测试区，必要时在独立测试项目中验证。
4. UE 支持事务时使用事务，但仍保存恢复记录。逐项读回、检查编译、只保存明确本次修改的包。保存/提交源控按用户授权执行。对失败的批次停止并清理本次新增且无引用的试验资产（删除需满足授权），或保留并标注，不碰原资产。
5. 对项目设置、渲染器切换、插件启用/重启、外部下载、付费资源、长时间高成本渲染，不擅自扩大权限。无法执行时给用户具体最低要求与可继续的工作。

## 工具选择与验证方式

| 任务 | 首选操作 | 验证 |
|---|---|---|
| 盘点 | editor actor / asset / sequence query。可选 scripts/inspect_scene.py | 项目、关卡、镜头与范围匹配 |
| 材质 | Material Instance 参数。需要时新建 Master/Function，使用 MaterialEditingLibrary 或同等工具 | 父材质连接、参数生效、编译和渲染 |
| 几何 | 已有 Modeling 工具/Geometry Script 或合法导入 | 尺寸、法线、UV、碰撞、LOD、视觉 |
| 灯光 | Actor/component 属性、局部 PPV | 读回、受影响范围、反射/阴影 |
| 摄影 | CineCamera、Sequencer bindings/tracks/sections | 播放与实际 Camera Cut |
| 输出 | 现有 MRQ/MRG 或截图工具 | 输出文件存在、帧号/配置、实际图像检查 |

仅有读取权限的编辑器连接只用只读查询，Python 执行需要对应工具权限。不存在渲染/图片读取能力时，交付脚本和读回数据，但视觉 QA 保持未验证。运行批量 Python 前用小范围样本。发生错误不要持续盲目重试或绕过限制。

## 两种盘点方式

- **只有工程文件** 在本技能目录运行 `python3 scripts/project_probe.py "/path/Project.uproject"`。只读 [.uproject 与两份配置的指定字段](../scripts/project_probe.py)，保留重复项、数组操作符和行号。EngineAssociation 可能是 GUID，插件列表缺项不代表禁用。脚本不解析 uasset、不合并平台配置、不启动引擎，不可据此断言场景内容与生效值。检查输出再对外分享，隐藏内部项目标识。
- **UE Editor Python** 先确认当前 Editor World 与目标工程，避免误到另一会话或 PIE。官方 5.9 的 PythonScriptingTools 若暴露 read_me，按其约定读取。确认有 Execute 权限后将 [inspect_scene.py](../scripts/inspect_scene.py) 完整源码交给该入口。顶层直接 import unreal，系统 Python 没有该模块。在官方 MCP 用最终表达式取 report，编辑器日志方式将 PRINT_JSON 设为 True。禁止将未知脚本直接传给执行接口。
- 默认调用 get_all_level_actors，会枚举全部已加载编辑器 Actor，后续只在前 400 中优先抽取灯光等对象，选中者优先于样本，总共返回至多 40 个。大图或目标明确时将 SELECTED_ONLY 设为 True，只查当前选择。组件和槽截断见返回标记。脏包只列各类前 24 个，缺项或异常视为未知。路径比 label 更可靠。状态 PARTIAL 表示范围有限。
- 首次接入可用一个已知网格、一盏灯、一个相机进行只读对照，检查场景路径、槽、强度、选择计数和截断标记。选中关卡 Actor 与 Content Browser 里选资产不同。脚本不检查隐式层加载、玩家可见性、有效光照、编译或实际帧率。属性读不到时查当前 stub 与专用工具，勿把空结果作零。

## 按材质路径深入检查

第一次盘点从目标组件的 materials 数组取槽位 path。需要检查时将脚本里的 `DETAIL_MATERIAL_PATH` 设为完整对象路径，保持该槽位于报告范围，再运行一次。只解析命中路径的第一份材质，避免自动加载整个库。返回的 material_detail 每类最多列出 16 个参数。对 MaterialInstanceConstant 尝试读取全局标量、矢量、纹理和 override，纹理另查 sRGB、压缩、LOD Group、虚拟纹理与流送设置。空值表示未知或未绑定。图层重名、静态开关、非参数贴图、未连接分支和运行时 MID 必须另查。默认返回 0 或 False 也需结合参数定义核实，不能自动据此改材质。

## 修改实例的最短可回滚路径

先取组件完整路径、槽名/索引、原覆盖数组和网格默认材质，区分显式覆盖与继承。检查 MI 的父链、参数类型、图层关联和共享引用。若仅需一处变化，创建或复用本任务专属 MIC 副本，先查 MaterialEditingLibrary 对应类型的 getter/setter 及 update 接口。保存原 override 是否存在和值，改副本一个参数后读回，检查编译，对目标组件单槽赋值。检查运行时是否又被构造脚本或 MID 覆盖。失败时恢复原覆盖状态，原来没有 override 的槽应回到继承状态。仅把同一材质对象显式赋回去可能改变后续继承行为。
