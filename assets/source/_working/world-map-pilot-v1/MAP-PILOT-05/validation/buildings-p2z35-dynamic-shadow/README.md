# p2z35 统一太阳阴影管线候选 v2（动态包围盒 + 按需离屏重绘）

状态：**CANDIDATE / 探针通过**（合成测试场景，非美术资产；未登记正式资产）。

## 目的
把 p2z34 的包围盒优化从“固定太阳的探针”推进到可复用模块 `shadow_sun_pipeline.gd`：
- 每个 caster 的阴影矩形不再用固定启发式（p2z34 的 `c = centroid` 近似，换太阳/大角度时可能裁边），而是按**当前太阳**（az/elev）对覆盖率函数做**精确保守支撑域**推导：精灵 = 全 alpha 支持包围盒 → 经剪切/压缩映射后的屏幕支撑域 + 9-tap 模糊半径 `r`；房屋 = 旋转 SDF AABB ∪ 接触/投射双偏移层 + feather 噪声余量。
- `set_sun(az, elev)` 一次调用即可重算所有 caster 的 shader uniform（shear / sun_dir / contact_len / cast_len）与 ColorRect 位置尺寸；支持精灵 `scale` 与 `flip_x`。
- 按需更新：SubViewport 默认 `UPDATE_ONCE`，阴影缓冲只在太阳/场景变化时重绘一帧，静态时完全休眠（`UPDATE_DISABLED`），每帧只剩 1 次合成。

## 验证场景
1. **村庄 1×**（继承 p2z32：10 栋去影 Hero House 环形聚落 + 12 个 M4 精灵，1024×576，水面裁影 ON）。
2. **dense-600**（继承 p2z34：600 个 1× 地图尺度精灵 + 10 栋房屋，满屏压力场景，水面裁影 OFF）。
- 三档太阳：午后 az27/elev54、正午 az65/elev72、傍晚 az14/elev44。
- 对照：同一 `shadow_sun_pipeline.gd` 切到 `use_bbox=false` 的整屏 quad 版本（与 p2z31 数学一致）。

## 像素等价（整屏 full vs 动态 bbox，同太阳同帧逐像素）
| 场景 | 太阳 | 差异像素 | 占全图 | 最大通道差 | 平均差 |
|---|---|---|---|---|---|
| 村庄 1× | 午后 | 10 | 0.002% | 1 | 1.0 |
| 村庄 1× | 正午 | 6 | 0.001% | 1 | 1.0 |
| 村庄 1× | 傍晚 | 5 | 0.001% | 1 | 1.0 |
| dense-600 | 午后 | 26 | 0.004% | 1 | 1.0 |
| dense-600 | 正午 | 12 | 0.002% | 1 | 1.0 |
| dense-600 | 傍晚 | 26 | 0.004% | 1 | 1.0 |

- 全部差异为 ±1 LSB（局部 UV 浮点插值舍入），零 >2 通道差，无任何裁边/轮廓变化。
- 运行时切换太阳（村庄：午后→正午→傍晚→午后，只调 `set_sun`，不重建场景）截出的三张图与“按该太阳全新构建”的截图**逐位完全一致（0 像素差）**，见 `p2z35-village-sweep-*.png`。
- 第一版实现曾把纹理内相对偏移 `q` 误裁剪到 `q>=0`（应裁剪 `root_canvas + q` 到纹理范围），导致精灵阴影左半被裁；已修复并重跑全部结果。该 bug 只存在于本探针的包围盒推导，不影响 p2z31–p2z34。

## 性能（关闭 vsync，20 帧预热 + 90 帧 wall-clock，1024×576，午后太阳）
| 场景 | casters | 模式 | 平均帧 | p95 | 阴影片元面积 | draw calls |
|---|---|---|---|---|---|---|
| 村庄 1× | 22 | full 整屏 | 1.24 ms | 1.97 ms | 12.98 Mpx | 45 |
| 村庄 1× | 22 | dyn 动态包围盒（每帧重绘） | 0.53 ms | 2.51 ms | 0.058 Mpx | 45 |
| 村庄 1× | 22 | **dyn + 按需更新（静态）** | **0.50 ms** | 2.49 ms | 0.058 Mpx | 23 |
| dense-600 | 610 | full 整屏 | 15.93 ms | 16.80 ms | 359.79 Mpx | 862 |
| dense-600 | 610 | dyn 动态包围盒（每帧重绘） | 0.72 ms | 1.76 ms | 2.83 Mpx | 862 |
| dense-600 | 610 | **dyn + 按需更新（静态）** | **0.50 ms** | 2.06 ms | 2.83 Mpx | 252 |

