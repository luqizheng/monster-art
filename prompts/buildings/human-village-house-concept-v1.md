# MONSTER Human Village House Concept Prompt

**Prompt ID：** MONSTER-HUMAN-VILLAGE-HOUSE-CONCEPT
**Version：** 1.0.0
**Status：** DRAFT（为 MON-HUM-BLD-VIL-0001 概念试点任务组装；正文尚未经用户确认）
**Authority：** `docs/art-direction/art-bible-v0.1.md`、`docs/decisions/visual-decisions.md`、`docs/art-direction/chapters/5.1-5.12-human-architecture-and-village-buildings.md`、`docs/art-direction/chapters/5.13-5.21-human-village-market-housing-and-infrastructure.md`
**Purpose：** 普通人类农户住宅（MON-HUM-BLD-VIL-0001）的概念稿生成任务提示词，含 hero 主视图与四视图一致性表两个任务变体。

## 1. 任务元数据

```yaml
prompt_id: MONSTER-HUMAN-VILLAGE-HOUSE-CONCEPT
prompt_version: 1.0.0
asset_id: "MON-HUM-BLD-VIL-0001"
asset_name: "Ordinary human farmer house — mixed timber/stone pilot"
asset_category: "architecture / human village building"
task_type: "concept"
status: "DRAFT"
```

## 2. 设计依据

```yaml
design_sources:
  art_bible: "docs/art-direction/art-bible-v0.1.md"
  chapters:
    - "docs/art-direction/chapters/5.1-5.12-human-architecture-and-village-buildings.md"   # 5.1/5.2/5.7/5.8 CONFIRMED
    - "docs/art-direction/chapters/5.13-5.21-human-village-market-housing-and-infrastructure.md" # 5.15 第 2 级普通农户住宅 CONFIRMED
  decision_ids: ["VIS-001", "VIS-002", "VIS-003", "VIS-006", "VIS-007", "VIS-008", "VIS-009"]
  source_revision: "monster-art@main (86510f5, 2026-12-13 读取)"
```

## 3. 资产任务简报（字段对照 MONSTER-ASSET-TEMPLATE v1.0.0）

```text
ASSET:
一栋普通人类农户住宅的独栋建筑概念稿。

PURPOSE:
MONSTER 美术管线首个视觉试点；后续经评审才转实时 3D 资产。

ESTABLISHED DESIGN FACTS:
- 经典奇幻风格，以历史中世纪建筑为基础（5.1/5.2 CONFIRMED）。
- 地域自然混合材料体系 D：木石混获地区可自然形成石基座、木构架、灰泥墙（5.7 CONFIRMED）。
- 屋顶与色彩由当地材料与传统自然形成，自然沉稳（5.8 CONFIRMED）。
- 普通农户住宅为标准农舍，相对完整居住空间，可带小院/储藏间（5.15 第 2 级 CONFIRMED）。
- 奇幻写实 + 精致写实微缩模型感 + 自然日光（VIS-001/002/003 CONFIRMED）。

PROPOSED PILOT DIRECTIONS（本 brief 提出的试点假设，不是新 canon）:
- 温带乡村环境；木材与石材均易获得。
- 混合构造：低石基座 + 克制木构架 + 朴素墙体内填 + 实用坡屋顶。
- 屋顶探索木瓦或茅草；不得混用得视觉杂乱。

OPEN / UNKNOWN:
- 精确尺寸、性能预算；地域映射参数（5.8 明示保持 OPEN）。

REQUIRED FEATURES:
- 石基座、木构架、灰泥内填、坡屋顶、石砌烟囱、木板门（铁铰链）、木百叶小窗。

FORBIDDEN FEATURES:
- 贫屋/富裕农庄/庄园化表现；任意魔法装饰光效；文字/标注/水印/UI；
  人物、动物、村庄、道路、农田等额外场景元素。

SCALE AND VIEW:
- 概念展示距离；hero 3/4 视图 + 四视图一致性表；建筑完整可见。

ENVIRONMENT AND LIGHT:
- 孤立建筑 + 简单草地；柔和自然日光。

OUTPUT REQUIREMENTS:
- hero.jpg：3/4 外观概念图；views.jpg：正/左/后/俯 3/4 四视图同款一致性表；
  高分辨率 JPEG（实际文件编码以签名检测为准）；无文字无水印（平台强制水印例外须记录）。
```

