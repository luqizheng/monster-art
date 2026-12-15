# MAP-PILOT-05 — 地图模块化素材首批候选（自然单体 + 农田地块）

状态：**候选稿（CANDIDATE），未经过任何真人视觉/技术审核，禁止进入正式资产或游戏交付。** 本轮 8 张原始候选全部为源稿，等待人工评审与方向修正。

接续 MAP-PILOT-03/04 草地贴图线：那一轮解决的是连续草地地表；本轮按 demo 地图的图层拆解，尝试第一批**可复用基础素材**——孤树、岩石堆（单体精灵）与麦田、青绿作物田（地块贴图）。

## 与已确认决策的对齐

- **VIS-017**：世界地图为纯 2D 正上方 Top-down 正交俯视，禁止斜视/等距/2.5D。本轮全部工作流按正俯视约束书写。
- **5.30 / 5.31**：岩石、树木只做通用温带外观；树种、石种、地域植被目录仍属 OPEN，提示词未发明物种名称。
- 本轮不注册 `manifests/assets.yaml`，不生成 Release，不做 Godot 导入验证。

## 生成环境（可复现）

- ComfyUI 0.42.1 @ 10.1.1.200:8188，RTX 5070 12GB，`sd_xl_base_1.0.safetensors`（服务唯一可用底模；无已安装 LoRA）
- 1024×1024 / batch 1 / steps 28 / cfg 6.5 / dpmpp_2m / karras / denoise 1.0；未使用 ControlNet
- 提示词：`MONSTER-TOP-DOWN-NATURE-SPRITE@1.0.0`、`MONSTER-CROP-FIELD-PLOT-TEXTURE@1.0.0`（DRAFT）
- 工作流：[workflows/](workflows/)（`wf-<变体>-<seed>.json`，含逐字提示词与 seed）
- 提交/下载脚本：[harness/build_workflows.py](harness/build_workflows.py)、[harness/submit_candidates.py](harness/submit_candidates.py)
- 完整哈希与服务 prompt_id：[outputs/generation-records.json](outputs/generation-records.json)

## 候选清单与目检结论（首轮，未评审）

| 文件 | Seed | 变体 | 字节 / SHA-256 前缀 | 目检结论（AI 初筛，非真人审核） |
|---|---|---|---|---|
| [nature-tree-a-20261241](outputs/nature-tree-a-20261241-1024.png) | 20261241 | TREE-A | 1,660,022 / `da69b264…3039a6` | **视图不通过**：近俯视但偏 3/4，树干与根系外露过多；树冠内有透白孔洞，去底会碎。手绘语言可用。 |
| [nature-tree-a-20261242](outputs/nature-tree-a-20261242-1024.png) | 20261242 | TREE-A | 1,586,557 / `3aa26ada…15` | **视图不通过**：正面 3/4 英雄树视角，带草地基线与白色圆形底衬，非俯视精灵。 |
| [nature-rock-a-20261243](outputs/nature-rock-a-20261243-1024.png) | 20261243 | ROCK-A | 1,581,381 / `1563d30e…36f` | **不成组**：满屏散石 + 深绿缝隙，读作岩石散点/铺装纹理，不是单一紧凑石堆；底色非统一灰。 |
| [nature-rock-a-20261244](outputs/nature-rock-a-20261244-1024.png) | 20261244 | ROCK-A | 1,853,578 / `89107861…709` | **不成组**：石块密铺成石墙/铺路纹理，黑色缝隙满布；不符合单体精灵简报。 |
| [field-wheat-a-20261245](outputs/field-wheat-a-20261245-1024.png) | 20261245 | WHEAT-A | 1,783,964 / `370cdb0b…2d` | **部分方向成立**：俯视垄行走向正确；但色调偏统一橙棕、偏写实秸秆质感，画面中部混入小捆/篮状杂物，缺手绘金黄—浅绿变化。 |
| [field-wheat-a-20261246](outputs/field-wheat-a-20261246-1024.png) | 20261246 | WHEAT-A | 1,677,350 / `d44481c6…ec` | **不通过**：两组垄向交汇，质感接近木板条，色彩单调；无麦田手绘层次。 |
| [field-green-a-20261247](outputs/field-green-a-20261247-1024.png) | 20261247 | GREEN-CROP-A | 1,786,276 / `7eb27952…b9e3` | **退化为场景**：带田块边界、篱笆线与分区网格的航拍农田地图，不是单一作物表面贴图。 |
| [field-green-a-20261248](outputs/field-green-a-20261248-1024.png) | 20261248 | GREEN-CROP-A | 1,584,808 / `4e7d42fc…879b487a` | **退化为场景**：路网/田块网格铺满，四周带暗角边框；不符合 ground texture only 简报。 |

## 本轮观察到的先验问题（与草地试点结论一致并新增）

1. **SDXL Base 的"树"先验是英雄式整树插画**：两轮都把视角拉成 3/4 正面、暴露树干根系；纯俯视树冠精灵需要更强的视角压制或参考图约束。
2. **"rock cluster" 先验退化成满屏铺装**：模型倾向把石块铺满画面，而不是在空背景上放一组紧凑石堆。
3. **"wheat field" 偏写实秸秆/木板质感**：手绘地图语言与金黄—浅绿层次未建立；还会随机混入农具/草捆杂物。
4. **"green crop" 先验拉回农田地图场景**：与草地试点 G 轮现象同源——绿色 + 农田语汇耦合出田块边界、路网和分区，需要材质样本语汇与边界/路网负向继续压制。
5. 裸 SDXL Base 无 LoRA/插画底模，整体手绘地图风格弱于 demo 参考图；这一限制在本轮候选中再次出现。

## 未完成与 OPEN

- 未做去底抠图、透明 PNG、轴心与尺度统一；未出 LOD；未做 Godot 场景观感验证。
- 未做地块贴图的边缘退化与平铺去重；麦田/青绿作物的季节与生长阶段变体待设计确认。
- 树木、岩石的具体品类与地域外观目录仍属 OPEN，未在本轮提示词中补写。
- 是否加装手绘/游戏地图风底模或 LoRA、是否引入 ControlNet 参考布局，属于待确认的工具与选型决策，不在本轮自动执行。

## 下一步建议（PROPOSED，需人工/美术方向确认）

1. 评审本轮 8 张：确认是否有可保留的局部方向（如 20261245 的垄行走向），其余 reject 归档。
2. 提示词修正轮：强化正俯视与空背景语汇、剔除第二主体与场景边界；按 `MONSTER-*-SPRITE/TEXTURE` 版本规则升 minor 并记录逐轮 seed 对照。
3. 单体精灵路线评估：纯色背景生成 → 抠图去底 pass → 透明 PNG 入库前检查；必要时再评估参考图/ControlNet 约束。
4. 地块贴图路线评估：沿用草地 G 轮"材质样本"语汇压制田块网格与路网，再做边缘过渡。

## 审核路径

按 `docs/asset-management/review-version-release-v1.md`：候选稿 → 真人视觉评审 → 技术检查 → 决定是否修正提示词或进入后续加工。本 README 与 `generation-records.json` 不构成资产登记或批准。
