# M8 程序化森林 / 岩石分布层 + L3 第二轮精灵（CANDIDATE）

**状态：** CANDIDATE / PROPOSED。两个动作：① 把 L3 精灵模板从 4 个扩到 10 个（新增针叶 A/B、阔叶 C/D、灌木 E、岩石堆 F）；② 用 M7 的 one-hot 地形 mask + 确定性 fBm 密度场输出整张世界（4096×2304）的精灵布局 JSON，替代 M4 的手工占位放置，在 Godot 里整图渲染验证。AI 生成素材、分布规则、色板均为候选；不登记 manifest，未通过真人美术/法务审核。

## 1. 精灵模板池（10 个）

| ID | 角色 | 生成源（`../M4-SPRITES/downloads/`） | 树冠 px | 画布 px | 送入引擎的变体 |
| ---- | ---- | ---- | ---- | ---- | ---- |
| `l3-tree-broadleaf-a` | 阔叶 A（浅色带小白花） | `gen-tree-broadleaf-a.png` | 56 | 61 | warm |
| `l3-tree-broadleaf-b` | 阔叶 B（深绿交错） | `gen-tree-broadleaf-b.png` | 56 | 61 | warm |
| `l3-tree-broadleaf-c` | 阔叶 C（橄榄黄绿圆润叶团） | `gen-tree-broadleaf-c.png` | 62 | 67 | warm |
| `l3-tree-broadleaf-d` | 阔叶 D（深橄榄宽冠，边缘缺口） | `gen-tree-broadleaf-d.png` | 60 | 65 | warm + gamma 0.84 |
| `l3-tree-conifer-a` | 针叶 A（松/杉，深翠绿放射星形） | `gen-tree-conifer-a.png` | 56 | 61 | warm + gamma 0.84 |
| `l3-tree-conifer-b` | 针叶 B（云杉，偏黄绿针叶束） | `gen-tree-conifer-b.png` | 52 | 57 | warm + gamma 0.84 |
| `l3-forest-cluster-c` | 林团 C（3–4 树冠叠压小树丛） | `gen-forest-cluster-c.png` | 132 | 143 | warm |
| `l3-bush-cluster-d` | 灌木 D（带橙黄果点） | `gen-bush-cluster-d.png` | 34 | 37 | warm |
| `l3-bush-cluster-e` | 灌木 E（低矮橄榄绿叶团，无花无果） | `gen-bush-cluster-e.png` | 30 | 33 | warm + gamma 0.84 |
| `l3-rock-pile-f` | 岩石堆 F（暖灰褐磐石小堆，带苔斑） | `gen-rock-pile-f.png` | 46 | 50 | raw（未做暖色校正，保持岩石本色） |

生成提示词（PROPOSED，未登记 `manifests/prompts.yaml`）：

- 针叶 A：正俯视（top-down）单棵针叶树（松/杉）树冠精灵，奇幻策略游戏地图美术，手绘厚涂，深翠绿色放射状星形树冠，尖头针叶束从中心向外辐射，外轮廓呈锯齿星形，不露树干，透明背景，孤立主体居中，不烘焙地面投影
- 针叶 B：正俯视（top-down）单棵针叶树（云杉）树冠精灵，奇幻策略游戏地图美术，手绘厚涂，略偏黄绿的深绿针叶，层叠的放射状尖叶束，星形锯齿轮廓，不露树干，透明背景，孤立主体居中，不烘焙地面投影
- 阔叶 C：正俯视（top-down）单棵阔叶树冠精灵，奇幻策略游戏地图美术，手绘厚涂，橄榄绿叶团偏黄绿、圆润饱满，细碎叶箔层次丰富，外轮廓自然不规则，不露树干，透明背景，孤立主体居中，不烘焙地面投影
- 阔叶 D：正俯视（top-down）单棵阔叶树冠精灵，奇幻策略游戏地图美术，手绘厚涂，深橄榄绿与暗绿交错、冠幅宽大、边缘有缺口和透光，外轮廓自然不规则，不露树干，透明背景，孤立主体居中，不烘焙地面投影
- 灌木 E：正俯视（top-down）单丛低矮灌木精灵，奇幻策略游戏地图美术，手绘厚涂，橄榄绿和深绿小叶团簇、轮廓松散不规则，无花朵无果实，透明背景，孤立主体居中，不烘焙地面投影
- 岩石堆 F：正俯视（top-down）孤立岩石堆精灵，奇幻策略游戏地图美术，手绘厚涂，暖灰褐两三块圆钝磐石聚成一小堆，边缘有暗部，略带青苔斑，外轮廓自然不规则，透明背景，孤立主体居中，不烘焙地面投影

源文件均 RGBA 真透明底。源 SHA-256 与逐模板 HSV 统计见 `../M4-SPRITES/validation/m4-sprite-prep-stats.json`。

**暗色模板提亮**：`V_mean < 0.34` 的模板（针叶 A/B、阔叶 D、灌木 E）在暖色校正 [1.10, 1.03, 0.86] 之后，再对 RGB 做 gamma 0.84 提亮暗部（记录在 stats 的 `dark_lift_gamma`）。原因见 §4。

## 2. 分布层（`../harness/m8_forest_layout.py`，seed 20261222，确定性）

- 工作网格 512×288（1 cell = 8 世界 px）；mask 取 `../M7-STITCH/validation/stitch-onehot-2048x1152.png`，box 降到 512×288 后按通道归一：`grass_w = R/(R+G+B)`、`rock_w = B/(R+G+B)`；
- 森林密度场 `D = fBm(8×5:0.45, 16×9:0.30, 32×18:0.15, 64×36:0.10)`，1–99 分位归一；草地内部（`grass_w>0.85`）取分位阈值：`t_fringe = q55 = 0.5626`、`t_core = q75 = 0.6958`；
- 生物群系场 `conifer_score = 0.55·fBm(6×4) + 0.45·(1−v_norm)`（偏北针叶），`> 0.58` 取针叶（A/B 55:45），否则阔叶（A/B/C/D 26/26/26/22%）；
- 采样：整图均匀候选池 60,000 点，按权重 `w^1.5` 抽取 + 最小间距抽稀（空间哈希，48 px 格）：
  - 林团 C：`D > t_core`，权重随超出量 `dn_core^1.5`，目标 52，间距 66；实得 52；
  - 树：`D ≥ t_fringe`，权重 `(dn^1.6 + 0.02)`，目标 660，间距 24；实得 546；
  - 灌木：林缘高斯带 `D ≈ t_fringe − 0.035 ± 0.085`（核心带 0.10 底权），目标 165，间距 32；实得 165；
  - 岩石堆：草地紧邻裸岩带 `rock_w∈[0.02,0.50] ∧ grass_w≥0.58 ∧ D≥0.38`，目标 48，间距 42；实得 7（约束过严，见 §5）；
- 输出 `validation/forest-layout.json`（770 条：`id/x/y/scale/rot/flip/tint`，世界坐标中心原点）、`forest-layout-stats.json`、`forest-density-preview.png`（密度底 + 散点）。

| 指标 | 数值 |
| ---- | ---- |
| 节点总数 | 770（林团 52 / 树 546 / 灌木 165 / 岩石堆 7） |
| 树按模板 | 阔叶 A 73 / B 94 / C 94 / D 63；针叶 A 123 / B 99 |
| 针叶占树比 | 0.407 |
| 树 + 林团冠幅面积占世界 | 0.2296（22.96%） |
| 分布约束 | 全部落在 `grass_w > 0.82`；无节点落进裸土/裸岩核心 |

## 3. 引擎验证（`../harness/godot-harness-m8/`；工程 `D:\kudi-godot\map-pilot05-m8-harness`）

- M7 三地形 `stitch.gdshader` 单 rect + 读 `forest-layout.json` 逐节点建 `Sprite2D`（本体 + 引擎侧投影各 1；`z_index = int(y)+1500`；`LINEAR_WITH_MIPMAPS`；modulate 用 JSON tint）；岩石堆用 raw，其余用 warm；
- 截图在 `../validation/godot/m8-forest/`：`m8-map-fit.png`(z0.25)、`m8-out-2x.png`(z0.5)、`m8-maxzoom-grass.png`(z1.0, center -72,21)、`m8-maxzoom-soil-boundary.png`(z1.0, -122,214)、`m8-maxzoom-rock-boundary.png`(z1.0, 1308,-106)；总览 `m8-overview-sheet.png`、`m8-maxzoom-sheet.png`；模板表 `m8-sprites-sheet-10.png`；统计 `m8-forest-godot-stats.json`。

| 截图 | zoom | 可见 draw call | 画面 luma mean / sd |
| ---- | ---- | ---- | ---- |
| `m8-map-fit.png` | 0.25 | 660 | 0.4745 / 0.1316 |
| `m8-out-2x.png` | 0.50 | 174 | 0.4652 / 0.1277 |
| `m8-maxzoom-grass.png` | 1.00 | 61 | 0.4630 / 0.1367 |
| `m8-maxzoom-soil-boundary.png` | 1.00 | 45 | 0.4583 / 0.1291 |
| `m8-maxzoom-rock-boundary.png` | 1.00 | 24 | 0.4680 / 0.1132 |

- 运行计数：纹理显存 54,953,984 B；稳态帧 6.53–6.60 ms（首 shot 8.07 ms 冷启动）；可见 draw call 整图 660 / 拉远 174 / 近景 24–61（视锥内可见精灵×2 + 地形 1，未合批/未图集）。
- 目检：整图 zoom 0.25 已读作「有地形结构的世界地图」——林带成片沿草地密度高分区聚集、自然绕开裸岩/裸土；拉远 2× 与 max zoom-in 下针叶松林 / 阔叶阔叶林 / 林团 / 灌木层次分明。

## 3b. v0.2.1 树冠放大 + P1 草重跑（2026-12-16，CANDIDATE）

- 依据 §6.3.1 v0.2.1：demo 实测孤立树冠 58–72 px，`harness/m4_sprite_prep.py` 的 crown 由 52–132 px 放大到 **阔叶 A/B 64、C 68、D 66；针叶 A 64、B 60；林团 C 144；灌木 D 36、E 32；岩石堆 F 50**（1.10–1.15×）；旧尺寸 `-game-*px*.png` 已从 M4 `validation/` 移除，`m4-sprites-sheet.png` 与 `m4-sprite-prep-stats.json` 同步更新。
- `harness/m8_forest_layout.py` 的 crown 字典与 `m4_sprite_prep.py` 对齐后同 seed 重跑：位置/数量不变（770 节点；林团 52 / 树 546 / 灌木 165 / 岩石 7；针叶占比 0.407），树+林团冠幅覆盖占比 **0.2296 → 0.2861**（`forest-layout-stats.json` 更新）。
- 草地换 P1 新贴图（2048² 细节 1 texel = 1 world px + 新低频底图，见 `../M1-SOURCE-LIB/README.md` §7c），M8 harness 独立拷贝 `D:\kudi-godot\map-pilot05-p1-m8-harness`（快照 `../harness/godot-harness-p1-m8/`），旧 `validation/godot/m8-forest/` 保留为 v0.1 历史证据。
- 新截图与总览在 `../validation/godot/p1-grass/`：`m8-p1-map-fit.png`(z0.25) / `m8-p1-out-2x.png`(z0.5) / `m8-p1-maxzoom-grass.png` / `m8-p1-maxzoom-soil-boundary.png` / `m8-p1-maxzoom-rock-boundary.png`（z1.0，取景同 v0.1）；`m8-p1-overview-sheet.png`、`m8-p1-maxzoom-sheet.png`；`p1-grass-engine-metrics.json`、`p1-grass-godot-stats.json`。
- 计数：placed 770；纹理显存 **67,706,368 B**（旧 54,953,984 B，+12.7 MB = 2048² 细节层）；稳态 6.6–6.8 ms（冷启动 8.07 ms）；可见 draw call 660 / 177 / 68 / 47 / 25（比 v0.1 略升，因树冠放大后视锥内可见精灵变多，未合批/未图集）。
- 目检：草地噪点/「干草堆」感收敛为连续细绒草甸，方向性消除；树冠放大 10–15% 后与 demo 比例更接近，林带更饱满；**zoom 0.25 整图可见新底图最低频（4×2）造成的较大块明暗（暗斑）**，列为 OPEN；密林仍偏疏林、岩石堆仍仅 7 个。

## 3c. v0.2.2 裸岩 / 裸土细节层 2048 比例修订（P1b，2026-12-16，CANDIDATE）

- 用户反馈「小石头的地面也要调整比例，还有黄土地」（裸岩碎石 + 裸土/黄土地）。原 M3 裸岩与 T1 裸土细节层是 1024² @ tile 2048（**1 texel = 2 世界 px**），zoom 1.0 下碎石/土块/秸秆被放大 2×；改为 **2048² @ tile 2048（1 texel = 1 世界 px）**，与 P1 草地同口径（`harness/p1_rock_soil_rebuild.py`；裸岩加 128 px 边缘羽化无缝化，soil 无需）。
- 新 harness `D:\kudi-godot\map-pilot05-p1b-m8-harness`（在 p1-m8-harness 基础上只换 detail_rock / detail_soil；P1 草 + 60–68 px 树冠保持不变；快照 `../harness/godot-harness-p1b-m8/`）；截图 `../validation/godot/p1-rock-soil/m8-p1b-*.png`（5 张）+ `m8-p1b-overview-sheet.png` / `m8-p1b-maxzoom-sheet.png`；对比图 `p1b-rock-soil-compare-sheet.png`（岩/土 旧 vs 新 1:1 + 2× 局部）。
- 计数：placed 770；纹理显存 **92,872,192 B**（P1 草地版 67.7 MB → +25.2 MB，来自 rock/soil 两张 2048² 细节）；稳态 6.53–6.73 ms（冷启动 8.07 ms）；可见 draw call 660 / 177 / 68 / 47 / 25 与 P1 版相同。
- 目检：裸岩碎石由「大块模糊石」变为细碎砾石、与草叶尺度协调；裸土土块/秸秆同样减半，边缘更利落；zoom 0.5 岩区原先可见的 tile 边界已通过羽化无缝化消除。纹理显存累计 92.9 MB，若后续上移动端需评估压缩（OPEN）。

## 3d. v0.2.3 太阳/阴影方向与长度修订（P1c，2026-12-16，CANDIDATE）

- demo 实测（1942×1214 原生）：孤立树环形亮度剖面最暗在 45–75°（屏幕右下），阴影向量 (+0.57, +0.82)；太阳在左上；阴影偏移 ≈ 冠幅 0.5–0.6×；相机 3/4 鸟瞰偏垂直 30–35°。
- 旧 harness 阴影 `Vector2(4, 6) * s` 过短；新 harness `D:\kudi-godot\map-pilot05-p1c-light-harness`（p1b 拷贝，仅改阴影 `Vector2(0.46, 0.63) * half_canvas * s`，64 px 冠 ≈ (16, 22) px；快照 `../harness/godot-harness-p1c-light/`）。
- 截图 `../validation/godot/p1c-light/m8-p1c-*.png` + 对比 `p1c-shadow-compare-sheet.png` + `p1c-light-godot-stats.json`；placed 770、纹理 92,872,192 B、稳态 6.5–6.67 ms、draw call 660/180/72/48/25。
- OPEN：精灵是否按 3/4 鸟瞰重出（南侧树干/南墙）；地形浮雕左上来光；L5 建筑屋顶+南墙。全部 CANDIDATE。

## 3e. v0.2.4 裸土细节尺度再减半（P1d，2026-12-16，CANDIDATE）

