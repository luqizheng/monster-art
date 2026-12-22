# p2z31 统一太阳阴影管线：水面裁影 + 重叠软上限

状态：CANDIDATE / PROPOSED（未登记资产，未进入主游戏仓库，未做真人美术批准）
日期：2026-12-22
环境：Windows / Godot 4.8.stable.mono.official.6b1d9928d，Forward+ / Vulkan，RTX 4060 Laptop，窗口模式 1024×1024 截图

## 目的

补齐 p2z30 留下的两个缺口（当时在 AGENTS.md §3.1 与 p2z30 README 中明确记为未迁移）：

1. **水面裁影**：旧 `shadow.gdshader` 用 water_mask 防止影子落进水面；p2z30 的太阳阴影没有该能力。
2. **多影重叠衰减**：p2z30 每个阴影是独立 `blend_mul` 图层，密林重叠会逐层相乘发黑；旧 M8 用离线 `shadow-overlap-atten.json` 逐精灵降 strength 规避。

p2z31 改成真正的运行时统一管线：

- 所有精灵与房屋的阴影改为输出 **coverage**，用 `blend_add` 累加到一张离屏 `SubViewport` 阴影缓冲（`sprite_shadow_coverage.gdshader` + `hero_shadow_coverage.gdshader`，几何/太阳模型与 p2z30 完全一致）。
- 合成着色器 `shadow_composite.gdshader` 只乘色一次：
  - 覆盖度软上限（单调分段）：`cov <= 0.86` 原样通过；超过后按 `0.86 + (0.92 - 0.86) * (1 - exp(-(cov - 0.86)/0.50))` 渐近收敛到 `0.92`，重叠再密也不会变成黑色；
  - 水面裁影：`wet = water_mask.r`，`a *= 1 - smoothstep(0.10, 0.35, wet)`（沿用旧管线的 0.10–0.35 软过渡）；
  - 统一冷调 tint `(0.43, 0.47, 0.50)`，不再按类别分两套乘色。
- 不需要离线预计算“逐精灵衰减系数”，所有重叠衰减在 GPU 合成阶段完成。

## 场景与对照

测试底图是**合成的技术验证底图**（不是美术资产）：干净草地 + 程序化右侧河道 + 左下方小池塘，配套对齐的 `water_mask_1024.png`，由 `harness/p2z31_make_pond_test.py` 生成。场景内放 11 个精灵（含左侧密林组、河岸投射者、塘边投射者）与 2 栋去影 Hero House；另设重叠压力组（3 个林团 + 3 棵阔叶沿光向紧贴）。

输出 6 张整图 + 2 张放大对照：

- `p2z31-naive-afternoon.png`：复刻 p2z30 管线（逐层 `blend_mul`、无水面裁影、无软上限），直接通过动态加载 p2z30 shader 源码渲染。
- `p2z31-unified-afternoon-wateroff.png`：统一缓冲 + 软上限，关闭水面裁影。
- `p2z31-unified-afternoon.png`：统一缓冲 + 软上限 + 水面裁影（午后 az27 / elev54）。
- `p2z31-unified-evening.png`：同一管线在低太阳 az14 / elev44 下，长影更明显，河岸/塘边裁切更明显。
- `p2z31-overlap-naive.png` / `p2z31-overlap-unified.png`：重叠压力组（同一午后太阳）。
- `p2z31-compare.png`：3×2 汇总对照；`p2z31-water-cut-zoom.png`、`p2z31-overlap-compare.png`：两张放大对照。

## 实测结果

Godot 4.8 窗口渲染全部 6 张成功（`[shot] ... 1024x1024`）。

| 项 | 实测 | 说明 |
| --- | --- | --- |
| 水面裁影 | 与 water-off 版相比，水面 mask>60 区域共 7422 个像素发生变化，单像素平均通道最大差 68.3 | 塘边树影、河岸房屋投影不再染暗水面；草地一侧投影保留，在岸线处按 0.10–0.35 软过渡截断（见 `p2z31-water-cut-zoom.png`） |
| 重叠软上限 | 压力区 (200,250)–(600,450)：naive 平均亮度 104.4 → unified 105.5；暗于 45 的像素 4922 → 1967（-60%） | naive 中重叠核心接近黑色；unified 保持草地纹理可读、重叠处最深被压到统一 tint 上限（见 `p2z31-overlap-compare.png`） |
| 太阳参数联动 | 统一管线在 afternoon / evening 两档下树影、房屋影、水面裁切位置同步变化 | 与 p2z30 同一套 `shear = sun_dir * CAL_K / tan(elev)` 与 house `sun_dir * length` |

指标明细见 `p2z31-metrics.json`。

## 未完成 / 已知限制

- 合成池塘底图仅用于技术验证，不能作为美术资产或最终地图画面引用；真实 M8 地图上的水面 mask 仍因 `D:/kudi-godot` 纹理缺失无法本机重跑。
- SubViewport 缓冲方案增加一次全屏离屏 pass；本探针未做性能计时（`SubViewport.use_hdr_2d=true` 以保留 >1 覆盖度，若目标环境不支持需验证 8-bit clamp 下的退化表现）。
- 统一 tint 由“树冷 / 房屋暖”改为全图单一冷调；若美术希望房屋更暖可再加分支或分层缓冲。
- 精灵阴影仍是 2D 剪影投影近似，重叠时只看覆盖度不看遮挡体（房屋被树影覆盖等物理遮挡关系未模拟）。
- 全部输出仍为 CANDIDATE 探针，不构成资产登记或批准。

## 复现

```powershell
$pilot = "assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
python "$pilot\harness\p2z31_make_pond_test.py"
$proj = "$pilot\harness\godot-harness-p2z31-sun-shadow-water-overlap"
$godot = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
$dotnet = Join-Path $env:LOCALAPPDATA "Microsoft\dotnet"
$env:DOTNET_ROOT=$dotnet; $env:DOTNET_ROOT_X64=$dotnet; $env:PATH="$dotnet;C:\Windows\System32;$env:PATH"
& $godot --headless --path $proj --import
& $godot --path $proj --resolution 1024x1024
python "$pilot\harness\p2z31_review_sheet.py"
```

## 文件清单

- `harness/godot-harness-p2z31-sun-shadow-water-overlap/{project.godot,main.tscn,main.gd,sprite_shadow_coverage.gdshader,hero_shadow_coverage.gdshader,shadow_composite.gdshader}`
- `harness/godot-harness-p2z31-sun-shadow-water-overlap/textures/`：合成测试底图与水面 mask，以及从 p2z30 复制的 7 张小精灵纹理
- `harness/p2z31_make_pond_test.py`、`harness/p2z31_review_sheet.py`
- 本目录：6 张整图、`p2z31-compare.png`、`p2z31-water-cut-zoom.png`、`p2z31-overlap-compare.png`、`p2z31-metrics.json`、`p2z31-evidence-manifest.json`