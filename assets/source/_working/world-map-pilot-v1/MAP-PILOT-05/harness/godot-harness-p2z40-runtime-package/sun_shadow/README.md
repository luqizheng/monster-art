# MONSTER 世界地图阴影运行时模块 `sun_shadow`（CANDIDATE，v6.1）

状态：**CANDIDATE / 尚未人工美术审核，不得登记为 approved 或 Release**。参数与行为来自 `MAP-PILOT-05` 的 p2z30–p2z39 探针，p2z40 将其打包并做接入回归。

本目录是一个自包含的 Godot 4.8（Forward+ / Vulkan，2D canvas）运行时组件：世界地图上**所有精灵和房屋的地面阴影都由本模块在运行时按统一太阳参数程序绘制**，精灵贴图不得烘焙阴影。

## 1. 安装

把整个 `sun_shadow/` 目录复制到游戏工程的 `res://sun_shadow/`（shader 的 `preload` 路径按该位置写死）：

```
res://sun_shadow/
  sun_shadow_world.gd               # 运行时主体（extends Node2D）
  sprite_shadow_meta.json           # 10 类 L3 精灵阴影参数 + 房屋/太阳/常量对照表（CANDIDATE）
  shadow_composite.gdshader         # 合成：软上限 + 统一 tint + 水面裁影（blend_mul）
  sprite_shadow_coverage_dyn.gdshader   # 精灵包围盒 coverage（blend_add）
  hero_shadow_coverage_dyn.gdshader     # 房屋包围盒 coverage（blend_add）
  sprite_shadow_coverage_full.gdshader  # 仅探针 full-screen 参考用
  hero_shadow_coverage_full.gdshader    # 仅探针 full-screen 参考用
  README.md
```

依赖：Godot 4.8、Forward+ 渲染（Vulkan），无第三方插件、无外部库。已在 1024×576 视口验证；其他视口尺寸未测。

## 2. 最小接入示例

```gdscript
const SunShadowWorld := preload("res://sun_shadow/sun_shadow_world.gd")

var shadows := SunShadowWorld.new()
add_child(shadows)                                  # 与地形/actor 处于同一 CanvasLayer，节点本身不要加位移/缩放
shadows.configure(Vector2i(1024, 576), true, true, true, "D:/.../water-mask-2048x1152.png")
shadows.set_water_world(Vector2(-2048, -1152), Vector2(4096, 2304))   # 水面 mask 对应的世界矩形

# 地形 Sprite2D z_index=0；阴影合成层自带 z_index=1；actor z_index>=2
for node in m8_forest_nodes:                        # 1007 条：id / x / y / scale / flip
    var m: Dictionary = meta["sprites"][node["id"]] # 从 sprite_shadow_meta.json 读，anchor 转 Vector2
    var info := {
        "anchor": Vector2(m["anchor"][0], m["anchor"][1]),   # 贴图内落地/根部点（贴图像素坐标）
        "pos": Vector2(node["x"], node["y"]),                # 世界坐标根点
        "scale": float(node["scale"]),
        "flip_x": bool(node.get("flip", false)),
        "strength": m["strength"], "sigma_f": m["sigma_f"], "taper": m["taper"],
        "cx_f": m["cx_f"], "cy_f": m["cy_f"],
    }
    shadows.add_sprite(info, tex_abs_path(node["id"]), "tree-%d" % idx)

for h in village_houses:
    shadows.add_house(Vector2(h["x"], h["y"]), "house-%d" % hi)

shadows.set_camera(camera_top_left_world)           # 视口左上角对应的世界坐标（不是中心）
shadows.set_zoom(0.5)                               # 屏幕 px / 世界 px，clamp 0.05..8.0
shadows.set_culling(true)
shadows.set_sun(27.0, 54.0)                         # 午后 az27 / elev54
```

首次 `set_camera()` 之后进入运行时状态：之后 `add_sprite/add_house/remove_caster/update_*` 会立即按当前相机/太阳生效。

## 3. API 契约

