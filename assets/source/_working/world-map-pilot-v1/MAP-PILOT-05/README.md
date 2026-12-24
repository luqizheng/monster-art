# MAP-PILOT-05 — 地图模块化素材候选（自然单体 + 农田地块）

状态：**候选稿（CANDIDATE），未经过任何真人视觉/技术审核，禁止进入正式资产或游戏交付。** 三轮共 24 张原始候选全部为源稿，等待人工评审与方向修正。

> 方向记录：用户提出成品需接近 demo 参考图的手绘奇幻地图观感（约 90% 相似度）。地形、路网、农田、水文和模拟 footprint 以 **VIS-017/VIS-019** 的 2D 正俯视数据口径为准；建筑、树木等立体表现对象按 **VIS-019** 采用 3/4 鸟瞰口径：**建筑（房屋）自 2026-12-21 起为约偏离垂直 40°**（用户确认，原 31°），**树木/植被精灵暂仍为 31°**（是否统一为 40° 为 OPEN）。demo 同时作为氛围、配色、尺度和建筑立面参考。
>
> **路线决策（VIS-018，已确认）：** MONSTER 世界地图主路线为 **P4 程序化地形 + 手绘贴图**——程序决定地形结构，审核过的贴图决定地表视觉，渲染系统保证整体一致性；P2 风格化底模、P3 ControlNet 保留为辅助实验，风格 LoRA 不再承担地形结构生成。路线确定不构成现有贴图/模型的批准，许可复核与真人美术验收仍是独立门禁。

接续 MAP-PILOT-03/04 草地贴图线：那一轮解决的是连续草地地表；本轮按 demo 地图的图层拆解，尝试第一批**可复用基础素材**——孤树、岩石堆（单体精灵）与麦田、青绿作物田（地块贴图）。

## 与已确认决策的对齐

- **VIS-017 + VIS-019**：地形与模拟 footprint 为 2D 正上方 Top-down 数据口径，不采用全图等距/自由 3D 相机；建筑、树木等立体精灵采用 3/4 鸟瞰表现（建筑 40°［2026-12-21 用户确认，原 31°］，植被暂 31°）。早期地表/地形工作流按正俯视 mask 书写；p2z9/p2z10 的无立面屋顶图元只是布局探针，后续房屋需补南侧立面、接触锚点和统一阴影。
- **5.30 / 5.31**：岩石、树木只做通用温带外观；树种、石种、地域植被目录仍属 OPEN，提示词未发明物种名称。
- 本轮不注册 `manifests/assets.yaml`，不生成 Release；Godot 仅做独立 harness 观感验证（见下），不等于引擎导入通过。

## 生成环境（可复现）

- **统一 AI 生图地址：`http://10.1.1.200:8188`**（2026-12-18 只读请求 `/system_stats` 确认在线：ComfyUI 0.42.1、RTX 5070 12GB，当时可用显存约 5.0GB）；后续 AI 候选生成与 `harness/submit_candidates*.py` 均使用该地址。p2y–p2z6 的水面/岸带/桥为 Godot 程序化探针，不属于 ComfyUI 生成。
- ComfyUI 0.42.1 @ 10.1.1.200:8188，RTX 5070 12GB；底模 `sd_xl_base_1.0.safetensors`；已装候选 LoRA `dnd-battlemaps-sdxl-base10-fp16.safetensors`（P1，待评审）与 `watercolor-style-sdxl-apache20.safetensors`（P2.1 水彩探针，待评审）；安装明细见 `outputs/model-install-records.json`
- R1–R3 基准：1024×1024 / batch 1 / steps 28 / cfg 6.5 / dpmpp_2m / karras / denoise 1.0；未使用 ControlNet。R4 叠加 P1 LoRA：steps 32 / cfg 5.0，其余采样口径不变（参数见 MODEL-PLAN.md §3 P1）
- R1 提示词：`MONSTER-TOP-DOWN-NATURE-SPRITE@1.0.0`、`MONSTER-CROP-FIELD-PLOT-TEXTURE@1.0.0`
- R2 提示词：同上 ID `@1.1.0`（按 R1 reject 结论收紧视角/背景/表面语汇）
- R3 提示词：`MONSTER-CROP-FIELD-PLOT-TEXTURE@1.2.0`（麦田/青绿作物）、`MONSTER-ROCKY-GROUND-TEXTURE@1.0.0`（裸岩地表，新提出类别）；树单体本轮不跑种子
- R4 提示词：沿用 R3 版本（1.2.0 / 1.0.0），未改提示词文本；LoRA 属工具适配层
- 工作流：[workflows/](workflows/)（`wf-<变体>[-r2|-r3|-r4]-<seed>.json`，含逐字提示词、seed 与 LoRA 记录）
- 脚本：[harness/build_workflows.py](harness/build_workflows.py)、[harness/build_workflows_r2.py](harness/build_workflows_r2.py)、[harness/build_workflows_r3.py](harness/build_workflows_r3.py)、[harness/build_workflows_r4.py](harness/build_workflows_r4.py)、[harness/submit_candidates.py](harness/submit_candidates.py)、[harness/submit_candidates_r2.py](harness/submit_candidates_r2.py)、[harness/submit_candidates_r3.py](harness/submit_candidates_r3.py)、[harness/submit_candidates_r4.py](harness/submit_candidates_r4.py)
- 哈希与服务 prompt_id：[outputs/generation-records.json](outputs/generation-records.json)（R1）、[outputs/generation-records-r2.json](outputs/generation-records-r2.json)（R2）、[outputs/generation-records-r3.json](outputs/generation-records-r3.json)（R3）、[outputs/generation-records-r4.json](outputs/generation-records-r4.json)（R4）、[outputs/generation-records-r5.json](outputs/generation-records-r5.json)（R5）、[outputs/generation-records-r6.json](outputs/generation-records-r6.json)（R6）

## R1 候选（提示词 1.0.0，未评审）

| 文件 | Seed | 变体 | 字节 / SHA-256 前缀 | 目检结论（AI 初筛） |
|---|---|---|---|---|
| [nature-tree-a-20261241](outputs/nature-tree-a-20261241-1024.png) | 20261241 | TREE-A | 1,660,022 / `da69b264…3039a6` | **视图不通过**：近俯视但偏 3/4，树干与根系外露过多；树冠内有透白孔洞，去底会碎。手绘语言可用。 |
| [nature-tree-a-20261242](outputs/nature-tree-a-20261242-1024.png) | 20261242 | TREE-A | 1,586,557 / `3aa26ada…15` | **视图不通过**：正面 3/4 英雄树视角，带草地基线与白色圆形底衬，非俯视精灵。 |
| [nature-rock-a-20261243](outputs/nature-rock-a-20261243-1024.png) | 20261243 | ROCK-A | 1,581,381 / `1563d30e…36f` | **不成组**：满屏散石 + 深绿缝隙，读作岩石散点/铺装纹理，不是单一紧凑石堆；底色非统一灰。 |
| [nature-rock-a-20261244](outputs/nature-rock-a-20261244-1024.png) | 20261244 | ROCK-A | 1,853,578 / `89107861…709` | **不成组**：石块密铺成石墙/铺路纹理，黑色缝隙满布；不符合单体精灵简报。 |
| [field-wheat-a-20261245](outputs/field-wheat-a-20261245-1024.png) | 20261245 | WHEAT-A | 1,783,964 / `370cdb0b…2d` | **部分方向成立**：俯视垄行走向正确；但色调偏统一橙棕、偏写实秸秆质感，画面中部混入小捆/篮状杂物。 |
| [field-wheat-a-20261246](outputs/field-wheat-a-20261246-1024.png) | 20261246 | WHEAT-A | 1,677,350 / `d44481c6…ec` | **不通过**：两组垄向交汇，质感接近木板条，色彩单调。 |
| [field-green-a-20261247](outputs/field-green-a-20261247-1024.png) | 20261247 | GREEN-CROP-A | 1,786,276 / `7eb27952…b9e3` | **退化为场景**：带田块边界、篱笆线与分区网格的航拍农田地图。 |
| [field-green-a-20261248](outputs/field-green-a-20261248-1024.png) | 20261248 | GREEN-CROP-A | 1,584,808 / `4e7d42fc…879b487a` | **退化为场景**：路网/田块网格铺满，四周带暗角边框。 |

## R2 候选（提示词 1.1.0，未评审）

| 文件 | Seed | 变体 | 字节 / SHA-256 前缀 | 目检结论（AI 初筛） |
|---|---|---|---|---|
| [nature-tree-a-r2-20261251](outputs/nature-tree-a-r2-20261251-1024.png) | 20261251 | TREE-A | 1,262,975 / `9510df0e…19e57e` | **不通过**：树冠更接近俯视，但枝干仍外露；底部残留伪建筑蓝图/文字面板，轮廓未封闭。 |
| [nature-tree-a-r2-20261252](outputs/nature-tree-a-r2-20261252-1024.png) | 20261252 | TREE-A | 1,785,292 / `5991b908…19da47a` | **不通过**：退化为多树森林冠层 + 地图网格，不是单体。 |
| [nature-rock-a-r2-20261253](outputs/nature-rock-a-r2-20261253-1024.png) | 20261253 | ROCK-A | 1,830,266 / `c23e64cb…85b04a` | **不成组**：碎石土地表铺满，可另作岩石地表变体评估。 |
| [nature-rock-a-r2-20261254](outputs/nature-rock-a-r2-20261254-1024.png) | 20261254 | ROCK-A | 1,816,552 / `625a3092…62837` | **不成组**：同上，读作岩石地表而非单体石堆。 |
| [field-wheat-a-r2-20261255](outputs/field-wheat-a-r2-20261255-1024.png) | 20261255 | WHEAT-A | 1,805,445 / `c704e2bb…0ce5438c` | **部分成立**：垄行与单一表面成立，无杂物；绿色残秆条带重复规律明显，质感偏写实秸秆。 |
| [field-wheat-a-r2-20261256](outputs/field-wheat-a-r2-20261256-1024.png) | 20261256 | WHEAT-A | 1,809,689 / `1f7d0e53…fec8908` | **部分成立**：垄行成立，两组垄向交汇，干秸秆质感，层次不足。 |
| [field-green-a-r2-20261257](outputs/field-green-a-r2-20261257-1024.png) | 20261257 | GREEN-CROP-A | 1,566,766 / `4c5bf3fd…caeef3f` | **不通过**：抬升苗床/田块网格 + 浅色路网铺满，非单一作物表面。 |
| [field-green-a-r2-20261258](outputs/field-green-a-r2-20261258-1024.png) | 20261258 | GREEN-CROP-A | 1,955,394 / `9a0a3f4d…7facfd` | **不通过**：迷宫式路网网格铺满画面。 |

## R3 候选（麦田/青绿 1.2.0，裸岩地表 1.0.0，未评审）

| 文件 | Seed | 变体 | 字节 / SHA-256 前缀 | 目检结论（AI 初筛） |
|---|---|---|---|---|
| [field-wheat-a-r3-20261261](outputs/field-wheat-a-r3-20261261-1024.png) | 20261261 | WHEAT-A | 1,753,507 / `829ec2b5…` | **不通过**：垄行节奏丢失，碎木/土黄斑驳，非麦田。 |
| [field-wheat-a-r3-20261262](outputs/field-wheat-a-r3-20261262-1024.png) | 20261262 | WHEAT-A | 2,031,192 / `fc74e43c…` | **不通过**：干碎秆过密铺满，无垄行；写实干草质感。 |
| [field-wheat-a-r3-20261263](outputs/field-wheat-a-r3-20261263-1024.png) | 20261263 | WHEAT-A | 2,067,332 / `e6a880a8…` | **不通过**：斜向细秆单调棕调，无作物层次。 |
| [field-wheat-a-r3-20261264](outputs/field-wheat-a-r3-20261264-1024.png) | 20261264 | WHEAT-A | 1,864,119 / `387a80db…` | **不通过**：干麦叶密集，垄行不可辨。 |
| [nature-rock-ground-a-r3-20261265](outputs/nature-rock-ground-a-r3-20261265-1024.png) | 20261265 | ROCK-GROUND-A | 1,798,471 / `e8ac8acf…` | **另议**：读作干裂旱地/泥板裂纹，不是碎石堆；可作干裂地表变体再评估。 |
| [nature-rock-ground-a-r3-20261266](outputs/nature-rock-ground-a-r3-20261266-1024.png) | 20261266 | ROCK-GROUND-A | 1,857,290 / `8bc74bf4…` | **另议**：同上，干裂泥板网络，石缝过深过黑。 |
| [field-green-a-r3-20261267](outputs/field-green-a-r3-20261267-1024.png) | 20261267 | GREEN-CROP-A | 1,676,137 / `378fda56…` | **部分成立**：田块网格/路网先验被压住；表面斑驳噪声、接缝明显，作物身份弱，偏灰橄榄绿。 |
| [field-green-a-r3-20261268](outputs/field-green-a-r3-20261268-1024.png) | 20261268 | GREEN-CROP-A | 1,370,414 / `8183dc14…` | **不通过**：方块田格+路网+暗角边框，退回场景。 |

