# 豆包大神 R2 — 草地地表方向复核与重做（三层尺度分离）

状态：**候选稿（CANDIDATE）**。未登记 `manifests/assets.yaml`、未推进 `approved`、未创建 Release、未修改主游戏。
日期：2026-12-15 ｜ 上承 `豆包大神/`（R1 两层方案）与 `MAP-PILOT-03/04`。

---

## 1. 结论先行

- **G 方向值得保留，但不能按 G 继续微调**：G 的「无色草叶 + 世界尺度」是对的，缺的是笔触硬度与近景细节，这两项靠调 G 的提示词/参数拿不到（G-02 与 R1 都试过）。
- **不回到 A 的满铺笔触**：A 在 1:1 与 4× 下是密集独立草叶（`grassland-ground-texture-c03-a-simple-1024.png` 整幅即为草叶场），直接违反本次方向的「不能变成一堆独立草叶或草簇」「不希望密集、清晰、独立的草叶」。
- **本轮做法**：把「尺度」与「笔触」拆到不同的贴图层，用确定性后处理恢复笔触硬度，而不是继续让模型同时管这两件事。R2 在 1:1 与 4× 的对比度分别为 **5.27 / 5.19**（R1 为 3.71 / 3.36，G 为 6.51 / 5.10），同时默认视角没有同构重复块。
- **判定：CONDITIONAL PASS**，可进入视觉/技术双审核，但需带 3 条限定（见 §9）。

---

## 2. 依据

| 文档 | 本轮的约束 |
|---|---|
| `docs/art-direction/art-bible-v0.1.md` §1/§2/§5/§6/§7/§14 | 奇幻写实、精致地图插画感、世界可读性优先、细节密度随观察距离变化、纹理成本与屏幕占比匹配 |
| `docs/decisions/visual-decisions.md` VIS-017 | 纯 2D 正上方 Top-down，连续缩放，最大缩放止于完整城市地图细节；不采用等距/斜视/2.5D |
| `prompts/global/monster-style-core-v1.md` | 全局前缀只用风格约束，不替代资产 brief |
| `prompts/environments/grassland-ground-texture-v2.md`（DRAFT, 2.1.0） | G/D/F 档实测结论：亮草绿 + 手绘地图语汇会被拉回场景；材质样本语汇才是可控入口 |
| `MAP-PILOT-03/README.md`、`MAP-PILOT-04/README.md` | A/F/G 的生成台账；G 的已知限制（重复、笔触弱、无缝单遍） |
| `MAP-PILOT-04/GODOT-VALIDATION.md` | G-02 已完成的四档缩放、3×3、接缝、A/F/G 对比，本轮**不重复**这些工作 |
| `docs/asset-management/review-version-release-v1.md` | AI 只能出候选与证据，不得签署审核；本文件不构成资产登记 |

`grassland-ground-texture-v2.md` 仍是 `DRAFT`：本轮的提示词实验（§5）只作为实测记录，**不把它写成定稿变体**，也不改动该文档（版本变更需单独提交）。

---

## 3. 对现有候选的诊断（量化，不是印象）

| 候选 | 世界视角 0.3125 | 1:1 | 4× | 主要缺陷 |
|---|---|---|---|---|
| A | 121.1 / **5.42** | 120.8 / **7.56** | 120.5 / 6.60 | 1:1 起就是密集草叶，违反本轮「不要独立草叶」 |
| F | 110.4 / 2.4 | 109.0 / 5.4 | 109.4 / 3.2 | 过暗、近均匀噪声，手绘感缺失 |
| G-20261234 无缝 | 139.4 / 3.19 | 139.0 / 6.51 | 139.3 / 5.10 | 亮度偏高 +18~19；默认视角 4×2 同构色斑复现；笔触是短促颗粒 |
| D（R1 两层） | 118.3 / 4.25 | 118.4 / **3.71** | 118.6 / **3.36** | 重复与亮度已解决，但 inpaint 稀释导致近景「偏平」，笔触边缘发虚 |

