# 豆包大神 — 草地贴图自拟方案执行记录（D 方案）

> 后续轮次：本目录 R2/ 为三层尺度分离方案（2026-12-15），见 [R2/README.md](R2/README.md)。本文件记录的是 R1（两层方案）。
> **状态说明（2026-12-15 清理）**：R1 与 R2(sat 0.85) 均已被 R2M(sat 0.78) 取代。本文件引用的 R1 图片及 `validation/godot/` 截图已从工作树移除，可从 commit `c34baed` 取回；当前唯一有效资产见 `R2/README.md` §13。

状态：**候选稿（candidate）**。按 `AGENTS.md`，AI 生成输出不是正式资产，本目录不推进 `approved`、不创建 Release、未登记 `manifests/assets.yaml`。
执行时间：2026-12-15。分支：`main`。参照对象：`MAP-PILOT-03` 候选 A / F、`MAP-PILOT-04` 候选 G（`G-20261234` 无缝版）。

---

## 1. 一句话结论

在 `MAP-PILOT-04` 的 G 轮三条未通过项里，**「默认视角 4×2 同构重复」按设计被消掉了**（改为 2048 无缝细节层 + 4096×2304 唯一低频底图），**「整体偏亮」被压到目标带**（139.3 → 118.3）；**「4× 放大笔触发虚」没有解决**（同密度下 2048 只是把周期从 640 px 拉到 1280 px，放大倍率不变）。另有新问题：**1:1 对比度反而下降**（sd 6.49 → 3.72，画面更"平"）。综合判定 **CONDITIONAL PASS**。

---

## 2. 方案与实现

### 2.1 两层结构

| 层 | 文件 | 尺寸 | 作用 | 摆放 |
| --- | --- | --- | --- | --- |
| 细节层 | `grassland-detail-seamless-2048-graded.png` | 2048² | 提供手绘笔触与材质颗粒，绝对无缝 | 平铺，1 texel = 1 世界单位 → 周期 2048 单位 |
| 低频底图 | `grassland-base-lowfreq-4096x2304.png` | 4096×2304 | 大尺度色斑与色温变化，唯一（不平铺） | 与地图 extent 1:1 对齐，一次铺满 |

这样做的理由：地图 extent 正好 4096×2304，任何"平铺贴图"在默认视角（0.3125 缩放，整幅 1280 px）下周期必然只有 320–640 px，必然看出重复。把**大块色斑从可平铺层搬到唯一底图层**，重复就只剩细颗粒，肉眼不可辨。

### 2.2 与自拟规格的偏差（必须记录）

| 自拟项 | 实际做法 | 原因 |
| --- | --- | --- |
| 二/三阶 hires 挂 SDXL Tile ControlNet（strength 0.45） | **未挂** | 服务器 `models/controlnet` 只有 `instantid`，无 SDXL Tile |
| 4 张 2048 羽化焊成 1 张 2048 主图 | **未采用**，改为单张 2048 + 唯一低频底图 | 2×2 焊接会把内接缝带进中心裁切区，反而引入新周期 |
| 亮度靠提示词控制在 112–122 | **改为确定性调色** | 提示词控亮度不可靠：hires 后实测 137.9 / 138.9 / 138.7 / 146.5 / 162.7 |

---

## 3. ComfyUI 设置（可复现）

服务：`10.1.1.200:8188`，容器 `comfyui`，ComfyUI 0.42.1，RTX 5070（12 GB，其中约 7 GB 被常驻占用）。模型 `sd_xl_base_1.0.safetensors`。

### 3.1 提示词

正向（`workflows/prompt-positive.txt`，节选核心句式）：

```
Seamless tileable grass ground material texture, flat ground surface sample, material swatch.
pure top-down orthographic ground surface, flat, no perspective, no horizon, no lighting
Natural mid-tone grass green base with soft yellow green and light olive variation, moderate saturation, mid brightness, not neon, not washed out pale.
Visible broad patches of slightly different green shades across the square, uneven paint density, gentle irregular colour transitions over wide regions
reads as one large continuous grassland surface seen from very high altitude
medium length brush marks with varied directions, soft pigment layering, restrained painterly strokes that read as painted ground, never resolving into single blades
Flat material texture only, not a scene, not a landscape painting, not a map illustration.
```

负向（`workflows/prompt-negative.txt`）：G-V4 那串物件/场景词（草叶、灌木、树、石头、道路、天空、透视、3D 渲染、阴影、文字等）＋ `neon green, oversaturated colours, washed out pale, uniform noise, flat even fill`。

