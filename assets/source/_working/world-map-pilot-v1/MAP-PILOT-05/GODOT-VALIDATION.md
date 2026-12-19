# MAP-PILOT-05 Godot 游戏内验证记录

**状态：** 静态候选稿的独立 harness 观感验证；**不构成技术审核通过，不代表可入库或可进游戏。** 验证结论仅针对本轮所选候选在该 harness 场景下的表现。

## 1. 验证环境

| 项 | 值 |
|---|---|
| 引擎 | Godot 4.7.2.stable.mono（官方） |
| 渲染后端 | GL Compatibility（OpenGL 3.3） |
| 本机 GPU | NVIDIA GeForce RTX 4060 Laptop GPU（566.26 驱动） |
| 工程位置 | 仓库外独立 harness：`D:\kudi-godot\map-pilot05-harness`（不影响主游戏） |
| 仓库内留存 | 场景/脚本快照：[harness/godot-harness/](harness/godot-harness/)；截图：[validation/godot/](validation/godot/) |
| 背景贴图 | MAP-PILOT-04 G 轮无缝草地 `grassland-ground-texture-c04-g-20261234-seamless-1024.png` |

> 说明：候选稿由远端 ComfyUI（RTX 5070）生成；本验证在本机 4060 Laptop 上运行，二者不是同一 GPU。harness 用 `Image.load_from_file` 直接载入，绕过 Godot 导入器，因此不反映 sRGB/压缩/mipmap 导入设置（与 MAP-PILOT-04 同一限制）。

## 2. 验证方式

- 相机 2D 正俯视，视口 1280×720，1 世界单位 = 1 像素；
- 单体类（tree/rock）：候选图居中叠在草地背景上，zoom 1.0 截图；
- 地块类（wheat/green）：候选图以 2048×2048 区域平铺，zoom 1.0 与 0.5 截图，检查重复规律与边界；
- **未做抠图去底**：候选自带的浅灰/底色矩形在场景中直接可见，这是预期证据，不代表最终素材效果。

## 3. 逐候选结论

| 截图 | 候选 | 类别 | harness 观察 | 结论（AI 初筛） |
|---|---|---|---|---|
| [tree-r2-51-z1.00](validation/godot/tree-r2-51-z1.00.png) | nature-tree-a-r2-20261251 | 单体树 | 灰底矩形整块压在草地上；树干与分枝在树冠中外露；画面底部残留伪建筑蓝图/文字面板；轮廓未封闭，无法直接抠图 | **不通过**：视角与杂物问题在引擎内复现 |
| [rock-r2-54-z1.00](validation/godot/rock-r2-54-z1.00.png) | nature-rock-a-r2-20261254 | 单体岩石 | 满屏碎石土地表，不是中心一组石堆；可作为"岩石地表"方向另立变体，不能作为单体精灵 | **不通过（按单体简报）**；岩石地表方向留待后续评估 |
| [wheat-r2-55-z1.00](validation/godot/wheat-r2-55-z1.00.png) / [z0.50](validation/godot/wheat-r2-55-z0.50.png) | field-wheat-a-r2-20261255 | 麦田地块 | 垄行走向与单一表面成立；绿色残秆条带在 2×2 平铺中对称重复，规律明显；整体偏干秸秆写实质感，手绘层次弱 | **部分成立**：可作下一轮麦田地表的对照方向，平铺去重与色调需修正 |
| [wheat-r1-45-z1.00](validation/godot/wheat-r1-45-z1.00.png) / [z0.50](validation/godot/wheat-r1-45-z0.50.png) | field-wheat-a-20261245 | 麦田地块（R1 对照） | 中部杂物（草捆/篮状）在 2×2 平铺中重复 4 次，非常显眼；棕黄色调单调 | **不通过**：杂物与重复问题在引擎内确认 |
| [green-r2-57-z1.00](validation/godot/green-r2-57-z1.00.png) / [z0.50](validation/godot/green-r2-57-z0.50.png) | field-green-a-r2-20261257 | 青绿作物地块 | 抬升苗床/田块网格铺满画面，浅色路网分隔；2×2 平铺下区块对称重复明显，不是单一作物表面 | **不通过**：田块边界先验未被压制 |

### R3 验证（独立 harness `D:\kudi-godot\map-pilot05-r3-harness`，快照在 `harness/godot-harness-r3/`）

| 截图 | 候选 | 类别 | harness 观察 | 结论（AI 初筛） |
|---|---|---|---|---|
| [wheat-r3-63-z1.00](validation/godot/wheat-r3-63-z1.00.png) / [z0.50](validation/godot/wheat-r3-63-z0.50.png) | field-wheat-a-r3-20261263 | 麦田地块 | 垄行节奏未恢复；斜向细秆单调棕调，平铺中横向接缝可见；作物身份弱 | **不通过**：未优于 R2-55 |
| [rock-r3-65-z1.00](validation/godot/rock-r3-65-z1.00.png) / [z0.50](validation/godot/rock-r3-65-z0.50.png) | nature-rock-ground-a-r3-20261265 | 裸岩地表（拟） | 读作干裂旱地/泥板裂纹网络，深色石缝过深；不是碎石堆；平铺中心接缝可见 | **另议**：可作干裂地表变体，不按单体石堆简报通过 |
| [green-r3-67-z1.00](validation/godot/green-r3-67-z1.00.png) / [z0.50](validation/godot/green-r3-67-z0.50.png) | field-green-a-r3-20261267 | 青绿作物地块 | 田块网格/路网先验被压住；表面斑驳噪声、十字接缝明显，偏灰橄榄绿，作物身份弱；2×2 平铺交叉缝可见 | **部分成立**：网格方向成功，表面质感与色调待修 |

> R3 仅抽 3 张代表候选入 harness；其余 5 张为目检结论，未做引擎内平铺验证。

### R4 验证（独立 harness `D:\kudi-godot\map-pilot05-r4-harness`，快照在 `harness/godot-harness-r4/`）

R4 = SDXL Base + P1 候选 LoRA `dnd-battlemaps-sdxl-base10-fp16.safetensors`（权重 0.8，CFG 5.0，steps 32）；LoRA 选型与许可仍待真人复核。

| 截图 | 候选 | 类别 | harness 观察 | 结论（AI 初筛） |
|---|---|---|---|---|
| [wheat-r4-71-z1.00](validation/godot/wheat-r4-71-z1.00.png) / [z0.50](validation/godot/wheat-r4-71-z0.50.png) | field-wheat-a-r4-20261271 | 麦田地块 | 麦穗可读但密铺成近景旋流，无作物垄行节奏；2×2 平铺对称重复，中部/十字接缝可见，色调偏单一金棕 | **不通过**：未形成可复用麦田地表 |
| [rock-r4-75-z1.00](validation/godot/rock-r4-75-z1.00.png) / [z0.50](validation/godot/rock-r4-75-z0.50.png) | nature-rock-ground-a-r4-20261275 | 裸岩地表（拟） | 仍读作干裂旱地/石板裂纹马赛克，非紧凑石堆；平铺边缘缝可见，与 R3-65/66 同方向 | **另议**：干裂地表变体方向，不按单体石堆通过 |
| [green-r4-77-z1.00](validation/godot/green-r4-77-z1.00.png) / [z0.50](validation/godot/green-r4-77-z0.50.png) | field-green-a-r4-20261277 | 青绿作物地块 | 退回方格村落/战棋地图：地块、路网、林木、石块、水塘；重复区出现白色十字缝，不是单一作物表面 | **不通过**：LoRA 战棋地图先验强化了场景构图 |

> R4 仅抽 3 张代表候选入 harness；其余 5 张为目检结论（见 `validation/candidates-overview-r4.png`），未做引擎内平铺验证。
> 运行方式备注：本机 Godot `--headless` 模式在 GL Compatibility 下无法创建渲染上下文并卡住；R4 改用窗口模式运行，harness 截完图后自动退出。

### R5 LoRA 权重隔离扫描（未入 harness，仅静态目检）

R5 同 seed、同采样口径（steps 32 / cfg 5.0 / 1024²）对照三条件：裸 Base（无 LoRA）、P1 LoRA 0.6、R4 已归档的 LoRA 0.8；每类地形 1 个 seed，共 6 张新候选（记录见 `outputs/generation-records-r5.json`，对照图 `validation/candidates-overview-r5.png`）。

| 地形 | 裸 Base | LoRA 0.6 | 对照 R4 LoRA 0.8 | 静态结论（AI 初筛） |
|---|---|---|---|---|
| 麦田 20261271 | 密穗近景旋流，无垄行 | 与裸 Base 几乎一致 | 密穗旋流 | **三条件近一致**：LoRA 权重不是麦田问题的主因 |
| 裸岩 20261275 | 干裂石板裂纹马赛克 | 与裸 Base 几乎一致 | 干裂石板 | **三条件近一致**：岩石先验来自 Base/提示词，非 LoRA 强度 |
| 青绿 20261277 | 方格战棋/村落地块 | 与裸 Base 几乎一致 | 方格堡寨地图 | **三条件近一致**：网格先验未被 0.6 或 0.8 压制 |

> R5 未另起 Godot harness：三条件与 R4 代表候选视觉近重复，平铺接缝/重复规律沿用 R4 已记录结论；本轮为参数隔离扫描，不新增引擎内证据。LoRA 在 0.6–0.8 区间对画面影响很弱，**继续调 LoRA 权重已无收益**。

### R6 水彩 LoRA 探针（未入 harness，仅静态目检）

R6 = 裸 SDXL Base + ostris 水彩 LoRA 1.0（候选，apache-2.0 标签，许可待复核）；提示词文本、采样口径（steps 32 / cfg 5.0 / 1024²）与 seed 沿用 R5，基准为 R5 裸 Base 图；共 3 张（记录见 `outputs/generation-records-r6.json`，对照图 `validation/candidates-overview-r6.png`）。

| 地形 | R6 水彩 LoRA 1.0 静态观察 | 静态结论（AI 初筛） |
|---|---|---|
| 麦田 20261271 | 主体被冲成空白米色 wash，边缘留白纸缺口，无作物/垄行结构 | **不通过**：风格化抹掉主体细节 |
| 裸岩 20261275 | 仍是干裂石板裂纹马赛克，仅边缘柔化 | **另议**：结构先验未改善 |
| 青绿 20261277 | 方格地块网格未消，地块被水彩晕染柔化 | **不通过**：网格先验依旧 |

> R6 未另起 Godot harness：静态目检阶段即已观察到主体/结构问题，平铺接缝结论沿用 R4/R5；本轮不新增引擎内证据。风格 LoRA 只改变表面观感，不能约束地形布局。

### R2M 混合探针 A：离线 CPU 合成（2026-12-15）

P4 第一块标准地表的前置探针：取 R2M 唯一低频底图 + 中景细节层（近景为同图 1/4 缩放），在 CPU 上按三种混合确定性合成，隔离混合方式对观感的影响。对照图 `validation/r2m-blend-comparison.png`；离线合成脚本 `harness/compose_blend_variants.py`。

| 混合 | 统计（均值 / 亮度 sd） | 目检（AI 初筛） |
|---|---|---|
| alpha（现有 Sprite2D 调制近似，mid 0.85 / fine 0.40） | 116.6 / 5.09 | 与既有 R2M 观感最接近，草色与笔触层次平稳，可作为基线 |
| overlay | 109.9 / 10.09 | 笔触对比与鲜绿饱和度都被抬升，边缘出现亮边；是否可接受需美术裁定 |
| multiply | 27.6 / 2.96 | 整体压到近黑深绿，作为地表底色不可用，排除 |

### R2M 混合探针 B：引擎内 Shader 对照（2026-12-15，GLES3 harness）

在 Godot 4.7.2 GLES3 窗口 harness 内实际跑通 Shader 叠加：底图 4096×2304 以 Sprite2D 平铺一次，细节层 2048 以 ColorRect 覆盖全屏，canvas_item `ShaderMaterial` 按 world 坐标采样细节层，分别以 mix / overlay / multiply 合成；五档 zoom（0.3125 / 0.5 / 1.0 / 2.0 / 4.0）+ 平铺边界 seam 截图。

- 仓库外工程：`D:\kudi-godot\map-pilot05-r2m-shader-harness`；代码快照 [harness/godot-harness-r2m-shader/](harness/godot-harness-r2m-shader/)；截图 [validation/godot/r2m-shader/](validation/godot/r2m-shader/)；对照总览 `validation/r2m-shader-engine-comparison.png`。
- 引擎视口截图统计（RGB 均值 / 亮度 sd，三档缩放间基本稳定）：

| 混合 | 均值 / sd | 目检（AI 初筛） |
|---|---|---|
| mix（strength 0.85） | 94.1 / 41.1 | 草色与笔触层次最平稳，暂作基线 |
| overlay（strength 0.85） | 87.3 / 41.4 | 整体略深、对比与 mix 接近；是否采用待美术裁定 |
| multiply（strength 1.0） | 41.2 / 23.8 | 明显压暗成橄榄深绿，引擎内同样排除 |

- 缩放与接缝观察：z2.0 平铺边界处未见硬拼接缝；z4.0 笔触发软（线性/mipmap 模糊，无硬像素锯齿）；z0.3125 远观有轻微横向条带，疑似源自素材本身，需后续定位。

**探针 B 仍未覆盖的门禁（不得误读为 Shader 验证已通过）：**
- harness 用 `Image.load_from_file` 直载，**绕过 Godot 导入器**：纹理 sRGB 标志、压缩格式、mipmap LOD 均未按主游戏管线验证。
- Shader 未声明/处理 sRGB↔线性空间转换；离线 A 与引擎 B 的数值口径不同（离线 alpha 均值 116.6 vs 引擎 mix 94.1），**不可直接对比**。
- 未测连续缩放闪烁、真实显存/帧时间/Draw Call；未评估主游戏现有地表渲染结构的接入方式。
- 本 harness 只合成 base + detail 两层；R2M 原方案的近景 1/4 缩放层未在引擎内叠加。
- 早期全屏 compositor 原型受 2D shader 内置变量约束未跑通，未归档；本次可复用的是探针 B 的双图层 + `hint_screen_texture` 路线。

R2M 正式 Shader 组合验证仅**部分关闭**：三模式引擎内渲染与 multiply 排除已确认；色彩空间处理、导入管线、性能与主游戏接入仍是 OPEN 门禁，见 `P4-TERRAIN-TEXTURE-SPEC.md` §7 与 R2 README §14.2。

### R2M 探针 C：导入管线（`.import` / 压缩 / mipmap，2026-12-15）

目的：隔离 Godot 导入器对像素与远观采样的影响。工程 `D:\kudi-godot\map-pilot05-r2m-import-harness`；代码快照 [harness/godot-harness-r2m-import/](harness/godot-harness-r2m-import/)；截图 [validation/godot/r2m-import/](validation/godot/r2m-import/)；总览 `validation/r2m-import-pipeline-comparison.png`。

三路同一张 mix 合成：
- **direct**：`Image.load_from_file` 直载 PNG（探针 B 口径，绕过导入器）；
- **import**：`res://` 默认导入（`compress/mode=0` 无损、`mipmaps/generate=false`、`vram_texture=false`）；
- **mip**：`res://` 导入且 `mipmaps/generate=true`。

| 路径 | z0.3125 与直载 MAE / max | z1.0000 | z4.0000 | 结论（AI 初筛） |
|---|---|---|---|---|
| import 无损 | 0 / 0 | 0 / 0 | 0 / 0 | 与直载逐像素一致，无损导入未引入可观察色差 |
| mip | 1.94 / 24 | 0 / 0 | 0 / 0 | mip 链仅在缩小档参与采样；1.0 与放大档一致 |

缓存体积：源 PNG base 3.31 MB / detail 6.62 MB；无损 ctex 2.94 / 5.59 MB；含 mip ctex 4.73 / 7.56 MB。

实现要点：mipmap 必须在 shader uniform 声明 `filter_linear_mipmap`、基图层 CanvasItem 过滤器设为 `LINEAR_WITH_MIPMAPS`，否则采样器不取 mip（首轮 mip 档与直载完全一致，即此原因）。

**探针 C 仍未覆盖（OPEN）：**
- 只测无损压缩；VRAM / ETC2 / BPTC 等压缩模式的色块与伪影未测；
- `.import` 侧车无显式 sRGB 参数，Shader 未做 sRGB↔线性转换，色彩空间口径仍未验证；
- 未测帧时间 / 显存 / Draw Call；仍在独立 harness，未接入主游戏渲染结构；
- 近景 1/4 缩放层未在引擎内叠加。

### 主游戏接入评估（2026-12-15，只读检查 `monster` 仓库，未改动主游戏）

- Godot 工程：4.7.2 mono，渲染器 **Forward Plus**，C#；主场景 `src/Wager/Scenes/Main.tscn` 为 `Node` + `Control` DebugHud。
- 现有地图：`src/Wager/Sim/Map/WorldMap.cs` 是纯 C# 拓扑（四城环形 + 商道），经 `Main.cs` 投影到 HUD 文本视图；场景内**没有** Node2D / Sprite2D / TileMap / 地表 Shader 层。
- 地图数据：`game-map/maps/world/index.yaml` extent 4096×2304，`terrain.bin` 512×288 i16 网格；当前没有栅格贴图绑定到 Godot 场景。
- 结论：主游戏尚无地表渲染结构可供 R2M 贴图对接；接入评估只能到"缺少可挂载的地表节点层"这一层。实际挂载点、相机/LOD、混合 Shader 归属需等地图表现层立项后再评估。
- 后端差异：本试点 harness 全部跑在 **GLES3（Compatibility）**，主游戏目标为 **Forward Plus**；纹理采样、sRGB、压缩与性能表现需在 Forward Plus 场景复测，harness 证据不能直接搬用。
- 运行时口径：主仓库 ADR-0003 记录 Bevy/Rust 迁移为 Accepted；用户 2026-12-15 明确「暂时停止 Bevy，按 Godot 推进」。本试点以 Godot 为当前目标运行时；ADR-0003 主仓库原文未改动，若后续迁移重启，美术资产的运行时适配需重新评估。

### R2M 探针 D：Forward Plus 后端复测（2026-12-15，Vulkan 1.3）

探针 C 在 GLES3（Compatibility）完成；主游戏目标后端为 Forward Plus，故同工程复制一份切到 `forward_plus` 复测。工程 `D:\kudi-godot\map-pilot05-r2m-fp-harness`；快照 [harness/godot-harness-r2m-fp/](harness/godot-harness-r2m-fp/)；截图 [validation/godot/r2m-fp/](validation/godot/r2m-fp/)；总览 `validation/r2m-fp-backend-comparison.png`。

