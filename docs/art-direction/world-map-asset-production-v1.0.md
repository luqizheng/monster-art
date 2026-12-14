# MONSTER 世界地图基础美术资产生产规范 V1.0

**状态：** PROPOSED（生产规范草案；须经用户确认后成为正式基线）
**适用范围：** 世界地图地表、地貌、水体、植被、道路、聚落轮廓与地图装饰资产
**视觉权威：** `docs/art-direction/art-bible-v0.1.md`、`docs/decisions/visual-decisions.md`、对应专题章节
**生产权威：** `docs/art-direction/modular-asset-and-instancing-standard-v1.0.md`、资产元数据与审核发布规范
**目标引擎：** Godot 4.7.2 .NET/Mono（具体导入行为仍须在目标项目实测）

---

## 1. 目的与边界

本规范把已确认的世界地图视觉方向转化为可执行的地图资产生产流程，优先完成一块具有代表性的地图试点，验证 AI 生成、素材整理、资产登记、Godot 导入和地图组合的完整链路。

本规范不重新定义 MONSTER 的美术风格，不修改既有视觉决策，也不定义地理生成、生态、人口、经济、聚落演化或其他模拟规则。

### 1.1 必须遵守的视觉基线

- 世界地图为**纯 2D、正上方垂直 Top-down**。
- 支持连续平移和缩放；最大放大仅到完整城市地图细节。
- 不采用等距、斜视、透视、2.5D 或 3D 微缩沙盘。
- 视觉方向为奇幻写实、精致地图插画质感；普通区域写实，特殊区域才强化奇幻表现。
- 自然日光与昼夜变化属于整体环境表现；单张静态资产不得擅自定义运行时光照状态。
- 世界可读性优先，远景不得被高频细节和重复纹理淹没。
- 地理形态、植被、水体和聚落必须服从已存在的地理与专题设计，不得为了画面构图擅自创造模拟事实。

### 1.2 本规范的生产解释

用户已确认采用“方案 A：高清 2D 美术路线”。本任务将其落实为**高清 2D 地图资产生产路线**，不额外引入“风格化”这一新的风格定义；它不是卡通、低多边形或等距画风，也不覆盖上述已确认的奇幻写实、精致地图插画质感与正上方地图基线。

“地图优先”表示先完成地图环境资产试点，不表示此阶段冻结所有地图技术参数或批量生产完整世界。

## 2. 资产生产原则

1. **生产可复用资产，不生成整张不可拆分的最终地图。** 完整地图图像可用于风格探索、构图参考和试点验收，不作为默认运行时地图资产。
2. **按职责拆层。** 地表、地貌、水体、植被、道路、聚落和动态信息应能够独立替换或叠加。
3. **区分图像与世界数据。** AI 只生成视觉候选；地理位置、河流走向、地形高低、道路连接、聚落边界和模拟状态由游戏/模拟数据决定。
4. **基础资产优先。** 对高重复率自然物采用基础资产、组合资产和实例化；不要求所有对象拆到最小零件。
5. **细节服从缩放。** 每项资产都要在其目标观察尺度验收，不能只以原始大图判断质量。
6. **工具中立。** Meowa 可作为候选生成工具，但提示词、元数据、源文件和正式资产不得依赖某个平台专有格式或在线链接。
7. **候选不等于正式资产。** AI 输出默认进入 source/working 生命周期，完成视觉审核、技术审核和真人批准前不得进入正式游戏交付。

## 3. 地图资产分层

| 层级 | 资产类别 | 典型内容 | 建议生产方式 |
|---|---|---|---|
| 地表底层 | Surface | 草地、泥土、沙地、裸岩、雪地等地表外观 | 可平铺纹理、地表块或经处理的区域纹理 |
| 地貌表现 | Landform | 山脊、丘陵、峡谷、岩壁、山麓、坡地 | 以地图形态/数据为基础，AI 提供纹理与视觉参考，必要时制作可复用叠加素材 |
| 水体表现 | Water | 海岸、河流、湖泊、浅滩、湿地、瀑布 | 水体路径与边界由地理数据驱动；AI 主要提供材质、岸边细节与装饰候选 |
| 植被基础 | Vegetation | 单株树、灌木、草丛、岩边植物、农作物视觉资产 | 透明背景顶视精灵、有限变体、组合群落 |
| 植被组合 | Biome Assemblies | 森林群落、林缘、河岸植被、草灌混生区 | 基础植被按生态专题和规则组合；必要时制作经过审核的组合图层 |
| 交通网络 | Routes | 道路、小径、桥梁、渡口、港口连接 | 路径几何由游戏数据/渲染生成；AI 可提供材质与节点装饰，不负责决定连通关系 |
| 人类活动 | Human Footprint | 农田、开垦地、伐木空地、采石场、聚落边缘 | 与地理/模拟状态绑定的图层或独立对象 |
| 地标与装饰 | Landmarks & Props | 遗迹、石堆、路标、孤树、特殊地标 | 顶视透明精灵或独立组合资产 |
| 地图信息 | Map Overlays | 势力边界、区域标记、事件标记、路线与群体标记 | 优先由游戏运行时绘制，不把动态数据烘焙进静态图片 |