**踩坑**：第一版提示词用了 `Low visual contrast, low detail density`，出图是"绒布/均匀噪声底"，直接落入用户早前写明的排除项"绿色过于单调、像噪声底图"。版本差异不是参数，而是提示词里有没有 `broad patches of slightly different green shades` + `uneven paint density` 这两句。**结论：SDXL 上"低对比"不等于"有层次"，必须显式要求大块色区与不均匀笔密度。**

### 3.2 三段式链路与参数

| 阶 | 起点 | 尺寸 | sampler | steps | cfg | denoise |
| --- | --- | --- | --- | --- | --- | --- |
| S1 生成 | 空 latent | 1024² | dpmpp_2m + karras | 28 | 6.5 | 1.0 |
| S2 放大 | S1（lanczos） | 1536² | dpmpp_2m + karras | 24 | 6.0 | 0.40 |
| S3 放大 | S2（lanczos） | 2048² | dpmpp_2m + karras | 20 | 5.5 | 0.30 |

seed 20261245 / 46 / 47 / 48，batch 1，每张独立 seed。废稿 seed 20261241（v1 提示词）。

### 3.3 seed 台账（prompt_id → 输出）

| seed | S1 1024 | S2 1536 | S3 2048 |
| --- | --- | --- | --- |
| 20261245 | `26b4ea27-1c91-4d23-859c-ab6362837167` → `s2_00001` | `b97a5898-a669-45b4-8db2-a6c8763f09d9` → `h1_00001` | `4cae6c2f-e8e9-43df-bf84-2c5c076d8f56` → `h2_00001` |
| 20261246 | `292dfb66-94c8-483e-a23e-311ed45fce58` → `s2_00003` | `fd3d9937-cd19-46f7-906f-41ab37efae89` → `h1_00002` | `b1a31a50-89a3-4ca5-8784-ce6247d0a0b6` → `h2_00002`（**选为 master**） |
| 20261247 | `51d8c936-ce5b-494d-ac7a-b1f290d7941f` → `s2_00004` | `f6cdab6c-6bfc-4de5-862f-55bb81187565` → `h1_00003` | `f5e74a28-af7c-48d2-9381-89111134dd6d` → `h2_00003` |
| 20261248 | `859a2cf5-6981-4123-97d3-5d1cd58988b3` → `s2_00005` | `1b8884fd-492a-4c67-b481-21b8fd16bf48` → `h1_00004` | `e97c6847-c6f3-475f-b4a4-c3f6c399b632` → `h2_00004` |

选中 20261246 的理由：2048 阶段亮度居中（mean 137.9），sd 最大（4.3，变化最多），无过曝。seed 48 在 1536 阶段就到了 mean 162.7、sd 2.4，属过曝发白，直接淘汰。

工作流 JSON 全部落在 `workflows/`（`wf-db_s2_*.json`、`wf-db_h1_*.json`、`wf-db_h2_*.json`、`wf-db_seam1.json`、`wf-db_seam2.json`），可直接提交到 `/prompt`。

### 3.4 无缝化（offset + 遮罩 inpaint 两遍）

1. `roll(1024,1024)` 把接缝挪到画面中心，边缘 band 200 px 羽化做遮罩（blur 48），inpaint `denoise 0.55 / steps 24 / cfg 6.5`，prompt_id `0fa7b586-a19c-4232-be43-a50ba441f29e`。
2. 回滚 roll 后再 `roll(1536,512)`，band 160 px、blur 40，`denoise 0.50`，prompt_id `402a021a-cccb-47ba-9fef-513af53eeca3`。
3. 两遍都是 `SetLatentNoiseMask`，遮罩 alpha 来自预处理脚本生成的 PNG（透明 = 重绘）。

结果：边缘行列均值 135.3–135.9（无边缘发亮），但 sd 由 4.3 稀释到 3.3（inpaint 平均化）。

### 3.5 确定性调色

`ColorMatrix` 线性拉伸：`k = 1.60`、`bias = (118 − 1.6 × 135.9)/255 ≈ −0.427`，三通道同值。
→ `mean 118.1 / sd 5.2`，落在自定 112–122 / 5.0–6.5 带内。

再出一版低饱和变体 `-muted.png`：饱和度 −18%（sat = 0.82），亮度不变（mean 118.1 / sd 5.21），用于贴近 G/A 的灰绿基调。

### 3.6 低频底图生成

调色后的 2048 平铺到 4096×2304 → 降到 256×144 再放大（强模糊）→ 叠加 4 个大椭圆 PathGradientBrush 色斑（alpha 18–26）→ 降到 512×288 再放大 → `mean 119.0 / sd 3.2`，5.4 MB。

---

## 4. Godot 侧验证

