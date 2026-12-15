# P4 程序化地形 + 手绘贴图 — 地形材质生产规范（DRAFT / PROPOSED）

**状态：** 本规范是 P4 主路线的执行草案。路线优先级已由用户确认为 **VIS-018**；本规范的分层接口、样板顺序与验收要点均为 **PROPOSED**，须经技术验证与实测修订。**规范草案本身不批准任何现有贴图、模型或候选稿进入正式生产。**

## 1. 背景与决策依据

MAP-PILOT-05 R1–R6 已完成四条生成侧路径的试点，记录全部保留在本目录：

| 路径 | 轮次 | 结论 |
| ---- | ---- | ---- |
| 裸 SDXL Base + 提示词 | R1–R3 | 树单体退化 3/4 英雄树，岩石退化为地表，麦田垄行丢失，青绿退回田块网格 |
| Fixedbot 战斗地图 LoRA（P1） | R4 | 色调变柔，但麦田密穗旋流、青绿方格村落、裸岩石裂马赛克未改善 |
| LoRA 权重隔离（0.6 / 0.8 vs 裸 Base） | R5 | 三条件同 seed 近一致；调 LoRA 权重无收益 |
| 水彩风格 LoRA（P2.1） | R6 | 麦田主体被冲成空 wash；裸岩裂纹、青绿网格先验依旧；风格叠加不解决结构 |

**瓶颈判断：** 当前问题首先是地形结构的可控性，其次才是画风。
- 麦田需要真实的作物行列、密度和边界，不是近景密穗旋流；
- 裸岩需要连续的岩石形态，不是随机裂纹马赛克；
- 青绿地表需要自然连续的色彩与植被分布，不是规则方格；
- 相邻地形之间需要自然过渡，不能依赖生成模型碰运气。

## 2. 路线分工（VIS-018）

世界地图由三层保证一致性：

1. **程序化层**：决定地形区域划分、边界形状、地形分布与相邻过渡；结构由规则/算法确定，不靠文生图抽样碰运气。
2. **材质层**：逐类产出独立地表贴图（草地、麦田、裸岩、森林、泥土等）；AI 仅辅助生成材质候选，人工审核后入正式资产。
3. **渲染层**：统一全局光照、色彩平衡、纹理密度与地图视角，保证拼接后整体一致。

辅助实验（OPEN，不承担地形结构生成）：
- **P2 风格化底模**（如 DreamShaper XL 系列）：仅作风格参考实验；
- **P3 ControlNet / 参考图约束**：待精灵参考稿方向确定后再评估；
- 已装 P1 Fixedbot LoRA、P2.1 水彩 LoRA：仅作辅助素材参考，不进入主链路。

## 3. 最小可行样板（MVP）与执行顺序

先建立一块可验证的样板，不立即铺开全部地形：

1. **规范确认**：本规范随实测修订；明确每类材质的输入、输出、命名与验收边界。
2. **第一块标准地表**：以 MAP-PILOT-04 / 草地试点现有草地候选为基础，完成标准地表样板（候选仍须通过独立 Godot Shader 组合验证与双审核，不因其作为样板基础而自动批准）。
3. **过渡样板**：先做草地 ↔ 裸土、草地 ↔ 麦田两类相邻过渡，验证边缘衔接方案，避免明显拼接缝；分层输入/输出契约见 [P4-TRANSITION-SPEC.md](P4-TRANSITION-SPEC.md)（DRAFT）。
4. **第二批材质**：森林、裸岩等其余地表贴图。
5. **世界地图拼接测试**：在真实地图布局上做放大、缩小、平铺、拼接后的整体观感检查。
6. **真人评审入库**：通过视觉/技术双审核后，才登记正式资产；未通过前保持候选状态。

## 4. 各类材质验收要点（AI 初筛口径，最终以真人美术评审为准）

