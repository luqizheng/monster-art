# MONSTER World Map Asset Prompt Template

**Prompt ID：** MONSTER-WORLD-MAP-ASSET-TEMPLATE
**Version：** 1.0.0
**Status：** DRAFT
**Authority：** `docs/art-direction/world-map-asset-production-v1.0.md`、Art Bible、VIS-017 与对应专题章节
**Purpose：** 为 MONSTER 地图环境资产提供工具中立的生成任务模板。

> 本文件是地图资产任务模板，不是独立的风格规范。必须与全局风格核心、通用负向约束和具体专题设计共同使用。

> **世界地图视觉优先级：** 本模板用于世界地图时，VIS-017 的纯 2D 正上方 Top-down 决策优先于全局风格核心中较早的“3D miniature-diorama”措辞。请将其解释为精致、可信的 2D 地图插画质感，不得生成 3D 微缩沙盘、等距、斜视或透视画面。

## 1. 使用前必须填写

- 资产名称与稳定 ID（尚未分配时明确写明 planned，不得虚构 ID）；
- 资产类别：surface / landform / water detail / vegetation / route detail / landmark；
- 构图类型：tile / isolated sprite / cluster / material reference / full-map concept；
- 对应 Art Bible 与专题章节；
- 目标观察层级：world overview / region / maximum city-map detail；
- 地域、气候和生态事实（仅填写已有设计依据的内容）；
- 输出尺寸、宽高比、透明背景、平铺要求和阴影策略；
- 允许的旋转、镜像、缩放和材质变体。

## 2. 工具中立 Prompt 模板

```text
Create a MONSTER world-map art candidate.

VISUAL AUTHORITY:
Follow the MONSTER confirmed visual baseline: grounded fantasy realism, refined high-definition map illustration, strict 2D vertical top-down orthographic view. The camera looks straight down at the ground. Preserve believable natural materials, coherent geography, restrained ordinary-region fantasy treatment, and clear map-scale readability.

ASSET BRIEF:
- Asset name / ID: [name and stable ID, if assigned]
- Asset category: [surface / landform / water detail / vegetation / route detail / landmark / other]
- Composition type: [tile / isolated sprite / cluster / material reference / full-map concept]
- Geographic or ecological context: [only confirmed facts; otherwise leave unspecified]
- Target observation level: [world overview / region / maximum city-map detail]
- Required recognizable features: [list]
- Allowed variants: [list or none]

CAMERA AND COMPOSITION:
Strict vertical top-down view, no perspective, no isometric projection, no oblique camera, no visible horizon, no side elevation, no 2.5D or 3D diorama presentation. [Add composition-specific requirements.]

MATERIAL AND LIGHT:
Use believable natural material appearance and restrained, coherent color relationships. Do not bake strong directional shadows into reusable sprites unless explicitly requested. [Specify the intended lighting state if the asset is a lighting-specific reference.]

OUTPUT:
[Specify canvas dimensions/aspect ratio after the pilot defines them.]
[Specify true transparent alpha / seamless edges / isolated object / cluster boundary.]
Keep the asset readable at its intended in-game display size. Do not add labels, UI, text, watermarks, borders, or unrelated objects.

DESIGN SAFETY:
Do not invent geography, waterways, ecological facts, buildings, settlements, history, symbols, or simulation states that are not present in the brief or cited design references. If a detail is unspecified, keep it visually neutral rather than asserting new world lore.
```

## 3. 生成后记录

按实际工具能力记录 provider、model、model_version、参数、seed、生成时间、原始任务标识和输出文件。工具未提供的字段留空，不得推测补齐。

## 4. 工具适配边界

Meowa 或其他工具的专有参数应记录在生成记录或独立 adapter 中。不得将供应商语法写入本模板的权威视觉约束，也不得因工具限制擅自改变顶视角、资产结构或 Art Bible 事实。
