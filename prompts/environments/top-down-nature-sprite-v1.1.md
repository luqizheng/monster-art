# MONSTER Top-Down Nature Sprite Prompt

**Prompt ID：** `MONSTER-TOP-DOWN-NATURE-SPRITE`
**Version：** 1.1.0
**Status：** `DRAFT`——MAP-PILOT-05 第二轮修正方向；未经真人美术确认，不得升级为正式生产基线。
**类型：** asset_prompt（环境 / 自然单体精灵）
**首次使用：** MAP-PILOT-05 R2（2026-12-15）
**参考依据：**
- `docs/art-direction/art-bible-v0.1.md`
- `docs/decisions/visual-decisions.md`（VIS-017：纯 2D 正上方 Top-down 正交俯视；禁止斜视/等距/2.5D）
- `docs/art-direction/chapters/5.22-5.31-village-life-ecology-and-natural-environment.md`（5.30 碎石坡与巨石复用、尺度/朝向/材质变化减重复；5.31 乔木层冠形/冠幅差异，不定义物种数据库）

## 用途

生成正上方正交俯视、可单独抠图摆放的自然单体候选稿：孤树、岩石堆。产出为**源稿候选**，后续经抠图去底、轴心/尺度统一与 Godot 场景验证后，才可能成为可实例化基础资产。

> 本提示词只覆盖通用温带自然物；具体树种、岩石品类、地域植被目录仍属 OPEN，不在正文中发明物种名称或地域设定。

## 资产类别与变体

| 变体 | 主体 | 说明 |
|---|---|---|
| TREE-A | 单株成熟阔叶孤树 | 正俯视只见完整树冠；树干、根系藏于树冠之下，不出现在画面里 |
| ROCK-A | 一组 3–5 块风化灰色巨石 | 石堆紧凑居于画面中心，四周为大片空灰底；不含土壤坡体、不含散落小石 |

## 核心正向提示词（v1.1.0 任务文本，逐字用于生成）

### TREE-A

```text
Strict orthographic top-down map view, camera directly overhead at 90 degrees, no perspective, no tilt. One isolated mature broadleaf tree rendered as a flat overhead map sprite: only the complete round leaf canopy is visible, trunk and roots are hidden underneath the canopy and do not appear in frame. Clustered leaf masses in layered natural olive and grass greens with small branch gaps, soft hand-painted game-map texture, even diffuse daylight from above, no directional cast shadow. The canopy sits centered on a plain flat uniform neutral light grey empty background, large empty grey margin on all sides, no ground, no grass, no soil, no other plants, no second tree, no scene. Single centered game sprite asset, canopy fully visible, clean readable outline.
```

### ROCK-A

```text
Strict orthographic top-down map view, camera directly overhead at 90 degrees, no perspective, no tilt. One single compact cluster of three to five weathered grey field boulders grouped tightly together in the center of the frame, rough stone tops with natural cracks and lighter worn surfaces, faint muted green moss patches, grey-brown stone tones, soft hand-painted game-map texture, even diffuse daylight from above, no directional cast shadow. Around the cluster is a large empty plain flat uniform neutral light grey background; no soil mound, no scattered pebbles, no stones outside the cluster, no grass, no other plants, no ground texture, no scene. Single centered game sprite asset, whole cluster fully visible with clear empty margin.
```

## 核心负向提示词（v1.1.0 任务文本，逐字用于生成）

```text
photorealistic, macro photography, 3D render, toy plastic look, exaggerated cartoon chibi, trunk, exposed bole, visible roots, root flare, grass at the base, dirt mound, soil, side view, three-quarter view, isometric view, oblique view, angled view, low angle, horizon, sky, clouds, portrait backdrop, circular vignette background, white circle backdrop, landscape scenery, terrain, hills, slopes, dirt path, road, river, water, pond, village, buildings, fence, characters, animals, birds, bushes, shrubs, second tree, extra props, pavement, packed stone wall, field of scattered stones, dark gaps between many rocks, directional sunlight, long cast shadow, strong contrast, dark black gaps, oversaturated neon green, glossy leaves, text, labels, watermark, UI, frame border, gradient background
```

## 工具适配层（SDXL / ComfyUI，MAP-PILOT-05）

**适配层只做格式/先验压制，不改变视觉事实。** 沿用草地贴图试点与首轮实测结论：

- 主体语汇固定为 `single centered game sprite asset`，背景固定为 `plain flat uniform neutral light grey empty background`；
- v1.1.0 相对 1.0.0 的修正：树变体明确"树干根系隐藏、不出现"，岩石变体明确"仅中心一组、四周空底、禁止散落小石与石墙铺装"；
- 场景、第二主体、斜视视角、树干根系、铺装石墙全部进入负向清单；
- 本轮不使用 ControlNet；底色统一浅灰，便于后续去底抠图；不追求透明直出（SDXL Base 不输出 alpha）。

## 基准参数（与既有草地试点一致，便于跨轮次比较）

| 参数 | 值 |
|---|---|
| 分辨率 / Batch | 1024×1024 / 1 |
| Steps / CFG | 28 / 6.5 |
| Sampler / Scheduler | dpmpp_2m / karras，denoise 1.0 |
| Checkpoint | `sd_xl_base_1.0.safetensors`（当前服务唯一可用底模；无已安装 LoRA） |
| ControlNet | 本轮不使用 |

## 已知限制（待实测记录）

1. SDXL Base 裸模型偏写实/照片感，手绘地图语言弱于在线插画模型；风格偏差待候选稿目检后记录。
2. 浅灰背景与树冠/石块边缘可能存在羽化和底色溢边，去底质量需后续抠图 pass 验证。
3. 本提示词不包含透明通道、不包含 LOD、碰撞体或轴心约定；这些在 Godot 原型阶段确定。

## 变更记录

| Version | Status | Change |
|---|---|---|
| 1.0.0 | DRAFT | 建立孤树与岩石堆两个俯视单体变体；引用 VIS-017、5.30、5.31；SDXL 适配层随 MAP-PILOT-05 首轮实测补充。 |
| 1.1.0 | DRAFT | 按首轮 reject 结论修正：树变体压制树干/根系/草地基线与圆形底衬；岩石变体压制满屏铺装、散落小石与深色石缝；负向清单同步扩充。提示词语义收紧，未改变资产类别与世界观事实。 |