| 材质 | 必须成立 | 必须排除 |
| ---- | ---- | ---- |
| 草地 | 连续草色与草簇疏密自然；平铺重复规律可控；边缘可与相邻材质融合 | 荧光黄绿、大面积斑驳噪声、规则田块边界 |
| 麦田 | 作物行列走向、穗密与边界可读；垄向节奏明确 | 近景密穗旋流、对称残秆条带、单调金棕 |
| 裸岩 | 连续岩石形态与石体分组；石缝深度受控 | 干裂泥板/石板裂纹马赛克、满屏散石铺装 |
| 青绿作物 | 连续色彩与植被分布；作物身份明确 | 方格地块、路网战棋地图、褪成灰绿噪声表面 |
| 森林 | 林团轮廓与疏密层次；与草地过渡自然 | 单体英雄树外露枝干、树冠透白孔洞 |

## 5. 门禁与边界

- **许可独立复核**：任何贴图、模型、LoRA 在真人/法务复核许可前，不得进入正式生产；开源源码或模型标签不等于素材可商用。
- **美术验收独立**：路线确定不自动批准现有贴图或模型；候选稿 → 真人视觉评审 → 技术检查 → 批准入库，流程见 `docs/asset-management/review-version-release-v1.md`。
- **引擎实测**：平铺重复、四边无缝、mipmap 远观虚化、sRGB/压缩、显存与帧率等须在目标硬件与主游戏渲染结构中验证；harness 观感检查不构成技术审核通过。
- **记录纪律**：生成候选先入 `source/_working`；清单只登记真实存在且已批准资产；哈希取自真实字节；不虚构模型、seed、审核人与验证结论。
- **范围控制**：不提前创建无真实用途的空目录或占位资产；不在本试点内搭建生成平台、构建系统或资产数据库。

## 6. 贴图层结构约定（来自草地试点 R2M 实测，PROPOSED）

草地试点得出的三层尺度分离结论，作为后续地表贴图的参考基线（数值/尺寸在原型实测前保持 OPEN）：

| 层 | 职责 | 平铺策略 |
| ---- | ---- | ---- |
| 低频唯一底图 | 大尺度色温与色斑，消除世界视角同构重复 | 覆盖地图 extent 1:1，**不平铺**，本身不带周期 |
| 中景笔触层 | 可辨识的短笔触与颜料层结构 | 可平铺，周期只作用于中高频，不形成可辨色块 |
| 近景细密层 | 仅在 2×/4× 放大档提供高频颗粒 | 同细节图 1/4 缩放，低振幅，周期短 |

实测教训（R1/R2 失败记录）：
- 低频色斑一旦被平铺，默认视角必然出现同构重复块；必须低频唯一、高频才可平铺。
- 笔触硬度靠确定性频段后处理恢复，不再指望生成模型同时满足「硬边笔触」与「指定草绿色调」——SDXL Base 上引入材料表面名词会被拉回墙面/皮革质地。
- 叠加当前为 harness 的 alpha 调制近似；正式接入须在 Shader 内做 overlay/multiply 并处理 sRGB/线性空间，不能把 alpha 近似结果当作最终渲染结论。
- 探针 L（2026-12-15，FP）：近景层不能直接复用中景细节层加密平铺；首版 512 周期 + 0.25 强度四档提亮约 14、压平对比（sd 6.0→2.9~3.5），未补出高频颗粒。
- **架构教训（探针 L/M/N → O，2026-12-15 复测修正）：** L/M/N 链式多个读取 `SCREEN_TEXTURE` 的全屏 ColorRect 会快照到陈旧后缓冲，近景层采到未叠加中景的模糊底图；其观察到的提亮/压对比是该 harness 架构缺陷，**不能记为近景素材、降采样源或加法叠加方式被否决**。探针 O 改为底图 Sprite2D + 单个合成 Shader（中景 mix 与近景残差同片元完成）后，亮度差 −0.06~−0.16、对比 sd +0.13~+0.63，伪影消除。**正式渲染层应采用单 pass 合成 Shader，避免链式屏读全屏 rect。** 近景源图高频分离/降采样、振幅、周期与缩放档门控仍 OPEN。

