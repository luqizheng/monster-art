# p2z26：G0 整屋 Hero House 40° 底模参考图引导重绘（v0.3.0 提示词，image_edit / Seedream 5.5）

状态：**CANDIDATE / G0 CONDITIONAL PASS（4/4 手绘材质达标，视角与轮廓基本保持，但存在整体放大与局部结构/材质漂移；待真人美术审核）**。未进入 G1 变体扩产，不登记资产，不创建 Release。

日期：2026-12-21

## 1. 任务来源

- 门禁定义：[`building-production-granularity-v0.1.md`](../../../../../../../docs/art-direction/asset-production/building-production-granularity-v0.1.md)
- 任务单：[`g0-hero-house-brief-v0.1.md`](../../../../../../../docs/art-direction/asset-production/g0-hero-house-brief-v0.1.md)（40° 视角）
- 提示词：[`MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.3.0`](../../../../../../../prompts/buildings/oblique-village-house-hero-repaint-v0.3.md)（DRAFT；v0.1.0 为 31° SDXL img2img，v0.2.0 为 40° SDXL img2img）
- 结构底模：`harness/godot-harness-p2z24-hero-tilt40/shots/hero-base-*.png`（Godot 4.8，1024×1024，灰底 0.5，40° 偏离垂直）
- 风格参考：`reference/demo/demo-handpainted-river-village.png` 裁框 `(1035,470,1435,705)` 放大 3 倍 → 归档 `p2z26-demo-style-ref-3x.png`
- 归档脚本：[`harness/p2z26_review_sheet.py`](../../harness/p2z26_review_sheet.py)

## 2. 实际生成参数

| 项 | 值 |
|---|---|
| 工具 | 平台图像编辑工具 `image_edit`（多图参考编辑） |
| 模型版本 | `seedream_5.5` |
| 输入图 1 | p2z24 40° 单栋底模（对应变体） |
| 输入图 2 | demo 手绘村庄核心裁图 3 倍放大 |
| 请求尺寸 / 输出尺寸 | 1024×1024 / 1536×1536（工具实际返回） |
| seed | 工具不暴露，记录留 `null` |
| LoRA / ControlNet | 无 |

原因：p2z25 已确认本机 ComfyUI 的 SDXL Base + 水彩/战斗地图 LoRA + Tile CN 只能产出平涂，故本版按 AGENTS.md §6 替换工具适配层为参考图引导图像编辑（工具/供应商可替换）。

| 变体 | 底模 | 输出文件 | 来源 URI | 输出字节 / SHA-256 前 12 位 |
|---|---|---|---|---|
| `repaint-plaster-tile` | `hero-base-plaster-tile.png` | `outputs/house-repaint-plaster-tile-p2z26-s5.5-1536.png` | `https://aka.doubaocdn.com/s/wem4oCehIG` | 1866024 / `5d346855cfe9` |
| `repaint-stone-shingle` | `hero-base-stone-shingle.png` | `outputs/house-repaint-stone-shingle-p2z26-s5.5-1536.png` | `https://aka.doubaocdn.com/s/l2wMqCqaJS` | 1849251 / `854877e7488f` |
| `repaint-timber-thatch` | `hero-base-timber-thatch.png` | `outputs/house-repaint-timber-thatch-p2z26-s5.5-1536.png` | `https://aka.doubaocdn.com/s/U1LgeKuPle` | 1809864 / `91e265ccfbbb` |
| `repaint-plaster-tile-wing` | `hero-base-plaster-tile-wing.png` | `outputs/house-repaint-plaster-tile-wing-p2z26-s5.5-1536.png` | `https://aka.doubaocdn.com/s/zkgVZoUgBW` | 1803370 / `4bcb4cb5c5ac` |

生成记录：[`outputs/generation-records-hero-repaint-p2z26.json`](../../outputs/generation-records-hero-repaint-p2z26.json)（底模与风格参考 SHA-256、完整输出哈希、来源 URI）。

## 3. 逐张判定

| 变体 | 实际画面 | 判定 |
|---|---|---|
| `repaint-plaster-tile` | 红陶瓦逐片手绘、磨损青苔边缘，灰泥墙可见笔触裂纹，深色木梁与毛石基座，深凹小窗、木板门，软投影；背景仍为 (127,127,127) 纯灰 | **手绘 PASS**；漂移：画面占比放大、山墙木构比底模更明显 |
| `repaint-stone-shingle` | 灰褐风化木瓦逐片排列带木纹高低错落，粗砌毛石墙与转角石，深色门窗，石基与投影保留 | **手绘 PASS**；漂移：墙体变为通体毛石（底模为灰褐抹灰墙）、烟囱简化、画面放大 |
| `repaint-timber-thatch` | 厚实金黄茅草带草束笔触与蓬松屋檐，做旧灰泥墙与木柱，石基、深凹小窗保留 | **手绘 PASS**；漂移：画面放大、山墙木构比底模明显 |
| `repaint-plaster-tile-wing` | 主屋与披屋红陶瓦一致、灰泥墙与石基连续、披屋轮廓保留 | **手绘 PASS**；漂移：画面放大、披屋略窄、山墙木构明显 |

共同验证：四张背景角点均为 `(127,127,127)`，与底模纯灰一致；视角保持 3/4 鸟瞰约 40° 偏离垂直、屏幕上方为北，未出现天空/地面/道路/植被/多栋房屋。

## 4. 与 p2z20 / p2z25 的差异

| 轮次 | 底模 | 工具链 | 手绘材质 | 主要问题 |
|---|---|---|---|---|
| p2z20 | 31° | ComfyUI SDXL Base img2img d0.62 | FAIL（平涂） | 墙矮、屋顶宽 |
| p2z25 | 40° | ComfyUI SDXL Base img2img d0.62（+2 组水彩探针） | FAIL（平涂/矢量） | 2/4 结构漂移 |
| p2z26 | 40° | `image_edit` Seedream 5.5，底模 + demo 风格参考 | **PASS（4/4）** | 画面放大、山墙木构/通体石墙等局部漂移 |

## 5. 归档文件

- `p2z26-repaint-contact.png`：4 张候选 2×2 联系表
- `p2z26-demo-base-repaint.png`：demo 裁框 / 40° 底模 / p2z26 重绘逐行对照
- `p2z26-demo-style-ref-3x.png`：使用的风格参考裁图
- `p2z26-base-*.png`：4 张 40° 底模副本
- `house-repaint-*-p2z26-s5.5-1536.png`：4 张重绘候选副本
- `p2z26-evidence-manifest.json`：全部归档文件的字节数、SHA-256、源路径与逐张状态

## 6. 验证记录

- 四张候选经 `image_edit`（`seedream_5.5`）实际生成并下载写入 `outputs/`
- 归档脚本执行成功：`python harness/p2z26_review_sheet.py`（写入 12 个文件）
- `python scripts/validate_art_pipeline.py`、README 链接、evidence manifest 哈希复算与 `git diff --check` 见提交说明（静态校验不等于美术审核通过）
- 未登记 `manifests/assets.yaml`，未创建 Release，未推进 `approved`；未执行引擎导入或主游戏修改