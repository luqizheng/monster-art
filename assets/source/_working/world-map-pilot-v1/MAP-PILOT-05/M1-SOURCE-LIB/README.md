# M1-SOURCE-LIB — M1 草地素材库路线（CC0 候选检索 / 离线评估 / 调色对照 / 后处理 / 引擎验证）

**版本：v0.2.0**（2026-12-16）。

**状态：** 全部为 **CANDIDATE 技术对照**，AI 离线初筛，**不构成真人美术/法务审核，不登记 assets manifest，不构成批准**。所有许可结论为 AI 页面核对，最终以真人/法务复核为准。

**归属：** 管线规范 `docs/art-direction/world-map-pipeline-standard-v1.0.md` §5 M1；承接 `M1-GRASS-PALETTE-BASELINE.md` 的结论（R2M 细节层笔触/斑驳不可靠调色解决，冷青底图不可离线救回）。

## 1. 路线决策（用户授权「你来决定」后执行，PROPOSED）

| 路线 | 决策 | 说明 |
| ---- | ---- | ---- |
| 可商用 CC0 素材库打底 | **本轮执行** | 检索 CC0 手绘风 2D 与写实扫描素材，评估色板/接缝，挑出 M1 草地候选基材 |
| 确定性后处理 + 程序化低频层 | **本轮执行** | 对基材做离线色板校正（H/S/V）；低频色斑层后续程序化/手绘补 |
| AI 约束实验（P2 底模 / P3 ControlNet） | 保留 OPEN，并行参考 | 不占本轮主线；许可待复核 |

## 2. 来源与许可核对（AI 页面核对，待法务/真人复核）

| 来源 | 资产页 / 许可页 | 作者 | 页面许可标识 |
| ---- | ---- | ---- | ---- |
| OpenGameArt | https://opengameart.org/content/grass-textureseamless-2d | surfacecurve | CC0 / Public domain |
| OpenGameArt | https://opengameart.org/content/seamless-grass-texture | athile | CC0 / Public domain |
| OpenGameArt | https://opengameart.org/content/seamless-grass-texture-ii | athile | CC0 / Public domain |
| Poly Haven | https://polyhaven.com/a/grass_ground | Charlotte Baglioni | CC0（站点许可页 https://polyhaven.com/license） |
| Poly Haven | https://polyhaven.com/a/forrest_ground_01 | Rob Tuytel | CC0 |
| Poly Haven | https://polyhaven.com/a/farm_soil | Amal Kumar | CC0 |
| Poly Haven | https://polyhaven.com/a/grass_path_3 | Rob Tuytel | CC0 |
| Poly Haven | https://polyhaven.com/a/leafy_grass | Charlotte Baglioni | CC0 |

- 另检索了 ambientCG（CC0），未下载文件；它的 Grass 系列为写实草皮，与 Poly Haven 同类，本评估未纳入。
- 说明：OpenGameArt 资产页正文出现 CC0 / Public domain 标识；Poly Haven 站点许可页明确 CC0。上述为 AI 读取页面所得，**不代替法律意见**。

## 3. 下载清单（`downloads/`，文件字节与哈希为实测）