## 7. 参考基线：草地 R2M（CANDIDATE，未批准）

R2M 是当前唯一保留的草地地表候选，作为 P4 第一块标准地表的比对基线；它本身仍卡在独立 Shader 组合验证与双审核，不因其作为基线而自动入库。

- 主图：`assets/source/_working/world-map-pilot-v1/豆包大神/R2/grassland-detail-bandpass-2048-sat078.png`（2048²，6.31 MB）、`grassland-base-lowfreq-4096x2304-sat078.png`（4096×2304，3.15 MB）。
- 完整性：2026-12-15 按真实字节重算 SHA-256，与 R2 README §13 记录一致（细节层 `2684ed71…4a1c4`，底图 `45e9ce09…65a97`），文件完好。
- 已有证据：五档缩放截图、四角接缝、中景 3×3 平铺、亮度/对比度/色度统计（见 R2 README §7、§12）。
- 未验证（沿用 R2 README §14.2 门禁）：正式 Shader overlay/multiply 与色彩空间；连续缩放闪烁/跳变；真实显存与帧时间；`.import` 管线与 mipmap 行为；主游戏现有地表渲染结构的接入评估。
- 混合方式探针 A（2026-12-15，CPU 离线合成）：alpha 基线（mid 0.85 / fine 0.40）观感最接近既有 R2M；overlay 抬高对比与鲜绿饱和度、边缘出亮边；multiply 压到近黑深绿，排除。对照图 `validation/r2m-blend-comparison.png`，脚本 `harness/compose_blend_variants.py`。
- 混合方式探针 B（2026-12-15，Godot 4.7.2 GLES3 引擎内 Shader）：mix / overlay / multiply 三模式实际渲染，五档缩放 + 边界截图。引擎视口统计 mix 94.1/41.1、overlay 87.3/41.4、multiply 41.2/23.8；multiply 引擎内同样排除，mix 暂作基线，overlay 待美术裁定。总览 `validation/r2m-shader-engine-comparison.png`，截图 `validation/godot/r2m-shader/`，快照 `harness/godot-harness-r2m-shader/`。
- 探针 C（2026-12-15，导入管线）：直载 vs 默认无损导入 vs 导入+mipmap 三路对照。无损导入与直载逐像素一致（MAE 0）；mip 链仅在 z0.3125 缩小档参与采样（MAE 1.94 / max 24），1.0/4.0 档一致。总览 `validation/r2m-import-pipeline-comparison.png`，截图 `validation/godot/r2m-import/`，快照 `harness/godot-harness-r2m-import/`。
- 接入评估（2026-12-15 只读 `monster` 仓库，未改动）：主游戏 Godot 4.7.2 mono / Forward Plus / C#，当前主场景仅 Node + Control HUD，无 Node2D/Sprite2D/TileMap 地表层；`WorldMap` 为纯拓扑并投影到 HUD 文本；`game-map` 为 4096×2304 extent 的 i16 栅格数据，未绑定贴图。用户口径：暂时停止 Bevy，本试点以 Godot 为目标运行时（主仓库 ADR-0003 原文未改，迁移若重启需重估适配）。
- 探针 D（2026-12-15，Forward Plus / Vulkan 1.3 复测）：同合成在 FP 与 GLES3 间 MAE 0.118–0.127、max 差 1（取整级）；FP 内部无损导入与直载一致、mip 仅缩小档生效，行为与 GLES3 相同。总览 `validation/r2m-fp-backend-comparison.png`，截图 `validation/godot/r2m-fp/`，快照 `harness/godot-harness-r2m-fp/`。
- 探针 I（2026-12-15，Forward Plus）补测压缩模式：lossless 8.53 MB / lossy 0.39 MB / BPTC(BC7) 6.82 MB，三档默认/1×/4× 无严重色块；lossy 轻微抹平笔触，BPTC 略软、局部色彩漂移；移动端 ETC2/ASTC 未测。
- 探针 K（2026-12-15，Forward Plus）色彩空间口径：无光照 2D 直出路径下普通 sampler 与源 PNG 逐像素一致（raw / γ 往返 / 精确 sRGB 往返 MAE 0），引擎未做隐式转换；仅转线性不回 sRGB 会把亮度均值从 90.68 压到 35.34。Godot 着色器无内置转换函数，分段公式须手写。对照 `validation/godot/r2m-colorspace/colorspace-comparison.png`，统计 `colorspace-stats.json`，快照 `harness/godot-harness-r2m-colorspace/`。
- 探针 L（2026-12-15，Forward Plus）三层组合：两图层基线各档正常；首版近景层（复用细节层、512 周期、强度 0.25）洗淡对比、未补高频。对照 `validation/godot/three-layer/three-layer-comparison.png`，统计 `three-layer-stats.json`，快照 `harness/godot-harness-three-layer/`。
- 探针 M/N（2026-12-15，Forward Plus，链式屏读架构）：M 近景源改为细节层 1/4 降采样 512²；N 近景源改为高斯高通残差（σ=6，gain 1.6）加法叠加。两探针在链式架构下均观察到提亮/压对比；N 恒等直通诊断复现同样洗淡，定位为陈旧后缓冲伪影，与近景素材无关。快照 `harness/godot-harness-near-layer/`、`harness/godot-harness-residual-near/`，截图统计 `validation/godot/near-layer/`、`validation/godot/residual-near/`。
- 探针 O（2026-12-15，Forward Plus）单 Shader 三层合成：底图 Sprite2D + 单个合成 rect，中景 mix 与近景残差同片元完成；两图层基线 vs 残差 0.15/0.30 四档缩放，亮度差 −0.06~−0.16、对比 sd +0.13~+0.63、MAE 1.17–2.61/通道，洗淡伪影消除，draw call 稳定 2。对照 `validation/godot/compositor/compositor-comparison.png`，统计 `compositor-stats.json`，快照 `harness/godot-harness-compositor/`。
- 探针 P（2026-12-15，Forward Plus）sampler `source_color` 提示 × HDR 2D 开关：HDR2D 关（主游戏当前默认）时提示无可观察效果、MAE 0；HDR2D 开 + `source_color` 采样转线性未回 sRGB，均值压暗 −55.83、sd 7.18→5.40。对照 `validation/godot/source-color/source-color-comparison.png`，统计 `source-color-stats.json`，快照 `harness/godot-harness-source-color/`。
- 探针 B/C/D/I/K/L/M/N/O/P 仍未覆盖：光照/overlay/HDR 正式组合下的色板校准、导入纹理（非直载）在 source_color 提示下的行为、近景层正确源图/频段/增益/振幅/周期/缩放门控、连续缩放闪烁、真实显存/帧时间/Draw Call、移动端编码、主游戏地图表现层场景内复测。上述仍是 OPEN 门禁，不得据探针 A–P 视为 Shader 验证通过。

