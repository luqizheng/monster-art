# M3 第二批地表：裸岩（CANDIDATE 技术对照）

**状态：** CANDIDATE / PROPOSED。M3 第二批地表第一块材质（L1 地表：**裸岩 / 碎石坡**，scree / 砾石地表；类别回查：本材质不是沙漠/荒漠，「沙地/沙岸」是 Art Bible 地表清单中的独立类别，本仓库尚未开工；见 `P4-TERRAIN-TEXTURE-SPEC.md` 类别表与标准 §6.3.1），走 M1 同型路线：Poly Haven CC0 扫描打底 → 确定性色板校正 → 周期安全降采样 → 程序化低频底图 → detail-on-base 单 Shader。所有参数为 PROPOSED，未通过真人美术/法务审核，不登记 `manifests/assets.yaml`，不进入 approved 或 Release。

## 1. 候选评估（`../harness/m3_rock_eval.py`）

Poly Haven API 检索 `rock|stone|cliff|boulder|gravel` 命中 150+ 纹理，按「地形类、非墙体/铺装、2K 可用」筛出 7 个 CC0 候选，下载 diff 2k 到 `downloads/`，量接缝比值（≈1 以下越连续）、色板与 luma sd（`validation/m3-rock-eval.json`、`validation/m3-rock-candidates-sheet.png`）：

| 候选 | 作者 | H med | S med | V mean / sd | luma sd | 缝比 LR / TB | 初筛 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| **rock_ground_02** | Rob Tuytel | 40.0° | 0.198 | 0.451 / 0.102 | 0.151 | **0.165 / 0.163** | **采用**：3m 碎石+砂土，接缝连续、明暗层次适中；带少量苔/黄斑（可作地衣） |
| rock_ground | Rob Tuytel | 33.0° | 0.164 | 0.447 / 0.115 | 0.158 | 1.345 / 1.221 | 备选：1.5m 碎砾密铺，缝比 >1 需先修 |
| gray_rocks | Dimitrios Savva | 39.1° | 0.147 | 0.473 / 0.072 | 0.097 | 0.605 / 0.786 | 备选：棱角碎石块密铺，读作块石铺面，层次偏平 |
| rocks_ground_01 | Rob Tuytel | 36.0° | 0.185 | 0.530 / 0.133 | 0.153 | 1.851 / 1.388 | 不采用：缝比高，碎石过亮过散 |
| rock_surface | Amal Kumar | 30.0° | 0.264 | 0.434 / 0.034 | 0.048 | 0.799 / 2.088 | 不采用：过平（luma sd 0.048），TB 缝突出 |
| worn_rock_natural_01 | Rob Tuytel, Dimitrios Savva | 35.6° | 0.372 | 0.660 / 0.044 | 0.051 | 1.111 / 0.817 | 不采用：偏黄砂岩、明度高、无层次 |
| dark_rock | Amal Kumar | 30.0° | 0.276 | 0.129 / 0.022 | 0.025 | 0.919 / 0.806 | 不采用：过暗（V 0.13）、无细节 |

- 下载清单（`downloads/`，字节与 SHA-256 实测）：

| 文件 | 字节 | SHA-256 |
| ---- | ---- | ---- |
| `polyhaven-rock_ground_02-diff-2k.jpg` | 3,469,687 | `c8d35e03a2d2b2dfb39d686e44e45b9ceff3bdc5e9ed9e82393997b1d2a48880` |
| `polyhaven-rock_ground-diff-2k.jpg` | 3,133,031 | `258eb28b52706570d721e0b0f5e08ebcc9d4e3829c11abc54a8ca103fd552f06` |
| `polyhaven-gray_rocks-diff-2k.jpg` | 4,036,501 | `01de284f33b6c375386aea11f053df4f64cd4a42cb39e6d14d6adcc22d021ffa` |
| `polyhaven-rocks_ground_01-diff-2k.jpg` | 2,654,230 | `3397689c36be4fda00da2649fd81983fbcd6f5664189086a42ad404d6281bd48` |
| `polyhaven-rock_surface-diff-2k.jpg` | 3,750,802 | `00b52fc626948b0bb4a3ebe4c6513d75d19cc8ff50c3bc92567d66002836877b` |
| `polyhaven-worn_rock_natural_01-diff-2k.jpg` | 3,376,056 | `084e528a8b63684cf6cd9c9c1d44cef32a8f4c9e8404394a4a1a40c70cbf000d` |
| `polyhaven-dark_rock-diff-2k.jpg` | 2,159,653 | `0f01bfec36ec4546e23576a10c52ef073f9eb815826c5fce2a1cdb08cd8188b8` |

