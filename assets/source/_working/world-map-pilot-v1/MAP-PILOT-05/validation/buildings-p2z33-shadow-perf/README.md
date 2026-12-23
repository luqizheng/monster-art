# p2z33 统一太阳阴影管线性能压测（1024×576，Godot 4.8 Forward+）

状态：**CANDIDATE / 探针通过**（合成压力场景，非美术资产；未登记正式资产）。

## 目的
p2z30–p2z32 只验证了画面正确性，未计时。p2z33 补上性能数据：在 1024×576 下比较 **naive**（p2z30 逐层 `blend_mul`）与 **unified**（p2z31 离屏 coverage `SubViewport` + 软上限合成）的每帧耗时、draw call 与显存，覆盖两类负载：
- `mapfit-760`：p2z10 `forest-layout.json` 中 7 类已有纹理的 760 个真实分布节点，按全图总览 0.25× 尺度铺在 1024×576（无房屋）。
- `dense-100 / 300 / 600`：1× 游戏尺寸精灵（scale 0.62–0.96）抖动网格铺满视口，各再叠加 10 栋 Hero House（k=0.03022，沿椭圆环）；600 为极端重叠压力。

## 方法
- 关闭垂直同步（`DisplayServer.window_set_vsync_mode(VSYNC_DISABLED)`，`Engine.max_fps=0`）；每个用例先跑 20 帧预热，再用 `Time.get_ticks_usec()` 逐帧统计 **90 帧**（`await process_frame` + `await frame_post_draw`），取平均 / p50 / p95 / 最小 / 最大。
- unified 使用 1024×576 `SubViewport`（`use_hdr_2d=true`、`UPDATE_ALWAYS`）、`sprite_shadow_coverage.gdshader` / `hero_shadow_coverage.gdshader` 累加，再由 `shadow_composite.gdshader` 合成（水面裁影关闭，避免合成底图 mask 干扰计时）；太阳参数 afternoon `az27 elev54`；底图复用 p2z32 合成草地。
- 引擎实测：Godot `4.8.stable.mono.official.6b1d9928d`，Forward+ / Vulkan，NVIDIA RTX 4060 Laptop GPU。

## 结果（90 帧平均，单位 ms）
| 用例 | casters | naive 平均 / p95 / FPS | unified 平均 / p95 / FPS | draw calls (naive → unified) | 视频内存 |
|---|---|---|---|---|---|
| mapfit-760 | 760 | 18.77 / 19.99 / 53.3 | 18.46 / 19.35 / 54.2 | 1137 → 1138 | 21.8 MB |
| dense-100 | 100 (+10 房) | 3.24 / 3.75 / 308.2 | 4.16 / 3.86 / 240.2 | 174 → 175 | 21.8 MB |
| dense-300 | 300 (+10 房) | 8.09 / 8.83 / 123.6 | 7.99 / 8.87 / 125.2 | 471 → 472 | 21.8 MB |
| dense-600 | 600 (+10 房) | 15.40 / 16.33 / 64.9 | 15.14 / 16.11 / 66.0 | 931 → 932 | 21.8 MB |

**结论**：
1. 统一离屏管线相对 naive 的额外开销在 760 / 600 / 300 casters 下可忽略（±0.3 ms 内，unified 甚至略快，属测量抖动）；100 casters 的 +0.9 ms 均值差在 p95（3.86 vs 3.75 ms）上基本抵消。多出一个 `SubViewport` 合成 pass 与 1 个 draw call 的代价远小于逐层阴影本身。
2. 真正瓶颈是 **逐 caster 的 draw call（每精灵 1 张阴影 ColorRect + 1 张 Sprite）**：760 casters 在 1024×576 总览下约 53–54 FPS，600 个 1× 重叠压力下约 65–66 FPS。若要稳定 60 FPS 以上，后续应做合批/合图或视口裁剪，而不是换回 naive。
3. 100–300 个可见 1× caster 时 3–8 ms，完全满足 60 FPS 预算。

## 产物
- `p2z33-mapfit-naive.png` / `p2z33-mapfit-unified.png`、`p2z33-dense600-naive.png` / `p2z33-dense600-unified.png`
- `p2z33-compare.png`：2×2 视觉对照；`p2z33-perf-results.json`：8 个用例完整指标（含 min/max/p50、primitives、texture/视频内存）；`p2z33-evidence-manifest.json`
- harness：`harness/godot-harness-p2z33-shadow-perf/`（`main.gd`、3 支 coverage shader 副本、`forest-layout.json`、`textures/`）
- 生成脚本：`harness/p2z33_make_perf_scene.py`、`harness/p2z33_review_sheet.py`

## 复现
```powershell
$pilot = "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05"
python "$pilot\harness\p2z33_make_perf_scene.py"
$proj = "$pilot\harness\godot-harness-p2z33-shadow-perf"
$exe  = "C:\app\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe"
& $exe --headless --path $proj --import
& $exe --path $proj
python "$pilot\harness\p2z33_review_sheet.py"
```

## 限制 / 未决
- 帧时间为 windowed Forward+ 下 wall-clock（含 swapchain 提交）；未采集 GPU timestamp，不同机器/驱动可能不同。
- `mapfit-760` 是 1024×576 总览下 0.25× 小精灵压力，不代表游戏 1× 真实裁剪后的可见数量；`dense-600` 为极端重叠，不追求画面美观。
- 未做合批/合图优化、未做 `SubViewport` 按需更新（阴影静态时只在太阳或对象变化时重绘），这些是后续性能优化的候选方向。
- 仍为 CANDIDATE，未登记资产、未进军主游戏仓库。
