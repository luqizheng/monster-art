# p2z16：Godot 4.8 房屋探针恢复基线

状态：**CANDIDATE / ENGINE-SMOKE PASS；房屋美术相似度未通过，不得作为正式资产或 Godot 集成验证。**

日期：2026-12-21

## 1. 本探针目标

p2z16 在新机器与 `C:\projects\monster-art` 工作副本中恢复 p2z11 的 31° 程序化房屋绘制链路，解决旧 `D:\kudi-godot` 外部工程不可访问、硬编码路径和 Godot 运行时缺失问题。

这里的 p2z16 指 **Godot house-only 可运行基线**，不是此前讨论过的“高分辨率 AI 单体 + inpaint”实验；若后续重启 AI 路线，应使用新的实验编号，避免两条路线混淆。

## 2. 实际运行环境

- Godot：`C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe`
- Godot 版本：`4.8.stable.mono.official.6b1d9928d`
- .NET：当前用户安装 `10.0.405`，运行时 `Microsoft.NETCore.App 10.0.16`
- 安装位置：`C:\Users\luqiz\AppData\Local\Microsoft\dotnet`
- GPU：日志识别为 `NVIDIA GeForce RTX 4060 Laptop GPU`
- 工程：[`harness/godot-harness-p2z16-house-only/`](../../../harness/godot-harness-p2z16-house-only/)

Godot mono 的 `GodotSharp/Tools/GodotTools.runtimeconfig.json` 要求 `net10.0` / `Microsoft.NETCore.App 10.0.0`。未安装 .NET 时，headless 导入会在 `hostfxr` 初始化阶段崩溃；安装 .NET 10 SDK 并设置 `DOTNET_ROOT` 后导入和窗口渲染均成功。

复现命令（PowerShell）：

```powershell
$dotnet = Join-Path $env:LOCALAPPDATA "Microsoft\dotnet"
$env:DOTNET_ROOT = $dotnet
$env:DOTNET_ROOT_X64 = $dotnet
$env:PATH = "$dotnet;C:\Windows\System32;$env:PATH"

& "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe" `
  --path "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05\harness\godot-harness-p2z16-house-only" `
  --position 80,80 --resolution 1280x720
```

## 3. 输入裁剪与非目标

该工程从仓库内 `godot-harness-p2z11-m8` 快照复制，已做以下最小恢复：

- `ROOT` 从旧机器绝对路径改为 `res://`。
- 截图输出改为 `res://shots`，文件名前缀改为 `m8-p2z16-baseline-`。
- 复制 `water_mask.png`、`road_mask.png`、`field_mask.png` 到工程可读取位置。
- 补齐纯色 `base_grass/base_soil/base_rock/detail_*` 与 `mask_onehot.png` 占位输入。
- 继续使用 `village-layout-p2z10.json` 的 12 栋房屋布局和 p2z11 `ObliqueHouse` 绘制参数。

以下内容**没有**恢复：

- 完整 M8 手绘地表贴图；当前地形仅用于确认相机、mask、道路、水面、农田和房屋绘制链路。
- `textures/sprites/` 下森林、灌木、岩石、芦苇等 L3 精灵；运行日志中这些加载错误会被跳过，因此 `placed=0` 指装饰精灵未放置，不代表房屋未绘制。
- `shadow-blob-taper.png`；当前房屋接触影仍是代码绘制的简单半透明 footprint。
- 旧 `D:\kudi-godot\map-pilot05-p2z12-m8-harness` 中可能存在的 p2z12 调整；当前基线代码等价于仓库保存的 p2z11 快照。

因此，本目录截图不能代表最终地表、植被、阴影或整体村庄美术效果。

## 4. 实际产物

完整运行日志：[`p2z16-run.log`](p2z16-run.log)

证据清单（含字节数与 SHA-256）：[`p2z16-evidence-manifest.json`](p2z16-evidence-manifest.json)

六张引擎输出：