- 用户反馈「黄土地还是太大了，要小点」：P1b 后裸土土块/秸秆仍偏大。裸土细节改 **1024-v2 @ tile 1024 世界 px**（wrap-pad Lanczos 2048→1024，1 texel = 1 世界 px；特征世界尺度较 P1b 2048@2048 再减半）；色板 H30/S0.42/V0.42±0.06 与低频底图未动。Shader 由单一 `tile` 拆为 per-terrain：`tile_grass`/`tile_rock`=2048、`tile_soil`=1024。
- 新 harness `D:\kudi-godot\map-pilot05-p1d-soil-harness`（p1c 拷贝，仅换 detail_soil；草/岩/阴影/树冠不变；快照 `../harness/godot-harness-p1d-soil/`）；截图 `../validation/godot/p1d-soil/m8-p1d-*.png`（5 张）+ 总览 `m8-p1d-overview-sheet.png` / `m8-p1d-maxzoom-sheet.png`；对比图 `p1d-soil-compare-sheet.png`（P1b vs P1d 土壤 2× 局部）；统计 `p1d-soil-godot-stats.json`。
- 计数：placed 770；纹理显存 **80,289,280 B**（P1c 92.9 MB → 降 12.6 MB，来自土壤细节 2048²→1024²）；稳态 6.47–6.70 ms（冷启动 8.07 ms）；可见 draw call 660 / 180 / 72 / 48 / 25。
- 目检：土壤土块由 20–40 px 级降到 10–20 px 级，与草叶尺度更协调；out-2x 未见 tile 重复或接缝。残留 OPEN：写实秸秆/枯枝仍可见；土壤偏深棕，是否需更偏黄土色相待美术拍板。

## 3f. v0.2.5 裸土细节再减半（P1e，2026-12-16，CANDIDATE）

- 用户指示「按照草地的比例继续缩小」：裸土细节由 1024-v2 @ tile 1024 再改 **512-v3 @ tile 512 世界 px**（wrap-pad Lanczos 2048→512，1 texel = 1 世界 px；特征世界尺度较 P1d 再减半，目检土块 10–20→5–10 px 级）；色板与低频底图未动。
- 新 harness `D:\kudi-godot\map-pilot05-p1e-soil-harness`（p1d 拷贝，仅换 detail_soil、`tile_soil=512`；草/岩/阴影/树冠不变；快照 `../harness/godot-harness-p1e-soil/`）；截图 `../validation/godot/p1e-soil/m8-p1e-*.png`（5 张）+ 总览 `m8-p1e-overview-sheet.png` / `m8-p1e-maxzoom-sheet.png`；对比图 `p1e-soil-compare-sheet.png`；统计 `p1e-soil-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,143,552 B**（P1d 80.3 MB → −3.1 MB）；稳态 6.60–6.70 ms（冷启动 8.07 ms）；可见 draw call 660 / 180 / 72 / 48 / 25。
- 目检：土壤颗粒进一步细化、与草叶细颗粒口径接近；zoom 0.5 下 512 周期可见约 4 个平铺周期，未见明显重复或接缝。残留 OPEN：少量秸秆/枯枝仍可见；深棕色相待美术拍板；若继续压到 256 周期平铺对称感会进一步上升，需权衡。

## 3g. v0.2.6 P2 3/4 鸟瞰树接入整林复测（2026-12-16，CANDIDATE）

- 承接 §6（M4 P2 视角探针）：用户确认 3q-b/3q-c 冠形+树干观感合适后，把两个 3/4 模板接回现役整片林带。复用 seed 20261222 布局（770 节点，位置/数量/密度分布不变），仅按文件顺序把 324 棵阔叶中的每 3 棵取 1 棵（共 **108 棵**，3q-b 54 / 3q-c 54）替换为新模板；新模板 `rot=0`（树干朝南，禁止随机旋转），保留原 scale/tint/flip/位置。脚本 `../harness/p2_m8_layout_swap.py`，替换统计 `../validation/godot/p2-m8/p2-m8-layout-swap-stats.json`。
- 新 harness `D:\kudi-godot\map-pilot05-p2-m8-harness`（p1e-soil 拷贝，仅加两张 warm 精灵 + 替换布局；草/岩/土/阴影口径不变；快照 `../harness/godot-harness-p2-m8/`）；截图 `../validation/godot/p2-m8/m8-p2-*.png`（5 张）+ 总览 `m8-p2-overview-sheet.png` / `m8-p2-maxzoom-sheet.png`；俯视 vs 3/4 近景对照 `p2-m8-topdown-vs-3q-compare-sheet.png`；统计 `p2-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,262,848 B**（与 P1e 77.1 MB 基本持平，两张新精灵仅 70/74 px）；稳态 6.50–6.67 ms（冷启动 8.07 ms）；可见 draw call 682 / 180 / 73 / 52 / 26（比 P1e 略升，新精灵轮廓后视锥内可见数微增，未合批/未图集）。
- 目检：混排林带整体读感连贯，3/4 树冠与俯视树冠、针叶松林共处没有明显风格断裂；近景树干仅几像素高，max zoom-in 下需放大才显形。残留 OPEN：新模板落地偏移（冠心/树干着地锚点）未在整片布局中校准；针叶/林团/灌木仍是俯视，视角不统一；树干长短粗细、南/北朝向一致性待美术定版；AI 生成无 seed、许可口径待真人/法务复核。

## 3h. v0.2.7 P2 新树落地锚点校准（2026-12-16，CANDIDATE / PROPOSED）

- 问题：3/4 精灵的树干着地点在画布中偏南（contact 距画布中心约 31 px，树冠质心在 contact 北侧约 35 px）；现役 harness 按画布中心锚定，等于把冠心放在布局点上，树干底落在布局点南侧。
- 测量：`../harness/p2_anchor_measure.py` 输出 `../validation/godot/p2-anchor/p2-anchor-measure.json`（contact/冠心/偏移量）。测得接触锚点偏移：3q-b `(+1.7, -31.0)`、3q-c `(-1.5, -31.0)`（x 右 y 下，世界 px @scale 1）。
- 探针 harness `D:\kudi-godot\map-pilot05-p2-anchor-harness`（p2-m8 拷贝，仅给两个 3q 模板加 contact 锚点偏移；俯视模板仍中心锚定；快照 `../harness/godot-harness-p2-anchor/`）；截图 `../validation/godot/p2-anchor/m8-p2a-*.png`；锚点示意 `p2-anchor-convention-sheet.png`（左中心锚定/右着地锚点）、近景对照 `p2-anchor-centered-vs-contact-sheet.png`；统计 `p2-anchor-godot-stats.json`。
- 计数：placed 770；纹理显存 77,262,848 B；稳态 6.53–6.73 ms（冷启动 8.03 ms）；draw call 682 / 181 / 73 / 52 / 26。
- **CONFIRMED（2026-12-16 用户拍板，仅限放置口径）**：3/4 精灵 root = 树干着地 contact 点（标准 3/4 放置），树冠位于锚点北侧；俯视精灵维持中心锚定。偏移量基于 AI 候选轮廓实测。残留 OPEN：contact 锚定下树冠北移 31 px，现有 24 px 最小间距是按中心锚定调的，北侧邻冠重叠需重抽稀或放宽间距；素材定版后偏移量需复测。

## 3i. v0.2.8 第二批 3/4 精灵（针叶/林团/灌木 E）接入全林（2026-12-16，CANDIDATE）

- 承接 §3g/§3h：锚点口径 CONFIRMED 后，补齐其余类别的 3/4 候选。Seedream 透明底新生成 4 张：`l3-tree-conifer-3q-a`（深翠绿松/杉）、`l3-tree-conifer-3q-b`（偏黄绿云杉）、`l3-forest-cluster-3q-c`（多树冠叠压林团）、`l3-bush-3q-e`（低矮橄榄绿灌木，不露干）。后处理 `../harness/p2b_persp_prep.py`（复用 M4 流程，4 张 V_mean<0.34 均加 gamma 0.84 暗部提亮）；统计 `../M4-SPRITES/validation/p2b-tree-persp-prep-stats.json`，对照表 `p2b-tree-persp-compare-sheet.png`。
- 布局（`../harness/p2b_m8_layout_swap.py`，seed 20261222，位置/数量/分布不变）：阔叶仍每 3 棵换 1（108）；针叶 A/B、林团 C、灌木 E **全部替换**为 3q 版本；灌木 D、岩石堆 F 保留俯视。3q 节点共 **464**（阔叶 108 / 针叶 222 / 林团 52 / 灌木E 86），俯视余 266（阔叶 180 / 灌木D 79 / 岩石堆 7）；新模板 rot=0 朝南。替换统计 `../validation/godot/p2b-m8/p2b-m8-layout-swap-stats.json`。
- 锚点偏移（contact 锚定，PROPOSED→CONFIRMED 口径）：针叶A `(0.8,-31.0)`、针叶B `(1.6,-28.5)`、林团 `(-0.5,-58.5)`、灌木E `(1.0,-9.5)`；测量 `p2b-anchor-measure.json`。
- harness `D:\kudi-godot\map-pilot05-p2b-m8-harness`（p2-anchor 拷贝；快照 `../harness/godot-harness-p2b-m8/`）；截图 `../validation/godot/p2b-m8/m8-p2b-*.png` + 总览 `m8-p2b-overview-sheet.png` / `m8-p2b-maxzoom-sheet.png`；俯视 vs 3/4 对照 `p2b-topdown-vs-3q-compare-sheet.png`；统计 `p2b-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,612,544 B**；稳态 6.63–6.73 ms（冷启动 8.07 ms）；可见 draw call 682 / 181 / 72 / 53 / 26。
- 目检：全林视角统一后针叶呈锥形露干、林团多冠叠压、灌木低伏，与 3/4 阔叶共处无明显风格断裂；近景针叶树干几像素高。残留 OPEN：灌木 D（带橙黄果点）、岩石堆 F 仍是俯视，未出 3/4 版本；contact 锚定下树冠北移，24 px 最小间距需重抽稀复核重叠；针叶/林团冠形开放度、树干粗细待美术；AI 素材无 seed、许可口径待真人/法务复核。

## 3j. v0.2.9 第三批 3/4 精灵（灌木 D、岩石堆 F）全林收尾（2026-12-16，CANDIDATE）

- 补齐最后两个俯视类别：`l3-bush-3q-d`（橄榄绿叶团 + 橙黄果点，冠 36，暖色 + gamma 0.84）、`l3-rock-pile-3q-f`（暖灰褐磐石小堆带苔斑，冠 50，raw 不做暖色校正）。后处理 `../harness/p2c_persp_prep.py`；统计 `../M4-SPRITES/validation/p2c-tree-persp-prep-stats.json`，对照表 `p2c-tree-persp-compare-sheet.png`。
- 布局（`../harness/p2c_m8_layout_swap.py`，seed 20261222）：在 P2b 规则上把灌木 D、岩石堆 F 也全替换为 3q；除保留的 180 棵俯视阔叶外，其余 **590 个节点全部为 3/4 模板**。替换统计 `../validation/godot/p2c-m8/p2c-m8-layout-swap-stats.json`。
- 锚点偏移：灌木D `(0.1,-13.5)`、岩石堆F `(-5.7,-21.0)`；测量 `p2c-anchor-measure.json`。
- harness `D:\kudi-godot\map-pilot05-p2c-m8-harness`（p2b 拷贝；快照 `../harness/godot-harness-p2c-m8/`）；截图 `../validation/godot/p2c-m8/m8-p2c-*.png` + 总览 `m8-p2c-overview-sheet.png` / `m8-p2c-maxzoom-sheet.png`；对照 `p2c-topdown-vs-3q-compare-sheet.png`；统计 `p2c-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,631,488 B**；稳态 6.57–6.67 ms（冷启动 8.07 ms）；可见 draw call 682 / 181 / 72 / 53 / 25。
- 目检：岩石堆呈 3/4 磐石块带侧面体积、落在草-岩交界；灌木 D 果点可见；全林视角统一。残留 OPEN：180 棵未替换阔叶仍为俯视（阔叶 1/3 替换是 P2 探针口径，是否全替换待美术）；contact 锚定下间距抽稀待复核；AI 素材无 seed、许可待真人/法务复核。

## 3k. v0.2.10 阔叶全量 3/4 化，全林无俯视残留（2026-12-16，CANDIDATE）

- 承接 §3j：把剩余 180 棵俯视阔叶也全部映射到现有 3q-b / 3q-c 轮询，不再新生成精灵。布局 `../harness/p2d_m8_layout_swap.py`（seed 20261222，位置/数量/分布不变）；替换统计 `../validation/godot/p2d-m8/p2d-m8-layout-swap-stats.json`。
- 全林 **770 节点全部为 3/4 模板**：阔叶 324（3q-b 162 / 3q-c 162）、针叶 222（a123 / b99）、林团 52、灌木E 86、灌木D 79、岩石堆F 7；rot=0 朝南，contact 锚定。
- harness `D:\kudi-godot\map-pilot05-p2d-m8-harness`（p2c 拷贝；快照 `../harness/godot-harness-p2d-m8/`）；截图 `../validation/godot/p2d-m8/m8-p2d-*.png` + 总览 `m8-p2d-overview-sheet.png` / `m8-p2d-maxzoom-sheet.png`；俯视 vs 3/4 对照 `p2d-topdown-vs-3q-compare-sheet.png`；统计 `p2d-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,631,488 B**；稳态 6.50–6.67 ms（冷启动 8.07 ms）；可见 draw call 616 / 168 / 66 / 47 / 24。
- 目检：阔叶南侧露短树干，与针叶/林团/灌木/岩石堆视角一致，草-土-岩三地形上无俯视残留。残留 OPEN：contact 锚定下树冠北移，24 px 最小间距需重抽稀复核邻冠重叠；各模板冠形/树干长短粗细待美术定版；AI 素材无 seed、许可待真人/法务复核。

## 3l. v0.2.11 碎石堆细碎化重做（磐石 → 零碎小碎石，2026-12-16，CANDIDATE）

- 用户反馈：31° 鸟瞰下旧磐石堆有与树差不多大的石头，岩石投影读作贴图。新生成 2 张 3/4 碎石候选：`l3-rock-scree-3q-a`（暖灰褐圆钝小碎石+细砾）、`l3-rock-scree-3q-b`（中性冷灰多角碎石+细砾），均为零碎小块、不出现巨石磐石；raw 口径不做暖色校正。后处理 `../harness/p2e_scree_prep.py`；统计 `../M4-SPRITES/validation/p2e-rock-scree-prep-stats.json`；对照表 `p2e-rock-scree-compare-sheet.png`。
- 选型：接入冷灰 B（与 M3 裸岩/碎石坡地表色调一致）；暖褐 A 保留为未采用候选。布局 `../harness/p2e_m8_layout_swap.py`：在 P2d 全 3/4 布局上把 7 个 `l3-rock-pile-3q-f` 替换为 `l3-rock-scree-3q-b`，其余节点不变；统计 `../validation/godot/p2e-m8/p2e-m8-layout-swap-stats.json`。
- 锚点偏移：碎石B `(2.7,-14.0)`；测量 `p2e-anchor-measure.json`（碎石较扁平，冠心北偏仅 16.3 px，旧磐石为 23.1 px）。
- harness `D:\kudi-godot\map-pilot05-p2e-m8-harness`（p2d 拷贝；快照 `../harness/godot-harness-p2e-m8/`）；截图 `../validation/godot/p2e-m8/m8-p2e-*.png` + 总览 `m8-p2e-overview-sheet.png` / `m8-p2e-maxzoom-sheet.png`；磐石 vs 碎石对照 `p2e-rock-boulder-vs-scree-compare-sheet.png`；统计 `p2e-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,631,488 B**；稳态 6.50–6.70 ms（冷启动 8.07 ms）；可见 draw call 616 / 168 / 66 / 47 / 24。
- 目检：碎石呈小而零碎的灰色砾石堆，不再出现与树差不多大的块石；仍按统一引擎阴影投影。残留 OPEN：扁平碎石的阴影目前沿用乔木尺寸/偏移，偏弱偏小的碎石专属阴影口径待美术定；碎石在近景略近灰色灌丛，形态辨识度待复核；旧磐石版 `l3-rock-pile-3q-f` 保留不删；AI 素材无 seed、许可待真人/法务复核。

## 3m. v0.2.12 矮精灵弱阴影口径（灌木/碎石专属短弱阴影，2026-12-16，CANDIDATE / PROPOSED）

