# p2z30 全图统一太阳方向引擎阴影探针

状态：CANDIDATE / PROPOSED（未登记资产，未进入主游戏仓库，未做真人美术批准）
日期：2026-12-22
环境：Windows / Godot 4.8.stable.mono.official.6b1d9928d，Forward+ / Vulkan，RTX 4060 Laptop，窗口模式 1024×1024 截图

## 目的

回应用户口径：**“阴影应该都是 godot 程序去做的，这样可以模拟太阳方向等等”**。

本轮把阴影统一成一条管线：一个全局太阳参数（地面方位角 `az` + 高度角 `elev`）在 Godot 运行时同时驱动：

- 全部装饰精灵（林团、阔叶树、针叶树、灌木、岩石；芦苇等小品同理）—— `sprite_sun_shadow.gdshader`
- Hero House 房屋 —— `hero_sun_shadow.gdshader`（p2z29 的 footprint SDF 双层阴影改为同一 `sun_dir` 驱动）

不生成、不烘焙、不预投影任何阴影贴图：`sprite_sun_shadow` 直接采样精灵自身 alpha，`hero_sun_shadow` 用 footprint 解析计算。

## 太阳模型

- 地面方位角 `az`：以屏幕 +x（向右）为 0°，向 +y（向下）为正；`az=27°` 即光来自左上、影落右下（与原树影 `kx=0.62, ky=0.21` 方向一致）。
- 精灵影长：`shear = (cos az, sin az · ground_y) · CAL_K / tan(elev)`，`CAL_K=0.90`，`ground_y=cos40°≈0.766`（沿用建筑 40° 地面压缩）；基线 `az27 / elev54` 对应 `shear=(0.583, 0.227)`，接近旧离线参数 `(0.62, 0.21)`。
- 房屋影长：接触层 `3.6 × L`、投射层 `10.2 × L`，`L = shear_len / BASE_K（0.653）`。
- 三档实测参数见 `p2z30-sun-params.json`：

| 档位 | az | elev | 解释 | sprite shear | house contact/cast (world units) |
| --- | --- | --- | --- | --- | --- |
| afternoon | 27° | 54° | 基线，接近旧树影方向 | (0.583, 0.227) | 3.60 / 10.21 |
| noon | 65° | 72° | 高太阳，短影 | (0.124, 0.203) | 1.61 / 4.57 |
| evening | 14° | 44° | 低太阳，长影近水平向右 | (0.904, 0.173) | 5.14 / 14.56 |

## 画面与验证

同一场景（1024×1024 干净草地底图 `M1-SOURCE-LIB/validation/grass-surfacecurve-clean-seamless-1024-v2.png`，1:1 铺满）+ 6 个精灵根点 + 2 栋去影 Hero House（p2z29a，k=0.21）：

- `p2z30-sun-afternoon.png` / `p2z30-sun-noon.png` / `p2z30-sun-evening.png`：三档太阳的整幅截图。
- `p2z30-sun-compare.png`：3 列（三档太阳）× 2 行（整图 + 细节裁切）对照表。

实际通过项：

- 三档太阳下所有精灵与房屋阴影同步改变方向与长度，方向与阴影落点关系一致（eg. noon 时林团影子收短并偏下；evening 时长影近水平向右）。
- 精灵阴影轮廓来自自身 alpha（林团读出多棵树冠，针叶树为细锥影，灌木/岩石为弱短影），无需为每一类预生成贴图。
- 房屋阴影与树影共用同一 `sun_dir`，不再单独写死左上→右下偏移。

未完成 / 已知限制：

- 水面裁影（旧 `shadow.gdshader` 的 water_mask）、多影叠压加深（旧 `shadow-overlap-atten.json`）尚未迁入统一管线。
- 精灵阴影为单层乘法，重叠时按绘制顺序累乘，尚未做衰减/合并。
- 使用 3/4 精灵作为剪影源，未按几何体量区分树干/树冠；灌木与岩石只是同管线的弱化参数（strength 0.62 / 0.50），是否为低矮物体另设参数仍可调。
- 画面只在草地底图上验证，未回灌 M8 全图（M8 harness 依赖 `D:/kudi-godot` 未跟踪大纹理，本机不可直接重跑）。
- 芦苇未列入本轮截图场景，但可直接复用 `sprite_sun_shadow.gdshader`（需先校准其根部锚点；旧 M8 芦苇 anchor 为 (0,0)）。
- 所有输出仍为 CANDIDATE 探针，不构成资产登记或批准。

## 复现

```powershell
$proj = "assets\source\_working\world-map-pilot-v1\MAP-PILOT-05\harness\godot-harness-p2z30-sun-shadow"
$godot = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
$dotnet = Join-Path $env:LOCALAPPDATA "Microsoft\dotnet"
$env:DOTNET_ROOT=$dotnet; $env:DOTNET_ROOT_X64=$dotnet; $env:PATH="$dotnet;C:\Windows\System32;$env:PATH"
& $godot --headless --path $proj --import
& $godot --path $proj --resolution 1024x1024   # 出 shots/p2z30-sun-*.png + p2z30-sun-params.json
python assets\source\_working\world-map-pilot-v1\MAP-PILOT-05\harness\p2z30_review_sheet.py
```

## 文件清单

- 代码：`harness/godot-harness-p2z30-sun-shadow/{project.godot,main.tscn,main.gd,sprite_sun_shadow.gdshader,hero_sun_shadow.gdshader}`、`harness/p2z30_review_sheet.py`
- 本地小精灵纹理：`harness/godot-harness-p2z30-sun-shadow/textures/l3-*-game-*.png`（从 `M4-SPRITES/validation/` 复制，未修改）
- 复用 p2z29：`harness/godot-harness-p2z29-hero-engine-shadow/textures/hero-shadowless-*.png`（运行时相对路径读取，不重复拷贝）
- 证据哈希：`p2z30-evidence-manifest.json`