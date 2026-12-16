# M1-SOURCE-LIB — M1 草地素材库路线（CC0 候选检索 / 离线评估 / 调色对照）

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

## 6. 待办与 OPEN

- 真人美术：确认 surfacecurve 方向是否作为 M1 草地基材；确认调色区间与"长草 vs 短草皮"观感。
- 法务/真人许可复核：CC0 页面核对为 AI 初筛，正式入库前保留来源 URL、作者、许可页证据。
- 技术：去红点、补无缝化 pass、评估 512→1024/2048 上采样或更高分辨率替代源（OGA 有更高分辨率版本待查）、低频底图层（程序化/手绘）、接入探针 Q 单 Shader harness 与缩放分级检查。
- Poly Haven forrest_ground_01 / farm_soil / grass_path_3 可作后续 M3/M4 林地地面、裸土、道路方向参考（暂不展开）。
- 低分辨率的 athile 候选已排除。

## 7. 记录

| 版本 | 日期 | 内容 | 状态 |
| ---- | ---- | ---- | ---- |
| 0.1.0 | 2026-12-16 | 初版：CC0 素材库检索（OGA + Poly Haven）、下载与哈希、离线指标评估、surfacecurve 调色对照与初筛结论 | CANDIDATE / PROPOSED |