| 文件 | 来源资产 | 尺寸 | 字节 | SHA-256 |
| ---- | ---- | ---- | ---- | ---- |
| `oga-surfacecurve-tileable_grass.png` | OGA grass-textureseamless-2d / surfacecurve / CC0 | 512² RGBA | 701,360 | `e220ee67cb48670a562420f7da41e106f9f316df6188e15fc7e1974d14ca43d4` |
| `oga-surfacecurve-tileable_grass_01.png` | 同上（另一图） | 512² RGBA | 707,476 | `cd3239431da73c980cf936d70f9d22549f0dea787ab7ba1ae57aebf6029d0074` |
| `oga-athile-grass00.png` | OGA seamless-grass-texture / athile / CC0 | 512² RGBA | 529,031 | `1935de7785b3d8e26cd622e22ff57b099f55e84b52ba0be9ef3841c5046ae4d4` |
| `oga-athile-grass03.png` | OGA seamless-grass-texture-ii / athile / CC0 | 512² RGBA | 721,478 | `c0059bd9cda6f39fc42e038ad7b0b6bdc52b46466d1b4170b7d0f711fd6de014` |
| `polyhaven-grass_ground-diff-2k.jpg` | Poly Haven grass_ground / Charlotte Baglioni / CC0 | 2048² RGB | 3,787,330 | `4272bddc71a7fa659d1deeb13a9df8c42e68a5ac8cde7523187e4a081e028258` |
| `polyhaven-forrest_ground_01-diff-2k.jpg` | Poly Haven forrest_ground_01 / Rob Tuytel / CC0 | 2048² RGB | 3,077,552 | `e4d557ff61a0b42712a58e8a2e91c6010738977d4e172b7af47abd7d406ae735` |
| `polyhaven-farm_soil-diff-2k.jpg` | Poly Haven farm_soil / Amal Kumar / CC0 | 2048² RGB | 2,841,569 | `c86b4e3e86218fb06efb69691a7fe25a61dab82fb0967542b33fbd5cacc5ddc0` |
| `polyhaven-grass_path_3-diff-2k.jpg` | Poly Haven grass_path_3 / Rob Tuytel / CC0 | 2048² RGB | 2,567,895 | `5b2cdd95e744e90981c9a2d0e172d72495aeb9a00bfe0cfcfdd53c244c487b26` |
| `polyhaven-leafy_grass-diff-2k.jpg` | Poly Haven leafy_grass / Charlotte Baglioni / CC0 | 2048² RGB | 4,766,204 | `8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113` |

- `tileable_grass_00` 与 `tileable_grass` 字节完全相同（同 SHA-256），已删重复副本。
- 链接为 Poly Haven API 直接下载（`dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/...`）与 OpenGameArt 站点文件。

## 4. 离线评估（脚本 `harness/m1_eval_source_lib.py`，统计 `source-lib-eval.json`）

指标：
- **HSV**：全图抽样（≤512 缩略）分位与 sd；参考草地 med：H 62.1（sd 18.8）/ S 0.541 / V 0.580（sd 0.121）。
- **接缝**：wrap 边相邻列/行均值绝对差 ÷ 内部相邻列/行均值绝对差（比值 ≈1 无缝，明显 >1 可辨；绝对值以 0–255 计）。
- **低频层次**：16px 块均值明度标准差（越大斑驳越丰富）。

| 候选 | H med（sd） | S med | V med（sd） | 接缝 LR / TB 比值（绝对差/内部） | 低频 luma sd | 判定 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| 参考草地 | 62.1（18.8） | 0.541 | 0.580（0.121） | — | — | 目标 |
| OGA surfacecurve tileable_grass | 81.8（5.8） | 0.462 | 0.329（0.050） | 0.72 / 3.55（TB 0.89/0.25） | 2.30 | **入围**：手绘草簇笔触、平铺基本连续；偏暗偏冷、层次弱，需调色+补低频 |
| OGA surfacecurve _01 | 52.0（7.5） | 0.442 | 0.337（0.056） | 0.68 / 8.95（TB 2.59/0.29） | 3.42 | 排除：TB 接缝明显可辨 |
| OGA athile grass00 | 104.1（9.2） | 0.927 | 0.627（0.078） | 1.03 / 0.60 | 7.10 | 排除：荧光草绿，S 0.93 过艳、H 104 偏青绿 |
| OGA athile grass03 | 103.9（3.6） | 0.956 | 0.616（0.036） | 1.08 / 1.03 | 2.23 | 排除：同上，更平涂 |
| Poly Haven grass_ground | 42.5（7.1） | 0.436 | 0.431（0.042） | 1.01 / 1.16 | 5.20 | 排除作草地：写实枯草混土，偏棕暗 |
| Poly Haven forrest_ground_01 | 46.0（15.4） | 0.355 | 0.569（0.071） | 1.53 / 1.08 | 8.72 | 不作草地：写实林地碎枝落叶；可留作林地地面参考 |
| Poly Haven farm_soil | 29.4（1.0） | 0.551 | 0.345（0.040） | 1.22 / 0.64 | 6.59 | 不作草地：写实翻耕土，平铺有重复斑块；可留作裸土方向参考 |
| Poly Haven grass_path_3 | 41.7（2.4） | 0.339 | 0.439（0.085） | 0.78 / 1.40 | 14.1 | 不作草地：砾石路面；可留作道路方向参考 |
| Poly Haven leafy_grass | 36.6（16.3） | 0.410 | 0.592（0.074） | 1.79 / 0.65 | 9.26 | 排除：写实红绿杂草，色相散 |

