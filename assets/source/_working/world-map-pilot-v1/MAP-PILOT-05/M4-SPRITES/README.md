# M4 L3 装饰精灵第一批：俯视散树 / 林团 / 灌木（CANDIDATE）

**状态：** CANDIDATE / PROPOSED。用文生图模型（豆包图像生成 Seedream，透明底）一次性生成 4 张正俯视 2D 树冠候选，经「去空边 → 居中方形 → 预乘 alpha Lanczos 重采样 → 暖色校正」后处理成游戏尺寸精灵，叠到 M7 草/土/岩整图上，在 Godot 内按 §6.3.1 比例基线（zoom 1.0 = max zoom-in，1 世界 px = 1 屏幕 px）出截图对照 demo 观感。AI 输出仅为候选，不是正式资产；未登记 manifest，未通过真人美术/法务审核。

## 1. 精灵清单

| ID | 角色 | 生成源文件（`downloads/`） | 源尺寸 | 游戏树冠 px | 游戏画布 px | 来源 | 许可 |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| `l3-tree-broadleaf-a` | 阔叶树冠 A（浅色带小白花） | `gen-tree-broadleaf-a.png` | 1536² | 56 | 61 | AI 生成（豆包 Seedream 5.5，提示词见 §2） | 生成服务条款，待真人/法务复核；**不含**第三方训练素材声明 |
| `l3-tree-broadleaf-b` | 阔叶树冠 B（深绿交错，层次多） | `gen-tree-broadleaf-b.png` | 1536² | 56 | 61 | 同上 | 同上 |
| `l3-forest-cluster-c` | 林团 C（3–4 树冠叠压小树丛） | `gen-forest-cluster-c.png` | 1536² | 132 | 143 | 同上 | 同上 |
| `l3-bush-cluster-d` | 灌木 / 小树丛 D（带橙黄果点） | `gen-bush-cluster-d.png` | 1536² | 34 | 37 | 同上 | 同上 |

源文件全部为 RGBA 真透明底（alpha 0–255，透明区占比 0.45–0.61），**无第三方 CC0 素材**；与前三批 CC0 地表贴图的许可口径不同，本批为 AI 生成物，商用归属与登记口径需真人/法务确认。源 SHA-256 与统计见 `validation/m4-sprite-prep-stats.json`。

尺寸依据：`docs/art-direction/world-map-pipeline-standard-v1.0.md` §6.3.1 —— 树冠 44–60 屏幕 px @ max zoom-in（取 56）、林团为多树冠合并（132）、灌木（34）。

## 2. 候选生成提示词（PROPOSED，未登记 `manifests/prompts.yaml`）

- 阔叶树冠 A：正俯视（top-down）单棵阔叶树冠精灵，奇幻策略游戏地图美术风格，手绘厚涂，暖橄榄绿叶簇，明暗层次清晰，树冠外轮廓自然不规则、近似圆形，不露树干，透明背景，孤立主体居中，不烘焙地面投影
- 阔叶树冠 B：正俯视（top-down）单棵阔叶树冠精灵，奇幻策略游戏地图美术风格，手绘厚涂，偏深绿与黄绿交错的叶团，冠幅饱满紧凑，外轮廓自然不规则，不露树干，透明背景，孤立主体居中，不烘焙地面投影
- 林团 C：正俯视（top-down）林团精灵：三四棵树冠相互叠压形成的小片树丛，奇幻策略游戏地图美术，手绘厚涂，深浅绿色分层、边缘有自然缺口，不露树干，透明背景，孤立主体居中，不烘焙地面投影
- 灌木 D：正俯视（top-down）单丛灌木/小树冠精灵，奇幻策略游戏地图美术，手绘厚涂，黄绿色小团簇，外轮廓自然不规则，透明背景，孤立主体居中，不烘焙地面投影

## 3. 后处理（`../harness/m4_sprite_prep.py`，确定性）

1. 读入 RGBA；`alpha>24` 求 bbox 去空边；居中放入方形画布（树冠占画布 92%）；
2. **预乘 alpha** 后 Lanczos 缩至 512² 母版（`<name>-master-512.png`），再缩至目标游戏画布（`<name>-game-<crown>px.png`）；未预乘直接缩会在透明边缘带白/黑晕；
3. 暖色校正变体（`-game-<crown>px-warm.png`，送入 harness 的版本）：RGB × [1.10, 1.03, 0.86]。原因：裸色变体偏蓝青，与草地黄绿口径冲突（见 §5）；
4. 统计：树冠区 H/S/V（母版）与暖色变体 H/S/V、alpha 覆盖、bbox、源 SHA-256 → `validation/m4-sprite-prep-stats.json`；
5. 对照表 `validation/m4-sprites-sheet.png`（暖色变体，游戏尺寸 2× 最近邻，叠草地均色底）。