- 后端：Vulkan 1.3.289 / Forward+ / RTX 4060 Laptop；三路 direct / import / mip，三档缩放，与探针 C 同口径。
- **跨后端对比（FP 视口截图 vs GLES3 探针 C 同名截图）**：MAE 0.118–0.127，最大绝对差 1，属像素取整级；三档缩放、三路一致。
- FP 内部：import 与 direct 逐像素一致（MAE 0）；mip 仅 z0.3125 缩小档与 direct 有差（MAE 1.938 / max 24），1.0/4.0 档一致——与 GLES3 行为相同。

**结论（AI 初筛）：** 在本双图层 mix 合成上，GLES3 与 Forward Plus 后端无可观察差异；探针 B/C 的观感结论可沿用到 FP。探针 D 仍未覆盖：帧时间/显存/Draw Call、sRGB↔线性转换、VRAM/ETC2/BPTC 压缩伪影、连续缩放闪烁、近景 1/4 缩放层；且仍在独立 harness，未进主游戏地图表现层场景。

### T2 过渡探针 E：草地 ↔ 麦田离线 CPU 过渡原型（2026-12-15）

P4 过渡样板第一块可对照方向（T1 草地 ↔ 裸土缺 B 侧材质，当前阻塞）。按 [P4-TRANSITION-SPEC.md](P4-TRANSITION-SPEC.md) §5 契约在 CPU 上确定性合成：A 侧 R2M 草地细节层（2048² 缩放到 1024²），B 侧 wheat-r2-55（1024²）；垂直分区边界 + 行向平滑随机扰动（±48px，seed 20261215），mix 基线（沿用探针 A/B 结论），扫描过渡带宽 0 / 16 / 32 / 64 / 128px。脚本 [harness/transition_t2_offline.py](harness/transition_t2_offline.py)；产物 [validation/transition/](validation/transition/)；总览 `validation/transition/t2-transition-sheet.png`；统计 `validation/transition/t2-transition-stats.json`。

| 带宽 | 整体亮度均值 / sd | 左（草）均值 / sd | 右（麦）均值 / sd | 目检（AI 初筛） |
|---|---|---|---|---|
| 0px（硬切） | 123.46 / 13.32 | 117.17 / 7.46 | 129.82 / 15.16 | 扰动曲线上硬切，扇贝形接缝清晰可见 |
| 16px | 123.44 / 13.26 | 117.17 / 7.46 | 129.82 / 15.16 | 边缘仍偏 crisp，扇贝轮廓可读，两侧条带未混入 |
| 32px | 123.43 / 13.19 | 117.17 / 7.46 | 129.82 / 15.16 | 接缝略柔，边界轮廓仍可辨 |
| 64px | 123.41 / 13.07 | 117.17 / 7.46 | 129.82 / 15.16 | 接缝柔化；麦田竖向垄行透进草地侧，混合带成黄绿混杂条带，缺中间覆盖（裸土/杂草边缘） |
| 128px | 123.42 / 12.86 | 117.24 / 7.45 | 129.74 / 15.14 | 带宽占比过大，垄行在混合带内糊散；整体 sd 略降 |

**观察结论（AI 初筛）：** 窄带内两侧材质身份保留；纯运行时 cross-fade 没有中间地表覆盖，64px 以上过渡带出现混杂脏条带。过渡带宽、是否需要专用过渡贴图/边缘退化层，以及运行时 mask 混合 vs 预烘焙条带，均待原型复测与美术裁定（契约 §7 OPEN）。

**探针 E 局限（OPEN，不得误读为过渡方案已通过）：**
- 离线 CPU 合成，非引擎内 Shader；未做 sRGB↔线性色彩空间转换；
- 草地仅用细节层缩放，未叠 R2M 低频底图与近景 1/4 缩放层；麦田候选未做无缝化 pass；
- 带宽、扰动幅度、混合曲线为原型扫描初值；世界单位与网格基准未定；
- 两侧素材均为 CANDIDATE，未通过真人双审核；本探针只验证过渡混合机制，不构成素材验收。

### T2 过渡探针 F：引擎内 mask 混合（2026-12-15，Forward Plus）

目的：在主游戏目标后端 Forward Plus 内验证运行时 shader mask 混合路线可渲染，并与离线探针 E 对照。工程 `D:\kudi-godot\map-pilot05-t2-transition-harness`；代码快照 [harness/godot-harness-t2-transition/](harness/godot-harness-t2-transition/)；截图 [validation/godot/t2-transition/](validation/godot/t2-transition/)；对照总览 `validation/transition/t2-engine-offline-comparison.png`；统计 `validation/transition/t2-engine-compare-stats.json`；对照脚本 [harness/transition_t2_engine_compare.py](harness/transition_t2_engine_compare.py)。

- 两张直载贴图（草地细节层缩放到 1024²、麦田 1024²），canvas_item ShaderMaterial 按世界 x + 两层正弦扰动边界做 smoothstep 混合；带宽扫描 32 / 64 / 128px，缩放 1.0 / 2.0。
- **与离线探针 E 对照（z1.0）**：过渡带外左右 128px 条带 MAE 0.0（逐像素一致）；整体 MAE 1.16–1.17，最大差 49–124，差异全部落在过渡带内，来源是边界扰动形态不同（E 随机游走 vs F 正弦近似），不是混合误差。

| 带宽 | 整体 MAE / max | 左条带 MAE | 右条带 MAE | 引擎亮度均值 / sd |
|---|---|---|---|---|
| 32px | 1.165 / 124 | 0.0 | 0.0 | 123.30 / 13.12 |
| 64px | 1.160 / 90 | 0.0 | 0.0 | 123.33 / 13.01 |
| 128px | 1.173 / 49 | 0.0 | 0.0 | 123.41 / 12.81 |

- 引擎内观察：三档带宽渲染正常，无硬接缝、无采样报错；2× 放大过渡带柔化，麦田垄行仍透入草地侧，与探针 E 观感一致。

**结论（AI 初筛）：** 运行时 shader mask 混合在 Forward Plus 后端可复现离线合成，该路线技术可行。

**探针 F 仍未覆盖（OPEN）：**
- 边界扰动为正弦占位，正式边界须由程序化层真实噪声/栅格 mask 驱动；
- 未做 sRGB↔线性色彩空间转换；直载绕过导入器，压缩格式/mipmap/性能未测；
- 带宽档位、中间覆盖层、运行时 mask 混合 vs 预烘焙过渡条带仍待美术裁定；
- 两侧素材均为 CANDIDATE，未通过真人双审核。

### 探针 H：mask 驱动多标签渲染（2026-12-15，Forward Plus）

目的：把探针 G 的标签栅格接入渲染层，验证「程序化分区 mask → 按标签采样贴图」通路，跑通 P4 最小闭环原型。工程 `D:\kudi-godot\map-pilot05-partition-render-harness`；代码快照 [harness/godot-harness-partition-render/](harness/godot-harness-partition-render/)；截图 [validation/godot/partition-render/](validation/godot/partition-render/)。

- 输入：探针 G 的 512×288 标签 mask（1 草地 / 2 麦田 / 3 裸土占位）；草地、麦田贴图直载；裸土为 Shader 内占位纯色（`0.573, 0.486, 0.376`）。
- mask 最近邻采样，避免边界标签值被插值成中间值；canvas_item Shader 按标签分支采样对应贴图。
- 引擎内观察：三标签区域与 mask 布局一致，草地/麦田贴图落在对应分区；边界为硬标签切边，过渡带按 P4 契约后置；裸土仅占位色，无地表材质。

**结论（AI 初筛）：** mask 驱动多标签渲染在 Forward Plus 后端可跑通；「程序化分区 → 标签 mask → 分区贴图渲染」最小闭环原型成立。

**探针 H 仍未覆盖（OPEN）：**
- 硬标签边界未做过渡；邻接地形过渡须接探针 E/F 的 mask 混合方案；
- mask 最近邻采样在放大档的边界锯齿/各档缩放表现未系统测量；
- 未接真实地形类别目录与主游戏 `WorldMap` 拓扑；裸土无已批准材质；
- 未做 sRGB↔线性转换、压缩模式与性能测量；草地/麦田贴图均为 CANDIDATE，未通过真人双审核。

### 探针 I：R2M 纹理压缩模式对照（2026-12-15，Forward Plus）

目的：补齐探针 C 只测无损的缺口，对照 Godot 4.7 纹理导入的压缩模式。工程 `D:\kudi-godot\map-pilot05-r2m-compress-harness`；代码快照 [harness/godot-harness-r2m-compress/](harness/godot-harness-r2m-compress/)；截图 [validation/godot/r2m-compress/](validation/godot/r2m-compress/)；总览 `validation/r2m-compress-comparison.png`；统计 `validation/r2m-compress-stats.json`；脚本 [harness/compress_compare.py](harness/compress_compare.py)。

**Godot 4.7 实际编码口径（实测侧车，非假设）：**

| `compress/mode` | 导入类型 | 本机产物 | ctex 合计 |
|---|---|---|---|
| 0 | Lossless 无损 | 普通 ctex，`vram_texture=false` | 8.53 MB |
| 1 | Lossy | 普通 ctex，`vram_texture=false` | 0.39 MB |
| 2 | VRAM 压缩 | `imported_formats=["s3tc_bptc"]`，`vram_texture=true` | 6.82 MB |

> 纹理导入器没有单独的“未压缩”模式；mode=2 在本机桌面端产出 BPTC/BC7。本机不产出 ETC2/ASTC，移动端编码不在本探针验证范围。

**以 lossless 为基准的视口截图差异（MAE / max，三档缩放）：**

| 压缩档 | z0.3125 | z1.0000 | z4.0000 | 亮度 sd 变化 |
|---|---|---|---|---|
| lossless | 0 / 0 | 0 / 0 | 0 / 0 | 6.82 / 6.95 / 6.87 |
| lossy | 2.494 / 40 | 2.948 / 26 | 2.380 / 23 | 6.52 / 6.62 / 6.61（略平滑） |
| bptc | 2.591 / 22 | 3.630 / 24 | 2.586 / 19 | 7.34 / 7.93 / 7.38（对比略抬、均值略低） |

**观察（AI 初筛）：** 三档在默认/1×/4× 档均未出现严重色块伪影或可辨方块；lossy 体积最小（0.39 MB）但笔触细节被轻微抹平，亮度 sd 下降；bptc 体积 6.82 MB，笔触略软、局部色彩轻微漂移。压缩档取舍属美术/性能权衡，须结合实测显存与帧时间后定版，本探针不指定生产压缩模式。

**探针 I 仍未覆盖（OPEN）：**
- sRGB↔线性色彩空间转换与色差校准未做；直载/导入口径仍未与正式 Shader 对齐；
- 未测移动端 ETC2/ASTC 编码；未测 mipmap 与压缩组合、压缩后各向异性/过滤行为；
- 未测真实显存、帧时间、Draw Call；连续缩放闪烁未评估；
- 贴图仍为 CANDIDATE，未通过真人双审核。

### 探针 J：逐标签 one-hot 通道软过渡渲染（2026-12-15，Forward Plus）

目的：在探针 H 多标签场景上把硬切边换成通道级软混合，验证过渡能否由 mask 直接驱动。工程 `D:\kudi-godot\map-pilot05-partition-soft-harness`；代码快照 [harness/godot-harness-partition-soft/](harness/godot-harness-partition-soft/)；截图 [validation/godot/partition-soft/](validation/godot/partition-soft/)；H/J 对照 `validation/partition-soft-hard-vs-soft.png`。

- **关键约束（实测发现）：** 单通道索引 mask（值 1/2/3）做线性过滤时，非相邻标签边界会产生错误中间值（如草地 1 ↔ 裸土 3 插值出 2，错误召唤麦田）。程序化层必须输出**逐标签 one-hot 通道 mask**（R 草地 / G 麦田 / B 裸土），各通道独立过滤后归一混合。探针 G 已补导出 `partition-prototype-mask-onehot.png`。
- 引擎内观察：one-hot 通道软混合未出现错误标签；边界比 H 硬切略柔，但过渡带很窄——当前 mask 栅格 512×288，线性过滤只覆盖约一个 texel（本画布下约 8 世界单位）；要更宽的自然过渡带需要 mask 模糊/距离场或更高栅格分辨率，正式带宽仍按契约 OPEN。

**探针 J 仍未覆盖（OPEN）：**
- 过渡带宽、扰动与中间覆盖层未在本探针定版；未验证多邻接三方混合的观感；
- 未接真实地形类别目录与主游戏拓扑；裸土仍为占位色；
- 压缩、性能测量未做；贴图为 CANDIDATE，未通过真人双审核。

### 探针 K：sRGB↔线性色彩空间口径对照（2026-12-15，Forward Plus）

目的：隔离现有 harness 的色彩空间口径，确认引擎在无光照 2D 直出路径上是否隐式做 sRGB/线性转换。工程 `D:\kudi-godot\map-pilot05-colorspace-harness`；代码快照 [harness/godot-harness-r2m-colorspace/](harness/godot-harness-r2m-colorspace/)；截图与统计 [validation/godot/r2m-colorspace/](validation/godot/r2m-colorspace/)；对照 `colorspace-comparison.png`，统计 `colorspace-stats.json`；离线脚本 [harness/colorspace_compare.py](harness/colorspace_compare.py)。单张 R2M 细节层最近邻采样，四口径与原始 sRGB PNG 顶部裁剪（1024×576）逐像素对照。

| 口径 | MAE/通道 | 最大通道差 | 亮度均值（参考 90.68） | 结论（AI 初筛） |
|---|---|---|---|---|
| raw 直出（现有 harness 口径） | 0.0 | 0 | 90.68 | 引擎未对普通采样器直出做隐式 sRGB/线性转换，字节级一致 |
| gamma 2.2 往返 | 0.0 | 0 | 90.68 | 8-bit 内往返恒等 |
| 精确 sRGB 分段往返 | 0.0 | 0 | 90.68 | 8-bit 内往返恒等 |
| 仅转线性、不回 sRGB | 55.35 | 73 | 35.34（−55.35） | 线性值若误直出会显著压暗、对比降低（sd 7.18→5.39） |

**实测结论（AI 初筛）：**
- 本 FP 无光照 2D 路径下，普通 sampler（未声明 `source_color`）直出与源 PNG 逐像素一致；现有探针 B–J 的截图数值口径可视为 sRGB 参考系。Godot 着色器未暴露内置 sRGB/线性转换函数，分段公式需手写（已收录进快照 shader）。
- 探针 A 离线均值 116.6 与探针 B 引擎 mix 94.1 的差值，**不能归因于引擎隐式色彩转换**（本探针 raw 口径 MAE 0）；剩余差异来自两层混合强度/图层合成口径，仍须在正式 Shader 定版时对齐。
- 若后续引入 `source_color` 采样、光照/overlay 混合或 HDR 管线，必须明确每一步的空间转换方向，禁止把线性色值直接送进 sRGB 帧缓冲。

**探针 K 仍未覆盖（OPEN）：**
- 未测带 `source_color` 标志的导入纹理在同一后端的采样转换；未测主游戏正式 Shader 组合下的色板校准；
- 未测真实光照/HDR、帧时间/显存/Draw Call；贴图为 CANDIDATE，未通过真人双审核。

### 探针 L：三层贴图层组合与近景层叠加（2026-12-15，Forward Plus）

目的：把 R2M 三层尺度分离（底图 1:1 + 中景平铺 2048 + 近景 1/4 周期 512）搬进引擎，对照两图层基线与加近景层。工程 `D:\kudi-godot\map-pilot05-three-layer-harness`；代码快照 [harness/godot-harness-three-layer/](harness/godot-harness-three-layer/)；截图与统计 [validation/godot/three-layer/](validation/godot/three-layer/)；对照 `three-layer-comparison.png`，统计 `three-layer-stats.json`，离线脚本 [harness/three_layer_compare.py](harness/three_layer_compare.py)。

**实测结果（AI 初筛，负向发现）：**

| 缩放 | two-layer 亮度均值/sd | three-layer 亮度均值/sd | 亮度差 | 对比 sd 差 | MAE/通道 |
|---|---|---|---|---|---|
| 0.3125 | 94.26 / 5.95 | 108.06 / 3.46 | +13.80 | −2.49 | 23.20 |
| 1.0000 | 94.16 / 6.07 | 107.98 / 3.21 | +13.82 | −2.86 | 23.05 |
| 2.0000 | 94.16 / 6.07 | 108.21 / 3.03 | +14.05 | −3.04 | 23.44 |
| 4.0000 | 94.68 / 6.06 | 108.46 / 2.93 | +13.78 | −3.14 | 23.61 |

- 本次近景层直接复用细节层、以 512 单位周期加密平铺（强度 0.25），未单独降采样生成细密颗粒源；四档下均把画面提亮约 14、压平对比（sd 6.0→2.9~3.5），笔触层次被洗淡，**未达到"放大档补高频颗粒"的目标**。两图层基线在热身之后各档渲染正常。
- 运行计数（原始值，Godot 文档注明部分计数以 3D 为准，2D 口径仅供参考）：two-layer 2 个 draw call，three-layer 3 个；纹理显存计数 62,446,592 B（近景层复用细节纹理，未新增纹理）；稳态帧时间约 6.6ms，首 pass 热身帧 8.07ms 为冷启动离群值。

**探针 L 仍未覆盖（OPEN）：**
- 近景层源图须单独降采样/高频分离，振幅、平铺周期、仅在 2×/4× 生效的缩放门控均待原型与美术定版；
- 未验证 overlay/multiply 正式混合与 sRGB 口径下的三层合成；未测真实 GPU 帧时间、显存预算与移动端；
- 未接入主游戏地表表现层；贴图为 CANDIDATE，未通过真人双审核。

> **归因修正（2026-12-15，探针 O 复测后）：** 探针 L/M/N 观察到的「近景层提亮约 10–20、压平对比」**不是近景素材、512 降采样源或加法叠加方式被否决的证据**。事后诊断（探针 N 恒等直通）定位根因为 harness 架构缺陷：链式多个读取 `SCREEN_TEXTURE` 的全屏 ColorRect 会快照到陈旧后缓冲，近景层采到的是未叠加中景的模糊底图。探针 O 改为单 Shader 同片元合成后该伪影消除（见下）。L/M/N 的负向结论仅限「链式多屏读 ColorRect 架构」，不得外推为近景素材结论。