- 承接 §3l：矮精灵沿用乔木大黑影，影子偏大偏实、读作贴图。harness `main.gd` 新增阴影分组参数（`SHADOW` / `SHADOW_GROUP`，参数为探针初值、待美术定版）：乔木/林团沿用 demo 长阴影（偏移系数 0.46/0.63、alpha 0.32、缩放 1.0）；灌木偏移 (0.30,0.42)、alpha 0.22、缩放 0.85；碎石偏移 (0.18,0.25)、alpha 0.14、缩放 0.72。布局/精灵素材不变，仅改投影参数。
- harness `D:\kudi-godot\map-pilot05-p2f-m8-harness`（p2e 拷贝；快照 `../harness/godot-harness-p2f-m8/`）；截图 `../validation/godot/p2f-m8/m8-p2f-*.png` + 总览 `m8-p2f-overview-sheet.png` / `m8-p2f-maxzoom-sheet.png`；阴影对照 `p2f-shadow-grass-compare-sheet.png`（灌木）、`p2f-shadow-rock-compare-sheet.png`（碎石）；统计 `p2f-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,631,488 B**；稳态 6.53–6.73 ms（冷启动 8.07 ms）；可见 draw call 616 / 166 / 66 / 47 / 24。
- 目检：灌木/碎石影子明显缩短变淡、缩小，乔木长阴影保持；矮精灵贴图感减弱。残留 OPEN：三组阴影系数/透明度为初值，需美术在 demo 观感下定版；是否需要阴影纵向压扁、边缘羽化尚未评估；AI 素材许可待真人/法务复核。

## 3n. v0.2.13 阴影方向与树干贴合修正（2026-12-16，CANDIDATE / PROPOSED）

- 用户反馈：阴影方向不对、上下需反转，树干要与阴影贴合。harness 改动：① 阴影 Sprite2D 纵向镜像（`flip_v`）；② 阴影接触点对齐树干 contact 锚点后再沿光向偏移；③ 光向量由竖直下垂改为向右为主、竖向分量较小（对照 demo 孤立树实测：乔木 (0.55,0.28)、灌木 (0.36,0.18)、碎石 (0.22,0.10)）；P2f 的分组弱阴影透明度/缩放保留。布局与精灵素材不变。
- harness `D:\kudi-godot\map-pilot05-p2g-m8-harness`（p2f 拷贝；快照 `../harness/godot-harness-p2g-m8/`）；截图 `../validation/godot/p2g-m8/m8-p2g-*.png` + 总览 `m8-p2g-overview-sheet.png` / `m8-p2g-maxzoom-sheet.png`；对照 `p2g-shadow-grass-compare-sheet.png`、`p2g-shadow-rock-compare-sheet.png`；统计 `p2g-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,631,488 B**；稳态 6.60–6.73 ms（冷启动 8.07 ms）；可见 draw call 616 / 159 / 56 / 43 / 24。
- 目检：影子落到树干右侧、浅向下，接触根部；不再竖直压在树身下。残留 OPEN：光向角度/阴影长度仍为探针初值待美术定版；阴影复用本体轮廓仍读作树形，是否改为柔和暗斑、是否压扁羽化未评估；AI 素材许可待复核。

## 3o. v0.2.14 阴影根部对齐树干根部（接壤贴合）修正（2026-12-16，CANDIDATE / PROPOSED）

- 用户反馈：方向已对，但树木与阴影接壤处不正确；阴影应先向下按树木高度落位，阴影树干要与本体树干紧紧贴近。harness 改动：镜像后影子根部（镜像 contact 点）先对齐本体树干根部 contact 锚点（零偏移紧贴），再沿光向平移出投影；平移长度基准由半画布改为精灵本体高度（contact 到冠顶）；P2g 的 `flip_v`、向右为主光向与分组弱阴影透明度/缩放保留。布局与精灵素材不变。
- harness `D:\kudi-godot\map-pilot05-p2h-m8-harness`（p2g 拷贝；快照 `../harness/godot-harness-p2h-m8/`）；截图 `../validation/godot/p2h-m8/m8-p2h-*.png` + 总览 `m8-p2h-overview-sheet.png` / `m8-p2h-maxzoom-sheet.png`；对照 `p2h-shadow-grass-compare-sheet.png`、`p2h-shadow-rock-compare-sheet.png`；统计 `p2h-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,631,488 B**；稳态 6.57–6.70 ms（冷启动 8.07 ms）；可见 draw call 616 / 174 / 67 / 47 / 24。
- 目检：影子根部紧接树干基部、向右下出投影，接壤处不再有空档。残留 OPEN：光向角度/阴影长度/透明度仍为探针初值待美术定版；阴影复用本体轮廓仍读作树形，是否改为柔和暗斑、是否压扁羽化未评估；AI 素材许可待复核。

## 3p. v0.2.15 影子根部按实测镜像 contact 点对齐（2026-12-16，CANDIDATE / PROPOSED）

- 用户反馈：P2h 影子树干仍偏左偏上、与本体树干脱开，影子树干应紧贴本体树干。离线测量定位根因：镜像后影子树干段位于影子精灵顶部，而 P2h 对齐把镜像 contact 点当成影子精灵中心（用 `−anchor` 对齐），对齐基准取偏。对策：为 8 个现役精灵逐一实测镜像 contact 点在精灵局部坐标（相对画布中心）的偏移（`shadow_root`），登记进 harness `SPRITE_FILES`；定位时用实测 `shadow_root` 替代旧 `−anchor` 估算。P2h 的本体高度平移基准、`flip_v`、向右为主光向与分组弱阴影保留。布局与精灵素材不变。
- harness `D:\kudi-godot\map-pilot05-p2i-m8-harness`（p2h 拷贝；快照 `../harness/godot-harness-p2i-m8/`）；截图 `../validation/godot/p2i-m8/m8-p2i-*.png` + 总览 `m8-p2i-overview-sheet.png` / `m8-p2i-maxzoom-sheet.png`；对照 `p2i-shadow-grass-compare-sheet.png`、`p2i-shadow-rock-compare-sheet.png`；统计 `p2i-m8-godot-stats.json`（含各精灵实测 `shadow_root`）。
- 计数：placed 770；纹理显存 **77,631,488 B**；稳态 6.57–6.63 ms（冷启动 8.07 ms）；可见 draw call 616 / 164 / 59 / 43 / 24。
- 目检：针叶/阔叶影子根部与本体树干基部紧贴、向右下出投影，接壤处脱开问题消除。残留 OPEN：光向角度/阴影长度/透明度仍为探针初值待美术定版；阴影复用本体轮廓仍读作树形，是否改为柔和暗斑、是否压扁羽化未评估；AI 素材许可待复核。

## 3q. v0.2.16 假阴影改为独立软暗斑（2026-12-16，CANDIDATE / PROPOSED）

- 对照 AI 自然投影参考图定位：镜像复用本体轮廓的影子读作「第二棵树」、边缘硬、根部易留缝。对策：阴影不再镜像贴图，改为离线生成的径向羽化椭圆暗斑（`shadow-blob.png`）；暗斑尺寸按冠幅（宽 = 冠幅×1.0、高 = 冠幅×0.68，地面压扁），根部对齐树干 contact 锚点后沿光向平移；透明度乔木 0.42 / 灌木 0.30 / 碎石 0.20。P2i 的布局、精灵素材、向右为主光向保留。
- harness `D:\kudi-godot\map-pilot05-p2j-m8-harness`（p2i 拷贝；快照 `../harness/godot-harness-p2j-m8/`，含 `shadow-blob.png`）；截图 `../validation/godot/p2j-m8/m8-p2j-*.png` + 总览 `m8-p2j-overview-sheet.png` / `m8-p2j-maxzoom-sheet.png`；对照 `p2j-shadow-grass-compare-sheet.png`、`p2j-shadow-rock-compare-sheet.png`；统计 `p2j-m8-godot-stats.json`。
- 计数：placed 770；纹理显存 **77,720,576 B**；稳态 6.50–6.73 ms（冷启动 8.07 ms）；可见 draw call 1541 / 384 / 136 / 100 / 56（暗斑为独立 Sprite，draw call 较镜像版上升，未图集/未合批）。
- 目检：影子不再读作第二棵树，根部贴树干向右下柔和铺开，边缘羽化。残留 OPEN：暗斑形状/压扁程度/透明度/光向长度仍为探针初值待美术定版；暗斑为统一椭圆，未按冠形分形；draw call 量级待移动端预算评估；AI 素材许可待复核。

## 3r. v0.2.17 L4 水系探针：独立水路 mask + 深浅水色 + 岸线软过渡（2026-12-16，CANDIDATE / PROPOSED）

- 目标：在 M7 三地形拼接之上验证水体材质与岸线渲染口径，不创造最终水文事实。水文 mask 由 `../harness/m7_water_mask.py` 离线生成（seed 20261226，底图 2048×1152，世界 4096×2304）：R=水路覆盖强度（软边），G=水深（0 岸线→1 深水），B/A 留空；一条纵向蜿蜒河（半宽 26–40 底图像素，中段宽两头收窄）+ 右上、左下两个椭圆池塘。
- 渲染：stitch shader 新增独立水路路（不复用三通道 one-hot 归一），按 G 在浅水灰绿→深水沉静蓝之间插值，岸线随 R 覆盖强度软混合；仅叠加极弱低频明暗波动，未做波纹/反光（待美术定版）。水色起点取自 demo 1942×1214 抽样（深水 RGB 74,99,108；浅水 95,123,134），为 CANDIDATE 调色起点。
- harness `D:\kudi-godot\map-pilot05-p2k-m8-harness`（p2j 拷贝；快照 `../harness/godot-harness-p2k-m8/`，含 `water-mask-2048x1152.png`）；截图 `../validation/godot/p2k-m8/m8-p2k-*.png` + 总览 `m8-p2k-overview-sheet.png` / `m8-p2k-maxzoom-sheet.png`；水文 mask 本体 `water-mask-2048x1152.png`、离线可视化 `water-mask-preview.png`；统计 `p2k-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）；纹理显存 **87,157,760 B**；稳态 6.53–6.67 ms（冷启动 8.03 ms）；可见 draw call 1541 / 384 / 120 / 15 / 18。
- 目检：河流蜿蜒穿林，两池塘落在裸岩岸线；岸线为软过渡、无硬切边，水面深浅随水深有层次。残留 OPEN：最终水路几何/带宽/位置应由模拟世界或地理数据提供，当前 mask 为占位探针；水面波纹、反光、岸线植被与最终水色待美术定版；水深通道目前由覆盖强度映射 + 低频斑块，未做真实距岸距离场。

## 3s. v0.2.18 L5 路网探针：路径 mask + 土路材质与软边衔接（2026-12-17，CANDIDATE / PROPOSED）

- 目标：在三地形 + 水路之上验证路径 mask 驱动的土路材质与软边衔接；聚落/房屋由独立建筑套件另接，本轮不造建筑。路网 mask 由 `../harness/m7_road_mask.py` 离线生成（seed 20261227，底图 2048×1152，世界 4096×2304）：R=路面覆盖（软边）、G=路面磨损（0 边缘→1 路心）；一条斜向主干 + 东/西两条岔路 + 左中聚落占位环路。
- 渲染：stitch shader 新增独立路网路，叠在水面之上（跨河处为占位桥，本轮不做桥体/渡口）；土路色在边缘→路心之间按磨损插值，边缘随覆盖强度软混合；路面叠低频斑驳，避免纯色路带。土路色起点取自 demo 抽样（暖棕偏黄，混入麦田，仅调色起点）。
- harness `D:\kudi-godot\map-pilot05-p2l-m8-harness`（p2k 拷贝；快照 `../harness/godot-harness-p2l-m8/`，含 `road-mask-2048x1152.png`）；截图 `../validation/godot/p2l-m8/m8-p2l-*.png` + 总览 `m8-p2l-overview-sheet.png` / `m8-p2l-maxzoom-sheet.png`；路网 mask 本体 `road-mask-2048x1152.png`、离线可视化 `road-mask-preview.png`；统计 `p2l-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）；纹理显存 **96,594,944 B**；稳态 6.53–6.77 ms（冷启动 8.07 ms）；可见 draw call 1541 / 384 / 136 / 217 / 24。
- 目检：斜向主干穿林、聚落环路落在草地，土路与草地/裸土衔接软边自然；路面仍偏平、缺辙印与碎石颗粒。残留 OPEN：正式路网须接模拟层路网 mask，不在画面层自行决定聚落兴衰与走向；土路色板/路面纹理/辙印/桥梁渡口待美术定版；聚落房屋由建筑模块套件另接。

## 3t. v0.2.19 L5 农田地块探针：地块 mask + 麦/菜作物材质与垄行（2026-12-17，CANDIDATE / PROPOSED）

- 目标：在三地形 + 水路 + 路网之上验证地块 mask 驱动的农田材质（金麦/绿菜 + 垄行软边）；田埂围栏/房屋由独立建筑套件另接，本轮不造建筑。农田 mask 由 `../harness/m7_field_mask.py` 离线生成（seed 20261228，底图 2048×1152，世界 4096×2304）：R=地块覆盖（软边）、G=作物类型（0 金麦→1 绿菜）；左上纯草地带两个组团共 8 块田。
- 渲染：stitch shader 新增独立农田层，叠在路网之上；作物色在金麦↔绿菜之间按类型插值，叠平行垄行明暗与低频斑驳，边缘随覆盖强度软混合。作物色起点取自 demo 抽样（金麦 H≈38–43、绿菜 H≈80–88，仅调色起点）。
- harness `D:\kudi-godot\map-pilot05-p2m-m8-harness`（p2l 拷贝；快照 `../harness/godot-harness-p2m-m8/`，含 `field-mask-2048x1152.png`）；截图 `../validation/godot/p2m-m8/m8-p2m-*.png` + 总览 `m8-p2m-overview-sheet.png` / `m8-p2m-maxzoom-sheet.png`；农田 mask 本体 `field-mask-2048x1152.png`、离线可视化 `field-mask-preview.png`；统计 `p2m-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）；纹理显存 **106,032,128 B**；稳态 6.53–6.67 ms（冷启动 8.07 ms）；可见 draw call 1541 / 384 / 165 / 98 / 442。
- 目检：方块田块读作麦田/菜地两类，垄行节奏在近景可见，田块与草地软边衔接；树/灌木仍压在田内（既有森林布局未避让农田）。残留 OPEN：正式农田分区须接模拟层/地理数据，不在画面层自行决定作物配比与田块边界；作物色板/垄行方向/田埂围栏/收割季节变体待美术定版；聚落房屋由建筑模块套件另接；森林分布层待正式分区接入后避让农田。

## 3u. v0.2.20 L5 聚落占位探针：环路内低模房屋块验证位置/尺度（2026-12-17，CANDIDATE / PROPOSED）

- 目标：在既有聚落环路占位内放程序化低模房屋占位块，验证聚落位置、房屋间距、房屋与树/路/田的尺度关系；占位块**不是可复用建筑资产**，不进 manifest。真实房屋由建筑模块套件 P0（墙体/门窗/屋顶）另接。
- 做法：`main.gd` 内确定性采样（seed 20261229）椭圆内 14 个占位点；每栋为墙体俯视矩形（暖灰褐）+ 缩进坡屋顶梯形（红褐 60% / 深灰 40%）；平面世界尺寸宽 30–44、深 26–38（demo 房屋量级 30–45 px）。占位中心沿用路网环路占位 `(-820,-460)`，rx 389 / ry 173 世界 px。
- harness `D:\kudi-godot\map-pilot05-p2n-m8-harness`（p2m 拷贝；快照 `../harness/godot-harness-p2n-m8/`）；截图 `../validation/godot/p2n-m8/m8-p2n-*.png` + 总览 `m8-p2n-overview-sheet.png` / `m8-p2n-maxzoom-sheet.png`；统计 `p2n-m8-godot-stats.json`。
- 计数：placed 770（布局沿用 P2j 未变）+ 14 占位块；纹理显存 **106,032,128 B**；稳态 6.53–6.73 ms（冷启动 8.07 ms）；可见 draw call 1569 / 409 / 245 / 595 / 175。
- 目检：占位块落在环路内、尺度与散树/土路同量级；仍被既有森林精灵穿插遮挡（分布层未避让聚落）。残留 OPEN：正式聚落位置/规模/人口须接模拟层，画面层不自行决定兴衰；占位块配色/朝向/平面均为 PROPOSED 临时口径；院落/围栏/公共建筑另接套件；森林分布层待正式分区接入后避让聚落。

