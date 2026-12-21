# p2z20：G0 整屋 Hero House 程序化 31° 底模 + 受控重绘

状态：**CANDIDATE / G0 FAIL（0/4 通过）**。视角、单栋轮廓与纯灰背景首次稳定保住，但手绘材质完成度未达 demo 级。不进入 G1 变体扩产，不启动 P0 墙/角/窗/屋顶模块批量生产。

日期：2026-12-21

## 1. 任务来源

- 门禁定义：[`docs/art-direction/asset-production/building-production-granularity-v0.1.md`](../../../../../../../docs/art-direction/asset-production/building-production-granularity-v0.1.md)
- 任务单：[`docs/art-direction/asset-production/g0-hero-house-brief-v0.1.md`](../../../../../../../docs/art-direction/asset-production/g0-hero-house-brief-v0.1.md)
- 提示词：[`MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.1.0`](../../../../../../../prompts/buildings/oblique-village-house-hero-repaint-v0.1.md)（DRAFT）
- 结构底模工程：[`harness/godot-harness-p2z20-hero-base/`](../../harness/godot-harness-p2z20-hero-base/main.gd)（Godot 4.8，1024×1024，clear color 0.5 中性灰）
- 提交脚本：[`harness/submit_hero_repaint_p2z20.py`](../../harness/submit_hero_repaint_p2z20.py)
- 拼图脚本：[`harness/p2z20_review_sheet.py`](../../harness/p2z20_review_sheet.py)

## 2. 实际生成参数

服务：`http://10.1.1.200:8188`。`CheckpointLoaderSimple` 仅有 `sd_xl_base_1.0.safetensors`；`ControlNetLoader` 仅有 `SDXL/controlnet-tile-sdxl-1.0` 与 `instantid`（无 depth/canny/lineart）；`LoraLoader` 有 `dnd-battlemaps-sdxl-base10-fp16` 与 `watercolor-style-sdxl-apache20`；`CLIPVisionLoader` / `StyleModelLoader` 为空（无 IP-Adapter / StyleModel 可用）。

底模：`harness/godot-harness-p2z20-hero-base/shots/hero-base-*.png`，Godot 4.8 窗口模式渲染，`HERO_SCALE = 18.0`、root `(512, 566)`、yaw 0.22，31° 斜投影（`TILT_FROM_VERTICAL_DEG = 31.0`）。首轮 `HERO_SCALE = 21.0` 时右/下边缘被裁，改为 18.0/566 后重渲。

重绘统一参数：SDXL Base `sd_xl_base_1.0.safetensors`、img2img（LoadImage → VAEEncode → KSampler）、1024×1024、batch 1、steps 30、CFG 6.0、`dpmpp_2m/karras`、denoise 0.62；无 LoRA、无 ControlNet。

| 变体 | 底模 | seed | 输出文件 | server prompt id |
|---|---|---:|---|---|
| `repaint-plaster-tile` | `hero-base-plaster-tile.png` | 20262001 | `outputs/house-repaint-plaster-tile-p2z20-20262001-1024.png` | `ee35ecd0-2fa5-4a8f-b812-ae4561f0800d` |
| `repaint-stone-shingle` | `hero-base-stone-shingle.png` | 20262002 | `outputs/house-repaint-stone-shingle-p2z20-20262002-1024.png` | `3f6592f6-be3a-42f1-9d16-aa36f116f23a` |
| `repaint-timber-thatch` | `hero-base-timber-thatch.png` | 20262003 | `outputs/house-repaint-timber-thatch-p2z20-20262003-1024.png` | `88c22156-6b1a-438b-9909-7dba945d085d` |
| `repaint-plaster-tile-wing` | `hero-base-plaster-tile-wing.png` | 20262004 | `outputs/house-repaint-plaster-tile-wing-p2z20-20262004-1024.png` | `857477d8-630a-4b54-9533-74dc654088df` |

生成记录：[`outputs/generation-records-hero-repaint-p2z20.json`](../../outputs/generation-records-hero-repaint-p2z20.json)；workflow 见 `workflows/wf-house-repaint-*-p2z20-*.json`；底模 SHA-256 与上传名写入记录 `init_image`。

## 3. 逐张判定

| 变体 | 实际画面 | G0 判定 |
|---|---|---|
| `repaint-plaster-tile` | 31° 屋顶 + 南立面保留；红陶瓦退化为整块平涂红面 + 屋脊深色边，烟囱简化成色块，侧墙石基略有粗糙块面，门窗为纯色矩形 | **FAIL**（材质） |
| `repaint-stone-shingle` | 屋脊一带有片状木瓦结构感，但主坡面为大块平涂深灰褐；立面为平涂墙 + 三个拱形凹洞，门消失 | **FAIL**（材质） |
| `repaint-timber-thatch` | 全屋过度平滑，像低面数模型；茅草屋面无草束笔触，烟囱与窗格有少量细节，门保留 | **FAIL**（材质） |
| `repaint-plaster-tile-wing` | 披屋轮廓、灰底与 31° 视角保留；侧墙石块纹理较明显，主屋面与墙面仍平涂，屋脊出现多余凸起 | **FAIL**（材质） |

