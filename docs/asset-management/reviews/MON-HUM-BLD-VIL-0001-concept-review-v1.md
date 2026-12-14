# MON-HUM-BLD-VIL-0001 — 概念候选评审记录 v1

- 资产 ID：`MON-HUM-BLD-VIL-0001`
- 评审阶段：概念候选 / AI 辅助预审
- 评审基线：`monster-art main @ 7b34326d9c8d57273776a643126b6d812bad0082`
- 记录日期：2026-12-13
- 评审状态：`HUMAN_DECISION_RECORDED`（用户已选择 Hero A）
- 最终批准：**未批准**
- 生产资产登记：**未登记**（`manifests/assets.yaml` 保持空清单）

> 本记录是 AI 辅助预审，不是视觉审核签署、技术审核签署或真人最终批准。AI 不得将该资产推进到 `approved`。

## 1. 评审范围与文件清单

本轮按用户提供的完整路径清单检查 6 张候选图及提示词记录。仓库根目录：`C:\\projects\\monster-art`。

| 文件角色 | 仓库相对路径 | 本地绝对路径 |
|---|---|---|
| 主候选 Hero | `assets/source/MON-HUM-BLD-VIL-0001/hero.jpg` | `C:\\projects\\monster-art\\assets\\source\\MON-HUM-BLD-VIL-0001\\hero.jpg` |
| 主候选 Views | `assets/source/MON-HUM-BLD-VIL-0001/views.jpg` | `C:\\projects\\monster-art\\assets\\source\\MON-HUM-BLD-VIL-0001\\views.jpg` |
| 木瓦候选 A | `assets/source/MON-HUM-BLD-VIL-0001/alternates/hero-a-shingle.jpg` | `C:\\projects\\monster-art\\assets\\source\\MON-HUM-BLD-VIL-0001\\alternates\\hero-a-shingle.jpg` |
| 茅草候选 C | `assets/source/MON-HUM-BLD-VIL-0001/alternates/hero-c-thatch.jpg` | `C:\\projects\\monster-art\\assets\\source\\MON-HUM-BLD-VIL-0001\\alternates\\hero-c-thatch.jpg` |
| 木瓦候选 D | `assets/source/MON-HUM-BLD-VIL-0001/alternates/hero-d-shingle.jpg` | `C:\\projects\\monster-art\\assets\\source\\MON-HUM-BLD-VIL-0001\\alternates\\hero-d-shingle.jpg` |
| 第二版视图表 | `assets/source/MON-HUM-BLD-VIL-0001/alternates/views-b.jpg` | `C:\\projects\\monster-art\\assets\\source\\MON-HUM-BLD-VIL-0001\\alternates\\views-b.jpg` |

提示词与生成溯源：
- `prompts/buildings/human-village-house-concept-v1.md`
- `manifests/prompts.yaml`

本轮图片均从 GitHub `main@7b34326` 读取并逐张查看。图像文件的 Git blob SHA 由 Git 管理；资产元数据所需的文件 SHA-256、字节数、真实 MIME 与像素尺寸尚未建立，须在文件格式修正后从最终文件字节重新计算，不能把 Git blob SHA 当作 SHA-256。

## 2. 总体视觉评审

所有候选图都具备本试点需要的基础视觉语言：中世纪乡村建筑、石材基座、木构架/灰泥墙、自然材料、自然日光与写实微缩模型表现。主要差异在住宅财富等级、体量、屋顶材料和结构复杂度。

### 2.1 Hero 主图

**`hero.jpg` — 用户已选择为标准普通农户住宅的视觉基准（方向确认，不等于资产批准）**

- 优点：构图完整、材料可信、石基与木构关系清晰，整体质感优秀。
- 问题：双山墙/交叉屋顶体量较大，窗户较多，整体更接近普通农户住宅的富裕端或上限。
- 用户决定：选择该 Hero 作为标准普通农户住宅的首版视觉基准。后续 3D blockout 应以此图为主要外观参考；其实际尺寸、结构和建模细节仍须由制作阶段定义与验证。

### 2.2 木瓦候选

**`alternates/hero-a-shingle.jpg` — 较朴素、紧凑的候选**