平铺目检总览：`sheet-tiled-2x2.png`（6 张入围/相关候选的 2×2 平铺）；原始缩略总览 `sheet-raw-downloads.png`。
**注意**：上表接缝比值为相对值，要结合绝对差读；surfacecurve tileable_grass 的 TB 接缝绝对差 0.89/255（<0.4% 亮度台阶），2×2 目检未见明显切边（`validation/seam-closeup-surfacecurve-TB.png`），但仍建议走无缝化 pass。

## 5. surfacecurve CC0 手绘草 — 离线调色对照

脚本 `harness/m1_source_lib_correct.py`；统计 `validation/grass-surfacecurve-correction-stats.json`。

| 维度 | 参考 med（sd） | 源图 med（sd） | 校正后 med（sd） | 说明 |
| ---- | ---- | ---- | ---- | ---- |
| H | 62.1（18.8） | 81.8（5.8） | 62.4（6.0） | 暖橄榄黄绿，达标 |
| S | 0.541（0.084） | 0.462（0.080） | 0.542（0.093） | 达标 |
| V | 0.580（0.121） | 0.329（0.050） | 0.580（0.100） | 提亮并拉开层次，接近参考 |

产物（`validation/`）：
- `grass-surfacecurve-corrected-candidate.png`（512²，CANDIDATE）
- `grass-surfacecurve-corrected-candidate-2x-upscaled.png`（Lanczos 2×，1024²，仅观感参考）
- `grass-surfacecurve-corrected-tiled-2x2.png`（2×2 平铺）
- `compare-ref-r2m-surfacecurve.png`（参考裁块 / R2M 校正版 / surfacecurve 校正版 并排）

**AI 初筛结论（PROPOSED）：**
- surfacecurve 手绘草是当前最接近参考"明亮黄绿草地质感"的基材：笔触是成簇草叶，不是 R2M 的人字编织纹；校正后色板落入参考区间，2×2 平铺连续。
- 遗留问题：① 原图 512² 偏小，2× 放大后会软；② 少量粉红/暗红小点被饱和度放大，需清理或降饱和处理；③ 偏长草笔触（>短草皮观感），待美术定调；④ 尚未过无缝化 pass、Godot 单 Shader 组合验证（探针 Q 架构）与缩放分级；⑤ 缺低频色斑底图层（仍需程序化/手绘另做）。
- 仍需真人美术评审：是否采用 surfacecurve 作为 M1 草地基材方向。
- §5 遗留的 ②（去红点）、④（无缝化 + Godot 单 Shader 验证）、⑤（低频底图层）已在 §6/§7 以 CANDIDATE 完成；①（512 源分辨率）与 ③（长草观感）仍 OPEN。

## 6. 后处理：去杂点 + 无缝化 + 程序化低频底图 + 离线合成预览

三个确定性脚本（固定 seed，可复现）：