（数值为截图实测，`0.299R+0.587G+0.114B`；A/F/G 取自 G-02 报告，D 取自 R1 截图。）

结论：**R1 解决了「重复」与「亮度」，但把「笔触」牺牲掉了**；这正是本轮要修的点。方向上不需要推翻 R1 的两层结构，只需要把「细节层」重做成能承载笔触的东西，并补一层近景细节。

---

## 4. 本轮方案：三层尺度分离

| 层 | 文件 | 尺寸 | 覆盖 | 职责 |
|---|---|---|---|---|
| 低频底图（唯一） | `grassland-base-lowfreq-4096x2304.png` | 4096×2304 | 与地图 extent 1:1，不平铺 | 大尺度色温与色斑，消除世界视角同构重复 |
| 中景笔触层 | `grassland-detail-bandpass-2048.png` | 2048² | 平铺，1 texel = 1 单位（周期 2048 单位） | 可辨识的短笔触与颜料层 |
| 近景细密层 | 同上一张，1/4 缩放 | — | 周期 512 单位 | 仅在 2×/4× 下提供高频细节，避免放大后糊成色块 |

关键设计判断：

1. **低频必须唯一、高频才能平铺**。R1 的重复问题来自「低频色斑被平铺」，所以本轮把低频整块搬到唯一底图，平铺层只保留中高频——这样即使平铺周期只有 2048，也读作颗粒/笔触，不读作方块。
2. **笔触硬度用确定性后处理恢复，不再指望模型**。R1 的细节层被两遍 inpaint 稀释到 sd 3.3；本轮对同一张无缝 master 做**带通增强**（σ=10，gain=0.7），把 10–30px 的笔触结构提上来，sd 由 5.22 提到 8.26，同时不引入像素级噪点（gain 1.35 时会出现「鳞片/马赛克」观感，见 `rejects/`）。
3. **近景另加一层同图 1/4 缩放的细密层**。这是本轮解决「4× 放大发虚」的实际手段：4× 时中景层 1 texel≈4px，近景层 1 texel≈1px，画面靠近景层获得清晰的颗粒与笔触端点。它的周期只有 512 单位（默认视角 160px），因为只承载高频、振幅低，不形成可辨色块。

---

## 5. 生成实验与失败记录（保留，不删）

本轮尝试「重新生成一版笔触更硬」的候选，两次都失败，最终改为对 R1 的 master 做确定性后处理。这一步很关键：**SDXL Base 无法同时满足「笔触硬边」与「亮草绿 + 非场景」**。

| 实验 | 提示词要点 | seed | 结果 | 处置 |
|---|---|---|---|---|
| E1 | 引入 `broad brush marks with crisp matte pigment edges / stiff flat brush / dry-brush` | 20261251–54 | 4/4 变成**灰泥墙面 / 开裂皮革**质地，色调落成橄榄黄 | reject，证据 `rejects/reject-plaster-crack-20261251-crop.png` |
| E2(v3) | 去掉 paint-material 名词，改 `loose painterly brushwork / paint patches / defined edge or melting` | 20261261–64 | 4/4 成立（无草叶无物件），但笔触仍柔、色调偏土黄绿，sd 与 R1 同级 | reject（不优于 R1），证据 `rejects/reject-v3-dull-20261262-crop.png` |

教训：`dry brush / matte pigment / plaster` 这类「材料表面」名词在 SDXL 上会抢占「草地」先导；而一提到「可见笔触边缘」，模型就用**墙面/皮革**来实现。要拿到硬边笔触，只能在已成立的无缝 master 上做确定性的频段增强，把失败样本一并留证。

工作流与提示词原文在 `workflows/`（`prompt-v2-positive-rejected.txt`、`prompt-v3-positive.txt`、`prompt-v3-negative.txt`、`wf-v3-20261261.json`）。

---

## 6. 处理链与参数（可复现）