### 探针 M：近景源改为细节图 1/4 降采样 512²（2026-12-15，Forward Plus）

工程 `D:\kudi-godot\map-pilot05-near-layer-harness`；代码快照 [harness/godot-harness-near-layer/](harness/godot-harness-near-layer/)；截图与统计 [validation/godot/near-layer/](validation/godot/near-layer/)；对照 `near-layer-comparison.png`，统计 `near-layer-stats.json`，离线脚本 [harness/near_layer_compare.py](harness/near_layer_compare.py)。近景源按 R2 README 原方案把细节层 2048 LANCZOS 降采样到 512²，周期 512，复测强度 0.25 / 0.40。

| 缩放 | two-layer 均值/sd | near-0.25 均值/sd（亮度差 / sd 差 / MAE） | near-0.40 均值/sd（亮度差 / sd 差 / MAE） |
|---|---|---|---|
| 0.3125 | 94.26 / 5.95 | 108.06 / 3.29（+13.79 / −2.65 / 23.17） | 104.62 / 3.27（+10.36 / −2.68 / 18.47） |
| 1.0000 | 94.16 / 6.07 | 107.89 / 3.16（+13.73 / −2.90 / 23.03） | 104.59 / 3.39（+10.42 / −2.68 / 18.41） |
| 2.0000 | 94.16 / 6.07 | 108.22 / 2.86（+14.05 / −3.21 / 23.41） | 104.74 / 2.94（+10.57 / −3.13 / 18.68） |
| 4.0000 | 94.68 / 6.06 | 108.55 / 2.68（+13.87 / −3.38 / 23.58） | 104.99 / 2.84（+10.31 / −3.22 / 18.87） |

运行计数：two-layer 2 draw call，near 层启用后 3；纹理显存 63,495,168 B；稳态帧时间约 6.6–7.1ms。**注意：** 本探针与 L 同样跑在链式屏读架构下，提亮/压对比属于上节记录的陈旧后缓冲伪影；512 降采样源本身是否合适，须在探针 O 的单 Shader 架构下复测后再下结论。

### 探针 N：高频残差近景层 + 加法叠加（2026-12-15，Forward Plus）

工程 `D:\kudi-godot\map-pilot05-residual-near-harness`；代码快照 [harness/godot-harness-residual-near/](harness/godot-harness-residual-near/)；统计 [validation/godot/residual-near/](validation/godot/residual-near/)；对照 `residual-near-comparison.png`，统计 `residual-near-stats.json`，离线脚本 [harness/residual_near_compare.py](harness/residual_near_compare.py)。近景源为 detail 高斯高通残差（σ=6，gain 1.6；残差 sd 0.0291，近景图均值 0.5、sd 0.047，R/G/B sd 0.065/0.041/0.026，R−G / B−G 均值 0），引擎内加法叠加 `back + (near−0.5)·strength`，强度 0.15 / 0.30。

| 缩放 | two-layer 均值/sd | res-0.15 均值/sd（亮度差 / sd 差 / MAE） | res-0.30 均值/sd（亮度差 / sd 差 / MAE） |
|---|---|---|---|
| 0.3125 | 94.26 / 5.95 | 113.72 / 4.20（+19.46 / −1.74 / 31.44） | 113.65 / 4.82（+19.39 / −1.13 / 31.62） |
| 1.0000 | 94.16 / 6.07 | 113.63 / 3.86（+19.47 / −2.21 / 31.28） | 113.55 / 4.49（+19.39 / −1.58 / 31.46） |
| 2.0000 | 94.16 / 6.07 | 113.94 / 3.64（+19.78 / −2.43 / 31.71） | 113.86 / 4.27（+19.70 / −1.80 / 31.88） |
| 4.0000 | 94.68 / 6.06 | 114.42 / 3.43（+19.74 / −2.64 / 31.82） | 114.32 / 4.22（+19.64 / −1.84 / 32.01） |

**诊断实验：** 把近景 Shader 改为恒等直通（原样输出 `SCREEN_TEXTURE`，不采样任何纹理），第三层启用后 z4 两图层对比 MAE/ch 31.76、均值 94.68→114.53、通道 sd 41.39→9.83，与有纹理时几乎相同——证明提亮/压对比与近景残差纹理无关，根因是链式屏读陈旧后缓冲。运行计数：two-layer 2 draw call，近景启用后 3；纹理显存 79,223,808 B；稳态帧时间约 6.7–7.0ms。

**证据留存说明：** 恒等直通诊断阶段工程内截图被覆盖；仓库内留存的是残差加法首跑的对照总览图与 stats json，原始单张截图未重新归档（未在缺陷架构下重跑，探针 O 已取代该 harness 架构）。残差频段、增益、振幅、周期与缩放门控在单 Shader 架构下仍待复测。

### 探针 O：单 Shader 三层合成（2026-12-15，Forward Plus）

目的：消除链式多屏读伪影——底图 Sprite2D + **单个** ColorRect 合成 Shader，在同一片元内完成 `mix(back, detail, mid_strength)` 与近景残差加法叠加。工程 `D:\kudi-godot\map-pilot05-compositor-harness`；代码快照 [harness/godot-harness-compositor/](harness/godot-harness-compositor/)；截图与统计 [validation/godot/compositor/](validation/godot/compositor/)；对照 `compositor-comparison.png`，统计 `compositor-stats.json`，离线脚本 [harness/compositor_compare.py](harness/compositor_compare.py)。对照 two-layer / res-0.15 / res-0.30，四档缩放。

| 缩放 | res-0.15（亮度差 / sd 差 / MAE/通道 / max） | res-0.30（亮度差 / sd 差 / MAE/通道 / max） |
|---|---|---|
| 0.3125 | −0.062 / +0.150 / 1.230 / 12 | −0.125 / +0.587 / 2.460 / 24 |
| 1.0000 | −0.072 / +0.144 / 1.176 / 18 | −0.147 / +0.556 / 2.349 / 35 |
| 2.0000 | −0.076 / +0.134 / 1.169 / 18 | −0.152 / +0.523 / 2.338 / 36 |
| 4.0000 | −0.079 / +0.164 / 1.307 / 15 | −0.159 / +0.634 / 2.615 / 30 |

**观察（AI 初筛）：** 单 Shader 合成下近景残差不再抬均值（亮度差 −0.06~−0.16）、不再压对比（sd 反而 +0.13~+0.63），鲜绿笔触与层次保留，残差只补细颗粒；L/M/N 的洗淡伪影在本架构下消除。运行计数：三 pass draw call 均为 2（底图 + 一个合成 rect）；纹理显存 79,223,808 B；稳态帧时间约 6.5–6.83ms（two-layer z0.3125 首帧 8.07ms 为冷启动离群值）。

**探针 O 仍未覆盖（OPEN）：**
- 近景残差频段/增益/振幅/周期、仅在放大档生效的门控、与中景层的正式混合曲线仍待原型与美术定版；
- 未做 sRGB↔线性转换与色板校准；直载绕过导入器，压缩/mipmap/移动端编码未测；
- 计数为 2D 口径参考；未测真实显存预算、连续缩放闪烁；未接入主游戏地表表现层；贴图为 CANDIDATE，未通过真人双审核。

### 探针 P：sampler `source_color` 提示 × HDR 2D 开关对照（2026-12-15，Forward Plus）

目的：关闭探针 K 遗留的「带 source_color 标志的采样纹理在同一后端是否转换」OPEN。`source_color` 是 Shader 内 sampler2D  uniform 提示（不是导入器选项；Godot 4.7 LDR 纹理导入侧无 sRGB 开关，仅有 HDR 图的 `hdr_as_srgb`）。工程 `D:\kudi-godot\map-pilot05-source-color-harness`；代码快照 [harness/godot-harness-source-color/](harness/godot-harness-source-color/)；截图与统计 [validation/godot/source-color/](validation/godot/source-color/)；对照 `source-color-comparison.png`，统计 `source-color-stats.json`，离线脚本 [harness/source_color_compare.py](harness/source_color_compare.py)。单张 R2M 细节层顶部裁剪 1024×576，四组合：无提示/HDR2D 关、`source_color`/HDR2D 关、无提示/HDR2D 开、`source_color`/HDR2D 开。

| 组合 | MAE/通道 | 最大通道差 | 亮度均值（参考 90.68） | 亮度差 | 亮度 sd（参考 7.18） |
|---|---|---|---|---|---|
| plain-off（无提示，HDR2D 关） | 0.000 | 0 | 90.684 | 0.000 | 7.18 |
| srgb-off（提示，HDR2D 关） | 0.000 | 0 | 90.684 | 0.000 | 7.18 |
| plain-on（无提示，HDR2D 开） | 1.000 | 1 | 89.684 | −1.000 | 7.18 |
| srgb-on（提示，HDR2D 开） | 55.831 | 74 | 34.853 | −55.831 | 5.399 |

配对差：HDR2D 关时 srgb vs plain MAE 0.0；HDR2D 开时 srgb vs plain MAE 54.831。

**结论（AI 初筛）：**
- **HDR 2D 关闭（当前主游戏默认配置，FP 工程未开 `rendering/viewport/hdr_2d`）：** `source_color` 提示在 canvas_item 2D 直出路径上无可观察效果，采样字节与源 PNG 一致（MAE 0）；现有 harness 与候选截图口径可视为 sRGB 参考系。
- **HDR 2D 开启：** 无提示采样基本保持原口径（仅 −1.0 亮度取整级）；带 `source_color` 提示时采样端按 sRGB→线性转换，而直出帧缓冲未回 sRGB，画面压暗到均值 34.85、sd 7.18→5.40（与探针 K linear-only 同方向）。若未来启用 HDR 2D 或接入 3D/光照管线，正式 Shader 必须在输出前完成线性→sRGB 回算，禁止把线性值直送 LDR 帧缓冲。
- Godot 着色器无内置 sRGB/线性转换函数（探针 K 已记），分段公式须手写。

**探针 P 仍未覆盖（OPEN）：**
- 未测主游戏正式 Shader 组合下接入光照/overlay/HDR 的色板校准；未测导入纹理（非直载）在 `source_color` 提示下的行为；
- 未测真实显存/帧时间/Draw Call、移动端编码、连续缩放闪烁；贴图为 CANDIDATE，未通过真人双审核。

### 探针 Q：单 Shader 闭环（one-hot mask 地形混合 + 近景残差叠加，2026-12-15，Forward Plus）

目的：把探针 J 的逐标签 one-hot 软混合与探针 O 的近景残差加法合进**同一个 Shader**，验证两段已验证片段在单 pass 闭环内不串味、不触发链式屏读缺陷。工程 `D:\kudi-godot\map-pilot05-merged-compositor-harness`；代码快照 [harness/godot-harness-merged-compositor/](harness/godot-harness-merged-compositor/)；截图与统计 [validation/godot/merged-compositor/](validation/godot/merged-compositor/)；对照 `merged-compositor-comparison.png`，统计 `merged-compositor-stats.json`，离线脚本 [harness/merged_compositor_compare.py](harness/merged_compositor_compare.py)。单 rect 内：one-hot mask（R 草地 / G 麦田 / B 裸土占位色）归一混合地形贴图，再叠加近景残差。对照 terrain-only / near-0.15 / near-0.30，三档缩放。

| 缩放 | near-0.15（亮度差 / sd 差 / MAE / max） | near-0.30（亮度差 / sd 差 / MAE / max） |
|---|---|---|
| 0.5000 | −0.029 / −0.045 / 0.292 / 17 | −0.055 / −0.070 / 0.587 / 33 |
| 1.0000 | −0.082 / +0.031 / 1.162 / 18 | −0.158 / +0.188 / 2.340 / 35 |
| 2.0000 | −0.098 / +0.031 / 1.158 / 18 | −0.173 / +0.186 / 2.329 / 36 |

- 目检：草地/麦田/裸土分区与 mask 一致，未出现错误召唤标签；近景残差在分区表面补细颗粒，未洗淡草色与麦田笔触；边界形态沿用探针 J 的窄过渡带（mask 栅格分辨率约束）。
- 运行计数：三 pass draw call 均为 **1**（单 rect 单 Shader）；纹理显存 30,113,792 B；稳态帧时间约 6.5–6.8ms（terrain-only z0.5 首帧 8.07ms 冷启动离群值）。

**结论（AI 初筛）：** 「程序化 one-hot mask → 多标签贴图混合 → 近景残差叠加」可在单 pass Shader 内闭环成立；探针 O 的单 pass 架构与探针 J 的通道 mask 混合没有兼容性问题。

**探针 Q 仍未覆盖（OPEN）：**
- 裸土为占位纯色，无已批准材质；麦田候选 wheat-r2-55 未通过真人审核；过渡带宽、扰动、中间覆盖层仍按契约 OPEN；
- 近景残差频段/增益/振幅/周期/缩放门控未定版；未做 sRGB 转换、导入管线、压缩/mipmap/移动端编码；
- 未接真实地形类别目录与主游戏 `WorldMap` 拓扑；计数为 2D 口径参考；贴图为 CANDIDATE，未通过真人双审核。

### M1 草地候选：单 Shader 底图 × 细节合成（2026-12-16，Forward Plus）

目的：对 M1 草地新路线（CC0 surfacecurve 手绘草 + 确定性后处理 + 程序化低频底图）做引擎内合成验证，对照「mix 0.85 / 0.60」（探针 O 基线混合）与「detail_on_base」（低频亮度调制细节，离线预览推荐变体）。工程 `D:\kudi-godot\map-pilot05-m1-grass-harness`；代码快照 [harness/godot-harness-m1-grass/](harness/godot-harness-m1-grass/)；截图与统计 [validation/godot/m1-grass/](validation/godot/m1-grass/)（9 张截图 + `m1-grass-godot-stats.json`）。结构：底图 Sprite2D（`grass-base-lowfreq-2048x1152-candidate.png`，scale 2 → 世界 4096×2304）+ 单个合成 ColorRect 4096×2304 + `m1.gdshader`（`SCREEN_TEXTURE` 读底图，`detail_tex` = `grass-surfacecurve-clean-seamless-512.png`，`repeat_enable`，`mid_tile` = 1024 世界 px → zoom 1 时 2× 上采样）。三档缩放 0.5 / 1.0 / 2.0。

| 变体 | zoom | 画面 luma sd | 低频 luma sd（32×18 块均值） |
|---|---|---|---|
| mix085（mode 0，strength 0.85） | 0.5 / 1.0 / 2.0 | 0.077 / 0.058 / 0.059 | 0.014 / 0.018 / 0.025 |
| mix060（mode 0，strength 0.60） | 0.5 / 1.0 / 2.0 | 0.060 / 0.044 / 0.043 | 0.027 / 0.022 / 0.021 |
| **detail-on-base（mode 1）** | 0.5 / 1.0 / 2.0 | 0.114 / 0.085 / 0.079 | 0.066 / 0.051 / 0.042 |

- 目检：三档缩放均无接缝。detail-on-base 在引擎内重现离线预览的大尺度明暗斑驳，z0.5 画面 luma sd 0.114 已接近参考草地 V sd 0.121 的口径；mix085 画面偏平（低频 sd 仅 0.014–0.025）。z2.0 时细节偏软（512 源 → zoom 2 时每 texel 4 屏幕像素），印证 512² 源分辨率不足。
- 运行计数：draw call **2**（底图 Sprite + 合成 rect），纹理显存 **18,406,400 B**，稳态帧时间 **6.5–6.8 ms**（mix085 z0.5 首帧 8.067 ms 为冷启动离群值）。
- 实现坑记录：① `Image.load_from_file` 的 PNG 可能是 RGBA8，`get_data()` 按 3 字节/像素读会错位，须先 `convert(FORMAT_RGB8)`；② `get_data()` 字节值 0–255 须 /255 后再与 shader 的 0–1 量纲比较（`base_mean` 实测 0.5396），否则 detail_on_base 输出全黑。

**M1 草地 harness 仍未覆盖（OPEN）：**
- detail-on-base 混合语义仅作为候选，未定版为正式 shader；光照/overlay/LOD 切换/移动端编码未测；
- 源 512² 的上采样与更高分辨率替代源未定；调色区间与「长草 vs 短草皮」观感待真人美术定调；
- 贴图为 CANDIDATE，未通过真人双审核；未接掩码多标签（探针 Q）与主游戏 `WorldMap` 拓扑。

### M1b：细节层 1024 上采样 + T1 过渡样板（草地 ↔ 裸土，2026-12-16，Forward Plus）

目的：① 对 1024 Lanczos 细节层在引擎内做三档对照（512@tile1024 旧基线 / 1024@tile1024 / 1024@tile2048 = 离线周期）；② 对 T1 过渡样板（草地 detail-on-base ↔ 裸土 detail-on-base，经烘焙 mask mix）做引擎内单 Shader 全闭环验证。工程 `D:\kudi-godot\map-pilot05-m1b-harness`；代码快照 [harness/godot-harness-m1b/](harness/godot-harness-m1b/)；截图与统计 [validation/godot/m1b-upscale-transition/](validation/godot/m1b-upscale-transition/)（14 张截图 + `m1b-godot-stats.json` + `m1b-upscale-compare-sheet.png` + `m1b-t1-transition-sheet.png`）。结构：单个 ColorRect 4096×2304 + `m1b.gdshader`（不读 `SCREEN_TEXTURE`；`w = VERTEX` 作底图坐标 0..4096/0..2304；底图/mask `uv = w/world_size`，细节 `uv = w/tile`；草地与裸土各自 detail-on-base，`has_b=1` 时 `mix(grass, soil, mask.r)`）。

| 变体 | zoom 1.0 luma sd / 低频 sd | zoom 2.0 luma sd | 备注 |
|---|---|---|---|
| grass512 @tile1024（旧基线） | 0.0856 / 0.0519 | 0.0787 | zoom2 每 texel 4 屏幕 px，偏软 |
| grass1024 @tile1024 | 0.1003 / 0.0519 | 0.0870 | zoom2 细节变实 |
| **grass1024 @tile2048** | 0.0945 / 0.0569 | 0.0873 | 与离线合成逐像素一致（corr 0.9995） |
| t1-transition | 0.1365 / 0.1207 | 0.1334 | z0.5 0.1245 / 0.1021；z2.0 0.1334 / 0.1173 |
| t1-boundary（中心对准边界 y=53） | 0.1367 / 0.1222 | 0.1460 | 上缘 luma 124.2 / 下缘 91.0（草上土下） |