## 8. 程序化层输入契约（OPEN，待原型确定）

材质层需要向程序化层提供以下可复用接口（具体数值原型后定版）：
- 单张贴图的周期方向与无缝边界；
- 频段分离（低频底图 / 平铺中高频 / 近景层）的层级清单；
- 色板、饱和度、明度与允许变体范围；
- 同地形的密度/季节/生长阶段变体清单；
- 相邻地形的过渡采样边界（供混合层做边缘衔接）；
- **逐标签 one-hot 通道 mask**（每地形类别一个权重通道，R/G/B/… 编码），不输出单通道索引栅格供过滤混合——索引值 1/2/3 线性插值会在非相邻标签边界产生错误中间值（详见探针 J）。

程序化层不得把单张 AI 生成图当作可平铺地表；地形区域、边界、过渡与分布由规则确定，贴图只承担表面视觉。相邻地形过渡的 mask、边界线、过渡带宽与扰动参数契约，见 [P4-TRANSITION-SPEC.md](P4-TRANSITION-SPEC.md) §5。

#### 探针 G：离线分区原型（2026-12-15，确定性 CPU）

按主游戏既有 raster 口径 512×288（extent 4096×2304）生成分区栅格：固定 seed 20261215，三倍频值噪声，标签 1 草地 / 2 麦田 / 3 裸土占位；占比草地 39.9%、麦田 18.4%、裸土 41.7%。预览 `validation/procedural/partition-prototype-preview.png`；统计 `validation/procedural/partition-prototype-stats.json`；脚本 `harness/partition_prototype.py`。