## 3v. v0.2.21 L3 分布层避让探针：精灵避开水路/路网/农田/聚落环（p2o，2026-12-17，CANDIDATE / PROPOSED）

- 问题：原 M8 布局（seed 20261222）只按 one-hot 地形 mask 过滤，未避让后增的 L4 水路、L5 路网、农田与聚落环。扫描实测 770 节点中压路 30 / 压田 65 / 落水 31 / 落入聚落环 38（含同节点多类冲突）。
- 做法：`../harness/m8_forest_layout_p2o.py` 在现役部署布局（坐标 + 3q 精灵 id + scale/rot/flip/tint）上做确定性避让后处理。避让口径（PROPOSED 临时探针）：水面/农田覆盖 >0.20 禁入；路网按覆盖 >0.20 禁入，覆盖 0.05–0.20 路肩过渡带再做 14 世界 px 退避半径检查；聚落椭圆环内仅乔木/林团/碎石禁入，灌木保留作庭院绿篱预留。被移除节点本轮**不补发**（数量下降为预期；正式分区接模拟层后由分布层在可行域内重新加权补足）。
- 输出 `validation/forest-layout-p2o.json`（622 节点）+ `forest-layout-p2o-stats.json`；避让后复核：on_road / on_field / on_water / 环内非灌木均为 0，环内剩 2 丛灌木。
- harness `D:\kudi-godot\map-pilot05-p2o-m8-harness`（p2n 拷贝，仅换避让后布局；快照 `../harness/godot-harness-p2o-m8/`，含 `forest-layout.json`）；截图 `../validation/godot/p2o-m8/m8-p2o-*.png` + 总览 `m8-p2o-overview-sheet.png` / `m8-p2o-maxzoom-sheet.png`；统计 `p2o-m8-godot-stats.json`。
- 计数：placed 770 → **622**（乔木/林团 598→478，灌木 165→137，碎石 7 不变）；移除 148（水 31 / 田 65 / 聚落 31 / 路 50）；纹理显存 **106,032,128 B**；稳态 6.63–6.73 ms（冷启动 8.07 ms）；可见 draw call 1273 / 262 / 91 / 343 / 104。
- 目检：聚落环内乔木清出、仅余灌木与占位房屋；田块内无树，树/灌木落在田埂与草地；整图林带仍成片。残留 OPEN：路肩退避半径、田内是否允许零星孤树、聚落庭院树口径待真人美术定版；可行域内是否补足被移节点与森林密度回升幅度，由正式分区接模拟层后决定；本轮未改地形/材质，阴影参数仍挂起。

## 3w. v0.2.22 L3 林带补密探针：避让可行域内按密度加权补抽乔木/灌木（p2p，2026-12-17，CANDIDATE / PROPOSED）

- 背景：p2o 避让后 770→622，林带局部偏疏。`../harness/m8_forest_layout_p2p.py` 在 p2o 避让可行域内（草地基底 grass_w>0.82 + 避开水面/路网路肩/农田/聚落环），按 fBm 密度场加权补抽；最小间距沿用现役（乔木/林团 24、灌木 32 世界 px）；模板复用现役 3q 集合，针叶/阔叶按 M8 conifer_score 分流；碎石不补发（留待裸岩区散石层）。
- 农田软边避让阈值取 0.15（给田埂过渡带留余量），路肩退避沿用 14 世界 px；聚落环内仍仅灌木可入。
- 输出 `validation/forest-layout-p2p.json`（742 节点）+ `forest-layout-p2p-stats.json`；补密后复核：on_road / on_field / on_water / 环内非灌木均为 0。
- harness `D:\kudi-godot\map-pilot05-p2p-m8-harness`（p2o 拷贝，仅换补密后布局；快照 `../harness/godot-harness-p2p-m8/`，含 `forest-layout.json`）；截图 `../validation/godot/p2p-m8/m8-p2p-*.png` + 总览 `m8-p2p-overview-sheet.png` / `m8-p2p-maxzoom-sheet.png`；统计 `p2p-m8-godot-stats.json`。
- 计数：placed 622 → **742**（补乔木/林团 90、灌木 30；碎石 7 不变）；纹理显存 **106,032,128 B**；稳态 6.50–6.70 ms（冷启动 8.07 ms）；可见 draw call 1513 / 368 / 111 / 423 / 118。
- 目检：中部与右侧林带较 p2o 更饱满，聚落环内仍只有灌木与占位房屋、田块内无树。残留 OPEN：补密数量/密度权重为探针初值，待真人美术定版；碎石未补发；可行域内是否补足避让损失、林带饱满度目标由正式分区接模拟层后决定。

## 3x. v0.2.23 岸线过渡植被探针：沿水路边缘放矮丛占位（p2q，2026-12-17，CANDIDATE / PROPOSED）

- 背景：demo 河岸/池塘边长芦苇与丛树，现役岸线是裸草直接接水。`../harness/m8_shore_layout_p2q.py` 在 water mask 贴岸浅边（R 0.05–0.30）及紧邻草地采样矮丛占位；复用现役灌木 3q-d/e 精灵（专用芦苇/香蒲精灵后续接素材流程）。
- 口径：草地权重 grass_w>0.60（允许贴裸土岸坡边缘）；最小间距 18 世界 px；避开深水（R≥0.30 且 3×3 邻域 R≥0.42）、路网路肩、农田、聚落环；与 p2p 既有精灵做间距避让。
- 输出 `validation/forest-layout-p2q.json`（862 节点，岸线 +120）+ `forest-layout-p2q-stats.json`；复核：岸线节点落水深/田/路/聚落环均为 0。
- harness `D:\kudi-godot\map-pilot05-p2q-m8-harness`（p2p 拷贝，仅换岸线布局；快照 `../harness/godot-harness-p2q-m8/`，含 `forest-layout.json`）；截图 `../validation/godot/p2q-m8/m8-p2q-*.png`（含新增 `river-bank` 河岸近景）+ 总览 `m8-p2q-overview-sheet.png` / `m8-p2q-maxzoom-sheet.png`；统计 `p2q-m8-godot-stats.json`。
- 计数：placed 742 → **862**（岸线矮丛 120；乔木/林团/碎石不变）；纹理显存 **106,032,128 B**；稳态 6.57–6.63 ms（冷启动 8.03 ms）；可见 draw call 1753 / 450 / 118 / 522 / 118 / 169。
- 目检：矮丛沿河与池塘边缘成带分布、未压深水；与既有灌木混排，近景读作岸边草灌。残留 OPEN：芦苇/香蒲专用精灵未出，当前为矮丛占位；岸线植被种类/密度/色板/高低层次待真人美术定版；是否在岸坡保留裸土滩地由美术与模拟层决定。

## 3y. v0.2.24 岸线专用精灵对照：新生成芦苇/香蒲候选替换占位灌木（p2r，2026-12-17，CANDIDATE / PROPOSED）

- 背景：为取代 p2q 的矮丛占位，先用文生图（Seedream 5.5，透明底）出两个岸线植物候选，经既有去空边/预乘/暖色校正后处理成游戏尺寸精灵；`../harness/m4_reed_prep.py` 为该批专用后处理脚本。
- 候选模板：`l3-reed-cattail-a`（香蒲，高茎带褐色蒲棒，冠幅 34 世界 px）、`l3-reed-bundle-a`（芦苇丛，细高叶丛带浅褐穗，冠幅 30 世界 px）；母版/游戏尺寸/暖色变体见 `../M4-SPRITES/validation/`，统计 `m4-reed-prep-stats.json`。
- 布局 `../harness/m8_shore_layout_p2r.py`：位置/避让/间距与 p2q 完全一致（同 seed 同采样），仅把 120 个岸线节点精灵改指新模板（香蒲 45% / 芦苇 55%）；其余 742 节点原样保留。输出 `validation/forest-layout-p2r.json` + `forest-layout-p2r-stats.json`；复核岸线落深水/田/路/聚落环均为 0。
- harness `D:\kudi-godot\map-pilot05-p2r-m8-harness`（p2q 拷贝，换 p2r 布局；快照 `../harness/godot-harness-p2r-m8/`）；截图 `../validation/godot/p2r-m8/`；对照图 `p2r-vs-p2q-riverbank.png`（上 p2q 矮丛占位 / 下 p2r 新精灵）；统计 `p2r-m8-godot-stats.json`。
- 计数：placed **862**（岸线 120 替换）；纹理显存 **106,066,432 B**；稳态 6.53–6.60 ms（冷启动 8.07 ms）；可见 draw call 1753 / 450 / 120 / 520 / 118 / 170。
- 目检：新岸线精灵比矮丛更挺、轮廓可与普通灌木区分，贴岸成带；近景在草地与水交界处读作挺括的岸线草灌。残留 OPEN：新精灵为 AI 生成候选，未通过真人美术双审核，商用许可/登记口径待真人/法务复核；种类/密度/色板/高低层次待定版；阴影参数仍挂起。

## 3z. v0.2.25 阴影口径探针：贴地平台型暗斑 × 乘色 + 独立阴影层（p2t，2026-12-17，CANDIDATE / PROPOSED）

- 背景：p2s 离线对照记录（`../validation/godot/p2s-m8/p2s-shadow-review.md`）记了现役（p2r）阴影三处问题——① 暗斑中心 = `anchor + 光向×body_h`，落在树干基部**上方** 11–13 px，读作挂在树旁的污渍；② 线性径向渐隐 + alpha 0.42，深色核心太小、整体偏淡；③ alpha 叠深绿会压掉草纹。对 demo 参考图孤立树实测：草地 luma ≈0.494、阴影核心 ≈0.256（约 −48%），乘色比例 ≈ (0.44, 0.49, 0.55)；阴影自树干基部向右略下摊开。
- 本轮口径（PROPOSED，未定版）：暗斑中心 = 接触点（树干基部，精灵 root 原点）+(0.30, 0.10)×冠幅；宽 1.20×冠幅、高 0.60×冠幅（灌木组强度 0.65 / 高 0.55、碎石组 0.50 / 0.45，芦苇沿用灌木组）；贴图为平台型径向暗斑（`../harness/m8_shadow_blob_plateau.py` 生成 128×128 `shadow-blob-plateau.png`：半径 42% 内满强度、外圈 smoothstep 羽化）；混合改 `render_mode blend_mul` 乘色 tint(0.44, 0.49, 0.55)，草纹保留；阴影改为独立 `Sprite2D` 阴影层（z=1，地形 z=0 之上、全部精灵之下），不再跟随 sprite anchor。
- 未改：布局（`forest-layout.json` 同 p2r，862 节点）、精灵素材、地形与图层。
- harness `D:\kudi-godot\map-pilot05-p2t-m8-harness`（p2r 拷贝，换阴影定位/贴图/混合/层序；快照 `../harness/godot-harness-p2t-m8/`，含 `shadow.gdshader`、`shadow-blob-plateau.png`）；截图 `../validation/godot/p2t-m8/`；对照图 `p2t-shadow-before-after.png`（p2r 旧口径 / p2t 新口径 / demo 参考）；统计 `p2t-m8-godot-stats.json`。
- 计数：placed **862**；纹理显存 **106,066,432 B**；稳态 6.53–6.70 ms（冷启动 8.00 ms）；可见 draw call 1600 / 411 / 107 / 483 / 104 / 155。
- 目检：暗斑自树干基部紧贴起始、向右略下摊开，乘色保留草纹；引擎内暗斑核心 luma ≈0.15–0.17 vs 邻近草地 ≈0.33–0.50，与 demo 同量级。残留 OPEN：参数为探针初值（PROPOSED）待真人美术定版；暗斑为椭圆平台、未用冠形剪影；密林重叠乘色压暗上限未设；芦苇/香蒲沿用灌木组强度未单独定。

## 3aa. v0.2.26 阴影口径探针第二轮：收小平台 + 沿光向尾淡 + 长轴倾斜（p2u，2026-12-17，CANDIDATE / PROPOSED）

- 背景：p2t 落地后按美术评价推进——影子已贴地、乘色保草纹，但①椭圆平台过大导致暗区均匀、像盖了一个暗盖；②方向感偏弱（围着树根而非向右下拖出）；③灌木/碎石小黑点偏重。本轮按评价做小改。
- 本轮改动（在 p2t 基础上，PROPOSED）：①贴图平台半径 0.42→0.24（`../harness/m8_shadow_blob_taper.py` 生成 128×128 `shadow-blob-taper.png`），沿贴图 +x（光向远端）从 u=0.55 起再降最多 40%，形成「根深尾淡」；②椭圆长轴沿光向倾斜 `rotation = atan2(oy, ox)`（≈18.4°）；③强度：树 1.00 不变、灌木 0.65→0.45、碎石 0.50→0.35（芦苇/香蒲沿用灌木组 0.45）。中心偏移、宽 1.20 冠幅、高度（0.60/0.55/0.45 冠幅）、tint(0.44,0.49,0.55)、独立阴影层 z=1 均与 p2t 相同。
- 未改：布局（`forest-layout.json` 同 p2r，862 节点）、精灵素材、地形与图层、`shadow.gdshader`（沿用 p2t 的 `blend_mul` 乘色着色器）。
- harness `D:\kudi-godot\map-pilot05-p2u-m8-harness`（p2t 拷贝；快照 `../harness/godot-harness-p2u-m8/`，含 `shadow.gdshader`、`shadow-blob-taper.png`）；截图 `../validation/godot/p2u-m8/`；对照图 `p2u-vs-p2t-shadow-compare.png`（p2t / p2u / demo 三栏）；统计 `p2u-m8-godot-stats.json`。
- 计数：placed **862**；纹理显存 **106,066,432 B**；稳态 6.53–6.70 ms（冷启动 8.07 ms）；可见 draw call 1600 / 418 / 110 / 489 / 107 / 156。
- 目检：暗斑自树干基部起始、沿右下方向拖出并由深到浅；灌木/碎石的暗点明显减轻；实测 field-upper 同区域暗斑核心 min luma 0.153（p2t 0.150，同深），尾部回升更早（y=460 行 x=755 处 0.23 vs p2t 0.16）。残留 OPEN：仍为椭圆平台（未换树冠剪影）；密林重叠乘色压暗上限未设；阴影层在地形之上，靠水树木的影子会落到水面、未做水面裁影；参数 PROPOSED 待真人美术定版。

## 3ab. v0.2.27 阴影口径探针第三轮：树类换树冠剪影投影 + 水面裁影（p2v，2026-12-17，CANDIDATE / PROPOSED）

