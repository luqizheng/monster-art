# p2z25：G0 整屋 Hero House 40° 底模受控重绘（v0.2.0 提示词）

状态：**CANDIDATE / G0 FAIL（0/4 通过）**。40° 底模的视角、单栋轮廓与纯灰背景基本保留，但手绘材质仍未达 demo 级；2 张出现几何漂移。不进入 G1 变体扩产，不启动 P0 墙/角/窗/屋顶模块批量生产。

日期：2026-12-21

## 1. 任务来源

- 门禁定义：[`building-production-granularity-v0.1.md`](../../../../../../../docs/art-direction/asset-production/building-production-granularity-v0.1.md)
- 任务单：[`g0-hero-house-brief-v0.1.md`](../../../../../../../docs/art-direction/asset-production/g0-hero-house-brief-v0.1.md)（40° 视角）
- 提示词：[`MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.2.0`](../../../../../../../prompts/buildings/oblique-village-house-hero-repaint-v0.2.md)（DRAFT；v0.1.0 为 31° 历史版）
- 结构底模工程：[`harness/godot-harness-p2z24-hero-tilt40/`](../../harness/godot-harness-p2z24-hero-tilt40/main.gd)（Godot 4.8，1024×1024，clear color 0.5 中性灰，40° 偏离垂直）
- 提交脚本：[`harness/submit_hero_repaint_p2z25.py`](../../harness/submit_hero_repaint_p2z25.py)；探索脚本：[`harness/explore_hero_repaint_p2z25.py`](../../harness/explore_hero_repaint_p2z25.py)；归档脚本：[`harness/p2z25_review_sheet.py`](../../harness/p2z25_review_sheet.py)

## 2. 实际生成参数

服务：`http://10.1.1.200:8188`（RTX 5070）。`CheckpointLoaderSimple` 仅 `sd_xl_base_1.0.safetensors`；`ControlNetLoader` 仅 `SDXL/controlnet-tile-sdxl-1.0` 与 `instantid`（无 depth/canny/lineart）；`LoraLoader` 仅 `dnd-battlemaps-sdxl-base10-fp16` 与 `watercolor-style-sdxl-apache20`；`CLIPVisionLoader` / `StyleModelLoader` 为空。

底模：`harness/godot-harness-p2z24-hero-tilt40/shots/hero-base-*.png`（40° 偏离垂直，`ground_y=cos40°≈0.766`、`height_y=sin40°≈0.643`，1024×1024 灰底，未裁边）。

重绘统一参数：SDXL Base、img2img（LoadImage → VAEEncode → KSampler）、1024×1024、batch 1、steps 30、CFG 6.0、`dpmpp_2m/karras`、denoise 0.62；无 LoRA、无 ControlNet。

| 变体 | 底模 | seed | 输出文件 | server prompt id |
|---|---|---:|---|---|
| `repaint-plaster-tile` | `hero-base-plaster-tile.png` | 20262501 | `outputs/house-repaint-plaster-tile-p2z25-20262501-1024.png` | `f6ac3fe5-53f4-4b5a-ad25-6a3663cc53e4` |
| `repaint-stone-shingle` | `hero-base-stone-shingle.png` | 20262502 | `outputs/house-repaint-stone-shingle-p2z25-20262502-1024.png` | `df656c61-fe3f-4cc0-a56f-89ea6d8560cf` |
| `repaint-timber-thatch` | `hero-base-timber-thatch.png` | 20262503 | `outputs/house-repaint-timber-thatch-p2z25-20262503-1024.png` | `dff7e89a-b574-408b-a3f3-4251d62b0c7b` |
| `repaint-plaster-tile-wing` | `hero-base-plaster-tile-wing.png` | 20262504 | `outputs/house-repaint-plaster-tile-wing-p2z25-20262504-1024.png` | `85e2269d-3887-4247-bee0-92beb201723f` |

生成记录：[`outputs/generation-records-hero-repaint-p2z25.json`](../../outputs/generation-records-hero-repaint-p2z25.json)；workflow 见 `workflows/wf-house-repaint-*-p2z25-*.json`。

## 3. 逐张判定

| 变体 | 实际画面 | G0 判定 |
|---|---|---|
| `repaint-plaster-tile` | 40° 视角与轮廓保留；红瓦屋顶为整块平涂红面、屋脊与檐口波浪变形，灰泥墙平涂，门窗为色块，石基几乎消失 | **FAIL**（材质） |
| `repaint-stone-shingle` | 屋顶为整块平涂深灰褐并带波浪边缘，墙体平涂米色；门变为拱形洞、门窗位置改动，石基基本丢失 | **FAIL**（材质 + 结构漂移） |
| `repaint-timber-thatch` | 茅草屋顶为光滑平涂土黄面，无草束笔触，墙平涂，屋脊轮廓变形 | **FAIL**（材质） |
| `repaint-plaster-tile-wing` | 披屋缩小变形且屋面为平涂色带，主屋顶平涂，侧墙出现黄色木纹与漂浮石块 | **FAIL**（材质 + 附件结构漂移） |

## 4. 参数探索（base `plaster-tile` 40°）

| 探针 | 参数 | seed | server prompt id | 观察 |
|---|---|---:|---|---|
| `wc80-nocn-d68` | watercolor LoRA 0.80 + 无 CN + denoise 0.68 | 20262511 | `a321987f-9700-44b2-8edf-6912982e7c52` | 水彩笔触仍不可见；轮廓更粗糙，墙脚出现灰边，屋顶裂纹/阴影更脏 |
| `wc80-tile65-d75` | watercolor LoRA 0.80 + Tile CN 0.65 + denoise 0.75 | 20262512 | `4fc4df93-6506-425e-aa74-ceb51bfec1eb` | 呈矢量平涂感；烟囱被重建为方柱，屋檐出现明显斜向投影，结构漂移 |

结论与 p2z20 探索一致：在当前服务端仅 SDXL Base + 水彩/战斗地图 LoRA + Tile CN 的条件下，受控 img2img 能锁住 40° 轮廓但无法产出 demo 级手绘材质；提高 denoise 只会滑向平涂矢量或光滑 3D，并带来结构漂移。

## 5. 归档文件

- `p2z25-repaint-contact.png`：4 张候选 2×2 联系表
- `p2z25-demo-base-repaint.png`：demo 村庄核心裁框 + 40° 底模 + p2z25 重绘对照
- `p2z25-exploration-contact.png`：2 组水彩 LoRA 探索探针
- `p2z25-base-*.png`：4 张 40° 底模副本
- `house-repaint-*-p2z25-*.png`：4 张重绘候选副本
- `exploration/`：2 张探索探针与 `explore-records-p2z25.json`
- `p2z25-evidence-manifest.json`：全部归档文件的字节数、SHA-256、源路径

## 6. 验证记录

- ComfyUI 实际生成 4 张候选 + 2 张探索探针，全部写入 `outputs/` 与 `validation/`
- 归档脚本执行成功：`python harness/p2z25_review_sheet.py`（写入 13 个文件）
- `python scripts/validate_art_pipeline.py` 与 `git diff --check` 结果见提交说明（不等于美术审核通过）
- 未登记 `manifests/assets.yaml`，未创建 Release，未推进 `approved`；未执行引擎导入或主游戏修改