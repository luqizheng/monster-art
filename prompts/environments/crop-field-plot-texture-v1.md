# MONSTER Crop Field Plot Texture Prompt

**Prompt ID：** `MONSTER-CROP-FIELD-PLOT-TEXTURE`
**Version：** 1.0.0
**Status：** `DRAFT`——MAP-PILOT-05 农田地块候选稿方向；未经真人美术确认，不得升级为正式生产基线。
**类型：** asset_prompt（环境 / 农田地块地表贴图）
**首次使用：** MAP-PILOT-05（2026-12-15，地图模块化素材试点）
**参考依据：**
- `docs/art-direction/art-bible-v0.1.md`
- `docs/decisions/visual-decisions.md`（VIS-017：纯 2D 正上方 Top-down 正交俯视）
- `docs/art-direction/chapters/5.22-5.31-village-life-ecology-and-natural-environment.md`（5.25 耕地与自然地表过渡；5.26 季节与生长阶段，农田外观须与实际生长/收获状态相符）

## 用途

生成正上方正交俯视的农田地块候选贴图：成熟麦田、青绿作物田。产出为**源稿候选**；地块边界、拼接规则、季节变体与 LOD 待 Godot 原型阶段确定。

> 季节语境：本批只做温带夏季末/成熟期通用外观；具体作物品种、播种/休耕/收获阶段属 OPEN，不在正文中发明农业设定。

## 资产类别与变体

| 变体 | 主体 | 说明 |
|---|---|---|
| WHEAT-A | 成熟金黄色麦田 | 平行垄行，金黄麦秆，地块内色调自然不均 |
| GREEN-CROP-A | 青绿幼苗作物田 | 平行浅垄行，柔和绿色，行距较疏 |

## 核心正向提示词（任务文本，逐字用于生成）

### WHEAT-A

```text
Orthographic top-down view, straight above, flat ground surface, no perspective, no horizon. A rectangular ripe wheat field seen directly from above, parallel planted rows of golden-yellow mature wheat, soft straw gold and pale amber tones with natural lighter and darker patches, hand-painted strategy game terrain texture, short stylized crop strokes, readable row rhythm without photographic detail, evenly lit flat surface, uniform diffuse daylight, no terrain relief, no field boundary wall, no fence, no path, no other objects. The whole square reads as one crop plot surface filling the frame edge to edge, ground texture only, not a landscape, not a scene, not a map illustration.
```

### GREEN-CROP-A

```text
Orthographic top-down view, straight above, flat ground surface, no perspective, no horizon. A rectangular young green crop field seen directly from above, parallel shallow planted rows of fresh green seedlings, soft grass green and yellow-green tones with natural variation between row gaps, hand-painted strategy game terrain texture, short stylized crop strokes, readable row rhythm without photographic detail, evenly lit flat surface, uniform diffuse daylight, no terrain relief, no field boundary wall, no fence, no path, no other objects. The whole square reads as one crop plot surface filling the frame edge to edge, ground texture only, not a landscape, not a scene, not a map illustration.
```

## 核心负向提示词（任务文本，逐字用于生成）

```text
photorealistic, macro photography, individual sharp crop ears, long thin leaves, highly detailed botanical photography, 3D render, toy plastic look, isometric view, oblique view, angled view, three-quarter perspective, horizon, sky, clouds, landscape scenery, terrain relief, hills, mounds, slopes, trees, forest, bushes, shrubs, rocks, stones, dirt paths, roads, trails, water, rivers, ponds, village, buildings, fences, walls, characters, animals, workers, farm machinery, directional sunlight, long cast shadow, dark black gaps, excessive contrast, oversaturated neon yellow or green, glossy surfaces, flowers, text, labels, watermark, UI, frame border, vignette, visible seams, obvious repeating pattern
```

## 工具适配层（SDXL / ComfyUI，MAP-PILOT-05）

- 沿用草地贴图试点结论：主体必须是 `crop plot surface / ground texture only`，场景与物体全部进负向；
- 本轮地块贴图不要求四边无缝（地块在地图上由多边形遮罩裁切）；平铺去重与边缘过渡留待后续 pass；
- 垄行方向固定为画面内平行走向，不做放射状或斜向多行交叉。

## 基准参数（与既有草地试点一致，便于跨轮次比较）

| 参数 | 值 |
|---|---|
| 分辨率 / Batch | 1024×1024 / 1 |
| Steps / CFG | 28 / 6.5 |
| Sampler / Scheduler | dpmpp_2m / karras，denoise 1.0 |
| Checkpoint | `sd_xl_base_1.0.safetensors`（当前服务唯一可用底模；无已安装 LoRA） |
| ControlNet | 本轮不使用 |

## 已知限制（待实测记录）

1. 裸 SDXL Base 可能把 "wheat field" 先验拉成写实麦田摄影；若出现则按适配层继续压制，记录 reject 轮次。
2. 地块贴图尚未做四边无缝与边缘退化处理；远景 LOD 表现未验证。
3. 未登记 `manifests/assets.yaml`，未做 Godot 游戏内观感验证。

## 变更记录

| Version | Status | Change |
|---|---|---|
| 1.0.0 | DRAFT | 建立成熟麦田与青绿作物两个地块变体；引用 VIS-017、5.25、5.26；SDXL 适配层随 MAP-PILOT-05 实测补充。 |
