# T1 过渡样板：草地 ↔ 裸土（CANDIDATE 技术对照）

**状态：** CANDIDATE / PROPOSED。本目录是 `P4-TRANSITION-SPEC.md` 中 T1（草地 ↔ 裸土）的第一版技术样板：裸土候选材质 + 程序化 mask 原型 + 离线合成 + Godot 单 Shader 引擎内验证。所有参数为 PROPOSED，未通过真人美术/法务审核，不登记 `manifests/assets.yaml`，不进入 approved 或 Release。

## 1. 做了什么

| 步骤 | 脚本（`../harness/`） | 产物（`validation/`） | 状态 |
| ---- | ---- | ---- | ---- |
| 裸土 B 侧材质准备 | `t1_soil_prep.py` | `soil-farm_soil-detail-1024-candidate.png`、`soil-base-lowfreq-2048x1152-candidate.png`、`soil-prep-stats.json` | 已产出，CANDIDATE |
| 程序化过渡 mask | `t1_mask_prototype.py` | `t1-mask-2048x1152.png`（RGB 三通道同值，草=0、土=1）、`t1-mask-stats.json` | 原型，参数 PROPOSED |
| 离线 detail-on-base 两侧合成 + mix | `t1_transition_preview.py` | `t1-transition-preview-2048x1152.png`、`t1-transition-preview-1024x576.png`、`t1-transition-boundary-crop-1024x576.png`、`t1-transition-stats.json` | 已完成 |
| 引擎内单 Shader 复测 | `../harness/godot-harness-m1b/` | `../validation/godot/m1b-upscale-transition/`（含 `m1b-t1-transition-*.png`、`m1b-t1-boundary-*.png`、`m1b-t1-transition-sheet.png`、`m1b-godot-stats.json`） | 已完成，与离线像素级一致 |

## 2. 裸土材质（B 侧）

- 来源：`../M1-SOURCE-LIB/downloads/polyhaven-farm_soil-diff-2k.jpg`（2048²，Poly Haven / Amal Kumar，CC0；许可页为 AI 页面初筛，**待真人/法务复核**）。
- 色板校正（target H 30.0° / S 0.42 / V mean 0.42 / V sd 0.06）：
  - 校正前：H 29.41° / S 0.5517 / V mean 0.3433 / sd 0.0467；
  - 校正后：H 30.0° / S 0.4211 / V mean 0.4201 / sd 0.06。
- 细节层：Lanczos 1024² → `soil-farm_soil-detail-1024-candidate.png`（引擎 tile 周期 2048 世界 px，与草地 detail 同周期）。
- 低频底图：程序化 2048×1152（seed 20261217；3 倍频 6×4 / 12×7 / 24×14，权重 0.60 / 0.28 / 0.12；H 30±3 / S 0.42±0.025 / V 0.42±0.08）；实测 V mean 0.4197 sd 0.0793，RGB mean 107.03 / 84.53 / 62.08。
- 已知问题 / OPEN：① 写实扫描土壤与手绘草的风格口径差异明显（目检可见），是否可接受待真人美术；② 2×2 平铺可见竖向耕作痕；未做无缝化；③ 未做 1024 Lanczos 细节层接缝核验（与草地同法复核留待采用前）。

## 3. 程序化 mask 原型（`t1_mask_prototype.py`）

确定性栅格（seed 20261218），2048×1152 底图坐标（底图 1 px = 世界 2 px，世界 4096×2304）：

- 边界基线 `y_b = 0.56·H` + 1D 噪声（低频 5 控制点 ±70 px + 高频 17 控制点 ±22 px）→ 范围第 557.8–800.5 行；
- 2D fBm 扰动幅度 26 px（实测 sd 25.27）；
- 半带宽 `w = 30·exp(0.35·noise1d)` clip 18–52 px，实测 min 18.0 / mean 32.2 / max 47.9 → **全带宽约 72–192 世界 px**；
- smoothstep 过渡；面积占比：草（m<0.01）0.5353 / 过渡带 0.0489 / 裸土（m>0.99）0.4158。
- 编码：当前原型为**单通道灰度权重**（草地 0 → 裸土 1），仅适用于 T1 两标签定型对照；正式多地形须按 `P4-TRANSITION-SPEC.md` §5.1 改为**逐标签 one-hot 通道**（探针 J 结论）。

## 4. 离线合成结果（`t1_transition_preview.py`）