- `harness/m1_surfacecurve_clean.py`（输入 `downloads/oga-surfacecurve-tileable_grass.png`）：
  1. 杂点清理：HSV h<40 或 h>290 且 S>0.25 判红/粉 → 1px 膨胀 → 5px 邻域均值替换，替换 1,942 px（原始红系 273 px = 0.10%）；
  2. 色板校正：H→62.1、S→0.541、V mean 0.585（sd 0.100）；
  3. 无缝化：**在 uint8 调色后图上**按行/列均值差做线性 ramp（顶 −diff/2 → 底 +diff/2），并加固定种子 20261216 的［−0.5, 0.5）抖动量化（diff<1 LSB 会被 8-bit 舍入吞掉，故必须抖动）；
  4. 输出 `validation/grass-surfacecurve-clean-seamless-{512,1024,2048}.png`（CANDIDATE）+ `grass-surfacecurve-clean-seamless-stats.json`。
- 无缝化结果：TB 边均值绝对差 **0.009**（比值 0.017，原 0.891 / 3.55），LR 1.367（比值 0.709）；HSV H 62.264 / S 0.542 / V 0.584（sd 0.100）。
- `harness/m1_grass_lowfreq_base.py`：程序化低频底图 2048×1152（seed 20261216；3 倍频 value noise 6×4 / 12×7 / 24×14，权重 0.60 / 0.28 / 0.12；HSV H 62.1±2.5 / S 0.541±0.03 / V 0.580±0.10）。输出 `validation/grass-base-lowfreq-2048x1152-candidate.png` + `grass-base-lowfreq-stats.json`（V mean 0.5782 sd 0.0994；RGB mean 144.9 / 147.44 / 67.8）。
- `harness/m1_composite_preview.py`：2048×1152 离线合成预览（底图坐标 = 世界 4096×2304 的 0.5×，细节世界周期 2048 px = 底图坐标 1024 px，2×2 平铺），4 种混合：

| 变体 | 公式 | luma sd（离线，0–255 量纲） | 目检 |
| ---- | ---- | ---- | ---- |
| mix085 | base×0.15 + mid×0.85 | 15.08 | 低频斑驳很弱，近探针 O 基线 |
| mix060 | base×0.40 + mid×0.60 | 13.35 | 低频斑驳弱 |
| lummul | base × detail_luma/mean | 27.32 | 斑驳明显，但细节被乘进底色易偏 |
| **detail_on_base** | detail × base_luma/mean（推荐） | 27.30 | 大尺度明暗斑驳最明显，层次最接近参考 |

产物（`validation/`）：`m1-composite-{mix085,mix060,lummul,detail_on_base}.png`、`m1-composite-stats.json`、`m1-composite-compare-sheet.png`（3 变体 + 参考裁块并排）、`m1-composite-{mix085,mix060,detail_on_base}-preview.png`（缩略）。

## 7. Godot 单 Shader 引擎内验证（M1 草地 harness）

- 工程 `D:\kudi-godot\map-pilot05-m1-grass-harness`（仓库外临时工程）；代码快照 [harness/godot-harness-m1-grass/](harness/godot-harness-m1-grass/)；截图与统计 [validation/godot/m1-grass/](validation/godot/m1-grass/)（9 张 + `m1-grass-godot-stats.json` + 对照表 `m1-grass-engine-compare-sheet.png`）。
- 环境：Godot 4.7.2-stable mono / Forward Plus / Vulkan 1.3.289 / RTX 4060 Laptop GPU，窗口 1024×576。
- 结构（沿用探针 O 单 pass 架构）：底图 Sprite2D（`grass-base-lowfreq-2048x1152-candidate.png`，scale 2 → 世界 4096×2304）+ 单个 ColorRect 4096×2304 + `m1.gdshader`（`SCREEN_TEXTURE` 读底图，`detail_tex` = `grass-surfacecurve-clean-seamless-512.png`，`repeat_enable`，`mid_tile` 1024 世界 px → zoom 1 时 2× 上采样）。两个模式：`mode 0` = `mix(back, mid, mid_strength)`；`mode 1` = `mid × luma(back)/base_mean`（`base_mean` 由脚本从底图实测 luma 均值，0–1 量纲 0.5396）。
- 运行计数：**draw call 2**（底图 Sprite + 合成 rect），纹理显存 **18,406,400 B**，稳态帧时间 **6.5–6.8 ms**（mix085 z0.5 首帧 8.067 ms 为冷启动）。

