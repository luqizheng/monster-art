# MONSTER Rocky Ground Texture Prompt

**Prompt ID：** `MONSTER-ROCKY-GROUND-TEXTURE`
**Version：** 1.0.0
**Status：** `DRAFT`——MAP-PILOT-05 R3 新提出的资产类别方向；由 R2 单体石堆 reject 候选中"读作裸岩地表"的黄框结论转来，**资产类别尚未经真人美术确认**，不得升级为正式生产基线。
**类型：** asset_prompt（环境 / 裸岩地表贴图）
**首次使用：** MAP-PILOT-05 R3（2026-12-15）
**参考依据：**
- `docs/art-direction/art-bible-v0.1.md`
- `docs/decisions/visual-decisions.md`（VIS-017：纯 2D 正上方 Top-down 正交俯视）
- `docs/art-direction/chapters/5.22-5.31-village-life-ecology-and-natural-environment.md`（5.30 碎石坡与巨石复用、尺度/朝向/材质变化减重复）

## 用途

生成正上方正交俯视的裸岩/碎石地表候选贴图（边缘到边缘的单一地表材质），**不是**居中摆放的单体石堆精灵。产出为**源稿候选**；是否作为正式地表资产类别、与岩石堆精灵的分工，待真人评审决定。

> 本提示词只覆盖通用温带风化岩外观；具体石种、地域石质目录属 OPEN，不在正文中发明物种名称。

## 资产类别与变体

| 变体 | 主体 | 说明 |
|---|---|---|
| ROCK-GROUND-A | 风化裸岩碎石地表 | 碎板岩与磨损小碎石散布干土，间杂暗淡苔藓与枯草簇；石形与石缝大小自然不均，边缘到边缘铺满画面 |

## 核心正向提示词（v1.0.0 任务文本，逐字用于生成）

```text
Strict orthographic top-down view, camera directly overhead at 90 degrees, flat ground material swatch, no perspective, no horizon. A rocky barren ground surface sample seen directly from above: weathered grey-brown broken stone slabs and small worn pebbles spread over dry earth with faint muted moss and dry grass tufts, rough but hand-painted strategy game terrain texture, natural non-uniform stone sizes and gaps, soft muted grey, tan and olive tones, evenly lit flat surface, uniform diffuse daylight, no terrain relief, no boulder cluster, no monument stones, no boundary, no path, no props, no objects. The whole square reads as one continuous rocky ground material filling the frame edge to edge, ground texture only, not a landscape, not a scene, not a map illustration.
```

## 核心负向提示词（v1.0.0 任务文本，逐字用于生成）

```text
photorealistic, macro photography, 3D render, toy plastic look, single boulder, isolated rock cluster, centered stones on an empty background, sprite on a plain backdrop, stone wall, packed cobbles, flagstone patio, tall cliff, steep slope, raised mound, soil mound, grass lawn, dense vegetation cover, shrubs, flowers, trees, isometric view, oblique view, angled view, three-quarter perspective, horizon, sky, clouds, landscape scenery, dirt path, road, track, trail, fence, wall, plot division, village, buildings, characters, animals, directional sunlight, long cast shadow, dark black gaps, excessive contrast, oversaturated colors, glossy wet stones, text, labels, watermark, UI, frame border, vignette, edge darkening, visible seams, obvious repeating pattern
```

## 工具适配层（SDXL / ComfyUI，MAP-PILOT-05）

**适配层只做格式/先验压制，不改变视觉事实。**

- 主体语汇固定为 `flat ground material swatch / ground texture only`；单体石堆、空背景、石墙铺装全部进负向；
- 与 `MONSTER-TOP-DOWN-NATURE-SPRITE` 的 ROCK-A 变体区分：本提示词产出铺满画面的地表；单体石堆精灵路线在裸 SDXL Base 上两轮未成，暂不继续跑种子，待模型/ControlNet 决策；
- 本轮不使用 ControlNet；不要求四边无缝，平铺去重与边缘过渡留待后续 pass。

## 基准参数（与既有草地试点一致，便于跨轮次比较）

| 参数 | 值 |
|---|---|
| 分辨率 / Batch | 1024×1024 / 1 |
| Steps / CFG | 28 / 6.5 |
| Sampler / Scheduler | dpmpp_2m / karras，denoise 1.0 |
| Checkpoint | `sd_xl_base_1.0.safetensors`（当前服务唯一可用底模；无已安装 LoRA） |
| ControlNet | 本轮不使用 |

## 已知限制（待实测记录）

1. 裸 SDXL Base 偏写实/照片感，手绘地图语言弱于在线插画模型；风格偏差待候选稿目检后记录。
2. 尚未做四边无缝与边缘退化处理；远景 LOD 表现未验证。
3. 本提示词对应的资产类别尚未经真人确认；不得据此登记正式资产。

## 变更记录

| Version | Status | Change |
|---|---|---|
| 1.0.0 | DRAFT | 建立裸岩碎石地表变体；由 MAP-PILOT-05 R2 石堆 reject 候选的黄框方向转来；引用 VIS-017、5.30；SDXL 适配层随首轮实测口径写入。 |