## R4 候选（SDXL Base + P1 候选 LoRA，未评审）

R4 提示词版本未变（麦田/青绿 1.2.0，裸岩地表 1.0.0），仅在工具层叠加 P1 LoRA（权重 0.8，CFG 5.0，steps 32）。LoRA 选型与许可待真人复核。

| 文件 | Seed | 变体 | 字节 / SHA-256 前缀 | 目检结论（AI 初筛） |
|---|---|---|---|---|
| [field-wheat-a-r4-20261271](outputs/field-wheat-a-r4-20261271-1024.png) | 20261271 | WHEAT-A | 2,038,343 / `145cfe0a…` | **不通过**：麦穗密铺成近景旋流，无作物垄行节奏；色调单一金棕。 |
| [field-wheat-a-r4-20261272](outputs/field-wheat-a-r4-20261272-1024.png) | 20261272 | WHEAT-A | 1,769,697 / `0586156e…` | **不通过**：麦穗丢失，单调赭色噪点表面。 |
| [field-wheat-a-r4-20261273](outputs/field-wheat-a-r4-20261273-1024.png) | 20261273 | WHEAT-A | 1,969,456 / `eea8ee5e…` | **不通过**：干秆杂乱，无作物身份。 |
| [field-wheat-a-r4-20261274](outputs/field-wheat-a-r4-20261274-1024.png) | 20261274 | WHEAT-A | 1,765,725 / `e918e61f…` | **另议**：麦穗密铺竖列、穗形可读，但高度重复且为近景特写。 |
| [nature-rock-ground-a-r4-20261275](outputs/nature-rock-ground-a-r4-20261275-1024.png) | 20261275 | ROCK-GROUND-A | 1,767,291 / `936e4e3a…` | **另议**：干裂石板裂纹马赛克，非紧凑石堆；可作干裂地表变体。 |
| [nature-rock-ground-a-r4-20261276](outputs/nature-rock-ground-a-r4-20261276-1024.png) | 20261276 | ROCK-GROUND-A | 1,934,958 / `ed2df27e…` | **另议**：同上，干裂石板网络方向。 |
| [field-green-a-r4-20261277](outputs/field-green-a-r4-20261277-1024.png) | 20261277 | GREEN-CROP-A | 1,601,637 / `9a39196c…` | **不通过**：退回方格村落/战棋地图（地块、路网、林木、石块、水塘）。 |
| [field-green-a-r4-20261278](outputs/field-green-a-r4-20261278-1024.png) | 20261278 | GREEN-CROP-A | 1,589,955 / `285526c1…` | **不通过**：方格堡寨地图，带水塘与林木，非单一作物表面。 |

## R5 候选（LoRA 权重隔离扫描，未评审）

R5 同 seed、同采样口径（steps 32 / cfg 5.0 / 1024²）对照三条件：裸 Base（无 LoRA）、P1 LoRA 0.6、R4 已归档的 LoRA 0.8；每类地形 1 个 seed，共 6 张新候选。

| 文件 | Seed | 条件 | 类别 | 目检结论（AI 初筛） |
|---|---|---|---|---|
| [field-wheat-a-r5-base-20261271](outputs/field-wheat-a-r5-base-20261271-1024.png) | 20261271 | 裸 Base | 麦田 | 密穗近景旋流，无垄行节奏；与 0.6/0.8 近一致 |
| [field-wheat-a-r5-lora06-20261271](outputs/field-wheat-a-r5-lora06-20261271-1024.png) | 20261271 | LoRA 0.6 | 麦田 | 同上，LoRA 0.6 未改变麦田先验 |
| [nature-rock-ground-a-r5-base-20261275](outputs/nature-rock-ground-a-r5-base-20261275-1024.png) | 20261275 | 裸 Base | 裸岩地表 | 干裂石板裂纹马赛克；与 0.6/0.8 近一致 |
| [nature-rock-ground-a-r5-lora06-20261275](outputs/nature-rock-ground-a-r5-lora06-20261275-1024.png) | 20261275 | LoRA 0.6 | 裸岩地表 | 同上，裂纹网络方向未变 |
| [field-green-a-r5-base-20261277](outputs/field-green-a-r5-base-20261277-1024.png) | 20261277 | 裸 Base | 青绿作物 | 方格战棋/村落地块；与 0.6/0.8 近一致 |
| [field-green-a-r5-lora06-20261277](outputs/field-green-a-r5-lora06-20261277-1024.png) | 20261277 | LoRA 0.6 | 青绿作物 | 同上，网格先验未被压制 |

**R5 结论：** 0.6–0.8 权重区间内 LoRA 对画面影响很弱，三类地表问题在裸 Base 上同样出现；**继续调 LoRA 权重已无收益**，问题来自 SDXL Base 先验与提示词语汇，不是 LoRA 强度。R5 未另起 Godot harness（与 R4 代表候选近重复，平铺结论沿用 R4）。

## R6 候选（裸 Base + 水彩风格 LoRA 1.0，未评审）

R6 为 P2.1 轻量风格探针：裸 SDXL Base 叠加 ostris 水彩 LoRA（apache-2.0，候选，许可仍待真人/法务复核），无触发词；提示词文本、采样口径（steps 32 / cfg 5.0 / 1024²）与 seed 全部沿用 R5，基准对照为 R5 裸 Base 图。共 3 张新候选。

| 文件 | Seed | 条件 | 类别 | 目检结论（AI 初筛） |
|---|---|---|---|---|
| [field-wheat-a-r6-wc-20261271](outputs/field-wheat-a-r6-wc-20261271-1024.png) | 20261271 | 水彩 LoRA 1.0 | 麦田 | **不通过**：麦田主体被冲成空白米色 wash，边缘留白纸缺口，无作物/垄行结构 |
| [nature-rock-ground-a-r6-wc-20261275](outputs/nature-rock-ground-a-r6-wc-20261275-1024.png) | 20261275 | 水彩 LoRA 1.0 | 裸岩地表 | **另议**：仍是干裂石板裂纹马赛克，仅边缘柔化，未改善结构 |
| [field-green-a-r6-wc-20261277](outputs/field-green-a-r6-wc-20261277-1024.png) | 20261277 | 水彩 LoRA 1.0 | 青绿作物 | **不通过**：方格地块先验未消，地块被水彩晕染柔化，但仍是田块网格 |

**R6 结论：** 水彩 LoRA 1.0 风格化过强——麦田主体细节被抹掉，裸岩裂纹与青绿网格两类结构先验依旧；风格叠加没有解决 R1–R5 已暴露的结构性问题。R6 未另起 Godot harness（静态目检阶段，平铺结论沿用 R4/R5）。是否再试更低 LoRA 强度（0.5–0.7）以保留主体，列为 OPEN 备选，本轮不再消耗候选。

## 候选总览图（AI 初筛标注）

- R1：[validation/candidates-overview-r1.png](validation/candidates-overview-r1.png)
- R2：[validation/candidates-overview-r2.png](validation/candidates-overview-r2.png)
- R3：[validation/candidates-overview-r3.png](validation/candidates-overview-r3.png)
- R4：[validation/candidates-overview-r4.png](validation/candidates-overview-r4.png)（SDXL Base + P1 LoRA）
- R5：[validation/candidates-overview-r5.png](validation/candidates-overview-r5.png)（裸 Base / LoRA 0.6 / LoRA 0.8 同行对照）
- R6：[validation/candidates-overview-r6.png](validation/candidates-overview-r6.png)（裸 Base / 水彩 LoRA 1.0 同行对照）
- R2M 混合探针 A：[validation/r2m-blend-comparison.png](validation/r2m-blend-comparison.png)（alpha / overlay / multiply 离线 CPU 合成对照）
- R2M 混合探针 B：[validation/r2m-shader-engine-comparison.png](validation/r2m-shader-engine-comparison.png)（Godot 4.7.2 GLES3 引擎内 Shader 三模式 × 三档缩放；导入管线/色彩空间/性能门禁仍 OPEN）
- R2M 导入探针 C：[validation/r2m-import-pipeline-comparison.png](validation/r2m-import-pipeline-comparison.png)（直载 / 无损导入 / 导入+mipmap 三路对照；压缩模式/色彩空间/性能门禁仍 OPEN）
- R2M 后端探针 D：[validation/r2m-fp-backend-comparison.png](validation/r2m-fp-backend-comparison.png)（Forward Plus/Vulkan 复测，与 GLES3 取整级一致；性能/色彩空间门禁仍 OPEN）
- T2 过渡探针 E：[validation/transition/t2-transition-sheet.png](validation/transition/t2-transition-sheet.png)（草地 ↔ 麦田离线 CPU 过渡原型，0/16/32/64/128px 带宽扫描；带宽/中间覆盖/实现路线仍 OPEN）
- T2 过渡探针 F：[validation/transition/t2-engine-offline-comparison.png](validation/transition/t2-engine-offline-comparison.png)（Forward Plus 引擎内 mask 混合对照离线 E；过渡带外逐像素一致，边界扰动为正弦占位；色彩空间/压缩/性能门禁仍 OPEN）
- 探针 G 程序化分区原型：[validation/procedural/partition-prototype-preview.png](validation/procedural/partition-prototype-preview.png)（512×288 离线确定性栅格，草地/麦田/裸土占位；阈值/倍频/占比规则与拓扑对接仍 OPEN）
- 探针 H mask 驱动多标签渲染：[validation/godot/partition-render/t2-h-partition-z1.0000.png](validation/godot/partition-render/t2-h-partition-z1.0000.png)（FP 内按 G 标签 mask 分区采样贴图；硬标签边界，过渡/色彩空间/压缩门禁仍 OPEN）
- 探针 I 压缩模式对照：[validation/r2m-compress-comparison.png](validation/r2m-compress-comparison.png)（lossless 8.53MB / lossy 0.39MB / BPTC 6.82MB；三档无严重色块，移动端编码与色彩空间门禁仍 OPEN）
- 探针 J one-hot 通道软过渡：[validation/partition-soft-hard-vs-soft.png](validation/partition-soft-hard-vs-soft.png)（H 硬切 vs J 通道软混合并排；单通道索引 mask 不可用于软过渡，须逐标签 one-hot；过渡带宽/栅格分辨率仍 OPEN）
- 探针 K 色彩空间口径：[validation/godot/r2m-colorspace/colorspace-comparison.png](validation/godot/r2m-colorspace/colorspace-comparison.png)（raw/γ往返/精确 sRGB 往返与源 PNG 逐像素一致，MAE 0；线性直出压暗 −55.35；隐式转换不存在，source_color/光照/HDR 口径仍 OPEN）
- 探针 L 三层贴图层：[validation/godot/three-layer/three-layer-comparison.png](validation/godot/three-layer/three-layer-comparison.png)（两图层基线正常；复用细节层加密平铺的近景层四档提亮约 14、压平对比 sd 6.0→2.9~3.5，未补出高频颗粒；近景源图/振幅/周期/缩放门控仍 OPEN）
- 探针 M 近景 1/4 降采样复测：[validation/godot/near-layer/near-layer-comparison.png](validation/godot/near-layer/near-layer-comparison.png)（细节层 LANCZOS 降采样 512²、周期 512，强度 0.25/0.40；链式屏读架构下仍提亮 +10.4~14.1、压对比；该洗淡属 harness 架构缺陷，见探针 O 修正）
- 探针 N 高频残差近景层：[validation/godot/residual-near/residual-near-comparison.png](validation/godot/residual-near/residual-near-comparison.png)（高斯高通残差 σ=6/gain 1.6，加法叠加 0.15/0.30；链式架构下提亮 +19.4~19.8、压对比；恒等直通诊断复现同样洗淡，定位为陈旧后缓冲伪影）
- 探针 O 单 Shader 三层合成：[validation/godot/compositor/compositor-comparison.png](validation/godot/compositor/compositor-comparison.png)（底图 + 单个合成 rect，中景 mix 与近景残差同片元完成；亮度差 −0.06~−0.16、对比 sd +0.13~+0.63，洗淡伪影消除；近景频段/振幅/周期/门控仍 OPEN）
- 探针 P source_color × HDR2D：[validation/godot/source-color/source-color-comparison.png](validation/godot/source-color/source-color-comparison.png)（HDR2D 关时提示无影响、MAE 0；HDR2D 开 + source_color 采样转线性未回算，压暗均值 −55.83；主游戏当前默认 HDR2D 关，未来开 HDR/3D 管线须输出前回算 sRGB）
- 探针 Q 单 Shader 闭环：[validation/godot/merged-compositor/merged-compositor-comparison.png](validation/godot/merged-compositor/merged-compositor-comparison.png)（one-hot mask 多标签混合 + 近景残差叠加合进同一 Shader；亮度差 −0.03~−0.17、对比 sd ±0.19，draw call 1；分区无错误召唤标签；裸土占位色/过渡带宽/近景参数仍 OPEN）
- M1 草地候选引擎验证（2026-12-16）：[validation/godot/m1-grass/](validation/godot/m1-grass/)（9 张截图 + `m1-grass-godot-stats.json`；CC0 surfacecurve 手绘草去杂点无缝化 × 程序化低频底图，单 Shader 两模式 × 三档缩放；detail-on-base 低频 luma sd 0.066（z0.5）最接近参考，mix085 偏平；draw call 2、纹理显存 18.4MB、帧 6.5–6.8ms；CANDIDATE 未批准）
- M1b 细节层 1024 上采样 + T1 过渡样板（草地↔裸土）引擎验证（2026-12-16）：[validation/godot/m1b-upscale-transition/](validation/godot/m1b-upscale-transition/)（14 张截图 + `m1b-godot-stats.json` + `m1b-upscale-compare-sheet.png` + `m1b-t1-transition-sheet.png`；单 Shader 全闭环，draw call 1、纹理显存 41.9MB、帧 6.5–6.8ms；修正坐标后引擎与离线合成 MAE 0.03 / corr 1.0000；1024 细节 zoom2 比 512 更实但 Lanczos LR 缝比值 1.79 偏高；T1 带宽 72–192 世界 px 为 PROPOSED；CANDIDATE 未批准）
- M3 裸岩地表候选引擎验证（2026-12-16）：[validation/godot/m3-rock/](validation/godot/m3-rock/)（3 张截图 + `m3-rock-godot-stats.json` + `m3-rock-compare-sheet.png`；Poly Haven CC0 rock_ground_02 色板校正 + wrap-pad 降采样 + DC 斜坡（缝 0.13/0.16） + 程序化低频底图，单 Shader detail-on-base；draw call 1、纹理显存 17.8MB、帧 6.5–8.1ms；z0.5 对离线合成 MAE 0.031 / corr 1.0000；CANDIDATE 未批准）
- M8 程序化森林/岩石分布层 + L3 十模板（2026-12-16）：[validation/godot/m8-forest/](validation/godot/m8-forest/)（5 张截图 + `m8-forest-godot-stats.json` + `m8-overview-sheet.png` + `m8-maxzoom-sheet.png` + `m8-sprites-sheet-10.png`；模板池 10 个（+针叶 A/B、阔叶 C/D、灌木 E、岩石堆 F），暗色模板 gamma 0.84 提亮；分布层 seed 20261222 由 M7 one-hot mask + fBm 密度场输出 770 节点（林团 52 / 树 546 / 灌木 165 / 岩石 7，针叶占比 0.41，树+林团冠幅占比 22.96%）；M8 harness 整图 660 可见 draw call、纹理显存 54.95MB、帧 6.5–6.6ms；CANDIDATE 未批准）
- M4 L3 装饰精灵第一批（2026-12-16）：[validation/godot/m4-sprites/](validation/godot/m4-sprites/)（4 张截图 + `m4-sprites-godot-stats.json` + `m4-sprites-overview-sheet.png` + `m4-sprites-sheet.png`；AI 生成透明底俯视树冠 A/B 56px、林团 C 132px、灌木 D 34px → 预乘 alpha 重采样 + 暖色校正；M7 整图上 52 节点叠加，draw call 53、纹理显存 56.7MB、帧 6.5–6.8ms；CANDIDATE 未批准）
- M7 世界地图拼接预览（草地+裸土+裸岩三地形，2026-12-16）：[validation/godot/m7-stitch/](validation/godot/m7-stitch/)（7 张截图 + `m7-stitch-godot-stats.json` + `m7-stitch-overview-sheet.png` + `m7-stitch-maxzoom-sheet.png`；one-hot RGB mask 单 Shader 三地形 detail-on-base，draw call 1、纹理显存 54.5MB、帧 6.5–6.7ms；z0.5 对离线 MAE 0.036 / corr 1.0000；整图 zoom 0.25、拉远 0.5、max zoom-in 1.0 五点位；分区几何 PROPOSED 占位；CANDIDATE 未批准）

