# MONSTER Shared Negative Constraints

**Prompt ID：** MONSTER-NEGATIVE-BASE  
**Version：** 1.0.0  
**Status：** CONFIRMED BASELINE

本文件定义跨类别通用的负向约束。资产类别或单项任务可以追加更具体的禁止项，但不得与已确认设计冲突。

## 1. 通用负向提示词

可按生成工具支持情况使用：

```text
Avoid cartoon or chibi proportions, toy-like plastic materials, low-detail board-game appearance, arbitrary high-fantasy ornament, excessive visual noise, incoherent scale relationships, physically implausible construction, inconsistent material response, random glowing effects, gratuitous saturation, generic copy-paste repetition, and details that obscure the subject's primary silhouette or function.

Do not invent unspecified MONSTER lore, race anatomy, cultural symbols, historical facts, architectural measurements, or technical specifications. Do not treat proposed or open design notes as confirmed requirements.
```

## 2. 使用边界

- 负向提示词不是绝对规则；若单项任务明确要求某种特殊表现，应以有依据的任务要求为准。
- 不得用负向提示词排除某个尚未定义的种族或文化特征。
- 不得仅为追求“写实”而删除已确认的奇幻设定。
- 工具不支持负向提示词时，将约束改写为正向要求或人工审核清单。

## 3. 资产专属补充

每个资产任务可增加：

- 不应出现的结构或错误部件；
- 不应出现的文字、标识或符号；
- 不应出现的现代物件（仅当该任务的时代设定已明确时）；
- 不应出现的额外人物、道具或背景元素；
- 不应出现的视角、裁切或展示方式。

## 4. 变更记录

| Version | Status | Change |
|---|---|---|
| 1.0.0 | CONFIRMED BASELINE | 建立跨类别通用负向约束，明确不得凭空补完未定义的 MONSTER 设定。 |
