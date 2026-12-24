# p2z37 统一阴影管线候选 v4：真实 M8 布局全图回灌（1007 植被 + 12 房屋）

状态：**CANDIDATE / 探针通过**（真实 M8 布局数据 + 代理地形底图，非正式美术资产；未登记 approved / Release）。

## 目的
把 p2z36 的世界坐标阴影管线（精确包围盒 + `UPDATE_ONCE` 按需重绘 + 世界相机 + 视口裁剪）首次放到 **MAP-PILOT-05 现存的真实 M8 全图布局**上做 1× 尺寸回灌，验证三件事：
1. **统一太阳阴影覆盖整张真实 M8 地图**：`M8-FOREST/validation/forest-layout-p2z2.json` 的 1007 个植被节点（10 类）+ `M8-FOREST/validation/village-layout-p2z10.json` 的 12 栋村庄房屋，共 **1019 casters**，世界 4096×2304。
2. **世界坐标水面 mask**：给 `shadow_composite.gdshader` 增加 `camera_offset / water_world_origin / water_world_size` uniform，把 M7 的 2048×1152 水面 mask 映射到世界 `[-2048,-1152]+[4096,2304]`，相机平移后河流/池塘裁影仍对齐（默认参数与 p2z31–p2z36 屏幕空间行为逐位一致）。
3. **真实布局下的性能与等价**：对比 full 整屏参考 vs dyn 包围盒+裁剪的帧时间、矩形面积、draw calls；60 帧真实相机平移；1019 casters 动态切太阳成本；full vs dyn 逐像素差。

## 场景与数据来源
- 布局：`forest-layout.json` = `M8-FOREST/validation/forest-layout-p2z2.json`（1007 节点：阔叶 b 173 / 阔叶 c 175 / 针叶 a 97 / 针叶 b 79 / 林团 c 44 / 灌木 e 97 / 灌木 d 70 / 岩石 b 31 / 芦苇 bundle 143 / 香蒲 98）；`village-layout.json` = `M8-FOREST/validation/village-layout-p2z10.json`（12 房屋，`roof_kind` 0→plaster-tile 8 栋、1→timber-thatch 2 栋、2→stone-shingle 2 栋）。
- 相机（1024×576，1 world px = 1 screen px）：village(-820,-460)、river-bank(120,120)、field-upper(-1460,-760)、forest-east(600,150)。
- 地形代理底图：`M7-STITCH/validation/stitch-offline-composite-2048x1152.png` + 同目录 water/road/field mask 离线叠加（水面 alpha 使用与阴影裁水一致的 `smoothstep(0.10,0.35,wet)`），再 LANCZOS 2× 上采样到 4096×2304。**不是** M8 原始 stitch shader 输出，只用于阴影/水面裁影回灌验证，不作为画面验收底图。
- 水面 mask：`M7-STITCH/validation/water-mask-2048x1152.png`，通过 `set_water_world(origin=(-2048,-1152), size=(4096,2304))` 映射。
- 说明：`l3-tree-conifer-3q-b`、`l3-bush-3q-d`、`l3-reed-cattail-a` 此前没有单独定版阴影 META，本探针用同科参数代理（针叶 b 用针叶 a 的 0.95/0.12/0.30/0.34/0.10 + 来自 p2z10 的锚点 (1.6,-28.5)；灌木 d 用灌木 e 的 0.62/0.18/0.20/0.12/0.03 + 锚点 (0.1,-13.5)；香蒲用芦苇 bundle 的 0.62/0.18/0.20/0.12/0.03 + 锚点 (0,0)）；Hero House 用 p2z29 去影图自然尺寸（比 p2z10 的 39×33 px 占位 footprint 偏小）。二者都是本轮回灌限制，不代表最终定版。

## 性能结果（1024×576，vsync off，20 帧预热 + 90 帧计时，午后 az27/elev54）
| 场景 / 模式 | casters | 可见 / 裁剪 | 阴影矩形面积 | 平均帧 | p95 | FPS | draw calls |
|---|---|---|---|---|---|---|---|
| village full 整屏参考 | 1019 | 1019 / 0 | 601.031 Mpx | 24.10 ms | 25.83 ms | 41.5 | 1061 |
| **village dyn + 按需 + 裁剪（静态）** | 1019 | 67 / 952 | 0.261 Mpx | **0.47 ms** | 2.37 ms | 2108.4 | 42 |
| **river-bank dyn + 按需 + 裁剪** | 1019 | 122 / 897 | 0.598 Mpx | **0.58 ms** | 2.68 ms | 1738.6 | 71 |
| village dyn 每帧重绘 + 裁剪 | 1019 | 67 / 952 | 0.261 Mpx | 0.52 ms | 2.42 ms | 1936.9 | 109 |
| village dyn 每帧重绘 + 关闭裁剪 | 1019 | 1019 / 0 | 5.881 Mpx | 0.54 ms | 2.45 ms | 1843.8 | 110 |