以上是生产分类，不代表必须为每一行创建独立目录或资源类型。按真实资产逐步建立目录，禁止为“完整性”提前创建大量空目录。

## 4. 视角、构图与画面约束

### 4.1 顶视规则

- 画面观察方向必须垂直于地面，呈现正上方俯视。
- 不出现可见地平线、建筑正立面、屋顶侧面、透视消失点或等距立面。
- 允许通过颜色、纹理、遮挡和自然阴影表达地表层次，但不得使用会造成斜视/微缩沙盘错觉的长侧面投影。
- 树冠、岩石、建筑屋顶等对象应以顶视轮廓为主；任何单体对象都应能自然放置在正上方地图中。
- 建筑与地标的顶视轮廓必须服从 Art Bible 和人类建筑专题；不得用 3/4 视角建筑图代替顶视地图资产。

### 4.2 构图类型

每项生成任务必须明确属于以下一种或多种：

- **Tile / Surface Patch：** 用于重复铺设的地表纹理或地表块。要求边缘可无缝衔接，或明确标注不可平铺。
- **Isolated Sprite：** 单个树木、岩石、装饰、建筑顶视图等，要求透明背景和清晰地面锚点。
- **Cluster / Assembly：** 森林群落、灌木带、岩石群等组合对象；需避免明显矩形画布边界，且不得替代底层地理数据。
- **Material / Reference Sheet：** 材质、颜色、纹理或风格参考，不直接作为运行时资产。
- **Full Map Concept：** 完整地图概念图，仅用于风格探索、布局讨论和验收对照；不得默认登记为可运行的完整地图资产。

### 4.3 透明背景与阴影

- Isolated Sprite 应使用真实 Alpha 透明通道，不得用白色/棋盘格伪装透明。
- 透明边缘不得有明显白边、黑边、色溢或残留背景。
- 资产若包含阴影，必须标明阴影是图像内烘焙还是由游戏运行时产生；同一资产族不得无意混用。
- 对需要动态昼夜光照的对象，优先避免把强方向性日光阴影烘焙进基础精灵。
- Tile/Surface Patch 不要求透明背景；按其实际拼接方式定义边缘。

## 5. 尺度、分辨率与缩放验收

当前不冻结统一像素尺寸、世界单位、纹理密度或 Zoom 阈值。这些数值必须结合 `monster` 的真实相机、地图坐标和目标屏幕尺寸测试后决定。

每项资产 brief 至少记录：

- 预期用途（Tile / Sprite / Cluster / Reference）；
- 目标观察层级（世界总览 / 区域 / 最大城市地图细节）；
- 在目标观察层级下的预期屏幕占比或相对尺度（若尚无数值则标记 OPEN）；
- 是否需要透明通道；
- 是否需要无缝平铺；
- 是否包含烘焙阴影；
- 允许的旋转、镜像、缩放和颜色变体。

验收至少包含：

1. 原始尺寸检查；
2. 实际游戏目标显示尺寸检查；
3. 缩小到区域/世界视角后的轮廓与色块可读性；
4. 放大到最大地图视角后的边缘、细节和重复痕迹；
5. 与相邻地表、道路、水体和其他对象的组合检查。

不得因为原图精细就默认其适合所有缩放层级。必要时为不同观察层级准备不同简化版本，但具体 LOD 方案由 Godot 原型验证决定。

## 6. 拼接、重复与自然分布

### 6.1 可平铺地表

- 可平铺纹理必须通过边缘连续性检查，横向、纵向及四角拼接均不得出现明显接缝。
- 不允许把带有独特石块、树木、建筑或明显方向性构图的图片误登记为通用地表纹理。
- 应准备有限的色调/纹理变体，通过受控混合降低重复感。
- 地表纹理不能代替地貌高度、地理边界或生态分布数据。

