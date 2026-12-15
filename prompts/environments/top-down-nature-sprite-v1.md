# MONSTER Top-Down Nature Sprite Prompt

**Prompt ID：** `MONSTER-TOP-DOWN-NATURE-SPRITE`
**Version：** 1.0.0
**Status：** `DRAFT`——MAP-PILOT-05 首批自然单体候选稿方向；未经真人美术确认，不得升级为正式生产基线。
**类型：** asset_prompt（环境 / 自然单体精灵）
**首次使用：** MAP-PILOT-05（2026-12-15，地图模块化素材试点）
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
| TREE-A | 单株成熟阔叶孤树 | 正俯视可见完整树冠；树干仅在树冠缝隙间少量露出 |
| ROCK-A | 一组 3–5 块风化灰色巨石 | 石堆紧凑成团，可带少量苔藓/地衣色，不含土壤坡体 |

## 核心正向提示词（任务文本，逐字用于生成）

### TREE-A

```text
Orthographic top-down view, straight above, no perspective. A single mature broadleaf tree seen directly from above, complete round-ish canopy filling the center of the frame, clustered leaf masses in layered natural greens with small gaps revealing dark branches, subtle hand-painted game-map illustration texture, believable temperate woodland tree, natural daylight from above, soft even lighting, no cast shadow to one side. The tree stands alone on a plain flat neutral light grey empty background, no ground texture, no grass, no other plants, no terrain, no scene. Isolated single game sprite asset, centered, fully visible with clear empty margin around the canopy.
```

### ROCK-A

```text
Orthographic top-down view, straight above, no perspective. One compact cluster of three to five weathered grey field boulders seen directly from above, rough stone surfaces with natural cracks and lighter worn tops, faint moss and lichen in muted green patches, muted grey-brown stone tones, subtle hand-painted game-map illustration texture, natural daylight from above, soft even lighting, no cast shadow to one side. The rock cluster stands alone on a plain flat neutral light grey empty background, no soil mound, no grass, no other plants, no terrain, no scene. Isolated single game sprite asset, centered, fully visible with clear empty margin around the stones.
```

## 核心负向提示词（任务文本，逐字用于生成）

```text
photorealistic, macro photography, 3D render, toy plastic look, exaggerated cartoon chibi, isometric view, oblique view, angled view, three-quarter view, side view, horizon, sky, clouds, landscape scenery, map illustration with terrain, rolling hills, slopes, embankment, dirt path, road, river, water, pond, village, buildings, fence, characters, animals, birds, flowers in rows, bushes, shrubs, second tree, extra props, scattered loose stones far from cluster, directional sunlight, long cast shadow, strong contrast, dark black gaps, oversaturated neon green, glossy leaves, text, labels, watermark, UI, frame border, vignette, visible background gradient
```

## 工具适配层（SDXL / ComfyUI，MAP-PILOT-05）

**适配层只做格式/先验压制，不改变视觉事实。** 沿用草地贴图试点的实测结论：SDXL Base 对 "game map / top down" 先验会回退成整幅场景，因此：

- 主体语汇固定为 `isolated single game sprite asset`，背景固定为 `plain flat neutral light grey empty background`；
- 场景、地形、第二主体、斜视视角全部进入负向清单；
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
| 1.0.0 | DRAFT | 建立孤树与岩石堆两个俯视单体变体；引用 VIS-017、5.30、5.31；SDXL 适配层随 MAP-PILOT-05 实测补充。 |