| 变体 | zoom | 画面 luma sd | 低频 luma sd（32×18 块均值） |
| ---- | ---- | ---- | ---- |
| mix085 | 0.5 / 1.0 / 2.0 | 0.077 / 0.058 / 0.059 | 0.014 / 0.018 / 0.025 |
| mix060 | 0.5 / 1.0 / 2.0 | 0.060 / 0.044 / 0.043 | 0.027 / 0.022 / 0.021 |
| **detail-on-base** | 0.5 / 1.0 / 2.0 | 0.114 / 0.085 / 0.079 | 0.066 / 0.051 / 0.042 |

- 目检：三档缩放无接缝；detail-on-base 在引擎内重现离线预览的大尺度明暗斑驳（z0.5 最明显，luma sd 0.114 接近参考草地 V sd 0.121）；mix085 画面偏平。z2.0 细节偏软（512 源在 1024 世界 px 周期 → zoom 2 时 4× 屏幕像素），印证 512² 源分辨率不足。
- 实现坑记录：① `Image.load_from_file` 的 PNG 可能是 RGBA8，`get_data()` 按 3 字节/像素读会错位，须先 `convert(FORMAT_RGB8)`；② 字节值 0–255 须 /255 再与 shader 的 0–1 比较，否则 detail_on_base 输出全黑。
- 追记（2026-12-16，m1b 排查）：本 harness 的 shader 用了 `v_world = VERTEX + vec2(-2048.0, -1152.0)`，把以 0 为中心的坐标当 0..4096 的 uv 用，细节层实际相对离线预览**错位半个 tile**（周期重复，目检未暴露）。视觉与统计结论仍成立（无接缝、明暗斑驳幅度一致），但逐像素对照不成立；修正见 §7b 与 `T1-TRANSITION/README.md` §5。
- 未覆盖（OPEN）：detail-on-base 混合语义尚未定版为正式 shader；光照/overlay/LOD 切换/移动端编码未测；贴图为 CANDIDATE，未通过真人双审核。

## 7b. 细节层上采样复测（512 / 1024 / 2048，2026-12-16）

`harness/m1_surfacecurve_upscale_eval.py` 对 `grass-surfacecurve-clean-seamless-{512,1024,2048}.png` 做接缝/色板复核（`validation/grass-surfacecurve-upscale-stats.json`）：

| 分辨率 | LR 缝绝对差（比值） | TB 缝绝对差（比值） | V mean / sd | 结论 |
| ---- | ---- | ---- | ---- | ---- |
| 512（基线） | 1.367（0.709） | 0.009（0.017） | 0.586 / 0.100 | 无缝基线 |
| 1024 Lanczos | 1.798（1.792） | 0.037（0.1325） | 0.5856 / 0.0932 | **LR 缝比值 1.79 > 1：比内部相邻列差更明显**，上采样把 LR 缝放大 |
| 2048 Lanczos | 1.989（3.785） | 0.060（0.413） | 0.5856 / 0.0932 | LR 缝更突出（3.79×），不推荐照此定版 |

- 引擎内三档对照（`validation/godot/m1b-upscale-transition/`，单 Shader，1024×576，Forward Plus，draw call 1、纹理显存 41,910,272 B、稳态 6.5–6.8 ms）：

| 变体 | zoom 1.0 画面 luma sd / 低频 sd | zoom 2.0 luma sd | 目检 |
| ---- | ---- | ---- | ---- |
| grass512 @tile1024（旧基线） | 0.0856 / 0.0519 | 0.0787 | zoom2 下每 texel 4 屏幕 px，偏软 |
| grass1024 @tile1024 | 0.1003 / 0.0519 | 0.0870 | zoom2 细节明显变实，印刷颗粒更细 |
| **grass1024 @tile2048**（= 离线预览周期） | 0.0945 / 0.0569 | 0.0873 | 与离线合成逐像素一致（corr 0.9995），推荐作为 1024 细节的对照口径 |

