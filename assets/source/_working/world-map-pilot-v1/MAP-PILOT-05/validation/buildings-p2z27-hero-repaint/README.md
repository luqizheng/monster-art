# p2z27：G0 整屋 Hero House 40° 参考图引导重绘·构图锁定版（v0.4.0 提示词，image_edit / Seedream 5.5）

状态：**CANDIDATE / G0 CONDITIONAL PASS（4/4 手绘达标，构图与墙面结构较 p2z26 更贴近底模；仍有屋脊/屋檐/投影略宽、披屋略窄等残余偏差；待真人美术审核）**。未进入 G1 变体扩产，不登记资产，不创建 Release。

日期：2026-12-21

## 1. 任务来源

- 上轮 p2z26（v0.3.0）4/4 手绘材质获用户认可（“非常好看”），但存在漂移：建筑占比放大、山墙新增外露木桁架/半木构、`stone-shingle` 变通体毛石墙、`plaster-tile-wing` 披屋收窄。
- 本轮在不更换底模、风格参考和工具的前提下，仅收紧提示词约束并重出：提示词升版为 [`MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT@0.4.0`](../../../../../../../prompts/buildings/oblique-village-house-hero-repaint-v0.4.md)（DRAFT）。
- 结构底模：`harness/godot-harness-p2z24-hero-tilt40/shots/hero-base-*.png`（40° 偏离垂直，1024×1024，灰底 0.5）
- 风格参考：`reference/demo/demo-handpainted-river-village.png` 裁框 `(1035,470,1435,705)` 放大 3 倍（与 p2z26 字节一致）
- 归档脚本：[`harness/p2z27_review_sheet.py`](../../harness/p2z27_review_sheet.py)

## 2. 实际生成参数

| 项 | 值 |
|---|---|
| 工具 | 平台图像编辑工具 `image_edit`（多图参考编辑） |
| 模型版本 | `seedream_5.5` |
| 输入图 1 | p2z24 40° 单栋底模（对应变体） |
| 输入图 2 | demo 手绘村庄核心裁图 3 倍放大 |
| 请求尺寸 / 输出尺寸 | 1024×1024 / 1536×1536 |
| seed | 工具不暴露，记录留 `null` |
| LoRA / ControlNet | 无 |

v0.4.0 收紧要点：保持图 1 建筑在画面中的位置/大小/留白、正面宽墙与右侧窄山墙比例；只在图 1 已有墙面/屋面范围画材质，不新增外露木桁架、半木构、柱子；`stone-shingle` 保持灰褐抹灰墙与纯抹灰山墙、仅石基画毛石；`plaster-tile-wing` 披屋宽度/高度/坡向/位置对齐；建筑与阴影外背景必须为纯中灰 RGB(127,127,127)。

| 变体 | 输出文件 | 来源 URI | 输出字节 / SHA-256 前 12 位 |
|---|---|---|---|
| `repaint-plaster-tile` | `outputs/house-repaint-plaster-tile-p2z27-s5.5-1536.png` | `https://aka.doubaocdn.com/s/wCJF9pcp5U` | 1814617 / `297e8bb9f3d4` |
| `repaint-stone-shingle` | `outputs/house-repaint-stone-shingle-p2z27-s5.5-1536.png` | `https://aka.doubaocdn.com/s/WlhtPdG1hi`（第二次生成） | 1839817 / `a908a54f4a0a` |
| `repaint-timber-thatch` | `outputs/house-repaint-timber-thatch-p2z27-s5.5-1536.png` | `https://aka.doubaocdn.com/s/3fyBb4ceHL` | 1815361 / `afad40c62cfb` |
| `repaint-plaster-tile-wing` | `outputs/house-repaint-plaster-tile-wing-p2z27-s5.5-1536.png` | `https://aka.doubaocdn.com/s/41lsGduVeR` | 1915787 / `e4b4d0e77935` |

被拒首轮：`repaint-stone-shingle` 第一次输出（`https://aka.doubaocdn.com/s/Zcd8of5qMN`）背景角点为 `(163,161,158)` 非纯灰，判不合格并加入“背景必须纯中灰”约束后重出；未归档为候选，仅在生成记录 `rejected_attempts` 中登记。

生成记录：[`outputs/generation-records-hero-repaint-p2z27.json`](../../outputs/generation-records-hero-repaint-p2z27.json)。

## 3. 逐张判定与量测

背景角点四张均为 `(127,127,127)`。bbox 占比含接触阴影（底模 1024²，候选 1536²）：

| 变体 | 画面占比 W×H（底模 → p2z27） | 判定与残余偏差 |
|---|---|---|
| `repaint-plaster-tile` | 0.64×0.82 → 0.73×0.82 | **PASS**；山墙外露木桁架减少为细边梁，墙与瓦面手绘保留；屋檐略波浪、投影略宽使 W 偏大 |
| `repaint-stone-shingle` | 0.64×0.82 → 0.82×0.83 | **PASS**；墙面恢复灰褐抹灰墙 + 石基（不再通体毛石）；水彩投影较重并接近右边缘（bbox 右=1532/1536），使用时需注意裁切 |
| `repaint-timber-thatch` | 0.64×0.82 → 0.76×0.82 | **PASS**；山墙木构减为细边梁；茅草檐口比底模更蓬松外扩使 W 偏大 |
| `repaint-plaster-tile-wing` | 0.64×0.82 → 0.78×0.87 | **PASS**；披屋较 p2z26 更接近底模宽度，但略窄、下缘石基更低；山墙木构减少 |

## 4. 与 p2z26 的差异

| 项 | p2z26（v0.3.0） | p2z27（v0.4.0） |
|---|---|---|
| 山墙外露木桁架 | 明显半木构斜撑 | 仅细边梁，更贴近底模纯山墙 |
| stone-shingle 墙体 | 通体毛石墙 | 灰褐抹灰墙 + 毛石基座（符合底模） |
| 背景 | 4/4 纯灰 (127,127,127) | 3/4 一次通过；1/4 首轮非纯灰被拒后重出 |
| 披屋 | 明显收窄 | 较接近底模，仍略窄 |
| 占比 W | 0.64–0.72 | 0.73–0.82（含更宽的水彩阴影/屋檐） |

## 5. 归档文件

- `p2z27-repaint-contact.png`：4 张候选 2×2 联系表
- `p2z27-base-p2z26-p2z27.png`：底模 / p2z26 / p2z27 逐行对照
- `p2z27-demo-style-ref-3x.png`：风格参考裁图（与 p2z26 字节一致）
- `p2z27-base-*.png`：4 张 40° 底模副本
- `house-repaint-*-p2z27-s5.5-1536.png`：4 张重绘候选副本
- `p2z27-evidence-manifest.json`：全部归档文件字节数、SHA-256、逐张状态、bbox 占比量测与被拒记录

## 6. 验证记录

- 四张候选经 `image_edit`（`seedream_5.5`）实际生成并下载写入 `outputs/`（含 1 张被拒首轮重出）
- 归档脚本执行成功：`python harness/p2z27_review_sheet.py`（写入 12 个文件）
- `python scripts/validate_art_pipeline.py`、README 链接、evidence manifest 哈希复算与 `git diff --check` 见提交说明（静态校验不等于美术审核通过）
- 未登记 `manifests/assets.yaml`，未创建 Release，未推进 `approved`；未执行去底、引擎导入或主游戏修改