环境：Godot `4.7.2.stable.mono.official.ed1daf0bf`（`C:\App\Godot_v4.7.2-stable_mono_win64`），GL Compatibility 后端，RTX 4060 Laptop。独立验证工程 `harness/`（`project.godot.txt` + `main.gd` + `main.tscn`），不触碰 `monster` 主游戏。

材质与摆放：

- 底图层：`Sprite2D`，`centered = false`，贴图 4096×2304，位置 `(0,0)`，即 1 texel = 1 世界单位。
- 细节层：`Sprite2D`，`region_enabled` + `region_rect = 24576²`，`texture_repeat = ENABLED`，`offset = −12288`，`modulate.a = 0.55`（验证用的近似叠加，正式实现建议走 shader 的 multiply/overlay）。
- 过滤：两层都 `LINEAR_WITH_MIPMAPS`，`generate_mipmaps()` 在加载后手动调用。
- 相机：正交 `Camera2D`，中心 `(2048, 1152)`，缩放 0.3125 / 0.625 / 1.0 / 2.0 / 4.0，窗口 1280×720。
- 出图方式：`await RenderingServer.frame_post_draw` 后 `get_viewport().get_texture().get_image()` 保存 PNG（避免逐帧累积误差）。

### 4.1 亮度/对比度实测（截图实测，非估算）

| 状态 | G（`G-20261234` 无缝，1024 单层） | D（正常版，双层） | Dm（低饱和版） |
| --- | --- | --- | --- |
| 世界默认视角 0.3125 | mean 139.3 / sd 3.23 | **mean 118.3 / sd 4.20** | mean 118.3 / sd 4.19 |
| 1:1 缩放 | mean 139.0 / sd 6.49 | **mean 118.4 / sd 3.72** | — |

亮度问题解决（139 → 118，落进 112–122）。但 1:1 的 sd 从 6.49 掉到 3.72，说明**近视角的层次比 G 更"平"**，这是本轮的新弱点，不是优点。

### 4.2 截图清单（`validation/godot/`）

- `D-z0.3125.png` / `D-z0.6250.png` / `D-z1.0000.png` / `D-z2.0000.png` / `D-z4.0000.png` — 双层四档＋最大放大
- `D-tile3x3-detail.png` — 细节层 3×3 平铺（2048 格律，3072,3072 为中心，0.1875 缩放，1:1 覆盖 3 格）
- `D-junction-1to1.png` — 落在 `(2048,2048)` 的四角接缝点，1:1 观察
- `Dm-z0.3125.png` / `Dm-z0.6250.png` / `Dm-z1.0000.png` / `Dm-z2.0000.png` / `Dm-z4.0000.png` / `Dm-tile3x3-detail.png` / `Dm-junction-1to1.png` — 低饱和版同条件
- `compare-world-default-G-vs-D.png` — 世界默认视角 G（上）/ D（下）
- `compare-zoom-ladder-G-vs-D.png` — z1 / z2 / z4，上排 G、下排 D，均裁中心 640×360
- `compare-3way-world-and-1to1.png` — G / D / Dm 三向，各两档

### 4.3 逐项判定

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| 横向/纵向/四角接缝 | 通过 | `D-junction-1to1.png` 落在四角交界点，1:1 无任何亮线或色断 |
| 3×3 平铺规律性 | 通过 | `D-tile3x3-detail.png` 无机读网格、无 9 宫格色差 |
| 世界默认视角重复 | 通过（相对 G 明显改善） | `compare-world-default-G-vs-D.png`：G 上排可见 2×2 同构色斑块，D 下排只剩细颗粒，无块状同构 |
| 整体亮度 | 通过 | 139.3 → 118.3 |
| 草地是否过于平坦 | **不通过** | 1:1 sd 3.72 vs G 6.49；画面读感偏"平涂" |
| 是否有可辨识手绘质感 | 临界 | 1:1 有大块 soft blotch 与短笔触，但笔触边缘偏软，不如 A 的笔触"立" |
| 最大缩放（4×） | **不通过** | `D-z4.0000.png` 为大片柔斑，无材质颗粒；`compare-zoom-ladder` 下排 4× 明显比上排更糊 |
| 方向性笔触 / 明显规律 | 通过 | 无明显单向条纹 |
| 缩放闪烁/失真 | 通过 | mipmap 正常，各档无摩尔纹、无跳变 |
| 是否像草坪摄影 | 通过（不像） | 无草叶分野，纯手绘材质读感 |
| 色相基调 | 偏艳（可修正） | D 明显比 G/A 更黄绿鲜艳；`-muted.png`（−18% sat）已给出，观感接近 G 的灰绿 |

---

## 5. 已知问题与技术风险