- 引擎 vs 离线一致性（修正坐标后）：`m1b-t1-transition-z0.5000.png` vs `T1-TRANSITION/validation/t1-transition-preview-2048x1152.png` crop (512,288)–(1536,864)：**MAE 0.03 / corr 1.0000**；z1.0 vs crop (768,432)–(1280,720) ×2：MAE 2.93 / corr 0.9957；`m1b-grass1024-t2048-z0.5000.png` vs `m1-composite-detail_on_base.png` crop：MAE 1.20 / corr 0.9995。
- 运行计数：**draw call 1**（全场景单 rect），纹理显存 **41,910,272 B**（6 张常驻纹理），稳态帧时间 **6.5–6.8 ms**（30 帧均值，首个 shot 8.067 ms 为冷启动）。
- 目检：T1 上草下土，波浪形边界，过渡带软（全带宽约 72–192 世界 px），无硬切边/直线切边；z2.0 下土壤颗粒略软；写实扫描土壤与手绘草的风格口径差异肉眼可见（OPEN）。1024 细节层在 zoom2 比 512 明显更实。
- **坐标坑（已修正）**：`canvas_item` 的 `VERTEX` 是 ColorRect 局部坐标 0..size；`VERTEX + vec2(-2048.0, -1152.0)` 得到 −2048..2048 的居中坐标，若直接当 0..4096 的 uv 用，底图/mask 的 uv 落在 −0.5..0.5 会被 `repeat_disable` 钳到边缘（表现为「mask 采样恒 0」），细节层错位半个 tile。修正前 m1b 前几版截图即此现象；m1 harness（§上一节）同样中招（细节层相对离线错位半 tile，目检未暴露）。修正后 `mask_tex` 恢复 `filter_linear, repeat_disable`；此前「mask_tex 须 repeat_enable」的记录作废。
- 实现坑记录（沿用）：`Image.load_from_file` 的 PNG 须先 `convert(FORMAT_RGB8)`；`get_data()` 0–255 须 /255 与 shader 0–1 量纲对齐。
- **重跑记录（1024 v2 细节，2026-12-16）**：`detail_grass_1024` 换为 `grass-surfacecurve-clean-seamless-1024-v2.png`（wrap-pad Lanczos + DC 斜坡，LR 缝比值 1.79→0.271）后重跑全 14 张；`grass1024-t2048` z0.5 对离线 v2 合成 MAE 0.032 / corr 1.0000；t1-transition 对旧 v1 离线预览 MAE 0.129 / corr 0.9999（差异仅限缝处斜坡）；帧 6.5–6.9 ms、draw call 1、显存 41,910,272 B 不变。

**M1b 仍未覆盖（OPEN）：**
- 1024 Lanczos 细节层 LR 缝比值 1.79 偏高（见 `M1-SOURCE-LIB/README.md` §7b），定版前须修缝；2048 不采用；
- T1 的带宽/扰动/边界走向为 PROPOSED 原型参数；mask 为单通道两标签权重，正式多地形须逐标签 one-hot；裸土写实扫描与手绘草风格口径差异待真人美术；
- 两个 CC0 来源许可待真人/法务复核；全部素材 CANDIDATE，未做真人双审核，未接主游戏 `WorldMap` 拓扑。

### M3 裸岩地表候选：单 Shader detail-on-base（2026-12-16，Forward Plus）

目的：M3 第二批地表第一块材质（L1 裸岩/碎石坡）引擎验证。工程 `D:\kudi-godot\map-pilot05-m3-rock-harness`；代码快照 [harness/godot-harness-m3-rock/](harness/godot-harness-m3-rock/)；截图与统计 [validation/godot/m3-rock/](validation/godot/m3-rock/)（3 张截图 + `m3-rock-godot-stats.json` + `m3-rock-compare-sheet.png`）。结构：单个 ColorRect 4096×2304 + `m3.gdshader`（`w = VERTEX`；底图 `rock-base-lowfreq-2048x1152-candidate.png` `uv = w/world_size`，细节 `rock-rock_ground_02-detail-1024-candidate.png` `uv = w/tile` tile=2048 世界 px；`mean_a` 底图实测 luma 0.4307）。

| zoom | 画面 luma mean / sd | 低频 sd（32×18） | mean RGB | 帧时间 |
|---|---|---|---|---|
| 0.5 | 0.4243 / 0.1150 | 0.0577 | 0.4425 / 0.4221 / 0.3876 | 8.07 ms（冷启动） |
| 1.0 | 0.4048 / 0.0961 | 0.0450 | 0.4209 / 0.4029 / 0.3727 | 6.57 ms |
| 2.0 | 0.4118 / 0.0892 | 0.0403 | 0.4291 / 0.4098 / 0.3772 | 6.53 ms |

- 运行计数：draw call **1**，纹理显存 **17,793,024 B**，稳态帧时间 6.5–6.6 ms。
- 引擎 vs 离线：z0.5 对 `M3-ROCK/validation/m3-rock-composite-preview-2048x1152.png` crop (512,288)–(1536,864)：**MAE 0.031 / corr 1.0000**；z1.0/z2.0 离线对照为最近邻放大近似（MAE 6.1/6.5，corr 0.96/0.94）仅参考。
- 目检：三档无接缝；z0.5 读作灰褐碎石裸地并带低频起伏；z2.0 石块棱角清晰；黄绿苔斑在 z2.0 可见（去留 OPEN）。
- 未覆盖（OPEN）：色板初值为 PROPOSED 无参考图依据；苔斑去留与写实/手绘口径差异待美术；Poly Haven CC0 许可待真人/法务复核；未做过渡样板（T3）与 one-hot 多标签接入；全部 CANDIDATE。

### M7 世界地图拼接预览：草地 + 裸土 + 裸岩 三地形（2026-12-16，Forward Plus）

目的：把 M1/T1/M3 三套候选材质 + 程序化 one-hot 分区 mask 拼成 4096×2304 整图，验证单 Shader 三地形渲染闭环与 §6.3.1 比例口径。工程 `D:\kudi-godot\map-pilot05-stitch-harness`；代码快照 [harness/godot-harness-m7-stitch/](harness/godot-harness-m7-stitch/)；离线产物 [M7-STITCH/validation/](M7-STITCH/validation/)；截图与统计 [validation/godot/m7-stitch/](validation/godot/m7-stitch/)（7 张截图 + `m7-stitch-godot-stats.json` + 2 张对照表）。结构：单个 ColorRect 4096×2304 + `stitch.gdshader`（mask RGB = 草/土/岩 one-hot，归一后加权；每类各自 detail-on-base，tile 2048 世界 px；`mean_grass` 0.5396 / `mean_soil` 0.3478 / `mean_rock` 0.4307）。

| 截图 | zoom | 画面 luma mean / sd | 低频 sd（32×18） |
|---|---|---|---|
| `m7-map-fit.png`（整图适配） | 0.25 | 0.5063 / 0.1219 | 0.0924 |
| `m7-out-2x.png`（拉远 2×） | 0.50 | 0.4996 / 0.1107 | 0.0737 |
| `m7-maxzoom-grass.png`（max zoom-in） | 1.00 | 0.5179 / 0.1061 | 0.0819 |
| `m7-maxzoom-soil.png` | 1.00 | 0.4826 / 0.0973 | 0.0772 |
| `m7-maxzoom-rock.png` | 1.00 | 0.4668 / 0.1138 | 0.0845 |
| `m7-maxzoom-soil-boundary.png` | 1.00 | 0.4996 / 0.1026 | 0.0810 |
| `m7-maxzoom-rock-boundary.png` | 1.00 | 0.4714 / 0.1096 | 0.0837 |

- 运行计数：draw call **1**，纹理显存 **54,493,184 B**（7 张常驻纹理），稳态帧 6.5–6.7 ms（首 shot 8.07 ms 冷启动）。
- 引擎 vs 离线：`map-fit` 对离线合成 2048→1024 Lanczos：MAE 1.78 / corr 0.9982；`out-2x` 对离线 crop (512,288)–(1536,864)：**MAE 0.036 / corr 1.0000**。
- 目检：三地形软过渡无硬切边，草↔土/草↔岩边界自然；max zoom-in 细节粒度与参考图同量级；整图观感与 demo 的差距主要是缺 L3 精灵、L4 水系、L5 道路，不是材质问题。
- OPEN：分区几何为 PROPOSED 占位；三套材质既有 OPEN 全部继承（CC0 许可复核、色板、写实/手绘口径、苔斑去留）；未接压缩/导入/LOD/主游戏 `WorldMap`；全部 CANDIDATE。

### M4 L3 装饰精灵第一批：M7 + 树冠 A/B、林团 C、灌木 D（2026-12-16，Forward Plus）

目的：在 M7 整图之上按 §6.3.1（zoom 1.0 = max zoom-in，1 世界 px = 1 屏幕 px）叠加 L3 精灵，核对树冠比例、色板融合与成林读感。工程 `D:\kudi-godot\map-pilot05-m4-harness`；代码快照 [harness/godot-harness-m4/](harness/godot-harness-m4/)；精灵与统计 [M4-SPRITES/](M4-SPRITES/README.md)；截图 [validation/godot/m4-sprites/](validation/godot/m4-sprites/)（4 张截图 + `m4-sprites-godot-stats.json` + `m4-sprites-overview-sheet.png` + `m4-sprites-sheet.png`）。结构：M7 `stitch.gdshader` 单 rect + 52 个精灵节点（投影 + 本体各 1 Sprite2D；`z_index = int(y)+1500`；随机旋转/缩放 0.92–1.10/flip/色偏，seed 20261221；`TEXTURE_FILTER_LINEAR_WITH_MIPMAPS`）。

| 截图 | zoom | 画面 luma mean / sd |
|---|---|---|
| `m4-map-fit.png`（整图适配） | 0.25 | 0.5039 / 0.1230 |
| `m4-out-2x.png`（拉远 2×） | 0.50 | 0.4903 / 0.1152 |
| `m4-maxzoom-grass.png`（max zoom-in，林带 A） | 1.00 | 0.4819 / 0.1283 |
| `m4-maxzoom-soil-boundary.png`（max zoom-in，边界林带 B） | 1.00 | 0.4800 / 0.1114 |

- 运行计数：draw call **53**（地形 1 + 52×2；边界视野 36），纹理显存 **56,732,672 B**。稳态帧 **6.47–6.77 ms**（首 shot 8.07 ms 冷启动）；M7 基线 1 / 54,493,184 B / 6.5–6.7 ms。
- 关键坑：① `z_index` 必须在 −4096..4096，初版 `int(y)+5000` 全部报错；② 直接 Lanczos 缩 RGBA 不做预乘会在透明边缘带白/黑晕，已改预乘 alpha；③ 透明底 PNG 必须 `convert(FORMAT_RGBA8)` 再 `generate_mipmaps`，Sprite2D 用 `LINEAR_WITH_MIPMAPS` 否则 zoom 0.25/0.5 缩小锯齿。
- 迭代：第一版裸色变体（偏蓝青 H 77–118）+ 稀疏散布 → zoom 0.5 读作零散灌木球；改暖色校正 [1.10,1.03,0.86]（H 降 8–17°）+ 6 林团叠压 / 26 树 / 12 灌木后，三档缩放均读作连片林地。
- 目检：max zoom-in 下 56 px 树冠 ≈ 屏宽 5.5%，落在 §6.3.1 的 44–60 px 区间；引擎侧统一投影（光左上→右下）立体感明显；与 demo 差距在森林规模/多树种轮廓（需 8–12 模板）、L4 水系、L5 道路聚落、麦田田块，以及草地偏黄/高频噪点较强。
- OPEN：AI 生成精灵许可/登记口径待真人法务确认（未记 seed，登记须标待补）；放置位置为 PROPOSED 占位；未做图集/合批/LOD/林下过渡；未通过真人审核。

### M8 程序化森林布局 + L3 十模板（2026-12-16，Forward Plus）

目的：用程序化分布层（M7 one-hot mask + fBm 密度场，seed 20261222）替代手工占位，整图 770 节点（林团 52 / 树 546 / 灌木 165 / 岩石堆 7）渲染验证。工程 `D:\kudi-godot\map-pilot05-m8-harness`；代码快照 [harness/godot-harness-m8/](harness/godot-harness-m8/)；布局与统计 [M8-FOREST/](M8-FOREST/README.md)；截图 [validation/godot/m8-forest/](validation/godot/m8-forest/)（5 张 + `m8-forest-godot-stats.json` + `m8-overview-sheet.png` + `m8-maxzoom-sheet.png` + `m8-sprites-sheet-10.png`）。结构：M7 `stitch.gdshader` 单 rect + `forest-layout.json` 逐节点实体化（本体 + 投影；`z_index=int(y)+1500`；`LINEAR_WITH_MIPMAPS`；岩石堆用 raw 贴图，其余 warm）。

| 截图 | zoom | 可见 draw call | 画面 luma mean / sd |
|---|---|---|---|
| `m8-map-fit.png` | 0.25 | 660 | 0.4745 / 0.1316 |
| `m8-out-2x.png` | 0.50 | 174 | 0.4652 / 0.1277 |
| `m8-maxzoom-grass.png` | 1.00 | 61 | 0.4630 / 0.1367 |
| `m8-maxzoom-soil-boundary.png` | 1.00 | 45 | 0.4583 / 0.1291 |
| `m8-maxzoom-rock-boundary.png` | 1.00 | 24 | 0.4680 / 0.1132 |

- 运行计数：纹理显存 54,953,984 B；稳态帧 6.53–6.60 ms（首 shot 8.07 ms）；可见 draw call 660/174/61/45/24（= 地形 1 + 可见精灵×2；未图集/未合批）。
- 迭代：① 针叶裸色偏深偏蓝（H≈105 V≈0.31）读作黑海胆 → 暖色 + gamma 0.84 提亮暗部，针叶占比 0.57→0.41（阈值 0.52→0.58）；② 均匀拒绝采样读作草地散点 → 改整图候选池 + 密度权重 `w^1.5` 抽取 + 最小间距抽稀，林团 52 / 树间距 24；③ 修 `m8_forest_layout.py` 岩石过滤向量化 bug。
- 目检：整图已读作有地形结构的世界地图（林带成片、绕开裸土/裸岩，草地留白）；拉远 2× 与 max zoom-in 针叶/阔叶/林团/灌木层次分明。
- OPEN：岩石堆仅 7 个（邻接带过窄）；树目标 660 实得 546，核心仍偏疏林；无林下过渡；无 L4 水系/L5 道路聚落；AI 精灵许可登记口径、密林底片、图集合批待后续；全部 CANDIDATE。

### P1 草地修订 + 树冠放大引擎复测（2026-12-16，Forward Plus）

两套独立 harness（仓库外 `D:\kudi-godot\map-pilot05-p1-grass-harness`、`D:\kudi-godot\map-pilot05-p1-m8-harness`；快照 `harness/godot-harness-p1-grass/`、`harness/godot-harness-p1-m8/`），环境同 §1（4.7.2-stable / RTX 4060 Laptop / Vulkan Forward+ / 1024×576，zoom 1.0 = max zoom-in）。

- 单草 A/B（同一 m1b 单 Shader 公式，旧 M1 v2 1024 细节 vs P1 2048² 细节 + 新底图）：`validation/godot/p1-grass/p1-{old-m1v2,p1-grass}-t2048-z{0.5,1.0,2.0}.png`；总览 `p1-grass-shots-sheet.png`、`p1-grass-demo-vs-engine.png`（demo 原生 1:1 vs 旧 vs 新 + 2× 局部）。
- M8 整图（P1 草 + 树冠 60–68 px，同 seed 布局 770 节点）：`validation/godot/p1-grass/m8-p1-{map-fit,out-2x,maxzoom-grass,maxzoom-soil-boundary,maxzoom-rock-boundary}.png`；总览 `m8-p1-overview-sheet.png`、`m8-p1-maxzoom-sheet.png`。
- 指标（1:1 屏幕像素，`p1-grass-engine-metrics.json`）：单草 z1.0 — 旧 grad ratio 0.468 / luma 0.569 / S 0.545 / H 61.8 / LP σ8 0.0712 → **P1 grad ratio 1.075 / luma 0.524 / S 0.466 / H 70.0 / LP σ8 0.0853**；demo 纯草地三块 crop 区间 grad ratio 1.14–1.20、luma 0.40–0.53、S 0.45–0.57、H 59.6–70.5、LP σ8 0.103–0.129。P1 已消除竖向笔触并回到 demo 亮度/色彩区间；LP σ8 与 HP 仍略低于 demo（OPEN 微调）。
- 性能：p1-grass harness draw call 1、纹理 44,007,424 B、稳态 6.63–6.77 ms；M8 harness placed 770、纹理 67,706,368 B（+12.7 MB）、稳态 6.6–6.8 ms、可见 draw call 660 / 177 / 68 / 47 / 25（`p1-grass-godot-stats.json`）。
- 目检：草地原「干草堆/竖笔触」噪点在 z0.5/1.0/2.0 与 M8 整图中均收敛为连续细绒草甸；树冠放大后林地更饱满；新底图 4×2 最低频在 zoom 0.25 整图可见较大块明暗，列为 OPEN。**此为技术观感验证，不构成真人美术通过或资产批准；素材仍 CANDIDATE。**

### P1b 裸岩/裸土细节层 2048 比例修订（2026-12-16，Forward Plus）

- harness：`D:\kudi-godot\map-pilot05-p1b-m8-harness`（p1-m8-harness 拷贝，仅替换 `detail_rock`/`detail_soil` 为 2048² 候选；P1 草 + 60–68 px 树冠不变；快照 `harness/godot-harness-p1b-m8/`）。
- 截图 `validation/godot/p1-rock-soil/`：`m8-p1b-map-fit.png`、`m8-p1b-out-2x.png`、`m8-p1b-maxzoom-{grass,soil-boundary,rock-boundary}.png`；总览 `m8-p1b-overview-sheet.png`、`m8-p1b-maxzoom-sheet.png`；对比 `p1b-rock-soil-compare-sheet.png`（岩/土 旧 1024 vs 新 2048，1:1 + 2× 局部）；`p1-rock-soil-rebuild-stats.json`、`p1b-rock-soil-godot-stats.json`。
- 指标：placed 770、纹理显存 92,872,192 B（+25.2 MB vs P1 草版）、稳态 6.53–6.73 ms、draw call 660/177/68/47/25；细节层 luma/HP/LP 与旧版基本持平（soil luma 0.349、rock 略降），差异为主观尺度减半。
- 目检：碎石/土块/秸秆在 zoom 1.0 下尺寸减半，与草叶尺度协调；zoom 0.5 岩区原 tile 边界消失（边缘羽化 128 px 无缝化，wx/ix 1.065 / wy/iy 1.093）；裸岩亮灰与裸土棕调本轮未调色。**技术观感验证，非美术通过；全部 CANDIDATE。**