## 4. 引擎内拼接验证（`../harness/godot-harness-m4/`；工程 `D:\kudi-godot\map-pilot05-m4-harness`）

- 结构：M7 三地形单 Shader ColorRect（4096×2304）+ 52 个精灵节点（每节点 = 投影 Sprite2D + 本体 Sprite2D）；z 排序按世界 y（`z_index = int(y) + 1500`，限域 ±4096）；本体随机旋转 0–360°、缩放 0.92–1.10、flip、±2–6% 明度/色偏扰动（seed 20261221）；投影为引擎侧统一偏移 (4,6)（林团 (7,10)）、色 `(0.05,0.08,0.04,0.32)`，**不烘焙进精灵**；
- 放置（PROPOSED 占位，真实位置应由地形/森林分布层输出）：林带 A `@(-160,-70)` 半径 (235,130)：树 26 / 林团 6（半径 200×110，互相叠压）/ 灌木 12；边界林带 B `@(-90,190)` 半径 (120,60)：树 5 / 灌木 3；
- 纹理载入：`Image.load_from_file` → `convert(FORMAT_RGBA8)` → `generate_mipmaps`，Sprite2D `TEXTURE_FILTER_LINEAR_WITH_MIPMAPS`（zoom 0.25/0.5 缩小依赖 mipmap）。

| 截图（`../validation/godot/m4-sprites/`） | zoom | 含义 | 画面 luma mean / sd |
| ---- | ---- | ---- | ---- |
| `m4-map-fit.png` | 0.25 | 整张世界地图适配视口（树 ≈ 14 px，读作林带小斑） | 0.5039 / 0.1230 |
| `m4-out-2x.png` | 0.50 | 拉远 2×（林带成片可辨，树冠 ≈ 28 px） | 0.4903 / 0.1152 |
| `m4-maxzoom-grass.png` | 1.00 | **max zoom-in**：林带 A（树冠 56 px、林团 132 px、灌木 34 px） | 0.4819 / 0.1283 |
| `m4-maxzoom-soil-boundary.png` | 1.00 | max zoom-in：草↔土边界外沿林带 B | 0.4800 / 0.1114 |

- 运行计数：draw call **53**（1 地形 + 52 节点×2；边界视野 36），纹理显存 **56,732,672 B**（+2.24 MB：4 张精灵带 mipmap），稳态帧时间 **6.47–6.77 ms**（首 shot 8.07 ms 冷启动）；M7 基线 1 / 54,493,184 B / 6.5–6.7 ms。未合批，量级可接受。
- 目检（对照 demo 参考图，仅作配色/比例参考）：
  - **比例成立**：zoom 1.0 下 56 px 树冠 ≈ 屏宽 5.5%，落在 §6.3.1 的 44–60 px 区间；林团 132 px ≈ 12.9%；灌木 34 px 作为过渡点缀不抢眼；
  - **成林读感**：第一版 3 个林团 + 15 树稀疏散布，在 zoom 0.5 读作「零散灌木球」；改为 6 个林团互相叠压 + 26 树 + 12 灌木后，三档缩放均读作连片林地；
  - **色板**：裸色变体树冠 H 均值 77–118（A 77 / B 96 / C 118 / D 89），偏蓝青阴影，与草地黄绿口径冲突；暖色校正后 H 均值整体向黄绿方向移动 8–17°（A 66 / B 84 / C 101 / D 76），林冠与草地的色相差收窄，融合度明显改善；深色叶团仍略偏冷，待美术定版；
  - **投影**：引擎侧统一投影（光左上 → 影右下）对树冠立体感与可读性提升明显，应写入精灵渲染契约（不烘焙）；
  - **仍与 demo 有差距**：森林面积与连续带规模远小于 demo；无阔叶/针叶/灌木等多树种轮廓变化（4 个模板旋转+缩放+色偏，近看重复感尚可接受，成规模需扩充 8–12 模板）；无秋色/花树变体；缺 L4 水系/岸线、L5 道路/聚落、麦田田块；草地当前偏黄、高频噪点较强（M1 既有 OPEN）。

## 5. 未完成与 OPEN

