# p2z40 运行时阴影模块打包与接入回归（`runtime/sun_shadow`，CANDIDATE）

状态：**CANDIDATE / 打包回归通过，未人工美术审核**（非正式资产、未登记 approved / Release）。

## 目的
把 p2z39 的 `shadow_sun_pipeline.gd` v6 从探针工程中抽成一个游戏可直接引入的自包含运行时目录 `MAP-PILOT-05/runtime/sun_shadow/`，并验证：
1. **模块自包含**：运行时仅依赖 `res://sun_shadow/` 下的 6 个文件（1 个 GDScript + 5 个 shader），preload 路径固定为该位置；另附 `sprite_shadow_meta.json` 与接入契约 `README.md`。
2. **元数据表可用**：M8 真实布局 1007 个植被节点全部映射到 JSON 的 10 类精灵参数（unmapped = 0），12 栋房屋走模块内置参数；3 个同科代理类型在 JSON 中显式标 `proxy_candidate`。
3. **打包不改行为**：独立 harness 复制 `runtime/sun_shadow/` 到 `res://sun_shadow/` 并用 JSON 元数据构建真实 M8 场景，输出与 p2z39 dyn 逐像素对比。

## 运行时包内容（`MAP-PILOT-05/runtime/sun_shadow/`）
| 文件 | 作用 |
|---|---|
| `sun_shadow_world.gd` | 运行时主体（原 p2z39 `shadow_sun_pipeline.gd` v6，仅改 preload 路径与注释）；`extends Node2D`，通过 `preload("res://sun_shadow/sun_shadow_world.gd")` 使用 |
| `sprite_shadow_meta.json` | `monster-sun-shadow-meta-v1`：10 类 L3 精灵 `anchor/strength/sigma_f/taper/cx_f/cy_f`（CANDIDATE；3 类 `proxy_candidate`）+ 房屋参数审计镜像 + 三档太阳预置 + 常量审计镜像 |
| `shadow_composite.gdshader` | 合成：离屏 coverage → 软上限（0.86/0.92/0.50）→ 统一 tint (0.43,0.47,0.50) → 水面裁影（mask `.r`，`1-smoothstep(0.10,0.35,wet)`，世界映射 `camera + uv*(view/zoom)`）；`blend_mul` |
| `sprite_shadow_coverage_dyn.gdshader` / `hero_shadow_coverage_dyn.gdshader` | 包围盒 coverage 写入（`blend_add`），生产路径 |
| `sprite_shadow_coverage_full.gdshader` / `hero_shadow_coverage_full.gdshader` | 整屏参考，仅探针像素等价对照用（`configure(..., use_bbox=false, ...)`） |
| `README.md` | 接入契约：安装、最小示例、API 表、渲染顺序与坐标、参数来源、已验证行为、限制/未决 |

## 验证 harness（`harness/godot-harness-p2z40-runtime-package/`）
- 把 `runtime/sun_shadow/` 原样复制到 harness `sun_shadow/`，`main.gd` 仅通过 `preload("res://sun_shadow/sun_shadow_world.gd")` 与 `res://sun_shadow/sprite_shadow_meta.json` 使用运行时包；8 个包文件在 harness 副本与 `runtime/sun_shadow/` 的 SHA-256 全部一致（见 `p2z40-equivalence.json` 的 `runtime_package_sha256` / `harness_copy_identical`）。
- 场景沿用真实 M8 布局（1007 植被 + 12 房屋）+ M7 代理地形 + M7 世界水面 mask；视口 1024×576，Godot 4.8 Forward+。

## 结果
**元数据（`p2z40-package-check.json → meta`）**
- meta schema `monster-sun-shadow-meta-v1`、status CANDIDATE；精灵类型 **10**，缺键 **0**；
- M8 布局节点 **1007 / 1007 覆盖**，unmapped **0**；房屋 12；
- `proxy_types`：`l3-bush-3q-d`、`l3-reed-cattail-a`、`l3-tree-conifer-3q-b`（同科参数代理，未定版）。

