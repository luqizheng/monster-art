# AGENTS.md — monster-art 仓库协作规则

本文件是 `luqizheng/monster-art` 仓库中所有 AI Agent、自动化代理和协作者的基础工作约定。进入仓库后必须先阅读本文件，再按任务阅读相关规范。若子目录未来增加更具体的 `AGENTS.md`，同时遵守；冲突时采用更具体规则，但不得违反本文件的权限和资产安全底线。

## 1. 仓库定位

本仓库是 MONSTER 的美术设计与资产权威仓库，负责：
- Art Bible、视觉决策、专题章节和视觉规范。
- AI 生成提示词、模板、生成记录。
- 资产元数据、审核记录、正式资产源文件。
- Release manifest 和向游戏仓库交付的正式资产包。

本仓库不是：
- 游戏源代码仓库，不维护 Godot 游戏逻辑或模拟引擎。
- `monster` 的 Godot 场景/脚本仓库。
- `shadow-empire-sim` 的模拟引擎仓库。
- 未经审核的 AI 输出倾倒区。

## 2. 开始任务前必须读取

按任务类型至少阅读：
- 所有任务：本文件、`README.md`。
- 视觉/设计任务：`docs/art-direction/art-bible-v0.1.md`、`docs/decisions/visual-decisions.md` 和相关专题章节。
- Prompt 任务：`prompts/README.md`、`manifests/prompts.yaml`、相关全局/类别/模板提示词。
- 资产登记/审核任务：`docs/asset-management/asset-metadata-v1.md`、`docs/asset-management/review-version-release-v1.md`、`schemas/asset.schema.json`、`manifests/assets.yaml`。
- Godot 交付任务：`docs/asset-management/godot-integration-v1.md`、`schemas/release.schema.json`、`manifests/releases.yaml`；并核对目标游戏仓库当前的 `project.godot` 和引擎版本文档。

不得只依赖聊天摘要、旧会话记忆或过期工作副本。开始写入前检查远端目标分支的最新内容，避免覆盖其他 Session 的提交。

## 3. 事实状态与决策纪律

所有设计内容必须明确区分：
- `CONFIRMED`：用户明确确认。
- `PROPOSED`：专业建议，尚未获得确认。
- `OPEN`：尚未决定。
- `VALIDATED`：已经通过指定验证；必须附验证环境和证据。

不得把 `PROPOSED` 或 `OPEN` 内容写成既定世界观事实。技术可行不代表视觉设计已获批准；AI 输出、模型自评和自动检查都不等于用户确认或真人审核。

遇到冲突时：
1. 用户最新明确决定优先。
2. 已确认决策记录优先于一般建议。
3. Art Bible 与专题章节按其状态共同约束资产。
4. 技术规范不得擅自改变世界观或视觉事实。
5. 无法判断时记录冲突并暂停相关发布，不得自行编造裁决。

### 3.1 MONSTER 世界地图视角口径（2026-12-19 用户明确；2026-12-21 修订房屋倾角）