## 4. 变体 A — Hero 3/4 视图（实际发送文本）

以下英文文本为 v1.0.0 记录的实际任务文本（global 前缀逐字引用 MONSTER-GLOBAL-STYLE@1.0.0，随后为资产任务与负向约束）：

```text
Create a visual asset for MONSTER, a grounded fantasy world presented as a carefully crafted, zoomable miniature world.

Overall visual direction: grounded fantasy realism with refined, realistic miniature-diorama presentation. Favor believable physical forms, coherent scale relationships, convincing natural materials, and details that feel designed for a living world rather than a toy-like fantasy illustration.

Use a restrained, natural visual language for ordinary regions. Stronger fantastical visual treatment is appropriate only when the specific brief identifies a special or supernatural place, object, or subject.

Lighting should feel physically coherent and primarily motivated by natural daylight unless the task explicitly specifies another time or lighting condition. Preserve material readability and spatial clarity.

Subject of this task: exterior concept art of one ordinary human farmer family dwelling in a temperate medieval-fantasy village, at a modest ordinary-farmer wealth level — a complete, compact single-family farmhouse, clearly neither a shack nor a manor. Mixed timber-and-stone construction, historically plausible: a low foundation of rough natural fieldstone; walls of hand-hewn dark oak timber framing in a restrained, practical pattern with modest limewashed plaster infill; a practical pitched gable roof clad in weathered grey-brown wooden shingles; a small stone chimney at one gable end; a solid plank door with black iron hinges; a few small windows with wooden shutters. The house shows natural age and weathering: moss on the stone base, silvered wood, small patched repairs, slight irregularity — a lived-in house built and maintained over generations. Roof, walls, foundation, entrance and windows must be structurally believable and logically connected.

View: three-quarter exterior hero view showing two sides of the house at once. The building stands alone on a plain patch of grass; no village, no road, no fields, no fences, no people, no animals, no other props. The entire building is fully visible with clear space around it. Soft natural daylight, physically coherent shadows, natural muted colors.

Avoid cartoon or chibi proportions, toy-like plastic materials, low-detail board-game appearance, arbitrary high-fantasy ornament, excessive visual noise, incoherent scale relationships, physically implausible construction, random glowing effects, gratuitous saturation. No people, no animals, no text, no labels, no watermark, no UI, no frame borders. Do not invent lore, decoration or additional structures beyond this description.
```

## 5. 变体 B — 四视图一致性表（实际发送文本）

同一 global 前缀 + 同一建筑描述，替换视图段为：

```text
Create a visual asset for MONSTER, a grounded fantasy world presented as a carefully crafted, zoomable miniature world.

Overall visual direction: grounded fantasy realism with refined, realistic miniature-diorama presentation. Favor believable physical forms, coherent scale relationships, convincing natural materials, and details that feel designed for a living world rather than a toy-like fantasy illustration.

Use a restrained, natural visual language for ordinary regions. Lighting should feel physically coherent and motivated by natural daylight. Preserve material readability and spatial clarity.

Subject of this task: a multi-view consistency reference sheet of one ordinary human farmer family dwelling in a temperate medieval-fantasy village, at a modest ordinary-farmer wealth level — a complete, compact single-family farmhouse, clearly neither a shack nor a manor. Mixed timber-and-stone construction, historically plausible: a low foundation of rough natural fieldstone; walls of hand-hewn dark oak timber framing in a restrained, practical pattern with modest limewashed plaster infill; steep pitched roofs clad in weathered grey-brown wooden shingles; a small stone chimney rising at the roof ridge junction; a solid plank door with black iron hinges; a few small windows with wooden shutters; one small loft window inside each gable wall, and no dormer windows on the roof slopes. The identical house appears in all four cells of a 2x2 grid on a plain neutral light background: top-left cell a straight-on flat front elevation view, top-right cell a straight-on flat left side elevation view, bottom-left cell a straight-on flat rear elevation view, bottom-right cell an elevated three-quarter view seen from above. The three elevation cells are flat orthographic views with no perspective distortion, all at the same scale. Every cell shows the same proportions, materials, colors, roof shape, chimney position and window placement, only seen from different directions. Soft even natural daylight in all cells; each cell shows the entire building fully visible with clear space around it; plain background, no village, no road, no fields, no fences, no people, no animals, no props.

Avoid cartoon or chibi proportions, toy-like plastic materials, low-detail board-game appearance, arbitrary high-fantasy ornament, excessive visual noise, incoherent scale relationships, physically implausible construction, random glowing effects, gratuitous saturation. No people, no animals, no text, no labels, no view names, no numbers, no watermark, no UI, no frame borders. Do not invent lore, decoration or additional structures beyond this description.
```