1. **4× 放大仍是柔斑**。原因不是分辨率不够，而是**版面密度不变**：细节层 1 texel = 1 世界单位，放大 4× 就是 1 texel → 4 px，2048 与 1024 在这一档的模糊程度相同，2048 只买到"更长的重复周期"。真正的解法是**在高缩放下再叠一层更小尺寸的细节贴图（texel 密度随缩放提高）**，或者让地图在地面 shader 里做 zoom-dependent detail blend。这属于游戏渲染侧改造，本轮不做。
2. **1:1 对比度不足**。两遍 inpaint 把 sd 从 4.3 稀释到 3.3，靠 k = 1.6 拉回 5.2；再拉会明显加噪（已试）。要更"立"的笔触，只能**减少 inpaint 覆盖面积**（band 从 200/160 收窄到 120/96，或用镜像焊接替代 inpaint），代价是接缝风险上升。
3. **显存成本**。细节层 2048² RGBA ≈ 16.8 MB（含 mipmap ≈ 22 MB）；底图 4096×2304 RGBA ≈ 37.7 MB（含 mipmap ≈ 50 MB）。草地两层合计约 **73 MB 显存**，且底图不平铺意味着没有 LOD 削减空间。建议底图降到 2048×1152（≈18 MB）或切 2×2 分块按视口加载。
4. **叠加方式是验证近似**。harness 用 `modulate.a = 0.55` 的普通 alpha 混合，正式实现建议改 multiply 或 overlay，并用 shader 完成；当前判定只对这一近似有效。
5. 底图只在 extent 内有效，方形视口超出世界边界时会看到深色带（`D-tile3x3-detail.png` 之外的构图可见），这属世界边界表现，非贴图缺陷。

---

## 6. 结论与建议

**CONDITIONAL PASS** — 建议进入视觉与技术双审核，但携带以下限定：

- 以 `-muted.png`（−18% 饱和）为送审版本，不要用正常版（色相偏艳）。
- 送审时必须写明：**4× 放大不达标**，需要游戏侧 zoom-dependent detail 或第二细节层；若审核口径要求"最大缩放可辨识材质"，则本轮应为 **FAIL**，需先解决密度问题再送审。
- 1:1"偏平"建议在下一轮通过收窄 inpaint band（200→120）换取对比度，属可预期的小改动。

下一轮（如需）最小改动清单：

1. band 200/160 → 120/96，重跑两遍无缝，对比 sd 与接缝。
2. 底图分辨率降到 2048×1152，看默认视角是否仍能压住重复。
3. 增加一层 1024²、覆盖 512 世界单位的"近景细节"贴图，仅在缩放 ≥ 2 时淡入，专门解决 4×。

---

## 7. 文件清单与哈希

| 文件 | 尺寸 | SHA-256（前 16 位） |
| --- | --- | --- |
| `grassland-detail-seamless-2048-graded.png` | 2048² / 6.84 MB | `2f616d9ff30dfcfe…` |
| `grassland-detail-seamless-2048-muted.png` | 2048² / 6.91 MB | `00226fed5add3182…` |
| `grassland-base-lowfreq-4096x2304.png` | 4096×2304 / 5.41 MB | `d48feab9e0ab5aa4…` |
| `grassland-detail-1to1-crop-700.png` | 700² / 0.78 MB | `a200f01850018812…` |

完整哈希由 `Get-FileHash -Algorithm SHA256` 在提交前计算；本表只截前 16 位，完整值见提交说明。

`workflows/` 含 14 份 payload 与两份提示词原文；`harness/` 含 `main.gd`、`main.tscn`、`project.godot.txt` 与两份合成脚本（`make_compare.ps1`、`make_compare3.ps1`）。

---

## 8. 复现方式

1. 起 Godot 4.7.2，把 `harness/` 三份文件还原成工程（`project.godot.txt` 改名 `project.godot`）。
2. `tex/` 放 `base-4096x2304.png`（= `grassland-base-lowfreq-4096x2304.png`）与 `detail-2048-seamless.png`（= `grassland-detail-seamless-2048-graded.png`）；跑低饱和版时再加 `detail-2048-seamless-muted.png` 并用 `-- --muted` 启动。
3. 命令行：`Godot_v4.7.2-stable_mono_win64_console.exe --path <工程>`，截图落在 `D:/kudi-godot/doubao-harness/shots`（脚本内绝对路径，按需改）。
4. 合成对比图：先 `make_compare.ps1`，再 `make_compare3.ps1`（依赖 `MAP-PILOT-04/validation/godot` 的 G 截图）。

本目录未做的事：未登记 `manifests/assets.yaml`、未更新 `prompts/environments/grassland-ground-texture-v2.md`（提示词版本变更需单独走一次文档提交）、未推动 `approved`、未创建 Release。