- 地形、道路、农田、水系、mask、碰撞、选址和模拟 footprint 仍按 2D 正俯视数据组织；不得把地图模拟层改成 3D 场景或等距网格。
- **建筑（房屋）**的画面表现采用约 **40° 偏离垂直 3/4 鸟瞰**口径（等效视线相对水平约 50°，近似正交；屏幕上方为北），2026-12-21 用户明确确认（p2z23 31°/40°/47° 倾角对照后选定 40° 折中；见 `MAP-PILOT-05/validation/buildings-p2z24-hero-tilt40/`）。房屋需要能读出屋顶、朝南立面/墙体、落地接触点和统一光照阴影，不能继续把无立面的 90° 屋顶贴片当作最终房屋方向；程序化底模使用 `ground_y = cos(40°) ≈ 0.766`、`height_y = sin(40°) ≈ 0.643`。
- **树木/植被等精灵**目前仍为既有 31° 口径候选（P2 批次）；是否随建筑统一改为 40° 为 `OPEN`，未获用户确认前不得擅自重出，也不得把 31° 树与 40° 房屋混用宣称为正式统一口径。
- 布局 JSON 中的平面旋转只控制建筑 footprint/朝向，不替代 40° 立面、体量、接触锚点和阴影表现。
- **建筑阴影口径（2026-12-21 用户明确选择“引擎程序绘制阴影”）**：Hero House 最终精灵不得把地面接触阴影烘焙进贴图；阴影由引擎按 footprint、朝向与统一光向程序绘制（p2z29 起，`harness/godot-harness-p2z29-hero-engine-shadow/hero_shadow.gdshader` 为 CANDIDATE 参数）。p2z27 带烘焙阴影的抠图（p2z28）仅保留为历史探针；p2z29a 去影精灵为当前候选基线。
- **全图阴影统一口径（2026-12-22 用户明确“阴影应该都是 godot 程序去做的，这样可以模拟太阳方向等等”）**：世界地图所有精灵类别（乔木、林团、灌木、岩石、芦苇、房屋）的地面阴影一律由 Godot 在运行时程序绘制，并共用同一组太阳参数（地面方位角 + 高度角，决定方向与影长）；不得把阴影烘焙进精灵贴图，也不得以离线预投影阴影贴图作为最终管线。既有 p2v/p2w/p2x 的 `shadow-crown-*` 剪影与 p2u 的 `shadow-blob-taper.png` 暗斑仅为历史探针；`MAP-PILOT-05/harness/godot-harness-p2z30-sun-shadow/`（`sprite_sun_shadow.gdshader` + `hero_sun_shadow.gdshader`）为现行统一太阳阴影基础探针；`godot-harness-p2z31-sun-shadow-water-overlap/` 以离屏 coverage 缓冲 + 软上限 + water_mask 裁影补齐水面裁影与多影重叠衰减；`godot-harness-p2z32-village-scale/` 在 1024×576 1× 村庄尺度（10 栋 k=0.03022 Hero House + 12 个 M4 精灵）验证同一管线读感、方向伸缩与水面裁影；`godot-harness-p2z33-shadow-perf/` 压测显示统一离屏管线与 naive 逐层乘色耗时基本持平（760 casters ≈18.5 ms / 54 FPS，瓶颈为阴影片元面积而非离屏合成）；`godot-harness-p2z34-shadow-bbox/` 把每个 caster 阴影矩形裁剪为投影包围盒（`_bbox` shader + `quad_origin`），760 casters 19.34→0.76 ms（25×，FPS 52→1309），与整屏版差异像素 0.03%–0.09%、肉眼不可辨；`godot-harness-p2z35-dynamic-shadow/` 合并为运行时模块 `shadow_sun_pipeline.gd`（按当前太阳/缩放精确推导每 caster 保守包围盒 + `UPDATE_ONCE` 按需离屏重绘），村庄 1× 与 dense-600 在三档太阳（az27/elev54、az65/elev72、az14/elev44）下与整屏版最大通道差仅 ±1 LSB（5–26 px）、运行时切太阳截图与新建场景逐位一致；dense-600（610 casters）每帧重绘 0.72 ms、按需更新静态 0.50 ms（p95≈2.0–2.5 ms 系统抖动），切太阳 set_sun CPU 2.63 ms + 重绘一帧 4.79 ms；`godot-harness-p2z36-camera-incremental/` 将管线升级为 v3（世界坐标相机 + 视口裁剪 + 单 caster 增量更新 + flip_x），world mapfit-760（4096×2304 世界 1×）整屏 18.50 ms→dyn+按需 0.48 ms（可见 91/760，面积 0.517 Mpx），60 帧连续平移相机 1.11 ms/帧（set_camera CPU 0.68 ms），单精灵移动/缩放/翻转 4–12 µs 且增量结果与重建逐位一致（0 px）、与整屏参考差 3–7 px（±1 LSB）；`godot-harness-p2z37-m8-backfill/` 用现存真实 M8 布局 1007 植被 + 12 房屋（1019 casters，4096×2304）做 1× 全图回灌并扩展世界空间水面 mask（`camera_offset/water_world_origin/water_world_size`），村庄 24.10→0.47 ms、river-bank 0.58 ms（122 可见）、60 帧平移 1.27 ms/帧、1019 casters 切太阳 CPU 2.63 ms，full vs dyn ≤0.055%（最大通道差 5），水面裁影开/关 5566 px 对齐；地形为 M7 合成+mask 代理底图（非 M8 原始 stitch 输出）；`godot-harness-p2z38-zoom-world/` 给管线加 v5 zoom（每世界像素对应屏幕像素）：dyn 模式 `shadow_world` 按 zoom 缩放平移、世界视口裁剪 `view/zoom`、composite `rect_size=view/zoom` 保持世界水面 mask 对齐，full 参考模式把根节点/尺度/px_per_unit 投到屏幕；真实 M8 1019 casters 在 0.25× 全图总览（整张 4096×2304 铺满 1024×576）、0.5× 村庄/河岸、1.0× 回归下静态按需渲染 0.47–0.50 ms（full ≈24 ms），0.5× 平移 1.89 ms/帧（set_camera CPU 0.99 ms），0.25× 全图切太阳 CPU 4.34 ms + 一帧 7.92 ms，full vs dyn 差异 ≤0.018%（最大通道差 4），水面裁影在 0.25×/0.5× 均对齐；`godot-harness-p2z39-grid-lifecycle/` 将管线升级为 v6：512 世界像素空间网格（`set_camera`/视口查询只遍历相交网格单元）、延迟太阳 uniform（`set_sun` 仍 O(N) 重算全部包围盒并同步网格，仅对可见候选写 shader uniform，其余进入视口时补写）、运行时 `add_sprite/add_house/remove_caster` 动态增删（槽位复用、重复删除返回 false）及可见集 vs 暴力求交校验 API；真实 M8 1019 casters 在 0.25×/0.5×/1.0× 下与 p2z38 v5 dyn 输出逐位一致（0 px），z0.5 村庄 489 候选/20 单元、z1.0 204 候选/6 单元，静态 0.47–0.53 ms，平移 1.98 ms/帧（set_camera CPU 0.95 ms），切太阳 CPU 3.66 ms，全部阶段网格 mismatch=0；动态测试（+30 精灵 +2 房屋 → 移动 8 精灵 +1 房屋 → 删除 18 caster）add 0.042 ms/次、move 0.015 ms、remove 0.006 ms，最终增量帧与全新重建 dyn 0 px、与 full 参考 51 px（最大 3）；4×4 平铺 M8 的 16,304 casters 世界（16384×9216，623 网格单元，构建 647 ms）静态 0.89–1.08 ms（z1.0/z0.5/z0.25），z0.5 平移 4.14 ms/帧（set_camera CPU 1.40 ms，候选约 393），切太阳 CPU 36.25 ms + 一帧 39.59 ms，mismatch=0；`runtime/sun_shadow/` 将 p2z39 v6 打包为自包含运行时模块（`sun_shadow_world.gd`、`sprite_shadow_meta.json` 10 类 L3 精灵 CANDIDATE 参数[含 3 类 proxy_candidate]、5 个 shader、接入契约 README），固定安装位置 `res://sun_shadow/`；p2z40 harness 仅经 `preload("res://sun_shadow/sun_shadow_world.gd")` 与 JSON 元数据回灌真实 M8（1007/1007 节点覆盖、12 房屋），输出与 p2z39 dyn 逐像素 0 px（village 0.5× 午后/傍晚、overview 0.25×、river 0.5×），静态 0.53 ms/324 可见，动态 add/remove 冒烟（1021→1019，重复删除 false，移回初始帧 0 px），网格 mismatch 全 0；运行时包与 p2z34–p2z39 均为 CANDIDATE，待接游戏世界渲染层实装与真实 M8 地形回灌。
- MAP-PILOT-05 的 p2z9/p2z10 程序化屋顶房屋仅为布局与材质探针（CANDIDATE/PROPOSED），p2z11–p2z22 的 31° 程序化房屋为历史探针；后续建筑生成、绘制和审核按本条 40° 执行。
- 若 Art Bible、VIS-017 或专题文档中“纯 2D/禁止斜视”被笼统解释为所有立体精灵也必须是 90° 屋顶平面，以用户最新明确决策及 VIS-019 的分层口径为准，并同步修订相关文档。