- 背景：p2u 的椭圆暗斑形态固定、不够「随冠形」；且阴影层在地形之上，靠水树木的影子会落到水面。本轮按美术评价的「中改」项推进。
- 树类（阔叶 3q-b/c、针叶 3q-a/b、林团 3q-c）改为离线预生成的**树冠剪影投影**贴图：取精灵 alpha 剪影（阈值 0.35），沿光向剪切（x+=0.62h、y+=0.21h，h=离树干基部高度）并竖向压扁 0.72 → 高斯模糊 σ=0.14×冠幅 → smoothstep(0.22,0.95) 平台化 → 沿 +x 尾淡 40%；投影包围盒中心对齐 树干+(0.34,0.10)×冠幅；生成脚本 `../harness/m8_shadow_crown.py`，输出 `textures/shadow-crown-<sid>.png` 5 张 + `shadow-crown-meta.json`（记录贴图尺寸与树干基部像素坐标）。贴图按画布像素 1:1 使用（scale=s），不做旋转/翻转。
- 灌木/碎石/芦苇：沿用 p2u 平台暗斑（`shadow-blob-taper.png`，强度 0.45 / 0.35）。
- `shadow.gdshader` 增**水面裁影**：`varying wp = (MODEL_MATRIX*vec4(VERTEX,0,1)).xy` → `texture(water_mask, (wp−world_origin)/world_size).r` 在 0.10–0.35 软过渡乘掉阴影；路/田/草上仍正常落影。
- 未改：布局（`forest-layout.json` 同 p2r，862 节点）、精灵素材、地形与图层、乘色 tint 与独立阴影层 z=1。
- harness `D:\kudi-godot\map-pilot05-p2v-m8-harness`（p2u 拷贝；快照 `../harness/godot-harness-p2v-m8/`，含 `shadow.gdshader`、`shadow-blob-taper.png`、5 张 `shadow-crown-*.png` 与 meta）；截图 `../validation/godot/p2v-m8/`；对照图 `p2v-vs-p2u-shadow-compare.png`（p2u / p2v / demo 三栏）；统计 `p2v-m8-godot-stats.json`。
- 计数：placed **862**；纹理显存 **106,776,576 B**；稳态 6.67–6.90 ms（冷启动 7.87 ms）；可见 draw call 1600 / 418 / 114 / 491 / 107 / 161。
- 复核：field-upper 最小 luma 0.114（p2u 0.108，同量级）；river-bank 水面像素相对 p2u 无任何变暗>0.02、3902 px 变亮（原溢到水面的阴影被裁掉）。残留 OPEN：树类阴影不做 flip 镜像；密林重叠乘色压暗上限未设；林团剪影为平滑轮廓；参数 PROPOSED 待真人美术定版。

## 3ac. v0.2.28 阴影口径探针第四轮：树类 flip 镜像 + 密林重叠软上限（p2w，2026-12-17，CANDIDATE / PROPOSED）

- 背景：修 p2v 留下的两项 OPEN——① 约一半树/林团精灵 `flip=true`，阴影剪影却只有未翻转一份，翻转树的树冠形态与影子轮廓对不上；② 阴影用 blend_mul 乘色逐层叠加，密林重叠处越叠越黑、无上限。
- **flip 镜像**：树类 5 模板各新增手性镜像贴图 `shadow-crown-<sid>-flip.png`（`../harness/m8_shadow_crown_p2w.py`）：投影前先把精灵 alpha 剪影关于树干基部竖轴镜像（xs → 2·tbx − xs），再走与正常版相同的剪切/压扁（光向仍全局 +x，不随翻转改变）、模糊、平台化、沿 +x 尾淡；正常版与 p2v 贴图逐字节一致（脚本内断言 5/5 相同）。`main.gd` 按 `p["flip"]` 选用镜像版（`shadow-crown-meta.json` 每 sid 增 `flip` 条目）。命中 309/862 个树类精灵（阔叶 3q-b 97、3q-c 100、针叶 3q-a 46、3q-b 41、林团 25）。
- **重叠软上限**：`../harness/m8_shadow_overlap.py` 读布局与贴图 meta，按邻域密度给每个阴影精灵预算衰减系数 `f_i = 1/(1 + D_i/C_CAP)`，`D_i = Σ_{j≠i} strength_j·clamp(1 − d_ij/(R_i+R_j), 0, 1)`，足迹半径 `R = FOOT_R·冠幅·scale`（FOOT_R=0.55）；取 **C_CAP=1.0**，`main.gd` 把 `strength` 乘以 `shadow-overlap-atten.json` 对应项（与 sprites 同序，862 项）。孤立精灵 f=1 不变（372 个 >0.95）；中位 0.877，<0.75 有 311 个、<0.5 有 53 个（密林核心与林团）。
- **离线覆盖度模拟**（树类剪影 alpha 之和，半分辨率 2048×1152）：不衰减时 max 1.984、p99.9 1.796、>1.0 有 8215 px、>1.5 有 1485 px；C_CAP=1.0 时 max **1.000**、p99.9 0.996、>1.0 **0 px**（软上限 = 单株满强度阴影的覆盖量级）。C=0.7 视觉实测村落阴影发虚、0.7/1.3 对照后取 1.0。
- 未改：布局（`forest-layout.json` 同 p2r，862 节点）、精灵、地形、乘色 tint、独立阴影层 z=1、水面裁影、灌木/碎石/芦苇平台暗斑（同样乘衰减系数）。
- harness `D:\kudi-godot\map-pilot05-p2w-m8-harness`（p2v 拷贝 + 5 张 flip 贴图 + `shadow-overlap-atten.json`；快照 `../harness/godot-harness-p2w-m8/`）；截图 `../validation/godot/p2w-m8/`；对照 `p2w-vs-p2v-shadow-compare.png`（p2v / p2w / demo 三栏）、`p2w-overlap-before-after.png`（village-wide、village 2×2）、`p2w-crown-flip-offline.png`（5 模板 normal | flip | 差异×3）；统计 `p2w-m8-godot-stats.json`。
- 计数：placed **862**；纹理显存 **107,494,912 B**（+5 张 flip 贴图约 0.7 MB）；稳态 6.50–6.73 ms（冷启动 8.07 ms）；draw call 1600 / 418 / 114 / 491 / 107 / 161（同 p2v）。
- 复核（p2w vs p2v 同视图逐像素 luma）：village-wide 均值 +0.0024、最亮像素 +0.241、无任何像素变暗>0.03；out-2x 均值 +0.0024、亮度提升>0.03 共 14938 px；village 均值 +0.0008、+0.157（6501 px）；field-upper 仅 1029 px 变化；map-fit 最小 luma 0.064→0.090。正常版贴图与 p2v 字节一致；flip 剪影与正常版 IoU：阔叶 3q-b 0.969 / 3q-c 0.881 / 针叶 3q-a 0.904 / 3q-b 0.928 / 林团 0.982（确有形态差，不是空翻）。残留 OPEN：衰减为离线邻域密度近似（非屏幕空间精确合成）；flip 只覆盖树类 5 模板（灌木/碎石/芦苇为对称暗斑）；林团剪影为平滑轮廓；参数 PROPOSED 待真人美术定版。

## 3ad. v0.2.29 阴影口径探针第五轮：树冠剪影投影加叶簇边缘细节（p2x，2026-12-17，CANDIDATE / PROPOSED）

- 背景：p2w 遗留 OPEN「林团/树冠剪影为平滑轮廓」——p2v/p2w 的剪影投影用 σ=0.14×冠幅 + smoothstep(0.22,0.95)，模糊核比精灵叶簇（约 12–15 px）还大，影子读作光滑蛋形。
- 改动只在软硬两参数：**σ 0.14 → 0.10×冠幅**（阔叶约 6–7 px）、**smoothstep (0.22, 0.95) → (0.24, 0.90)**。几何（剪切 0.62h/0.21h、压扁 0.72、对齐 (0.34,0.10)×冠幅）、尾淡 40%、flip 镜像机制（正常+镜像 5+5 张贴图，`main.gd` 按 `p["flip"]` 选图）、tint、z=1、水面裁影、灌木/碎石/芦苇平台暗斑全部不变。
- 生成脚本 `../harness/m8_shadow_crown_p2x.py`（默认值即定稿参数，末尾把参数写到 `textures/shadow-crown-params-p2x.json`）；贴图尺寸随 σ 变化：阔叶 3q-b 113×74、3q-c 116×77、针叶 3q-a 85×65、3q-b 79×61、林团 250×151（各 +1 张 flip，宽 +0~3 px）。
- **σ 阶梯**（`validation/godot/p2x-m8/p2x-sigma-ladder-offline.png` + 引擎三档对照 village / village-wide 裁剪）：σ .06 / ss .35-.75 边缘发硬像剪纸、压过 demo 的柔和落影；σ .085 / ss .30-.86 尚可略脆；**σ .10 / ss .24-.90 保软边且叶簇凹口可见，取此值**（demo 孤立树落影本身是软圆斑、不是清晰剪影，所以不走更锐的方向）。
- **重叠软上限沿用 p2w 的 `shadow-overlap-atten.json`**（C_CAP=1.0、FOOT_R=0.55、862 项，未重算）。新贴图下离线覆盖（树类剪影 alpha 之和，2048×1152）：衰减后 max 1.040、p99.9 1.000、>1.0 仅 28 px、>1.5 为 0；不衰减 max 2.000、>1.0 有 7406 px。
- harness `D:\kudi-godot\map-pilot05-p2x-m8-harness`（p2w 拷贝，重生成 10 张剪影贴图 + meta + params；`main.gd` 只改 ROOT 与截图前缀；快照 `../harness/godot-harness-p2x-m8/`）；截图 `../validation/godot/p2x-m8/`；对照 `p2x-vs-p2w-shadow-compare.png`（p2w / p2x / demo 三栏，village 近景）、`p2x-sigma-ladder-offline.png`；统计 `p2x-m8-godot-stats.json`。
- 计数：placed **862**；纹理显存 **107,306,496 B**（比 p2w 少 188,416 B，贴图随 σ 变小）；稳态 6.43–6.70 ms（冷启动 8.07 ms）；draw call 1600 / 416 / 113 / 491 / 106 / 160。
- 复核（p2x vs p2w 同一视图逐像素 luma）：village 均值 +0.0002、|差|均值 0.0006、最大变亮 +0.062、最大变暗 −0.066（变暗>0.03 有 1053 px，集中在旧软边的收窄处）；village-wide 均值 +0.0003、极值 +0.067/−0.074；field-upper 974 px 变亮 / 995 px 变暗（都是边缘像素，均值 +0.0001）；整图 mean|差| ≤ 0.0009。残留 OPEN：σ/ss 取舍偏主观（折中值）；衰减表沿用 p2w（新贴图下 28 px 略超 1.0）；flip 只覆盖树类 5 模板；林团剪影仍为整团轮廓、未做逐棵小树分瓣；参数 PROPOSED 待真人美术定版。

## 3ae. v0.2.30 水面材质探针：可平铺程序化水纹细节（p2y，2026-12-17，CANDIDATE / PROPOSED）

- 背景：p2x 之前水面只是 stitch.gdshader 里的纯色（water_mask.g 在 shallow/deep 间插值）+ 一条极弱正弦，近景读作「塑料带」；OPEN 列表里的「水面波纹」。demo 河面实测（水面像素 59184）：平均 RGB (0.335,0.441,0.481)、亮度 p5 0.31 / p50 0.426 / p95 0.492，放大看是平静蓝灰渐变 + 贴岸略暗 + 零星极淡的柔和亮斑，不是焦散网、不是细线。
- 新贴图 `textures/water_detail.png`（256×256，`../harness/m8_water_detail.py`，seed 20261217）：随机整数波矢平面波叠加（天然周期 → 无缝平铺）+ wrap 模式高斯模糊。通道：R 柔和低频起伏（波数 3–12/256，blur 1.2）；G 大块柔和亮区（脊状 4–10 波数后 blur 4）；B 稀疏柔和碎亮斑（180 个随机点 blur 1.7）。
- `stitch.gdshader` 水路段落改写（新增 uniform `water_detail`（repeat_enable、filter_linear_mipmap）与 `water_tile=(256,256)`，按世界坐标 `w/water_tile` 采样）：水色仍 mix(water_shallow, water_deep, smoothstep(0,1,d))；`water *= 1 + (wd.r−0.5)·0.16·(0.5+0.5·deep)`；G 亮区 `smoothstep(0.55,0.95,w.g)·deep` mix 0.12 → (0.62,0.74,0.78)；B 碎光 `smoothstep(0.25,0.90,w.b)·deep` mix 0.18 → (0.80,0.87,0.89)；贴岸水色 `×(1−0.06·bank)`（bank 为 wa 在 0.45–1.0 之间的窄带，岸影）；浅滩提亮同前（d<0.22 向 water_shallow×1.08 mix 0.55）。deep = smoothstep(0.05,0.45,d)。
- 水色常量（water_shallow 0.373/0.482/0.525、water_deep 0.290/0.388/0.424）、water_mask、水面遮罩、阴影水面裁影、路网/农田/地形/精灵/阴影全部不变；`main.gd` 仅加读 `water_detail` 与 `water_tile`、ROOT 与截图前缀。
- 参数对照（弃用记录）：v1 细脊状 caustic 线 + 高频亮点 → 像电路板纹路，弃用；v2 宽缓版但 glint mix 0.50 → 白色亮点过密像撒糖；v3 定稿（glint 0.18、bank 0.06、ripple 0.16、sheen 0.12）。
- harness `D:\kudi-godot\map-pilot05-p2y-m8-harness`（p2x 拷贝 + water_detail.png/meta；快照 `../harness/godot-harness-p2y-m8/`）；截图 `../validation/godot/p2y-m8/`；对照 `p2y-vs-p2x-water-compare.png`（p2x / p2y / demo 三栏，river-bank 裁剪）、`p2y-water-detail-offline.png`（R/G/B 通道 + 按 shader 公式的合成示意）；统计 `p2y-m8-godot-stats.json`。
- 计数：placed **862**；纹理显存 **107,657,728 B**（+351,232 B：256² 贴图含 mipmap）；稳态 6.50–6.73 ms（冷启动 8.07 ms）；draw call 1600 / 416 / 113 / 491 / 106 / 160（同 p2x）。
- 复核（p2y vs p2x 逐像素 luma）：变化只在水面——field-upper（无水）0 px 变化；river-bank 均值 +0.0008、|差|均值 0.0013、极值 +0.117/−0.046、|差|>0.02 共 9359 px（水面 32743 px 的 28.6%）；水面类像素平均 RGB p2x (0.315,0.402,0.417) → p2y (0.319,0.406,0.420)，亮度 p5/p50/p95 0.352/0.374/0.424 → 0.353/0.376/0.430（整体色相与明度基本不动，只加层次）。残留 OPEN：水纹为程序化噪声非手绘/实拍；无流向拉伸、无波纹动画、无方向性高光；water_tile 与各权重为探针初值 PROPOSED 待真人美术定版；岸坡裸土滩地、土路辙印、农田垄向、聚落真实房屋（建筑套件 P0）仍 OPEN。

## 3af. v0.2.31 河岸带探针：湿泥→砂砾岸带 + 收窄水缘 + 淡色水线（p2z，2026-12-17，CANDIDATE / PROPOSED）

