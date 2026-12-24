# p2z38 统一阴影管线候选 v5：世界相机缩放（zoom）回灌

状态：**CANDIDATE / 探针通过**（真实 M8 布局数据 + M7 代理地形底图，非正式美术资产；未登记 approved / Release）。

## 目的
在 p2z37 v4（真实 M8 1007 植被 + 12 房屋 = 1019 casters、世界 4096×2304、1× 相机）基础上，给 `shadow_sun_pipeline.gd` 增加 **zoom（每世界像素对应的屏幕像素）**，验证 RTS 世界地图真实需要的多档缩放：
1. **0.25× 全图总览**：相机中心 (0,0)、zoom 0.25，视口 1024×576 恰好铺满整张 4096×2304 世界，1019 casters 全部在屏内。
2. **0.5× 村庄 / 河岸中景**：村庄 (-820,-460)、河岸 (120,120)。
3. **1.0× 回归**：与 p2z37 同相机同参数，确认 zoom=1 行为不回退。

## zoom 实现（pipeline v5）
- 新增 `zoom`、`set_zoom(z)`（clamp 0.05–8.0）。
- **dyn 模式（包围盒 + 按需 + 裁剪）**：`shadow_world.position = -camera * zoom`、`shadow_world.scale = (zoom, zoom)`；caster 的 ColorRect 仍用世界坐标 rect 与 `quad_origin`，由父节点缩放投影，因此 shader 内太阳投影仍在世界单位下计算，缩小时不改变影长/方向；裁剪用世界视口 `Rect2(camera, view / zoom)`；composite 的 `camera_offset=camera`、`rect_size=view/zoom`，水面 `world_pos=camera+uv*rect_size`，所以世界坐标水面 mask 在任意 zoom 下都对齐。
- **full 整屏参考模式**：`shadow_world` 不缩放不平移；每个 caster 把根节点与尺度投到屏幕：sprite `root_px=(root-camera)*zoom`、`scale=sc*zoom`；house `root_px=(root-camera)*zoom`、`px_per_unit=HOUSE_K*PX_PER_UNIT_AT_K1*zoom`；quad 仍为 1024×576。
- actor 根节点：`world_root.position=-cam*zoom`、`world_root.scale=(zoom,zoom)`；本探针 actor/地形纹理生成 mipmap 并使用 `LINEAR_WITH_MIPMAPS` 改善缩小时锯齿；阴影 sprite 纹理保持 shader 固定 `filter_linear`（与 p2z35–37 逐位一致）。
- zoom=1 时行为与 p2z37 v4 完全一致（`shadow_world` 位置 `-camera`、scale 1，full 模式不缩放）。

## 场景与数据来源
- 数据与 p2z37 相同：`forest-layout.json`（1007 节点 10 类）+ `village-layout.json`（12 房屋，roof_kind 0:8 / 1:2 / 2:2）；世界原点 (-2048,-1152)、尺寸 4096×2304；地形代理底图为 M7 离线合成 + mask 2× 上采样，水面 mask 为 M7 2048×1152 映射到世界（详见 p2z37 README）。
- 相机（1024×576，相机 top-left = center - (512,288)/zoom）：
  - `overview-z025`：center (0,0)，zoom 0.25，午后与傍晚
  - `village-z050`：center (-820,-460)，zoom 0.5，午后与傍晚
  - `village-z100`：center (-820,-460)，zoom 1.0，午后（回归）
  - `river-z050`：center (120,120)，zoom 0.5，午后（含水面裁影开/关）
- 阴影 META 与 p2z37 相同（conifer-b / bush-d / reed-cattail 为同科代理参数；Hero House 自然尺寸）；三档太阳午后 az27/elev54、正午 az65/elev72、傍晚 az14/elev44。