### 6.2 独立对象与群落

- 树木、岩石和装饰资产应具有可辨识的外轮廓及地面锚点。
- 允许在资产约束范围内进行旋转、镜像和有限缩放；镜像不得破坏有方向意义的对象。
- 同一对象不得通过无限随机缩放制造变化；应优先使用经过审核的形态变体。
- 群落组合应包含疏密变化、自然缺口和边缘过渡，避免规则网格、等距排列和明显复制图案。
- 森林、草地、湿地、山地等群落应遵守 5.22–5.31 自然环境专题，不能只通过颜色替换伪造生态差异。

### 6.3 路径与水系

河流、海岸、湖泊边界、道路和桥梁具有空间连通意义。AI 生成图像不得作为其真实拓扑、路径坐标或连通关系的权威来源。建议由地图数据和游戏渲染系统确定路径，再使用经审核的边缘纹理、岸边植被、桥梁/渡口对象和局部装饰增强表现。

## 7. 与现有 Art Bible 和专题章节的关系

地图生产任务必须按资产类别引用现有专题，不得把所有规则重复复制进单项 Prompt。

至少核对：

- 世界镜头与整体风格：Art Bible 1、2、5、6、7 节；VIS-017。
- 河流、湖泊、海岸、浅滩和湿地：专题 5.29。
- 山脉、岩石、峡谷和地表：专题 5.30。
- 森林、树木、灌木、草本和植被群落：专题 5.31。
- 季节与天气：专题 5.26、5.27。
- 村庄生活与自然环境：专题 5.22–5.25、5.28（按任务相关性引用）。
- 村庄、道路、农田、建筑和人类活动：对应 5.1–5.21 专题。
- 模块化、组合与实例化：`modular-asset-and-instancing-standard-v1.0.md`。

如果专题未定义具体物种、地理参数或文化事实，Prompt 应明确留白，不得让生成模型自行把猜测变成世界设定。

## 8. AI 生成 Prompt 结构

每项地图资产生成任务按以下结构组合：

1. 全局风格核心：`MONSTER-GLOBAL-STYLE@1.0.0`。
2. 通用负向约束：`MONSTER-NEGATIVE-BASE@1.0.0`。
3. 本规范及对应 Art Bible/专题章节。
4. 资产 brief：资产 ID（如已分配）、类别、地域/气候（仅限已定义事实）、观察层级、构图类型。
5. 输出要求：画布比例/尺寸（按试点任务填写）、透明背景/无缝要求、阴影策略、变体数量。
6. 工具适配层：仅转换工具要求的参数和输入格式，不得改变视觉内容。

### 8.1 通用地图资产 Prompt 模板

以下为工具中立的任务模板，必须替换方括号内容后使用：

```text
Create a MONSTER world-map art candidate.

VISUAL AUTHORITY:
Follow the MONSTER confirmed visual baseline: grounded fantasy realism, refined high-definition map illustration, strict 2D vertical top-down orthographic view. The camera looks straight down at the ground. Preserve believable natural materials, coherent geography, restrained ordinary-region fantasy treatment, and clear map-scale readability.

ASSET BRIEF:
- Asset name / ID: [name and stable ID, if assigned]
- Asset category: [surface / landform / water detail / vegetation / route detail / landmark / other]
- Composition type: [tile / isolated sprite / cluster / material reference / full-map concept]
- Geographic or ecological context: [only confirmed facts; otherwise leave unspecified]
- Target observation level: [world overview / region / maximum city-map detail]
- Required recognizable features: [list]
- Allowed variants: [list or none]

CAMERA AND COMPOSITION:
Strict vertical top-down view, no perspective, no isometric projection, no oblique camera, no visible horizon, no side elevation, no 2.5D or 3D diorama presentation. [Add composition-specific requirements.]

MATERIAL AND LIGHT:
Use believable natural material appearance and restrained, coherent color relationships. Do not bake strong directional shadows into reusable sprites unless explicitly requested. [Specify the intended lighting state if the asset is a lighting-specific reference.]

OUTPUT:
[Specify canvas dimensions/aspect ratio after the pilot defines them.]
[Specify true transparent alpha / seamless edges / isolated object / cluster boundary.]
Keep the asset readable at its intended in-game display size. Do not add labels, UI, text, watermarks, borders, or unrelated objects.

DESIGN SAFETY:
Do not invent geography, waterways, ecological facts, buildings, settlements, history, symbols, or simulation states that are not present in the brief or cited design references. If a detail is unspecified, keep it visually neutral rather than asserting new world lore.
```