处理对象：`豆包大神/grassland-detail-seamless-2048-graded.png`（R1 master，2048 无缝，mean 118.1 / sd 5.16）。

1. **带通**：`d = m + 0.7 * (m - gaussian_blur(m, σ=10))`，再整体平移使亮度均值回到 118（不逐像素归一化，否则会把对比度抹掉——R1 的脚本曾犯这个错）。
2. **降饱和**：`ImageEnhance.Color(0.85)`，亮度均值仍 118。
   结果：mean 117.1 / **sd 8.26**。
3. **低频底图**：对 R1 底图按通道均值放大低频振幅（amp 1.55）并整体对齐 118 → mean 118.0 / **sd 5.33**。放大是为了补偿叠加时被细节层稀释的低频对比。
4. **叠加方式（验证用近似）**：`base` → `mid(alpha 0.85)` → `fine(alpha 0.40)`。正式实现建议走 shader 的 overlay/multiply，harness 的 alpha 叠加只是为了让判定有可复现的基线（见 §8 已知问题）。

脚本：`harness/r2_bp.py`（带通+底图）、`harness/r2_grade.py`（降饱和）、`harness/r2_compare.py`（对比图与亮度统计）。

---

## 7. Godot 验证（Godot 4.7.2，独立工程）

| 项 | 值 |
|---|---|
| 引擎 | `4.7.2.stable.mono.official.ed1daf0bf`（`C:\App\Godot_v4.7.2-stable_mono_win64`） |
| 工程 | `harness/`（`project.godot` + `main.gd` + `main.tscn`），独立工程，未触碰 `D:\kudi-project\monster` |
| 后端 / GPU | GL Compatibility，NVIDIA RTX 4060 Laptop，1280×720（平铺检查 1152×1152） |
| 世界设定 | extent 4096×2304，`zoom 0.3125` = 整幅宽；1 世界单位 = 1 单位 |
| 三层配置 | base 1:1 覆盖；mid `region_rect=24576²` 平铺、alpha 0.85；fine 同纹理 `scale=0.25`、alpha 0.40 |
| 过滤 | 全部 `LINEAR_WITH_MIPMAPS` + `generate_mipmaps()` |

### 7.1 缩放结果（截图实测）

| 状态 | zoom | 屏幕可见世界范围 | 截图 |
|---|---|---|---|
| 世界默认视角 | 0.3125 | 4096×2304 | `validation/godot/R2-z0.3125.png` |
| 中等 | 0.625 | 2048×1152 | `R2-z0.6250.png` |
| 1:1 | 1.0 | 1280×720 | `R2-z1.0000.png` |
| 放大 2× | 2.0 | 640×360 | `R2-z2.0000.png` |
| 最大 4× | 4.0 | 320×180 | `R2-z4.0000.png` |

### 7.2 四向对比（A / G / D / R2，同相机同面积）

- 世界默认视角：`validation/godot/cmp-z0.3125-A-G-D-R2.png`
- 1:1：`cmp-z1-A-G-D-R2.png`
- 4×：`cmp-z4-A-G-D-R2.png`

| 状态 | A | G | D（R1） | **R2** |
|---|---|---|---|---|
| 0.3125 | 121.1 / 5.42 | 139.4 / 3.19 | 118.3 / 4.25 | **117.4 / 3.72** |
| 1.0 | 120.8 / 7.56 | 139.0 / 6.51 | 118.4 / 3.71 | **117.2 / 5.27** |
| 4.0 | 120.5 / 6.60 | 139.3 / 5.10 | 118.6 / 3.36 | **117.0 / 5.19** |

### 7.3 接缝与平铺

- `R2-junction-1to1.png`：相机落在 `(2048,2048)` 四块交界，1:1 检查，**无亮线、无笔触断裂**。
- `R2-tile3x3-mid.png`：中景层 3×3（中心 3072,3072，zoom 0.1875），**无九宫格色差、无机读网格**。
- 低频底图不平铺，本身不存在周期性；默认视角不再出现 R1/G 那种同构色斑块。