| 视图 | 文件 | 缩放 | 日志耗时 |
|---|---|---:|---:|
| 全图适配 | [`m8-p2z16-baseline-map-fit.png`](m8-p2z16-baseline-map-fit.png) | 0.25 | 8.067 ms（含首轮波动） |
| 全图 2x | [`m8-p2z16-baseline-out-2x.png`](m8-p2z16-baseline-out-2x.png) | 0.50 | 6.700 ms |
| 聚落近景 | [`m8-p2z16-baseline-village.png`](m8-p2z16-baseline-village.png) | 1.00 | 6.633 ms |
| 聚落中景 | [`m8-p2z16-baseline-village-wide.png`](m8-p2z16-baseline-village-wide.png) | 0.50 | 6.667 ms |
| 农田上方 | [`m8-p2z16-baseline-field-upper.png`](m8-p2z16-baseline-field-upper.png) | 1.00 | 6.667 ms |
| 河岸 | [`m8-p2z16-baseline-river-bank.png`](m8-p2z16-baseline-river-bank.png) | 1.00 | 6.867 ms |

对照与放大：

- [`p2z16-demo-vs-baseline.png`](p2z16-demo-vs-baseline.png)：demo 村庄核心与 p2z16 中景总览。
- [`demo-village-core-3x.png`](demo-village-core-3x.png)：已归档 demo 的确定性裁剪放大。
- [`p2z16-south-row-4x.png`](p2z16-south-row-4x.png)：南排房屋 nearest 4x。
- [`p2z16-ne-row-4x.png`](p2z16-ne-row-4x.png)：东北排房屋 nearest 4x。

重新生成归档图：

```powershell
python "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05\harness\p2z16_review_sheet.py"
```

## 5. 判定

### 5.1 引擎/技术链路

**PASS（限定于独立 harness 的 Godot 4.8 导入与窗口截图）。**

Godot 4.8 完成资源导入，窗口模式自动跑完 6 个相机视图并保存 1280×720 PNG；稳定视图约 6.6–6.9 ms、273 draw calls、纹理内存约 33.9 MB。该结果不是目标游戏仓库的 Godot 集成验证，也不能替代主游戏版本、.NET 导出、碰撞、导航或运行时加载验证。

### 5.2 房屋视觉相似度

**FAIL / 仅可作为几何基线。**

与 [`demo-village-core-3x.png`](demo-village-core-3x.png) 对照，当前程序化房屋仍有明显差距：

1. 屋顶坡度和厚度感不足，demo 的陡坡屋面在小尺度下占比更大。
2. 墙面颜色偏浅、偏灰白，缺少 demo 的暖灰石材/泥墙和屋檐下暗部。
3. 12 栋房屋的体量、屋脊、门窗和间距过于统一，缺少烟囱、披屋、院墙、院落树和附属结构形成的轮廓变化。
4. 当前地形与植被为占位输入，道路、农田、水面和房屋之间的环境氛围不能与完整 demo 直接比较。
5. 接触影仍是简单几何偏移；缺少已讨论但尚未制作的统一软阴影/环境遮挡表现。

## 6. 下一步建议（PROPOSED，未获最终美术批准）

若继续引擎路线，建议另开 **p2z17 proportion/material pass**，只改房屋绘制参数和少量轮廓变化，不把它误称为正式建筑套件：

- 提高屋顶高度占比并压低可见墙身，先对齐 demo 小尺度剪影。
- 暖化并压暗墙面、加强屋檐下阴影和石基，但避免粗黑描边。
- 增加有限的烟囱/披屋/屋脊朝向变体；结构变体与颜色变体分开记录。
- 同步制作房屋落地接触阴影参数对照，阴影方向与已确认的左上光、右下投影一致。
- 每轮保留同 seed、同布局、同相机截图，避免把布局变化误判为房屋造型改善。

若目标是可复用手绘精灵而非程序化体块，则 p2z14/p2z15 已表明低分辨率 demo 直接生成或抠图均不稳定；更可行的是高分辨率重绘单体、明确 mask/inpaint 与接触阴影，或由真人美术制作统一锚点的整屋套件。