- 许可：Poly Haven 站点许可页 CC0（https://polyhaven.com/license），资产页 https://polyhaven.com/a/rock_ground_02 ；为 AI 页面/API 初筛，**待真人/法务复核**。
- 说明：`rocky_terrain*`（90m 航拍岩草地）为世界尺度地形参考，不是地表材质，未下载；`rock_face` / 墙体 / 铺装类不属于 L1 裸岩地表，未纳入。

## 2. 材质准备（`../harness/m3_rock_prep.py`）

- 色板校正目标（**PROPOSED**，无参考图裸岩抽样，仅初值）：H 38.0° / S 0.12（压低到灰岩）/ V mean 0.45 / sd 0.11。
  - 校正前：H 41.05° / S 0.195 / V mean 0.4512 sd 0.1594；
  - 校正后：H 37.5° / S 0.12 / V mean 0.45 sd 0.11。
- 细节层：周期 wrap-pad（每侧 128px）Lanczos 2048→1024 → 缝比 LR 0.76 / TB 0.87 → 固定种子（20261219）抖动 DC 斜坡压到 **LR 0.131 / TB 0.156** → `validation/rock-rock_ground_02-detail-1024-candidate.png`（引擎 tile 2048 世界 px = 离线周期）。
- 低频底图：程序化 2048×1152（seed 20261219；3 倍频 6×4 / 12×7 / 24×14，权重 0.60 / 0.28 / 0.12；HSV H 38±4 / S 0.12±0.02 / V 0.45±0.10）→ `validation/rock-base-lowfreq-2048x1152-candidate.png`；实测 V mean 0.4485 sd 0.0959，RGB mean 114.38 / 109.29 / 100.67。
- 离线 detail-on-base 合成（底图坐标 2048×1152 = 世界 4096×2304，detail 周期 1024 底图 px = 2048 世界 px）→ `validation/m3-rock-composite-preview-2048x1152.png` / `-1024x576.png`：luma mean 0.4321 sd 0.1376、低频 sd 0.0967、RGB mean 115.0 / 109.6 / 100.6。统计见 `validation/m3-rock-prep-stats.json`。

## 3. Godot 引擎内验证（单 Shader detail-on-base）

- 工程 `D:\kudi-godot\map-pilot05-m3-rock-harness`（仓库外临时工程）；代码快照 [../harness/godot-harness-m3-rock/](../harness/godot-harness-m3-rock/)；截图与统计 [../validation/godot/m3-rock/](../validation/godot/m3-rock/)（3 张截图 + `m3-rock-godot-stats.json` + `m3-rock-compare-sheet.png`）。
- 环境：Godot 4.7.2-stable mono / Forward Plus / Vulkan 1.3.289 / RTX 4060 Laptop GPU，窗口 1024×576；世界 4096×2304；单 ColorRect + `m3.gdshader`（`w = VERTEX`；底图 `uv = w/world_size`，细节 `uv = w/tile`，tile 2048；`mean_a` 由脚本从底图实测 luma 0.4307）。

| zoom | 画面 luma mean / sd | 低频 sd（32×18） | mean RGB | draw call | 纹理显存 | 帧时间 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| 0.5 | 0.4243 / 0.1150 | 0.0577 | 0.4425 / 0.4221 / 0.3876 | 1 | 17,793,024 B | 8.07 ms（冷启动） |
| 1.0 | 0.4048 / 0.0961 | 0.0450 | 0.4209 / 0.4029 / 0.3727 | 1 | 17,793,024 B | 6.57 ms |
| 2.0 | 0.4118 / 0.0892 | 0.0403 | 0.4291 / 0.4098 / 0.3772 | 1 | 17,793,024 B | 6.53 ms |

