# 材质选型、搭图与排错

先从参考和实物推断加工方法、涂层、接触频率与尺度。保持时代、配色、明暗和维护水平。风格化可主动简化响应，清洁区域也要有可信倒角与装配。技术入口见 [08](08-ue-sources.md) 的材质部分，平台分支见 [13](13-render-paths.md)。

## 选型按四层判断

1. **Material Domain** 决定图的用途。Surface 用于表面，Deferred Decal 做投影，Light Function 调制灯，Volume 描述介质，Post Process 处理屏幕，User Interface 用于 UMG/Slate，Virtual Texture 与 RVT 工作流相关。按目标版本确认实际菜单、输出节点和接收路径。
2. **Blend Mode** 决定覆盖与合成。实体先试 Opaque，镂空用 Masked 与 Opacity Mask，核对裁切阈值和远距 mip。半透明用适配路径的 Translucent，测排序、深度、反射和叠层 overdraw。Additive 适合能量叠加，Modulate 做乘色，AlphaComposite 配预乘内容，AlphaHoldout 需兼容背景接收材质。检查 Substrate 下的具体混合模式，不能把所有选项自由组合。
3. **着色体系** 先看项目 Substrate 开关、GBuffer 和父材质根节点。UE 5.7 起新项目默认启用 Substrate，旧工程升级可保留原路径。启用后仍能遇到传统输入图。显式 Convert to Substrate 会永久改变该资产，不为微调转换共享图。
4. **使用方式与平台** 查静态/骨骼网格、ISM、Niagara、Landscape、两面、WPO、Nanite、材质 Usage、Feature Level 及目标 Shader Platform 的编译。用于脚步、摩擦、碰撞查询的 Physical Material 另查组件覆盖、简单/复杂碰撞和 Surface Type，视觉变化不能证明物理响应。

## 传统输入与专用模型

| 目标 | 候选模型 / 实现 | 首个验收动作 |
|---|---|---|
| 裸金属、漆面、石、木、塑料、橡胶 | Default Lit。裸导体反射色来自 Base Color，Metallic 通常 1。完整油漆、氧化物、非金属通常 0。混合区按覆盖率过渡 | 中性光下移动长条高光。先看形体和粗糙度，检查是否有可反射环境 |
| 车漆、带清漆木板 | Clear Coat，分开底材与清漆粗糙度，确需双层法线再查项目支持 | 看底层纹理与顶层高光是否独立，别把清漆当金属 |
| 蜡、皮肤、耳廓 | Subsurface、Preintegrated Skin 或 Subsurface Profile 依散射需求选择，核对 Profile 资产、遮罩、模型真实尺度 | 正侧逆光与远近景切换，避免脸像蜡或边缘发光 |
| 叶片、薄草 | Two Sided Foliage，按薄片设置 Two Sided 与 Masked，透射色独立控制 | 逆光、背面、风动边缘，查过绘与 WPO 阴影 |
| 织物、发丝、眼球 | Cloth 的绒毛响应，Hair 配合毛发切向与绑定，Eye 沿用匹配眼球几何、UV 和角膜设计的图 | 旋转侧光、检查变形与 LOD 切换。切勿只换下拉框 |
| 薄窗、带色玻璃 | 传统 Thin Translucent 常用 Translucent + Surface ForwardShading + Thin Translucent 输出。厚玻璃另测折射、法线、内外界面和背面 | 看掠射白高光、背景着色、重叠、夜景排序及相机穿越。材质的 Lighting Mode 与项目 Forward Renderer 是不同选项 |
| 水面 | Single Layer Water 配专用输出和适用的不透明或遮罩路径，另测水下、岸线和平台支持 | 水深变化、岸边交界与运动反射。薄湿地优先改地面响应 |
| 屏显、发光标记 | Unlit 适合无照明内容，仍受曝光与显示变换影响。实体外壳用 Lit，玻璃分层。Lit 也可接 Emissive | 明暗过渡下可读，发光小字不会变色块 |
| 多种着色模型同图 | From Material Expression 按有效模型选择，需要时才用 | 对照拆材质槽与合图的 shader、分支、绘制和维护成本 |

## Substrate 与复用策略