### 7.4 逐条对照本次方向的「不希望出现」

| 不希望出现 | R2 实测 | 判定 |
|---|---|---|
| 写实草坪摄影 | 无景深、无光照、无照片质感 | 通过 |
| 密集、清晰、独立的草叶 | 无可辨识草叶，笔触是圆头短笔，不呈锥形叶片 | 通过 |
| 卡通化草丛 | 无 | 通过 |
| 塑料感 / 光滑纯色 | 有明显颜料层与笔触 | 通过 |
| 过均匀噪声颗粒 | 有尺度层次（低频底色 + 中景笔触 + 近景颗粒） | 通过 |
| 大面积灰橄榄 / 泥黄 | 偏黄绿的中间调，未出现灰橄榄；降饱和后仍偏明亮 | 通过（略偏黄，见 §8） |
| 过强对比 / 荧光绿 | sd 5.27（4× 5.19），远低于 A 的 7.56；无荧光绿 | 通过 |
| 规则重复色斑与笔触 | 默认视角无同构块；中景层周期 2048 只在高频上呈现 | 通过 |
| 画成风景插画 | 无树、无路、无水、无天空 | 通过 |

---

## 8. 已知问题与风险（未解决项，不掩饰）

1. **1:1 的微「马赛克」倾向**：带通增强把短笔触端点提硬了，贴近看时小块状颜料边缘略显规整（`validation/godot/R2M-junction-1to1.png`）。根因是增强来自一张本身偏柔的 master；要更自然的笔触边界，必须重新生成一张「笔触本身清晰」的基图，而 §5 证明 SDXL Base 当前拿不到。
2. **对比度仍低于 A**（1:1 5.27 vs 7.56）。若要继续逼近，只能提高 band-pass gain，但 gain ≥1.0 就开始出现鳞片状微图案（gain 1.35 的样本原存 `rejects/`，已随清理移除，见 §13），属边际收益递减。
3. **叠加是 alpha 近似，不是最终实现**。正式接入应在 shader 里做 overlay/multiply 混合，并处理 sRGB/线性空间；本轮的判定只对这一近似成立。
4. **显存成本上升**：细节层 2048²×2 张（中景与近景共用同一张，实际 1 张）≈22 MB，底图 4096×2304 ≈50 MB，合计约 **72 MB**。若底图降到 2048×1152 可省 ~32 MB，但会削弱默认视角的大尺度变化，需与美术确认取舍。
5. **色调略偏黄绿**：与 A 的明亮草绿比更黄一点，与 G 的灰绿比更鲜一点。若审核要求更"自然舒服"，可将降饱和从 0.85 收到 0.78 并微调色相，属一次后处理即可。
6. **未做**：连续缩放动画/闪烁评估、Forward+ 复验、真实显存与帧时间采集、`.import` 管线验证（仍是运行时 `Image.load_from_file`）。

---

## 9. 结论与下一步建议

**CONDITIONAL PASS** — 建议进入视觉/技术双审核，附带三条限定：

1. 送审对象为**三层组合方案**（不是单独一张 PNG）；审核时必须同时看世界视角、1:1、4× 三张对比图，单看任一档会误判。
2. 明确记录「1:1 存在轻微马赛克倾向」，并由视觉审核人裁定是否可接受；若不可接受，则回到 §5 的基图重生成路线（需要更强模型或换思路，如 SDXL + 微调 LoRA 或 Flux）。
3. 技术审核需确认叠加方式（alpha 近似 vs shader overlay）与显存预算（72 MB / 可降至 40 MB）。

若只需最小改动继续推进，优先级排序：

1. 色调微调（sat 0.85 → 0.78），成本最低。
2. 底图降分辨率到 2048×1152，做显存取舍验证。
3. 换生成路线解决「笔触本身要硬」——这是绕不开的模型能力问题，不是参数问题。