### P1c 太阳/阴影方向与长度修订（2026-12-16，Forward Plus）

- 用户提出「太阳的照射角度 / demo 未必是 top-down」。对 demo 参考图 1942×1214 原生像素做实测：孤立树周围环形亮度剖面（半径 27–48 px）显示最暗扇区在屏幕 **45–75°（右下）**，阴影向量约 (+0.57, +0.82)；光照来自**左上**；阴影偏移约冠幅 0.5–0.6×（56 px 冠 ≈ (15,21) px）；树冠下可见树干、房屋可见南墙 → 相机为 **3/4 鸟瞰（俯视角约 55–60°，偏离垂直 30–35°，近正交）**，非严格正俯视。
- 旧 harness 阴影偏移 `Vector2(4, 6) * s`（≈4–6 px）方向近似但长度只有 demo 的约 1/3–1/4。新 harness `D:\kudi-godot\map-pilot05-p1c-light-harness`（p1b 拷贝，仅改 `sh.position = Vector2(0.46, 0.63) * half_canvas * s`，64 px 冠幅 ≈ (16, 22) px；快照 `harness/godot-harness-p1c-light/`）。
- 截图 `validation/godot/p1c-light/`：`m8-p1c-{map-fit,out-2x,maxzoom-grass,maxzoom-soil-boundary,maxzoom-rock-boundary}.png`；对比图 `p1c-shadow-compare-sheet.png`（demo / 旧 / 新 1:1）；`p1c-light-godot-stats.json`。计数：placed 770、纹理 92,872,192 B、稳态 6.5–6.67 ms、draw call 660/180/72/48/25。
- 目检：树影拉长到与 demo 同量级后，林带层次与立体感明显增强，单树读作「受左上方阳光照射」；仍为 2D 正俯视表现层，未改游戏视角。**OPEN（待真人拍板）**：① 精灵本身仍是俯视树冠（无南侧树干/南墙），是否需要按 3/4 鸟瞰重出模板；② 地形是否加左上方来光的浮雕明暗（山丘/裸岩起伏）；③ 建筑（L5）将按屋顶 + 南墙绘制。全部 CANDIDATE。

### P1d 裸土细节尺度再减半（2026-12-16，Forward Plus）

- 用户反馈「黄土地还是太大了，要小点」（P1b 后土块/秸秆仍偏大）。裸土细节由 2048² @ tile 2048 改为 **1024-v2 @ tile 1024 世界 px**（wrap-pad Lanczos 2048→1024，1 texel = 1 世界 px；特征世界尺度再减半）；色板 H30/S0.42/V0.42±0.06 与低频底图未动。Shader 由单一 `tile` 拆为 per-terrain：`tile_grass`/`tile_rock`=2048、`tile_soil`=1024。
- harness：`D:\kudi-godot\map-pilot05-p1d-soil-harness`（p1c 拷贝，仅替换 `detail_soil`；草/岩/阴影/树冠不变；快照 `harness/godot-harness-p1d-soil/`）。
- 截图 `validation/godot/p1d-soil/`：`m8-p1d-{map-fit,out-2x,maxzoom-grass,maxzoom-soil-boundary,maxzoom-rock-boundary}.png`；总览 `m8-p1d-overview-sheet.png`、`m8-p1d-maxzoom-sheet.png`；对比图 `p1d-soil-compare-sheet.png`（P1b vs P1d 土壤 2× 局部）；`p1d-soil-godot-stats.json`。计数：placed 770、纹理 **80,289,280 B**（P1c 92.9 MB → −12.6 MB）、稳态 6.47–6.70 ms、draw call 660/180/72/48/25。
- 目检：土壤土块由 20–40 px 级降到 10–20 px 级；out-2x 未见 tile 重复或接缝。残留 OPEN：写实秸秆/枯枝仍可见；土壤偏深棕，是否需更偏黄土色相待美术拍板。全部 CANDIDATE。
- **类别核对（文档回查）**：M3「石头的土地」在规范中定位为 **裸岩 / 碎石坡（scree / 砾石地表）**，不是沙漠；`P4-TERRAIN-TEXTURE-SPEC.md` 类别表与 Art Bible 地表清单中「沙地/沙岸」是独立类别，本仓库未规划沙漠/荒漠地形；当前候选源 `rock_ground_02` 为 3m 碎石 + 砂土扫描。

### P1e 裸土细节再减半（2026-12-16，Forward Plus）

- 用户指示「按照草地的比例继续缩小」：裸土细节由 1024-v2 @ tile 1024 改为 **512-v3 @ tile 512 世界 px**（wrap-pad Lanczos 2048→512，1 texel = 1 世界 px；特征世界尺度较 P1d 再减半）；色板 H30/S0.42/V0.42±0.06 与低频底图未动。
- harness：`D:\kudi-godot\map-pilot05-p1e-soil-harness`（p1d 拷贝，仅替换 `detail_soil`、`tile_soil=512`；草/岩/阴影/树冠不变；快照 `harness/godot-harness-p1e-soil/`）。
- 截图 `validation/godot/p1e-soil/`：`m8-p1e-{map-fit,out-2x,maxzoom-grass,maxzoom-soil-boundary,maxzoom-rock-boundary}.png`；总览 `m8-p1e-overview-sheet.png`、`m8-p1e-maxzoom-sheet.png`；对比图 `p1e-soil-compare-sheet.png`（P1d vs P1e 土壤 2× 局部）；`p1e-soil-godot-stats.json`。计数：placed 770、纹理 **77,143,552 B**（P1d 80.3 MB → −3.1 MB）、稳态 6.60–6.70 ms、draw call 660/180/72/48/25。
- 目检：土块降到 5–10 px 级、与草叶细颗粒口径接近；zoom 0.5 下 512 周期约 4 个平铺周期，未见明显重复/接缝。残留 OPEN：少量秸秆/枯枝；土壤深棕色相待美术拍板；继续压到 256 周期平铺对称感上升，需权衡。全部 CANDIDATE。

### P2 3/4 鸟瞰树精灵视角探针（2026-12-16，Forward Plus）

- 目的：验证标准 §6.3.1「相机视角」（偏离垂直约 31°）下，带南侧树干的树精灵与现有俯视树冠在草地上的读感差异。Seedream 透明底生成 2 个阔叶候选（3q-b 深绿交错、3q-c 浅暖黄绿；候选 A 树冠混入人脸已作废）；经 M4 同流程去空边/预乘 alpha/暖色校正。
- harness：`D:\kudi-godot\map-pilot05-p2-tree-persp-harness`（4 节点静态布局：旧俯视 A/B @x-384/-128，新 3/4 B/C @x128/384，y=0，scale 1.0；阴影沿用 P1c 左上光右下影；快照 `harness/godot-harness-p2-tree-persp/`）。
- 截图 `validation/godot/p2-tree-persp/p2-tree-persp-engine-compare.png`；统计 `p2-tree-persp-godot-stats.json`。计数：placed 4、draw call 5、纹理 77.3 MB、8.03 ms（冷启动帧）。
- 目检：新候选南侧露短树干、冠形有体积厚度，方向与 demo 3/4 口径一致；树干长短粗细、落地偏移与南北朝向一致性待美术定版；针叶/林团/灌木是否同步改视角未决。全部 CANDIDATE，未登记 manifest。

### P2 3/4 树接入 M8 整片林带复测（2026-12-16，Forward Plus）

- 用户确认 3q-b/3q-c 单棵观感后，复用 seed 20261222 现役布局（770 节点，位置/数量/分布不变），阔叶 324 棵中每 3 棵替换 1 棵（108 棵：3q-b 54 / 3q-c 54），新模板 rot=0 树干朝南。
- harness `D:\kudi-godot\map-pilot05-p2-m8-harness`（p1e-soil 拷贝；快照 `harness/godot-harness-p2-m8/`）；截图 `validation/godot/p2-m8/`；统计 `p2-m8-godot-stats.json`、替换统计 `p2-m8-layout-swap-stats.json`。
- 计数：placed 770；纹理显存 77,262,848 B；稳态 6.50–6.67 ms（冷启动 8.07 ms）；可见 draw call 682 / 180 / 73 / 52 / 26。
- 目检：混排林带读感连贯，3/4 树冠与俯视树冠、针叶松林无明显风格断裂；近景树干仅几像素，max zoom-in 需放大显形。OPEN：新精灵落地锚点/偏移未整片校准；针叶/林团/灌木仍俯视，视角未统一；树干尺度与朝向一致性待美术。全部 CANDIDATE。

### P2 新树落地锚点校准（2026-12-16，Forward Plus，PROPOSED）

- 实测两个 3q 精灵树干 contact 距画布中心约 31 px（冠心在 contact 北侧约 35 px）；现役按画布中心锚定，冠心落在布局点、树干底偏南。测得锚点偏移 3q-b `(+1.7,-31.0)`、3q-c `(-1.5,-31.0)`。
- harness `D:\kudi-godot\map-pilot05-p2-anchor-harness`（p2-m8 拷贝，仅两个 3q 加 contact 锚点偏移；俯视模板不变；快照 `harness/godot-harness-p2-anchor/`）；截图 `validation/godot/p2-anchor/`；锚点示意 `p2-anchor-convention-sheet.png`、近景对照 `p2-anchor-centered-vs-contact-sheet.png`；统计 `p2-anchor-godot-stats.json`、测量 `p2-anchor-measure.json`。
- 计数：placed 770；纹理 77,262,848 B；稳态 6.53–6.73 ms；draw call 682 / 181 / 73 / 52 / 26。
- CONFIRMED（2026-12-16 用户拍板，仅限放置口径）：3/4 精灵 root = 树干 contact，树冠居锚点北侧；俯视精灵维持中心锚定。OPEN：contact 锚定下树冠北移 31 px，24 px 最小间距需重抽稀复核重叠；素材定版后偏移量需复测。全部 CANDIDATE。

### P2b 第二批 3/4 精灵（针叶/林团/灌木 E）全林复测（2026-12-16，Forward Plus）

- 新生成 4 张 3/4 候选：针叶 A/B、林团 C、灌木 E；后处理暖色校正 + 暗部 gamma 0.84。布局在 seed 20261222 现役结果上：针叶/林团/灌木E 全替换、阔叶 1/3 替换，3q 共 464 节点；灌木D、岩石堆仍俯视；rot=0 朝南，contact 锚点偏移见 `p2b-anchor-measure.json`。
- harness `D:\kudi-godot\map-pilot05-p2b-m8-harness`（快照 `harness/godot-harness-p2b-m8/`）；截图 `validation/godot/p2b-m8/`；统计 `p2b-m8-godot-stats.json`、布局替换 `p2b-m8-layout-swap-stats.json`。
- 计数：placed 770；纹理 77,612,544 B；稳态 6.63–6.73 ms（冷启动 8.07 ms）；draw call 682 / 181 / 72 / 53 / 26。
- 目检：全林视角统一，针叶锥形露干、林团多冠叠压、灌木低伏，与阔叶 3/4 无明显断裂。OPEN：灌木D/岩石堆仍俯视；contact 锚点下间距抽稀待复核；冠形/树干粗细待美术；AI 素材许可待复核。全部 CANDIDATE。

### P2c 第三批 3/4（灌木 D、岩石堆 F）全林收尾（2026-12-16，Forward Plus）

- 新生成灌木 D（果点，暖色 + gamma 提亮）、岩石堆 F（raw 保持岩石本色）；布局在 seed 20261222 现役结果上全替换，除 180 棵俯视阔叶外 590 节点全 3/4；rot=0，contact 锚点偏移见 `p2c-anchor-measure.json`。
- harness `D:\kudi-godot\map-pilot05-p2c-m8-harness`（快照 `harness/godot-harness-p2c-m8/`）；截图 `validation/godot/p2c-m8/`；统计 `p2c-m8-godot-stats.json`、布局替换 `p2c-m8-layout-swap-stats.json`。
- 计数：placed 770；纹理 77,631,488 B；稳态 6.57–6.67 ms（冷启动 8.07 ms）；draw call 682 / 181 / 72 / 53 / 25。
- 目检：岩石堆 3/4 磐石块带侧面体积、落草-岩交界；灌木 D 果点可见。OPEN：180 棵阔叶仍俯视，是否全替换待美术；间距抽稀复核；AI 素材许可待复核。全部 CANDIDATE。

### P2d 阔叶全量 3/4 化（2026-12-16，Forward Plus）

- 剩余 180 棵俯视阔叶全部映射现有 3q-b/3q-c 轮询，不新增精灵；770 节点全部 3/4、无俯视残留；rot=0，contact 锚点偏移沿用 p2/p2b/p2c 实测值。
- harness `D:\kudi-godot\map-pilot05-p2d-m8-harness`（快照 `harness/godot-harness-p2d-m8/`）；截图 `validation/godot/p2d-m8/`；统计 `p2d-m8-godot-stats.json`、布局替换 `p2d-m8-layout-swap-stats.json`。
- 计数：placed 770；纹理 77,631,488 B；稳态 6.50–6.67 ms（冷启动 8.07 ms）；draw call 616 / 168 / 66 / 47 / 24。
- 目检：阔叶南侧露干，全林视角统一。OPEN：contact 锚点下间距抽稀复核；冠形/树干粗细待美术；AI 素材许可待复核。全部 CANDIDATE。

### P2e 磐石堆 → 零碎小碎石（2026-12-16，Forward Plus）

- 用户反馈旧磐石块石过大、投影读作贴图；新生成碎石候选 A（暖褐圆钝）/B（冷灰多角），接入冷灰 B；7 个岩石节点替换，其余沿用 P2d 全 3/4 布局。
- harness `D:\kudi-godot\map-pilot05-p2e-m8-harness`（快照 `harness/godot-harness-p2e-m8/`）；截图 `validation/godot/p2e-m8/`；统计 `p2e-m8-godot-stats.json`、布局替换 `p2e-m8-layout-swap-stats.json`、锚点 `p2e-anchor-measure.json`。
- 计数：placed 770；纹理 77,631,488 B；稳态 6.50–6.70 ms（冷启动 8.07 ms）；draw call 616 / 168 / 66 / 47 / 24。
- 目检：碎石为零碎灰色砾石堆，无巨石。OPEN：扁平碎石专属阴影口径（现沿用乔木阴影）待美术；碎石形态辨识度待复核；AI 素材许可待复核。全部 CANDIDATE。

### P2f 矮精灵弱阴影分组（2026-12-16，Forward Plus）

- 灌木/碎石不再沿用乔木大黑影；harness `main.gd` 按精灵高度分组给阴影参数（偏移系数/alpha/缩放），乔木不变；布局与精灵素材未改。
- harness `D:\kudi-godot\map-pilot05-p2f-m8-harness`（快照 `harness/godot-harness-p2f-m8/`）；截图 `validation/godot/p2f-m8/`；灌木/碎石阴影对照 `p2f-shadow-grass-compare-sheet.png`、`p2f-shadow-rock-compare-sheet.png`；统计 `p2f-m8-godot-stats.json`。
- 计数：placed 770；纹理 77,631,488 B；稳态 6.53–6.73 ms（冷启动 8.07 ms）；draw call 616 / 166 / 66 / 47 / 24。
- 目检：矮精灵影子缩短变淡缩小，乔木长阴影保持。OPEN：三组系数为探针初值待美术定版；阴影压扁/羽化未评估。参数 PROPOSED，素材 CANDIDATE。

### P2g 阴影方向与树干贴合修正（2026-12-16，Forward Plus）

- 阴影纵向镜像（flip_v）、接触点贴合树干 contact 锚点；光向量改为向右为主、竖向分量较小（对照 demo 孤立树实测）；P2f 分组弱阴影透明度/缩放保留；布局与素材未改。
- harness `D:\kudi-godot\map-pilot05-p2g-m8-harness`（快照 `harness/godot-harness-p2g-m8/`）；截图 `validation/godot/p2g-m8/`；对照 `p2g-shadow-grass-compare-sheet.png`、`p2g-shadow-rock-compare-sheet.png`；统计 `p2g-m8-godot-stats.json`。
- 计数：placed 770；纹理 77,631,488 B；稳态 6.60–6.73 ms（冷启动 8.07 ms）；draw call 616 / 159 / 56 / 43 / 24。
- 目检：影子落树干右侧浅向下、贴合根部，不再竖直下垂。OPEN：光向角度/长度待美术定版；阴影仍复用本体轮廓读作树形，柔和暗斑/压扁羽化未评估。参数 PROPOSED，素材 CANDIDATE。

### P2h 阴影根部对齐树干根部（接壤贴合）修正（2026-12-16，Forward Plus）

- 镜像后影子根部（镜像 contact 点）先对齐本体树干根部 contact 锚点（零偏移紧贴），再沿光向平移；平移长度基准由半画布改为精灵本体高度；P2g 的 flip_v、向右为主光向、分组弱阴影透明度/缩放保留；布局与素材未改。
- harness `D:\kudi-godot\map-pilot05-p2h-m8-harness`（快照 `harness/godot-harness-p2h-m8/`）；截图 `validation/godot/p2h-m8/`；对照 `p2h-shadow-grass-compare-sheet.png`、`p2h-shadow-rock-compare-sheet.png`；统计 `p2h-m8-godot-stats.json`。
- 计数：placed 770；纹理 77,631,488 B；稳态 6.57–6.70 ms（冷启动 8.07 ms）；draw call 616 / 174 / 67 / 47 / 24。
- 目检：影子根部紧接树干基部、向右下出投影，接壤处不再有空档。OPEN：光向角度/长度/透明度待美术定版；阴影仍复用本体轮廓读作树形，柔和暗斑/压扁羽化未评估。参数 PROPOSED，素材 CANDIDATE。

### P2i 影子根部按实测镜像 contact 点对齐（2026-12-16，Forward Plus）