- 背景：p2y 水材之后，河岸近景仍是水陆模糊过渡（water_mask 软边宽约 72 世界 px），草直接糊进水，读不出岸；本轮按「先把岸做出来、再谈装饰」的口径，只改 `stitch.gdshader` 水路段落，不新增贴图、不改水色常量/mask/阴影/路网/农田/地形/精灵。
- 水面覆盖收窄：`wa_raw = clamp(wm.r)` 保留为原始覆盖度；水面混合改用 `wa = smoothstep(0.30, 0.70, wa_raw)`（水陆过渡约 72 → 44 世界 px）；p2y 的岸影带（用 wa_raw 的 0.45–1.0 中段）不变。
- 岸带：`bank_band = smoothstep(0.03, 0.22, wa_raw) × (1 − smoothstep(0.36, 0.62, wa_raw))`，再乘 `0.35 + 0.65·smoothstep(0.28, 0.62, bpos)` 让岸带忽宽忽窄、时有时无；`bpos = texture(water_detail, w/(water_tile×1.75)).r`（大尺度低频斑驳，周期 448 世界 px，复用 p2y 贴图）。颜色：内圈靠水 `wet_mud = (0.365,0.330,0.245)·(0.55+0.45·grain)`，外圈靠草 `sand = (0.575,0.515,0.385)·(0.60+0.40·grain)`，`wetw = smoothstep(0.10,0.34,wa_raw)`；`grain = clamp(luma(detail_soil/mean_soil), 0.4, 1.6)` 做泥面颗粒。岸带在水混合之前压在陆地地形 col 上。
- 水线：`rim = smoothstep(0.55,0.63,wa_raw) × (1 − smoothstep(0.66,0.80,wa_raw))`，再乘 `0.30 + 0.70·smoothstep(0.40,0.62,bpos)` 断续；`water = mix(water, vec3(0.70,0.79,0.80), rim×0.17)`，极淡浅色细线、不连续成圈。
- 试调：v1 岸带 0.04–0.24 / 1−smoothstep(0.34,0.58)、斑驳 0.55+0.45、wet_mud (0.335,0.300,0.222)、水线 0.56–0.66 / 1−smoothstep(0.70,0.84) ×0.22 → 窄河段整圈像等宽描边、水线偏亮，弃用；v2 为现行定稿（岸带 0.03–0.22 / 0.36–0.62、斑驳 0.35+0.65、水线 0.55–0.63 / 0.66–0.80 ×(0.30+0.70·bpos) ×0.17）。
- harness `D:\kudi-godot\map-pilot05-p2z-m8-harness`（p2y 拷贝，只改 ROOT/截图前缀 `m8-p2z-` 与 stitch.gdshader 水面段）；快照 `../harness/godot-harness-p2z-m8/`；截图 `../validation/godot/p2z-m8/`（6 图 + overview/maxzoom sheet + `p2z-vs-p2y-bank-compare.png` 三栏（p2y / p2z / demo 河岸）+ `p2z-m8-godot-stats.json`）。参数与配色同步登记在 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §3.1 / §4.3 / §4.5 / §4.6。
- 实测：placed 862；纹理 107,657,728 B（无新增）；稳态 6.67–6.77 ms（冷启动 8.07 ms）；draw call 1600 / 416 / 113 / 491 / 106 / 160。复核（p2z vs p2y luma）：变化只在河岸环带——river-bank 均值 −0.0003、|差|均值 0.0027、极值 +0.213/−0.266、|差|>0.02 共 24,359 px；out-2x 14,390；village-wide 11,392；village 4,266；map-fit 10,201；field-upper（无水无岸）**0 px**。残留 OPEN：岸带只按 wa 取环未分受光/背光岸；岸边装饰物（芦苇加密、岸石、浅滩碎石、倒木）未做；跨河桥/渡口仍为占位；参数 PROPOSED 待真人美术定版。

## 3ag. v0.2.32 岸边装饰加密探针：成丛芦苇 + 缩小版岸石（p2z2，2026-12-17，CANDIDATE / PROPOSED）

- 接 p2z 河岸带：岸的位置已读得出来，本轮补岸上的装饰——`harness/m8_shore_decor_p2z2.py`（seed 20261232）在 `forest-layout-p2r.json`（862 节点）之后追加 145 个节点，共 **1007**；既有 862 节点与全部贴图/阴影参数不改。
- 成丛芦苇：目标 60 丛，实得 60 丛 **121 株**（每丛 2–4 株，过滤后均值 2.0）；丛内距 5–12 px、随机角度展开、丛心距既有精灵 ≥14 px、丛心之间 ≥24 px；`l3-reed-cattail-a` 45% / `l3-reed-bundle-a` 55%；scale 0.80–1.08；flip 50%；tint U(0.94,1.06) 带通道抖动；layer=shore。原 p2q/p2r 的 120 株保留（现芦苇/香蒲合计 241 株：bundle 143、cattail 98）。
- 岸石/浅滩碎石：24 个 `l3-rock-scree-3q-b`，scale 0.34–0.52（缩小当卵石/块石用）；允许 water R<0.36 的极浅水边、grass_w>0.50、不做深水邻域检查；与任何既有/新增精灵 ≥16 px、岸石之间 ≥80 px；tint U(0.94,1.04)；layer=shore_rock。
- 可行岸带沿用 p2q 口径（water R [0.05,0.30) 浅边环 + 紧邻外侧草地，grass_w>0.60，避开路网/农田/聚落/深水邻域）；新节点阴影衰减系数缺省 1.0（重叠软上限只针对密林树类）。
- harness `D:\kudi-godot\map-pilot05-p2z2-m8-harness`（p2z 拷贝，仅换 ROOT/前缀 `m8-p2z2-` 与 `forest-layout.json`=p2z2）；快照 `../harness/godot-harness-p2z2-m8/`；layout+stats 在 `validation/forest-layout-p2z2.json`、`forest-layout-p2z2-stats.json`；截图 `../validation/godot/p2z2-m8/`（6 图 + overview/maxzoom sheet + `p2z2-vs-p2z-shore-compare.png` 三栏 + stats）；参数登记在 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §5 末行。
- 实测：placed 1007；纹理 107,657,728 B（无新增）；稳态 6.47–6.70 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（比 p2z 各 +2×新增精灵数）。复核（p2z2 vs p2z luma）：变化只在有新增精灵的位置——river-bank |差|>0.02 共 6599 px（均值 +0.0002）、out-2x 4448、village-wide 4455、map-fit 3450、village 555、field-upper **0 px**。残留 OPEN：岸石为碎石堆精灵缩小（非专用素材）、无倒木/独立浅滩碎石；密度/丛大小/岸石数量为探针初值 PROPOSED 待真人美术定版；芦苇/香蒲精灵本身为 AI 候选未过双审核/法务；跨河桥/渡口仍为占位（建议下一轮）。

## 3ah. v0.2.33 跨河桥/渡口占位探针：路压水面段换木板桥面（p2z3，2026-12-17，CANDIDATE / PROPOSED）

- 接 p2z2：路网黄带直接盖在水面上读作「扁黄带」，本轮在 `stitch.gdshader` 路网段加 `wsub` 桥面分支——路压在水面（`wa_raw` 高）的路段在片断内换成程序化木板桥面；布局/贴图/阴影/水面/岸带/农田/精灵全不改。
- 触发：`wsub = smoothstep(0.10, 0.38, wa_raw)` 且 `ra > 0.001`；水外仍是土路，水面外露处不变。
- 路向：以半径 r=30 世界 px 的圆周 12 方向采 `road_mask.r` 做二阶矩，`th = 0.5·atan(2mxy, mxx−myy)` 得路切线（实测中心区约 −40°~−55°）；再量化 15° 步进 `thq = floor(th/0.2617994 + 0.5)×0.2617994` 把同一桥段方向锁成常量。
- 木板：`along = dot(w,tan)`、`across = dot(w,nrm)`；`plank = 0.5 + 0.5·sin(along·0.42 + 0.5·sin(across·0.05))`（周期 ≈15 世界 px，略弯）；`seam = smoothstep(0.86, 0.99, plank)`，`wood *= 1 − 0.38·seam`；木色 `mix((0.43,0.32,0.20) #6E5233, (0.64,0.51,0.33) #A38254, plank)`；木纹 `× (0.96 + 0.04·sin(across·0.33 + along·0.19))`；边梁 `edge_dark = mix(0.50, 1.0, smoothstep(0.10, 0.50, wear))`；`col = mix(col, mix(road, wood, wsub), ra)`。
- 试调：v1 `wear` 梯度求法线（G 为 0.8 平台，梯度只在边缘 → 土色噪点）弃；v2 二阶矩 r=16（< 路半宽 ~22 → 各向同性、theta 随机 → 细碎颗粒）弃；v3 r=30 保留 `sin(across·2.1)` 高频木纹（3 px 周期盖住木板条）弃；v4 去高频木纹但方向随像素连续变化 → 条纹卷成指纹状漩涡（`dot(w,tan(w))` 中 ‖w‖·dθ/dx 把相位梯度放大数倍）弃；v5 在 v4 上加 15° 方向量化 → 跨河段出现清晰平行木板条 + 板缝 + 两侧深色边梁，河岸视图右上、聚落环路、右下三处跨河点均生效，定稿。
- harness `D:\kudi-godot\map-pilot05-p2z3-m8-harness`（p2z2 拷贝，仅换 ROOT/前缀 `m8-p2z3-`）；快照 `../harness/godot-harness-p2z3-m8/`；截图 `../validation/godot/p2z3-m8/`（6 图 + overview/maxzoom sheet + `p2z3-vs-p2z2-bridge-compare.png` 三栏 + stats）；参数登记见 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §3.2 / §4.7 / §4.8。
- 实测：placed 1007；纹理 107,657,728 B（无新增）；稳态 6.47–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（与 p2z2 一致）。复核（p2z3 vs p2z2 luma）：变化只在桥面覆盖的路×水重叠像素——river-bank |差|>0.02 共 8,272 px（1.40%，均值 −0.00164）、village 6,708、out-2x 3,741、village-wide 1,679、map-fit 947、field-upper（无水）**0 px**。残留 OPEN：无栏杆/桥墩/桥头衔接，渡口未单独区分；木板周期、木色、板缝、边梁、15° 量化与 r=30 均为 PROPOSED 待真人美术定版；岸带/水材/岸边装饰仍为前轮 PROPOSED。

## 3ai. v0.2.34 跨河桥面观感重做：细横板 + 低对比 + 边梁 + 落影（p2z4，2026-12-17，CANDIDATE / PROPOSED）

- p2z3 桥面目视被否（等距粗条纹像蹄纹/瓦楞板、偏红偏暗无立体感）；p2z4 只重做 `stitch.gdshader` 路网段桥面片断，路向算法（12 向 r=30 二阶矩 + 15° 量化）、触发条件 `wsub`、布局 1007/贴图/阴影/水面/岸带/农田/精灵全不改。
- 木板：`plank = 0.5+0.5·sin(along·0.85 + 0.35·sin(across·0.05+1.3))`（周期 ≈7.4 世界 px）、`seam = smoothstep(0.76,0.995,plank)` ×0.20、逐板深浅 `board = 0.5+0.5·sin(along·0.11+0.7)`（权重 0.60 board + 0.40 plank）；木色 `(0.475,0.395,0.275) #796546 → (0.615,0.530,0.375) #9D8760`（降饱和靠拢路面）；木纹 ×(0.96+0.04·sin(across·0.29+along·0.17))；纵向边梁 `mix(0.60,1.0,smoothstep(0.08,0.42,wear))` + 外缘 `mix(0.72,1.0,smoothstep(0,0.10,wear))`；桥头 `×mix(1.06,1.0,smoothstep(0.10,0.30,wa_raw))`；水面落影 `col *= 1 − 0.26·wsub·sh_r·(1−rail)·wa`（`sh_r`=road_mask(w−(7,3.5))，`rail`=smoothstep(0.20,0.55,ra)）。
- harness `D:\kudi-godot\map-pilot05-p2z4-m8-harness`（p2z3 拷贝，换 ROOT/前缀 `m8-p2z4-`）；快照 `../harness/godot-harness-p2z4-m8/`；截图 `../validation/godot/p2z4-m8/`（6 图 + overview/maxzoom sheet + `p2z4-vs-p2z3-bridge-compare.png` 三栏 + stats）；参数登记 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §3.2 / §4.7.1。
- 实测：placed 1007；纹理 107,657,728 B；稳态 6.47–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z3）。复核（p2z4 vs p2z3 luma）：river-bank |差|均值 0.00069、|差|>0.02 共 6,264 px（1.06%）；village 4,944；out-2x 2,779；village-wide 1,217；map-fit 705；field-upper **0 px**。OPEN：桥宽与路同宽、无栏杆/桥墩/桥头台阶、渡口未区分；参数 PROPOSED 待美术定版。



## 4. 本轮修掉的问题

1. **针叶树读作「黑海胆」**：第一版针叶裸色 H≈105、V≈0.31，暖色校正后仍偏深偏蓝，在黄绿草地上读作孤立黑星。处理：加 gamma 0.84 提亮暗部（V→0.38，H→86–90），针叶占比从 0.57 降到 0.41（阈值 0.52→0.58）；改后读作松林，仍比草地深一档，是正常明度对比；
2. **森林读作「草地上的散点」**：第一版采样是均匀拒绝采样，点分布全域铺开。改为「整图候选池 + 密度权重 `w^1.5` 抽取 + 最小间距抽稀」，密度场从「略起伏」变成「成片林带 + 大片留白草地」；配合林团 42→52、间距 78→66、树间距 28→24，核心林带在 zoom 0.5/1.0 读作连片林地；
3. **`m8_forest_layout.py` 初版岩石过滤函数传参错误**（把索引函数当权重数组乘）已修正为向量化权重。

## 3aj. v0.2.35 跨河桥结构识别：栏杆 + 外侧立面 + 桥头收口 + 逐板 hash（p2z5，2026-12-17，CANDIDATE / PROPOSED）

- 接 p2z4 美术评审（「桥面质感过半，但不像桥」）：p2z5 只改 `stitch.gdshader` 路网段桥面片断，加结构识别——路向算法（12 向 r=30 二阶矩 + 15° 量化）、触发 `wsub`、布局 1007/贴图/阴影/水面/岸带/农田/精灵全不改。
- 横板：周期 6 世界 px（`pf = along/6 + 0.30·sin(across·0.04)`），逐板 hash 深浅 `h = fract(sin(floor(pf)·12.9898+4.1)·43758.5453)`，木色 `(0.420,0.355,0.275) #6B5B46 → (0.545,0.475,0.375) #8B7960`（更灰更暗），板缝 `1−smoothstep(0.03,0.14,fract(pf))` ×0.22；木纹 ×(0.96+0.04·sin(across·0.29+along·0.17))。
- 栏杆：`railm = smoothstep(0.28,0.42,wear)·(1−smoothstep(0.52,0.70,wear))`，mix 栏顶色 `(0.60,0.52,0.40) #998566` ×0.85，外缘 `mix(0.78,1.0,smoothstep(0.30,0.50,wear))`；立柱每 14 px：`post = 1−smoothstep(0,0.16,min(pfr,1−pfr))`，`wood *= 1−0.30·post·railm`。
- 外侧立面 `wood *= mix(0.45,1.0,smoothstep(0.03,0.26,wear))`；桥头 `abut = 1−smoothstep(0.14,0.32,wa_raw)`，mix 暗土 `(0.395,0.345,0.275) #655846·(0.85+0.15h)` ×0.75；水面落影偏移 (12,6)、强度 0.34（`sh_r=road_mask(w−(12,6))`，`rail=smoothstep(0.15,0.50,ra)`）。
- harness `D:\kudi-godot\map-pilot05-p2z5-m8-harness`（p2z4 拷贝，ROOT/前缀 `m8-p2z5-`）；快照 `../harness/godot-harness-p2z5-m8/`；截图 `../validation/godot/p2z5-m8/`（6 图 + overview/maxzoom sheet + `p2z5-vs-p2z4-bridge-compare.png` 三栏 + stats）；参数登记 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §3.2 / §4.7.2。
- 实测：placed 1007；纹理 107,657,728 B；稳态 6.47–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z4）。复核（p2z5 vs p2z4 luma）：river-bank |差|均值 0.00058、|差|>0.02 共 6,231 px（1.06%）；village 4,835；out-2x 2,768；village-wide 1,211；map-fit 691；field-upper **0 px**。OPEN：桥宽与路同宽；栏杆为程序化色带（无独立立体几何）；无桥墩/独立桥台；渡口未区分；参数 PROPOSED 待美术定版。

## 3ak. v0.2.36 栏杆桥头淡出 + 外缘柱点（p2z6，2026-12-17，CANDIDATE / PROPOSED）

- 美术复审 p2z5 后判定：木板方向、灰褐木色和远景桥形成立，但栏杆在水线处硬切，立柱是横贯栏杆带的周期暗块。p2z6 只改 `stitch.gdshader` 栏杆段，路向/木板/桥头/落影/布局/贴图均不变。
- `rail_fade = smoothstep(0.16,0.50,wsub)` 同时缩放栏顶 mix 与立柱；立柱改为 `post_along`（14 px 周期、半宽 0.14）× `post_across`（`wear 0.28–0.34` 起、`0.40–0.48` 结束的外侧窄带），`wood *= 1−0.34·post`。
- harness `D:\kudi-godot\map-pilot05-p2z6-m8-harness`（p2z5 拷贝，ROOT/前缀 `m8-p2z6-`）；快照 `../harness/godot-harness-p2z6-m8/`；截图 `../validation/godot/p2z6-m8/`（6 图 + overview/maxzoom sheet + `p2z6-vs-p2z5-bridge-compare.png` + `p2z6-bridge-detail-zoom.png` + stats）；参数登记 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §4.7.3。
- 实测：placed 1007；纹理 107,657,728 B；稳态 6.53–6.73 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z5）。p2z6 vs p2z5 luma：river-bank |差|>0.02 共 158 px（0.027%）、village 143、out-2x 74、village-wide 35、map-fit 19、field-upper **0 px**。本轮是轻微遮罩修正；栏杆仍非独立几何，无真实桥台/桥墩/端柱，渡口未区分，参数 PROPOSED 待美术定版。