绿框＝部分成立/保留方向，黄框＝另议方向，红框＝REJECT；标注为 AI 初筛，不构成真人评审结论。

## Godot 游戏内验证

独立 harness（仓库外 `D:\kudi-godot\map-pilot05-harness`）对 R2 的 5 张代表性候选做了正俯视叠加与平铺截图；R3 另起独立 harness `D:\kudi-godot\map-pilot05-r3-harness`，对 3 张代表候选（麦田 63、裸岩地表 65、青绿 67）做平铺截图；R4 独立 harness `D:\kudi-godot\map-pilot05-r4-harness`，对 3 张代表候选（麦田 71、裸岩地表 75、青绿 77）做平铺截图。环境、逐候选结论与限制见 [GODOT-VALIDATION.md](GODOT-VALIDATION.md)，截图在 [validation/godot/](validation/godot/)，harness 快照在 [harness/godot-harness/](harness/godot-harness/)（R2）、[harness/godot-harness-r3/](harness/godot-harness-r3/)（R3）与 [harness/godot-harness-r4/](harness/godot-harness-r4/)（R4）。

要点：树/岩石单体的灰底矩形在引擎内直接暴露，不具备摆放条件；麦田 R2-55 仍是 R2 唯一部分成立的地表方向；R3 麦田四张未恢复垄行节奏，青绿 67 压住网格但表面偏弱，裸岩 65/66 读作干裂旱地；R4 叠加 P1 LoRA 后手绘水彩色调更柔，但麦田仍缺垄行、青绿被战棋地图先验带回方格村落、裸岩仍为干裂石板，未形成可复用地表。**该验证为静态观感检查，未测帧率/显存/LOD，不构成技术审核通过。**

## 观察到的共性先验问题

1. **裸 SDXL Base 无法隔离产出单体精灵**：树先验是英雄式整树插画，岩石先验退化成满屏地表；空背景与单一主体约束不足。R3 未再为树跑种子。
2. **绿色 + 农田语汇强耦合田块/路网场景**：R3 移除农业行列语汇后，青绿 67 成功压住网格/路网，但表面退化为斑驳噪声、作物身份弱；边界先验与表面质感只能二选一，纯提示词未同时解决。
3. **麦田垄行在 R3 被过度压制**：为消除重复条带而弱化行列后，四张均丢失垄行节奏，碎秆/碎木质感压过手绘地图语言；R2-55 的垄行仍是现有最好对照。
4. **岩石先验偏向干裂地表而非碎石堆**：R2/R3 共 4 张均读作旱地/泥板裂纹，未出现紧凑石堆；资产类别（单体精灵 vs 干裂地表贴图）待真人确认。
5. 地块贴图平铺重复规律与接缝可见；尚未应用草地试点的 offset+inpaint 无缝方案。
6. **R4 叠加 P1 LoRA 后**：LoRA 把手绘水彩色调压柔调绿，但三类地表核心问题未解决；青绿作物被战棋地图先验带回方格村落场景，麦田偏向近景密穗、裸岩仍是干裂石板。纯 LoRA 风格叠加本轮未达到 demo 手绘地图观感。
7. **R5 权重隔离扫描排除了 LoRA 强度因素**：裸 Base、LoRA 0.6、LoRA 0.8 同 seed 画面近一致；0.6–0.8 区间调权重无收益，核心先验来自 SDXL Base 与提示词语汇。
8. **R6 水彩风格 LoRA 未解决结构问题**：1.0 强度把麦田主体冲成空 wash；裸岩裂纹、青绿网格先验依旧。风格 LoRA 只改变表面观感，不能约束地形布局；降强度是否能保留主体列为备选，本轮不再试。

## 模型选型补充评估（2026-12-15，同事建议，PROPOSED/OPEN）

- **Fixedbot 与 Civitai 2164519 关系**：2026-12-15 经代理读 Civitai 公开 API，作者/基座/文件名/大小（23,390,424 字节）与 HF 吻合，但二进制需登录下载，哈希同源比对未完成。**许可**：HF 标 apache-2.0；Civitai 标志 Image ✓（生成图可商用）、Rent/RentCivit ✓、Sell ✗（模型本体不可售）、Derivatives ✓、无需署名。两套表述不等同，训练集来源未说明；**真人/法务复核通过前不得进入生产**。HF 重下权重与已装文件哈希一致、完好未篡改。
- **Mapcraft SDXL LoRA（Civitai 799901 / v2044472，作者 GalacticNugs，触发词 `mapcraft`，约 218 MB）**：**已决定暂缓，不纳入本轮主线**（用户确认可不用）。与 Fixedbot 同属战斗地图 LoRA，不解决世界地图核心素材问题；身份元数据、许可未核实、登录下载阻塞项保留备查，需要第二种战斗地图风格时再重启。
- **程序化路线**：TTRPG-grid（Python）、GridForge（TypeScript）两个 GitHub 仓库均未声明许可证（默认保留所有权利），且定位仍是战斗地图生成器；代码与素材商用授权须单独核查。
- **定位边界**：Fixedbot 模型卡自述仅面向战斗地图，不面向世界地图/大尺度地表。战斗地图 LoRA 只能作辅助素材生成器，不能充当 MONSTER 世界地图核心生成模型；大面积自然地形、大尺度世界地图的专门模型/贴图工作流仍属 OPEN。详见 [MODEL-PLAN.md](MODEL-PLAN.md) §6。

## 路线决策：P4 程序化地形 + 手绘贴图（VIS-018，已确认）

R1–R6 证据收敛后确认：**瓶颈是地形结构可控性，不是画风**。麦田需要真实作物行列/密度/边界，裸岩需要连续岩石形态而非随机裂纹马赛克，青绿需要连续色彩与植被分布而非规则方格，地形之间需要自然过渡——这些首先是地形与材质设计问题，其次才是风格问题。

| 方向 | 决策 | 定位 |
| ---- | ---- | ---- |
| P4 程序化地形 + 手绘贴图 | **优先推进（主路线）** | 世界地图核心生产路线 |
| P2 DreamShaper XL 风格化底模 | 保留 OPEN | 辅助风格实验 |
| P3 ControlNet / 参考图约束 | 保留 OPEN | 未来辅助约束 |
| 风格 LoRA（P1 / P2.1） | 不再承担结构生成 | 仅作辅助素材参考 |

**生产管线总规范（PROPOSED，2026-12-15）：** 七层画面栈、三级观察层级 LOD、资产类别目录、M0–M7 生产顺序、材质/精灵/色板契约与验收门禁，见 `docs/art-direction/world-map-pipeline-standard-v1.0.md`；本目录两份 P4 规范是其地表材质与过渡分层的专项草案。

**M1 草地（进行中，CANDIDATE）：** 色板对照 `M1-GRASS-PALETTE-BASELINE.md`；CC0 素材库路线 `M1-SOURCE-LIB/README.md` v0.3.0（surfacecurve 手绘草入围 → 去杂点 + 无缝化 + 程序化低频底图 + 推荐 `detail_on_base` 合成 → Godot 单 Shader 引擎验证 `validation/godot/m1-grass/` → 1024 上采样复测 `m1b-upscale-transition/` 与 `M1-SOURCE-LIB/README.md` §7b（1024 接缝修正 v2：wrap-pad Lanczos + DC 斜坡，LR 缝 1.79→0.271，引擎已换 v2 重跑）；未通过真人美术/法务审核）。

**T1 过渡样板 草地↔裸土（CANDIDATE，PROPOSED 参数）：** [T1-TRANSITION/README.md](T1-TRANSITION/README.md)（Poly Haven CC0 裸土 色板校正 + 程序化低频底图；确定性 mask 原型 seed 20261218，带宽 72–192 世界 px；离线 detail-on-base 过渡预览与单 Shader 引擎验证 `validation/godot/m1b-upscale-transition/`；裸土写实 vs 手绘草风格口径差异 OPEN；未通过真人美术/法务审核）。

**M3 裸岩地表（第二批地表，CANDIDATE）：** [M3-ROCK/README.md](M3-ROCK/README.md)（Poly Haven CC0 7 个候选评估 → rock_ground_02 采用；色板初值 H 38 / S 0.12 / V 0.45 为 PROPOSED；wrap-pad 降采样 + DC 斜坡；单 Shader 引擎验证 `validation/godot/m3-rock/`；未做过渡样板；未通过真人美术/法务审核）。

