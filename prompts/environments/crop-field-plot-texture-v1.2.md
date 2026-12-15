# MONSTER Crop Field Plot Texture Prompt

**Prompt ID：** `MONSTER-CROP-FIELD-PLOT-TEXTURE`
**Version：** 1.2.0
**Status：** `DRAFT`——MAP-PILOT-05 第三轮修正方向；未经真人美术确认，不得升级为正式生产基线。
**类型：** asset_prompt（环境 / 农田地块地表贴图）
**首次使用：** MAP-PILOT-05 R3（2026-12-15）
**参考依据：**
- `docs/art-direction/art-bible-v0.1.md`
- `docs/decisions/visual-decisions.md`（VIS-017：纯 2D 正上方 Top-down 正交俯视）
- `docs/art-direction/chapters/5.22-5.31-village-life-ecology-and-natural-environment.md`（5.25 耕地与自然地表过渡；5.26 季节与生长阶段）

## 用途

生成正上方正交俯视的农田地块候选贴图：成熟麦田、青绿幼苗作物田。产出为**源稿候选**；地块边界、拼接规则、季节变体与 LOD 待 Godot 原型阶段确定。

> 季节语境：本批只做温带夏季末/成熟期通用外观；具体作物品种、播种/休耕/收获阶段属 OPEN，不在正文中发明农业设定。

## 资产类别与变体

| 变体 | 主体 | 说明 |
|---|---|---|
| WHEAT-A | 成熟金黄色麦田 | 平行垄行，金黄麦秆间杂少量浅绿残秆，地块内色调自然不均；R3 压制条带重复规律 |
| GREEN-CROP-A | 青绿幼苗作物田 | 低密青绿作物盖层，柔和绿色；R3 移除 "field/plot/rows" 农业语汇以压制田块网格先验 |

## 核心正向提示词（v1.2.0 任务文本，逐字用于生成）

### WHEAT-A

```text
Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material swatch, no perspective, no horizon. A ripe wheat ground surface sample seen directly from above: mature wheat in pale straw gold and soft amber with soft natural tonal patches, short stylized hand-painted crop strokes, gentle row rhythm that varies in width and spacing, organic non-uniform density without repeating stripes, strategy game terrain texture, evenly lit flat surface, uniform diffuse daylight, no terrain relief, no boundary, no fence, no path, no props, no objects. The whole square reads as one continuous crop plot material filling the frame edge to edge, ground texture only, not a landscape, not a scene, not a map illustration.
```

### GREEN-CROP-A

```text
Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material swatch, no perspective, no horizon. A dense low green crop ground cover sample seen directly from above: soft fresh grass green and yellow-green short stylized vegetation strokes mixed in organic clumps and calm open patches, hand-painted strategy game terrain texture, short stylized strokes without photographic detail, evenly lit flat surface, uniform diffuse daylight, no plot division, no fence, no path, no props, no objects. The whole square reads as one continuous green ground material filling the frame edge to edge, ground texture only, not a farm field, not a landscape, not a scene, not a map illustration.
```

## 核心负向提示词（v1.2.0 任务文本，逐字用于生成）

### WHEAT-A 负向

```text
photorealistic, macro photography, individual sharp crop ears, long thin leaves, highly detailed botanical photography, 3D render, toy plastic look, wooden planks, plank floor, hay bale, bundle, basket, farm tool, isometric view, oblique view, angled view, three-quarter perspective, horizon, sky, clouds, landscape scenery, terrain relief, hills, mounds, slopes, trees, forest, bushes, shrubs, rocks, stones, dirt paths, roads, tracks, trails, field boundaries, hedgerows, fences, walls, plot divisions, neighboring plots, map grid, water, rivers, ponds, village, buildings, characters, animals, workers, machinery, directional sunlight, long cast shadow, dark black gaps, excessive contrast, oversaturated neon yellow or green, uniform monochrome brown, glossy surfaces, flowers, text, labels, watermark, UI, frame border, vignette, edge darkening, visible seams, repeating vertical stripes, uniform stripe pattern, regular banding, identical repeated tuft rows
```

### GREEN-CROP-A 负向

```text
photorealistic, macro photography, individual sharp crop ears, long thin leaves, highly detailed botanical photography, 3D render, toy plastic look, isometric view, oblique view, angled view, three-quarter perspective, horizon, sky, clouds, landscape scenery, terrain relief, hills, mounds, slopes, trees, forest, bushes, shrubs, rocks, stones, planted rows, seedling beds, raised beds, crop tracks, field grid, track grid, plot divisions, neighboring plots, map grid, dirt paths, roads, trails, hedgerows, fences, walls, water, rivers, ponds, village, buildings, characters, animals, workers, machinery, directional sunlight, long cast shadow, dark black gaps, excessive contrast, oversaturated neon green, glossy surfaces, flowers, text, labels, watermark, UI, frame border, vignette, edge darkening, visible seams, obvious repeating pattern
```

## 工具适配层（SDXL / ComfyUI，MAP-PILOT-05）

**适配层只做格式/先验压制，不改变视觉事实。**

- 主体语汇固定为 `flat ground material swatch / ground texture only`，场景、物体、田块边界全部进负向；
- v1.2.0 相对 1.1.0 的修正：麦田要求垄距与密度自然变化、禁止重复条带；青绿作物改以"低矮绿色盖层"为主语，移除 rows/field/plot 触发网格先验的词；
- 本轮地块贴图仍不要求四边无缝（地块在地图上由多边形遮罩裁切）；平铺去重与边缘过渡留待后续 pass；
- 沿用草地 G 轮实测结论：要同时保住绿色与"非场景"，主体必须是材质样本，植物细节只作从属修饰。

## 基准参数（与既有草地试点一致，便于跨轮次比较）

| 参数 | 值 |
|---|---|
| 分辨率 / Batch | 1024×1024 / 1 |
| Steps / CFG | 28 / 6.5 |
| Sampler / Scheduler | dpmpp_2m / karras，denoise 1.0 |
| Checkpoint | `sd_xl_base_1.0.safetensors`（当前服务唯一可用底模；无已安装 LoRA） |
| ControlNet | 本轮不使用 |

## 已知限制（待实测记录）

1. 裸 SDXL Base 仍可能把 "wheat" 先验拉向写实秸秆；若出现则按适配层继续压制，记录 reject 轮次。
2. 地块贴图尚未做四边无缝与边缘退化处理；远景 LOD 表现未验证。
3. 未登记 `manifests/assets.yaml`，未做 Godot 游戏内观感验证。

## 变更记录

| Version | Status | Change |
|---|---|---|
| 1.0.0 | DRAFT | 建立成熟麦田与青绿作物两个地块变体；引用 VIS-017、5.25、5.26；SDXL 适配层随 MAP-PILOT-05 首轮实测补充。 |
| 1.1.0 | DRAFT | 按首轮 reject 结论修正：麦田压制木板/草捆杂物与单调棕调；青绿作物压制田块网格、路网、篱笆与边框暗角；统一改为材质样本语汇。 |
| 1.2.0 | DRAFT | 按 R2 结论修正：麦田压制重复条带与规则垄距；青绿作物移除农业行列语汇、改低矮盖层表述；负向清单追加苗床/网格/重复条纹。未改变资产类别与世界观事实。 |