- 精灵为 AI 生成候选，许可/商用口径（服务条款、训练素材）待真人/法务复核；未登记 `manifests/assets.yaml`，未通过真人美术双审核；
- 生成模型/版本/seed 未记录到模型清单（文生图工具不暴露 seed），登记时须标「待补」；
- 模板数量（4）不足以支撑整图森林规模；树种目录（阔叶/针叶/混交）、季节变体仍 OPEN（VIS-017 / 5.30 / 5.31）；
- 未做 Y-sort 与地形遮挡以外的高级排序（如高度分层）、未做风动/摇摆、未做 LOD 精灵切换；
- 放置位置为 PROPOSED 占位；真实森林分布应由程序化地形层（分区 + 森林密度栅格）输出；
- 未做 `.import` 压缩/图集（AtlasTexture）/批量合批，draw call 53 未优化；
- 草地↔森林底部过渡（林下阴影/落叶层）未做。

## 6. P2 3/4 鸟瞰视角树候选（2026-12-16，CANDIDATE）

依据标准 §6.3.1「相机视角」：demo 偏离垂直约 31° 的 3/4 鸟瞰，树冠南侧应露出短树干。本批为视角探针，不改现有 10 个俯视模板。

- 生成：Seedream 透明底 1536²；候选 A 树冠混入人脸（树妖）已作废不入档；采用 B（深绿交错）、C（浅暖橄榄黄绿）两个阔叶，`downloads/gen-tree-broadleaf-3q-b.png`、`gen-tree-broadleaf-3q-c.png`。
- 后处理：`../harness/p2_tree_persp_prep.py` 复用 M4 去空边/预乘 alpha/暖色校正流程，产出 `validation/l3-tree-broadleaf-3q-b-master-512.png`、`-game-64px-warm.png`，`l3-tree-broadleaf-3q-c-*`（68px）；统计 `validation/p2-tree-persp-prep-stats.json`；离线对照表 `validation/p2-tree-persp-compare-sheet.png`（上排旧俯视 A/B，下排新 3/4 B/C）。
- 引擎对照：harness `D:\kudi-godot\map-pilot05-p2-tree-persp-harness`（4 节点静态布局：旧 A/B vs 新 B/C 并排，阴影沿用 P1c 左上光右下影；快照 `../harness/godot-harness-p2-tree-persp/`）；截图 `../validation/godot/p2-tree-persp/p2-tree-persp-engine-compare.png`，统计 `p2-tree-persp-godot-stats.json`（placed 4、draw call 5、纹理 77.3 MB、8.03 ms）。
- 目检：新候选南侧露短树干、冠形有体积厚度；与 demo 3/4 口径方向一致。**OPEN**：树干长度/粗细是否合适待美术；3/4 树冠在俯视方格地图上的落地偏移、南北朝向一致性未测；针叶/林团/灌木是否同步改视角未决；AI 生成无 seed、许可口径待真人/法务复核。
- 整林复测（2026-12-16）：两个候选已接入 M8 现役布局做混排探针（1/3 阔叶替换，rot=0 朝南），见 `../M8-FOREST/README.md` §3g 与 `../validation/godot/p2-m8/`。
- 锚点校准（2026-12-16）：contact 距画布中心 31 px，着地锚点口径 CONFIRMED，见 `../M8-FOREST/README.md` §3h 与 `../validation/godot/p2-anchor/`。

## 6b. P2b 第二批 3/4 候选：针叶 A/B、林团 C、灌木 E（2026-12-16，CANDIDATE）

- Seedream 透明底 1536² 生成 4 张：`l3-tree-conifer-3q-a`（深翠绿松/杉，冠 64）、`l3-tree-conifer-3q-b`（偏黄绿云杉，冠 60）、`l3-forest-cluster-3q-c`（多冠叠压林团，冠 144）、`l3-bush-3q-e`（低矮橄榄绿灌木，冠 32）。后处理 `../harness/p2b_persp_prep.py`；统计 `validation/p2b-tree-persp-prep-stats.json`；对照表 `p2b-tree-persp-compare-sheet.png`。4 张 V_mean<0.34，均经暖色校正后 gamma 0.84 提亮暗部。
- 已接入 M8 全林探针（464 个 3q 节点），见 `../M8-FOREST/README.md` §3i 与 `../validation/godot/p2b-m8/`。OPEN：灌木 D（果点）、岩石堆 F 未出 3/4 版本；AI 无 seed、许可待真人/法务复核。

## 6c. P2c 第三批 3/4 候选：灌木 D、岩石堆 F（2026-12-16，CANDIDATE）