| 方法 | 说明 |
|---|---|
| `configure(view: Vector2i, use_bbox: bool = true, ondemand: bool = true, water_cut: bool = true, water_mask_path: String = "")` | 创建离屏 coverage SubViewport（`view` 尺寸）与合成 ColorRect（`z_index=1`）。生产用 `use_bbox=true, ondemand=true`；`use_bbox=false` 仅供像素等价对照。`water_mask_path` 为空则不加载 mask（`water_cut` 开启时水面处按 wet=0 不裁）。 |
| `set_water_world(origin_world: Vector2, size_world: Vector2)` | 水面 mask 的世界矩形；M8 代理为 `(-2048,-1152)` + `(4096,2304)`。 |
| `add_sprite(info: Dictionary, abs_tex_path: String, caster_id: String = "") -> String` | 加精灵 caster。`info` 键：`anchor`（贴图像素坐标根点，必填）、`pos`（世界根点）、`scale`、`flip_x`、`strength`、`sigma_f`、`taper`、`cx_f`、`cy_f`。`abs_tex_path` 为磁盘绝对路径（`Image.load_from_file` 读取，RGBA8，alpha 作剪影）。返回 caster id（失败返回空串）。 |
| `add_house(root_px: Vector2, caster_id: String = "") -> String` | 加房屋 caster（footprint 与投影参数为模块内常量，见 §5）。 |
| `remove_caster(caster_id: String) -> bool` | 运行时删除并回收槽位/网格/节点；重复删除返回 `false`。 |
| `update_sprite_transform(caster_id, pos, scale, flip_x) -> bool` | 单精灵增量移动/缩放/翻转（同时更新包围盒与网格单元）。 |
| `update_house_position(caster_id, root_px) -> bool` | 单房屋增量移动。 |
| `set_camera(cam_top_left_world: Vector2)` | 相机 = 视口左上角的世界坐标。世界视口 = `Rect2(camera, view / zoom)`。 |
| `set_zoom(z: float)` | 屏幕像素 / 世界像素，内部 clamp 到 0.05–8.0。 |
| `set_sun(az_deg, elev_deg)` | 统一太阳：`az` 方位角，屏幕 +x 向右为 0°、+y 向下为正；`elev` 高度角（≥8° 下限）。影长 `k = 0.90 / tan(elev)`，剪切 `shear = (cos az, sin az * 0.766044) * k`。 |
| `set_culling(enabled: bool)` | 视口裁剪开关（默认 on；关闭时所有 live caster 都生成 quad）。 |
| `get_stats() -> Dictionary` | `casters / visible_casters / culled_casters / grid_candidates / cells_touched / grid_cells / shadow_quad_area_px / sun_az / sun_elev / camera / zoom / world_view ...`。 |
| `get_visible_ids()` / `bruteforce_visible_ids()` / `count_visible_mismatch()` | 调试/自检：网格可见集 vs 全量求交，正常应返回 0。 |

调用顺序：`configure` → `set_water_world`（如用 mask）→ 批量 `add_*` → `set_camera` / `set_zoom` / `set_culling` → `set_sun`。运行时增删顺序不限，但必须先至少调用过一次 `set_camera`。

## 4. 渲染顺序与坐标约定

- 同一 CanvasLayer 内：地形 `z_index=0` → 本模块合成层（自动 `z_index=1`，`blend_mul` 乘色）→ actor 精灵 `z_index>=2`。`SunShadowWorld` 节点本身不要加变换（位置/缩放保持单位），否则会平移/缩放合成层。
- 世界坐标：屏幕 +x 向右、+y 向下，单位世界像素；`pos` 为贴图锚点落在地面的世界坐标；`scale` 相对贴图原始像素尺寸（1.0 = 1 贴图像素对应 1 世界像素）。
- 阴影投影：sprite 以贴图 alpha 剪影经 `squash_y=0.72` 竖向压缩 + `shear` 剪切 + 9-tap 软采样；house 用 34×24 footprint、yaw 0.45、双层偏移 SDF。
- 水面裁影：合成 shader 采样 `water_mask.r`（红通道灰度 wet），`wuv = (camera + uv * (view/zoom) - water_world_origin) / water_world_size`，`a *= 1 - smoothstep(0.10, 0.35, wet)`；水面 mask 应覆盖 `water_world_*` 矩形，布局与地形一致（M7 2048×1152 mask 对应 4096×2304 世界）。

## 5. 参数来源（`sprite_shadow_meta.json`，CANDIDATE）