## 性能结果（1024×576，vsync off，20 帧预热 + 90 帧计时，午后 az27/elev54）
| 场景 / 模式 | zoom | 世界视口 | casters | 可见 / 裁剪 | 阴影矩形面积 | 平均帧 | p95 | draw calls |
|---|---|---|---|---|---|---|---|---|
| overview full 整屏参考 | 0.25 | 4096×2304 | 1019 | 1019 / 0 | 601.031 Mpx | 24.23 ms | 24.45 ms | 1676 |
| **overview dyn + 按需 + 裁剪（静态）** | 0.25 | 4096×2304 | 1019 | 1019 / 0 | 5.881 Mpx | **0.50 ms** | 2.22 ms | 657 |
| village-z050 full 整屏参考 | 0.50 | 2048×1152 | 1019 | 1019 / 0 | 601.031 Mpx | 23.97 ms | 24.08 ms | 1197 |
| **village-z050 dyn + 按需 + 裁剪（静态）** | 0.50 | 2048×1152 | 1019 | 324 / 695 | 1.607 Mpx | **0.49 ms** | 2.61 ms | 178 |
| village-z100 full 整屏参考 | 1.00 | 1024×576 | 1019 | 1019 / 0 | 601.031 Mpx | 23.86 ms | 23.99 ms | 1061 |
| **village-z100 dyn + 按需 + 裁剪（静态）** | 1.00 | 1024×576 | 1019 | 67 / 952 | 0.261 Mpx | **0.47 ms** | 2.37 ms | 42 |
| river-z050 dyn + 按需 + 裁剪（静态） | 0.50 | 2048×1152 | 1019 | 304 / 715 | 1.550 Mpx | **0.48 ms** | 2.33 ms | 163 |

- 三档 zoom 下静态按需渲染均在 **0.47–0.50 ms**（≈2000–2130 FPS）；full 参考约 24 ms。dyn 相对 full 的加速来自包围盒 + 按需，而非缩放下重绘；zoom 0.25 虽 1019 个 caster 全可见，矩形面积也仅 5.881 Mpx（0.0625 倍屏幕面积），仍为 0.50 ms。
- **0.5× 村庄 60 帧连续平移**（每帧世界中心 +(12,-6)，屏幕 +(6,-3)，`set_camera` + actor 根节点 + 按需重绘一帧）：平均 **1.89 ms/帧**，p95 2.36 ms；`set_camera()` CPU 平均 **0.99 ms**（1019 caster 求交）；可见 263–340 个。
- **0.25× 全图切太阳（1019 casters 全可见，午后↔傍晚 12 次）**：`set_sun()` CPU 平均 **4.34 ms**（最大 4.71 ms），含重绘一帧端到端平均 **7.92 ms**（最大 8.46 ms）。较 1× 的 2.63 ms 高，因为 1019 个包围盒尺寸随 zoom 无关仍需逐个重算（O(N)）且全部可见 quad 重绘；切换太阳是低频事件，当前可接受，数万 caster 仍需空间索引/分块。

## 像素等价（同一相机/zoom：full 整屏参考 vs dyn 包围盒 + 按需 + 裁剪）
| 场景 | 差异像素 | 占比 | 通道差>2 | 最大通道差 | 平均差（max 通道） |
|---|---|---|---|---|---|
| overview 0.25 午后（1019 全可见） | 74 | 0.0125% | 1 | 4 | 1.14 |
| overview 0.25 傍晚 | 104 | 0.0176% | 3 | 4 | 1.12 |
| village 0.50 午后 | 48 | 0.0081% | 3 | 3 | 1.19 |
| village 0.50 傍晚 | 42 | 0.0071% | 0 | 1 | 1.00 |
| village 1.00 午后（回归） | 9 | 0.0015% | 0 | 1 | 1.00 |
| river 0.50 午后 | 58 | 0.0098% | 3 | 3 | 1.16 |
| 平移终点（0.50） | 26 | 0.0044% | 0 | 1 | 1.00 |