- 优点：单一主屋顶、较少开口、建筑体量更直接，较符合紧凑农户住宅方向。
- 注意：立面较简单，石基较高且规整，仍需检查是否呈现为过度坚固/富裕；当前是概念图，不足以推断真实尺寸或结构工程细节。
- 建议用途：进入标准普通农户候选比较。

**`alternates/hero-d-shingle.jpg` — 当前较强的标准住宅候选**

- 优点：单一主山墙体量、开窗克制、入口清晰，装饰少；在视觉等级上比首轮 Hero 更容易读作普通农户住宅。
- 注意：画面正面感较强，侧面结构信息有限；屋顶与石基表现仍较精致，后续可在模型中控制施工质量与细节密度。
- 建议用途：进入标准普通农户候选比较；本记录不替用户作最终选择。

### 2.3 茅草候选

**`alternates/hero-c-thatch.jpg` — 屋顶材料方向成立，财富等级需谨慎**

- 优点：茅草屋顶表达清楚，材料视觉辨识度高，适合形成地域材料差异。
- 问题：厚重屋顶、较大的建筑体量与石砌墙面组合后，整体不必然比木瓦住宅更贫穷；不能简单把“茅草”映射为低财富等级。
- 建议用途：作为特定地域/材料体系的候选，不应单凭屋顶材料确定阶层。

### 2.4 视图表

**`views.jpg` — 不通过建模参考检查**

- 四格均为斜透视/近似 3/4 视角，不是前、侧、后正交立面。
- 同一房屋在各格中的屋顶、山墙、开口与几何关系存在变化。
- 无法可靠用于尺寸推断、拓扑建立或模型结构核对。

**`alternates/views-b.jpg` — 仍不通过建模参考检查**

- 虽然部分格子更接近正面视图，但四格仍非严格统一的正交视图。
- 屋顶、烟囱、老虎窗、窗户位置及外墙结构在不同格之间仍不一致。
- 生成结果存在明显的建筑结构/视角漂移，不能作为同一模型的可靠四视图。

结论：不要继续仅靠增加纯文本约束要求该工具生成严格一致的多视图。后续应使用支持图像参考/图生图的工具，或先在 Blender 等 3D 工具建立 blockout，再从同一模型输出正交视图。

## 3. 文件格式修复（已在本分支完成）

检查六张图的文件签名，均以 JPEG 文件头 `FF D8 FF` 开始；但仓库路径全部以 `.png` 结尾。因此扩展名与实际编码不一致。本分支已将六个文件原字节原样改名为 .jpg；没有重新编码、裁切或覆盖图像像素。

受影响文件：
- `hero.jpg`
- `views.jpg`
- `alternates/hero-a-shingle.jpg`
- `alternates/hero-c-thatch.jpg`
- `alternates/hero-d-shingle.jpg`
- `alternates/views-b.jpg`

修复动作：
1. 六个文件的 Git blob 内容均从原路径读取并原样写入新 .jpg 路径；旧 .png 路径从本分支删除。
2. 仅更正扩展名，图像二进制内容不变；旧路径在 Git 历史中保留，可追溯。
3. 提示词生成记录已同步更正为实际 JPEG 编码。
4. 本次不代表资产元数据 SHA-256 / size 登记完成；仍需从工作树最终文件计算并核验。

“AI生成”平台水印为用户确认的生成平台强制水印，用户已说明当前账号无法去除。本轮按来源事实保留记录，不把去水印作为本轮阻断条件，也不得通过裁切/修图伪装为无水印原稿。

## 4. 用户视觉决策（已记录）

**用户选择：A — `hero.jpg` 作为标准普通农户住宅的首版视觉基准。**

决策含义：
- `hero.jpg` 是当前标准普通农户住宅的外观方向基准，不再仅作为上限参考。
- `hero-d-shingle.jpg` 与 `hero-a-shingle.jpg` 保留为备选概念，不覆盖用户选择。
- `hero-c-thatch.jpg` 仍作为地域材料变体候选，不与财富等级绑定。
- `hero-c-thatch.jpg`：地域材料变体候选，不直接对应贫农等级。
- 两张 Views：均不作为建模依据。