### 8.2 工具适配原则

- Prompt 正文保持工具中立；Meowa、其他图像模型或人工绘制流程均可消费同一份设计 brief。
- 工具适配记录 provider、模型/版本（如可获取）、生成日期、参数、seed（如可获取）、原始任务 ID 和输出文件。
- 不得虚构工具不提供的 seed、模型版本或参数；未知字段留空。
- 工具特有的画布比例、风格预设、透明背景选项和输出限制写在生成记录/adapter，不得反向改变全局风格。
- 不把在线项目链接作为正式资产文件；下载并保存真实输出文件后才可登记文件元数据。

## 9. Meowa 试用与工具评估

Meowa（https://meowa.ai/）作为候选图像生成工具进行小规模验证，不设为唯一供应商，也不预设其输出自动符合 MONSTER 生产要求。

### 9.1 首轮试用任务

先选择少量代表性任务，覆盖不同生成难点：

1. **地表 Tile：** 一种基础草地或泥土地表，重点验证边缘无缝能力与纹理重复。
2. **孤立 Sprite：** 一棵顶视树或一块岩石，重点验证正上方视角、透明 Alpha 和边缘质量。
3. **Cluster：** 一小片不规则森林群落，重点验证自然疏密、边缘过渡和可复用性。
4. **水体/路径细节：** 河岸或道路边缘局部，重点验证其能否作为数据驱动路径的视觉装饰，而非生成错误拓扑。
5. **Full Map Concept：** 一张小型区域地图，仅作为风格一致性和层级可读性参考，不登记为正式运行时资产。

### 9.2 评估维度

| 维度 | 检查内容 |
|---|---|
| 视觉一致性 | 是否符合 Art Bible、VIS-017 和相关专题 |
| 视角正确性 | 是否严格正上方，无斜视/等距/透视 |
| 可用性 | 是否能拆分、裁切、透明化、平铺或组合 |
| 可读性 | 在目标缩放层级是否清晰，远景是否产生噪声 |
| 可控性 | 能否稳定复现同一风格、尺度和材质方向 |
| 可编辑性 | 输出能否下载、处理并保留源文件 |
| 来源追溯 | 是否能记录模型、版本、参数和生成时间 |
| 授权风险 | 商业用途、输出权利、用户输入权利、第三方素材和服务条款是否清晰 |
| 成本效率 | 生成成本、失败率、人工修复时间和可用候选比例 |

不得仅凭平台宣传或单张成功图片判定工具适合批量生产。应保存实际试用结果和人工修复记录后再作判断。

### 9.3 授权检查

在将 Meowa 生成内容用于商业发行前，应由项目负责人核对当时有效的服务条款、套餐限制、输出使用权、第三方权利、内容审核政策、隐私与训练条款，以及取消订阅后的权利持续性。未核对前，生成结果仅作为内部候选，不视为已完成商业授权审查。

## 10. 首轮地图试点范围

首轮目标是完成一个小型、可在 Godot 中组合的地图区域，不追求完整大陆，也不把所有类别一次做完。

### 10.1 建议候选内容

| 顺序 | 类别 | 试点内容 | 主要验证目标 |
|---|---|---|---|
| P0 | 地表 | 草地、泥土、裸岩（先选 1–2 类） | 平铺、边缘、色彩层次 |
| P0 | 植被 | 树木、灌木、草丛（各少量变体） | 顶视、透明、锚点、自然组合 |
| P0 | 地貌 | 丘陵/山地的顶视表现样例 | 与地理轮廓匹配，不形成斜视侧面 |
| P1 | 水体 | 河岸、湖岸局部视觉资产 | 数据驱动路径与装饰分离 |
| P1 | 人类活动 | 一段道路、少量农田边缘 | 路径连通与地表层次 |
| P1 | 聚落 | 小型村庄地图轮廓或建筑群 | 与已有村庄建筑专题一致 |
| P2 | 地标 | 一处遗迹或自然地标 | 特殊对象的独立识别 |

这是建议顺序，不是已确认的游戏内容清单。实际试点只需选出能验证资产链路的最小组合；不要因为表格列出某项就提前创造模拟设定。

### 10.2 试点交付物