**M7 拼接预览（CANDIDATE，PROPOSED 占位布局）：** [M7-STITCH/README.md](M7-STITCH/README.md)（草/土/岩 one-hot RGB mask 4096×2304 整图，离线合成 + 单 Shader 三地形引擎渲染 `validation/godot/m7-stitch/`；按 §6.3.1 比例基线看 max zoom-in（zoom 1.0）；下一缺口是 L3 精灵、L4 水系、L5 道路；未通过真人美术/法务审核）。

**M8 程序化森林分布层（L3，CANDIDATE）：** [M8-FOREST/README.md](M8-FOREST/README.md)（10 模板池；分布规则基于 M7 mask + fBm 密度场，输出 770 节点布局 JSON + 密度预览；引擎 5 张截图 `validation/godot/m8-forest/`；岩石堆仅 7 个、密林密度不足、林下过渡缺失为 OPEN）。

**P1 草地修订 + 树冠放大（2026-12-16，CANDIDATE）：** 用户指出「草地看上去比例不对」后实测确认主因是旧 M1 细节层竖向笔触（grad ratio 0.47）、缺低频起伏、偏亮偏艳，外加树冠偏小 10–15%（demo 实测孤立树冠 58–72 px）。处理：`M1-SOURCE-LIB/README.md` §7c（2048² 三尺度 8 向去方向性细节 + 新低频底图 + 调色，grad ratio→1.075、luma 0.524、H 70、S 0.466）；L3 树冠放大到 60–68 px（`M8-FOREST/README.md` §3b，覆盖占比 0.2296→0.2861）；两套 harness 引擎复测截图与指标 `validation/godot/p1-grass/`（`p1-grass-demo-vs-engine.png`、`p1-grass-shots-sheet.png`、`m8-p1-overview-sheet.png`、`m8-p1-maxzoom-sheet.png`）。仍 CANDIDATE，未批准；底图最低频大块明暗、LP/HP 仍略低于 demo 列为 OPEN。

**P1b 裸岩/裸土细节层比例修订（2026-12-16，CANDIDATE）：** 用户要求「小石头的地面也要调整比例，还有黄土地」——裸岩（M3）与裸土（T1）细节层同步由 1024² @ tile 2048（1 texel = 2 世界 px）改为 **2048² @ tile 2048（1 texel = 1 世界 px）**，碎石/土块/秸秆屏幕尺寸减半；裸岩顺带做 128 px 边缘羽化无缝化消除 zoom 0.5 tile 边界。产物 `M3-ROCK/validation/rock-rock_ground_02-detail-2048-candidate.png`、`T1-TRANSITION/validation/soil-farm_soil-detail-2048-candidate.png`（`harness/p1_rock_soil_rebuild.py`）；M8 新 harness 复测截图与对比图在 `validation/godot/p1-rock-soil/`（`p1b-rock-soil-compare-sheet.png`、`m8-p1b-maxzoom-sheet.png`）；纹理显存升至 92.9 MB。颜色/底图未动；「黄土地」若需确认是否偏黄调色，列 OPEN。

**P1c 光照与视角实测（2026-12-16，CANDIDATE）：** 用户指出「太阳的照射角度 / demo 未必是 top-down」——demo 原生像素实测：太阳在屏幕左上、树影朝右下约 55°、影长 ≈ 冠幅 0.5–0.6×（旧 harness 阴影仅 4–6 px，过短）；demo 为 3/4 鸟瞰（俯视角约 55–60°、偏离垂直 30–35°，可见树干与房屋南墙），非严格正俯视。已在 harness 改阴影偏移 `(0.46, 0.63)×半画布`（64 px 冠 ≈ (16,22) px）并复测：`validation/godot/p1c-light/`（`p1c-shadow-compare-sheet.png`、`m8-p1c-maxzoom-grass.png` 等）；口径写入标准 §6.3.1「光照与阴影」「相机视角」。OPEN：精灵按 3/4 重出、地形浮雕左上来光、建筑屋顶+南墙。

**P1d 裸土细节尺度再减半（2026-12-16，CANDIDATE）：** 用户反馈「黄土地还是太大了，要小点」——裸土细节由 2048² @ tile 2048 改为 **1024-v2 @ tile 1024 世界 px**（wrap-pad Lanczos 2048→1024，1 texel = 1 世界 px，土块/秸秆世界尺度较 P1b 再减半）；Shader 拆 per-terrain tile（草/岩 2048、土 1024）。产物 `T1-TRANSITION/validation/soil-farm_soil-detail-1024-v2-candidate.png`；复测 `validation/godot/p1d-soil/`（`p1d-soil-compare-sheet.png`、`m8-p1d-maxzoom-sheet.png`）；纹理显存 80.3 MB、稳态 6.47–6.70 ms。类别回查：M3 石头地表定位为**裸岩/碎石坡（砾石）**，不是沙漠；沙地为独立未开工类别。OPEN：写实秸秆残留、土壤深棕色相是否需偏黄。

**P1e 裸土细节再减半（2026-12-16，CANDIDATE）：** 用户指示「按照草地的比例继续缩小」——裸土细节改 **512-v3 @ tile 512 世界 px**（1 texel = 1 世界 px，土块 10–20→5–10 px 级，对齐草地细颗粒口径）。产物 `T1-TRANSITION/validation/soil-farm_soil-detail-512-v3-candidate.png`；复测 `validation/godot/p1e-soil/`（`p1e-soil-compare-sheet.png`、`m8-p1e-maxzoom-sheet.png`）；纹理显存 77.1 MB、稳态 6.60–6.70 ms。OPEN：少量秸秆残留、深棕色相待美术拍板；256 周期平铺对称感需权衡。

**P2 3/4 鸟瞰树视角探针（2026-12-16，CANDIDATE）：** 按标准 §6.3.1 视角口径（偏离垂直约 31°）生成 2 个南侧露树干的阔叶候选（3q-b/3q-c），与旧俯视树冠做离线 + 引擎并排对照；产物在 `M4-SPRITES/validation/`（母版/游戏尺寸/warm/对照表 `p2-tree-persp-compare-sheet.png`），引擎对照 `validation/godot/p2-tree-persp/`。旧 10 个俯视模板保留不动；树干尺度、落地偏移、其余树种是否同步改视角均 OPEN。

**P2 整林复测（2026-12-16，CANDIDATE）：** 用户确认单棵观感后，3q-b/3q-c 接入现役 M8 整片布局：1/3 阔叶（108 棵）确定性替换，rot=0 树干朝南；`validation/godot/p2-m8/`（5 截图 + 俯视 vs 3/4 对照 + stats），纹理 77.3 MB、稳态 6.50–6.67 ms。混排读感连贯；针叶/林团/灌木仍俯视，落地锚点与朝向一致性待美术。

**P2 锚点校准（2026-12-16，CANDIDATE / CONFIRMED 口径）：** 实测树干 contact 距画布中心 31 px；`validation/godot/p2-anchor/` 验证着地锚点口径（root=树干 contact，树冠居北），偏移 3q-b `(+1.7,-31.0)`、3q-c `(-1.5,-31.0)`；口径已经用户拍板 CONFIRMED，contact 锚定下间距抽稀仍需复核。

**P2b 全林 3/4（2026-12-16，CANDIDATE）：** 补齐针叶 A/B、林团 C、灌木 E 的 3/4 候选；3q 节点 464（阔叶 108/针叶 222/林团 52/灌木E 86），灌木D、岩石堆仍俯视；`validation/godot/p2b-m8/`（5 截图 + 对照 + stats），纹理 77.6 MB、稳态 6.63–6.73 ms。

**P2c 3/4 收尾（2026-12-16，CANDIDATE）：** 灌木 D、岩石堆 F 也出 3/4 版本；除 180 棵俯视阔叶外 590 节点全 3/4；`validation/godot/p2c-m8/`，纹理 77.6 MB、稳态 6.57–6.67 ms。

**P2d 阔叶全量 3/4（2026-12-16，CANDIDATE）：** 剩余 180 棵阔叶全部映射 3q-b/c；770 节点全部 3/4、无俯视残留；`validation/godot/p2d-m8/`，纹理 77.6 MB、稳态 6.50–6.67 ms。

**P2e 碎石细碎化（2026-12-16，CANDIDATE）：** 磐石堆 F 重做零碎小碎石（采用冷灰多角 B，暖褐 A 留作候选）；7 个岩石节点替换；`validation/godot/p2e-m8/`，纹理 77.6 MB、稳态 6.50–6.70 ms。

**P2f 矮精灵弱阴影（2026-12-16，CANDIDATE / PROPOSED）：** 阴影按高度分组，灌木/碎石改短弱小阴影，乔木不变；`validation/godot/p2f-m8/`，纹理 77.6 MB、稳态 6.53–6.73 ms；阴影参数待美术定版。

**P2g 阴影方向/贴合修正（2026-12-16，CANDIDATE / PROPOSED）：** 阴影纵向镜像、贴合树干根部，光向改向右为主；`validation/godot/p2g-m8/`，纹理 77.6 MB、稳态 6.60–6.73 ms。

**P2h 阴影根部接壤贴合修正（2026-12-16，CANDIDATE / PROPOSED）：** 镜像后影子根部对齐本体树干根部再沿光向平移，平移基准改为精灵本体高度；`validation/godot/p2h-m8/`，纹理 77.6 MB、稳态 6.57–6.70 ms。

**P2i 影子根部实测 contact 点对齐（2026-12-16，CANDIDATE / PROPOSED）：** 8 个现役精灵逐一实测镜像 contact 点局部偏移（shadow_root），替代旧镜像锚点估算，影子树干紧贴本体树干；`validation/godot/p2i-m8/`，纹理 77.6 MB、稳态 6.57–6.63 ms。

**P2j 假阴影改为独立软暗斑（2026-12-16，CANDIDATE / PROPOSED）：** 阴影由镜像贴图改为径向羽化椭圆暗斑，按冠幅压扁、根部贴树干向右下铺开，不再读作第二棵树；`validation/godot/p2j-m8/`，纹理 77.7 MB、稳态 6.50–6.73 ms；暗斑为独立 Sprite，draw call 上升待合批。

**L4 水系探针（p2k，2026-12-16，CANDIDATE / PROPOSED）：** M7 三地形拼接之上叠加独立水路 mask（R 覆盖软边 / G 水深），浅水灰绿→深水沉静蓝插值、岸线软过渡；`validation/godot/p2k-m8/`，纹理 87.2 MB、稳态 6.53–6.67 ms；水路几何为占位探针，波纹/反光/岸线植被/最终水色待美术定版。

**L5 路网探针（p2l，2026-12-17，CANDIDATE / PROPOSED）：** 路径 mask 驱动土路材质（R 覆盖软边 / G 磨损），边缘→路心调色、软边衔接，路网叠于水面之上；`validation/godot/p2l-m8/`，纹理 96.6 MB、稳态 6.53–6.77 ms；正式路网接模拟层、房屋由建筑套件另接，土路色板/辙印/桥梁渡口待美术定版。

**L5 农田探针（p2m，2026-12-17，CANDIDATE / PROPOSED）：** 地块 mask 驱动农田材质（R 覆盖软边 / G 作物类型 0 麦→1 菜），金麦↔绿菜调色 + 垄行 + 软边衔接，农田叠于路网之上；`validation/godot/p2m-m8/`，纹理 106.0 MB、稳态 6.53–6.67 ms；正式分区接模拟层/地理数据，作物色板/垄行/田埂围栏待美术定版。

**L5 聚落占位探针（p2n，2026-12-17，CANDIDATE / PROPOSED）：** 环路内程序化低模房屋占位块（墙体 + 缩进屋顶）验证聚落位置/间距/尺度，非可复用资产；`validation/godot/p2n-m8/`，纹理 106.0 MB、稳态 6.53–6.73 ms；正式聚落接模拟层、真房舍走建筑套件 P0，占位配色/朝向为临时口径。

**L3 分布层避让探针（p2o，2026-12-17，CANDIDATE / PROPOSED）：** 森林/灌木/碎石精灵避让后增的水路、路网路肩、农田与聚落环；770→622（移除 148），环内仅留灌木；`validation/godot/p2o-m8/`，纹理 106.0 MB、稳态 6.63–6.73 ms；避让半径/田内孤树/庭院树口径待美术定版，被移节点本轮不补发、密度回升待分区接模拟层后补足。

**L3 林带补密探针（p2p，2026-12-17，CANDIDATE / PROPOSED）：** 在 p2o 避让可行域内按 fBm 密度加权补抽乔木/灌木，622→742（补 90 树 + 30 灌木，碎石不补）；`validation/godot/p2p-m8/`，纹理 106.0 MB、稳态 6.50–6.70 ms；避让复核全 0；补密数量/权重待美术定版，饱满度目标待分区接模拟层后决定。