- 所有缩放场景差异 ≤0.018%、最大通道差 ≤4/255，均在软边/亚像素插值量级；无阴影错位、裁边或缩放比例错误。1× 回归 9 px（最大 1）与 p2z37 一致。

## 世界水面 mask 裁影验证（zoom 下）
- river-z050（0.5×）午后同相机 `water_cut ON` vs `OFF`：**2098 像素变化（0.3557%）**，通道差>2 的 1349 像素，最大 55，mean(max) 18.56，bbox x∈[231,706]、y∈[20,563]。
- overview-z025（0.25× 全图）午后 ON vs OFF：**1761 像素变化（0.2986%）**，>2 的 1219 像素，最大 60，mean(max) 19.01，bbox x∈[363,639]、y∈[0,575]（整张地图内的河段/池塘都被正确裁剪）。
- 视觉对照 `p2z38-water-cut-sheet.png`：0.5× 河面树影被裁、岸上保留；0.25× 全图河网与池塘上的树影同样被裁。说明 composite 的 `rect_size=view/zoom` 与 `camera_offset` 在世界空间下换算正确，不是屏幕贴图错位。

## 结论
`shadow_sun_pipeline.gd` v5（p2z37 v4 + zoom）在真实 M8 1019 casters 上通过 0.25× 全图总览 / 0.5× 村庄·河岸中景 / 1.0× 回归三档缩放验证：静态 0.47–0.50 ms，0.5× 平移 1.89 ms/帧，0.25× 全图切太阳 CPU 4.34 ms + 端到端 7.92 ms；full vs dyn 差异 ≤0.018%（最大通道差 4）；世界水面 mask 在缩放后仍对齐裁影。具备把该管线接入 Godot 世界地图渲染层（相机/缩放驱动阴影）做下一步实装验证的基础。

## 产物
- harness：`harness/godot-harness-p2z38-zoom-world/`（`shadow_sun_pipeline.gd` v5、`main.gd`、5 个 shader、M8 `forest-layout.json` / `village-layout.json`、18 张纹理、`shots/` 16 张截图 + `p2z38-perf-results.json`）
- 归档：`validation/buildings-p2z38-zoom-world/`（本 README、16 张截图、`p2z38-overview-sheet.png`、`p2z38-zoom-scenes-sheet.png`、`p2z38-water-cut-sheet.png`、`p2z38-equivalence.json`、`p2z38-perf-results.json`、`p2z38-evidence-manifest.json`）
- 脚本：`harness/p2z38_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
$proj = "$pilot\harness\godot-harness-p2z38-zoom-world"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z38_review_sheet.py"
```

## 限制 / 未决
- 地形是 M7 离线合成 + mask 代理底图，非 M8 原始 stitch 输出；actor 在 0.5×/0.25× 下按 mipmap 缩小显示（本探针加了 mipmap），真实游戏可能按 zoom 切换更粗 LOD 精灵，未做。
- 阴影覆盖缓冲仍是 1024×576 屏幕分辨率：0.25× 全图时世界 4 px 对应 1 屏幕 px，阴影精度为 1/4 世界像素；若需要高分辨率总览截图需另做超采样，实时游戏画面按屏幕分辨率属正常口径。
- conifer-b / bush-d / reed-cattail 阴影 META 为同科代理参数；Hero House 自然尺寸小于 p2z10 房屋 footprint。
- `set_camera()` / `set_sun()` 仍 O(N) 遍历 1019 caster（0.5× 平移 CPU 0.99 ms；切太阳 CPU 4.34 ms）；数万 caster 需要空间索引/分块。
- 动态增删 caster API 未做；actor `flip_h` 与阴影 `flip_x` 镜像轴口径仍未统一。
- 树/灌木/岩石仍为 31° 候选精灵，是否统一 40° 仍未定；p2z34 / p2z35 / p2z36 / p2z37 / p2z38 均尚未提交（等待“提交”指令）。