# p2z39 统一阴影管线候选 v6：空间网格 + 延迟太阳 uniform + 动态增删 caster（含 16k 压测）

状态：**CANDIDATE / 探针通过**（真实 M8 布局 + M7 代理地形底图 + 4×4 平铺 M8 压测世界；非正式美术资产，未登记 approved / Release）。

## 目的
在 p2z38 v5 基础上补齐运行时接入前的三项工程缺口：
1. **空间网格**：把 `set_camera` / 视口查询从 O(全部 caster) 降为 O(可见网格单元 + 候选 caster)。
2. **动态增删 caster 与延迟太阳 uniform**：运行时 `add_sprite` / `add_house` / `remove_caster`；`set_sun` 更新所有 caster 的包围盒与网格，但只对可见候选写 shader uniform，其余进入视口时补写。
3. **规模压测**：4×4 平铺真实 M8 布局得到 **16,304 casters、16384×9216 世界**，验证静态帧、平移、切太阳与网格正确性。

## 实现（pipeline v6）
- **网格**：`GRID_CELL = 512` 世界像素；每个 caster 的整数世界包围盒覆盖的所有网格单元登记其槽位索引（`grid: Vector2i -> Array[int]`）；包围盒变化（太阳/缩放/移动/翻转）时同步旧单元移除、新单元加入。`set_camera`/`set_zoom`/`set_culling` 只遍历与 `Rect2(camera, view / zoom)` 相交的单元。
- **延迟太阳 uniform**：`uniform_stamp` 全局递增；`_apply_caster` 仅当 caster 的 `uniform_stamp` 过期时写 `shear` 或 `sun_dir/contact_len/cast_len`。`set_sun` 仍 O(N) 重算全部世界包围盒并同步网格（保证网格按新太阳位置正确），但只对当前可见候选写 uniform 与 quad；不可见 caster 在进入视口的同一帧补齐。
- **动态增删**：
  - `add_sprite(info, tex_path, caster_id)` / `add_house(root, caster_id)`：优先复用已删除槽位（`free_slots`），若场景已运行（`runtime_live`）立刻按当前相机/太阳应用；返回 caster id。
  - `remove_caster(caster_id)`：从网格、`id_map`、可见集移除，`ColorRect.queue_free()`，槽位回收；重复删除返回 `false`。
  - `update_sprite_transform` / `update_house_position`：更新包围盒/网格单元，按需应用并标脏。
- **可验证性**：`get_visible_ids()`（网格+可见集）与 `bruteforce_visible_ids()`（遍历全部 live caster 与视口求交）对比，`count_visible_mismatch()` 输出对称差数量；所有阶段均要求 0。
- v6 在相同相机/缩放/太阳下与 p2z38 v5 的 dyn 输出逐位一致（见等价表 0 px）。

## 真实 M8 回归（1024×576，vsync off，20 帧预热 + 90 帧计时，午后 az27/elev54）
| 场景 / 模式 | zoom | casters | 可见 | 网格候选 / 单元 | 矩形面积 | 平均帧 | p95 | draw |
|---|---|---|---|---|---|---|---|---|
| overview dyn+按需+网格 | 0.25 | 1019 | 1019 | 1019 / 54（grid 53 cells） | 5.881 Mpx | 0.51 ms | 1.83 ms | 657 |
| overview full 参考 | 0.25 | 1019 | 1019 | — | 601.031 Mpx | 24.22 ms | 24.35 ms | 1676 |
| village-z050 dyn+按需+网格 | 0.50 | 1019 | 324 | 489 / 20 | 1.607 Mpx | 0.51 ms | 2.66 ms | 178 |
| village-z050 full 参考 | 0.50 | 1019 | 1019 | — | 601.031 Mpx | 24.07 ms | 24.31 ms | 1197 |
| river-z050 dyn+按需+网格 | 0.50 | 1019 | 304 | 515 / 15 | 1.550 Mpx | 0.53 ms | 2.56 ms | 163 |
| river-z050 full 参考 | 0.50 | 1019 | 1019 | — | 601.031 Mpx | 24.11 ms | 24.23 ms | 1182 |
| village-z100 dyn+按需+网格 | 1.00 | 1019 | 67 | 204 / 6 | 0.261 Mpx | 0.47 ms | 2.42 ms | 42 |
| village-z100 full 参考 | 1.00 | 1019 | 1019 | — | 601.031 Mpx | 23.83 ms | 23.94 ms | 1061 |
| village-z050 傍晚 dyn | 0.50 | 1019 | 327 | 489 / 20 | — | — | — | — |

