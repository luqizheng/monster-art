# G0 整屋 Hero House 任务单 V0.1（草案）

**状态：** DRAFT / PROPOSED。本任务单是 [建筑生产粒度决策草案 V0.1](building-production-granularity-v0.1.md) 的门禁 G0 执行输入，不新增视觉决策，不代表任何候选已通过审核。
**日期：** 2026-12-21
**对应提示词：** [`MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO@0.1.0`](../../../prompts/buildings/oblique-village-house-hero-v0.1.md)（DRAFT）

---

## 1. 目的

在批量生产整屋变体或任何墙/角/窗/屋顶模块之前，先用**一栋最终画质的 40° 整屋**（2026-12-21 用户确认口径；原 31°）冻结风格、透视、锚点、阴影与手绘材质语言。

G0 不通过，不进入 G1 变体扩产，也不启动 G3 模块化垂直切片。

## 2. 任务字段（对应 AI 生成规则 §5）

| 字段 | 本任务取值 |
|---|---|
| `task_type` | `sprite`（整屋预制件候选；不是最终透明精灵） |
| `design_refs` | `AGENTS.md` §3.1；`docs/decisions/visual-decisions.md` VIS-006/007/009/019；人类建筑与村庄章节；`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/reference/demo/demo-handpainted-river-village.png`（氛围/比例参考） |
| `prompt_refs` | `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO@0.1.0`（DRAFT）；负向约束 `MONSTER-NEGATIVE-BASE@1.0.0`；全局风格 `MONSTER-GLOBAL-STYLE@1.0.0` |
| `view` | 约偏离垂直 40° 的 3/4 鸟瞰近正交（2026-12-21 用户确认；原 31°）；屏幕上方为北；同时读出屋顶、南立面/墙体、石基与落地接触点 |
| `scale_ref` | p2z10 布局住宅宽约 31–39、深约 28–34（世界像素，harness 口径）；与门、窗、人体相对参照一致 |
| `pivot_contact` | 落地 footprint 中心或最小接触点；同套件统一；候选阶段先记录实际像素边界，最终锚点在 G1 前冻结 |
| `light_shadow` | 统一软日光；仅允许墙基下的轻接触影；最终投影/软阴影作为独立层或引擎程序化，不烘焙进整屋底图 |
| `output_spec` | 1024×1024 首轮候选；中性纯灰底，四周留白，单栋居中；无场景、无道路、无院落 |
| `interface` | 暂无模块接口；G0 只冻结整屋规格，不拆墙/窗/屋顶件 |
| `variation_policy` | 首轮 4 个候选变体：灰泥+陶瓦、石构+木瓦、木构+茅草、灰泥+陶瓦+单坡披屋；不批量扩变体 |
| `forbidden` | 多栋房屋/村庄全景/道路/院落/农田/河流、90° 屋顶平面符号、45° 等距、文字徽记/水印、现代物、低模/像素/3D 塑料感、AI 自动 `approved` |
| `generation_record` | 生成后写入 `assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/outputs/` 与验证目录；模型/参数/seed/时间/服务器 prompt id/SHA-256 必须来自真实记录，未知留空 |

## 3. 首轮候选与建议参数

见提示词 §4、§6。四张 1024×1024 候选建议使用 SDXL Base `sd_xl_base_1.0.safetensors`、steps 30、CFG 6.0、`dpmpp_2m/karras`；是否叠加 demo 参考或 Tile ControlNet 在首次提交前另行记录，不预填未实际使用的参数。

## 4. G0 验收清单

逐张记录 PASS / FAIL / 条件通过项，并附证据：

- [ ] **单体性**：画面只有一栋房屋；无邻屋、道路、院落、农田、河流或完整场景。
- [ ] **40° 视角（2026-12-21 修订；原 31°）**：同时可见屋顶坡面、朝南立面/墙体、石基与落地接触点；不是 90° 屋顶贴片，不是 45° 等距，不是平视透视。
- [ ] **构造合理性**：屋顶/山墙/檐口/墙体/石基/门窗连接可信；无悬浮墙、重复门、融化的瓦片。
- [ ] **手绘完成度**：对照 demo 同尺度裁剪，材质、色彩、明暗和轮廓达到“可进入整屋变体”的水准，而不是程序化块面感。
- [ ] **背景可分离性**：纯灰底、边缘清晰、无大面积地面纹理或重度烘焙阴影，便于后续去底。
- [ ] **尺度与锚点**：在 p2z10 布局尺度下比例可信；记录像素边界并提出锚点。
- [ ] **记录完整**：seed、参数、workflow、SHA-256、来源与状态齐全；状态保持 `CANDIDATE`。

## 5. 产物与归档

- 原始输出：`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/outputs/`
- 工作流：同目录 `workflows/`
- 验证目录：`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/validation/buildings-p2z19-g0-hero/`
  - 四张候选、demo 同尺度对照、4x 局部、逐张验收表、生成记录、SHA manifest、README。
- 不修改 `manifests/assets.yaml`，不创建 Release，不推进 `approved`，不修改主游戏仓库。

## 6. 判定与后续

| G0 结果 | 后续动作 |
|---|---|
| 通过 | 选 1 个主变体冻结整屋规格，进入 G1：整屋小批量（6–10 变体），再决定附属件组件化 |
| 部分通过 | 记录失败项，按提示词版本规则修订（minor/major）并重跑；不扩产 |
| 失败 | 回到 G0 方案层复盘：换参考方式（高分辨率手绘/重绘修图）或转真人美术整屋套件；不启动 P0 批产 |