## 4. 资产身份、状态与版本

- 每项逻辑资产使用稳定唯一 ID，遵循 `docs/asset-management/asset-metadata-v1.md`。
- ID 不包含路径、日期、工具名、Prompt 版本或状态；ID 不回收、不复用。
- 资产文件变化必须更新 SHA-256 和元数据；不得以相同路径推断文件未变。
- AI 生成输出默认是候选稿，不是正式资产。
- 只有完成要求的视觉审核、技术审核和真人最终批准，资产才能进入 `approved`。
- 已发布资产和 Release 是不可变快照；修改必须创建新版本/新 Release，禁止原位覆盖历史发布物。
- `manifests/assets.yaml` 和 `manifests/releases.yaml` 只登记真实存在的资产/发布；示例和占位数据不得混入生产列表。
- 不得虚构生成模型、版本、seed、审核人、时间、文件尺寸或哈希；未知值留空或标记待补。

## 5. AI 权限与人类门禁

AI Agent 可以：
- 研究、起草和更新文档/提示词。
- 生成候选资产并整理元数据。
- 运行 Schema、命名、路径、哈希和格式检查。
- 准备审核包、列出差异并提出建议。
- 生成待人类审核的 Release candidate。

AI Agent 不可以：
- 批准自己生成或修改的资产。
- 伪造人类审核、批准或发布身份。
- 将资产状态自动推进到 `approved`。
- 将 Release 状态自动推进到 `published`。
- 绕过 P4 的视觉/技术双审核和人类发布门禁。
- 把未发布资产复制到游戏仓库作为正式内容。