- dense-600 每帧重绘也仅 0.72 ms（p2z34 为 0.76 ms；精确包围盒面积 2.83 Mpx 比 p2z34 启发式 3.5 Mpx 小约 19%）。
- 按需更新时 draw calls 862→252（610 个 caster quad 的整批渲染被跳过），帧时间压到合成底噪 0.50 ms；但 p95 仍约 2 ms（偶发系统帧抖动），min 0.27–0.29 ms。
- 运行时切换太阳成本（dense-600，610 casters，交替正午/傍晚/午后 12 次）：
  - `set_sun()` CPU：平均 **2.63 ms**（最大 3.02 ms）——GDScript 遍历更新 uniform + rect；
  - 切换后重绘一帧的端到端延迟：平均 **4.79 ms**（最大 5.21 ms），仍在 16.7 ms 帧预算内。
  - 村庄 22 casters：`set_sun()` CPU 0.16–0.18 ms。

## 结论
- p2z31 的覆盖率数学 + p2z34 的包围盒优化可合并为单一运行时管线：**动态太阳任意切换时阴影方向/长度/水裁正确，像素与整屏版等价（≤ ±1 LSB），性能满足 60 FPS 且有数量级余量**。
- 适合按“太阳离散更新/时段步进”使用；若做逐帧连续日晕，610 casters 的 GDScript `set_sun` 2.6 ms 需要节流或只更新可见 caster。

## 产物
- harness：`harness/godot-harness-p2z35-dynamic-shadow/`
  - `shadow_sun_pipeline.gd`（可复用候选模块）、`main.gd`、`project.godot`、`main.tscn`
  - `sprite_shadow_coverage_dyn.gdshader` / `hero_shadow_coverage_dyn.gdshader`、`sprite_shadow_coverage_full.gdshader` / `hero_shadow_coverage_full.gdshader`、`shadow_composite.gdshader`
  - `village-scale-layout.json`、`forest-layout.json`、`textures/`（9 张，含 `water_mask_1024x576.png`）
  - `shots/`：12 张 full/dyn 三太阳截图 + 4 张 sweep 截图 + `p2z35-perf-results.json`
- 归档：`validation/buildings-p2z35-dynamic-shadow/`（本 README、全部截图副本、`p2z35-village-sun-sheet.png`、`p2z35-dense-sun-sheet.png`、`p2z35-equivalence.json`、`p2z35-perf-results.json`、`p2z35-evidence-manifest.json`）
- 脚本：`harness/p2z35_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
$proj = "$pilot\harness\godot-harness-p2z35-dynamic-shadow"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z35_review_sheet.py"
```

## 限制 / 未决
- 尚未接入主游戏仓库或真实 M8 全图（`D:/kudi-godot` 不在本机）；仍为 CANDIDATE。
- `set_sun` 全量遍历所有 caster；大地图需按视口裁剪/分块或事件节流。当前只支持太阳与已有 caster 的变换（重建场景时传入新 `scale/flip_x`），尚无“移动单个精灵增量更新 bbox”的 API。
- `flip_x` 已在 shader 与包围盒公式中实现，但本探针未单独跑翻转对照测试。
- `elev` 下限钳制在 8° 防除零；日出/日落极长影未验证；阴影仍采用固定 squash_y=0.72、ground_y=0.766044、CAL_K=0.90 口径。
- 帧时间为 wall-clock（含 swapchain 提交），非 GPU timestamp；不同机器数值会有差异。
- p2z34 与本探针 p2z35 均尚未提交（等待“提交”指令）。