---

## 10. 文件清单

> **本节已被 §13 的清理结果取代。** 当前仓库内实际保留的文件以 §13 为准；下表与下列清单为历史记录，对应文件已从工作树移除，可从 commit `6e6ad01` / `fa8705e` 取回。

| 文件 | 尺寸 | 字节 | SHA-256 |
|---|---|---|---|
| `grassland-detail-bandpass-2048.png` | 2048² | 6.32 MB | `eb1cadb4ebf2af071e381e4e2976d31283680cd8e3595d17cdb1b9198228e4f8` |
| `grassland-base-lowfreq-4096x2304.png` | 4096×2304 | 3.01 MB | `846a1cf4bdcb1e6fa8fdfed5cd25b1467095b075448fd7ce2b1a6a8d892dfac5` |

`validation/godot/`：5 档缩放截图 + 四角接缝 + 中景 3×3 + 3 张四向对比（共 10 张）。
`harness/`：`main.gd`、`main.tscn`、`project.godot`、`project.godot.txt`、`r2_bp.py`、`r2_grade.py`、`r2_compare.py`。
`workflows/`：提示词原文（含被拒版本）与一份 v3 工作流 JSON。
`rejects/`：两次失败实验的中心裁切（灰泥/开裂、v3 偏土黄）。

## 11. 复现步骤

1. 用 `harness/r2_bp.py <R1 master> 10 0.7 r2` 生成带通细节层与底图。
2. 用 `harness/r2_grade.py` 做降饱和（sat 0.85）并把均值钉回 118。
3. 把两张图放进 Godot 工程 `tex/`（文件名按 `harness/main.gd` 常量），运行 `Godot_v4.7.2-stable_mono_win64_console.exe --path <工程>`，截图落 `shots-r2/`。
4. `harness/r2_compare.py` 生成 A/G/D/R2 四向对比图并打印亮度统计（依赖 `MAP-PILOT-04/validation/godot`、R1 的 `shots/` 目录）。

本目录未做：未登记资产清单、未改 `prompts/environments/grassland-ground-texture-v2.md` 状态、未创建 Release、未改动主游戏。

---

## 12. 附录：饱和度变体（sat 0.78）

对应 §8 第 5 条「色调略偏黄绿」的最低成本修正。同一套带通与底图，只把降饱和度从 `0.85` 改成 `0.78`，亮度与结构完全不变（`r2_grade_m.py`）。

| 项 | R2（sat 0.85，送审版） | R2M（sat 0.78，变体） |
|---|---|---|
| 细节层 | mean 117.1 / sd 8.26 | mean 117.0 / **sd 8.26**（结构未变） |
| 底图 | mean 118.0 / sd 5.33 | mean 118.0 / sd 5.37 |
| 世界视角 0.3125 | 117.4 / 3.72，平均色度 114 | 117.4 / 3.72，平均色度 **104** |
| 1:1 | 117.2 / 5.27，色度 114 | 117.2 / 5.27，色度 **105** |
| 4× | 117.0 / 5.19，色度 113 | 117.0 / 5.19，色度 **103** |

（色度 = `max(R,G,B) - min(R,G,B)` 的均值，用于客观描述"有多艳"，不替代目检。）

文件：`grassland-detail-bandpass-2048-sat078.png`、`grassland-base-lowfreq-4096x2304-sat078.png`；
截图：`validation/godot/R2M-z0.3125.png`、`R2M-z1.0000.png`、`R2M-z4.0000.png`、`R2M-junction-1to1.png`；
三向对比（A / R2 / R2M）：`validation/godot/cmp-sat-z0.3125.png`、`cmp-sat-z1.png`、`cmp-sat-z4.png`。

结论：R2M 把"略偏黄绿"压回到更接近自然草绿的区间，**对比度、亮度、接缝全部不变**，属于纯色相取舍，不引入新技术风险。

