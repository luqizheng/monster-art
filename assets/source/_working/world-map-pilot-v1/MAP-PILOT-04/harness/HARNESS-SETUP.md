# 验证工程重建说明（GODOT-VALIDATION 的可复现记录）

本仓库不维护 Godot 工程文件（见 `AGENTS.md` §8）。这里只保存验证 harness 的脚本与配置文本，用于复跑 `../GODOT-VALIDATION.md` 的截图。工程本体建在仓库外（本轮为 `D:\kudi-godot\map-texture-harness`）。

## 1. 建工程

新建空目录，放一个 Godot 4.7.2 能识别的 `project.godot`，内容与 `project.godot.txt` 相同（要点）：

- `run/main_scene="res://main.tscn"`
- 视口 1280×720，`window/stretch/mode="disabled"`（保证 1 世界单位 = 1 屏幕像素）
- `renderer/rendering_method="gl_compatibility"`（本地 GL 3.3 可跑；主项目实际是 Forward+）

## 2. 放资源

- `main.gd`、`main.tscn` 放工程根。
- 建 `tex/`，放四张 1024×1024 PNG，文件名必须与 `main.gd` 的 `TEX_FILES` 一致：
  - `grassland-ground-texture-c03-a-simple-1024.png`（A）
  - `grassland-ground-texture-c03-f-world-scale-1024.png`（F）
  - `grassland-ground-texture-c04-g-20261234-seamless-1024.png`（G 无缝）
  - `grassland-ground-texture-c04-g-20261234-1024.png`（G 原图）
- 贴图从 `MAP-PILOT-03/` 与 `MAP-PILOT-04/` 同级目录直接复制，不要改名以外的任何修改。

## 3. 跑

```
Godot_v4.7.2-stable_mono_win64_console.exe --path <工程目录>
```

脚本按固定序列出图后自行退出，PNG 落到 `shots/`（绝对路径写在 `main.gd` 的 `OUT_DIR`，需按机器调整）。

## 4. 参数约定（比较公平性的前提）

- 四种材质共用同一个 `Sprite2D`、同一相机、同一中心点 `(1536,1536)`、同一缩放序列 `0.3125 / 0.625 / 1.0 / 2.0 / 4.0`。
- 平铺：`region_rect = 24576×24576` + `offset = (-12288,-12288)`，`texture_repeat = ENABLED`，纹理坐标走 repeat 包裹。
- 过滤：`LINEAR_WITH_MIPMAPS`；对照组用 `LINEAR`（不生成 mipmap）。
- 3×3 与四角接缝：临时把窗口改成 1152×1152，zoom 0.375 出 3×3 总览；zoom 1.0、相机落在 `(2048,2048)` 出四角接缝图。

## 5. 已知偏差

- 用运行时 `Image.load_from_file` 载入，绕过 `.import` 导入器，因此不反映 Godot 的导入转换（sRGB/压缩/mipmap 设置）。这是为了精确控制 mipmap 与过滤，代价是"导入后资源大小"没有实测值（已在报告第 8 节声明）。
- Compatibility 后端下无各向异性过滤，未开。