- 一份有明确设计引用的地图试点 brief；
- 少量原始生成候选及完整生成记录；
- 经人工筛选的 working 文件；
- 一张由候选资产组合而成的试点地图预览；
- 一份视觉审核与技术审核记录；
- 一份在目标 Godot 项目中导入和显示的验证报告；
- 若尚未完成真人批准，则资产清单保持空或仅按 Schema 允许的真实生命周期记录，不创建虚构 approved 资产或 Release。

## 11. Godot 验收要求

本仓库交付美术文件与资产结构说明；地图渲染、节点、材质、地理数据绑定、路径绘制、LOD 和运行时装配由 `monster` 仓库负责。

Godot 试点至少检查：

- 目标项目版本与当前 `project.godot` 基线一致；
- PNG、Alpha、过滤、mipmap 和导入设置在目标项目中显示正确；
- Tile 横纵拼接无明显接缝；
- Sprite 锚点、透明边缘和缩放后轮廓正确；
- Cluster 与地表、水体、道路和其他对象组合自然；
- 不同缩放级别能够按 VIS-017 保持可读；
- 没有把地图图片当成模拟数据，也没有让渲染对象数量冒充人口数量；
- 记录真实场景、目标设备、引擎版本、导入结果和观察证据。

未在目标 Godot 项目中实际导入验证的资产，不得标记为 `integrated` 或 `verified`。

## 12. 资产登记与发布

- 资产 ID 遵循 `docs/asset-management/asset-metadata-v1.md`。
- 源稿进入 `assets/source/{asset-id}/`；处理中间稿进入 `assets/working/{asset-id}/`；审核通过的权威文件进入 `assets/approved/{asset-id}/`；预览进入 `assets/previews/{asset-id}/`。
- 资产清单只记录真实存在的资产，不登记虚构尺寸、哈希、生成参数或审核身份。
- Prompt 必须固定引用 ID 与版本；本模板文件的路径不能代替 Prompt 版本记录。
- 视觉审核、技术审核和真人批准遵循 `docs/asset-management/review-version-release-v1.md`。
- 发布与 Godot 交付遵循现有 Release、打包和 Godot 接入规范。
- 不因完成地图试点而自动创建 Release；正式发布仍须真人签署。

## 13. 状态边界与待验证项

### 本规范明确继承的 CONFIRMED

- VIS-017：纯 2D 正上方 Top-down 世界地图与缩放边界。
- Art Bible：奇幻写实、精致地图插画质感、自然日光、普通/特殊区域表现分层。
- 5.26–5.31 等已确认自然环境专题中与具体任务相关的视觉规则。
- AI 输出必须经过审核和真人批准才可成为正式资产。

### 本规范提出的 PROPOSED

- 地图资产按 Tile、Sprite、Cluster、Reference 等构图类型管理。
- 首轮以地表、植被、地貌样例为最小试点，再扩展水体、道路和聚落。
- 河流、道路和动态地图信息由数据/运行时确定拓扑，AI 只提供视觉素材。
- Meowa 作为候选工具进行小规模对照测试。

### OPEN / 待验证

- 世界单位、像素密度、各缩放级别的屏幕尺寸和纹理分辨率；
- 地表 Tile 的具体尺寸、混合边缘方案与图集组织；
- Godot 纹理过滤、mipmap、压缩和导入参数；
- 远中近景的资产简化方式、切换阈值和加载策略；
- 每屏资产数量、显存、CPU/GPU 时间和帧率预算；
- Meowa 对严格顶视、透明 Alpha、无缝纹理和风格复现的实际成功率；
- Meowa 商业授权条款的项目级核验结论；
- 地理数据与美术图层之间的最终接口。

任何 OPEN 项不得通过 Prompt 或单次生成结果被悄悄定案。

## 14. 后续执行顺序

1. 用户审阅并确认本规范的生产方向。
2. 创建首轮地图试点 brief，引用 Art Bible、VIS-017、5.29–5.31 等适用章节。
3. 使用 Meowa 和至少一个可替换的生成方式进行小样对照（若可用）。
4. 记录源稿、参数和人工处理成本；不将候选稿登记为正式资产。
5. 选出最小素材组合，在 Godot 目标项目中进行真实场景验证。
6. 根据试点结果修订尺寸、拼接、锚点、导入与性能规范。
7. 通过视觉审核、技术审核和真人批准后，再登记正式资产并规划 Release。

---

**本规范的成功标准不是生成一张漂亮的地图，而是证明 MONSTER 能够持续生产、复用、组合、验证和追溯符合既定视觉基线的地图资产。**