- 新图从单一 Slab BSDF 到 Front Material 开始，按材质参数化选漫反射、F0、粗糙度和法线。金属度工作流用对应转换节点，不能把 Metallic 直接接到 F0。保留项目已验证的专用 BSDF。
- 两种材质**并排分布**用 Horizontal Blend，例如露底和油漆。**上下覆盖**用 Vertical Layer，例如透明清漆叠在色漆上，核对厚度与透射。局部覆层可用 Coverage Weight。传统 Material Layers / Layer Blend 适合复用属性混合，混合属性不会自动产生光学分层。
- Blendable GBuffer 偏固定开销，Adaptive 可保留更丰富的层，但受平台、每像素 closure 数和字节预算限制。超限时可被简化，低档先试合并到一个响应或减少顶层。检查 Substrate 调试视图、目标平台材质统计和实际高光。5.9 的 Adaptive 路径使用 DBuffer 贴花。
- 先复用项目 Master → MIC 做静态变体。动态参数在运行期创建并缓存 MID，避免 Tick 内新建。全局天气可用 MPC，单物体差异看 Custom Primitive Data，ISM 看 Per Instance Custom Data。确认材料确实读取该数据，预留索引，避免共享参数误改整城。
- 模块按 opaque、玻璃、植被等家族拆。Material Function 复用微法线或遮罩逻辑，Static Switch 用于真正需要裁剪的分支，统计已用组合和编译负担。普通数值优先 Scalar/Vector，编译后用极值测试可见变化。

## 配方 A · 可移动列车门

下面都是自建参数与伪公式。先核实父图的同名参数、类型、所属层与连接，禁止照抄为 UE 属性。

1. 实测 UV0 和门扇尺寸，颜色贴图通常 sRGB，线性数据遮罩关闭 sRGB。先分通道看灰度，只有确认是 ORM 才用 R=AO、G=Roughness、B=Metallic。光泽度输入确认定义后才用 1−Gloss。Normal 选法线压缩与正确采样类型，在已知凸起上检查绿通道方向。
2. `E = saturate(EdgeMask * WearAmount * AllowedArea)`。先令 E 为 0 和 1 验证明暗两端。暴露层若为底漆，Metallic 仍为 0。若为裸钢，`Metallic = E`，`BaseColor = lerp(PaintColor * Tint, SteelColor, E)`。避免把照明与 AO 乘进底色。
3. `R = saturate(lerp(PaintR, SteelR, E) + (MicroMask - 0.5) * Variation)`。先用放大幅度验证方向，随后收至真实尺度。微法线用角度校正混合或项目法线函数，避免 RGB 相加。抛光金属约 0.1–0.3、哑光混凝土约 0.6–0.95 仅为对照球试值，实际依参考调整。介电 Specular 不用于调亮。
4. 接触区域用稳定模型 UV，开关门检查纹理滑动。只给试验 Actor 的目标槽指向新 MI。对照正面、掠射、开门、最远游戏距离，检查近景倒角、露底位置、高光闪烁和共享对象是否意外变化。

## 配方 B · 雨棚与湿地

`W = saturate(Wetness * ExposureMask * BasinMask)`，确认遮罩白色含义。用 W 混合干湿 Roughness，按材料吸水性调色，积水处减弱微法线。棚下保留干区，排水方向决定大形。真实深水与薄膜分离。用一组亮窗反射横移验证，先排除屏幕空间反射离屏消失，再改材质。叠水面、双层玻璃和雨粒时检查透明过绘。

## 纹理、几何与调试顺序

用已知尺寸的格纹检查拉伸，平铺纹理的近似密度为纹理宽度 × 横向 UV 周期 ÷ 实际米数。比较邻接物、最近镜头与目标 mip，低频色差、中频磨损、高频粗糙度分开。轮廓与接触边用真实几何、合理厚度和工艺尺度倒角，纹理无法弥补缺轮廓。镜头外减少高频。

从实际组件的有效材质槽追到 MI 和父图，检查 Construction Script、BeginPlay、Sequencer、MPC/MID 是否覆盖。看材质编译和 Output Log，再按路径用 Buffer Visualization 检查 Base Color、Metallic、Roughness、World Normal，Lighting Only / Detail Lighting 与 Lit 交叉验证。无对应缓冲视图时在隔离材质输出单通道。最后查 Shader Complexity、纹理驻留、GPU 实测和打包后的平台变体。