**结论（AI 初筛）：** 分区斑块有机交错，无规则网格或同心环，「程序化分区 → 标签 mask」接口雏形可行。

**探针 G 仍未覆盖（OPEN）：**
- 阈值、倍频、各类占比与分布规则均为原型初值，须实测与美术修订；标签须对接正式地形类别目录；
- 本栅格未含水域、道路、聚落，也未与主游戏 `WorldMap` 拓扑（四城环 + 商道）对接；
- 本原型只出硬标签栅格，边界过渡带由渲染层按过渡契约处理；
- 裸土标签无已批准材质，占位色不代表地表视觉。

#### 探针 H：mask 驱动多标签渲染（2026-12-15，Forward Plus）

探针 G 的标签 mask 接入独立 Godot FP harness，按标签分支采样草地/麦田贴图、裸土用占位纯色；截图 `validation/godot/partition-render/`，快照 `harness/godot-harness-partition-render/`。三标签区域与 mask 布局一致，「程序化分区 → 标签 mask → 分区贴图渲染」最小闭环原型成立。仍 OPEN：硬标签边界过渡、mask 缩放锯齿、真实地形类别目录与主游戏拓扑对接、裸土材质、色彩空间/压缩/性能测量。

#### 探针 J：one-hot 通道软过渡渲染（2026-12-15，Forward Plus）

探针 H 工程改为读取 G 导出的 one-hot 通道 PNG（R 草地 / G 麦田 / B 裸土），各通道独立线性过滤后归一混合；截图 `validation/godot/partition-soft/`，快照 `harness/godot-harness-partition-soft/`，H/J 对照 `validation/partition-soft-hard-vs-soft.png`。引擎内未出现错误召唤标签，边界较 H 硬切略柔；受当前 512×288 栅格分辨率限制，软过渡带仅约一个 texel。仍 OPEN：过渡带宽/模糊半径/距离场方案、栅格分辨率基准、三方邻接混合观感、真实类别目录与主游戏对接、色彩空间/压缩/性能测量。

#### 探针 Q：单 Shader 闭环（2026-12-15，Forward Plus）

把 J 的 one-hot 通道混合与 O 的近景残差加法合进同一 Shader：单 rect 内完成 mask 归一混合草地/麦田/裸土占位 + 近景残差叠加，不读取 SCREEN_TEXTURE。截图 `validation/godot/merged-compositor/`，快照 `harness/godot-harness-merged-compositor/`。三 pass draw call 均为 1，近景相对地形基线亮度差 −0.03~−0.17、对比 sd ±0.19，分区无错误召唤标签。结论：通道 mask 混合与近景层在单 pass 架构下兼容，「程序化 mask → 多标签贴图 → 近细节叠加」最小闭环成立。仍 OPEN：裸土无真实材质、麦田候选待审、过渡带宽/扰动/中间覆盖层、近景频段与门控、色彩空间/压缩/性能/主游戏对接。

## 9. OPEN / 待实测项

- 程序化地形层的实现位置（Godot 场景/脚本、独立工具或混合方案）与世界单位、网格基准，待原型确定。
- 材质贴图的标准尺寸、无缝化方案（沿用草地试点 offset+inpaint 路线待验证）、色板与密度基准。
- 过渡层实现：alpha 叠加近似之外，正式 Shader 的 overlay/multiply、色彩空间与连续缩放稳定性尚未验证。
- P2/P3 辅助实验是否重启，待主路线样板验证完成后再评估。