- 从 full 整屏 24.10 ms 降到按需 dyn **0.47 ms**（约 51×）；阴影矩形面积 601.0 → 0.26 Mpx（村内视口覆盖 67 个 caster 包围盒；river-bank 122 个 0.598 Mpx）。
- 裁剪开关帧时间差异仍很小（0.52 vs 0.54 ms）：Godot 渲染器自身剔除视口外 CanvasItem；手工裁剪的价值是可见统计、跳过不可见 caster 写入，以及后续 LOD/空间索引的基础（与 p2z35/36 结论一致，不夸大）。
- **60 帧连续平移相机**（每帧中心 +(6,-3)，总位移 (360,-180)，`set_camera` + actor 根节点 + 重绘一帧）：平均 **1.27 ms/帧**，p95 1.78 ms，最大 2.55 ms（≈785 FPS）；`set_camera()` CPU 平均 0.80 ms（最大 1.36 ms，1019 caster 求交）；可见 67–122 个。
- **动态切太阳（1019 casters，午后↔傍晚交替 12 次）**：`set_sun()` CPU 平均 **2.63 ms**（最大 3.07 ms），含重绘一帧端到端平均 **4.53 ms**（最大 5.70 ms）。仍是 O(N) 遍历全部 caster，数万 caster 需要空间网格/分块。

## 像素等价（full 整屏参考 vs dyn 包围盒 + 按需 + 裁剪）
| 场景 | 差异像素 | 占比 | 通道差>2 | 最大通道差 | 平均差（max 通道） |
|---|---|---|---|---|---|
| village 午后 | 10 | 0.0017% | 0 | 1 | 1.00 |
| village 正午 | 1 | 0.0002% | 0 | 1 | 1.00 |
| village 傍晚 | 6 | 0.0010% | 0 | 1 | 1.00 |
| river-bank 午后 | 326 | 0.0553% | 38 | 5 | 1.45 |
| river-bank 傍晚 | 207 | 0.0351% | 26 | 5 | 1.53 |
| field-upper 午后 | 9 | 0.0015% | 0 | 1 | 1.00 |
| forest-east 午后 | 268 | 0.0454% | 29 | 5 | 1.43 |
| 平移终点 (-460,-640) | 33 | 0.0056% | 2 | 4 | 1.33 |

- 残余全部在软边/分数像素插值量级（最大 5/255），无裁边、无方向/长度偏差；村庄视口最干净（≤10 px，最大 1）。

## 世界水面 mask 裁影验证
- river-bank 午后同相机对比 `water_cut ON` vs `OFF`：**5566 像素变化（0.9437%）**，其中通道差>2 的 3684 像素，最大 59，mean(max) 20.68，差异包围盒 x∈[0,901]、y∈[3,575]（贯穿视口内河段）。
- 视觉对照见 `p2z37-water-cut-sheet.png`：河面上的树影被裁掉、岸上阴影保留；说明世界坐标水面 mask 映射与相机 `camera_offset` 对齐正确，不是屏幕贴图错位。

## 结论
`shadow_sun_pipeline.gd` v4（p2z36 v3 + 世界空间水面 mask）已在真实 M8 1007 植被 + 12 房屋布局上以 1× 尺寸回灌通过：静态 0.47 ms、122 可见 caster 视口 0.58 ms、60 帧平移 1.27 ms/帧、1019 casters 切太阳 2.63 ms CPU；full vs dyn 差异 ≤0.06%，水面裁影对齐。具备把该管线接到 Godot 地图渲染层做下一步实装验证的基础。

## 产物
- harness：`harness/godot-harness-p2z37-m8-backfill/`（`shadow_sun_pipeline.gd` v4、`main.gd`、`shadow_composite.gdshader` 世界水面 mask、其余 4 个 shader、M8 `forest-layout.json` / `village-layout.json`、18 张纹理（含 4096×2304 terrain proxy 与 2048×1152 water mask）、`shots/` 17 张截图 + `p2z37-perf-results.json`）
- 归档：`validation/buildings-p2z37-m8-backfill/`（本 README、17 张截图、`p2z37-village-sun-sheet.png`、`p2z37-cameras-sheet.png`、`p2z37-water-cut-sheet.png`、`p2z37-equivalence.json`、`p2z37-perf-results.json`、`p2z37-evidence-manifest.json`）
- 脚本：`harness/p2z37_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
$proj = "$pilot\harness\godot-harness-p2z37-m8-backfill"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z37_review_sheet.py"
```

## 限制 / 未决
- 地形是 M7 离线合成 + mask 叠加代理，不是 M8 原始 stitch shader（该 harness 旧路径依赖 `D:/kudi-godot`，本机不存在）；本轮只为验证阴影/水面裁影运行时，不做地形画面验收。
- conifer-b / bush-d / reed-cattail 的阴影 META 为同科代理参数；Hero House 自然尺寸小于 p2z10 房屋 footprint，仅验证位置与太阳一致性。
- `set_camera()` / `set_sun()` 仍是 O(N) 遍历 1019 caster（0.80 ms / 2.63 ms）；数万 caster 需要空间索引/分块。
- 仅验证 1× 最大放大视角；缩小（zoom < 1）下的阴影分辨率/屏幕世界映射尚未做。
- 动态增删 caster API 未做；actor 可视精灵与阴影的 `flip_x`/`flip_h` 镜像轴不一致仍未统一（沿用 p2z36 口径）。
- 树/灌木/岩石仍为 31° 候选精灵，是否统一 40° 仍未定；p2z34 / p2z35 / p2z36 / p2z37 均尚未提交（等待“提交”指令）。