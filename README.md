# MONSTER Art

MONSTER 的 AI 美术生产与资产管理仓库。这里维护视觉规范（Art Bible）、生成提示词、源稿、正式游戏资产、资产清单与发布记录。

## 仓库职责

- **视觉规范**：定义 MONSTER 的整体美术方向、种族与环境视觉规则、镜头和性能边界。
- **生成规范**：维护可复用、可版本化的提示词与生成工作流。
- **资产管理**：区分 AI 原始生成稿、处理中间稿和审核通过的正式资产。
- **交付管理**：通过清单与发布记录，将可用资产交付给 `monster` 游戏仓库。

游戏模拟逻辑由 `shadow-empire-sim` 负责；本仓库不承载模拟引擎代码。

## 文档入口

- [MONSTER Art Bible v0.1](docs/art-direction/art-bible-v0.1.md)：当前视觉规范基线。
- [视觉决策记录](docs/decisions/visual-decisions.md)：记录用户已确认的视觉方向与尚未定案的事项。
- [美术专题章节目录](docs/art-direction/chapters/README.md)：维护按主题拆分的详细视觉规范。
- [世界地图基础美术资产生产规范 V1.0](docs/art-direction/world-map-asset-production-v1.0.md)：地图资产分类、顶视构图、拼接、AI 生成、Meowa 试用与 Godot 试点验收（PROPOSED）。
- [World Map Art Pilot V1 生产 Brief](docs/art-direction/pilots/world-map-art-pilot-v1-brief.md)：首轮地表、森林、山地、河流四类素材的合成测试范围与验收标准（PROPOSED）。
- [World Map Art Pilot V1 Prompt Pack](docs/art-direction/pilots/world-map-art-pilot-v1-prompt-pack.md)：四类素材的工具中立可执行提示词草案与生成记录要求（PROPOSED）。
- [美术资产生产规范目录](docs/art-direction/asset-production/README.md)：建筑模块套件与地图资产生产规范入口。
- [5.39 人类城市工业与手工业街区](docs/art-direction/chapters/5.39-human-city-industrial-and-craft-districts.md)：生产街区的类型、空间布局、规模层级与三级观察表现。
- [Prompt 系统入口](prompts/README.md)：提示词分层、组合、状态和版本规则。
- [全局风格核心提示词](prompts/global/monster-style-core-v1.md)：工具中立的全局风格约束。
- [提示词清单](manifests/prompts.yaml)：当前注册的提示词 ID 与版本。
- [资产元数据规范 v1](docs/asset-management/asset-metadata-v1.md)：资产 ID、生命周期、来源追溯、多文件资产包与游戏交付规则。
- [资产元数据 JSON Schema](schemas/asset.schema.json)：机器可校验的资产元数据结构。
- [资产注册清单](manifests/assets.yaml)：生产资产注册入口（当前为空，等待真实资产登记）。
- [审核、版本与发布流程 v1](docs/asset-management/review-version-release-v1.md)：视觉/技术双审核、人类批准、版本冻结和游戏交付门禁。
- [Release JSON Schema](schemas/release.schema.json)：机器可校验的发布清单结构。
- [Release 注册清单](manifests/releases.yaml)：正式发布记录入口（当前为空）。
- [Godot 接入规范 v1](docs/asset-management/godot-integration-v1.md)：美术资产到 Godot 的目录、格式、导入、场景装配与跨仓库交付契约。
- [P6 自动化校验基线 v1](docs/asset-management/p6-automation-v1.md)：CI 自动检查范围、门禁和 Godot headless 验证前置条件。
- [P6 Release 打包规范 v1](docs/asset-management/p6-release-packaging-v1.md)：仅从已发布 Release 生成可复现交付 ZIP。
- [自动化校验脚本](scripts/validate_art_pipeline.py)：本地验证清单、Prompt 引用、审批记录和文件哈希。
- [Release 打包脚本](scripts/package_art_release.py)：验证人类审批与文件哈希后生成发布包。
- [GitHub Actions 校验工作流](.github/workflows/art-validation.yml)：在相关 Pull Request 和 main 更新时运行单元测试与静态检查。
- [AGENTS.md](AGENTS.md)：本仓库 AI Agent 与协作者必须遵守的使用、修改、审核和提交规则。

## 规范状态约定

文档中的内容明确区分：

- **已确认**：用户明确认可的方向，后续资产生产必须遵守。
- **推荐基线**：为推进生产提出的专业建议；在用户确认前不应伪装成既定世界观事实。
- **待验证**：需要通过生成样图、Godot 场景或性能测试验证的技术方案。

## 当前阶段

- [x] P0：仓库初始化
- [x] P1：Art Bible 初始基线
- [x] P2：Prompt 系统基础框架
- [x] P3：资产元数据与清单
- [x] P4：审核、版本与发布流程
- [x] P5：Godot 接入（规范与交付契约）
- [x] P6 第一阶段：清单、引用、审批门禁与文件完整性 CI 校验（已实现，持续验证）
- [x] P6 第二阶段：已发布 Release 打包器与自动化测试（已合并，GitHub Actions PASS）
- [ ] P6 后续：真实资产试点与 Godot headless 导入验证

## 本地校验

需要 Python 3.12+，执行：

```bash
python -m pip install -r requirements-art.txt
python -m unittest discover -s tests -v
python scripts/validate_art_pipeline.py
```

打包一个已发布 Release：

```bash
python scripts/package_art_release.py --release-id MON-ART-YYYYMMDD-NNN
```

## 基本原则

1. 先遵守 Art Bible，再编写单项资产提示词。
2. 全局风格、类别规则、专题设计和单项提示词分层维护，避免每条提示词各自发明风格。
3. AI 生成结果默认属于源稿；通过审核后才成为正式游戏资产。
4. 不把生成模型、供应商或某个在线服务写死为唯一生产工具。
5. 视觉质量必须与游戏运行性能共同验收。
6. 提示词不得将 PROPOSED 或 OPEN 的设计内容擅自升级为 CONFIRMED。
