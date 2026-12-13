# MONSTER Global Style Core

**Prompt ID：** MONSTER-GLOBAL-STYLE  
**Version：** 1.0.0  
**Status：** CONFIRMED BASELINE  
**Authority：** `docs/art-direction/art-bible-v0.1.md` 与 `docs/decisions/visual-decisions.md`  
**Purpose：** 为 MONSTER 各类视觉资产提供共同的全局风格约束。

> 本文件只承载已经确认的全局视觉方向。具体种族、建筑、地理环境、服饰、道具和技术参数应由对应专题或资产任务提供。

## 1. 可复用核心提示词

以下文本可作为各类图像或视觉资产任务的全局前缀：

```text
Create a visual asset for MONSTER, a grounded fantasy world presented as a carefully crafted, zoomable miniature world.

Overall visual direction: grounded fantasy realism with refined, realistic miniature-diorama presentation. Favor believable physical forms, coherent scale relationships, convincing natural materials, and details that feel designed for a living world rather than a toy-like fantasy illustration.

Use a restrained, natural visual language for ordinary regions. Stronger fantastical visual treatment is appropriate only when the specific brief identifies a special or supernatural place, object, or subject.

Lighting should feel physically coherent and primarily motivated by natural daylight unless the task explicitly specifies another time or lighting condition. Preserve material readability and spatial clarity.

The result must feel compatible with a coherent shared world. Avoid arbitrary stylistic changes, exaggerated cartoon proportions, plastic toy appearance, gratuitous ornament, and visual complexity that harms readability.

Respect the exact subject, scale cues, cultural and environmental facts, and design references supplied by the asset brief. Do not invent unresolved MONSTER lore or silently turn tentative design proposals into established facts.
```

## 2. 使用规则

- 该核心提示词是全局共同前缀，不是完整资产提示词。
- 必须与具体资产任务组合使用；不能仅凭本文件生成某个种族或建筑的定稿。
- 如果任务明确指定夜晚、室内、火光、特殊区域或其他光照条件，应服从该任务的具体要求，同时保持材质与空间关系可信。
- 若专题文档存在明确的 CONFIRMED 规则，应追加引用该专题；不能让通用前缀覆盖专题细节。
- 不得从本提示词推导未确定的角色身高、建筑尺寸、历史年代参数或引擎技术指标。

## 3. 建议附加的任务信息

每次生成时至少补充：

- 资产名称与唯一资产 ID（如已分配）；
- 资产类别；
- 所属种族、地域、时代或社会身份（仅在适用且已定义时填写）；
- 设计依据文档及章节；
- 观察距离或展示用途；
- 需要保留的结构和识别特征；
- 输出类型与目标用途。

## 4. 变更记录

| Version | Status | Change |
|---|---|---|
| 1.0.0 | CONFIRMED BASELINE | 建立工具中立的全局风格核心，承载已确认方向，不引入未定种族或资产细节。 |