**打包后行为与 p2z39 对比（RGB 逐像素）**
| 对比 | 差异像素 | 最大通道差 | 结论 |
|---|---|---|---|
| 包 dyn vs p2z39 dyn：village 0.5× 午后 | **0** | 0 | 逐位一致 |
| 包 dyn vs p2z39 dyn：village 0.5× 傍晚 | **0** | 0 | 逐位一致 |
| 包 dyn vs p2z39 dyn：overview 0.25× 午后 | **0** | 0 | 逐位一致 |
| 包 dyn vs p2z39 dyn：river 0.5× 午后 | **0** | 0 | 逐位一致 |
| 包内 full 参考 vs dyn：village 0.5× 午后 | 48（0.0081%） | 3 | 与 p2z39 完全相同 |
| 包内 full 参考 vs dyn：village 0.5× 傍晚 | 42（0.0071%） | 1 | 与 p2z39 完全相同 |

**性能（village 0.5× 午后，20 预热 + 90 帧，vsync off）**
- 平均 **0.53 ms**（p50 0.35 ms，p95 2.59 ms），可见 324 / 候选 489（20 单元 / 53 总单元），阴影面积 1.607 Mpx，draw 178 —— 与 p2z39 的 0.51 ms 同一水平。

**网格校验（全部 mismatch = 0）**：village 午后 324 可见/489 候选；傍晚 327/489；overview 0.25× 1019/1019（54 单元）；river 304/515（15 单元）；smoke 阶段 326/489 与 324/489。

**运行时 API 冒烟（用 JSON 元数据 + 模块 API）**
- `add_sprite`（用 JSON 的 `l3-tree-broadleaf-3q-b` 参数，pos=(-700,-430)，flip_x=true）与 `add_house`（pos=(-650,-410)）成功：casters 1019→1021，可见 324→326，网格 mismatch=0；`p2z40-smoke-1-added-dyn.png` 相对初始帧变化 1349 px（0.2287%，bbox x556–608 / y272–318，即新增对象区域）。
- 两次 `remove_caster` 均返回 true，重复删除返回 false；casters 回到 1019、可见回到 324；`p2z40-smoke-2-removed-dyn.png` 相对初始帧 **0 px**。

## 结论
`runtime/sun_shadow/` 是自包含、可直接复制进游戏工程的运行时阴影模块：打包后与 p2z39 验证过的 v6 输出逐像素一致（0 px），JSON 元数据完整覆盖真实 M8 全部 1007 个植被节点与 12 栋房屋，动态增删经由模块公开 API 工作正常。接入契约、坐标/图层约定、水面 mask 约定与已知限制见 [runtime/sun_shadow/README.md](../../runtime/sun_shadow/README.md)。

## 产物
- 运行时包：`runtime/sun_shadow/`（`sun_shadow_world.gd`、`sprite_shadow_meta.json`、5 个 shader、`README.md`）
- harness：`harness/godot-harness-p2z40-runtime-package/`（`main.gd`、`sun_shadow/` 包副本、2 个 M8 layout、18 张纹理、`shots/` 8 张截图 + `p2z40-package-check.json`）
- 归档：`validation/buildings-p2z40-runtime-package/`（本 README、8 张截图、`p2z40-package-sheet.png`、`p2z40-equivalence.json`、`p2z40-package-check.json`、`p2z40-evidence-manifest.json` 52 文件）
- 脚本：`harness/p2z40_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
$proj = "$pilot\harness\godot-harness-p2z40-runtime-package"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
# 若 runtime/sun_shadow 有改动，先同步副本：Copy-Item "$pilot\runtime\sun_shadow\*" "$proj\sun_shadow\" -Force
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z40_review_sheet.py"
```

## 限制 / 未决
- 全部参数、贴图、JSON 元数据仍为 CANDIDATE，未登记 approved / Release；3 类精灵阴影参数为同科代理。
- 运行时 API 目前只接受磁盘绝对路径贴图（`Image.load_from_file`），不接受已导入 `Texture2D`；尚未加 `add_sprite_texture` 接口。
- `flip_x`（绕根部轴镜像采样）与 `Sprite2D.flip_h`（绕贴图中心）的视觉轴差异仍 OPEN。
- `set_sun` 仍 O(N) 几何重算（16k 约 36 ms，见 p2z39）；节点未按网格分块挂载/卸载。
- 验证底图为 M7 代理地形（非 M8 原始 stitch）；树木/灌木/岩石仍是 31° 候选；视口只测 1024×576。
- p2z34–p2z39 探针与 p2z40 运行时包均尚未提交（等待“提交”指令）。