自动化可拒绝不合规操作、报告缺项，但不得代替真人签署。

## 6. Prompt 使用与修改

- 提示词必须有稳定 ID 和语义化版本，登记到 `manifests/prompts.yaml`。
- 资产记录固定引用 Prompt ID 与版本，不只引用可变文件路径。
- 组合优先级：已确认视觉决策 → Art Bible → 已确认专题章节 → 类别提示词 → 单项资产描述 → 工具适配层。
- 工具适配层只负责格式/参数适配，不得改变世界观、风格事实或设计状态。
- 修改已登记提示词时更新版本和清单；不得静默改变旧版本语义。
- 生成工具和供应商保持可替换，不得把单一供应商写成仓库唯一依赖。

## 7. 文件与目录纪律

- 遵守现有目录结构；新增文件放入语义明确的目录。
- 文档使用 UTF-8 Markdown；机器清单遵守对应 Schema。
- 路径使用相对路径和正斜杠；禁止机器本地绝对路径。
- 不提交 API Key、访问令牌、账户信息、私密提示词凭据或其他秘密。
- 不提交缓存、临时文件、编辑器备份、未筛选批量输出或无归属二进制文件。
- 大型二进制资产在提交前先核对仓库 Git LFS 策略和文件体积限制；未确认前不要擅自初始化/迁移 LFS。
- 预览图、源稿、工作文件、批准资产和导出包必须分区存放。
- 不删除历史审核、资产版本或发布记录；退役/撤回采用状态记录。

## 8. Godot 与跨仓库交付

- `monster-art` 是美术源文件和发布资产的权威来源；游戏仓库是运行时消费端。
- 本仓库不维护 `project.godot`、`.tscn`、游戏脚本或 Godot 导入缓存。
- 仅交付 P4 已发布的 Release 内容；不得从 source/working 目录直接复制正式资产。
- Godot 场景装配、节点树、碰撞体、Shader、运行时加载和导入 sidecar 归游戏仓库管理。
- `.godot/`、`.godot/imported/` 等缓存不得作为资产发布物。
- 每次交付记录 asset ID、asset version、release ID、文件哈希、目标路径、游戏 commit、引擎版本和验证结果。
- Godot 版本、格式支持和导入参数必须核对目标游戏仓库当前基线；未经实测不得标记 `VALIDATED`。

## 9. 修改与提交工作流

