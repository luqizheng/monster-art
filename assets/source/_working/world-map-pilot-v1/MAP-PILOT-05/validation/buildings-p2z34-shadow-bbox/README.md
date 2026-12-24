# p2z34 包围盒阴影优化（每 caster 阴影矩形 = 投影包围盒）

状态：**CANDIDATE / 探针通过**（合成压力场景，非美术资产；未登记正式资产）。

## 目的
p2z33 压测发现统一阴影管线的瓶颈是逐 caster draw call，但更准确地说：p2z31 的每个阴影 `ColorRect` 都是整屏 1024×576，760 casters 时每帧执行约 4.48 亿像素的 coverage shader 片段（448.3 Mpx），其中绝大部分落在精灵阴影包围盒之外。p2z34 只做一个改动：把每个 caster 的阴影 `ColorRect` 裁剪为**投影阴影包围盒**，shader 内用 `quad_origin + UV * rect_size` 还原同一屏幕坐标（数学不变、无烘焙贴图）。同时对比 naive（p2z30 逐层乘色）/ full（p2z31 整屏 coverage）/ bbox（本探针）。

## 实现
- `sprite_shadow_coverage_bbox.gdshader`：与 p2z31 相同，仅新增 `quad_origin`，`screen = quad_origin + UV * rect_size`。
- `hero_shadow_coverage_bbox.gdshader`：同上。
- 包围盒计算（`main.gd`）：
  - 精灵：取纹理**全 alpha 支持包围盒**（alpha>0.002）+ 模糊半径 `r*1.5` + 1px 余量，按 `root_px + (g + c) * scale` 投影到屏幕；额外外扩 2px 后与视口求交。
  - 房屋：在 g 空间用旋转后 AABB（`half_size+0.9`、yaw 0.45）并集接触层与投射层，外扩 feather 余量 `2.8*1.05+1.2`，再按 `x=root.x+g.x*ppu`、`y=root.y+g.y*ground_y*ppu` 投到屏幕，外扩 2px 并与视口求交。
- 场景/用例与 p2z33 完全一致（同一 `forest-layout.json`、同一抖动网格、同一 10 栋 Hero House、同一天空 `az27 elev54`、vsync 关闭、20 帧预热 + 90 帧计时）。

## 性能结果（90 帧平均，ms）
| 用例 | casters | naive | full (p2z31 整屏) | bbox (p2z34) | full→bbox 加速 | 阴影片元面积 (full→bbox) | draw calls |
|---|---|---|---|---|---|---|---|
| mapfit-760 | 760 | 19.66 | 19.34 | **0.76** | **25.4×** | 448.3 → 0.6 Mpx | 1138 |
| dense-100 | 100 (+10 房) | 3.65 | 3.31 | **0.56** | **5.9×** | 64.9 → 0.6 Mpx | 175 |
| dense-300 | 300 (+10 房) | 8.95 | 8.33 | **0.66** | **12.6×** | 182.8 → 1.8 Mpx | 472 |
| dense-600 | 600 (+10 房) | 16.16 | 15.95 | **0.76** | **21.0×** | 359.8 → 3.5 Mpx | 932 |

- p95：mapfit 20.36 → 1.13 ms；dense-600 17.16 → 1.67 ms；dense-100 4.47 → 2.48 ms；dense-300 9.38 → 2.49 ms。
- **760 casters 总览从约 52 FPS 提升到约 1309 FPS（0.76 ms）**，所有用例均落入 60 FPS 预算的 1/10 以内；瓶颈彻底从片元填充转移走后，剩余 0.6–1.7 ms 主要是 draw call 提交与场景刷新开销。
- draw call 数不变（仍是每 caster 2 个节点），说明收益全部来自阴影片元面积缩小（mapfit 448.3M→0.6M，约 747×）。

## 等价性结果（full vs bbox 同帧逐像素）
| 用例 | 差异像素 | 占全图 | 通道差>2 的像素 | 最大通道差 | 差异像素平均差 |
|---|---|---|---|---|---|
| mapfit-760 | 189 | 0.032% | 96 | 34 | 6.03 |
| dense-100 | 461 | 0.078% | 263 | 52 | 7.65 |
| dense-300 | 521 | 0.088% | 109 | 34 | 2.38 |
| dense-600 | 272 | 0.046% | 52 | 30 | 1.98 |

- dense-600 的 bbox 截图与 **p2z33 unified 截图** 差异同样是 272 像素（即 p2z34 full 与 p2z33 逐位一致），说明 full 基线可复现。
- 差异来自 full（整屏 UV）与 bbox（局部 UV）浮点插值精度差，集中在阴影软边；0.03%–0.09% 像素、平均差 2–8、最大 30–52；肉眼与 2× 放大均无法区分（见 `p2z34-compare.png`）。不涉及轮廓/方向/长度变化。

## 产物
- `p2z34-{mapfit-760,dense-100,dense-300,dense-600}-{naive,full,bbox}.png`（12 张整图）
- `p2z34-compare.png`（A/B mapfit full vs bbox，C/D dense600 full vs bbox）
- `p2z34-perf-results.json`（12 个记录用例 + warmup，含 p50/p95/min/max、primitives、阴影片元面积、显存）
- `p2z34-equivalence.json`（full vs bbox 逐像素差异）
- `p2z34-evidence-manifest.json`
- harness：`harness/godot-harness-p2z34-shadow-bbox/`；脚本：`harness/p2z34_make_bbox_scene.py`、`harness/p2z34_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
python "$pilot\harness\p2z34_make_bbox_scene.py"
$proj = "$pilot\harness\godot-harness-p2z34-shadow-bbox"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z34_review_sheet.py"
```

## 限制 / 未决
- 包围盒按当前固定参数（太阳、squash_y、scale）在构建时算好；太阳变化或精灵缩放/翻转时需重算矩形（运行时只需按新太阳更新一次 rect，成本可忽略）。
- 帧时间仍是 wall-clock（含 swapchain 提交），未采集 GPU timestamp；不同机器数值会不同。
- 尚未把 bbox 版本回灌进 p2z31/p2z32 场景或真实 M8 全图；下一步可将 `_bbox` shader 与包围盒计算合并回统一管线候选。
- 仍为 CANDIDATE，未登记资产、未进军主游戏仓库。