**裁决（2026-12-15，任务发起人口头确认"只保留正确的"）**：**R2M（sat 0.78）为唯一保留版**，R2（sat 0.85）作废并从工作树移除。

---

## 13. 清理记录（2026-12-15）

目标：目录里只留一份"正确"的资产，避免后续接手者误用作废版本。原则是**只删被取代的图片，不删文字证据与脚本**（生成记录、提示词、Seed、复现脚本、量化对比数据全部保留）。

保留（当前唯一有效交付）：

| 文件 | 尺寸 | 字节 | SHA-256 |
|---|---|---|---|
| `grassland-detail-bandpass-2048-sat078.png` | 2048² | 6.31 MB | `2684ed713330ebe99910ed3471e9f82853fa261418e632262e46e56717a4a1c4` |
| `grassland-base-lowfreq-4096x2304-sat078.png` | 4096×2304 | 3.15 MB | `45e9ce092b19e24bdf9cca0a9b40013f2aa0dc2c6390e21b2c84b64dcc365a97` |

截图保留 7 张：`validation/godot/R2M-z0.3125.png`、`R2M-z1.0000.png`、`R2M-z4.0000.png`、`R2M-junction-1to1.png`、`cmp-sat-z0.3125.png`、`cmp-sat-z1.png`、`cmp-sat-z4.png`。
脚本保留：`harness/r2_bp.py`、`r2_grade_m.py`、`r2_cmp_m.py`、`main.gd`、`main.tscn`、`project.godot`；`workflows/` 提示词与 v3 工作流 JSON。

已移除 35 个文件（均可从 Git 历史取回）：

- R2 的 sat 0.85 两张图（`grassland-detail-bandpass-2048.png`、`grassland-base-lowfreq-4096x2304.png`）与 7 张 `R2-*` 截图、3 张 `cmp-z*-A-G-D-R2.png`；→ commit `6e6ad01`
- R2 的 2 张 `rejects/` 失败实验裁切；→ commit `6e6ad01`
- R1 的 4 张主图/裁切（`grassland-detail-seamless-2048-graded.png`、`-muted.png`、`grassland-base-lowfreq-4096x2304.png`、`grassland-detail-1to1-crop-700.png`）与 `validation/godot/` 全部 18 张 D/Dm/compare 截图；→ commit `c34baed`

理由：R1 与 R2(sat 0.85) 的结论已被 R2M 覆盖，图片保留会造成"哪张才是当前版本"的歧义；它们的数值证据（亮度/对比度/色度）已写进 §3、§12 文本，A/F/G 的原始证据仍在 `MAP-PILOT-03/04/validation/godot/` 未动。


---

## 14. 当前裁定与下一验证门槛（2026-12-15）

### 14.1 当前唯一候选

**R2M（sat 0.78）是当前唯一保留的草地地表候选。** 本节状态更新以 §12–§13 的实际清理记录及任务发起人的确认作为依据。

- 唯一保留的主图：`grassland-detail-bandpass-2048-sat078.png`、`grassland-base-lowfreq-4096x2304-sat078.png`。
- 唯一保留的验证截图：§13 列出的 7 张 R2M 截图与对比图。
- R2（sat 0.85）已作废并从当前工作树移除；R1 图片亦已按 §13 清理。历史证据、参数、提示词、工作流和复现脚本保留。
- R2M 相比 R2 只改变降饱和参数（0.85 → 0.78）；笔触结构、亮度与对比度保持不变，色度降低，黄绿/荧光倾向得到抑制。

### 14.2 状态边界

R2M 当前仍为 **CANDIDATE**，不是 APPROVED，也不是可直接接入主游戏的正式资产。

在以下事项完成前，不得登记 `manifests/assets.yaml`、移动到 `approved`、创建 Release，或修改主游戏：