detail-on-base（Rec.601 luma；detail 周期 1024 底图 px = 2048 世界 px，= 引擎 tile 2048）两侧各自合成后按 mask 线性 mix：

| 区域 | 面积占比 | luma mean | luma sd |
| ---- | ---- | ---- | ---- |
| 草地区域 | 0.5352 | 0.534 | 0.1165 |
| 裸土区域 | 0.4158 | 0.3718 | 0.0914 |
| 过渡带 | 0.049 | — | 0.0999 |

- 目检：上草下土，边界波浪自然，过渡带软（半宽约 20–40 底图 px = 40–80 世界 px），无硬切边/直线切边；两侧表面语汇在过渡带内仍可辨。
- 边界裁块：`t1-transition-boundary-crop-1024x576.png`（crop 原点 [512,313]）。

## 5. Godot 引擎内验证（单 Shader）

- 工程：`D:\kudi-godot\map-pilot05-m1b-harness`（仓库外临时工程）；代码快照 [../harness/godot-harness-m1b/](../harness/godot-harness-m1b/)；截图与统计 [../validation/godot/m1b-upscale-transition/](../validation/godot/m1b-upscale-transition/)。
- 环境：Godot 4.7.2-stable mono / Forward Plus / Vulkan 1.3.289 / RTX 4060 Laptop GPU，窗口 1024×576；世界 4096×2304。
- Shader：`m1b.gdshader` 单 ColorRect 单 pass：`w = VERTEX`（0..4096 / 0..2304），底图/mask `uv = w/world_size`，细节 `uv = w/tile`；草地与裸土各自 detail-on-base，再 `mix(grass, soil, mask.r)`。
- 运行计数：**draw call 1**，纹理显存 **41,910,272 B**（含 6 张常驻纹理），稳态帧时间 **6.7–6.8 ms**（30 帧均值）。
- 引擎 vs 离线一致性（坐标修正后）：

| 引擎截图 | 对照离线 | MAE | 相关系数 |
| ---- | ---- | ---- | ---- |
| `m1b-t1-transition-z0.5000.png` | `t1-transition-preview-2048x1152.png` crop (512,288)–(1536,864) | 0.03 | 1.0000 |
| `m1b-t1-transition-z1.0000.png` | 同上 crop (768,432)–(1280,720) ×2 最近邻上采样 | 2.93 | 0.9957 |
| `m1b-grass1024-t2048-z0.5000.png` | `m1-composite-detail_on_base.png` crop (512,288)–(1536,864) | 1.20 | 0.9995 |

- 画面统计（引擎）：t1-transition z0.5 画面 luma sd 0.1245 / 低频 sd 0.1021；z1.0 0.1365 / 0.1207；z2.0 0.1334 / 0.1173。边界特写 z1.0 上缘 124.2 / 下缘 91.0（草在上、土在下，方向与离线一致）。
- **坐标坑（已修正并写入 shader 注释）**：`canvas_item` 的 `VERTEX` 是 ColorRect 局部坐标 0..size；`VERTEX + vec2(-2048,-1152)` 得到的是以 0 为中心的 −2048..2048，不能直接当 0..4096 的 uv 用——底图/mask 的 uv 会落在 −0.5..0.5 被 `repeat_disable` 钳到边缘（表现像「mask 采样恒 0」），细节层整体错位半个 tile。修正前 m1 harness 与本轮前几版截图同样带此错位（m1 harness 的 detail 层相对离线错位半块，视觉未察觉）；修正后引擎与离线像素级一致。此前记录的「mask_tex 须 repeat_enable」结论作废，`mask_tex` 已恢复 `filter_linear, repeat_disable`。

## 6. 验收对照（`P4-TRANSITION-SPEC.md` §6，AI 初筛）

| 要点 | 结果 | 说明 |
| ---- | ---- | ---- |
| 1 无硬拼接缝 | 通过（目检） | smoothstep mask，无直线切边/色块台阶 |
| 2 两侧身份保留 | 通过（目检） | 草地手绘笔触与土壤颗粒在过渡带内可辨；但风格口径差异见 §2 |
| 3 过渡自然 | 部分 | 边界走向波浪自然，无网格/同心环；带宽 72–192 世界 px 是否合语境待美术 |
| 4 缩放稳定 | 已看 z0.5/1.0/2.0 | 无接缝/跳变；z2.0 下 1024 土壤细节略软（1 texel = 2 屏幕 px） |
| 5 平铺可复用 | 不适用 | T1 为整幅分区 mask，不是平铺过渡条带 |
| 6 色阶连续 | 通过（数值） | 过渡带 luma sd 0.0999 介于草 0.1165 与土 0.0914 之间，无断层 |