- 引擎与离线一致性（坐标修正后）：`grass1024-t2048` z0.5 vs `m1-composite-detail_on_base.png` crop (512,288)–(1536,864)：**MAE 1.20 / corr 0.9995**；z1.0 vs crop (768,432)–(1280,720) ×2：MAE 3.72 / corr 0.9942。
- 结论（PROPOSED）：① 1024 细节层在 zoom2 观感有收益，可用于引擎复测；② 但 Lanczos 1024 的 LR 接缝比值 1.79 偏高，**定版前需先修 LR 缝**（重新做无缝化或改上采样方式），2048 不采用；③ 1024 vs 512 定版待真人美术看 `m1b-upscale-compare-sheet.png`。
- **1024 接缝修正 v2（2026-12-16，用户确认 1024 方向「合适」后执行）**：`harness/m1_surfacecurve_upscale_seamfix.py` 对 512 无缝源先周期 wrap-pad（每侧 64 px）再 Lanczos 2× 放大裁回 1024²，使重采样核在 wrap 边界连续；残差 LR 比值 0.93 再以固定种子抖动 DC 斜坡（同 `m1_surfacecurve_clean.py` 法）压到 **LR 0.271（绝对差 0.272）/ TB 0.0372**，V mean 0.5857 / sd 0.0932。产物 `validation/grass-surfacecurve-clean-seamless-1024-v2.png`、`grass-surfacecurve-upscale-seamfix-stats.json`、对照图 `grass-surfacecurve-upscale-seamfix-compare.png`（旧 1.79 vs 新 0.27，LR 缝 2×2 平铺近景）。
- 引擎重跑（m1b harness 的 `detail_grass_1024` 已换为 v2）：`grass1024@t2048` z0.5 对离线 v2 合成 **MAE 0.032 / corr 1.0000**；画面统计与 v1 基本一致（z1.0 luma sd 0.0946、z2.0 0.0876）；`m1b-upscale-compare-sheet.png` / `m1b-t1-transition-sheet.png` / `m1b-godot-stats.json` 已更新。T1 离线预览仍为 v1 生成，引擎 v2 对其 MAE 0.129 / corr 0.9999（差异仅限缝处斜坡）。
- 代码快照 [../harness/godot-harness-m1b/](../harness/godot-harness-m1b/)；引擎截图与统计 [../validation/godot/m1b-upscale-transition/](../validation/godot/m1b-upscale-transition/)（14 张 + `m1b-godot-stats.json` + `m1b-upscale-compare-sheet.png` + `m1b-t1-transition-sheet.png`）。

## 7c. P1 草地修订（2026-12-16，用户确认「草地看上去比例不对」后执行，CANDIDATE）

诊断（1:1 原生像素，`M8/maxzoom-grass` 与 demo 参考对照）：旧 M1 v2 在 zoom 1.0 下 grad ratio gy/gx **0.468**（竖向笔触主导），笔触 3–4 px 宽 × 12–24 px 长而树冠仅 56 px；LP σ8 sd 0.071（缺成片明暗起伏）；luma 0.569、H 61.8、S 0.545 偏亮偏艳。demo 纯草地实测区间：grad ratio 1.07–1.21、LP σ8 sd 0.10–0.13、luma 0.40–0.53、HP σ1 0.028–0.031、HP σ2 0.043–0.047、H 60–71、S 0.45–0.57；孤立树冠 58–72 px。

