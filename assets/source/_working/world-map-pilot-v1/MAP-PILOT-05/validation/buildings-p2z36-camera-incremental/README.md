# p2z36 统一阴影管线候选 v3（世界坐标相机平移 + 视口裁剪 + 单 caster 增量更新 + flip_x）

状态：**CANDIDATE / 探针通过**（合成测试场景，非美术资产；未登记正式资产）。

## 目的
在 p2z35（按当前太阳精确推导每 caster 包围盒 + `UPDATE_ONCE` 按需重绘）基础上补齐接入游戏前的三个运行时能力：
1. **世界坐标相机**：caster 的位置、包围盒保持在 4096×2304 世界坐标；SubViewport 内的 `shadow_world` 节点整体偏移 `-camera`，平移相机不需要改任何 caster 的 shader uniform（只有 actor 层和 shadow_world 节点位置随相机平移）。
2. **视口裁剪**：每个 caster 的世界包围盒与相机视口求交，不可见的 caster `visible=false` 跳过；`get_stats()` 输出 `visible_casters` / `culled_casters`。
3. **单 caster 增量更新**：`update_sprite_transform(id, pos, scale, flip_x)`、`update_house_position(id, pos)` 只重算该 caster 的包围盒、uniform、可见性，O(1) 标脏（不再整场景 `set_sun` 循环）。`flip_x` 首次进入像素对照验证。

## 验证场景
- **A. 世界 1× 地图压力**：`forest-layout.json` 中 760 个有现成纹理的 L3 精灵，按原始世界坐标（x∈[-2007,2008]、y∈[-1150,1151]，即 4096×2304 世界）与原始 `scale` 放置，1024×576 相机；3 个相机中心：(0,0)、(620,-180)、(-880,420)；合成草地背景（非真实 M8 地图）。
- **B. 村庄 1×**：12 个 M4 精灵 + 10 栋 Hero House；运行时对 5 个精灵做移动/缩放/翻转（其中 3 个 `flip_x=true`）、对 2 栋房屋移动，再 `set_sun` 切傍晚；分别与「按更新后布局全新构建」和「整屏参考」对照。

## A. 世界场景结果（1024×576，vsync off，20 帧预热 + 90 帧计时，午后 az27/elev54，相机中心 0,0）
| 模式 | casters | 可见 / 裁剪 | 阴影矩形面积 | 平均帧 | p95 | FPS | draw calls |
|---|---|---|---|---|---|---|---|
| full 整屏参考 | 760 | 760 / 0 | 448.266 Mpx | 18.50 ms | 19.95 ms | 54.0 | 797 |
| **dyn + 按需更新 + 裁剪（静态）** | 760 | 91 / 669 | 0.517 Mpx | **0.48 ms** | 2.40 ms | 2081.5 | 37 |
| dyn 每帧重绘 + 裁剪 | 760 | 91 / 669 | 0.517 Mpx | 0.53 ms | 2.55 ms | 1901.8 | 128 |
| dyn 每帧重绘 + 关闭裁剪 | 760 | 760 / 0 | 4.977 Mpx | 0.54 ms | 1.96 ms | 1865.1 | 129 |

- 按需更新把 760 世界 casters 的整屏 18.50 ms 降到 **0.48 ms**（38.5×）；阴影矩形面积 448.3 → 0.517 Mpx（可见 91 个）。
- **裁剪开关差异很小（0.53 vs 0.54 ms，draw 128 vs 129）**：Godot 渲染器本身会剔除视口外 CanvasItem，手工裁剪的主要收益是明确统计可见数/面积、跳过不可见 caster 的矩形与 uniform 写入（以及为后续 LOD/空间索引铺路），并非帧时间大幅下降——在此如实记录，不夸大。
- **60 帧连续平移相机**（每帧中心 +6,-3 px，总位移 (360,-180)，每帧 `set_camera` + 重绘一帧 + actor 层移动）：
  - 平均 **1.11 ms/帧**，p95 1.62 ms，最大 1.78 ms（约 897 FPS）；`set_camera()` CPU 平均 0.68 ms（最大 1.07 ms，遍历 760 caster 做求交与可见性/矩形刷新）；可见 caster 81–99 个。