## 3al. v0.2.37 陆地土路车辙/路面层次第一版（p2z7，2026-12-19，CANDIDATE / PROPOSED）

- 目标：在不改变 p2z6 桥、水、岸、植被、聚落和 1007 节点布局的前提下，让大片均匀黄路有轻微压实车辙与路心层次。
- 路向：`road_mask.r` 12 方向二阶矩，双半径 r=24（权重 0.65）/r=48（权重 1.0）；陆地道路使用连续切线跟随弯道，15° 量化仍只用于桥横板。各向异性 `smoothstep(0.16,0.34,aniso)` 作为置信淡出。
- 截面：沿法线 ±64 world px、步长 4 扫描 R>0.22，得到中心与半宽（clamp 6–42 px）；左右辙位约为半宽的 0.395/0.425，并带低频慢漂移；辙宽 `clamp(half_w*0.17,2.4,4.6)`，软边。
- 颜色：`rut_col=road*(0.78,0.745,0.665)`，最大 mix 系数 0.22；路心干土色 `(0.720,0.632,0.392)`、最大 0.045；纵向压实变化由两个低频正弦叠加。超宽路 `smoothstep(40,52,half_w)` 淡出，桥头 `wsub` 段淡出且不进入桥分支。
- harness `D:\kudi-godot\map-pilot05-p2z7-m8-harness`（p2z6 拷贝，ROOT/前缀 `m8-p2z7-`）；快照 `../harness/godot-harness-p2z7-m8/`；截图 `../validation/godot/p2z7-m8/`（6 图 + overview/maxzoom sheet + `p2z7-vs-p2z6-road-rut-compare.png` + `p2z7-road-rut-detail-zoom.png` + stats）；参数登记 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §3.2 / §4.7.4。
- 实测：placed 1007；纹理 107,657,728 B；稳态 6.50–6.77 ms（冷启动 8.07 ms）；draw call 1885 / 530 / 121 / 597 / 106 / 220（同 p2z6）。p2z7 vs p2z6 luma：village |差|>0.02 共 1,853 px（0.314%）、river-bank 1,572、out-2x 1,285、map-fit 471、village-wide 473、field-upper **0 px**，无 |差|>0.05。AI 初筛为 CONDITIONAL PASS；仍无中心线/道路 UV/真实车辙贴花，岔口与超宽路面会淡出，参数 PROPOSED 待真人美术定版。

## 3am. v0.2.38 程序化正俯视屋顶第一版（p2z9，2026-12-19，CANDIDATE / PROPOSED）

- 背景：p2z8 ComfyUI 房屋 prompt R1/R2 共 8 张均未得到可抠图的正俯视单体；p2z9 保持 p2n 聚落布局，仅把梯形占位块替换为 `main.gd::TopDownHouse` 程序化屋顶。
- 参数：14 栋、宽 30–44 / 深 26–38 世界 px、seed 20261229 不变；类型概率陶瓦 0.58、灰木瓦至 0.82、其余茅草；近环路按椭圆切线/径向加 ±0.14 rad 朝向，内圈 ±0.32 rad；檐口 1 px、屋脊沿长轴、材质行距 3.5/2.9/3.9 px、每栋亮度 0.94–1.06、三层软阴影；第一版小烟囱因目标尺度噪点移除。
- 颜色与完整公式见 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §3.3 / §4.7.5；harness `D:\kudi-godot\map-pilot05-p2z9-m8-harness`，快照 `../harness/godot-harness-p2z9-m8/`，截图 `../validation/godot/p2z9-m8/`（含 p2z7/p2z9 对照、3× 放大和 stats）。
- 实测 placed 1007、纹理 107,657,728 B、稳态 6.50–6.80 ms；draw call 1885 / 533 / 121 / 597 / 99 / 220。p2z9 vs p2z7：village 31,422 px（5.327%）超过 luma 0.02，river-bank 0 px；field-upper 边缘两栋房屋导致 4,937 px。AI 初筛 CONDITIONAL PASS，非真人批准；布局重叠、院落、道路朝向、正式屋面贴图和建筑构件仍 OPEN。

## 3an. v0.2.39 沿街聚落布局修正（p2z10，2026-12-19，CANDIDATE / PROPOSED）

- 背景：p2z9 只替换屋顶绘制，14 栋随机椭圆房屋仍重叠、压田且朝向缺少沿街关系。p2z10 不改屋顶类、地形、水、路、桥、农田和 1007 个植被节点，只把房屋输入改为离线约束布局。
- 布局：`../harness/m8_village_layout_p2z10.py`（seed 20261230）拟合道路椭圆 `cx=-820, cy=-460, rx=390, ry=170`，在南弧 58°–146° 放 8 栋、东北弧 294°–334° 放 4 栋，共 12 栋；宽 31.0–39.1、深 28.0–34.0 世界 px。候选搜索包含法向退距、道路/农田/水面 mask 阈值、植被近似圆净距、门前道路采样，以及含 1 px 檐口和 6 px 目标间距的 OBB/SAT 碰撞。
- 产物：布局 `validation/village-layout-p2z10.json`；harness `D:\kudi-godot\map-pilot05-p2z10-m8-harness`，快照 `../harness/godot-harness-p2z10-m8/`；截图 `../validation/godot/p2z10-m8/`（6 图、overview/maxzoom sheet、规划预览、p2z9/p2z10 对照、3× 放大和 stats）。完整参数见 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §4.7.6。
- 实测：森林 placed 1007、房屋 12；纹理 107,657,728 B；稳态 6.47–6.77 ms；draw call 1879 / 528 / 117 / 590 / 95 / 220。农田与水面足迹极值为 0，道路 `q90` 最大 0.2214，植被最小近似净距 1.82 px，最终 OBB 检查通过。p2z10 vs p2z9：village 33,870 px（5.742%）超过 luma 0.02，river-bank 0 px。AI 初筛 CONDITIONAL PASS，非真人美术批准或最终村庄规划；院落、入户路径、第二进、公共建筑层级、真实道路图和灌木迁移仍 OPEN。

## 3ao. v0.2.40 31° 房屋立面/落地锚点探针（p2z11，2026-12-19，CANDIDATE / PROPOSED）

- 背景：用户对照 demo 指出 p2z9/p2z10 小房子角度不对；AGENTS §3.1 与 VIS-019 已明确分层口径：地形和模拟 footprint 保持 2D 正俯视，建筑等立体对象采用约 31° 偏离垂直的 3/4 鸟瞰，需读出屋顶、南墙/立面、落地接触点和统一阴影。
- 改动：复用 p2z10 的 12 栋布局 JSON、位置、尺寸、`yaw` 和 z 排序；harness `D:\kudi-godot\map-pilot05-p2z11-m8-harness` 新增 `ObliqueHouse`，根节点不再旋转，而在绘制投影中应用 yaw。投影系数为 `cos31°≈0.85717`（地面南北压缩）和 `sin31°≈0.51504`（高度压缩），墙高 12.5、屋脊高 10.5 local px；按世界南向选择可见墙/山墙，并补石基、门窗、檐口、屋脊和地面接触影。
- 产物：快照 `../harness/godot-harness-p2z11-m8/`，归档脚本 `../harness/p2z11_m8_archive.py`，截图 `../validation/godot/p2z11-m8/`（6 图、overview/maxzoom sheet、p2z10/p2z11 对照、3× 放大、stats、运行日志）。完整参数见 [../RENDER-PARAMS-REGISTER.md](../RENDER-PARAMS-REGISTER.md) §4.7.7。
- 实测：森林 placed 1007、房屋 12；纹理 107,657,728 B；稳态 6.50–6.77 ms；draw call 2127 / 755 / 365 / 838 / 95 / 220。p2z11 vs p2z10：village 15,653 px（2.654%）超过 luma 0.02，field-upper 与 river-bank 均为 0 px。AI 初筛 CONDITIONAL PASS（最小体量/南墙/锚点探针），非真人美术批准或正式建筑资产；屋顶坡度、门窗比例、墙面材质、山墙和 zoom-out LOD 仍待美术定版。

## 5. 未完成与 OPEN

- **跨河桥等宽问题（p2z6 后美术复核，2026-12-17，记录待后续解决）**：桥体视觉上应等宽，但当前桥面跟随 `road_mask` 宽度/`wear` 剖面，并受 `wsub`、`abut`、`rail_fade` 软过渡影响，桥头与弯道处显得收窄或大小不稳定；证据见 `../validation/godot/p2z6-m8/p2z6-bridge-detail-zoom.png`。后续优先考虑沿中心线的固定宽度桥面 mask、独立桥体几何或专用桥/桥台套件，而非继续微调栏杆 shader。
- **土路车辙第一版限制（p2z7，2026-12-19）**：当前车辙由道路 mask 局部方向与法线扫描实时估算，不是中心线数据、道路 UV 或专用贴花；急弯、岔口、超宽路面/广场和桥头会淡出或不稳定，且暂无泥坑、碎石、积水、脚印/蹄印与道路等级差异。是否保留该视觉方向及是否升级为正式道路材质，待真人美术评审。
- **聚落布局探针限制（p2z10，2026-12-19）**：12 栋沿街房屋只验证最小 footprint、mask 避让、OBB 间距和切线朝向；布局仍稀疏规整，无院落产权、入户小路、第二进、公共建筑层级、真实门向/道路图和模拟层人口数据。既有灌木未迁移；若恢复 14 栋或提高密度，需要地块编辑、灌木迁移和真人规划评审，不能把当前数量解释为最终户数。
- **31° 房屋表现限制（p2z11，2026-12-19）**：`ObliqueHouse` 只验证分层投影、可见南/侧立面、山墙、门窗和落地接触方向；墙面、屋顶、门窗比例、檐口厚度、阴影柔和度、烟囱/院落构件和远距 LOD 均为程序示意，未通过真人美术/技术双审核，也不是可复用建筑精灵、模型或主游戏集成。竖向视觉偏移不改变 p2z10 的正俯视碰撞、mask、选址和模拟 footprint。
- 岩石堆只有 7 个：`rock_w∈[0.02,0.50]` 且 `grass_w≥0.58` 的草地-裸岩邻接带在 512 网格上很窄；岩区内部未铺散石，裸岩丘陵边缘显得空。下一轮可放宽邻接带或专门做裸岩区散石层；
- 树木目标 660 实得 546：最小间距 24 在核心区打满后抽取失败次数用尽；若要更密需提高候选池或加「林冠底层贴片」；目前高密度核心仍偏「疏林/公园」而非密林；
- 森林与草地之间无林下过渡（草地直接接树冠）；无倒木/林间空地细节；
- 无水系/岸线（L4 已出占位探针 p2k，最终水文几何/水色/波纹待美术与数据源）、道路/聚落（L5 已出占位探针 p2l，正式路网接模拟层、房屋由建筑套件另接）、农田（L5 已出占位探针 p2m，作物配比/田块边界接模拟层/地理数据）；草地本身高频噪点偏强（M1 既有 OPEN）；
- 森林分布层避让已出探针 p2o（§3v）：精灵不再压水路/路网/农田/聚落环，但避让半径、田内孤树、庭院树口径待美术定版，被移节点本轮未补发、密度回升待正式分区接模拟层后由分布层补足；
- 精灵为 AI 生成物（无 seed 记录，登记须标待补），许可/登记口径待真人/法务确认；总数 770 节点可见 draw call 最高 660（未图集/未合批），量级可接受但未做移动端预算；
- 全部 CANDIDATE，未登记 manifest，未通过真人双审核。

## 6. 记录

