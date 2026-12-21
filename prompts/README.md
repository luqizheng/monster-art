# MONSTER Prompt System

本目录管理 MONSTER 的 AI 美术生成提示词。提示词是可追溯、可组合、可版本化的生产规范，不绑定某一家生成模型或供应商。

## 设计目标

1. **一致性**：所有资产提示词遵循同一套已确认的视觉基线。
2. **可组合**：全局约束、类别规则、专题设计和单项资产描述分层组合。
3. **可追溯**：每次生成都能定位提示词 ID、版本和引用的设计文档版本。
4. **工具中立**：提示词正文不依赖某个模型的专有语法；模型适配内容单独记录。
5. **不越权定义设计**：提示词不得自行把 PROPOSED 或 OPEN 内容升级为 CONFIRMED。

## 目录结构

- `global/`：全局风格与通用生成约束。
- `templates/`：单项资产提示词模板、负向约束和任务输入结构。
- `characters/`、`buildings/`、`environments/`、`props/`、`ui/`、`animations/`：未来按资产类别维护的提示词。
- `adapters/`：未来存放不同生成工具的格式适配规则，不放置唯一权威的视觉设定。

类别目录可以随着真实生产需求逐步创建，不要求一次性填满。

## 提示词组合顺序

建议按以下顺序构造一次生成任务：

1. 全局风格约束（global）
2. 对应资产类别提示词（category）
3. 引用的美术专题规则（art-direction chapter）
4. 单项资产描述（asset brief）
5. 生成任务与输出要求（task/output）
6. 工具适配层（adapter，可选）

若不同层内容冲突，优先级为：

**已确认的视觉决策 → Art Bible → 已确认专题章节 → 类别提示词 → 单项资产描述 → 工具适配语法。**

工具适配层不得改变资产的世界观或视觉事实。

## 状态约定

- `CONFIRMED`：用户明确确认，可作为正式生成约束。
- `PROPOSED`：专业建议，只有用户确认后才升级。
- `OPEN`：尚未决定；生成任务必须避免擅自补全为既定设定。
- `DRAFT`：尚在编写或测试，不应作为正式生产基线。

## 当前入口

- [全局风格核心提示词 v1](global/monster-style-core-v1.md)
- [单项资产提示词模板 v1](templates/asset-prompt-template-v1.md)
- [通用负向约束 v1](templates/negative-constraints-v1.md)
- [正俯视村庄房屋精灵 v0.2.0（p2z8 R2，DRAFT）](buildings/top-down-village-house-sprite-v0.2.md)
- [31° 村庄房屋参考图探针 v0.1.0（p2z14，DRAFT）](buildings/oblique-village-house-reference-v0.1.md)
- [31° 村庄整屋 Hero House v0.1.0（G0，DRAFT）](buildings/oblique-village-house-hero-v0.1.md)
- [31° 村庄整屋 Hero House 受控重绘 v0.1.0（p2z20，DRAFT）](buildings/oblique-village-house-hero-repaint-v0.1.md)
- [40° 村庄整屋 Hero House 受控重绘 v0.2.0（p2z25，DRAFT）](buildings/oblique-village-house-hero-repaint-v0.2.md)
- [40° 村庄整屋 Hero House 参考图引导重绘 v0.3.0（p2z26，DRAFT）](buildings/oblique-village-house-hero-repaint-v0.3.md)
- [40° 村庄整屋 Hero House 参考图引导重绘 v0.4.0（p2z27 构图锁定，DRAFT）](buildings/oblique-village-house-hero-repaint-v0.4.md)
- [40° 村庄整屋 Hero House 去烘焙地面投影 v0.1.0（p2z29 引擎阴影前置，DRAFT）](buildings/oblique-village-house-hero-shadowless-v0.1.md)
- [提示词清单](../manifests/prompts.yaml)

## 版本规则

- 提示词使用稳定 ID 与独立版本号，例如 `MONSTER-GLOBAL-STYLE@1.0.0`。
- 修正错别字或不改变含义的编辑可增加 patch。
- 增加新的可选约束或字段可增加 minor。
- 改变视觉含义、约束优先级或组合方式必须增加 major，并记录变更原因。
- 任何正式生成任务都应记录实际使用的提示词版本，不能只记录“使用了最新提示词”。