- Seedream 透明底 1536² 生成 2 张：`l3-bush-3q-d`（橄榄绿叶团 + 橙黄果点，冠 36，暖色 + gamma 0.84）、`l3-rock-pile-3q-f`（暖灰褐磐石小堆带苔斑，冠 50，raw 不做暖色校正）。后处理 `../harness/p2c_persp_prep.py`；统计 `validation/p2c-tree-persp-prep-stats.json`；对照表 `p2c-tree-persp-compare-sheet.png`。
- 已接入 M8 全林收尾探针（590 个 3q 节点），见 `../M8-FOREST/README.md` §3j 与 `../validation/godot/p2c-m8/`。OPEN：180 棵阔叶仍俯视；AI 无 seed、许可待真人/法务复核。

## 6d. P2d 阔叶全量 3/4 化（2026-12-16，CANDIDATE）

- 不新生成精灵：剩余 180 棵俯视阔叶在布局层全部映射到现有 `l3-tree-broadleaf-3q-b / 3q-c` 轮询；770 节点全部 3/4、无俯视残留。接入记录见 `../M8-FOREST/README.md` §3k 与 `../validation/godot/p2d-m8/`。OPEN：contact 锚点下间距抽稀复核；AI 无 seed、许可待真人/法务复核。

## 6e. P2e 磐石堆重做：零碎小碎石候选（2026-12-16，CANDIDATE）

- 旧 `l3-rock-pile-3q-f` 磐石块石过大，用户要求改为零碎小碎石、不出现巨石。Seedream 透明底 1536² 生成 2 张：`l3-rock-scree-3q-a`（暖灰褐圆钝小碎石+细砾）、`l3-rock-scree-3q-b`（中性冷灰多角碎石+细砾）；raw 口径不做暖色校正。后处理 `../harness/p2e_scree_prep.py`；统计 `validation/p2e-rock-scree-prep-stats.json`；对照表 `p2e-rock-scree-compare-sheet.png`。
- 采用冷灰 B 接入 M8（7 节点），暖褐 A 保留为未采用候选；旧磐石版保留不删。接入记录见 `../M8-FOREST/README.md` §3l 与 `../validation/godot/p2e-m8/`。OPEN：扁平碎石专属阴影口径待美术；AI 无 seed、许可待真人/法务复核。

## 7. 记录

| 版本 | 日期 | 内容 | 状态 |
| ---- | ---- | ---- | ---- |
| 0.1.0 | 2026-12-16 | 初版：4 个透明底俯视精灵（豆包 Seedream）→ 预乘 alpha 母版/游戏尺寸 + 暖色变体 → M7 整图引擎叠加（52 节点，draw call 53，56.7MB，6.5–6.8ms），4 张截图 + 2 张对照表 | CANDIDATE / PROPOSED |
| 0.2.0 | 2026-12-16 | 模板池扩到 10 个（+针叶 A/B、阔叶 C/D、灌木 E、岩石堆 F）；`m4_sprite_prep.py` 对暗色模板（V<0.34）追加 gamma 0.84 暗部提亮；`-warm` 变体与 `m4-sprite-prep-stats.json` 已按 10 模板重生成（`m4-sprites-sheet.png` 为旧 4 模板表，现行总表见 `../validation/godot/m8-forest/m8-sprites-sheet-10.png`）；后续整图分布与引擎验证见 [../M8-FOREST/README.md](../M8-FOREST/README.md) | CANDIDATE / PROPOSED |
| 0.3.0 | 2026-12-16 | §6（P2）：31° 3/4 鸟瞰树视角探针，2 个阔叶候选（3q-b/3q-c，南侧露树干）；离线对照表 + 4 节点静态引擎对照 harness 归档；旧俯视模板保留不动 | CANDIDATE / PROPOSED |
| 0.4.0 | 2026-12-16 | §6b（P2b）：第二批 3/4 候选针叶 A/B、林团 C、灌木 E；4 张暖色 + gamma 0.84 提亮；接入 M8 全林探针（464 个 3q 节点），见 §3i | CANDIDATE / PROPOSED |
| 0.5.0 | 2026-12-16 | §6c（P2c）：第三批 3/4 候选灌木 D、岩石堆 F（岩石 raw）；接入 M8 收尾探针（590 个 3q 节点），见 §3j | CANDIDATE / PROPOSED |
| 0.6.0 | 2026-12-16 | §6d（P2d）：剩余俯视阔叶全量映射现有 3q-b/c，770 节点全部 3/4、无俯视残留；接入 M8 探针，见 §3k | CANDIDATE / PROPOSED |
| 0.7.0 | 2026-12-16 | §6e（P2e）：磐石堆重做零碎小碎石候选 A/B（raw），采用冷灰 B 接入 M8 7 节点；旧磐石版保留，见 §3l | CANDIDATE / PROPOSED |