- **网格筛选**：z0.50 村庄从 1019 个 caster 缩到 489 候选（20 个网格单元），z1.0 缩到 204 候选（6 个单元），z0.25 全图 1019（54 单元）。全部阶段网格可见集 vs 暴力求交 **mismatch = 0**。
- **0.5× 村庄 60 帧平移**（每帧世界中心 +(12,-6)）：平均 **1.98 ms/帧**，p95 2.70 ms，最大 3.24 ms（≈505 FPS）；`set_camera` CPU 平均 **0.95 ms**（最大 1.57 ms），候选平均 393.1 个，可见 263–340，期间 mismatch 最大 0。与 p2z38 的 1.89 ms/帧、0.99 ms CPU 基本相同：M8 1k 规模下 O(N) 扫描本来就不贵，网格的收益主要体现在 16k 压测。
- **0.5× 村庄切太阳 12 次**（午后↔傍晚）：`set_sun` CPU 平均 **3.66 ms**（最大 3.88 ms），含重绘一帧平均 **5.53 ms**（最大 5.89 ms），mismatch 最大 0。比 p2z38 0.25× 全图的 4.34 ms 低约 0.7 ms，来自只对可见 324 个候选写 uniform；全部 1019 个包围盒与网格仍会重算。

## 等价（RGB 逐像素）
| 对比 | 差异像素 | 占比 | 通道差>2 | 最大通道差 |
|---|---|---|---|---|
| v6 dyn vs p2z38 dyn（overview 0.25 午后） | **0** | 0 | 0 | 0 |
| v6 dyn vs p2z38 dyn（village 0.50 午后 / 傍晚） | **0 / 0** | 0 | 0 | 0 |
| v6 dyn vs p2z38 dyn（river 0.50 午后） | **0** | 0 | 0 | 0 |
| v6 dyn vs p2z38 dyn（village 1.00 午后） | **0** | 0 | 0 | 0 |
| M8 full vs dyn：overview 0.25 午后 | 74 | 0.0125% | 1 | 4 |
| M8 full vs dyn：village 0.50 午后 / 傍晚 | 48 / 42 | 0.0081% / 0.0071% | 3 / 0 | 3 / 1 |
| M8 full vs dyn：river 0.50 午后 | 58 | 0.0098% | 3 | 3 |
| M8 full vs dyn：village 1.00 午后 | 9 | 0.0015% | 0 | 1 |

- 网格 + 延迟 uniform 未引入任何像素差异；相对 full 参考的残差与 p2z38 完全相同（≤0.0125%，最大 4/255）。

## 动态生命周期验证（村庄 0.5× 午后，1019 → 1033 live）
流程与网格校验（`grid_checks` 全部 mismatch = 0）：

| 阶段 | 操作 | 可见 | live | 网格候选 | 结果 |
|---|---|---|---|---|---|
| 0 initial | 真实 M8 | 324 | 1019 | 489 | 截图 `p2z39-lifecycle-0-initial-dyn.png` |
| 1 added | +30 精灵（6 种模板，围绕村庄中心 10×3 布置，含 flip）+2 房屋（plaster-tile / timber-thatch） | 356 | 1051 | 489 | 网格 53 cells 不变；新增全部入视口 |
| 2 moved | 8 个新增精灵移动 +(20,-14)、缩放 ×1.15、翻转；1 个新增房屋移动 +(24,6) | 356 | 1051 | 489 | — |
| 3 final | 删除 12 个新增精灵（含 4 个已移动的）+1 个新增房屋 +4 个原始 M8 精灵（m8-0/10/100/200）+1 个原始房屋（house-0），共 18 个 | 341 | 1033 | 489 | 重复删除 `dyn-s-0` 返回 false |

- 耗时（CPU，单次）：`add_sprite` 平均 **0.042 ms**（最大 0.157 ms，含新建 ColorRect + ShaderMaterial + 网格/应用）；`add_house` 平均 **0.033 ms**；`update_sprite_transform`/`update_house_position` 平均 **0.015 ms**；`remove_caster` 平均 **0.006 ms**。
- 像素：阶段 1 相对阶段 0 变化 18,868 px（3.1989%，bbox x375–651 / y179–328，即新增集群区域）；**阶段 3 增量结果 vs 相同最终 caster 集合的全新重建 dyn：0 px**；最终增量 vs full 参考 51 px（0.0086%，最大通道差 3，gt2=3），与重建 dyn vs full 完全一致。说明增删/移动后的网格、可见集、包围盒与 uniform 状态均与从零构建一致。

## 16,304 casters 压测（4×4 平铺 M8，世界 16384×9216，原点 (-2048,-1152)）
- 构建：16 × 1019 = **16,304 casters**（每 tile 1007 植被 + 12 房屋，actor Sprite2D 同数量），网格 **623 cells**，构建耗时 **647 ms**（含 16k actor 节点创建，仅探针参考，不代表游戏加载预算）。
- 静态（dyn + 按需 + 网格，20 预热 + 90 帧）：