- P2h 影子树干仍偏左偏上、与本体树干脱开。根因：镜像后影子树干段位于影子精灵顶部，而 P2h 对齐把镜像 contact 点当成影子精灵中心（`−anchor` 估算），基准取偏。对策：8 个现役精灵逐一实测镜像 contact 点局部偏移（`shadow_root`，相对画布中心），定位时用实测值替代 `−anchor`；本体高度平移基准、flip_v、向右为主光向、分组弱阴影保留；布局与素材未改。
- harness `D:\kudi-godot\map-pilot05-p2i-m8-harness`（快照 `harness/godot-harness-p2i-m8/`）；截图 `validation/godot/p2i-m8/`；对照 `p2i-shadow-grass-compare-sheet.png`、`p2i-shadow-rock-compare-sheet.png`；统计 `p2i-m8-godot-stats.json`（含各精灵实测 shadow_root）。
- 计数：placed 770；纹理 77,631,488 B；稳态 6.57–6.63 ms（冷启动 8.07 ms）；draw call 616 / 164 / 59 / 43 / 24。
- 目检：针叶/阔叶影子根部与本体树干基部紧贴、向右下出投影，脱开问题消除。OPEN：光向角度/长度/透明度待美术定版；阴影仍复用本体轮廓读作树形，柔和暗斑/压扁羽化未评估。参数 PROPOSED，素材 CANDIDATE。

### P2j 假阴影改为独立软暗斑（2026-12-16，Forward Plus）

- 对照 AI 自然投影参考：镜像复用本体轮廓读作第二棵树、边缘硬、根部易留缝。阴影改为离线生成的径向羽化椭圆暗斑（`shadow-blob.png`）；暗斑按冠幅压扁（宽 = 冠幅×1.0、高 = 冠幅×0.68），根部对齐树干 contact 锚点后沿光向平移；透明度乔木 0.42 / 灌木 0.30 / 碎石 0.20。布局、精灵素材、向右为主光向保留。
- harness `D:\kudi-godot\map-pilot05-p2j-m8-harness`（快照 `harness/godot-harness-p2j-m8/`，含 `shadow-blob.png`）；截图 `validation/godot/p2j-m8/`；对照 `p2j-shadow-grass-compare-sheet.png`、`p2j-shadow-rock-compare-sheet.png`；统计 `p2j-m8-godot-stats.json`。
- 计数：placed 770；纹理 77,720,576 B；稳态 6.50–6.73 ms（冷启动 8.07 ms）；draw call 1541 / 384 / 136 / 100 / 56（暗斑独立 Sprite，未合批）。
- 目检：影子不再读作第二棵树，根部贴树干向右下柔和铺开、边缘羽化。OPEN：暗斑形状/压扁/透明度/光向长度待美术定版；统一椭圆未按冠形分形；draw call 移动端预算未评估。参数 PROPOSED，素材 CANDIDATE。

### L4 水系探针：独立水路 mask + 深浅水色 + 岸线软过渡（2026-12-16，Forward Plus）

- 在 M7 三地形拼接之上验证水体材质与岸线渲染口径，不创造最终水文事实。水文 mask 离线生成（`harness/m7_water_mask.py`，seed 20261226，2048×1152 底图 / 世界 4096×2304）：R=水路覆盖强度（软边）、G=水深（0 岸→1 深）、B/A 留空；一条纵向蜿蜒河（半宽 26–40 底图像素，中段宽两头收窄）+ 右上、左下两个椭圆池塘。shader 新增独立水路路（不复用三通道 one-hot 归一），按 G 在浅水灰绿→深水沉静蓝插值，岸线随 R 软混合；仅叠加极弱低频明暗波动，未做波纹/反光。水色起点取自 demo 抽样（深 74,99,108 / 浅 95,123,134），CANDIDATE 调色起点。
- harness `D:\kudi-godot\map-pilot05-p2k-m8-harness`（快照 `harness/godot-harness-p2k-m8/`，含 `water-mask-2048x1152.png`）；截图 `validation/godot/p2k-m8/`；总览 `m8-p2k-overview-sheet.png` / `m8-p2k-maxzoom-sheet.png`；mask 本体 `water-mask-2048x1152.png`、可视化 `water-mask-preview.png`；统计 `p2k-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）；纹理 87,157,760 B；稳态 6.53–6.67 ms（冷启动 8.03 ms）；draw call 1541 / 384 / 120 / 15 / 18。
- 目检：河流蜿蜒穿林、两池塘落裸岩岸线，岸线软过渡无硬切边，水面深浅有层次。OPEN：最终水路几何/带宽/位置应由模拟世界或地理数据提供，当前 mask 为占位探针；波纹/反光/岸线植被/最终水色待美术；水深通道目前由覆盖强度映射 + 低频斑块，未做真实距岸距离场。参数 PROPOSED，素材 CANDIDATE。

### L5 路网探针：路径 mask + 土路材质与软边衔接（2026-12-17，Forward Plus）

- 在三地形 + 水路之上验证路径 mask 驱动的土路材质与软边衔接；聚落/房屋由独立建筑套件另接，本轮不造建筑。路网 mask 离线生成（`harness/m7_road_mask.py`，seed 20261227，2048×1152 底图 / 世界 4096×2304）：R=路面覆盖（软边）、G=路面磨损（0 边缘→1 路心）；斜向主干 + 东/西岔路 + 左中聚落占位环路。shader 新增独立路网路，叠在水面之上（跨河处为占位桥，不做桥体/渡口）；土路色在边缘→路心之间按磨损插值，边缘随覆盖软混合；路面叠低频斑驳。土路色起点取自 demo 抽样（暖棕偏黄，混入麦田，仅调色起点）。
- harness `D:\kudi-godot\map-pilot05-p2l-m8-harness`（快照 `harness/godot-harness-p2l-m8/`，含 `road-mask-2048x1152.png`）；截图 `validation/godot/p2l-m8/`；总览 `m8-p2l-overview-sheet.png` / `m8-p2l-maxzoom-sheet.png`；mask 本体 `road-mask-2048x1152.png`、可视化 `road-mask-preview.png`；统计 `p2l-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）；纹理 96,594,944 B；稳态 6.53–6.77 ms（冷启动 8.07 ms）；draw call 1541 / 384 / 136 / 217 / 24。
- 目检：斜向主干穿林、聚落环路落在草地，土路与草地/裸土软边衔接自然；路面偏平、缺辙印与碎石颗粒。OPEN：正式路网须接模拟层路网 mask，不在画面层自行决定聚落兴衰与走向；土路色板/路面纹理/辙印/桥梁渡口待美术定版；聚落房屋由建筑模块套件另接。参数 PROPOSED，素材 CANDIDATE。

### L5 农田地块探针：地块 mask + 麦/菜作物材质与垄行（2026-12-17，Forward Plus）

- 在三地形 + 水路 + 路网之上验证地块 mask 驱动的农田材质（金麦/绿菜 + 垄行软边）；田埂围栏/房屋由独立建筑套件另接，本轮不造建筑。农田 mask 离线生成（`harness/m7_field_mask.py`，seed 20261228，2048×1152 底图 / 世界 4096×2304）：R=地块覆盖（软边）、G=作物类型（0 金麦→1 绿菜）；左上纯草地带两个组团共 8 块田。shader 新增独立农田层，叠在路网之上；作物色在金麦↔绿菜之间按类型插值，叠平行垄行明暗与低频斑驳，边缘随覆盖软混合。作物色起点取自 demo 抽样（金麦 H≈38–43、绿菜 H≈80–88，仅调色起点）。
- harness `D:\kudi-godot\map-pilot05-p2m-m8-harness`（快照 `harness/godot-harness-p2m-m8/`，含 `field-mask-2048x1152.png`）；截图 `validation/godot/p2m-m8/`；总览 `m8-p2m-overview-sheet.png` / `m8-p2m-maxzoom-sheet.png`；mask 本体 `field-mask-2048x1152.png`、可视化 `field-mask-preview.png`；统计 `p2m-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）；纹理 106,032,128 B；稳态 6.53–6.67 ms（冷启动 8.07 ms）；draw call 1541 / 384 / 165 / 98 / 442。
- 目检：方块田块读作麦田/菜地两类，垄行节奏近景可见，田块与草地软边衔接；树/灌木仍压田内（既有森林布局未避让农田）。OPEN：正式农田分区须接模拟层/地理数据，不在画面层自行决定作物配比与田块边界；作物色板/垄行方向/田埂围栏/收割季节变体待美术定版；聚落房屋由建筑模块套件另接；森林分布层待正式分区接入后避让农田。参数 PROPOSED，素材 CANDIDATE。

### L5 聚落占位探针：环路内低模房屋块验证位置/间距/尺度（2026-12-17，Forward Plus）

- 在既有聚落环路占位内放程序化低模房屋占位块，验证聚落位置、房屋间距、房屋与树/路/田的尺度关系；占位块不是可复用建筑资产、不进 manifest。确定性采样（seed 20261229）椭圆内 14 个占位点；每栋为墙体俯视矩形（暖灰褐）+ 缩进坡屋顶梯形（红褐 60% / 深灰 40%）；平面世界尺寸宽 30–44、深 26–38（demo 房屋量级 30–45 px）；占位中心沿用路网环路 `(-820,-460)`，rx 389 / ry 173 世界 px。
- harness `D:\kudi-godot\map-pilot05-p2n-m8-harness`（快照 `harness/godot-harness-p2n-m8/`）；截图 `validation/godot/p2n-m8/`；总览 `m8-p2n-overview-sheet.png` / `m8-p2n-maxzoom-sheet.png`；统计 `p2n-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）+ 14 占位块；纹理 106,032,128 B；稳态 6.53–6.73 ms（冷启动 8.07 ms）；draw call 1569 / 409 / 245 / 595 / 175。
- 目检：占位块落在环路内、尺度与散树/土路同量级；仍被既有森林精灵穿插遮挡（分布层未避让聚落）。OPEN：正式聚落位置/规模/人口须接模拟层，画面层不自行决定兴衰；占位块配色/朝向/平面为 PROPOSED 临时口径；院落/围栏/公共建筑另接建筑套件；真实房屋走套件 P0（墙体/门窗/屋顶）；森林分布层待正式分区接入后避让聚落。参数 PROPOSED，占位块 CANDIDATE。

### L3 分布层避让探针：精灵避开水路/路网/农田/聚落环（p2o，2026-12-17，Forward Plus）

- 背景：原 M8 布局（seed 20261222）只按 one-hot 地形 mask 过滤，未避让后增的 L4 水路、L5 路网、农田与聚落环；扫描实测 770 节点中压路 30 / 压田 65 / 落水 31 / 落入聚落环 38。`harness/m8_forest_layout_p2o.py` 在现役部署布局上做确定性避让后处理：水面/农田覆盖 >0.20 禁入；路网覆盖 >0.20 禁入、0.05–0.20 路肩过渡带再做 14 世界 px 退避；聚落椭圆环内乔木/林团/碎石禁入，灌木保留作庭院绿篱预留；被移除节点本轮不补发。
- harness `D:\kudi-godot\map-pilot05-p2o-m8-harness`（快照 `harness/godot-harness-p2o-m8/`，含避让后 `forest-layout.json`）；截图 `validation/godot/p2o-m8/`；总览 `m8-p2o-overview-sheet.png` / `m8-p2o-maxzoom-sheet.png`；统计 `p2o-m8-godot-stats.json`；避让布局 `M8-FOREST/validation/forest-layout-p2o.json`、统计 `forest-layout-p2o-stats.json`。
- 计数：placed 770 → 622（乔木/林团 598→478，灌木 165→137，碎石 7）；移除 148（水 31 / 田 65 / 聚落 31 / 路 50）；纹理 106,032,128 B；稳态 6.63–6.73 ms（冷启动 8.07 ms）；draw call 1273 / 262 / 91 / 343 / 104。避让后复核：on_road / on_field / on_water / 环内非灌木均为 0，环内剩 2 丛灌木。
- 目检：聚落环内乔木清出、仅余灌木与占位房屋；田块内无树，树/灌木落在田埂与草地；整图林带仍成片。OPEN：路肩退避半径、田内是否允许零星孤树、聚落庭院树口径待真人美术定版；可行域内是否补足被移节点与密度回升幅度，由正式分区接模拟层后决定；本轮未改地形/材质，阴影参数仍挂起。参数 PROPOSED，布局 CANDIDATE。

### L3 林带补密探针：避让可行域内按密度加权补抽乔木/灌木（p2p，2026-12-17，Forward Plus）

- 背景：p2o 避让后 622 节点林带局部偏疏。`harness/m8_forest_layout_p2p.py` 在避让可行域内（grass_w>0.82 + 避开水/路肩/田/聚落环）按 fBm 密度场加权补抽；最小间距沿用现役（乔木/林团 24、灌木 32），模板复用现役 3q 集合，针叶/阔叶按 conifer_score 分流；碎石不补发。农田软边阈值 0.15、路肩退避 14 世界 px、聚落环仅灌木可入。
- harness `D:\kudi-godot\map-pilot05-p2p-m8-harness`（快照 `harness/godot-harness-p2p-m8/`，含补密后 `forest-layout.json`）；截图 `validation/godot/p2p-m8/`；总览 `m8-p2p-overview-sheet.png` / `m8-p2p-maxzoom-sheet.png`；统计 `p2p-m8-godot-stats.json`；补密布局 `M8-FOREST/validation/forest-layout-p2p.json`、统计 `forest-layout-p2p-stats.json`。
- 计数：placed 622 → 742（补乔木/林团 90、灌木 30；碎石 7）；纹理 106,032,128 B；稳态 6.50–6.70 ms（冷启动 8.07 ms）；draw call 1513 / 368 / 111 / 423 / 118。避让复核：on_road / on_field / on_water / 环内非灌木均为 0。
- 目检：中部与右侧林带较 p2o 更饱满，聚落环内仍只有灌木与占位房屋、田块内无树。OPEN：补密数量/密度权重为探针初值待美术定版；碎石未补发；可行域内是否补足避让损失、饱满度目标由正式分区接模拟层后决定；本轮未改地形/材质，阴影参数仍挂起。参数 PROPOSED，布局 CANDIDATE。

### 岸线过渡植被探针：沿水路边缘放矮丛占位（p2q，2026-12-17，Forward Plus）

- 背景：demo 河岸/池塘边长芦苇与丛树，现役岸线为裸草直接接水。`harness/m8_shore_layout_p2q.py` 在 water mask 贴岸浅边（R 0.05–0.30）及紧邻草地采样矮丛，复用现役灌木 3q-d/e 做占位；专用芦苇/香蒲精灵后续接素材流程。草地权重 grass_w>0.60，最小间距 18 世界 px；避开深水（R≥0.30 且 3×3 邻域 R≥0.42）、路网路肩、农田、聚落环，与既有精灵间距避让。
- harness `D:\kudi-godot\map-pilot05-p2q-m8-harness`（快照 `harness/godot-harness-p2q-m8/`，含岸线布局 `forest-layout.json`）；截图 `validation/godot/p2q-m8/`（含 `river-bank` 河岸近景）；总览 `m8-p2q-overview-sheet.png` / `m8-p2q-maxzoom-sheet.png`；统计 `p2q-m8-godot-stats.json`；布局 `M8-FOREST/validation/forest-layout-p2q.json`、统计 `forest-layout-p2q-stats.json`。
- 计数：placed 742 → 862（岸线矮丛 120）；纹理 106,032,128 B；稳态 6.57–6.63 ms（冷启动 8.03 ms）；draw call 1753 / 450 / 118 / 522 / 118 / 169。避让复核：岸线节点落深水/田/路/聚落环均为 0。
- 目检：矮丛沿河与池塘边缘成带、未压深水，与既有灌木混排读作岸边草灌。OPEN：芦苇/香蒲专用精灵未出，当前为矮丛占位；岸线植被种类/密度/色板/高低层次待美术定版；岸坡是否保留裸土滩地由美术与模拟层决定；本轮未改地形/材质，阴影参数仍挂起。参数 PROPOSED，布局 CANDIDATE。

### 岸线专用精灵对照：新芦苇/香蒲候选替换占位灌木（p2r，2026-12-17，Forward Plus）

- 为取代 p2q 矮丛占位，先用文生图（Seedream 5.5，透明底）出香蒲 `l3-reed-cattail-a`（冠幅 34 px）与芦苇丛 `l3-reed-bundle-a`（冠幅 30 px）两个候选，经既有去空边/预乘/暖色校正后处理（`harness/m4_reed_prep.py`）成游戏尺寸精灵。
- 布局 `harness/m8_shore_layout_p2r.py`：位置/避让/间距与 p2q 一致（同 seed），仅把 120 个岸线节点改指新模板（香蒲 45% / 芦苇 55%），其余 742 不变；输出 `M8-FOREST/validation/forest-layout-p2r.json`、`forest-layout-p2r-stats.json`。
- harness `D:\kudi-godot\map-pilot05-p2r-m8-harness`（快照 `harness/godot-harness-p2r-m8/`）；截图 `validation/godot/p2r-m8/`；对照图 `p2r-vs-p2q-riverbank.png`；统计 `p2r-m8-godot-stats.json`。
- 计数：placed 862；纹理 106,066,432 B；稳态 6.53–6.60 ms（冷启动 8.07 ms）；draw call 1753 / 450 / 120 / 520 / 118 / 170。避让复核：岸线节点落深水/田/路/聚落环均为 0。
- 目检：新岸线精灵比矮丛更挺、轮廓可与普通灌木区分，贴岸成带。OPEN：新精灵为 AI 候选，未通过真人美术双审核，商用许可/登记口径待真人/法务复核；种类/密度/色板/层次待定版；阴影参数仍挂起。参数 PROPOSED，布局 CANDIDATE。

### 阴影口径探针：贴地平台型暗斑 × 乘色 + 独立阴影层（p2t，2026-12-17，Forward Plus）