处理（`harness/m1_p1_grass_rebuild.py`，seed 20261223，确定性）：
1. **尺度**：同一 512 无缝源三路铺设——2×2 wrap-Lanczos 到 2048（1 源 px = 2 世界 px 细颗粒，权重 0.22）、4×4 直接铺（1 源 px = 1 世界 px 颗粒，0.20）、wrap 平铺到 2048（1 源 px = 4 世界 px 草墩，0.58）；输出细节层 **2048²**（而非旧 1024²），tile 仍 2048 世界 px → zoom 1.0 下 **1 texel = 1 世界/屏幕 px**；
2. **去方向性**：每层与其 90°/180°/270° 旋转 + 水平镜像共 8 份，按周期平滑 softmax 权重（正弦叠加 kx,ky∈[2,5]）混合；各副本仍周期 → 结果仍无缝；
3. **对比**：luma 高斯 σ=4 高通后乘 K_CONTRAST=1.25 回接；**必须 wrap 周期卷积**——初版 `mode="same"` 零填充在纹理边缘产生明亮十字接缝线（已改 `np.pad(mode="wrap")`，wrap 邻差 p95 10.09 < 内部 12.49）；
4. **调色**：H +8（61.8→70）、S→0.465、目标 luma 0.445（引擎合成后实测约 0.52）；float HSV 实现（规避 PIL 8-bit 低饱和误差）；
5. **低频底图重做**：4×2/8×5/16×9/32×18 四倍频权重 0.50/0.28/0.15/0.07，V = 0.545 ± 0.175·n（clip 0.22–0.90），S 0.42±0.03，H 70±2.5，再整图线性缩放到 luma mean 0.445（clip_frac 0）。
- 产物：`validation/grass-p1-detail-2048-candidate.png`（luma 0.445 / sd 0.033 / HP σ1 0.017 / HP σ2 0.027 / LP 0.023 / grad ratio 1.012）、`validation/grass-p1-base-lowfreq-2048x1152-candidate.png`（luma sd 0.149）、`validation/grass-p1-offline-preview-1024x576.png`、`validation/grass-p1-rebuild-stats.json`。
- 引擎验证（`validation/godot/p1-grass/`，两套独立 harness：`map-pilot05-p1-grass-harness` 与 `map-pilot05-p1-m8-harness`，快照 `harness/godot-harness-p1-grass/`、`harness/godot-harness-p1-m8/`）：

| 画面（1024×576，zoom 1.0） | luma mean | luma sd | HP σ1 | HP σ2 | LP σ8 | grad ratio | H | S |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| demo 纯草地 crop0 | 0.529 | 0.103 | 0.0283 | 0.0430 | 0.1027 | 1.200 | 63.5 | 0.568 |
| demo crop1 | 0.449 | 0.136 | 0.0305 | 0.0469 | 0.1126 | 1.142 | 70.5 | 0.513 |
| demo crop2 | 0.397 | 0.145 | 0.0313 | 0.0473 | 0.1287 | 1.177 | 59.6 | 0.452 |
| 旧 M1 v2（engine z1，单草） | 0.569 | 0.095 | 0.0164 | 0.0355 | 0.0712 | **0.468** | 61.8 | 0.545 |
| **P1 新草（engine z1，单草）** | **0.524** | 0.088 | 0.0208 | 0.0330 | 0.0853 | **1.075** | 70.0 | 0.466 |
| P1 新草（engine z0.5） | 0.502 | 0.126 | 0.0239 | 0.0311 | 0.1266 | 1.013 | 70.0 | 0.465 |
| 旧 M8 草地 crop（含树影） | 0.534 | 0.092 | 0.0235 | 0.0435 | 0.0703 | 0.519 | 61.8 | 0.538 |
| **P1 M8 草地 crop** | 0.585 | 0.069 | 0.0282 | 0.0451 | 0.0767 | 1.025 | 70.1 | 0.469 |