- **像素等价（full 整屏参考 vs dyn 裁剪，同相机同帧）**：
| 相机中心 | 差异像素 | 占比 | 通道差>2 像素 | 最大通道差 | 平均差 |
|---|---|---|---|---|---|
| (0, 0) | 46 | 0.008% | 8 | 5 | 1.57 |
| (620, -180) | 14 | 0.002% | 0 | 1 | 1.00 |
| (-880, 420) | 0 | 0% | 0 | 0 | 0 |
| 平移终点 (360,-180) | 36 | 0.006% | 9 | 5 | 1.83 |

- 残余差异为世界坐标 ±2000 量级下的浮点插值舍入（个别软边像素最大差 5/255）；无裁边、无方向/长度偏差。

## B. 村庄增量更新 + flip_x 结果
- 7 次增量更新调用 CPU：精灵移动+缩放+翻转 4–12 µs/次，房屋移动 6–8 µs/次。
- **增量更新 vs 按新布局全新构建**：午后 **0 像素差**；切傍晚后 **0 像素差**（`set_sun` 在增量更新后的 bbox 基础上重算，结果与重建完全一致）。
- **增量更新 vs 整屏参考**：午后 3 像素差（最大 1）、傍晚 7 像素差（最大 1）——`flip_x=true` 的精灵包围盒支撑域正确，首次验证通过。
- 备注：阴影 `flip_x` 的镜像轴是根部（p2z30 口径），与 `Sprite2D.flip_h` 绕纹理中心镜像不同；本探针仅验证阴影数学与包围盒等价，翻转演员精灵的视觉对齐约定仍需后续统一。

## 过程中发现并修复的问题（仅限 p2z36 新代码）
1. 首轮世界场景 full vs dyn 有 0.8–4.1 万像素差异（最大 58）：dyn 的 ColorRect 直接用**小数世界坐标**定位，分数边界导致 UV 插值亚像素漂移。改为包围盒世界坐标 **floor/ceil 整数对齐 +2px 余量**后，残余降到 0–46 像素（最大 5）。
2. 相机平移动画首轮只移动了阴影 `shadow_world`，未同步 actor 根节点，平移终点截图与 full 参考差 28 万像素；已让 actor 根节点与 `shadow_world` 同步 `-camera`，复测残余 36 像素（最大 5）。

## 结论
`shadow_sun_pipeline.gd` v3 已具备接入世界地图场景的运行时骨架：太阳驱动动态包围盒（p2z35 已验证）+ 世界相机/裁剪 + 单对象增量更新（p2z36 验证）。1024×576 画布下：静态 0.48 ms、760 casters 每帧平移相机 1.11 ms、单对象更新 <12 µs 且与重建逐位一致。

## 产物
- harness：`harness/godot-harness-p2z36-camera-incremental/`（`shadow_sun_pipeline.gd` v3、`main.gd`、5 个 shader、布局、纹理、`shots/` 14 张图 + `p2z36-perf-results.json`）
- 归档：`validation/buildings-p2z36-camera-incremental/`（本 README、14 张截图、`p2z36-world-cameras-sheet.png`、`p2z36-village-incremental-sheet.png`、`p2z36-equivalence.json`、`p2z36-perf-results.json`、`p2z36-evidence-manifest.json`）
- 脚本：`harness/p2z36_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
$proj = "$pilot\harness\godot-harness-p2z36-camera-incremental"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z36_review_sheet.py"
```

## 限制 / 未决
- `set_camera()` 与 `set_sun()` 仍是 O(N) 遍历全部 caster（760 个时 0.68 ms / 2.63 ms）；数万 caster 需要空间网格/分块，当前未做。
- 增量 API 只支持已注册 caster 的移动/缩放/翻转；**新增/移除** caster 仍需重建节点（可后续补 `add/remove` 动态维护数组）。actor 可视精灵移动由调用方负责，管线只画阴影。
- 阴影 `flip_x` 与演员 `flip_h` 的镜像轴/锚点约定未统一（见上）。
- 相机为整数像素平移；分数相机位置未单独做像素对照（理论上由 UV 插值处理）。
- 世界场景使用合成草地背景 + forest-layout 候选精灵，非真实 M8 全图；真实 M8 回灌与主游戏接入仍待做。
- p2z34 / p2z35 / p2z36 均尚未提交（等待“提交”指令）。