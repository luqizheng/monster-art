# MONSTER Top-Down Village House Sprite Prompt

**Prompt ID：** `MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE`
**Version：** `0.1.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z8 地图精灵候选；未经真人美术与技术审核，不得登记为正式资产。
**类型：** asset_prompt（人类建筑 / 村庄单体俯视精灵）
**首次使用：** MAP-PILOT-05 p2z8（2026-12-19）

## 1. 与既有房屋概念 prompt 的边界

`MONSTER-HUMAN-VILLAGE-HOUSE-CONCEPT@1.0.0` 用于早期 3/4 视角建筑概念稿，其 hero/四视图不是 VIS-017 规定的运行时正俯视地图精灵，不能直接作为 MAP-PILOT-05 Godot harness 的房屋贴图。

本 prompt 只服务于世界地图 max zoom-in 下的**正上方俯视屋顶/平面轮廓候选**：先验证屋顶轮廓、材料色板、单体尺度和去底可行性，不替代建筑模块套件、墙体模块、LOD、碰撞体或正式建筑元数据。

## 2. 设计依据

- `docs/art-direction/art-bible-v0.1.md`：VIS-017 纯 2D 正上方 Top-down；建筑小型、紧凑、可信；避免玩具感和过度装饰。
- `docs/decisions/visual-decisions.md`：VIS-006/VIS-007/VIS-009 人类普通建筑与小尺度城市肌理；VIS-018 P4 程序化结构 + 审核资产路线。
- `docs/art-direction/chapters/5.1-5.12-human-architecture-and-village-buildings.md`：木石混合、地域自然材料、屋顶色彩由材料与传统形成；同一村庄允许木瓦/石板/陶瓦/茅草与新旧差异。
- `docs/art-direction/chapters/5.13-5.21-human-village-market-housing-and-infrastructure.md`：普通农户住宅可带小院/储藏间；自然生长聚落，不把所有房屋做成同一模板。

以上章节中的住宅等级与材料原则为 CONFIRMED；本 prompt 的具体屋顶比例、镜头压缩、背景、分辨率和 SDXL 参数均为 p2z8 探针 PROPOSED 初值。

## 3. 变体

| 变体 slug | 平面/等级 | 屋顶材料 | 用途 |
|---|---|---|---|
| `rect-tile` | 紧凑矩形普通农舍 | 风化红褐陶瓦 | 验证 demo 中较多的暖色坡屋顶轮廓 |
| `rect-shingle` | 同尺度矩形普通农舍 | 灰褐木瓦 | 验证低饱和冷/中性屋顶变体 |
| `rect-thatch` | 偏小朴素农舍 | 金褐茅草 | 验证经济住宅与材料差异 |
| `lwing-tile` | 主屋 + 较低侧向储藏翼，L 形平面 | 红褐陶瓦 | 验证非复制粘贴轮廓与附属空间 |

每个变体单独生成一个居中单体；不生成整个村庄。院落、围栏、道路、树木和道具后续由地图分布层/独立套件控制，避免 AI 把房屋和场景焊死在同一张图里。

## 4. 核心正向提示词（任务文本）

### 4.1 公共前缀

```text
Strict orthographic top-down game-map sprite, camera directly overhead at 90 degrees, no perspective, no tilt, no isometric view. One compact ordinary medieval-fantasy village house seen only from directly above, centered and fully visible with a large empty margin on a plain uniform neutral light grey background. The image reads as a flat hand-painted strategy-map roof footprint, not an architectural hero illustration. Natural muted colors, soft even diffuse daylight from above, no directional cast shadow, clean readable roof silhouette at small map scale.
```

### 4.2 矩形陶瓦变体 `rect-tile`

```text
The building is a modest rectangular single-family farmhouse with a simple pitched gable roof covered in weathered red-brown clay tiles, subtle tile rows and slight color variation, one small rough stone chimney close to the roof ridge, and only a very thin natural stone foundation edge visible around the roof. Roof ridge, eaves and chimney are structurally plausible and aligned. No visible front facade, no perspective walls, no door or window elevation. No yard, fence, road, field, tree, bush, prop, person, animal, text, label, watermark or UI.
```

### 4.3 矩形木瓦变体 `rect-shingle`

```text
The building is a modest rectangular single-family farmhouse with a simple pitched gable roof covered in weathered grey-brown wooden shingles, subtle overlapping shingle rows and slight silvered aging, one small rough stone chimney close to the roof ridge, and only a very thin natural stone foundation edge visible around the roof. Roof ridge, eaves and chimney are structurally plausible and aligned. No visible front facade, no perspective walls, no door or window elevation. No yard, fence, road, field, tree, bush, prop, person, animal, text, label, watermark or UI.
```

### 4.4 矩形茅草变体 `rect-thatch`

```text
The building is a smaller humble village cottage with a simple steep pitched gable roof covered in compact golden-brown thatch, natural uneven eaves and subtle layered straw texture, one low rough stone chimney near the ridge, and only a very thin earth-and-stone base edge visible around the roof. The result remains a believable compact roof footprint, not a giant storybook cottage. No visible front facade, no perspective walls, no door or window elevation. No yard, fence, road, field, tree, bush, prop, person, animal, text, label, watermark or UI.
```

### 4.5 L 形陶瓦附属翼变体 `lwing-tile`

```text
The building is a modest L-shaped farmhouse plan: a main rectangular gabled roof range and a lower attached storage wing with its own matching red-brown clay-tile gable roof, connected naturally with plausible valleys and eaves. One small rough stone chimney on the main ridge, thin natural stone foundation edges only. Compact ordinary-farmer scale, neither a manor nor a castle. No visible front facade, no perspective walls, no door or window elevation. No yard, fence, road, field, tree, bush, prop, person, animal, text, label, watermark or UI.
```

## 5. 公共负向提示词

```text
perspective, tilted camera, three-quarter view, oblique view, isometric view, 2.5D, side elevation, front facade, visible vertical walls, visible doors and windows as elevation, horizon, sky, clouds, ground landscape, grass texture, dirt, road, river, field, yard, fence, garden, trees, bushes, rocks, multiple houses, village layout, castle, church, manor mansion, ruins, market stalls, people, animals, vehicles, props, text, labels, numbers, watermark, UI, frame border, circular backdrop, white card, photorealistic macro render, glossy 3D render, plastic toy, chibi, cartoon exaggeration, high saturation, neon colors, glowing magic effects, oversized ornament, implausible roof geometry, melted roof tiles, broken silhouette, duplicated chimneys
```

## 6. ComfyUI / SDXL 适配层

| 参数 | p2z8 初值 |
|---|---|
| 服务 | `http://10.1.1.200:8188` |
| Checkpoint | `sd_xl_base_1.0.safetensors` |
| LoRA / ControlNet | 不使用；DnD/Mapcraft/水彩 LoRA 不参与本轮结构生成 |
| 分辨率 / Batch | 1024×1024 / 1 |
| Steps / CFG | 28 / 6.5 |
| Sampler / Scheduler | `dpmpp_2m` / `karras`，denoise 1.0 |
| 背景 | 均匀浅灰，供后续去底；不声称 SDXL 直出透明通道 |
| 目标运行尺寸 | 参考现有 Godot 占位平面约 30–44×26–38 world px；生成图先保留 1024 源稿，后处理时按屋顶实际边界裁剪并缩放到约 44–88 px 源精灵，具体锚点/尺寸待 Godot 对照 |

生成 seed 与实际 workflow 以 `workflows/wf-house-*-p2z8-*.json` 和 `outputs/generation-records-house-p2z8.json` 为准；不得在本文档虚构执行结果。

## 7. 已知限制与审核门禁

1. SDXL Base 可能仍输出斜视立面、错误屋面交线、重复烟囱或场景底纹；这些候选应 reject，不得靠后续缩放掩盖结构错误。
2. 浅灰背景与屋檐阴影可能产生溢边；去底、轴心、屋顶朝向和弱阴影需单独后处理与 Godot 验证。
3. 单体生成不能解决村庄布局、院落、道路接口、建筑等级混合、季节变体、LOD 或模块化拼装。
4. 所有输出均为 `CANDIDATE / UNREVIEWED`，必须经过真人美术审核、技术检查与许可确认；不得自动进入 `approved` 资产清单、Release 或主游戏仓库。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | 建立 p2z8 正俯视村庄房屋精灵 prompt：矩形陶瓦/木瓦/茅草与 L 形陶瓦四变体；明确与 3/4 概念 prompt、建筑模块套件和正式资产门禁的边界。 |