- `sprites`：10 类 L3 精灵（阔叶 b/c、针叶 a/b、林团 c、灌木 e/d、岩石 b、芦苇 bundle、香蒲）的 `anchor / strength / sigma_f / taper / cx_f / cy_f`，取自 p2z39 harness 的 M8 回灌参数。其中 `l3-tree-conifer-3q-b`、`l3-bush-3q-d`、`l3-reed-cattail-a` 标为 `proxy_candidate`（无单独定版阴影 META，用同科参数代理，见 p2z37 README）。`file` 字段仅为探针贴图文件名参考，管线不读取。
- `house`：`half_size (17,12)`、`yaw 0.45`、`contact_len 3.6`、`cast_len 10.2`、`inflate_contact 0.9`、`inflate_cast 0.3`、`feather 2.8`、`strength 0.95`、`cast_level 0.74`、`house_k 0.03022`、`px_per_unit_at_k1 21.6`。这些目前是 `sun_shadow_world.gd` 内的常量，JSON 中为审计镜像（修改 JSON 不会改变管线）。
- `sun_presets`：afternoon `az27/elev54`、noon `az65/elev72`、evening `az14/elev44`。
- `constants`：`ground_y 0.766044`、`cal_k 0.90`、`base_k 0.653`、`squash_y 0.72`、`unified_tint (0.43,0.47,0.50)`、`min_elev_deg 8`、`min_zoom 0.05`、`max_zoom 8`、`grid_cell_world_px 512`、合成软上限 `0.86/0.92/0.50`、水面 cutoff `smoothstep(0.10,0.35)`。同为实现常量，JSON 为审计镜像。

## 6. 已验证行为（p2z39 探针，本模块打包后于 p2z40 复测与 p2z39 dyn 逐像素 0 px）

- 真实 M8 场景（1007 植被 + 12 房屋 = 1019 casters，4096×2304，M7 代理地形）：0.25× 全图 / 0.5× 村庄、河岸 / 1.0× 村庄静态按需渲染 **0.47–0.53 ms**（整屏参考 ≈24 ms，1024×576，RTX 4060 Laptop，vsync off）。
- 0.5× 村庄 60 帧平移平均 1.98 ms/帧（`set_camera` CPU 0.95 ms）；切太阳 `set_sun` CPU 3.66 ms + 一帧 5.53 ms。
- 动态：`add_sprite` 0.042 ms、`add_house` 0.033 ms、移动 0.015 ms、`remove_caster` 0.006 ms；增删/移动后的增量帧与全新重建 dyn 0 px。
- 16,304 casters（4×4 平铺 M8）静态 0.89–1.08 ms；0.5× 平移 4.14 ms/帧（`set_camera` CPU 1.40 ms，候选约 393）；切太阳 CPU 36.25 ms（O(N) 几何重算，见限制）。
- 网格可见集 vs 全量求交在全部阶段 mismatch=0。

## 7. 已知限制 / 未决（接入前必须知晓）

- **状态**：全部参数与贴图仍为 CANDIDATE，未登记 approved / Release；正式资产双审核与真人美术评审未做。
- **贴图加载**：当前 `add_sprite` 接受磁盘绝对路径并用 `Image.load_from_file` 读 PNG；不接受已导入的 `Texture2D`/`CompressedTexture2D`（若游戏需要，可另加 `add_sprite_texture(texture, ...)` 接口，尚未实现）。
- **flip 约定**：阴影 shader 的 `flip_x` 是「绕根部轴镜像采样」（`ux = -ux`），而 `Sprite2D.flip_h` 是绕贴图中心镜像；对不对称精灵，actor 与阴影的翻转视觉轴可能不一致（沿用 p2z36 口径，仍 OPEN）。
- **太阳切换成本**：`set_sun` 仍 O(N) 重算全部 caster 包围盒并同步网格（16k ≈ 36 ms），只对可见候选写 uniform；若要做平滑日晕（每帧渐变），需改成增量/分帧或按方向缓存。
- **节点常驻**：16k 压测中所有 ColorRect/actor 都常驻场景树；未按网格单元分块挂载/卸载节点。
- **水面 mask**：只支持单张矩形世界映射；mask 需要与地形一致的布局，非水面区域 wet 应接近 0。
- **地形/素材**：验证用的是 M7 离线合成 + mask 代理底图，不是 M8 原始 stitch；房屋使用 p2z29 去影 Hero House 自然尺寸（小于 p2z10 footprint）；树/灌木/岩石仍是 31° 候选，是否统一 40° 未定。
- **视口**：只在 1024×576 测试；其它分辨率/高 DPI 需重新验证。
- 本模块源自 p2z39 `shadow_sun_pipeline.gd` v6，仅改 preload 路径与注释；p2z34–p2z39 探针与 p2z40 打包均尚未提交（等“提交”指令）。