四张共同表现：

- **通过项**：单栋居中、纯灰底（可分离）、31° 屋顶 + 南立面 + 侧墙 + 落地接触影全部保留，无天空/地面/树木/邻屋，无文字水印。
- **未通过项**：手绘材质与细节。屋瓦/木瓦/茅草没有可读的排列笔触，墙面没有灰泥老化、木构梁架与石基变化，整体仍像平滑着色的程序化体块，与 demo 手绘完成度差距明显。

## 4. 参数探索（非正式候选，仅作证据）

基于 `plaster-tile` 底模追加 6 组参数探针，均为 SDXL Base、1024²、steps 30、CFG 6.0、`dpmpp_2m/karras`，见 [`p2z20-exploration-contact.png`](p2z20-exploration-contact.png) 与 `exploration/`：

| 参数 | seed | 观察 |
|---|---:|---|
| Tile ControlNet s0.80 + denoise 0.80 | 20262101 | 屋面出现横向色带，仍为平涂，无手绘笔触 |
| Tile ControlNet s0.70 + denoise 0.90 | 20262102 | 与上一组近似、边缘更干净；仍平涂 |
| 水彩 LoRA 0.60 + Tile CN s0.75 + denoise 0.72 | 20262201 | Tile 锁定下 LoRA 几乎看不出作用 |
| 水彩 LoRA 0.75 + Tile CN s0.70 + denoise 0.85 | 20262202 | 同上，结构保住但材质平涂 |
| 无 ControlNet，denoise 0.80 | 20262301 | 结构漂移：屋脊长出一条片状瓦带，门变成阶梯门廊，窗数变化；转为塑料/黏土 3D 质感 |
| 无 ControlNet，denoise 0.88 | 20262302 | 视角进一步下压为更低机位，5 个拱窗替代门；光滑 3D 渲染质感 |

结论：Tile ControlNet 会把底模的平涂颜色一起锁死，提 denoise 也不产生手绘材质；去掉 ControlNet 后 denoise ≥ 0.80 则几何与视角开始漂移，且质感仍滑向光滑 3D 渲染而非 demo 手绘。服务端无水彩以外的风格模型、无 IP-Adapter/StyleModel、无 depth/canny/lineart ControlNet。

## 5. 结论与建议

**G0 FAIL（0/4）：视角受控路线成立，但 SDXL Base 纯 img2img 无法把程序化底模补成 demo 级手绘材质。** 这轮没有把问题推给“再抽几次卡”：4 张主候选 + 6 组参数探针都指向同一瓶颈——缺少能提供手绘材质与笔触的模型/参考信号，而非提示词或 denoise 取值。

1. 不进入 G1 整屋变体扩产。
2. 不启动 G3 / P0 墙、角、窗、屋顶模块批量生产。
3. 下一步待用户/美术方向决定（未执行）：

| 路线 | 做法 | 风险/成本 |
|---|---|---|
| A. 补风格模型后再重绘 | 安装经许可复核的手绘/策略地图风格 SDXL LoRA 或 IP-Adapter/StyleModel，再用 p2z20 底模 + ControlNet 受控重绘 | 依赖模型下载与外网/许可；本机出站受限，需手工安装并登记 `MODEL-PLAN.md` |
| B. 补结构控制模型 | 安装 SDXL depth/canny/lineart ControlNet，用 Godot 渲染深度/法线图，允许 denoise 0.85+ 重绘而不漂移 | 同上；可显著提高重绘自由度 |
| C. 程序化材质提升 | 在 Godot harness 里给墙面/屋面贴手绘纹理与描边 shader，把“平涂体块”先做成带材质感的底模，再低 denoise 重绘 | 不依赖新模型，但本质是程序化贴图路线，不属于 AI 整屋套件 |
| D. 真人美术整屋套件 | 按 G0 规格直接手绘 1 栋 hero house | 完成度最高，依赖真人美术产能 |

建议优先 **A + B 补齐服务端模型**（需用户批准下载/安装），或在模型就绪前先做 **C** 验证“带材质底模 + 低重绘”是否可行；**D** 作为质量兜底。

## 6. 证据文件

- [`p2z20-repaint-candidates-contact.png`](p2z20-repaint-candidates-contact.png)：4 张主候选 2×2 联系表。
- [`p2z20-demo-base-repaint.png`](p2z20-demo-base-repaint.png)：demo 核心裁剪 + 4 张 Godot 底模 + 4 张重绘候选对照。
- [`p2z20-exploration-contact.png`](p2z20-exploration-contact.png)：6 组参数探索联系表。
- 4 张底模副本 `hero-base-*.png`、4 张候选副本 `house-repaint-*-p2z20-*-1024.png`、`exploration/house-repaint-test-*.png`。
- [`p2z20-evidence-manifest.json`](p2z20-evidence-manifest.json)：文件字节数、SHA-256、探索参数与 server prompt id。

本轮产物均为 CANDIDATE，不更新 `manifests/assets.yaml`，不创建 Release，不推进 `approved`。