**唯一需要用户裁决的视觉问题：标准普通农户住宅是否应比首轮 `hero.jpg` 更朴素？**

若答案为是，建议将 `hero-d-shingle` 作为首选、`hero-a-shingle` 作为备选，首轮 `hero.jpg` 保留为普通农户上限参考。若答案为否，则需明确首轮 Hero 是否可直接代表标准普通农户。茅草屋顶应作为地域材料选项独立讨论，不与财富等级绑定。

在用户确认前，不修改 Art Bible 或已确认视觉决策，不把以上建议升级为 `CONFIRMED`。

## 5. 生命周期与门禁状态

| 项目 | 当前状态 |
|---|---|
| 候选原图 | 已提交到 source 目录 |
| 六张图视觉预审 | 已完成 |
| Hero 方向 | 用户已选择 `hero.jpg` 作为标准普通农户住宅视觉基准 |
| Views 建模参考 | 不通过 |
| MIME/扩展名一致性 | 已修正路径后缀为 .jpg；待 CI/本地签名复核 |
| 文件 SHA-256 / size 登记 | 未完成 |
| `manifests/assets.yaml` | 保持空清单 |
| 真人视觉审核 | 未签署 |
| 真人技术审核 | 未签署 |
| 真人最终批准 | 未进行 |
| Godot 导入验证 | 未开始 |

## 6. 后续执行顺序

1. 用户已选择 `hero.jpg` 作为标准普通农户住宅视觉基准。
2. 六张候选图的 JPEG 格式、SHA-256、字节数与像素尺寸已记录。
3. 建立以 `hero.jpg` 为外观目标的 3D blockout 任务；当前 Views 不作为建模依据。
4. 3D 模型完成后进行结构、尺度、LOD、性能和 Godot 导入验证。
5. 完成独立视觉审核、技术审核和真人最终批准后，才允许发布与进入正式游戏资产流程。

---

本记录仅用于候选比较与后续任务追踪，不构成资产批准、发布或 Godot 集成声明。


## 4. 文件级完整性元数据（远端仓库字节复核）

以下数据直接从本评审分支的六个 JPEG 文件字节计算；SHA-256 为文件内容哈希，不是 Git blob SHA。六个文件均通过 JPEG SOI 签名（FF D8 FF）及 JPEG SOF 尺寸段解析。

| 文件 | 尺寸（像素） | 字节数 | SHA-256 |
|---|---:|---:|---|
| `assets/source/MON-HUM-BLD-VIL-0001/hero.jpg` | 1568 × 1056 | 282330 | `23310d3060c05e6b7e9cc0125122447f67ef871b554004b4960c0962fb465f48` |
| `assets/source/MON-HUM-BLD-VIL-0001/views.jpg` | 1280 × 1280 | 217372 | `46070a0f94be264b9b115ab1acd8bfa66543070ffa46b30ddc864216dc711d11` |
| `assets/source/MON-HUM-BLD-VIL-0001/alternates/hero-a-shingle.jpg` | 1568 × 1056 | 282600 | `6b272fd664f0e9514030bb8835af031720b213a0f8717d2892927cae6747d8ad` |
| `assets/source/MON-HUM-BLD-VIL-0001/alternates/hero-c-thatch.jpg` | 1568 × 1056 | 299046 | `ee8335d34386ceedb94a9781ff59b76a4c50f7aa9dea0997a89b15cb4a71beb3` |
| `assets/source/MON-HUM-BLD-VIL-0001/alternates/hero-d-shingle.jpg` | 1568 × 1056 | 287108 | `dc337c57b4ffceab0fffdea115f6c9e8146e09f54ccea4ee2e3c262d3743b725` |
| `assets/source/MON-HUM-BLD-VIL-0001/alternates/views-b.jpg` | 1280 × 1280 | 215498 | `6e9b26734e03f623dbca397adbfa2a79d5200d333fbc9074bd60395206b0aacc` |

复核范围是 GitHub 评审分支的远端文件字节；尚未验证用户电脑上的本地工作树是否已同步到同一提交。文件哈希和尺寸已可用于后续候选记录，但本次不创建批准记录，也不改变 `manifests/assets.yaml` 的空状态。

