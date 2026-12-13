# MONSTER 美术资产元数据与清单规范 v1

状态：**P3 推荐基线**。本规范建立资产身份、来源追溯、文件记录和游戏交付追踪；在实际生产中遇到不适配情形时允许提出 v1.x 修订，不得静默改变字段含义。

## 1. 设计目标

- 资产具有跨目录、跨版本稳定的唯一 ID；文件改名或移动不改变 ID。
- 每项正式资产都能追溯到设计依据、提示词版本和生成记录。
- 区分“资产逻辑实体”和“资产文件”：一个模型资产可以由模型、材质、贴图、LOD 等多个文件组成。
- 原始生成稿、处理中间稿、审核通过资产和游戏导出物分开管理。
- 元数据对生成工具和引擎保持中立；Godot 导入细节放在交付记录中。
- 清单记录真实资产；示例不得混入生产清单。

## 2. 稳定资产 ID

格式：`MON-{SCOPE}-{TYPE}-{SUBTYPE}-{NNNN}`

- `MON`：项目命名空间。
- `SCOPE`：视觉归属范围，如 `HUM`（人类）、`DWA`（矮人）、`WLD`（世界通用）。种族/文化尚未确定时使用 `GEN`，不得猜测归属。
- `TYPE`：资产大类，如 `BLD`（建筑）、`CHR`（角色）、`PRP`（道具）、`ENV`（环境）、`VEH`（载具）、`VFX`（特效）、`UI`（界面）。
- `SUBTYPE`：稳定的短分类代码，如 `VIL`（村庄建筑）、`URB`（城市建筑）、`FUR`（家具）。新代码登记在本规范的变更记录中。
- `NNNN`：该命名空间与类型组合内的四位递增序号，从 0001 开始，不回收、不复用。

示例（仅说明格式，不代表已存在资产）：`MON-HUM-BLD-VIL-0001`。

ID 不包含文件路径、模型名、生成工具、日期、prompt 版本或状态。变体使用 `variants` 关系记录，不通过复制主 ID 或随意追加后缀制造新实体。若变体在用途、结构或审核上需要独立管理，应分配独立 ID 并使用 `derived_from` 指向来源资产。

## 3. 资产生命周期

| 状态 | 含义 | 可否作为游戏正式输入 |
|---|---|---|
| `planned` | 已规划，尚无生成文件 | 否 |
| `generated` | 已产生候选输出，尚未筛选 | 否 |
| `working` | 正在编辑、修复或整合 | 否 |
| `review` | 提交视觉/技术审核 | 否 |
| `approved` | 已通过审核，可进入发布候选 | 仅经发布清单纳入后 |
| `rejected` | 当前候选被否决，保留记录 | 否 |
| `retired` | 已退役，不再用于新发布 | 否 |

状态变化必须有记录（操作者、时间、原因）。`rejected` 和 `retired` 不删除历史。重新制作应建立新候选版本；是否复用资产 ID 取决于是否仍是同一逻辑资产。

## 4. 版本与来源

- `asset_version`：资产内容版本，采用 `MAJOR.MINOR.PATCH`。MAJOR 表示身份/用途或结构性变化；MINOR 表示可见设计或组成变化；PATCH 表示修复、优化或无语义变化。初次登记为 `0.1.0`，审核通过版本可升为 `1.0.0`。
- `design_refs`：引用 Art Bible、决策记录或专题章节的仓库相对路径，可附章节锚点。引用只表示设计依据，不意味着 OPEN/PROPOSED 已被确认。
- `prompt_refs`：必须固定到 prompt ID 与不可变版本；不要只记录提示词文件路径。
- `generation_records`：记录 provider、model、model_version、参数、seed（如可用）、生成时间、输出文件和原始任务标识。未知字段留空或省略，不虚构 seed。
- `derived_from`：派生资产来源；`variants`：同一逻辑资产的变体关系。

## 5. 文件与资产包

`files` 是文件清单，不是单一主文件字段。每个文件可记录：

- `role`：如 `source`、`preview`、`model`、`texture`、`material`、`lod`、`thumbnail`、`documentation`。
- `path`：相对仓库根目录的路径；禁止绝对路径和机器本地路径。
- `format`、`size_bytes`、`sha256`：文件格式、字节数和 SHA-256。
- `dimensions`：适用于图像的宽高；`resolution` / `poly_count` 等按类型可选。
- `depends_on`：同一资产包内的文件依赖，引用文件路径。
- `lod_level`、`variant_id`：仅适用于对应文件。

文件哈希应在文件内容最终确定后计算。修改文件内容必须更新哈希；不得因文件路径相同就认为内容未变。多文件模型包、贴图集、动画和 LOD 均作为同一资产下的多个文件或关系管理，不强制每种资产都具备所有字段。

## 6. 推荐目录布局

```text
assets/
  source/{asset-id}/       # 未筛选的原始生成输出，保留原始文件
  working/{asset-id}/      # 编辑、修复、重拓扑、合成中的工作文件
  approved/{asset-id}/     # 已审核通过的权威资产文件
  previews/{asset-id}/     # 缩略图、展示图和审核预览
exports/{release-id}/      # 面向游戏仓库的发布包
manifests/
  assets.yaml              # 资产注册清单
  prompts.yaml             # 提示词注册清单
schemas/
  asset.schema.json        # 元数据结构校验
```

这是目录建议，不要求空目录提前创建。资产 ID 是身份，目录仅是存储位置。正式资产应在 `approved/` 中有权威文件；导出包可以重组文件，但必须保留资产 ID 和版本映射。

## 7. 游戏交付追踪

`game_delivery` 记录目标仓库、目标路径、导入状态、游戏仓库 commit、导出包版本及备注。仅在实际导入并验证后将状态标记为 `integrated`。本规范不假设游戏仓库当前路径或 Godot 导入参数。

建议交付状态：`not_exported`、`exported`、`integrated`、`verified`、`blocked`。发布包应另有 release manifest，记录包含的资产 ID、资产版本、文件哈希和目标游戏 commit。

## 8. 最小登记要求

- 规划阶段：`id`、`name`、`category`、`status`。
- 生成阶段：补充 `prompt_refs` 和至少一条 `generation_records`；工具不支持的字段可空缺。
- 送审阶段：补充预览文件、设计依据、审核请求信息。
- 审核通过：记录审核人/时间/结论，确认正式文件哈希。
- 游戏集成：补充 `game_delivery`，不得仅凭复制文件标记为 verified。

## 9. 示例（非生产数据）

示例 ID `MON-HUM-BLD-VIL-0001` 仅用于说明格式。真实清单不应添加这个示例，除非该资产确实被创建并登记。请参照 `manifests/assets.yaml` 的空清单结构。

## 10. 变更记录

- v1.0.0：建立稳定 ID、生命周期、版本、来源追溯、多文件资产包和游戏交付字段的初始推荐基线。