1. 以正式 Godot Shader 验证三层材质组合，替代当前 harness 的 alpha 叠加近似；至少比较 overlay / multiply 等可行混合方式，并明确 sRGB 与线性空间处理。
2. 在世界默认视角、1:1、2×、4× 下检查综合色调、笔触可读性、重复图案、接缝与连续缩放时的闪烁/跳变。
3. 测量真实显存占用与帧时间；验证纹理导入、mipmap 和目标渲染后端行为。
4. 检查主游戏现有地表渲染结构，形成独立的接入评估；本阶段不得直接修改主游戏。
5. 视觉与技术审核分别给出有证据的结论，由有权限的人作最终批准。

### 14.3 当前工作纪律

- 暂停继续生成草地图、提示词微调和饱和度试错；除非后续 Shader 验证暴露出明确的贴图缺陷，否则不启动新一轮图像生成。
- 下一阶段唯一优先任务是 **R2M 正式 Shader 组合验证**，并保留独立 harness，不把 alpha 近似结果冒充正式渲染结果。
- 所有截图、参数、性能数据和结论必须来自实际运行；未执行的项目明确标为未验证。
- 本节只记录候选状态与验证计划，不构成资产批准或主游戏接入授权。

### 14.4 静态完整性复核（2026-12-15）

按真实字节重算两张主图 SHA-256，与 §13 记录一致：细节层 `2684ed713330ebe99910ed3471e9f82853fa261418e632262e46e56717a4a1c4`，底图 `45e9ce092b19e24bdf9cca0a9b40013f2aa0dc2c6390e21b2c84b64dcc365a97`；文件完好、未被篡改。本复核仅为静态哈希核对，不替代 §14.2 的 Shader 组合验证与双审核门禁。

### 14.5 混合方式探针（2026-12-15）

**探针 A：离线 CPU 合成。** 在 CPU 上以 R2M 底图 + 细节层做三种混合的确定性合成——alpha 基线（mid 0.85 / fine 0.40）、overlay、multiply。结论（AI 初筛）：alpha 与既有 R2M 观感最接近；overlay 对比与鲜绿饱和度被抬高、边缘出亮边；multiply 压到近黑深绿，排除。对照图在 MAP-PILOT-05 `validation/r2m-blend-comparison.png`，合成脚本 `harness/compose_blend_variants.py`。

**探针 B：Godot 4.7.2 GLES3 引擎内 Shader。** 双图层（底图 Sprite2D + 细节层 ColorRect）+ canvas_item ShaderMaterial，mix / overlay / multiply 三模式实际渲染，五档 zoom（0.3125/0.5/1.0/2.0/4.0）+ 平铺边界截图。引擎视口统计：mix 均值 94.1 / sd 41.1，overlay 87.3 / 41.4，multiply 41.2 / 23.8；multiply 引擎内同样排除，mix 暂作基线，overlay 待美术裁定；z2.0 边界未见硬接缝，z4.0 笔触发软。总览 `validation/r2m-shader-engine-comparison.png`，截图 `validation/godot/r2m-shader/`，harness 快照 `harness/godot-harness-r2m-shader/`。

**探针 C：Godot 导入管线（2026-12-15）。** 三路同一张 mix 合成对照：direct 直载、import 默认无损导入、mip 导入且生成 mipmap。结果：无损导入与直载逐像素一致（MAE 0 / max 0，三档缩放均同）；mip 链仅在 z0.3125 缩小档参与采样（MAE 1.94 / max 24），1.0/4.0 档一致。含 mip 缓存体积增大（base 2.94→4.73 MB，detail 5.59→7.56 MB）。总览 `validation/r2m-import-pipeline-comparison.png`，截图 `validation/godot/r2m-import/`，快照 `harness/godot-harness-r2m-import/`。注意：mipmap 需 shader uniform 与基图层过滤器都启用 mip 采样才会生效。

**探针 B/C 仍未覆盖（§14.2 门禁未关闭）：**
- 仅测无损压缩，VRAM/ETC2/BPTC 压缩模式的色块伪影未测；`.import` 无显式 sRGB 参数，Shader 未做 sRGB↔线性空间转换，离线 A 与引擎数值口径不同、不可直接对比；
- 连续缩放闪烁、显存/帧时间/Draw Call、主游戏渲染结构接入未测。