每项任务按以下顺序执行：
1. 明确任务范围、目标分支和预期交付。
2. 读取最新远端文件及当前 Schema/manifest；检查是否有并发更新。
3. 先更新规范/设计依据，再更新模板、Schema、清单或资产文件。
4. 校验 Markdown 链接、Schema JSON、YAML 结构、ID 唯一性、路径和哈希（适用时）。
5. 检查改动是否意外改变已确认决策或将 OPEN/PROPOSED 升级。
6. 逐个重新读取远端文件，验证实际写入结果。
7. 汇报文件、提交 SHA、验证项、未完成项和风险。

Git 规则：
- 不覆盖未知改动，不强制推送，不重写共享历史。
- 更新已有文件前必须读取最新 blob SHA；使用该 SHA 执行更新。
- 不在多个并发写入中更新同一路径。
- Commit message 使用清晰的 Conventional Commit 风格，如 `docs(art): ...`、`feat(art): ...`。
- 只有工具明确返回成功且重新读取验证后，才能声称提交/验证完成。
- 不自动创建 Release、打 Tag 或发布二进制包，除非任务明确要求并且人类发布门禁已满足。

## 10. 验证与完成报告

根据改动类型执行适用检查：
- JSON Schema 文件必须可解析为 JSON。
- 资产元数据和 Release manifest 必须符合对应 Schema。
- 资产 ID 必须唯一且符合格式。
- Prompt 引用必须能在提示词清单中解析到固定版本。
- 文件哈希必须从真实文件字节计算。
- 发布包中的资产必须均已批准，且审核哈希与发布哈希一致。
- Godot 集成必须在目标项目版本中实际导入；文档检查不能代替引擎验证。

完成报告必须区分：
- 已写入并重新读取验证。
- 已静态检查但未在目标引擎实测。
- 待人类审核/批准。
- 因缺少真实资产或环境而未执行的项目。

禁止用“全部通过”“已集成”等表述掩盖未执行的验证。

## 11. 范围控制

- 不为追求完整性提前创建没有真实用途的大量空目录或占位资产。
- 不在 P5/P6 之外擅自增加生成平台、构建系统、资产数据库或新服务。
- 发现规范不足时先提出最小修订，并保持向后兼容；破坏性变更必须明确记录。
- 以可追溯、可验证、可回滚为优先，不以文档数量或自动化复杂度为目标。

## 12. P6 自动化校验

- 本地执行：`python -m pip install -r requirements-art.txt`，然后运行 `python scripts/validate_art_pipeline.py`。
- CI 工作流：`.github/workflows/art-validation.yml`；校验范围与边界见 `docs/asset-management/p6-automation-v1.md`。
- 自动化可以验证 Schema、Prompt 引用、路径、SHA-256、字节数和已批准/已发布记录的一致性；不能创建或补写真人审核、批准和发布身份。
- 空资产/Release 清单允许通过，但报告必须提示没有真实资产覆盖；不得把空清单 CI 通过描述为资产生产链路已验证。
- Godot headless 导入只有在真实目标版本、.NET 环境、runner 和真实发布资产均就绪后才能实施；静态校验不得标记为 Godot VALIDATED。


## 13. P6 Release 打包器

- 只允许通过 `scripts/package_art_release.py` 打包已经由真人发布的 Release；draft、candidate、withdrawn 均必须拒绝。
- 打包前重新验证 Release/Asset Schema、真人 publisher、真人资产批准、视觉/技术双审核、批准版本和当前源文件 SHA-256。
- Release 文件必须与已批准资产的路径和哈希完全匹配；不允许从 source/working 候选目录绕过 Release。
- 打包器不得修改 assets/releases manifest，不得自动批准、发布、打 Tag 或创建 GitHub Release。
- ZIP 必须包含 `release-manifest.json` 和完整文件哈希清单；输出自身 SHA-256 应写入交付报告。
- 默认拒绝覆盖已有输出；需要重打包时先确认 Release 未变化并使用新的输出路径。
- 运行 `python -m unittest discover -s tests -v` 验证打包器；合成测试数据只能位于临时测试目录，不能登记到生产清单。
- ZIP 生成不代表 Godot 导入通过；仍须由 `monster` 仓库执行 P5 接收与实际引擎验证。