## 7. 未完成与 OPEN

- 美术拍板：带宽（72–192 世界 px）与扰动幅度；裸露土用 Poly Haven 写实扫描 + 色板校正是否可接受（手绘 vs 写实口径）；detail-on-base 是否定版为正式混合语义。
- 许可：Poly Haven CC0 与 OGA CC0 均为 AI 页面初筛，需真人/法务复核。
- 技术：土壤 detail 1024 接缝核验；土壤 2×2 平铺耕作痕；正式多标签 one-hot mask；与程序化地形分区（探针 G）对接；主游戏 `WorldMap` 拓扑接入。
- 真人双审核前，本目录全部文件保持 CANDIDATE。

## 8. 记录

| 版本 | 日期 | 内容 | 状态 |
| ---- | ---- | ---- | ---- |
| 0.1.0 | 2026-12-16 | 初版：裸土材质（色板校正 + 低频底图）、确定性 mask 原型、离线 detail-on-base 过渡预览、单 Shader 引擎内验证（draw call 1、41.9MB、帧 6.7–6.8ms、与离线 MAE 0.03/corr 1.0000） | CANDIDATE / PROPOSED |
| 0.2.0 | 2026-12-16 | **比例修订（用户要求「黄土地调整比例」）**：裸土细节层由 1024² @ tile 2048（1 texel = 2 世界 px，土块/秸秆屏幕尺寸偏大 2×）改为 **2048² @ tile 2048（1 texel = 1 世界 px）**，直接在同色板校正后的 2048² 源上输出（H 30/S 0.42/V 0.42±0.06 口径不变），`harness/p1_rock_soil_rebuild.py` 产出 `validation/soil-farm_soil-detail-2048-candidate.png`（wrap 差 wx/ix 0.989、wy/iy 1.004，无需边缘羽化）；色相/亮度/底图本轮未动（「黄土地」若需更黄土色相，列 OPEN 待确认）；M8 引擎复测 `validation/godot/p1-rock-soil/m8-p1b-*`、对比图 `p1b-rock-soil-compare-sheet.png` | CANDIDATE / PROPOSED |
| 0.2.1 | 2026-12-16 | **P1d 尺度再减半（用户反馈「黄土地还是太大」）**：裸土细节改 **1024-v2 @ tile 1024 世界 px**（wrap-pad Lanczos 2048→1024，1 texel = 1 世界 px；土块/秸秆世界尺度较 P1b 2048@2048 再减半），产出 `validation/soil-farm_soil-detail-1024-v2-candidate.png`（1,846,642 B，sha256 `ac95787d…b6b`；缝比 wx/ix 0.963、wy/iy 1.004）；Shader 拆出 per-terrain tile（草/岩 2048、土 1024）；p1d harness 复测 `validation/godot/p1d-soil/m8-p1d-*`、对比图 `p1d-soil-compare-sheet.png`；纹理显存 80.3 MB、稳态 6.47–6.70 ms；色板/底图未动，写实秸秆与深棕色相仍列 OPEN | CANDIDATE / PROPOSED |
| 0.2.2 | 2026-12-16 | **P1e 再减半对齐草地细颗粒口径**：裸土细节改 **512-v3 @ tile 512 世界 px**（wrap-pad Lanczos 2048→512，1 texel = 1 世界 px；土块/秸秆世界尺度较 P1d 再减半，目检土块 20–40→10–20→5–10 px 级），产出 `validation/soil-farm_soil-detail-512-v3-candidate.png`（470,636 B，sha256 `06b31f1d…f0de`；缝比 wx/ix 0.993、wy/iy 0.926、seamLR 0.439）；`tile_soil=512`；p1e harness 复测 `validation/godot/p1e-soil/m8-p1e-*`、对比图 `p1e-soil-compare-sheet.png`；纹理显存 77.1 MB、稳态 6.60–6.70 ms；色板/底图未动；秸秆残留与深棕色相仍列 OPEN；512 周期在 zoom 0.5 可见 4 个平铺周期，目检未见明显重复。**用户已确认本版尺度作为视觉基线（CONFIRMED 限于比例观感）；素材仍为 CANDIDATE，未过正式美术/法务门禁，不登记 manifest** | CANDIDATE / PROPOSED（比例观感 CONFIRMED） |