**探针 K/L（2026-12-15，Forward Plus，见 MAP-PILOT-05 `GODOT-VALIDATION.md`）：**
- 探针 K：无光照 2D 直出路径普通 sampler 与源 PNG 逐像素一致（MAE 0），引擎无隐式 sRGB/线性转换；线性值误直出会压暗亮度约 55。source_color/光照/HDR 口径仍 OPEN。
- 探针 L：三层组合首次进引擎。两图层基线各档正常；首版近景层复用细节层、512 周期、强度 0.25，四档提亮约 14、压平对比（sd 6.0→2.9~3.5），未补出高频颗粒。
- 探针 M/N：M 近景源改为细节层 1/4 降采样 512²（0.25/0.40）；N 近景源改为高斯高通残差（σ=6，gain 1.6）加法叠加（0.15/0.30）。两探针在链式屏读架构下仍提亮 +10.4~19.8、压对比。N 恒等直通诊断（不采样任何纹理）复现同样洗淡，定位根因为链式多个 `SCREEN_TEXTURE` 全屏 rect 快照到陈旧后缓冲，**不是近景素材、降采样源或加法叠加方式被否决**。
- 探针 O：改为底图 Sprite2D + 单个合成 Shader，中景 mix 与近景残差同片元完成。四档缩放亮度差 −0.06~−0.16、对比 sd +0.13~+0.63，洗淡伪影消除，draw call 稳定 2。正式渲染层应采用单 pass 合成；近景频段/增益/振幅/周期/缩放门控、色彩空间、压缩与性能门禁仍 OPEN。
- 探针 P：`source_color` 是 Shader sampler 提示（非导入选项）。HDR 2D 关（主游戏当前默认）时提示无可观察效果、与源 PNG MAE 0；HDR 2D 开 + source_color 采样转线性未回 sRGB 会压暗均值 −55.83。未来开 HDR/3D/光照管线时，正式 Shader 输出前必须回算 sRGB。
- 探针 Q：one-hot mask 多标签混合 + 近景残差叠加合进同一 Shader 闭环，draw call 1，亮度差 −0.03~−0.17，分区无错误召唤标签。裸土为占位色、麦田候选待审，过渡带宽与近景参数仍 OPEN。详见 MAP-PILOT-05 `GODOT-VALIDATION.md` 探针 L–Q 小节。

**接入评估（2026-12-15，只读 `monster` 仓库，未改动主游戏）：**
- 主游戏 Godot 4.7.2 mono / Forward Plus / C#；主场景 `Main.tscn` 为 Node + Control DebugHud，场景内无 Node2D/Sprite2D/TileMap 地表层。
- `WorldMap.cs` 为纯 C# 拓扑（四城环 + 商道），投影到 HUD 文本；`game-map` world extent 4096×2304、`terrain.bin` 512×288 i16 栅格，当前未绑定贴图。
- 后端复测（探针 D，2026-12-15）：同合成在 Forward Plus / Vulkan 1.3 与 GLES3 间 MAE 0.118–0.127、max 差 1（取整级），FP 内部无损导入与直载一致、mip 仅缩小档生效，行为与 GLES3 相同。总览 `validation/r2m-fp-backend-comparison.png`，截图 `validation/godot/r2m-fp/`，快照 `harness/godot-harness-r2m-fp/`。性能、压缩伪影与色彩空间仍需在主游戏地图场景复测。
- 用户口径：暂时停止 Bevy，按 Godot 推进；主仓库 ADR-0003 原文未改动，迁移若重启需重估美术资产适配。
- 主游戏尚无地表渲染结构可对接；挂载点、相机/LOD/混合 Shader 归属待地图表现层立项后再评估，本阶段不修改主游戏。

R2M 维持 CANDIDATE，不入库、不批准。