- 依据 p2s 离线对照与 demo 孤立树实测：暗斑中心从树木接触点（树干基部，精灵 root 原点）起算 +(0.30, 0.10)×冠幅，宽 1.20×冠幅、高 0.60×冠幅；暗斑贴图换平台型径向 alpha（`harness/m8_shadow_blob_plateau.py` → 128×128，半径 42% 满强度、外圈 smoothstep 羽化）；混合改 `blend_mul` 乘色 tint(0.44, 0.49, 0.55)；阴影放独立 `Sprite2D` 层（z=1，地形 0 之上、精灵之下）。
- harness `D:\kudi-godot\map-pilot05-p2t-m8-harness`（快照 `harness/godot-harness-p2t-m8/`，含 `shadow.gdshader`、`shadow-blob-plateau.png` 与 `forest-layout.json`）；截图 `validation/godot/p2t-m8/`（6 张 + 总览/近景 sheet + `p2t-shadow-before-after.png` 对照）；统计 `p2t-m8-godot-stats.json`。布局/精灵与 p2r 一致（862 节点）。
- 计数：placed 862；纹理 106,066,432 B；稳态 6.53–6.70 ms（冷启动 8.00 ms）；draw call 1600 / 411 / 107 / 483 / 104 / 155。
- 目检：暗斑自树干基部紧贴起始、向右略下摊开，乘色保留草纹，不再读作挂在树旁的污渍；暗斑核心 luma ≈0.15–0.17 vs 邻近草地 ≈0.33–0.50。OPEN：参数为探针初值（PROPOSED）待真人美术定版；椭圆平台暗斑未用冠形剪影；密林重叠乘色压暗上限未设；芦苇/香蒲沿用灌木组强度。

### 阴影口径探针第二轮：收小平台 + 沿光向尾淡 + 长轴倾斜（p2u，2026-12-17，Forward Plus）

- 在 p2t 基础上按美术评价小改：暗斑平台半径 0.42→0.24、沿贴图 +x 从 u=0.55 起再降最多 40%（`harness/m8_shadow_blob_taper.py` → `shadow-blob-taper.png`）；椭圆长轴 `rotation = atan2(oy, ox)`≈18.4°；强度树 1.00 / 灌木 0.45 / 碎石 0.35。中心偏移、冠幅、tint、独立阴影层 z=1 与 p2t 相同。
- harness `D:\kudi-godot\map-pilot05-p2u-m8-harness`（快照 `harness/godot-harness-p2u-m8/`，含 `shadow.gdshader`、`shadow-blob-taper.png` 与 `forest-layout.json`）；截图 `validation/godot/p2u-m8/`（6 张 + 总览/近景 sheet + `p2u-vs-p2t-shadow-compare.png` 三栏对照）；统计 `p2u-m8-godot-stats.json`。布局/精灵与 p2r 一致（862 节点）。
- 计数：placed 862；纹理 106,066,432 B；稳态 6.53–6.70 ms（冷启动 8.07 ms）；draw call 1600 / 418 / 110 / 489 / 107 / 156。
- 目检：暗斑自树干基部起、沿右下拖出并由深到浅，灌木/碎石暗点减轻；field-upper 同区域核心 min luma 0.153（p2t 0.150），尾部回升更早（y=460 行 x=755 处 0.23 vs 0.16）。OPEN：仍为椭圆平台（未换树冠剪影）；密林重叠乘色压暗上限未设；靠水树木影子未做水面裁影；参数 PROPOSED 待真人美术定版。

### 阴影口径探针第三轮：树类树冠剪影投影 + 水面裁影（p2v，2026-12-17，Forward Plus）

- 树类（阔叶 3q-b/c、针叶 3q-a/b、林团 3q-c）阴影改为离线预生成的树冠剪影投影贴图（`harness/m8_shadow_crown.py`：精灵 alpha 剪影沿光向剪切 x+=0.62h / y+=0.21h、竖向压扁 0.72、高斯模糊 σ=0.14×冠幅、smoothstep(0.22,0.95) 平台化、尾淡 40%；包围盒中心对齐 树干+(0.34,0.10)×冠幅）；灌木/碎石/芦苇沿用 p2u 平台暗斑；`shadow.gdshader` 增水面裁影（water_mask.r 0.10–0.35 软过渡）。
- harness `D:\kudi-godot\map-pilot05-p2v-m8-harness`（快照 `harness/godot-harness-p2v-m8/`，含 `shadow.gdshader`、`shadow-blob-taper.png`、5 张 `shadow-crown-*.png` 与 `shadow-crown-meta.json`、`forest-layout.json`）；截图 `validation/godot/p2v-m8/`（6 张 + 总览/近景 sheet + `p2v-vs-p2u-shadow-compare.png` 三栏对照）；统计 `p2v-m8-godot-stats.json`。布局/精灵与 p2r 一致（862 节点）。
- 计数：placed 862；纹理 106,776,576 B；稳态 6.67–6.90 ms（冷启动 7.87 ms）；draw call 1600 / 418 / 114 / 491 / 107 / 161。
- 复核：field-upper 最小 luma 0.114（p2u 0.108）；river-bank 水面像素相对 p2u 0 px 变暗>0.02、3902 px 变亮（原溢到水面的阴影被裁掉）。OPEN：树类阴影不做 flip 镜像；密林重叠乘色压暗上限未设；林团剪影为平滑轮廓；参数 PROPOSED 待真人美术定版。

### 阴影口径探针第四轮：树类 flip 镜像 + 密林重叠软上限（p2w，2026-12-17，Forward Plus）

- flip 镜像：树类 5 模板各生成手性镜像剪影贴图 `shadow-crown-<sid>-flip.png`（`harness/m8_shadow_crown_p2w.py`：投影前把精灵 alpha 剪影关于树干基部竖轴镜像，剪切/压扁/模糊/平台化/尾淡同 p2v，光向仍 +x；正常版与 p2v 贴图逐字节一致）；`main.gd` 在 `flip=true` 时用镜像版 + 其 meta（origin/size），命中 309/862 个树类精灵。
- 重叠软上限：`harness/m8_shadow_overlap.py` 读布局与 meta 预算每个阴影精灵的衰减 f_i=1/(1+D_i/C_CAP)（C_CAP=1.0、FOOT_R=0.55、casters=862，D_i=Σ_j strength_j·max(0,1−d_ij/(R_i+R_j))，R=FOOT_R·冠幅·scale），写 `shadow-overlap-atten.json`（与 sprites 同序）；`main.gd` 把 strength 乘该系数（树类剪影与灌木/碎石/芦苇平台暗斑一致适用）。孤立精灵 f=1 不变（372 个 >0.95）；中位 0.877，<0.5 共 53 个。
- 离线覆盖度模拟（树类剪影 alpha 之和，2048×1152）：不衰减 max 1.984 / p99.9 1.796 / >1.0 有 8215 px；C=1.0 时 max 1.000 / p99.9 0.996 / >1.0 0 px。参数对照：C=0.7 村落阴影发虚，C=1.3 与 1.0 接近，取 1.0。
- harness `D:\kudi-godot\map-pilot05-p2w-m8-harness`（快照 `harness/godot-harness-p2w-m8/`，含 main.gd、shadow.gdshader、shadow-crown-meta.json、5+5 张 shadow-crown 贴图、shadow-overlap-atten.json、forest-layout.json）；截图 `validation/godot/p2w-m8/`（6 张 + 总览/近景 sheet + `p2w-vs-p2v-shadow-compare.png` + `p2w-overlap-before-after.png` + `p2w-crown-flip-offline.png`）；统计 `p2w-m8-godot-stats.json`。布局/精灵/着色器与 p2v 一致（862 节点）。
- 计数：placed 862；纹理 107,494,912 B；稳态 6.50–6.73 ms（冷启动 8.07 ms）；draw call 1600 / 418 / 114 / 491 / 107 / 161。
- 复核（p2w vs p2v 同视图逐像素 luma 差）：village-wide 均值 +0.0024、最大 +0.241、变暗>0.03 为 0 px；out-2x 均值 +0.0024、变亮>0.03 共 14938 px（>0.10 有 3991 px）；village 均值 +0.0008、最大 +0.157；field-upper 仅 1029 px 变化；map-fit 最小 luma 0.064→0.090。flip 与正常剪影 IoU：0.969 / 0.881 / 0.904 / 0.928 / 0.982。OPEN：衰减为离线邻域密度近似；flip 只覆盖树类 5 模板；林团剪影为平滑轮廓；参数 PROPOSED 待真人美术定版。

### 阴影口径探针第五轮：树冠剪影投影叶簇边缘细节（p2x，2026-12-17，Forward Plus）

- 只改软硬两参数：σ 0.14→0.10×冠幅、smoothstep (0.22,0.95)→(0.24,0.90)（`harness/m8_shadow_crown_p2x.py`，参数留档 `shadow-crown-params-p2x.json`）；几何/尾淡 40%/flip 镜像（5+5 张贴图）同 p2w；重叠软上限直接沿用 p2w 的 `shadow-overlap-atten.json`（C_CAP=1.0、FOOT_R=0.55、862 项）；tint、z=1、水面裁影、灌木/碎石/芦苇平台暗斑不变。
- 参数阶梯（离线 + 引擎三档对照）：σ .06/ss .35-.75 发硬像剪纸；σ .085/ss .30-.86 尚可略脆；σ .10/ss .24-.90 保软边且叶簇凹口可见 → 定稿 .10/.24-.90。贴图尺寸：阔叶 3q-b 113×74、3q-c 116×77、针叶 3q-a 85×65、3q-b 79×61、林团 250×151（各 +1 flip）。
- 离线覆盖度（树类剪影 alpha 之和，2048×1152）：沿用衰减表下 max 1.040、p99.9 1.000、>1.0 仅 28 px、>1.5 为 0；不衰减 max 2.000、>1.0 有 7406 px。
- harness `D:\kudi-godot\map-pilot05-p2x-m8-harness`（快照 `harness/godot-harness-p2x-m8/`）；截图 `validation/godot/p2x-m8/`（6 张 + 总览/近景 sheet + `p2x-vs-p2w-shadow-compare.png` + `p2x-sigma-ladder-offline.png`）；统计 `p2x-m8-godot-stats.json`。布局/精灵/着色器与 p2w 一致（862 节点）。
- 计数：placed 862；纹理 107,306,496 B；稳态 6.43–6.70 ms（冷启动 8.07 ms）；draw call 1600 / 416 / 113 / 491 / 106 / 160。
- 复核（p2x vs p2w 逐像素 luma 差）：village 均值 +0.0002、|差|均值 0.0006、极值 +0.062/−0.066（变暗>0.03 1053 px）；village-wide 均值 +0.0003、极值 +0.067/−0.074；整图 mean|差| ≤ 0.0009。OPEN：σ/ss 取舍偏主观；衰减表沿用 p2w（新贴图下 28 px 略超 1.0）；flip 只覆盖树类 5 模板；林团剪影未做逐棵小树分瓣；参数 PROPOSED 待真人美术定版。

### 水面材质探针：可平铺程序化水纹细节（p2y，2026-12-17，Forward Plus）

- 新贴图 `textures/water_detail.png`（256×256；`harness/m8_water_detail.py`）：随机整数波矢平面波叠加（无缝）+ wrap 模糊；R 柔和低频起伏、G 大块柔和亮区、B 稀疏柔和碎亮斑。demo 河面参考：平均 RGB (0.335,0.441,0.481)、亮度 p5/p50/p95 0.31/0.426/0.492，属平静蓝灰渐变 + 零星淡亮斑。
- `stitch.gdshader` 水路段落：`water_detail`（repeat_enable, filter_linear_mipmap）+ `water_tile=(256,256)`；`water *= 1+(wd.r−0.5)·0.16·(0.5+0.5·deep)`；G 亮区 `smoothstep(0.55,0.95)·deep` mix 0.12 → (0.62,0.74,0.78)；B 碎光 `smoothstep(0.25,0.90)·deep` mix 0.18 → (0.80,0.87,0.89)；岸影 `×(1−0.06·bank)`；浅滩提亮同前。水色常量/water_mask/阴影裁影/路网/农田/地形/精灵/阴影不变。
- 弃用变体：v1 细脊 caustic 线像电路板；v2 glint 0.50 亮点过密像撒糖；v3 定稿（glint 0.18、bank 0.06、ripple 0.16、sheen 0.12）。
- harness `D:\kudi-godot\map-pilot05-p2y-m8-harness`（快照 `harness/godot-harness-p2y-m8/`）；截图 `validation/godot/p2y-m8/`（6 张 + 总览/近景 sheet + `p2y-vs-p2x-water-compare.png` + `p2y-water-detail-offline.png`）；统计 `p2y-m8-godot-stats.json`。布局/精灵/阴影与 p2x 一致（862 节点）。
- 计数：placed 862；纹理 107,657,728 B；稳态 6.50–6.73 ms（冷启动 8.07 ms）；draw call 1600 / 416 / 113 / 491 / 106 / 160。
- 复核（p2y vs p2x 逐像素 luma）：field-upper（无水）0 px 变化；river-bank 均值 +0.0008、|差|均值 0.0013、极值 +0.117/−0.046、|差|>0.02 共 9359 px；水面类像素平均 RGB (0.315,0.402,0.417)→(0.319,0.406,0.420)，亮度 p5/p50/p95 0.352/0.374/0.424 → 0.353/0.376/0.430。OPEN：水纹为程序化噪声、无流向/动画/方向性高光；water_tile 与权重为探针初值 PROPOSED 待真人美术定版。

### 河岸带探针：湿泥→砂砾岸带 + 收窄水缘 + 淡色水线（p2z，2026-12-17，Forward Plus）

- 只改 `stitch.gdshader` 水面段（不新增贴图）：`wa_raw = clamp(wm.r)`；水面混合改用 `wa = smoothstep(0.30, 0.70, wa_raw)`（水陆过渡约 72 → 44 世界 px）。
- 岸带：`bank_band = smoothstep(0.03,0.22,wa_raw) × (1 − smoothstep(0.36,0.62,wa_raw))`，`× (0.35 + 0.65·smoothstep(0.28,0.62,bpos))` 断续；`bpos = water_detail.r`（`w/(water_tile×1.75)`，448 世界 px 周期）；`wet_mud = (0.365,0.330,0.245)·(0.55+0.45·grain)`、`sand = (0.575,0.515,0.385)·(0.60+0.40·grain)`、`wetw = smoothstep(0.10,0.34,wa_raw)`；`grain = clamp(luma(detail_soil/mean_soil),0.4,1.6)`；`col = mix(col, bank_col, bank_band)` 在水混合之前。
- 水线：`rim = smoothstep(0.55,0.63,wa_raw) × (1 − smoothstep(0.66,0.80,wa_raw)) × (0.30+0.70·smoothstep(0.40,0.62,bpos))`；`water = mix(water, vec3(0.70,0.79,0.80), rim×0.17)`。p2y 水材（起伏/亮区/碎光/岸影/浅滩提亮）、水色常量、mask、阴影、路网、农田、地形、精灵不变。
- 弃用 v1：岸带 0.04–0.24 / 0.34–0.58、斑驳 0.55+0.45、wet_mud (0.335,0.300,0.222)、水线 0.56–0.66 / 0.70–0.84 ×0.22 → 窄河段整圈像描边、水线偏亮。v2（现行）见上。
- harness `D:\kudi-godot\map-pilot05-p2z-m8-harness`（快照 `harness/godot-harness-p2z-m8/`）；截图 `validation/godot/p2z-m8/`（6 张 + overview/maxzoom sheet + `p2z-vs-p2y-bank-compare.png`）；统计 `p2z-m8-godot-stats.json`；参数与配色登记 `RENDER-PARAMS-REGISTER.md` §4.3/§4.5/§4.6。布局/精灵/阴影与 p2y 一致（862 节点）。
- 计数：placed 862；纹理 107,657,728 B；稳态 6.67–6.77 ms（冷启动 8.07 ms）；draw call 1600 / 416 / 113 / 491 / 106 / 160。
- 复核（p2z vs p2y 逐像素 luma）：river-bank 均值 −0.0003、|差|均值 0.0027、极值 +0.213/−0.266、|差|>0.02 共 24,359 px；out-2x 14,390；village-wide 11,392；village 4,266；map-fit 10,201；field-upper（无水无岸）0 px 变化。OPEN：岸带未分受光/背光岸；岸边装饰（芦苇加密、岸石、浅滩碎石、倒木）未做；跨河桥/渡口占位；参数 PROPOSED 待真人美术定版。

### 岸边装饰加密探针：成丛芦苇 + 缩小版岸石（p2z2，2026-12-17，Forward Plus）

- 布局：`harness/m8_shore_decor_p2z2.py`（seed 20261232）在 `forest-layout-p2r.json`（862 节点）后追加 145 节点 → `M8-FOREST/validation/forest-layout-p2z2.json`：60 丛 121 株芦苇（`l3-reed-cattail-a` 45% / `l3-reed-bundle-a` 55%，丛内 5–12 px，丛心距既有 ≥14 px，scale 0.80–1.08）+ 24 个岸石（`l3-rock-scree-3q-b`，scale 0.34–0.52，water R<0.36，岸石间 ≥80 px，与任何精灵 ≥16 px）；共 1007 节点。shader（p2y 水材 + p2z 岸带）、贴图、阴影参数与 p2z 完全一致。
- harness `D:\kudi-godot\map-pilot05-p2z2-m8-harness`（快照 `harness/godot-harness-p2z2-m8/`）；截图 `validation/godot/p2z2-m8/`（6 张 + overview/maxzoom sheet + `p2z2-vs-p2z-shore-compare.png`）；统计 `p2z2-m8-godot-stats.json`。
- 计数：placed **1007**；纹理 107,657,728 B；稳态 6.47–6.70 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220。
- 复核（p2z2 vs p2z 逐像素 luma）：river-bank |差|均值 0.0012、极值 +0.463/−0.459、|差|>0.02 共 6599 px；out-2x 4448；village-wide 4455；map-fit 3450；village 555；field-upper（无新增精灵）**0 px**。OPEN：岸石为碎石堆精灵缩小非专用素材；无倒木/独立浅滩碎石；密度/丛大小/岸石数量 PROPOSED 待真人美术定版；芦苇/香蒲精灵为 AI 候选未过双审核/法务；跨河桥/渡口仍为占位。

### 跨河桥/渡口占位探针：路压水面段换木板桥面（p2z3，2026-12-17，Forward Plus）

