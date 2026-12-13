# MONSTER Asset Prompt Template

**Template ID：** MONSTER-ASSET-TEMPLATE  
**Version：** 1.0.0  
**Status：** CONFIRMED WORKFLOW TEMPLATE

此模板用于把已经完成设计的资产转化为可执行生成任务。方括号字段必须由任务发起者填写；没有可靠依据的字段应标记为 `OPEN / NOT SPECIFIED`，不得由模型自行当作世界观事实补齐。

## 1. 任务元数据

```yaml
prompt_id: MONSTER-ASSET-TEMPLATE
prompt_version: 1.0.0
asset_id: "TBD"
asset_name: "TBD"
asset_category: "TBD"
task_type: "concept | reference | production_asset | variation"
status: "DRAFT"
```

## 2. 设计依据

```yaml
design_sources:
  art_bible: "docs/art-direction/art-bible-v0.1.md"
  chapters: []
  decision_ids: []
  source_revision: "TBD"
```

只引用与当前资产直接相关的章节。引用章节时保留其 CONFIRMED、PROPOSED、OPEN 状态。

## 3. 资产任务简报

```text
ASSET:
[明确描述本次要生成的对象，不混入其他资产。]

PURPOSE:
[游戏内用途、展示用途或验证目的。]

ESTABLISHED DESIGN FACTS:
[只写来源文档中已确认的事实，并注明来源。]

PROPOSED DESIGN DIRECTIONS:
[可选。明确标记为建议，不得伪装成既定设定。]

OPEN / UNKNOWN:
[列出当前尚未决定的内容；要求生成结果不要擅自固化这些内容。]

REQUIRED FEATURES:
[必须出现的轮廓、结构、材质、功能特征或识别点。]

FORBIDDEN FEATURES:
[不得出现的元素、错误结构或不符合设定的内容。]

SCALE AND VIEW:
[观察距离、镜头角度、参照物或展示尺度；未知则标记 OPEN。]

ENVIRONMENT AND LIGHT:
[环境、时间、天气和光照要求；不适用时说明。]

OUTPUT REQUIREMENTS:
[图像/模型/贴图/透明背景/视图数量/文件格式等具体要求。]
```

## 4. 最终提示词拼装

按以下顺序组合，必要时按目标工具语法调整：

1. 引入 `MONSTER-GLOBAL-STYLE` 对应版本；
2. 插入资产类别提示词（如已建立）；
3. 插入设计依据中的已确认约束；
4. 插入本任务的资产简报；
5. 插入通用负向约束及任务专属禁止项；
6. 加入输出规格；
7. 最后才应用生成工具的格式适配。

## 5. 生成前检查

- [ ] 资产目标明确，单次任务没有混合多个无关资产；
- [ ] 已引用对应 Art Bible / 专题章节；
- [ ] 已区分 CONFIRMED、PROPOSED 和 OPEN；
- [ ] 没有把未讨论的种族或世界观细节当成事实；
- [ ] 已明确观察距离或说明暂不要求；
- [ ] 已明确输出类型和用途；
- [ ] 已检查全局提示词与专题约束是否冲突。

## 6. 生成后记录

正式资产元数据由 P3 定义。本阶段建议先记录以下最小信息：

```yaml
generation_record:
  asset_id: "TBD"
  prompt_id: "MONSTER-ASSET-TEMPLATE"
  prompt_version: "1.0.0"
  global_prompt: "MONSTER-GLOBAL-STYLE@1.0.0"
  category_prompt: null
  design_sources: []
  generator:
    provider: "TBD"
    model: "TBD"
    version: "TBD"
  parameters: {}
  seed: null
  generated_at: "TBD"
  output_files: []
  review_status: "unreviewed"
```

此处是工作记录建议，不替代 P3 的正式资产元数据 Schema。