| 版本 | 日期 | 内容 | 状态 |
| ---- | ---- | ---- | ---- |
| 0.1.0 | 2026-12-16 | 初版：10 模板池（+6 个新 AI 候选）+ 暗色模板 gamma 提亮；分布层 seed 20261222（770 节点，林团 52 / 树 546 / 灌木 165 / 岩石 7，针叶占比 0.41）；M8 harness 5 张截图 + 2 张总览 + 模板表 + stats | CANDIDATE / PROPOSED |
| 0.2.1 | 2026-12-16 | §3b：树冠放大 60–68 px（林团 144 / 灌木 36·32 / 岩石堆 50），覆盖占比 0.2296→0.2861；换 P1 草重跑 M8 harness（`validation/godot/p1-grass/m8-p1-*`），纹理显存 67.7 MB，稳态 6.6–6.8 ms | CANDIDATE / PROPOSED |
| 0.2.2 | 2026-12-16 | §3c（P1b）：裸岩/裸土细节层 1024²→2048²（1 texel = 1 世界 px），裸岩 128 px 羽化无缝化；p1b harness 重跑 5 截图（`validation/godot/p1-rock-soil/`）；纹理显存 92.9 MB、稳态 6.53–6.73 ms | CANDIDATE / PROPOSED |
| 0.2.3 | 2026-12-16 | §3d（P1c）：demo 光源/视角实测；阴影偏移 (4,6)px → (0.46,0.63)×半画布（64 px 冠 ≈ (16,22) px）；p1c harness 复测 5 截图（`validation/godot/p1c-light/`），纹理 92.9 MB、稳态 6.5–6.67 ms | CANDIDATE / PROPOSED |
| 0.2.4 | 2026-12-16 | §3e（P1d）：裸土细节 2048@2048 → 1024-v2@1024（土块世界尺度再减半），Shader 拆 per-terrain tile；p1d harness 复测 5 截图（`validation/godot/p1d-soil/`），纹理 80.3 MB、稳态 6.47–6.70 ms | CANDIDATE / PROPOSED |
| 0.2.5 | 2026-12-16 | §3f（P1e）：裸土细节 1024-v2@1024 → 512-v3@512（对齐草地细颗粒口径，土块再减半）；p1e harness 复测 5 截图（`validation/godot/p1e-soil/`），纹理 77.1 MB、稳态 6.60–6.70 ms | CANDIDATE / PROPOSED |
| 0.2.6 | 2026-12-16 | §3g（P2 整林）：1/3 阔叶（108 棵）确定性替换为 3q-b/3q-c 3/4 露树干模板，rot=0 朝南；p2-m8 harness 复测 5 截图（`validation/godot/p2-m8/`），纹理 77.3 MB、稳态 6.50–6.67 ms；其余针叶/林团/灌木仍俯视 | CANDIDATE / PROPOSED |
| 0.2.7 | 2026-12-16 | §3h（锚点）：实测 contact 距画布中心 31 px；p2-anchor harness 验证着地锚点口径（CONFIRMED，用户拍板放置口径；素材仍 CANDIDATE）；5 截图 + 锚点示意/对照归档（`validation/godot/p2-anchor/`），纹理 77.3 MB、稳态 6.53–6.73 ms | CANDIDATE / CONFIRMED-anchor |
| 0.2.8 | 2026-12-16 | §3i（P2b）：第二批 3/4 候选针叶 A/B、林团 C、灌木 E 生成并入林；3q 节点 464（阔叶 108/针叶 222/林团 52/灌木E 86），灌木D/岩石堆仍俯视；p2b-m8 harness 复测 5 截图（`validation/godot/p2b-m8/`），纹理 77.6 MB、稳态 6.63–6.73 ms | CANDIDATE / PROPOSED |
| 0.2.9 | 2026-12-16 | §3j（P2c）：第三批 3/4 候选灌木 D、岩石堆 F；除 180 棵俯视阔叶外 590 节点全 3/4；p2c-m8 harness 复测 5 截图（`validation/godot/p2c-m8/`），纹理 77.6 MB、稳态 6.57–6.67 ms | CANDIDATE / PROPOSED |
| 0.2.10 | 2026-12-16 | §3k（P2d）：剩余 180 棵阔叶全量映射 3q-b/c；770 节点全部 3/4、无俯视残留；p2d-m8 harness 复测 5 截图（`validation/godot/p2d-m8/`），纹理 77.6 MB、稳态 6.50–6.67 ms | CANDIDATE / PROPOSED |
| 0.2.11 | 2026-12-16 | §3l（P2e）：磐石堆 F 重做零碎小碎石（候选 A 暖褐 / B 冷灰，采用 B）；7 个岩石节点替换；p2e-m8 harness 复测 5 截图（`validation/godot/p2e-m8/`），纹理 77.6 MB、稳态 6.50–6.70 ms | CANDIDATE / PROPOSED |
| 0.2.12 | 2026-12-16 | §3m（P2f）：阴影按高度分组，灌木/碎石改短弱小阴影，乔木不变；p2f-m8 harness 复测 5 截图（`validation/godot/p2f-m8/`），纹理 77.6 MB、稳态 6.53–6.73 ms；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.13 | 2026-12-16 | §3n（P2g）：阴影纵向镜像、贴合树干根部，光向改向右为主；p2g-m8 harness 复测 5 截图（`validation/godot/p2g-m8/`），纹理 77.6 MB、稳态 6.60–6.73 ms；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.14 | 2026-12-16 | §3o（P2h）：镜像后影子根部对齐本体树干根部再沿光向平移，平移基准改为精灵本体高度；p2h-m8 harness 复测 5 截图（`validation/godot/p2h-m8/`），纹理 77.6 MB、稳态 6.57–6.70 ms；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.15 | 2026-12-16 | §3p（P2i）：8 个现役精灵逐一实测镜像 contact 点局部偏移（shadow_root），替代旧镜像锚点估算；p2i-m8 harness 复测 5 截图（`validation/godot/p2i-m8/`），纹理 77.6 MB、稳态 6.57–6.63 ms；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.16 | 2026-12-16 | §3q（P2j）：假阴影由镜像贴图改为独立径向羽化椭圆软暗斑，按冠幅压扁、根部贴树干；p2j-m8 harness 复测 5 截图（`validation/godot/p2j-m8/`），纹理 77.7 MB、稳态 6.50–6.73 ms；draw call 上升（未合批）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.17 | 2026-12-16 | §3r（L4/p2k）：三地形拼接之上叠加独立水路 mask（R 覆盖软边 / G 水深），浅水→深水色插值、岸线软过渡；p2k-m8 harness 复测 5 截图（`validation/godot/p2k-m8/`），纹理 87.2 MB、稳态 6.53–6.67 ms；水路几何为占位探针，水色/波纹/岸线植被待美术定版 | CANDIDATE / PROPOSED |
| 0.2.18 | 2026-12-17 | §3s（L5/p2l）：路径 mask 驱动土路材质（R 覆盖软边 / G 磨损），边缘→路心调色、软边衔接；路网叠于水面之上，跨河为占位桥；p2l-m8 harness 复测 5 截图（`validation/godot/p2l-m8/`），纹理 96.6 MB、稳态 6.53–6.77 ms；正式路网接模拟层、房屋由建筑套件另接，参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.19 | 2026-12-17 | §3t（L5/p2m）：地块 mask 驱动农田材质（R 覆盖软边 / G 作物类型 0 麦→1 菜），金麦↔绿菜调色 + 垄行 + 软边衔接；农田叠于路网之上；p2m-m8 harness 复测 5 截图（`validation/godot/p2m-m8/`），纹理 106.0 MB、稳态 6.53–6.67 ms；正式分区接模拟层/地理数据、房屋由建筑套件另接，作物色板/垄行/田埂待美术定版 | CANDIDATE / PROPOSED |
| 0.2.20 | 2026-12-17 | §3u（L5/p2n）：环路内程序化低模房屋占位块（墙体 + 缩进屋顶）验证聚落位置/间距/尺度，非可复用资产；14 占位、平面 30–44×26–38 世界 px；p2n-m8 harness 复测 5 截图（`validation/godot/p2n-m8/`），纹理 106.0 MB、稳态 6.53–6.73 ms；正式聚落接模拟层、真房舍走建筑套件 P0，配色/朝向为临时口径 | CANDIDATE / PROPOSED |
| 0.2.21 | 2026-12-17 | §3v（L3/p2o）：分布层避让后处理，精灵避开水路/路网路肩/农田/聚落环；770→622（移除 148：水31/田65/聚落31/路50），环内仅留灌木；p2o-m8 harness 复测 5 截图（`validation/godot/p2o-m8/`），纹理 106.0 MB、稳态 6.63–6.73 ms；避让半径/田内孤树/庭院树口径 PROPOSED 待美术定版，被移节点本轮不补发 | CANDIDATE / PROPOSED |
| 0.2.22 | 2026-12-17 | §3w（L3/p2p）：p2o 避让可行域内按 fBm 密度加权补抽乔木/灌木，622→742（补 90 树 + 30 灌木，碎石不补）；p2p-m8 harness 复测 5 截图（`validation/godot/p2p-m8/`），纹理 106.0 MB、稳态 6.50–6.70 ms；避让复核全 0；补密数量/权重 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.23 | 2026-12-17 | §3x（岸线/p2q）：沿水路浅边及紧邻草地放矮丛占位，742→862（岸线 +120，复用灌木 3q-d/e）；p2q-m8 harness 复测 6 截图（`validation/godot/p2q-m8/`，含河岸近景），纹理 106.0 MB、稳态 6.57–6.63 ms；避让复核全 0；芦苇专用精灵/种类/密度/色板 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.24 | 2026-12-17 | §3y（岸线/p2r）：新生成香蒲/芦苇候选精灵替换 p2q 占位灌木，位置不变（862，岸线替换 120）；p2r-m8 harness 复测 6 截图（`validation/godot/p2r-m8/`），纹理 106.1 MB、稳态 6.53–6.60 ms；避让复核全 0；新精灵 AI 候选待双审核/法务复核 | CANDIDATE / PROPOSED |
| 0.2.25 | 2026-12-17 | §3z（阴影/p2t）：贴地平台型暗斑（平台 42% 半径 + smoothstep 羽化）× 乘色 tint(0.44,0.49,0.55) 保留草纹 + 独立阴影层 z=1；中心=接触点+(0.30,0.10)×冠幅、宽 1.20×冠幅；p2t-m8 harness 复测 6 截图（`validation/godot/p2t-m8/`，含前后对照），纹理 106.1 MB、稳态 6.53–6.70 ms；布局/精灵未改（862）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.26 | 2026-12-17 | §3aa（阴影/p2u）：平台 0.42→0.24 + 沿光向尾淡 40% + 长轴沿光向倾斜 18.4°；灌木强度 0.65→0.45、碎石 0.50→0.35；p2u-m8 harness 复测 6 截图（`validation/godot/p2u-m8/`，含 p2t/p2u/demo 三栏对照），纹理 106.1 MB、稳态 6.53–6.70 ms；布局/精灵未改（862）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.27 | 2026-12-17 | §3ab（阴影/p2v）：树类阴影换树冠剪影投影（剪切+压扁 0.72+模糊 σ0.14c+平台化+尾淡 40%），灌木/碎石/芦苇沿用 p2u 暗斑；shadow.gdshader 增水面裁影（water_mask.r 0.10–0.35）；p2v-m8 harness 复测 6 截图（`validation/godot/p2v-m8/`，含 p2u/p2v/demo 三栏对照），纹理 106.8 MB、稳态 6.67–6.90 ms；布局/精灵未改（862）；水面裁影实测 0 px 变暗；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.28 | 2026-12-17 | §3ac（阴影/p2w）：树类 flip 镜像剪影贴图（-flip.png，光向不变；309/862 个启用）+ 密林重叠软上限（f_i=1/(1+D_i/C_CAP)，C_CAP=1.0、FOOT_R=0.55；离线 max 覆盖 1.984→1.000、>1.0 由 8215 px→0）；p2w-m8 harness 复测 6 截图（`validation/godot/p2w-m8/`，含 p2v/p2w 对照与 flip 离线对照），纹理 107.5 MB、稳态 6.50–6.73 ms；布局/精灵未改（862）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.29 | 2026-12-17 | §3ad（阴影/p2x）：树冠剪影投影加叶簇边缘细节（σ 0.14→0.10×冠幅、smoothstep (0.22,0.95)→(0.24,0.90)；σ .14/.10/.085/.06 阶梯对照后取 .10）；几何/flip 镜像/重叠上限表/tint/z/水面裁影不变；p2x-m8 harness 复测 6 截图（`validation/godot/p2x-m8/`，含 p2w/p2x/demo 三栏与 σ 阶梯），纹理 107.3 MB、稳态 6.43–6.70 ms；布局/精灵未改（862）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.30 | 2026-12-17 | §3ae（水面/p2y）：水面材质探针——程序化无缝水纹贴图 water_detail.png（256²；R 柔和起伏 / G 大块亮区 / B 稀疏碎光），stitch.gdshader 水路段落接入（起伏 ±8%、亮区 mix 0.12、碎光 mix 0.18、岸影 ×0.94、浅滩提亮）；水色常量/mask/阴影/地形/精灵不变；p2y-m8 harness 复测 6 截图（`validation/godot/p2y-m8/`，含 p2x/p2y/demo 三栏与水纹贴图离线对照），纹理 107.7 MB、稳态 6.50–6.73 ms；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.31 | 2026-12-17 | §3af（河岸/p2z）：河岸带探针——stitch.gdshader 水路段落内加程序化岸带：水陆覆盖收窄 smoothstep(0.30,0.70,wa)、湿泥→砂砾窄岸带（断续、复用 water_detail.r 与 detail_soil 颗粒、色 #5D543E→#938362）、水缘淡色细线（断续 ×0.17 → #B3C9CC）；不新增贴图；p2z-m8 harness 复测 6 截图（`validation/godot/p2z-m8/`，含 p2y/p2z/demo 三栏），纹理 107.7 MB、稳态 6.67–6.77 ms；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.32 | 2026-12-17 | §3ag（岸边装饰/p2z2）：成丛芦苇 60 丛 121 株（`l3-reed-cattail-a`/`l3-reed-bundle-a`，丛内距 5–12 px）+ 缩小版岸石 24 个（`l3-rock-scree-3q-b` scale 0.34–0.52）；`m8_shore_decor_p2z2.py`（seed 20261232）追加到 p2r 862 节点后共 1007；布局 `forest-layout-p2z2.json`；p2z2-m8 harness 复测（`validation/godot/p2z2-m8/`，含 p2z/p2z2/demo 三栏），纹理 107.7 MB、稳态 6.47–6.70 ms；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.33 | 2026-12-17 | §3ah（跨河桥/p2z3）：路压水面段换木板桥面占位——12 向圆周（r=30）二阶矩求路切向 + 15° 量化锁定方向；plank 0.42（周期 ~15 px）、seam smoothstep(0.86,0.99)×0.38、木色 (0.43,0.32,0.20)→(0.64,0.51,0.33)、木纹 0.96+0.04·sin、边梁 mix(0.50,1.0,smoothstep(0.10,0.50,wear))；触发 wsub=smoothstep(0.10,0.38,wa_raw)；不改布局/贴图/阴影；p2z3-m8 harness 复测 6 截图（`validation/godot/p2z3-m8/`，含 p2z2/p2z3/demo 三栏），纹理 107.7 MB、稳态 6.47–6.73 ms；无栏杆/桥墩/渡口，参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.34 | 2026-12-17 | §3ai（桥面 v2/p2z4）：细横板 7.4 px、板缝 ×0.20、逐板深浅（0.60 board+0.40 plank）、木色 (0.475,0.395,0.275)→(0.615,0.530,0.375)、边梁/外缘压暗、桥头提亮、水面落影 0.26（偏移 7,3.5 采样 road_mask）；不改布局/贴图/阴影/其他层；p2z4-m8 harness 复测 6 截图（`validation/godot/p2z4-m8/`，含 p2z3/p2z4/demo 三栏），纹理 107.7 MB、稳态 6.47–6.73 ms；无栏杆/桥墩/渡口，参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.35 | 2026-12-17 | §3aj（桥结构/p2z5）：横板 6 px + 逐板 hash 深浅、木色 (0.420,0.355,0.275)→(0.545,0.475,0.375)；两侧栏杆带 wear 0.28–0.70 + 立柱每 14 px；外侧立面压暗 0.45；桥头暗土收口 (0.395,0.345,0.275)×0.75；水面落影偏移 (12,6) 强度 0.34；不改路向/触发/布局/贴图/其他层；p2z5-m8 harness 复测 6 截图（`validation/godot/p2z5-m8/`，含 p2z4/p2z5/demo 三栏），纹理 107.7 MB、稳态 6.47–6.73 ms；无桥墩/独立立体栏杆，参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.36 | 2026-12-17 | §3ak（桥栏杆修正/p2z6）：`rail_fade=smoothstep(0.16,0.50,wsub)` 让栏杆靠岸淡出；立柱改 `post_along×post_across` 外缘小方点（14 px 周期、压暗 0.34）；其他桥面参数不变；p2z6-m8 harness 复测 6 截图（`validation/godot/p2z6-m8/`，含 p2z5/p2z6/demo 三栏与 4× 局部对照），纹理 107.7 MB、稳态 6.53–6.73 ms；仍无真实桥台/桥墩/独立栏杆几何，PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.37 | 2026-12-19 | §3al（土路车辙/p2z7）：普通陆地道路增加双尺度连续路向、法线估宽、低对比双车辙与路心尘土；辙色为 `road*(0.78,0.745,0.665)`、mix 0.22，桥头/超宽路/低各向异性淡出；桥分支与 1007 节点不变；p2z7-m8 harness 复测 6 截图（`validation/godot/p2z7-m8/`，含 p2z6/p2z7 对照与局部放大），纹理 107.7 MB、稳态 6.50–6.77 ms；无中心线/道路 UV/真实车辙贴花，PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.38 | 2026-12-19 | §3am（聚落屋顶/p2z9）：p2z8 AI 房屋单体失败后，保持 p2n 14 栋位置尺寸不变，改为程序化正俯视双坡屋顶（陶瓦/木瓦/茅草、檐口、屋脊、材质行、软阴影、椭圆切线朝向）；p2z9-m8 harness 复测 6 截图（`validation/godot/p2z9-m8/`，含 p2z7/p2z9 对照与 3× 放大），纹理 107.7 MB、稳态 6.50–6.80 ms；布局重叠/院落/正式屋面材质/建筑构件仍 OPEN，PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.2.39 | 2026-12-19 | §3an（聚落布局/p2z10）：新增确定性沿街布局生成器，14 栋随机椭圆改为南弧 8 + 东北弧 4 共 12 栋 OBB；mask 避让道路/田/水、植被净距、门前道路采样、SAT 间距与切线朝向；Godot 读取 `village-layout-p2z10.json`，屋顶绘制不变；p2z10-m8 复测 6 截图（含 p2z9/p2z10 对照、3× 放大、布局预览和 stats），纹理 107.7 MB、稳态 6.47–6.77 ms；院落/入户路径/地块产权/灌木迁移/模拟层数据仍 OPEN | CANDIDATE / PROPOSED |
| 0.2.40 | 2026-12-19 | §3ao（31° 房屋立面/p2z11）：复用 p2z10 布局，新增 `ObliqueHouse` 分层投影，根节点不旋转而由 yaw 计算南/侧立面、山墙、门窗、石基和接触影；p2z11-m8 复测 6 截图（含 p2z10/p2z11 对照、3× 放大和 stats），纹理 107.7 MB、稳态 6.50–6.77 ms；美术比例、材质、LOD、院落构件和真人审核仍 OPEN | CANDIDATE / PROPOSED |