试点允许的屋顶替代探索（茅草变体）：将变体 A 中的 "a practical pitched gable roof clad in weathered grey-brown wooden shingles" 替换为 "a practical steep pitched gable roof clad in golden-brown thatch, neatly combed and compact"，其余文本不变；仅用于同版本内的候选探索，不构成新版本。

> 试点过程记录：变体 B 共发送两版。
> - 第一版（产出 `views-a`，即入选 `views.jpg`）：建筑描述为 "The house has a compact cross-gabled plan: a main range with a large gable and a perpendicular gabled wing, forming a T-shaped footprint. … one small loft window in each gable."，视图段为 "top-left cell front view, top-right cell left side view, bottom-left cell rear view, bottom-right cell elevated three-quarter view seen from above"（未含正交与禁老虎窗措辞）。
> - 第二版（产出 `views-b`，未入选）：即上方当前正文，增加平面正交视图要求与 "no dormer windows on the roof slopes"；生成结果风格漂移加重，故未选用。
> 两版均未使用 hero 图作为参考输入（目标工具无图生图能力）。
>
> 候选存档映射（全部为 glm-image hd 2026-12-13 试点输出；`alternates/` 下的 4 张按用户要求入库供评审挑选）：
> - `hero.jpg` = hero-b（变体 A 文本，木瓦屋顶）；`views.jpg` = views-a（变体 B 第一版文本）
> - `alternates/hero-a-shingle.jpg` = 变体 A 文本的另一采样
> - `alternates/hero-c-thatch.jpg` = 变体 A 茅草屋顶替换版（见第 5 节替换规则）
> - `alternates/hero-d-shingle.jpg` = 变体 A 文本 + 工具参数 no_watermark=true（该参数无效，仍带平台角标）
> - `alternates/views-b.jpg` = 变体 B 第二版文本（正交视图 + 禁老虎窗措辞）

## 6. 负向约束引用

- 基础：MONSTER-NEGATIVE-BASE@1.0.0（已折入上方文本的 Avoid 段，因目标工具无独立负向参数）。
- 任务专属禁止项：人物、动物、村庄/道路/农田、文字/标注/水印/UI/边框、魔法光效、庄园化装饰。

## 7. 工具适配记录（glm-image）

- 供应商/模型：智谱 BigModel（open.bigmodel.cn）/ `glm-image`，quality=hd。
- 单一文本 prompt 字段，无独立负向参数：负向约束折入正文；global 前缀逐字内嵌。
- 无 seed 暴露：seed 不可记录。
- 输出尺寸：变体 A 1568x1056；变体 B 1280x1280。
- 生成结果由工具自动下载；本批实际文件签名为 JPEG（FF D8 FF），尽管初始文件名使用 .png。仓库保留原始字节，仅将六个文件扩展名更正为 .jpg，不做转码或像素修改。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 1.0.0 | DRAFT | 为 MON-HUM-BLD-VIL-0001 概念试点组装：global 前缀 + 5.1/5.2/5.7/5.8/5.15 已确认约束 + brief 试点假设 + 基础负向约束；含 hero 与四视图两变体。待用户确认后转 PROPOSED/CONFIRMED。 |