**岸线过渡植被探针（p2q，2026-12-17，CANDIDATE / PROPOSED）：** 沿水路浅边及紧邻草地放矮丛占位（复用灌木精灵，芦苇专用精灵后补），742→862（岸线 +120）；`validation/godot/p2q-m8/`，纹理 106.0 MB、稳态 6.57–6.63 ms；避让复核全 0；植被种类/密度/色板待美术定版。

**岸线专用精灵对照（p2r，2026-12-17，CANDIDATE / PROPOSED）：** 新生成香蒲/芦苇候选精灵替换 p2q 占位灌木，位置不变（862，岸线替换 120）；`validation/godot/p2r-m8/`，纹理 106.1 MB、稳态 6.53–6.60 ms；避让复核全 0；新精灵待真人美术双审核与法务复核。

**阴影口径探针（p2t，2026-12-17，CANDIDATE / PROPOSED）：** 树/灌木/碎石阴影改为贴地平台型暗斑 × 乘色（tint 0.44/0.49/0.55，保留草纹）+ 独立阴影层（z=1），暗斑中心从树木接触点（树干基部）起算、宽 1.20×冠幅；布局/精灵不变（862）；`validation/godot/p2t-m8/`（含 `p2t-shadow-before-after.png` 新旧与 demo 对照），纹理 106.1 MB、稳态 6.53–6.70 ms；参数为探针初值待美术定版。

**阴影口径探针第二轮（p2u，2026-12-17，CANDIDATE / PROPOSED）：** 按美术评价在 p2t 基础小改——暗斑平台 0.42→0.24、沿光向远端渐淡 40%、长轴沿光向倾斜 18.4°，灌木强度 0.65→0.45、碎石 0.50→0.35；布局/精灵不变（862）；`validation/godot/p2u-m8/`（含 `p2u-vs-p2t-shadow-compare.png` 三栏对照），纹理 106.1 MB、稳态 6.53–6.70 ms；参数为探针初值待美术定版。

**阴影口径探针第三轮（p2v，2026-12-17，CANDIDATE / PROPOSED）：** 树类阴影由椭圆暗斑升级为树冠剪影投影（按精灵 alpha 剪影沿光向剪切 + 竖向压扁 0.72 + 高斯模糊 0.14 冠幅 + 平台化 + 尾淡 40%，逐模板预生成贴图），灌木/碎石/芦苇沿用 p2u 暗斑；着色器新增水面裁影（树影不再压到水面）；布局/精灵不变（862）；`validation/godot/p2v-m8/`（含 `p2v-vs-p2u-shadow-compare.png` 三栏对照），纹理 106.8 MB、稳态 6.67–6.90 ms；参数为探针初值待美术定版。

**阴影口径探针第四轮（p2w，2026-12-17，CANDIDATE / PROPOSED）：** 修 p2v 两项 OPEN——树类 flip 镜像（5 模板各加手性镜像剪影贴图，投影前关于树干基部镜像、光向仍 +x，309/862 个翻转树类精灵启用）与密林重叠软上限（逐阴影精灵 strength 乘 f_i=1/(1+D_i/C_CAP)，C_CAP=1.0、FOOT_R=0.55，离线模拟 max 覆盖 1.984→1.000、>1.0 像素 8215→0）；布局/精灵/着色器未改；`validation/godot/p2w-m8/`（含 `p2w-vs-p2v-shadow-compare.png`、`p2w-overlap-before-after.png`、`p2w-crown-flip-offline.png`），纹理 107.5 MB、稳态 6.50–6.73 ms；参数为探针初值待美术定版。

**阴影口径探针第五轮（p2x，2026-12-17，CANDIDATE / PROPOSED）：** 树冠剪影投影加叶簇边缘细节——只改软硬两参数（σ 0.14→0.10×冠幅、smoothstep (0.22,0.95)→(0.24,0.90)），影子不再是光滑蛋形、边缘可见叶簇凹口；几何/尾淡/flip 镜像/重叠上限表/tint/z/水面裁影/灌木碎石芦苇暗斑不变；`validation/godot/p2x-m8/`（含 `p2x-vs-p2w-shadow-compare.png` 三栏、`p2x-sigma-ladder-offline.png` σ 阶梯），纹理 107.3 MB、稳态 6.43–6.70 ms；参数为探针初值待美术定版。

**水面材质探针（p2y，2026-12-17，CANDIDATE / PROPOSED）：** 给水面加可平铺的程序化水纹细节贴图（256²，R 柔和起伏 / G 大块亮区 / B 稀疏碎光），`stitch.gdshader` 水路段落按世界坐标采样：起伏 ±8%、亮区 mix 0.12、碎光 mix 0.18、贴岸水色 ×0.94（岸影）、浅滩提亮同前；水色常量/mask/阴影/地形/精灵不变；`validation/godot/p2y-m8/`（含 `p2y-vs-p2x-water-compare.png` 三栏、`p2y-water-detail-offline.png`），纹理 107.7 MB、稳态 6.50–6.73 ms；参数为探针初值待美术定版。

**河岸带探针（p2z，2026-12-17，CANDIDATE / PROPOSED）：** 先给水陆之间做出清楚的岸——水陆覆盖收窄（`smoothstep(0.30,0.70,wa_raw)`），陆地侧贴水加一圈断续的湿泥→砂砾窄岸带（湿泥 #5D543E → 砂砾 #938362，复用 `water_detail.r` 大尺度斑驳与 `detail_soil` 颗粒），水侧水缘加一段段极淡浅色细线（#B3C9CC ×0.17）；只改 `stitch.gdshader` 水面段、不新增贴图、不动水色/mask/阴影/路网/农田/地形/精灵；参数与配色登记见 [RENDER-PARAMS-REGISTER.md](RENDER-PARAMS-REGISTER.md)；`validation/godot/p2z-m8/`（含 `p2z-vs-p2y-bank-compare.png`），纹理 107.7 MB、稳态 6.67–6.77 ms；参数为探针初值待美术定版。下一步为岸边装饰加密（芦苇成丛 + 岸石/浅滩碎石）。

**岸边装饰加密探针（p2z2，2026-12-17，CANDIDATE / PROPOSED）：** 岸成形后补岸上装饰——在 862 节点布局之后追加 60 丛 121 株成丛芦苇（香蒲/芦苇丛，丛内 5–12 px）+ 24 个缩小版岸石（复用碎石堆精灵 scale 0.34–0.52，岸石间 ≥80 px），共 1007 节点；不改 shader/贴图/阴影；生成脚本 `harness/m8_shore_decor_p2z2.py`（seed 20261232），布局 `M8-FOREST/validation/forest-layout-p2z2.json`，`validation/godot/p2z2-m8/`（含 `p2z2-vs-p2z-shore-compare.png`），纹理 107.7 MB、稳态 6.47–6.70 ms；参数登记见 [RENDER-PARAMS-REGISTER.md](RENDER-PARAMS-REGISTER.md) §5；芦苇/香蒲精灵为 AI 候选，密度与岸石为探针初值待美术定版。下一步：跨河桥/渡口占位。