- 对齐结论：方向性（0.47→1.08）、亮度（0.569→0.524）、饱和度（0.545→0.466）、色相（61.8→70）已回到 demo 区间；LP σ8 sd 0.085 与 demo 0.10–0.13 仍略低，HP σ1/σ2 略低（画面比 demo 略「均匀细绒」），为 OPEN 的下一轮微调项（可再提 base 幅度或加深细节中频簇感）。
- 目检：`p1-grass-shots-sheet.png`（旧/新 z0.5/1.0/2.0）、`p1-grass-demo-vs-engine.png`（demo / 旧 / 新 1:1 + 2× 局部）、`m8-p1-overview-sheet.png`、`m8-p1-maxzoom-sheet.png`；M8 整图上草地噪点感明显收敛，读作连续草甸；**新底图 4×2 最低频分量在 zoom 0.25 整图仍可见较大块明暗（暗斑）**，是否削弱列入 OPEN。
- 记录：`p1-grass-engine-metrics.json`、`p1-grass-godot-stats.json`（引擎 4.7.2 Forward+ / RTX 4060 Laptop；p1-grass harness 单草 draw call 1、纹理 44,007,424 B、稳态 6.63–6.77 ms；M8 harness 770 节点、纹理 67,706,368 B（旧 54,953,984 B，+12.7 MB 来自 2048² 细节层）、稳态 6.6–6.8 ms）。纹理：detail 2048² 6,288,072 B `sha256 ae1abbce…`、base 2048×1152 633,052 B `sha256 1b0c0c59…`（全值见 stats）。两组 harness 均自包含替换旧 M1 纹理，旧 M8 截图目录 `validation/godot/m8-forest/` 保留为历史证据不覆盖。

## 8. 待办与 OPEN

- 真人美术：确认 surfacecurve 方向是否作为 M1 草地基材；确认调色区间与"长草 vs 短草皮"观感。
- 法务/真人许可复核：CC0 页面核对为 AI 初筛，正式入库前保留来源 URL、作者、许可页证据。
- 技术：512→1024/2048 上采样或更高分辨率替代源（OGA 源页只有 3 张 512² 附件，无更高分辨率）；**1024 Lanczos 版 LR 缝比值 1.79 偏高（见 §7b），定版前须修缝**；detail-on-base 是否作为正式混合基线（原探针 O/Q 用 mix 0.85）；低频底图 2048×1152 分辨率是否采用（4096×2304 另 OPEN）；接入探针 Q 的 mask 多标签混合与缩放分级门禁。
- T1 过渡样板（草地↔裸土）已在 [../T1-TRANSITION/README.md](../T1-TRANSITION/README.md) 完成离线 + 引擎验证（CANDIDATE，参数 PROPOSED）。
- Poly Haven forrest_ground_01 / farm_soil / grass_path_3 可作后续 M3/M4 林地地面、裸土、道路方向参考（暂不展开）。
- 低分辨率的 athile 候选已排除。

## 9. 记录

| 版本 | 日期 | 内容 | 状态 |
| ---- | ---- | ---- | ---- |
| 0.1.0 | 2026-12-16 | 初版：CC0 素材库检索（OGA + Poly Haven）、下载与哈希、离线指标评估、surfacecurve 调色对照与初筛结论 | CANDIDATE / PROPOSED |
| 0.2.0 | 2026-12-16 | 补 §6 后处理（去杂点+无缝化+程序化低频底图+合成预览，推荐 detail_on_base）与 §7 Godot 单 Shader 引擎验证（9 截图、draw call 2、18.4MB、6.5–6.8ms） | CANDIDATE / PROPOSED |
| 0.3.0 | 2026-12-16 | 补 §7b 细节层 512/1024/2048 上采样接缝与引擎三档复测（m1b harness，坐标修正后与离线 corr 0.9995）；追记 §7 半 tile 错位 | CANDIDATE / PROPOSED |
| 0.4.0 | 2026-12-16 | 1024 上采样接缝修正 v2（wrap-pad Lanczos + DC 斜坡：LR 1.79→0.271，TB 0.0372）；m1b 引擎换 v2 重跑（z0.5 对离线 MAE 0.032 / corr 1.0000） | CANDIDATE / PROPOSED |
| 0.5.0 | 2026-12-16 | 新增 §7c P1 草地修订：2048² 细节（三尺度+8 向去方向性，grad ratio 0.47→1.08）+ 新低频底图（V ±0.175）+ 调色回落到 demo 区间（luma 0.524 / H 70 / S 0.466）；wrap 周期对比消接缝；两套 harness 引擎复测（`validation/godot/p1-grass/`） | CANDIDATE / PROPOSED |