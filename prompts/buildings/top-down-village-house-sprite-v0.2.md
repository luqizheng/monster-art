# MONSTER Top-Down Village House Sprite Prompt

**Prompt ID：** `MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE`
**Version：** `0.2.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z8 R2 修正版；未经真人美术与技术审核。
**Supersedes：** `0.1.0`（R1 实测仍生成 3/4 立面、院落道具或材质表，不作为运行时精灵）。

## 1. R2 修正目标

R1 使用“house / chimney / foundation / door”等建筑概念词后，SDXL Base 强烈回到建筑 hero 插画先验。R2 不再描述立面构件和院落，而把主体定义为**策略地图中的扁平屋顶平面符号 / 垂直航空屋顶视图**：只保留屋面、屋脊、檐口和材料纹理，移除烟囱、门窗、墙基、院落与道具，降低模型补出透视立面的诱因。

这仍是 CANDIDATE 生成实验，不代表最终建筑模块方案；若 R2 仍不稳定，应转向程序化屋顶几何/材质或专用俯视素材，而不是继续无限调 prompt。

## 2. 设计依据

- VIS-017：纯 2D 正上方 Top-down，禁止等距、斜视、2.5D。
- VIS-006/007/009：普通人类村庄建筑，小型紧凑，不做庄园/城堡。
- 人类建筑章节：陶瓦、木瓦、茅草等材料可在同一村庄自然共存；具体色板与屋顶比例仍 OPEN。

## 3. 公共正向文本

```text
Flat 2D strategy-map roof symbol, exact vertical top-down orthographic plan view, like a hand-painted aerial roof texture for a zoomable medieval village map. Only the roof plane, ridge lines and eaves are visible; the building walls, doors, windows and chimney elevations are hidden below the roof. One compact roof footprint centered on a plain uniform neutral light grey background with a large empty margin. Muted natural colors, soft even overhead light, no cast shadow, clean readable silhouette at small game-map scale, no ground scene.
```

## 4. 变体文本

### 4.1 矩形陶瓦 `rect-tile`

```text
A simple rectangular gable roof with two flat red-brown weathered clay-tile planes meeting at a clear central ridge, subtle regular tile rows and restrained color variation, thin dark eave outline. The roof is a flat map icon viewed directly from above, not a perspective illustration. No chimney, no walls, no yard, no props, no text.
```

### 4.2 矩形木瓦 `rect-shingle`

```text
A simple rectangular gable roof with two flat grey-brown weathered wooden-shingle planes meeting at a clear central ridge, subtle overlapping shingle rows and silvered aging, thin dark eave outline. The roof is a flat map icon viewed directly from above, not a perspective illustration. No chimney, no walls, no yard, no props, no text.
```

### 4.3 矩形茅草 `rect-thatch`

```text
A smaller simple rectangular gable roof with two flat compact golden-brown thatch planes meeting at a clear central ridge, natural layered straw texture and slightly uneven eave edge, thin muted outline. The roof is a flat map icon viewed directly from above, not a perspective illustration. No chimney, no walls, no yard, no props, no text.
```

### 4.4 L 形陶瓦 `lwing-tile`

```text
A compact L-shaped roof plan formed by a main rectangular gable roof and a lower attached wing roof, both with muted red-brown clay tiles, clear ridges and plausible valleys, thin dark eave outlines. Flat cartographic roof footprint viewed directly from above, not a perspective illustration. No chimney, no walls, no yard, no props, no text.
```

## 5. 负向文本

```text
perspective, tilted camera, three-quarter view, oblique view, isometric view, 2.5D, front facade, side elevation, visible walls, doors, windows, chimney, chimney side, foundation, fence, yard, courtyard, garden, field, road, trees, bushes, rocks, furniture, barrels, crates, people, animals, multiple buildings, village panorama, material reference sheet, texture samples, labels, annotations, text, numbers, watermark, UI, frame, circular backdrop, white card, photorealistic 3D render, glossy render, plastic toy, chibi, cartoon, high saturation, glowing effects, castle, church, manor, ruins, implausible roof geometry, melted tiles, duplicated ridges
```

## 6. 生成参数

| 参数 | 值 |
|---|---|
| 服务 | `http://10.1.1.200:8188` |
| Checkpoint | `sd_xl_base_1.0.safetensors` |
| LoRA / ControlNet | 无 |
| 分辨率 / Batch | 1024×1024 / 1 |
| Steps / CFG | 28 / 6.5 |
| Sampler / Scheduler | `dpmpp_2m` / `karras` |
| R2 seeds | `20261301`–`20261304` |

## 7. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | 首版房屋精灵 prompt；R1 四变体实测未稳定遵守正俯视。 |
| 0.2.0 | DRAFT | R2 移除立面/烟囱/院落描述，改为扁平屋顶平面符号与航空屋顶纹理；加强透视、材质表和道具负向约束。 |
