# p2z19：G0 整屋 Hero House 首轮候选

状态：**CANDIDATE / G0 FAIL（0/4 通过）**。仅作为失败记录与后续路线证据，不进入 G1 变体扩产，也不启动 P0 墙/角/窗/屋顶模块批量生产。

日期：2026-12-21

## 1. 任务来源

- 门禁定义：[`docs/art-direction/asset-production/building-production-granularity-v0.1.md`](../../../../../../../docs/art-direction/asset-production/building-production-granularity-v0.1.md)
- 任务单：[`docs/art-direction/asset-production/g0-hero-house-brief-v0.1.md`](../../../../../../../docs/art-direction/asset-production/g0-hero-house-brief-v0.1.md)
- 提示词：[`MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO@0.1.0`](../../../../../../../prompts/buildings/oblique-village-house-hero-v0.1.md)（DRAFT）
- 提交脚本：[`harness/submit_hero_house_p2z19.py`](../../harness/submit_hero_house_p2z19.py)
- 拼图脚本：[`harness/p2z19_review_sheet.py`](../../harness/p2z19_review_sheet.py)

## 2. 实际生成参数

服务：`http://10.1.1.200:8188`（可访问，`CheckpointLoaderSimple` 中存在 `sd_xl_base_1.0.safetensors`）。

统一参数：SDXL Base `sd_xl_base_1.0.safetensors`、text-to-image、1024×1024、batch 1、steps 30、CFG 6.0、`dpmpp_2m/karras`、denoise 1.0；无 LoRA、无 ControlNet、无参考图。

| 变体 | seed | 输出文件 | server prompt id |
|---|---:|---|---|
| `hero-plaster-tile` | 20261501 | `outputs/house-hero-plaster-tile-p2z19-20261501-1024.png` | `4d4bfe13-3358-4215-933b-2c1c8661bb24` |
| `hero-stone-shingle` | 20261502 | `outputs/house-hero-stone-shingle-p2z19-20261502-1024.png` | `f6f53a1f-ec8c-4b4e-a06f-d2c1624365c1` |
| `hero-timber-thatch` | 20261503 | `outputs/house-hero-timber-thatch-p2z19-20261503-1024.png` | `3b725e3a-5734-47d3-ace8-ef1737b507d0` |
| `hero-plaster-tile-wing` | 20261504 | `outputs/house-hero-plaster-tile-wing-p2z19-20261504-1024.png` | `386221c7-54f2-4532-a86f-2e025c4bc2dc` |

生成记录：[`outputs/generation-records-hero-house-p2z19.json`](../../outputs/generation-records-hero-house-p2z19.json)；workflow 见 `workflows/wf-house-hero-*-p2z19-*.json`。

## 3. 逐张判定

| 变体 | 实际画面 | G0 判定 |
|---|---|---|
| `hero-plaster-tile` | 平视水彩木构灰泥屋，双砖烟囱；右侧还有一栋邻屋；含天空、草地、石路、树影和右下角签名 | **FAIL** |
| `hero-stone-shingle` | 平视低饱和插画；双山墙复合体、石院墙、草坡与石路、背景树木 | **FAIL** |
| `hero-timber-thatch` | 低机位仰视；两层带外廊木构茅草屋，左右大树与地面场景 | **FAIL** |
| `hero-plaster-tile-wing` | 近正面平视茅草屋；森林与草坡背景，左下/右下疑似签名痕迹 | **FAIL** |

四张均未满足任务单的核心项：

- 非 31° 偏离垂直的 3/4 鸟瞰近正交；实际是平视、低机位或仰视插画。
- 非单栋居中、干净纯灰底；四张都带入天空、树木、草地/道路、院墙或邻屋，无法直接去底。
- 三张带故事书式水彩/素描笔触和签名痕迹，与 demo 的策略地图手绘完成度不是同一语言。
- 材质与结构细节本身（木构、石基、屋顶、门窗）画得可信，但视角与背景不可用。

## 4. 结论与分析

**G0 FAIL（0/4）。** `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO@0.1.0` 纯文本 SDXL Base 再次复现 p2z8 的失败模式：当提示词强调“单栋 hero 房屋/水彩手绘”时，模型先验强烈回落到“平视故事书小屋插画”，即使正向文本明确写 31° 3/4 鸟瞰、英文负向写了 `isometric` / `top-down` / `perspective` 也无法约束镜头。

因此：

1. 不修订为“小改提示词继续抽卡”的无限循环；纯文本提示词不是这个视角问题的有效控制手段。
2. 不进入 G1 整屋变体扩产。
3. 不启动 G3 / P0 墙、角、窗、屋顶模块批量生产。

## 5. 证据文件

- [`p2z19-hero-candidates-contact.png`](p2z19-hero-candidates-contact.png)：四张候选联系表。
- [`p2z19-demo-vs-candidates.png`](p2z19-demo-vs-candidates.png)：demo 核心裁剪与四张候选并排对照。
- 四张候选副本：`house-hero-*-p2z19-*-1024.png`。
- [`p2z19-evidence-manifest.json`](p2z19-evidence-manifest.json)：文件字节数与 SHA-256。

## 6. 后续选项（待用户选择，未执行）

| 路线 | 做法 | 风险/成本 |
|---|---|---|
| A. 视角受控重绘 | 先用程序化 31° 线框/深度或高分辨率 demo 参考 + ControlNet（depth/lineart/tile）锁定视角，再低 denoise 风格化 | 需筛选 ControlNet 与强度；p2z14 说明 Tile ControlNet 在低分辨率参考上仍会粘连多屋，需要更高清参考或几何控制图 |
| B. 程序化底模 → 图生图 | 用 p2z18 的 Godot 31° 几何离屏放大渲染作结构底图（depth/line），SDXL img2img 低重绘补手绘材质 | 仍是候选；能同时保留 31°/锚点，且可批量 |
| C. 换更强的结构控制模型/工作流 | 检查服务端是否有支持 depth/canny 的 SDXL 或 Flux 控制模型 | 依赖模型可用性与许可；模型缺失时报告阻塞 |
| D. 真人美术整屋套件 | 按 G0 规格直接手绘 1 栋 hero house | 完成度最高，但依赖真人美术产能 |

若继续 AI 路线，建议优先 **B（程序化 31° 底模 + 受控重绘）**：现有 p2z18 harness 已能渲染 31° 房屋，可作为结构控制源，避免再次让模型自由决定镜头。