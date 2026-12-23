# p2z32 村庄尺度（1024×576 1× 地图）统一太阳阴影验证

状态：**CANDIDATE / 探针通过**（合成技术底图，非美术资产；未登记正式资产）。

## 目的
p2z30/p2z31 的整图实测都在 1024×1024 近景（房屋按 k=0.21 放大到约 237 px 宽）上进行。p2z32 把 p2z31 的统一太阳阴影管线放到真实 **1024×576 村庄尺度**：10 栋完整 Hero House 按 p2z28 统一地图缩放 `k=0.03022`（主体约 34 px 宽）沿环形土路布置，12 个 M4 精灵（2 林团 + 6 树木 + 灌木 + 岩石）按地图尺度（约 0.66–0.80× 游戏尺寸精灵）放在村内、塘边与河岸，检查 1× 读感、阴影方向一致性、水面裁影与重叠软上限是否仍然成立。

## 场景与口径
- 底图：`harness/p2z32_make_village_test.py` 生成的合成测试底图 `backdrop_village_1024x576.png`（干净草地 + 环形土路 + 右下池塘 + 右侧河道）及对齐的 `water_mask_1024x576.png`（mask>60 共 58145 px）。
- 房屋：10 栋，屋顶类型循环 plaster-tile / timber-thatch / stone-shingle / plaster-tile-wing；root 沿椭圆环（中心 (392,300)，rx=150，ry=52）外缘布置，k=0.03022，锚点沿用 `(768,1002)`（1536² 去影精灵）。
- 阴影：直接复用 p2z31 的 `sprite_shadow_coverage.gdshader` + `hero_shadow_coverage.gdshader` + `shadow_composite.gdshader`（离屏 `SubViewport` coverage 累加 → 软上限 0.86/0.92/0.50 → water_mask `smoothstep(0.10,0.35)` 裁影 → 统一冷调 tint `(0.43,0.47,0.50)`）；太阳参数与 p2z30/p2z31 相同：afternoon `az27 elev54`、evening `az14 elev44`。
- 对照：naive 版动态加载 p2z30 shader 源（逐层 `blend_mul`，无软上限、无水面裁影）作为基线。

## 产物
- `p2z32-naive-afternoon.png`：naive 基线（p2z30 逐层乘色）。
- `p2z32-unified-afternoon-wateroff.png`：统一管线，关闭水面裁影。
- `p2z32-unified-afternoon.png`：统一管线完整版（午后）。
- `p2z32-unified-evening.png`：统一管线完整版（傍晚长影）。
- `p2z32-compare.png`：2×2 整图汇总；`p2z32-zoom-details.png`：村庄环 / 塘边树 / 河岸树 2× 局部三行对照（naive / unified / evening）。
- `p2z32-backdrop-village-1024x576.png`、`p2z32-water-mask-1024x576.png`：合成底图与对齐水面 mask 归档副本。
- `p2z32-metrics.json`：量化指标；`p2z32-evidence-manifest.json`：证据清单（路径 + sha256）。

## 量化结果
| 项 | 结果 |
|---|---|
| 1× 村庄读感 | 10 栋 34 px 宽房屋沿环形土路清晰可辨，屋顶/墙体/落地锚点在 1× 成立，彼此无重叠、无明显抢色 |
| 阴影方向与伸缩 | 午后 / 傍晚同一帧内房屋与所有树木阴影同步转向与伸长；傍晚影长明显大于午后（见 `p2z32-compare.png` D） |
| 水面裁影（午后 wateroff vs on） | 水面 mask>60 区域 682 个像素被裁回，单像素平均通道最大差 60.0、平均差 29.0；放大对照可见塘边树影在岸线截断、河岸树影不过水 |
| naive vs unified（午后） | 全图 6838 像素存在差异，最大平均通道差 61.3；暗像素（亮度<75）9450 → 9048（-4.3%，1× 尺度下阴影面积小，差异集中在重叠与岸线处） |

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
python "$pilot\harness\p2z32_make_village_test.py"
$proj = "$pilot\harness\godot-harness-p2z32-village-scale"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj --resolution 1024x576
python "$pilot\harness\p2z32_review_sheet.py"
```
引擎实测：Godot `4.8.stable.mono.official.6b1d9928d`，Forward+ / Vulkan，RTX 4060 Laptop；四张截图均为 1024×576。

## 文件清单
- `harness/godot-harness-p2z32-village-scale/{project.godot,main.tscn,main.gd,sprite_shadow_coverage.gdshader,hero_shadow_coverage.gdshader,shadow_composite.gdshader,village-scale-layout.json}`
- `harness/godot-harness-p2z32-village-scale/textures/`：合成底图/水面 mask + 7 张复制的 M4 精灵
- `harness/p2z32_make_village_test.py`、`harness/p2z32_review_sheet.py`
- 本目录：4 张整图、`p2z32-compare.png`、`p2z32-zoom-details.png`、`p2z32-metrics.json`、底图与 mask 归档副本、`p2z32-evidence-manifest.json`

## 限制 / 未决
- 底图为**合成技术底图**，不是可交付地形；水面与土路为程序化平涂，不代表 L4/L5 最终材质。
- 树/灌木/岩石精灵仍为 31° 候选口径（是否随房屋统一 40° 仍 OPEN）；树林分布、芦苇与 M8 真实全图回灌未做。
- 建筑朝向仅用固定 3/4 方向精灵表达；1× 下房屋阴影较短，重叠软上限的收益不如 p2z31 密林压力组明显。
- 仍为 CANDIDATE，未登记正式资产、未进军主游戏仓库。