**跨河桥/渡口占位探针（p2z3，2026-12-17，CANDIDATE / PROPOSED）：** 路压在水面的路段不再显示扁平黄路带——`stitch.gdshader` 路网段加 `wsub = smoothstep(0.10, 0.38, wa_raw)` 桥面分支：圆周 12 向（r=30）采 `road_mask.r` 二阶矩求路切向并量化 15° 步进，生成沿路向平行木板条（周期 ≈15 px）+ 板缝 + 深浅木色 (#6E5233→#A38254) + 两侧深色边梁；只改 shader，不新增贴图、不动布局/阴影/水面/岸带；`validation/godot/p2z3-m8/`（含 `p2z3-vs-p2z2-bridge-compare.png` 三栏），纹理 107.7 MB、稳态 6.47–6.73 ms；无栏杆/桥墩/渡口，桥面风格与颜色为探针初值待美术定版。

**跨河桥面观感重做（p2z4，2026-12-17，CANDIDATE / PROPOSED）：** p2z3 粗条纹桥面被否后重做——横向细木板（周期 ≈7.4 px、板缝对比 0.20）+ 逐板深浅 + 低饱和木色 (#796546→#9D8760) + 纵向边梁/外缘压暗 + 桥头略提亮 + 水面落影（`col *= 1 − 0.26·wsub·sh_r·(1−rail)·wa`）；只改 `stitch.gdshader` 桥面片断，布局/贴图/阴影/其他层不变；`validation/godot/p2z4-m8/`（含 `p2z4-vs-p2z3-bridge-compare.png` 三栏），纹理 107.7 MB、稳态 6.47–6.73 ms；桥宽同路、无栏杆/桥墩/渡口，参数为探针初值待美术定版。

**跨河桥结构识别（p2z5，2026-12-17，CANDIDATE / PROPOSED）：** 在 p2z4 细横板之上补桥的结构——横板周期 6 px + 逐板 hash 深浅、木色改灰褐 (#6B5B46→#8B7960)、两侧栏杆带（栏顶色 #998566、外缘压暗、每 14 px 一立柱）、外侧立面压暗暗示桥面厚度、桥头暗土收口 (#655846 ×0.75)、水面落影加大到偏移 (12,6)/强度 0.34；只改 `stitch.gdshader` 桥面片断；`validation/godot/p2z5-m8/`（含 `p2z5-vs-p2z4-bridge-compare.png` 三栏），纹理 107.7 MB、稳态 6.47–6.73 ms；桥宽同路、栏杆为色带非独立几何、无桥墩/渡口，参数待美术定版。

**桥栏杆端头修正（p2z6，2026-12-17，CANDIDATE / PROPOSED）：** 美术复审后只做两处低成本修正——栏杆/立柱随 `wsub` 在桥头 `smoothstep(0.16,0.50)` 淡出，减少水线处硬切；立柱从横贯栏杆带的周期暗块改为栏杆外半幅小方点（14 px 周期、压暗 0.34）。木板、木色、桥头收口、落影和其他图层不变；`validation/godot/p2z6-m8/`（含 `p2z6-vs-p2z5-bridge-compare.png` 与 `p2z6-bridge-detail-zoom.png`），纹理 107.7 MB、稳态 6.53–6.73 ms；river-bank 仅 158 px 超过 luma 0.02 阈值，field-upper 0 px。栏杆仍是 shader 色带、无真实桥台/桥墩，参数待美术定版。桥体应等宽的问题按用户要求记录为 OPEN，未在本轮继续修改。

**陆地土路车辙第一版（p2z7，2026-12-19，CANDIDATE / PROPOSED）：** 普通土路增加低对比双车辙与路心尘土：24/48 双尺度采样 `road_mask.r` 求连续路向，沿法线扫描路面覆盖估计中心和宽度，辙位约为半宽的 0.395/0.425，辙色按当前路色乘 `(0.78,0.745,0.665)`、mix 强度 0.22；岔口、超宽路面和桥头段自动淡出，p2z6 木桥分支不变。`validation/godot/p2z7-m8/`（含 `p2z7-vs-p2z6-road-rut-compare.png` 与 `p2z7-road-rut-detail-zoom.png`），纹理 107.7 MB、稳态 6.50–6.77 ms；village 1,853 px、river-bank 1,572 px 超过 luma 0.02，field-upper 0 px，无超过 0.05 的像素。当前仍是 mask 推导的程序化色差，不是中心线/道路 UV/专用车辙贴花，参数待真人美术评审。

**聚落房屋 AI 精灵探针（p2z8，2026-12-19，CANDIDATE / 未通过初筛）：** 为替换 `p2n` 聚落占位块，新增 `MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE` 提示词并通过 `http://10.1.1.200:8188` 用 SDXL Base 生成 R1/R2 共 8 张 1024² 候选（陶瓦/木瓦/茅草/L 形）。R1 多为 3/4 建筑插画并带院落、道具或材质表；R2 收紧为屋顶平面后，三张变成满幅屋面材质、一张仍为透视建筑，因此未做抠图/Godot 接入，现有房屋占位不变。生成记录、真实 seed/prompt_id/SHA、workflow 与两轮联系表见 [validation/buildings-p2z8/README.md](validation/buildings-p2z8/README.md)；提示词为 [v0.1.0](../../../../../prompts/buildings/top-down-village-house-sprite-v0.1.md) / [v0.2.0](../../../../../prompts/buildings/top-down-village-house-sprite-v0.2.md)。下一步建议转为程序化屋顶 footprint + 审核屋面材质/图集，或引入带结构控制且许可可核验的专用建筑素材。

**程序化正俯视屋顶第一版（p2z9，2026-12-19，CANDIDATE / PROPOSED）：** p2z8 AI 单体房屋未通过初筛后，本版保持 p2n 的 14 个房屋位置、尺寸和 seed 不变，把“墙体方块 + 梯形透视屋顶”替换为 Godot `TopDownHouse` 程序化绘制：完整檐口、顺长轴屋脊、两坡微弱明暗、陶瓦/木瓦/茅草三类低对比行线和右下软接触阴影；近环路房屋按椭圆切线/径向给朝向。参数与色板见 [RENDER-PARAMS-REGISTER.md](RENDER-PARAMS-REGISTER.md) §3.3、§4.7.5；截图、p2z7/p2z9 对照和 3× 放大见 [validation/godot/p2z9-m8/](validation/godot/p2z9-m8/)。实测 placed 1007、纹理 107.7 MB、稳态 6.50–6.80 ms；village 31,422 px 超过 luma 0.02，river-bank 0 px，field-upper 的少量差异来自视图边缘两栋房屋。AI 初筛为 CONDITIONAL PASS，不是真人美术批准；房屋重叠/压田、院落、道路朝向、正式屋面材质、门窗和 L 形翼房仍 OPEN。

**沿街聚落布局修正（p2z10，2026-12-19，CANDIDATE / PROPOSED）：** p2z10 保持 p2z9 屋顶绘制、道路/水/田/桥和 1007 个植被节点不变，新增确定性布局生成器，把随机椭圆 14 栋改为南弧 8 栋 + 东北弧 4 栋共 **12** 栋沿街 OBB。生成器使用道路椭圆中心线、法向退距、mask 道路/农田/水面阈值、植被近似净距、门前道路采样和含檐口的 SAT 间距检查；Godot 改为读取 [village-layout-p2z10.json](M8-FOREST/validation/village-layout-p2z10.json)。参数见 [RENDER-PARAMS-REGISTER.md](RENDER-PARAMS-REGISTER.md) §4.7.6，对照/放大/布局预览见 [validation/godot/p2z10-m8/](validation/godot/p2z10-m8/)。实测农田与水面足迹极值为 0、道路 `q90` 最大 0.2214、植被最小净距 1.82 px、房屋成对净距检查通过；placed 1007、纹理 107.7 MB、稳态 6.47–6.77 ms。AI 初筛为 CONDITIONAL PASS，不是真人美术批准或最终村庄规划；当前仍偏稀疏规整，无院落、入户路径、第二进、公共建筑层级和真实道路图，恢复 14 栋需先做地块/灌木迁移。

**31° 参考图房屋探针（p2z14，2026-12-21，CANDIDATE / 单体抽取 FAIL）：** 新增 `MONSTER-OBLIQUE-VILLAGE-HOUSE-REFERENCE@0.1.0`，从已入库 demo 裁剪 4 张参考并通过 SDXL Base + Tile ControlNet 生成 1 张低重绘村庄核心和 3 张高重绘“单体”候选。`cluster-core` 仅可作为聚落密度、屋顶比例和手绘氛围的 CONDITIONAL 参考；三个单体变体仍保留多房屋、岔路、围栏和院落，不能去底为独立精灵，也未接入 Godot。参数、prompt ID、SHA、对照图和下一步 mask/inpaint 或模块化手绘套件建议见 [validation/buildings-p2z14/README.md](validation/buildings-p2z14/README.md)。

**demo 整屋 mask 抽取探针（p2z15，2026-12-21，CANDIDATE / 干净抠图 FAIL）：** 从已入库 demo 选取 `west-brown`、`central-red`、`east-gable` 三栋房屋进行确定性手工多边形抠取。源房屋仅约 50–80 px，墙基、道路、院落、树影和烘焙阴影边界粘连；mask 结果只能作为比例/配色参考，不能作为可复用透明精灵或 Godot 正式素材。详见 [validation/buildings-p2z15/README.md](validation/buildings-p2z15/README.md)。

**Godot 4.8 房屋基线恢复（p2z16，2026-12-21，CANDIDATE / ENGINE-SMOKE PASS、视觉相似度 FAIL）：** 在 `harness/godot-harness-p2z16-house-only/` 恢复 p2z11 的 31° 房屋绘制链路，路径改为 `res://` 并补齐最小 mask/占位地形；Godot `4.8.stable.mono` 需当前用户 .NET `10.0.405` 才能导入运行。窗口模式成功输出 6 张 1280×720 截图，稳定视图约 6.6–6.9 ms；L3 精灵和软阴影贴图缺失会跳过，因此不代表完整 M8 地表/植被效果。与 demo 对照，屋顶坡度、墙面暖色暗部、轮廓变体和接触阴影仍明显不足，仅可作为后续 p2z17 比例/材质实验基线。日志、SHA、放大图和复现命令见 [validation/godot/p2z16-m8-house-only/README.md](validation/godot/p2z16-m8-house-only/README.md)。

**房屋比例材质修正（p2z17，2026-12-21，CANDIDATE / ENGINE PASS、视觉相似度仍 FAIL）：** 复制独立 `godot-harness-p2z17-house-proportion/`，保持 p2z10 布局 seed、相机和占位地形不变；`wall_h 12.5→13.4`、`roof_h 10.5→14.6`、檐口 `1.5→2.2`，暖化压暗墙面、弱化木筋、收敛门窗比例、加强接触影，并按房屋 index 给 4 栋加入确定性烟囱。6 张截图稳定约 6.5–6.8 ms，draw calls 273→307；像素差异集中在房屋视图，河岸视图为 0。对照 demo 仍缺 L 形翼房、披屋、院墙、院落植被、手绘材质和软阴影，参数微调收益已较小；详见 [validation/godot/p2z17-m8-house-proportion/README.md](validation/godot/p2z17-m8-house-proportion/README.md)。

**附属坡屋结构探针（p2z18，2026-12-21，CANDIDATE / ENGINE PASS、视觉相似度 FAIL）：** 复制独立 `godot-harness-p2z18-attached-wing/`，在 p2z17 主屋上按确定性 variant/立面长度规则增加低矮单坡附属体量、石基、小窗和接触影，但不改布局 footprint、碰撞或模拟数据。6 张截图稳定约 6.5–6.8 ms，draw calls 307→372；中景像素变化仅 258 px（0.028%），近景可辨附属屋面但默认缩放收益很小。结论是继续增加程序化几何参数的 ROI 已明显收窄，建筑主线应转向高分辨率整屋手绘/重绘修图或真人统一整屋套件；详见 [validation/godot/p2z18-m8-attached-wing/README.md](validation/godot/p2z18-m8-attached-wing/README.md)。

**建筑生产粒度决策草案（2026-12-21，DRAFT / PROPOSED）：** 基于 p2z8–p2z18 证据与 p2z10 布局连续随机朝向（约 −178.5° 至 +177.1°）的约束，建议首批采用“整屋预制件 + 独立附属构件”；墙/角/窗/屋顶模块化后置，并设 G0–G3 门禁（风格/朝向冻结 → 整屋小批量 → 附属件组件化 → 模块化垂直切片探针）。详见 [docs/art-direction/asset-production/building-production-granularity-v0.1.md](../../../../../docs/art-direction/asset-production/building-production-granularity-v0.1.md)。

**G0 整屋 Hero House 首轮候选（p2z19，2026-12-21，CANDIDATE / G0 FAIL 0/4）：** 按 `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO@0.1.0` 在 ComfyUI `http://10.1.1.200:8188` 用 SDXL Base text-to-image 生成 4 张 1024² 候选（seed `20261501–20261504`，steps 30、CFG 6.0、`dpmpp_2m/karras`，无 LoRA/ControlNet）。四张均为平视/低机位水彩或素描故事书插画，含天空、树木、草地/道路、院墙或邻屋，部分带签名；均非 31° 3/4 鸟瞰近正交，也无法直接去底。按 G0 门禁判定 FAIL：不进入 G1 变体扩产，不启动 P0 模块批产；建议下一轮优先“程序化 31° 底模 + 受控重绘”或真人整屋套件。详见 [validation/buildings-p2z19-g0-hero/README.md](validation/buildings-p2z19-g0-hero/README.md)。

**G0 整屋 Hero House 受控重绘（p2z20，2026-12-21，CANDIDATE / G0 FAIL 0/4）：** 复制独立 `godot-harness-p2z20-hero-base/`（Godot 4.8，1024×1024 中性灰底，`HERO_SCALE 18.0`、yaw 0.22）渲染 4 张 31° 单栋底模（灰泥红瓦 / 石构木瓦 / 木构茅草 / 带披屋），再按 `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.1.0` 在 ComfyUI 用 SDXL Base img2img（denoise 0.62、steps 30、CFG 6.0、`dpmpp_2m/karras`，无 LoRA/ControlNet，seed `20262001–20262004`）重绘。四张均保住 31° 屋顶+南立面、单栋轮廓与纯灰底（视角路线首次成立），但屋面/墙面仍为平涂体块，缺手绘瓦片、灰泥老化、木构与石基细节，手绘材质判 FAIL。另追加 6 组参数探针（Tile ControlNet s0.70–0.80 + denoise 0.80–0.90、水彩 LoRA 0.60–0.75 组合、无 CN denoise 0.80/0.88）：Tile CN 把底模平涂一起锁死，去 CN 后高 denoise 则结构/视角漂移且滑向光滑 3D 渲染。结论：不进入 G1 扩产、不启动 P0 模块批产；下一步需补手绘风格 LoRA/IP-Adapter 或 depth/canny ControlNet（需用户批准安装），或转程序化手绘贴图底模 / 真人整屋套件。详见 [validation/buildings-p2z20-hero-repaint/README.md](validation/buildings-p2z20-hero-repaint/README.md)。

**G0 整屋 Hero House 比例修正与房屋 40° 倾角口径（p2z21–p2z24，2026-12-21，CANDIDATE / 口径 CONFIRMED）：** 用户反馈 p2z20 房屋墙壁太矮、屋顶角度不够窄 → p2z21 加高墙（13.4→19）并收陡屋坡（14.6→20）；p2z22 进一步 wall_h 26、roof_h 26（屋坡更陡，约 62.6°）、平面 34×24、yaw 0.45（3/4 朝向露出山墙），并修正“不可见背坡仍被绘制”和“山墙端屋顶出挑尖角”两处程序化几何问题。随后用户提问“房屋用与地图不同角度是否更接近 demo”→ p2z23 用同一栋房屋对照 31°/40°/47°（墙高读感 +25%/+42%，屋顶收窄约 12%/22%，外框宽高比 0.84→0.78/0.74）；用户确认“就这样”，选定 **建筑约偏离垂直 40°**（`ground_y=cos40°≈0.766`、`height_y=sin40°≈0.643`）并写入 `AGENTS.md` §3.1、VIS-019 及配套标准；p2z24 以 40° 口径重渲 4 张底模（`godot-harness-p2z24-hero-tilt40/`，1024×1024 灰底，`HERO_SCALE 14.4`，yaw 0.45）。树木精灵仍为 31°，是否统一为 40° 记为 OPEN；四张底模均为 CANDIDATE，尚未送 ComfyUI 重绘、未登记资产。详见 [validation/buildings-p2z24-hero-tilt40/README.md](validation/buildings-p2z24-hero-tilt40/README.md)。

**G0 整屋 40° 受控重绘（p2z25，2026-12-21，CANDIDATE / G0 FAIL 0/4）：** 按 AGENTS.md §6 将重绘提示词升版登记为 `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.2.0`（`prompts/buildings/oblique-village-house-hero-repaint-v0.2.md`，建筑 40° 口径 + 显式手绘笔触/纸纹正向词 + 排除平涂/矢量/光滑 3D 负向词）；以 p2z24 四张 40° 底模运行 img2img（SDXL Base、denoise 0.62、无 LoRA/CN、seed 20262501–20262504）。结果：40° 视角与轮廓基本保留，但四张仍平涂、屋顶/屋脊变形，stone-shingle 与 wing 出现门窗/披屋结构漂移，手绘材质 FAIL；另做 2 组水彩 LoRA 探索（无 CN d0.68；Tile CN 0.65 d0.75）均无效。进一步确认当前服务端仅 SDXL Base + 水彩/战斗地图 LoRA + Tile CN 不足以产出 demo 级手绘材质。详见 [validation/buildings-p2z25-hero-repaint/README.md](validation/buildings-p2z25-hero-repaint/README.md)。

**G0 整屋 40° 参考图引导重绘（p2z26，2026-12-21，CANDIDATE / G0 CONDITIONAL PASS 4/4 手绘达标）：** 在 p2z25 确认本机 SDXL Base 管线无法产出平涂以外的手绘材质后，按 AGENTS.md §6 将重绘提示词升版登记为 `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.3.0`（工具适配层改为平台 `image_edit`，模型 `seedream_5.5`；图 1 = p2z24 40° 底模，图 2 = demo 手绘村庄裁图 `(1035,470,1435,705)` 3 倍放大）。结果：四张均出现 demo 级手绘笔触（瓦片/木瓦/茅草/灰泥/木构/毛石基座），背景仍为 (127,127,127) 纯灰，40° 3/4 鸟瞰与单栋轮廓保持；主要漂移为画面占比放大、山墙木构更明显、stone-shingle 墙体变为通体毛石、披屋略窄。seed 工具未暴露（记录留空）；候选均为 CANDIDATE，待真人美术审核，未登记资产。详见 [validation/buildings-p2z26-hero-repaint/README.md](validation/buildings-p2z26-hero-repaint/README.md)。

**G0 整屋 40° 参考图引导重绘·构图锁定版（p2z27，2026-12-21，CANDIDATE / G0 CONDITIONAL PASS）：** 针对 p2z26 的占比放大、山墙木构过多、stone-shingle 变通体石墙、披屋收窄，提示词升版为 `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.4.0`（锁定画面占比与正面/山墙比例、只在底模已有墙面/屋面画材质、不新增外露木桁架/半木构/柱子、stone-shingle 保持抹灰墙仅石基画毛石、披屋对齐、背景必须纯中灰 RGB(127,127,127)）。结果 4/4 手绘达标、背景均为 (127,127,127)；山墙木构减为细边梁，stone-shingle 恢复抹灰墙 + 石基，披屋更接近底模但略窄；残余偏差为屋檐/水彩投影较宽（W 0.73–0.82 vs 底模 0.64）、stone-shingle 投影接近右边缘（1532/1536）。stone-shingle 首轮因背景非纯灰被拒后重出（记录在 rejected_attempts）。详见 [validation/buildings-p2z27-hero-repaint/README.md](validation/buildings-p2z27-hero-repaint/README.md)。

**G0 Hero House 去灰底抠图与地图尺度读感（p2z28，2026-12-21，CANDIDATE / 探针通过）：** 对 p2z27 四张 1536² 候选做中性灰泛洪去底（容差 12、MinFilter(3)+GaussianBlur(0.8) 软边）得 RGBA 精灵，接触水彩软影暂保留为不透明像素；锚点沿用 Godot footprint 中心 root 等比换算：1024² `(512,668)` → 1536² `(768,1002)`（`p2z28-anchor-check.png` 核对同相对位置）；按统一缩放 `0.03022`（整张主体宽 ≈34 px，对应 demo 房屋在 1024 宽地图约 37 px）合成到 `m8-p2z10` 村庄底图与草地块，1×/2×/4× 读感对照（`p2z28-zoom-readability.png`）显示三种屋顶与灰泥/石基在 1× 均可读，4× 可见轻微 alpha 灰边（thatch/shingle 明显）。仍为 CANDIDATE，未做 Godot 内 RGBA 导入验证，未登记资产。详见 [validation/buildings-p2z28-hero-cutout-scale/README.md](validation/buildings-p2z28-hero-cutout-scale/README.md)。

**G0 Hero House 去烘焙阴影 + 引擎程序绘制阴影（p2z29，2026-12-21，CANDIDATE / 探针通过）：** 按用户选择“引擎程序绘制阴影”，用提示词 `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-SHADOWLESS@0.1.0`（image_edit / Seedream 5.5）对 p2z27 四张候选只去右侧和下方的烘焙地面投影；结果 4/4 左侧/顶部包围盒与 p2z27 完全一致（建筑本体未移动未缩放），右边/下边缩回建筑轮廓，背景角点仍为 (127,127,127)。去影抠图仍用中性灰泛洪（RGBA 精灵仅含建筑本体，锚点 `(768,1002)`）。新建 Godot 4.8 harness `godot-harness-p2z29-hero-engine-shadow/`：`hero_shadow.gdshader` 按 34×24 footprint、yaw 0.45、40° 地面压缩与全局左上光程序计算双层 SDF 软阴影（接触层偏移 (3.0,2.4)、投射层 (8.2,6.2)、feather 2.8、strength 0.92、暖灰 tint），以 multiply 方式叠在草地上，不烘焙进贴图。窗模式出图：近景 2×2（k=0.25）、村庄 1×（k=0.03022，与 p2z28 同位置同尺度）、强度档 0.70/0.92/1.10；对照显示引擎阴影更柔和、紧贴脚边并向右下散开，与树影同向，不再出现烘焙投影贴边/过宽问题。残余：`timber-thatch` 茅草轮廓仍有原始极细灰边；引擎阴影尚未按朝向/高度分层。仍为 CANDIDATE，未登记资产、未进主游戏。详见 [validation/buildings-p2z29-hero-engine-shadow/README.md](validation/buildings-p2z29-hero-engine-shadow/README.md)。

**全图统一太阳方向引擎阴影探针（p2z30，2026-12-22，CANDIDATE）：** 按用户口径“阴影应该都是 Godot 程序去做，这样可以模拟太阳方向等等”，新建 `harness/godot-harness-p2z30-sun-shadow/`：`sprite_sun_shadow.gdshader` 直接采样精灵自身 alpha，按统一太阳参数（地面方位角 az + 高度角 elev）实时反算投影与模糊，覆盖林团/阔叶/针叶/灌木/岩石；`hero_sun_shadow.gdshader` 将 p2z29 房屋 SDF 阴影改为同一 `sun_dir` 驱动（接触层 3.6×、投射层 10.2× 影长缩放）。同一场景输出三个太阳档：afternoon `az27 elev54`（基线，接近旧树影 0.62/0.21 口径）、noon `az65 elev72`（短影）、evening `az14 elev44`（长影）；三者所有精灵与房屋阴影同步转向/伸缩，无任何预生成或烘焙阴影贴图。仍为 CANDIDATE 探针：水面裁影、多影叠压加深尚未迁入，既有 p2v/p2w/p2x `shadow-crown-*` 与 p2u `shadow-blob-taper.png` 暂保留为历史探针。详见 [validation/buildings-p2z30-sun-shadow-engine/README.md](validation/buildings-p2z30-sun-shadow-engine/README.md)。

**统一太阳阴影管线补齐水面裁影与重叠软上限（p2z31，2026-12-22，CANDIDATE）：** 在 p2z30 基础上把逐层 `blend_mul` 改为离屏 `SubViewport` 覆盖度累加（`sprite_shadow_coverage.gdshader` + `hero_shadow_coverage.gdshader`，均 `blend_add`），由 `shadow_composite.gdshader` 统一乘色一次：覆盖度 `cov<=0.86` 原样通过、超出后单调收敛到 `0.92` 软上限（密林重叠不再发黑），并按对齐 water_mask `smoothstep(0.10,0.35)` 裁断水面上的影子。在合成测试底图（草地+右侧河道+左下池塘，非美术资产）上对照 naive（p2z30 逐层乘色）/ 统一软上限+关闭水面裁影 / 统一软上限+开启水面裁影 / 傍晚长影四张整图，另跑 3 林团+3 阔叶重叠压力组：水面 mask 区 7422 像素被裁回（最大通道差 68.3）；压力区暗像素（<45）由 4922 降到 1967（-60%），重叠核心不再近黑。仍为 CANDIDATE，未回灌真实 M8 地图，未登记资产。详见 [validation/buildings-p2z31-sun-shadow-water-overlap/README.md](validation/buildings-p2z31-sun-shadow-water-overlap/README.md)。

**统一太阳阴影管线 1× 村庄尺度验证（p2z32，2026-12-22，CANDIDATE）：** 把 p2z31 三支 coverage 阴影 shader 原样用于 1024×576 地图尺度的合成村庄场景（草地+环形土路+右下池塘+右侧河道，非美术资产）：10 栋 Hero House 按 p2z28 统一缩放 `k=0.03022`（主体约 34 px）沿环路布置，12 个 M4 精灵按地图尺度放于村内、塘边与河岸。对照 naive（p2z30 逐层乘色）/ 统一关水面裁影 / 统一完整 / 傍晚长影四张 1024×576 整图及 2× 局部：1× 下房屋与树木阴影同向、傍晚明显伸长；水面 mask 区 682 像素被裁回（最大通道差 60.0），河岸/塘边树影在岸线截断；全图 naive→unified 6838 像素有差异、暗像素（<75）9450→9048。仍为 CANDIDATE，合成底图非美术资产，未回灌真实 M8 地图，未登记资产。详见 [validation/buildings-p2z32-village-scale/README.md](validation/buildings-p2z32-village-scale/README.md)。

**统一太阳阴影管线性能压测（p2z33，2026-12-23，CANDIDATE）：** 在 1024×576、关闭 vsync 的 Forward+ 窗口下对比 naive（p2z30 逐层乘色）与 unified（p2z31 离屏 coverage + 软上限合成），每用例预热 20 帧、统计 90 帧：`mapfit-760`（p2z10 真实森林布局 760 节点 0.25× 总览）naive 18.77 ms / unified 18.46 ms（53.3 vs 54.2 FPS，draw calls 1137→1138）；`dense-100/300/600`（1× 精灵 + 10 栋 Hero House）unified 4.16 / 7.99 / 15.14 ms（naive 3.24 / 8.09 / 15.40 ms）。结论：离屏合成相对 naive 开销可忽略（±0.3 ms 内，100 casters 均值 +0.9 ms 但 p95 持平），瓶颈是逐 caster draw call；760 casters 总览约 54 FPS 未达 60，后续优化方向为合批/合图或按需更新 SubViewport。仍为 CANDIDATE，未登记资产。详见 [validation/buildings-p2z33-shadow-perf/README.md](validation/buildings-p2z33-shadow-perf/README.md)。

**统一阴影包围盒优化（p2z34，2026-12-23，CANDIDATE）：** 针对 p2z33 暴露的整屏阴影矩形填充开销，将每个 caster 的阴影 `ColorRect` 改为投影包围盒（精灵=全 alpha 支持包围盒+模糊半径；房屋=旋转 SDF AABB∪双层投影），新增 `sprite_shadow_coverage_bbox.gdshader` / `hero_shadow_coverage_bbox.gdshader`（仅 `screen = quad_origin + UV*rect_size`，数学不变）。同场景实测（关闭 vsync，90 帧）：`mapfit-760` full 19.34 ms → bbox **0.76 ms（25.4×，FPS 52→1309）**，阴影片元面积 448.3→0.6 Mpx；`dense-100/300/600` bbox 0.56 / 0.66 / 0.76 ms（full 3.31 / 8.33 / 15.95 ms）；draw call 数不变。full vs bbox 逐像素差异 0.032%–0.088%，最大通道差 30–52，肉眼不可辨；dense-600 bbox 与 p2z33 unified 差异同为 272 像素，full 基线可复现。仍为 CANDIDATE，未回灌 p2z31/p2z32 场景或真实 M8 地图。详见 [validation/buildings-p2z34-shadow-bbox/README.md](validation/buildings-p2z34-shadow-bbox/README.md)。

**统一阴影管线候选 v2：动态太阳包围盒 + 按需重绘（p2z35，2026-12-24，CANDIDATE）：** 将 p2z31 覆盖率数学与 p2z34 包围盒合并为 `shadow_sun_pipeline.gd`：按当前太阳（az/elev）与精灵缩放/翻转精确推导每 caster 的保守阴影包围盒（精灵=全 alpha 支持域经剪切/压缩映射+9-tap 半径；房屋=旋转 SDF AABB∪双层偏移+feather 余量），`set_sun()` 统一更新 uniform 与矩形；SubViewport 默认 `UPDATE_ONCE`，静态时不重绘。验证（村庄 1× 22 casters、dense-600 610 casters × 午后/正午/傍晚）：动态 bbox 与整屏参考最大通道差仅 ±1 LSB（差异 5–26 像素，0.001%–0.004%），零 >2 差；运行时切太阳（午后→正午→傍晚→午后）截图与按该太阳全新构建逐位一致。性能（1024×576，vsync off，午后）：dense-600 整屏 15.93 ms → 动态 bbox 每帧重绘 0.72 ms（面积 359.79→2.83 Mpx）→ 按需更新静态 **0.50 ms**（draw calls 862→252，p95≈2.0 ms 系统抖动）；村庄 1× 1.24→0.53→0.50 ms。切太阳成本（610 casters 交替 12 次）：`set_sun()` CPU 平均 2.63 ms（最大 3.02 ms），含一帧重绘端到端平均 4.79 ms（最大 5.21 ms）；村庄 `set_sun()` 0.16–0.18 ms。限制：逐帧连续日晕需节流/只更新可见 caster；无移动单精灵增量 API；flip_x 公式实现但未单独对照；elev 下限 8°；未接主游戏/真实 M8。详见 [validation/buildings-p2z35-dynamic-shadow/README.md](validation/buildings-p2z35-dynamic-shadow/README.md)。

**统一阴影管线候选 v3：世界坐标相机 + 裁剪 + 增量更新（p2z36，2026-12-24，CANDIDATE）：** `shadow_sun_pipeline.gd` 升级：caster 包围盒保持世界坐标，`shadow_world` 节点整体偏移 `-camera`；相机平移仅重算可见性与矩形；新增 `update_sprite_transform(id,pos,scale,flip_x)` / `update_house_position(id,pos)` 单 caster O(1) 增量更新（4–12 µs/次）。world mapfit-760（760 casters，4096×2304 世界 1×，1024×576 相机）：整屏 full 18.50 ms → dyn+按需更新+裁剪 **0.48 ms**（可见 91/760，阴影面积 448.27→0.517 Mpx，draw 797→37）；裁剪开/关帧时间几乎相同（0.53 vs 0.54 ms）因 Godot 渲染器已剔除视口外 CanvasItem，手工裁剪收益是可见统计与跳过矩形/uniform 写入；60 帧连续平移相机（+6,-3 px/帧）平均 **1.11 ms/帧**（p95 1.62 ms，set_camera CPU 0.68 ms）。像素等价：三相机中心 full vs dyn 差 46/14/0 像素（最大通道差 5/1/0），平移终点 36 像素（最大 5）；村庄运行时 5 精灵移动/缩放/翻转（3 个 flip_x）+2 房屋移动，增量 vs 全新构建 **0 像素差**（午后/傍晚均 0），vs 整屏参考 3/7 像素（±1 LSB）。期间修复两个探针自身问题：小数世界矩形导致亚像素漂移（改整数对齐 floor/ceil+2px 后残余 ≤46 px）、平移未同步 actor 根节点。未做：数万 caster 的空间索引（当前 set_camera/set_sun 均 O(N)）、增删 caster API、flip_x 与 Sprite2D.flip_h 镜像轴约定统一、真实 M8 回灌。详见 [validation/buildings-p2z36-camera-incremental/README.md](validation/buildings-p2z36-camera-incremental/README.md)。

**统一阴影管线候选 v4：真实 M8 布局全图回灌 + 世界空间水面 mask（p2z37，2026-12-24，CANDIDATE）：** 用现存真实 M8 数据（`M8-FOREST/validation/forest-layout-p2z2.json` 1007 植被 10 类 + `village-layout-p2z10.json` 12 房屋，共 1019 casters，世界 4096×2304）在 4 个真实相机（village/river-bank/field-upper/forest-east）1× 回灌 `shadow_sun_pipeline.gd` v4：新增 `camera_offset / water_world_origin / water_world_size`，将 M7 2048×1152 水面 mask 映射到世界并随相机对齐裁影（默认参数与 p2z31–p2z36 屏幕空间逐位兼容）；地形为 M7 离线合成 + water/road/field mask 代理底图（2× 上采样到 4096×2304，非 M8 原始 stitch 输出）。性能：村庄 full 24.10 ms → dyn+按需+裁剪 **0.47 ms**（可见 67/1019，面积 601.03→0.261 Mpx，draw 1061→42）；river-bank 122 可见 **0.58 ms**；60 帧平移平均 **1.27 ms/帧**（set_camera CPU 0.80 ms，可见 67–122）；1019 casters 切太阳 CPU 平均 **2.63 ms**（端到端 4.53 ms）。像素等价 full vs dyn：村庄 10/1/6 像素（±1 LSB），river-bank 326/207（最大 5），field-upper 9，forest-east 268，平移终点 33（均 ≤0.055%）；水面裁影开/关 5566 像素变化（河面树影被裁、岸上保留）。限制：conifer-b/bush-d/reed-cattail 用同科代理阴影 META；Hero House 自然尺寸小于 p2z10 房屋 footprint；未验证 zoom<1、增删 caster、空间索引与 flip_h 对齐。详见 [validation/buildings-p2z37-m8-backfill/README.md](validation/buildings-p2z37-m8-backfill/README.md)。

**统一阴影管线候选 v5：世界相机缩放（zoom）回灌（p2z38，2026-12-24，CANDIDATE）：** 在 p2z37 v4 基础上给 `shadow_sun_pipeline.gd` 增加 zoom：dyn 模式 `shadow_world` 按 zoom 缩放平移、世界视口裁剪 `view/zoom`、composite `rect_size=view/zoom` 使世界水面 mask 任意缩放对齐；full 参考模式把 sprite/house 根节点、尺度与 px_per_unit 投到屏幕。真实 M8 1019 casters 验证 0.25× 全图总览（center(0,0)，整张 4096×2304 铺满 1024×576）、0.5× 村庄(-820,-460)/河岸(120,120)、1.0× 回归：静态 dyn+按需+裁剪 **0.47–0.50 ms**（full ≈23.9–24.2 ms；0.25× 全图 1019 可见，面积 5.881 Mpx，draw 657）；0.5× 村庄 60 帧平移 **1.89 ms/帧**（set_camera CPU 0.99 ms，可见 263–340）；0.25× 全图切太阳 CPU 平均 **4.34 ms** + 端到端 7.92 ms。像素等价 full vs dyn：0.25× 午后 74 px（最大 4）/傍晚 104（最大 4），0.5× 村庄 48/42，1.0× 9（±1），0.5× 河岸 58，平移终点 26；均 ≤0.018%。水面裁影开/关：0.5× 河岸 2098 px（最大 55）、0.25× 全图 1761 px（最大 60），缩放后仍对齐。限制：地形仍为 M7 代理底图；阴影缓冲为屏幕分辨率（0.25× 全图即 1/4 世界像素精度）；actor 已加 mipmap 但未做 zoom LOD 切换；set_camera/set_sun 仍 O(N)。详见 [validation/buildings-p2z38-zoom-world/README.md](validation/buildings-p2z38-zoom-world/README.md)。

**统一阴影管线候选 v6：空间网格 + 延迟太阳 uniform + 动态增删 caster（p2z39，2026-12-24，CANDIDATE）：** `shadow_sun_pipeline.gd` 升级：512 世界像素空间网格（`set_camera`/视口查询只遍历相交单元）、延迟太阳 uniform（`set_sun` 仍 O(N) 重算包围盒并同步网格，仅对可见候选写 uniform）、运行时 `add_sprite/add_house/remove_caster`（槽位复用、重复删除返回 false）与 `get_visible_ids/bruteforce_visible_ids` 校验。真实 M8 1019 casters：0.25×/0.5×/1.0× dyn 与 p2z38 v5 逐位一致（**0 px**）；z0.5 村庄 489 候选/20 单元、z1.0 204/6，静态 **0.47–0.53 ms**，平移 1.98 ms/帧（set_camera CPU 0.95 ms），切太阳 CPU 3.66 ms，全部阶段网格 mismatch=0；动态测试（+30 精灵+2 房屋 → 移动 8 精灵+1 房屋 → 删除 18 caster，live 1033）add **0.042 ms**、move **0.015 ms**、remove **0.006 ms**，最终增量帧 vs 全新重建 dyn **0 px**、vs full 参考 51 px（最大 3）。16,304 casters 压测（4×4 平铺 M8，世界 16384×9216，623 网格单元，构建 647 ms）：静态 0.89–1.08 ms（z1.0/z0.5/z0.25），z0.5 平移 **4.14 ms/帧**（set_camera CPU 1.40 ms，候选均 393.1），切太阳 CPU **36.25 ms** + 一帧 39.59 ms（仍 O(N) 几何重算），mismatch=0。详见 [validation/buildings-p2z39-grid-lifecycle/README.md](validation/buildings-p2z39-grid-lifecycle/README.md)。

**运行时阴影模块打包与接入回归（p2z40，2026-12-24，CANDIDATE）：** 把 p2z39 v6 抽成自包含运行时目录 [runtime/sun_shadow/](runtime/sun_shadow/README.md)（`sun_shadow_world.gd` + `sprite_shadow_meta.json` + 5 个 shader + 接入契约 README，安装位置固定 `res://sun_shadow/`）；`sprite_shadow_meta.json` 收录 10 类 L3 精灵阴影参数（3 类同科代理标 `proxy_candidate`）、房屋参数与三档太阳/常量审计镜像。新建 `harness/godot-harness-p2z40-runtime-package/` 仅通过 `preload("res://sun_shadow/sun_shadow_world.gd")` 与 JSON 元数据回灌真实 M8：1007/1007 植被节点覆盖、unmapped 0、12 房屋；输出与 p2z39 dyn 逐像素 **0 px**（village 0.5× 午后/傍晚、overview 0.25×、river 0.5×），full vs dyn 48/42 px（与 p2z39 相同）；静态 **0.53 ms**（324 可见 / 489 候选 / draw 178）；运行时 `add_sprite`（JSON 参数）+`add_house` 冒烟 1019→1021→1019、重复删除返回 false、移回初始帧 0 px；网格 mismatch 全 0；包文件与 harness 副本 SHA-256 全部一致。详见 [validation/buildings-p2z40-runtime-package/README.md](validation/buildings-p2z40-runtime-package/README.md)。

**M4 装饰精灵第一批（L3，CANDIDATE）：** [M4-SPRITES/README.md](M4-SPRITES/README.md)（AI 生成透明底俯视树冠 A/B 56 px、林团 C 132 px、灌木 D 34 px；预乘 alpha 重采样 + 暖色校正变体；M7 整图上 52 节点引擎叠加，按 §6.3.1 zoom 1.0 = max zoom-in 核对比例，林带读感成立；AI 生成物许可/登记口径待真人/法务确认；模板数量与森林分布仍 OPEN）。

**样板执行顺序（PROPOSED，待实测修订）：**
0. **比例基线（用户确认 2026-12-16）**：游戏 max zoom-in ≈ demo 参考图 1942×1214 取景，1 世界 px ≈ 1 屏幕 px；harness 1024×576 下 **zoom 1.0 = max zoom-in 主判定视图**（z0.5 拉远、z2.0 仅细节检查非游戏视角）；见 `docs/art-direction/world-map-pipeline-standard-v1.0.md` §6.3.1；
1. 固化 P4 地形材质生产规范（见 [P4-TERRAIN-TEXTURE-SPEC.md](P4-TERRAIN-TEXTURE-SPEC.md)，DRAFT）；
2. 以现有草地候选为基础，完成第一块标准地表；
3. 制作草地 ↔ 裸土、草地 ↔ 麦田过渡样板（分层契约见 [P4-TRANSITION-SPEC.md](P4-TRANSITION-SPEC.md)，DRAFT）；
4. 森林、裸岩等第二批材质；
5. 世界地图实际拼接测试（放大/缩小/平铺/拼接观感）；
6. 真人美术评审后再批准正式入库。

R1–R6 原始实验与失败记录全部保留备查；P4 技术验证与文档可继续推进，但**现有贴图/模型不因路线确定而自动批准**，许可与美术验收仍是独立门禁。

**现行渲染参数 / 配色 / 工作流登记**：见 [RENDER-PARAMS-REGISTER.md](RENDER-PARAMS-REGISTER.md)（随每轮探针更新，当前基线 p2z10-m8 / `fefec4e`）。

## 未完成与 OPEN

- 未做去底抠图、透明 PNG、轴心与尺度统一；未出 LOD；未测运行性能。
- 未做地块贴图的边缘退化与无缝化；麦田/青绿作物的季节与生长阶段变体待设计确认。
- 树木、岩石的具体品类与地域外观目录仍属 OPEN；干裂旱地是否单独立为地表变体待确认。
- 主路线已定为 P4 程序化地形 + 手绘贴图（VIS-018）；P2 底模、P3 ControlNet 保留 OPEN 辅助实验。P1 Fixedbot LoRA、P2.1 水彩 LoRA 仍为待评审候选，许可待真人/法务复核。候选清单、许可风险与安装通道见 [MODEL-PLAN.md](MODEL-PLAN.md)。

## 下一步建议（PROPOSED，需人工/美术方向确认）

1. 评审 R1–R4 候选：确认 wheat-r2-55 是否仍为麦田地表对照方向；青绿 67 是否保留为绿色地表弱方向；干裂旱地（R2/R3/R4 岩石地表）是否另立变体；R4-74 密穗麦田是否另议；其余 reject 归档。
2. P4 主路线推进：先固化材质生产规范，再做第一块标准地表与相邻过渡样板；程序化层负责区域/边界/过渡/分布，材质层逐类出独立贴图，渲染层统一光照与色彩。单体精灵的参考图/ControlNet 约束保留为 P3 辅助实验，不在主链路内。
3. 麦田地表：在保住垄行节奏的前提下修正残秆/密穗条带重复与色调，补无缝化 pass 后在 harness 复测平铺。
4. 青绿作物与岩石地表：先重新界定资产类别（单一作物表面 / 干裂地表贴图 / 单体精灵），再决定提示词方向与是否更换风格模型。

## 审核路径

按 `docs/asset-management/review-version-release-v1.md`：候选稿 → 真人视觉评审 → 技术检查 → 决定是否修正提示词或进入后续加工。本 README、两份 `generation-records*.json` 与 Godot 截图均不构成资产登记或批准。