- 改动：仅 `stitch.gdshader` 路网段新增 `wsub` 桥面分支（触发 `wsub=smoothstep(0.10,0.38,wa_raw)` 且 `ra>0.001`）：12 向圆周（r=30 世界 px）采 `road_mask.r` 二阶矩求路切向，量化 15° 步进锁定方向，沿路向木板 `plank=0.5+0.5·sin(along·0.42+0.5·sin(across·0.05))` + 板缝 `smoothstep(0.86,0.99)`×0.38 + 木色 (0.43,0.32,0.20)→(0.64,0.51,0.33) + 边梁 `mix(0.50,1.0,smoothstep(0.10,0.50,wear))`；布局（1007 节点）/贴图/阴影/水面/岸带/农田/精灵与 p2z2 完全一致。
- 试调：v1 `wear` 梯度（平台值无梯度→噪点）弃；v2 二阶矩 r=16（< 路半宽 ~22→各向同性→细碎颗粒）弃；v3 r=30 保留 3 px 高频木纹（盖住板条）弃；v4 去高频木纹但方向连续变化→条纹卷成指纹漩涡（‖w‖·dθ/dx 放大相位梯度）弃；v5 加 15° 量化 → 木板条清晰，三处跨河点（河岸视图右上、聚落环路、右下）均生效。
- harness `D:\kudi-godot\map-pilot05-p2z3-m8-harness`（快照 `harness/godot-harness-p2z3-m8/`）；截图 `validation/godot/p2z3-m8/`（6 张 + overview/maxzoom sheet + `p2z3-vs-p2z2-bridge-compare.png`）；统计 `p2z3-m8-godot-stats.json`。
- 计数：placed **1007**；纹理 107,657,728 B；稳态 6.47–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（与 p2z2 一致）。
- 复核（p2z3 vs p2z2 逐像素 luma）：river-bank |差|均值 0.00164、最暗 −0.257、|差|>0.02 共 8,272 px（1.40%）；village 6,708；out-2x 3,741；village-wide 1,679；map-fit 947；field-upper（无水）**0 px**。OPEN：无栏杆/桥墩/桥头衔接；渡口未单独区分；木板周期/木色/板缝/边梁/15° 量化/r=30 均 PROPOSED 待真人美术定版；岸带/水材/岸边装饰仍为前轮 PROPOSED。

### 跨河桥面观感重做（p2z4，2026-12-17，Forward Plus）

- 改动：仅 `stitch.gdshader` 路网段桥面分支——横向细木板（`plank=0.5+0.5·sin(along·0.85+0.35·sin(across·0.05+1.3))`，周期 ≈7.4 px）、板缝 `smoothstep(0.76,0.995)`×0.20、逐板深浅、木色 (0.475,0.395,0.275)→(0.615,0.530,0.375)、边梁/外缘压暗、桥头提亮、水面落影 0.26（`sh_r`=road_mask(w−(7,3.5))）；路向（r=30/12 向/15° 量化）、触发、布局 1007、贴图/阴影/水面/岸带/农田/精灵不变。
- harness `D:\kudi-godot\map-pilot05-p2z4-m8-harness`（快照 `harness/godot-harness-p2z4-m8/`）；截图 `validation/godot/p2z4-m8/`（6 张 + overview/maxzoom sheet + `p2z4-vs-p2z3-bridge-compare.png`）；统计 `p2z4-m8-godot-stats.json`。
- 计数：placed **1007**；纹理 107,657,728 B；稳态 6.47–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z3）。
- 复核（p2z4 vs p2z3 逐像素 luma）：river-bank |差|均值 0.00069、|差|>0.02 共 6,264 px（1.06%）；village 4,944；out-2x 2,779；village-wide 1,217；map-fit 705；field-upper（无水）**0 px**。OPEN：桥宽同路、无栏杆/桥墩/桥头台阶；渡口未区分；参数 PROPOSED 待真人美术定版。



### 跨河桥结构识别（p2z5，2026-12-17，Forward Plus）

- 改动：仅 `stitch.gdshader` 路网段桥面分支——6 px 横板 + 逐板 hash 深浅（木色 (0.420,0.355,0.275)→(0.545,0.475,0.375)）、两侧栏杆带 wear 0.28–0.70（栏顶 (0.60,0.52,0.40)×0.85、外缘压暗、立柱每 14 px ×0.30）、外侧立面 `mix(0.45,1.0,smoothstep(0.03,0.26,wear))`、桥头暗土 `(0.395,0.345,0.275)`×0.75、水面落影偏移 (12,6) 强度 0.34；路向（r=30/12 向/15° 量化）、触发、布局 1007、贴图/阴影/水面/岸带/农田/精灵不变。
- harness `D:\kudi-godot\map-pilot05-p2z5-m8-harness`（快照 `harness/godot-harness-p2z5-m8/`）；截图 `validation/godot/p2z5-m8/`（6 张 + overview/maxzoom sheet + `p2z5-vs-p2z4-bridge-compare.png`）；统计 `p2z5-m8-godot-stats.json`。
- 计数：placed **1007**；纹理 107,657,728 B；稳态 6.47–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z4）。
- 复核（p2z5 vs p2z4 逐像素 luma）：river-bank |差|均值 0.00058、|差|>0.02 共 6,231 px（1.06%）；village 4,835；out-2x 2,768；village-wide 1,211；map-fit 691；field-upper（无水）**0 px**。OPEN：桥宽同路；栏杆为程序化色带非独立几何；无桥墩/独立桥台；渡口未区分；参数 PROPOSED 待真人美术定版。

### 桥栏杆端头与柱点修正（p2z6，2026-12-17，Forward Plus）

- 改动：仅 `stitch.gdshader` 桥面栏杆段——`rail_fade=smoothstep(0.16,0.50,wsub)` 缩放栏杆 mix 与立柱；立柱改为 `post_along`（14 px 周期、半宽 0.14）× `post_across`（wear 0.28–0.34 起、0.40–0.48 结束的外侧窄带），压暗 0.34；路向、触发、木板、木色、外侧立面、桥头混色、水面落影、布局 1007、贴图/阴影/水面/岸带/农田/精灵不变。
- harness `D:\kudi-godot\map-pilot05-p2z6-m8-harness`（快照 `harness/godot-harness-p2z6-m8/`）；截图 `validation/godot/p2z6-m8/`（6 张 + overview/maxzoom sheet + `p2z6-vs-p2z5-bridge-compare.png` + `p2z6-bridge-detail-zoom.png`）；统计 `p2z6-m8-godot-stats.json`。
- 计数：placed **1007**；纹理 107,657,728 B；稳态 6.53–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z5）。
- 复核（p2z6 vs p2z5 逐像素 luma）：river-bank |差|均值 0.00002、|差|>0.02 共 **158 px（0.027%）**；village 143；out-2x 74；village-wide 35；map-fit 19；field-upper（无水）**0 px**。本轮为轻微遮罩修正；OPEN：美术复核指出桥体应等宽，但当前跟随道路 mask 宽度与 `wsub`/`abut`/`rail_fade` 软过渡，桥头和弯道视觉宽度/大小不稳定（见 `validation/godot/p2z6-m8/p2z6-bridge-detail-zoom.png`），后续需固定宽度桥面 mask、独立桥体几何或专用桥套件；栏杆仍为程序化色带、无独立几何/端柱，无真实桥墩/桥台，渡口未区分；参数 PROPOSED 待真人美术定版。

### 陆地土路车辙/路面层次探针（p2z7，2026-12-19，Forward Plus）

- 改动：仅 `stitch.gdshader` 普通陆地道路段——24/48 双半径、12 向二阶矩求连续路向；沿法线 ±64 world px、步长 4 扫描 `road_mask.r>0.22` 估中心与半宽；左右软车辙位于约 `0.395/0.425·half_width`，辙宽 `clamp(half_width*0.17,2.4,4.6)`，颜色为 `road*(0.78,0.745,0.665)`、mix 强度 0.22，并加最大 0.045 的路心干土提亮；低各向异性、超宽路（40–52 px 半宽）和桥头水段淡出。p2z6 桥面、水面、岸带、植被、农田、聚落与 1007 节点布局不变。
- harness `D:\kudi-godot\map-pilot05-p2z7-m8-harness`（快照 `harness/godot-harness-p2z7-m8/`）；截图 `validation/godot/p2z7-m8/`（6 张 + overview/maxzoom sheet + `p2z7-vs-p2z6-road-rut-compare.png` + `p2z7-road-rut-detail-zoom.png`）；统计 `p2z7-m8-godot-stats.json`。
- 计数：placed **1007**；纹理 107,657,728 B；稳态 6.50–6.77 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z6）。
- 复核（p2z7 vs p2z6 逐像素 luma）：village |差|均值 −0.00021、|差|>0.02 共 **1,853 px（0.314%）**；river-bank 1,572；out-2x 1,285；map-fit 471；village-wide 473；field-upper **0 px**；所有视图无 |差|>0.05。AI 初筛为 **CONDITIONAL PASS（低对比程序化车辙探针）**，不是真人美术批准。OPEN：无中心线/道路 UV/signed distance，岔口、急弯、广场和超宽路仍可能不稳定；无泥坑、碎石、积水、脚印/蹄印、车辙深度或道路等级差异；桥等宽问题按 p2z6 OPEN 未在本轮处理。

### 程序化正俯视屋顶探针（p2z9，2026-12-19，Forward Plus）

- 背景：p2z8 使用 `MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE@0.1.0/0.2.0` 调 ComfyUI SDXL Base 生成 8 张候选，R1 多为 3/4 建筑插画/院落道具/材质表，R2 多为满幅屋面材质或透视建筑，未进入抠图和引擎接入。p2z9 改走 P4 一致的程序化 footprint 路线。
- 改动：从 p2z7 harness 复制 `D:\kudi-godot\map-pilot05-p2z9-m8-harness`，仅改 `main.gd` 的 ROOT/截图前缀、`_place_village_placeholders()` 朝向/类型选择，并新增内部绘制类 `TopDownHouse`。14 栋房屋的位置、尺寸、seed、z 排序和其他图层不变；无新增贴图。
- 视觉参数：陶瓦 `#9D5437/#82402B/#B67551/#5A382B`、灰木瓦 `#776B5E/#62594F/#928677/#453F38`、茅草 `#AB9562/#917B50/#BEAB74/#5D4E33`；檐口 1 px，材质行间距 3.5/2.9/3.9 px，屋脊 1.5 px 深底 + 0.8 px 亮线，三层低透明接触阴影。第一版小烟囱因在目标尺度像杂点被移除。
- harness 快照 `harness/godot-harness-p2z9-m8/`；截图 `validation/godot/p2z9-m8/`（6 张 + overview/maxzoom sheet + `p2z9-vs-p2z7-roof-compare.png` + `p2z9-roof-detail-zoom.png`）；统计 `p2z9-m8-godot-stats.json`。
- 计数：placed **1007**、房屋 **14**；纹理 107,657,728 B；稳态 6.50–6.80 ms（冷启动 8.07 ms）；draw call 1885 / 533 / 121 / 597 / 99 / 220。
- 复核（p2z9 vs p2z7 逐像素 luma）：village |差|>0.02 共 **31,422 px（5.327%）**、village-wide 7,865、out-2x 6,665、map-fit 1,997、field-upper 4,937（差异包围盒 `(830,491)–(1023,575)`，为视图边缘两栋房屋）、river-bank **0 px**。AI 初筛为 **CONDITIONAL PASS（聚落屋顶体量/材质方向探针）**，不是真人美术批准。OPEN：房屋重叠/压田、院落与街道关系、真实道路朝向、正式屋面材质/图集、门窗/山墙/烟囱/L 形翼房/公共建筑层级和 LOD 均未解决。

### 沿街聚落布局探针（p2z10，2026-12-19，Forward Plus）

- 背景：p2z9 只替换屋顶绘制，未解决 p2n 随机椭圆布局中的房屋重叠、压田和朝向不沿街。p2z10 保持 p2z9 屋顶类、地形/水/路/桥/农田/植被节点不变，新增离线确定性布局生成器。
- 布局：seed `20261230`；道路拟合椭圆 `cx=-820, cy=-460, rx=390, ry=170`；南弧 58°–146° 8 栋、东北弧 294°–334° 4 栋，共 **12** 栋；宽 31.0–39.1、深 28.0–34.0 world px。生成器检查道路/农田/水面 mask、植被近似圆净距、门前道路采样和含 1 px 檐口、6 px 目标间距的 OBB/SAT 碰撞。
- 改动：p2z9 harness 复制为 `D:\kudi-godot\map-pilot05-p2z10-m8-harness`；`main.gd` 改为读取 `village-layout-p2z10.json`，不再用 seed `20261229` 自行随机；屋顶颜色/材质线/阴影参数不变。
- harness 快照 `harness/godot-harness-p2z10-m8/`；布局 `M8-FOREST/validation/village-layout-p2z10.json`；生成器 `harness/m8_village_layout_p2z10.py`；截图 `validation/godot/p2z10-m8/`（6 张 + overview/maxzoom sheet + 布局规划图 + `p2z10-vs-p2z9-layout-compare.png` + `p2z10-layout-detail-zoom.png`）；统计 `p2z10-m8-godot-stats.json`。
- 计数：森林 placed **1007**、房屋 **12**；纹理 107,657,728 B；稳态 6.47–6.77 ms（冷启动 8.07 ms）；draw call 1879 / 528 / 117 / 590 / 95 / 220。
- 实测极值：农田足迹 `q90=0`、水面 `max=0`、道路 `q90≤0.2214`、植被近似净距 ≥1.82 px、门前道路最大采样 ≥1.000；最终 OBB 成对检查通过。
- 复核（p2z10 vs p2z9 逐像素 luma）：village |差|>0.02 共 **33,870 px（5.742%）**、village-wide 8,479、out-2x 6,871、map-fit 2,136、field-upper 2,956、river-bank **0 px**。AI 初筛为 **CONDITIONAL PASS（最小沿街布局/碰撞探针）**，不是真人美术批准、最终村庄规划或主游戏 VALIDATION。OPEN：布局仍稀疏规整，无院落/入户路径/第二进/公共建筑层级/真实道路图；灌木未迁移，恢复 14 栋或加密需地块编辑；p2z9 屋面材质/构件 LOD 与桥等宽问题仍未解决。

### 3.18 31° 房屋立面/落地锚点探针（p2z11，2026-12-19，Forward Plus）

- 背景：用户对照桌面 demo 明确指出 p2z9/p2z10 房屋仍是 90° 屋顶贴片，角度不符合约 31° 偏离垂直的 3/4 鸟瞰口径；该口径已写入 `AGENTS.md` §3.1 与 VIS-019。地形、道路、农田、水系、mask、碰撞和选址仍保持 2D 正俯视，只改立体房屋的画面表现。
- 改动：p2z10 harness 复制为 `D:\kudi-godot\map-pilot05-p2z11-m8-harness`；继续读取 `village-layout-p2z10.json`，但房屋根节点不再整体旋转，`yaw` 传入新的 `ObliqueHouse` 绘制器。投影使用 `ground_y=cos31°≈0.85717`、`height_z=sin31°≈0.51504`，按世界法线选择朝南/侧立面，并绘制山墙、石基、门窗、檐口、屋脊和偏移接触影。
- harness 快照 `harness/godot-harness-p2z11-m8/`；归档脚本 `harness/p2z11_m8_archive.py`；截图 `validation/godot/p2z11-m8/`（6 张 + overview/maxzoom sheet + `p2z11-vs-p2z10-facade-compare.png` + `p2z11-facade-detail-zoom.png`）；统计 `p2z11-m8-godot-stats.json`、运行日志 `p2z11-run.log`。
- 计数：森林 placed **1007**、房屋 **12**；纹理 107,657,728 B；稳态 6.50–6.77 ms（冷启动 8.07 ms）；draw call 2127 / 755 / 365 / 838 / 95 / 220。
- 复核（p2z11 vs p2z10 逐像素 luma）：village |差|>0.02 共 **15,653 px（2.654%）**、village-wide 3,932、out-2x 3,221、map-fit 980、field-upper **0 px**、river-bank **0 px**。AI 初筛为 **CONDITIONAL PASS（最小 31° 体量/南墙/接触锚点探针）**：zoom 1 可读出屋顶、浅色立面、门窗和落地阴影，且未改动地形/桥/水/农田视图；但屋顶坡度、墙面材质、门窗比例、山墙和 LOD 仍生硬，不是真人美术批准、正式建筑资产、Release 或主游戏 VALIDATION。
- OPEN：建筑细节与 zoom-out LOD 待美术定版；门向/入户路径需接道路中心线；p2z10 布局稀疏、院落/公共建筑缺失、灌木迁移和 p2z6 桥等宽问题继续保留。

## 4. 验证暴露的共性问题

1. **单体精灵无法在裸 SDXL Base 上隔离产出**：树/岩石先验把画面填满或带入枝干，空背景与单一主体约束不足；引擎内灰底矩形直接暴露，去底前不具备摆放条件。
2. **地块贴图平铺重复规律可见**：2×2 下条带/区块对称复现；本轮未做无缝化与边缘退化（沿用草地试点的 offset+inpaint 方案尚未应用到地块）。
3. **写实秸秆/土地质感压过手绘地图语言**：与 demo 参考图的手绘风仍有差距；当前服务无插画风底模或 LoRA。
4. **R3 新增观察**：青绿作物移除行列语汇后可压住田块网格，但表面退化为斑驳噪声、作物身份弱；麦田为消除重复条带而弱化行列后，垄行节奏整体丢失。纯提示词未同时解决"边界先验"与"表面质感"。
5. 本轮未测量帧率、Draw Call、显存与 LOD 表现；这些需在真实目标硬件与主游戏场景中验证。
6. **R4 加 P1 LoRA 后的观察**：LoRA 把手绘水彩色调压得更柔、更绿，但三类地表的核心问题未解决——麦田仍缺垄行节奏并偏向近景密穗，青绿作物被战棋地图先验带回方格村落场景，裸岩仍读作干裂石板。纯 LoRA 风格叠加未在本轮达到 demo 手绘地图观感；是否需要 P2 换底模或 P3 参考图约束，待真人方向确认。

## 5. 未执行项与边界

- 未抠图、未导出透明 PNG、未统一轴心/尺度；
- 未做四边无缝 pass、未放大、未测 mipmap 远观虚化；
- 未登记 `manifests/assets.yaml`，未进入任何审核/批准/发布流程；
- harness 为临时验证工程，脚本与截图留存于本试点目录，不作为主游戏资源。

## 6. 下一步建议（PROPOSED，待人工/美术方向确认）

1. 单体路线：评估参考图/ControlNet 约束或专用精灵底模；先在纯色背景产出封闭轮廓，再走抠图 pass。
2. 麦田地表：以 wheat-r2-55 为对照方向，修正残秆条带的重复规律与色调，补无缝化 pass 后再平铺复测。
3. 青绿作物与岩石地表：先重新定义资产类别（单一作物表面 / 岩石地表贴图 / 单体精灵），再决定提示词方向。
4. 任何候选进入入库前，仍须按 `docs/asset-management/review-version-release-v1.md` 走真人视觉/技术双审核。