| zoom | 可见 | 网格候选 / 单元 | 矩形面积 | 平均帧 | p95 | draw |
|---|---|---|---|---|---|---|
| 1.00 | 67 | 204 / 6 | 0.261 Mpx | 0.92 ms | 1.34 ms | 42 |
| 0.50 | 324 | 489 / 20 | 1.607 Mpx | 0.89 ms | 1.27 ms | 178 |
| 0.25 | 578 | 784 / 54 | 2.936 Mpx | 1.08 ms | 1.80 ms | 346 |

- 16k 静态帧（0.89–1.08 ms）比 M8 1k（0.47–0.53 ms）高约 0.4 ms：阴影矩形与可见数相同（z0.5 均为 324 可见、178 draw），差异来自场景中 16k 个节点（大量不可见的 ColorRect/actor）的树遍历与视口裁剪开销；网格保证逻辑层的相机查询不再随总数线性增长。
- **0.5× 村庄 60 帧平移**（每帧世界中心 +(12,-6)）：平均 **4.14 ms/帧**，p95 5.17 ms，最大 6.01 ms（≈241 FPS）；`set_camera` CPU 平均 **1.40 ms**（最大 2.19 ms），候选平均 393.1 个，可见 263–340，网格 mismatch 最大 0。若按 p2z38 的 O(N) 扫描，16k caster 每帧求交约为 1019 时的 16 倍；网格后 set_camera 只与候选数（≈400）相关，CPU 主要花在可见 quad 的节点更新（324–489 次 `position/size` 写入）上。
- **0.5× 村庄切太阳 12 次**（16,304 casters 全量重算包围盒与网格，仅可见 324 个写 uniform）：`set_sun` CPU 平均 **36.25 ms**（最大 37.07 ms），含重绘一帧端到端平均 **39.59 ms**（最大 40.46 ms），mismatch 最大 0。仍是 O(N) 几何重算（每 caster 约 2.2 µs）；若未来需要平滑日晕（每帧或每秒切太阳），需把包围盒/网格按太阳方向做增量或分帧，列入未决。

## 结论
`shadow_sun_pipeline.gd` v6（p2z38 v5 + 512px 世界网格 + 延迟太阳 uniform + 动态增删 caster）通过：真实 M8 1019 casters 在 0.25×/0.5×/1.0× 下与 v5 dyn 逐位一致（0 px），网格可见集与暴力求交在所有静态/平移/切太阳/增删阶段 mismatch=0；动态增删 42 µs/6 µs、移动 15 µs，最终增量与全新重建 dyn 0 px；16,304 casters 世界中静态 0.89–1.08 ms、0.5× 平移 4.14 ms/帧（`set_camera` CPU 1.40 ms，不再随总数线性增长），切太阳 36.25 ms（仍 O(N)）。具备接入游戏世界渲染层做真实相机/缩放/增删驱动的基础。

## 产物
- harness：`harness/godot-harness-p2z39-grid-lifecycle/`（`shadow_sun_pipeline.gd` v6、`main.gd`、5 个 shader、2 个 M8 layout、18 张纹理、`shots/` 17 张截图 + `p2z39-perf-results.json`）
- 归档：`validation/buildings-p2z39-grid-lifecycle/`（本 README、17 张截图、`p2z39-grid-lifecycle-sheet.png`、`p2z39-regression-sheet.png`、`p2z39-equivalence.json`、`p2z39-perf-results.json`、`p2z39-evidence-manifest.json`）
- 脚本：`harness/p2z39_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
$proj = "$pilot\harness\godot-harness-p2z39-grid-lifecycle"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z39_review_sheet.py"
```

## 限制 / 未决
- 地形仍为 M7 离线合成 + mask 代理底图（16k 压测为 4×4 平铺同一代理图），非 M8 原始 stitch 输出；真实 M8 地形回灌未做。
- `set_sun()` 仍是 O(N) 几何重算（16k 时约 36 ms），只对可见候选写 uniform；平滑日晕需增量/分帧或按太阳方向缓存包围盒。
- 16k 压测的 0.89–1.08 ms 静态帧含 16k 节点树遍历成本；若需进一步降低，应按网格单元分块挂载/卸载节点（当前仅逻辑裁剪，节点常驻）。
- 网格按阴影包围盒登记，单个大 caster（低太阳高度角长影）会跨多格；当前未见异常。
- 动态增删 API 在探针内与 actor 节点同步；真实游戏需由渲染层统一管理 actor 与 caster 的生命周期（`flip_h` 与阴影 `flip_x` 镜像轴约定仍未统一）。
- conifer-b / bush-d / reed-cattail 阴影 META 为同科代理参数；Hero House 自然尺寸小于 p2z10 房屋 footprint；树/灌木/岩石仍为 31° 候选精灵。
- p2z34 / p2z35 / p2z36 / p2z37 / p2z38 / p2z39 均尚未提交（等待“提交”指令）。