- 引擎 vs 离线一致性：z0.5 对 `m3-rock-composite-preview-2048x1152.png` crop (512,288)–(1536,864)：**MAE 0.031 / corr 1.0000**；z1.0 / z2.0 因离线对照用最近邻放大近似（MAE 6.1 / 6.5，corr 0.96 / 0.94）仅作参考，不作为误差结论。
- 目检：三档缩放无接缝；z0.5 读作灰褐色碎石裸地，有低频明暗起伏；z2.0 石块棱角清晰、1024 细节够用（zoom2 下 1 texel = 1 屏幕 px）；黄绿色苔斑在 z2.0 可见（是否保留待美术）。
- **比例口径（2026-12-16 用户确认）**：游戏 max zoom-in ≈ 参考图 1942×1214 取景，1 世界 px ≈ 1 屏幕 px；harness **zoom 1.0 = max zoom-in 主判定视图**（z0.5 为拉远读远观，z2.0 仅细节检查、非游戏视角）。按此口径本材质在 z1.0：石块颗粒约 10–25 屏幕 px，高频自相关半宽 3/3 px，与参考图岩石/草地抽样（2–3 px）同量级；tile 2048 世界 px 在 max zoom-in 可见宽 1024 世界 px 内不露重复。细则见 `docs/art-direction/world-map-pipeline-standard-v1.0.md` §6.3.1。

## 4. 未完成与 OPEN

- 美术拍板：色板初值（H 38 / S 0.12 / V 0.45 sd 0.11）无参考图依据，需真人定版；苔斑去留；写实扫描碎石与手绘草的风格口径差异；是否将 `rock_ground` / `gray_rocks` 作为第二种裸岩变体继续加工。
- 许可：Poly Haven CC0 需真人/法务复核。
- 技术：未做与草地/裸土的过渡样板（T3 草地↔裸岩 / 裸岩↔裸土 待 `P4-TRANSITION-SPEC.md` 扩项）；未接 one-hot 多标签 mask；未做平铺周期外的世界尺度分布（大块裸岩带由程序化层定）；未接主游戏 `WorldMap` 拓扑。
- 真人双审核前，本目录全部文件保持 CANDIDATE。

## 5. 记录

| 版本 | 日期 | 内容 | 状态 |
| ---- | ---- | ---- | ---- |
| 0.1.0 | 2026-12-16 | 初版：7 个 Poly Haven CC0 裸岩候选评估，选定 rock_ground_02；色板校正 + wrap-pad 降采样 + DC 斜坡（缝 0.13 / 0.16）+ 程序化低频底图 + 离线合成；单 Shader 引擎验证（draw call 1、17.8MB、6.5–8.1ms、z0.5 对离线 MAE 0.031 / corr 1.0000） | CANDIDATE / PROPOSED |
| 0.2.0 | 2026-12-16 | **比例修订（用户要求「小石头地面调整比例」）**：细节层由 1024² @ tile 2048（1 texel = 2 世界 px，碎石屏幕尺寸偏大 2×）改为 **2048² @ tile 2048（1 texel = 1 世界 px）**，直接在同色板校正后的 2048² 源上输出不再降采样。`harness/p1_rock_soil_rebuild.py` 产出 `validation/rock-rock_ground_02-detail-2048-candidate.png`（色板保持 H 38/S 0.12/V 0.45±0.11 口径；像素级 wrap 差原为内部 1.2×，zoom0.5 可见 tile 边 → 先做 128 px 边缘羽化无缝化 + DC 斜坡：wx/ix 1.065、wy/iy 1.093、seamLR 0.116、seamTB 0.050）；M8 引擎复测 `validation/godot/p1-rock-soil/m8-p1b-*`、对比图 `p1b-rock-soil-compare-sheet.png`；底图未动 | CANDIDATE / PROPOSED |
| 0.2.1 | 2026-12-16 | 类别回查（用户询问「石头的土地原本作为沙漠还是石滩」）：本类定位为**裸岩/碎石坡（砾石 scree）**，非沙漠；沙地为独立未开工类别；rock 细节本轮未变（P1d 仅改裸土） | CANDIDATE / PROPOSED |