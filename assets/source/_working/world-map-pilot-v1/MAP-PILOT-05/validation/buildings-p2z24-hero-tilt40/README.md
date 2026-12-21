# p2z24：G0 整屋 Hero House 比例修正 + 建筑 40° 倾角口径与正式底模

状态：**CANDIDATE（程序化结构底模）；建筑倾角口径 CONFIRMED（用户 2026-12-21 确认约偏离垂直 40°）；手绘材质仍待重绘。** 未进入正式资产、未申请视觉/技术审核、未创建 Release；不以本归档声称 Godot 导入通过或主游戏已集成。

日期：2026-12-21

## 1. 任务来源

- 门禁定义：[`building-production-granularity-v0.1.md`](../../../../../../../docs/art-direction/asset-production/building-production-granularity-v0.1.md)
- 任务单：[`g0-hero-house-brief-v0.1.md`](../../../../../../../docs/art-direction/asset-production/g0-hero-house-brief-v0.1.md)（已同步改为 40° 视角）
- 视觉决策：VIS-017 / VIS-019（已修订）、[`AGENTS.md` §3.1](../../../../../../../AGENTS.md)（已修订）
- 底模工程：`harness/godot-harness-p2z21-hero-proportion/`、`harness/godot-harness-p2z22-hero-proportion/`、`harness/godot-harness-p2z23-tilt-test/`、`harness/godot-harness-p2z24-hero-tilt40/`（Godot 4.8，1024×1024，clear color 0.5 中性灰，窗口模式渲染）
- 归档脚本：[`harness/p2z24_review_sheet.py`](../../harness/p2z24_review_sheet.py)

## 2. 演进与参数

| 探针 | 倾角（偏离垂直） | 比例/朝向 | 目的与结论 |
|---|---|---|---|
| p2z20 | 31° | wall_h 13.4 / roof_h 14.6 / 36×30 / yaw 0.22 | 首版底模；用户对照 demo 后指出“墙壁高度不足、屋顶角度不够窄” |
| p2z21 | 31° | wall_h 19.0 / roof_h 20.0 / eave 1.7 / 38×26 / yaw 0.22 / HERO_SCALE 17 / root (512,560) | 首次加高墙体并收陡屋坡；仍像“大屋顶棚屋”，3/4 朝向不足 |
| p2z22 | 31° | wall_h 26.0 / roof_h 26.0 / eave 1.5 / 34×24 / yaw 0.45 / HERO_SCALE 14.5 / root (512,545) | 屋坡约 62.6°、山墙顶角约 50°；修正三处几何：山墙端不出挑、山墙三角顶点用 roof_h、不可见背坡不再绘制 |
| p2z23 | 31 / 40 / 47° 对照 | 同 p2z22 房屋；HERO_SCALE 11.0 / root (512,515) | 同一栋房屋三倾角对照 demo：40° 相对 31° 墙高读感 +25%、屋面板收窄约 12%、外框宽高比 0.84→0.78；47° 为 +42% / −22% / 0.74 |
| p2z24 | **40°** | 同 p2z22 比例；`TILT_FROM_VERTICAL_DEG = 40.0`（`ground_y=cos40°≈0.766`、`height_y=sin40°≈0.643`），HERO_SCALE 14.4 / root (512,668) | 用户确认“就这样”后的正式 40° 底模；首轮 16.0/646 顶边被裁 3px，改 14.4/668 后 bbox：plaster-tile / stone-shingle / timber-thatch `(199,90,850,929)`、plaster-tile-wing `(199,90,850,929)`（石基与披屋在轮廓内，未裁边） |

p2z24 输出（`shots/hero-base-<slug>.png`，4 个变体）：`plaster-tile`、`stone-shingle`、`timber-thatch`、`plaster-tile-wing`。门窗与石基随墙高比例：`door_w=min(4.8, edge_len*0.15)`、`door_top=wall_h*0.47`、`win_w=min(3.4, edge_len*0.11)`、`win_z0=wall_h*0.30`、`win_z1=wall_h*0.48`、石基 2.0（披屋 1.8）。

## 3. 判定

| 项目 | 结论 |
|---|---|
| 建筑倾角口径 40°（偏离垂直） | **CONFIRMED**（用户 2026-12-21；“好的。就这样”） |
| 树木/植被精灵是否统一为 40° | **OPEN**（暂沿用 31°，不因本轮擅自更改） |
| p2z24 四张结构底模：40° 可读出屋顶坡面 + 南立面/山墙 + 石基 + 落地接触点 + 软投影，无裁边 | **PASS（程序化结构底模）** |
| 手绘材质（笔触、瓦片/灰泥/木构/茅草质感） | **未执行 / 待下一轮**：40° 底模尚未送 ComfyUI 重绘 |
| 资产登记（`manifests/assets.yaml`）与 Release | **未登记、未创建**（候选稿，按 AGENTS.md 禁止 AI 推进 approved） |

注：p2z22–p2z24 均为程序化探针（CANDIDATE/PROPOSED 的比例与材质），不改变“地形/路网/农田/水系/模拟 footprint 仍为 2D 正俯视”的分层口径。

## 4. 归档文件

- `p2z24-tilt40-bases-2x2.png`：p2z24 四张 40° 底模 2×2 联系表
- `p2z24-tilt-compare-31-40-47.png`：p2z23 三倾角（31/40/47°）与 demo 村庄核心裁框对照（含 bbox 与外框 W/H）
- `p2z24-progression-vs-demo.png`：p2z21 → p2z22 → p2z23@40° → p2z24@40° 与 demo 对照
- `probes/`：p2z21（4 张）、p2z22（4 张）、p2z23（12 张）、p2z24（4 张）底模副本与 p2z22/p2z24 `main.gd` 快照
- `p2z24-evidence-manifest.json`：以上全部文件的字节数、SHA-256、源路径与参数

## 5. 验证记录

- 归档脚本执行成功：`python harness/p2z24_review_sheet.py`（写入 29 个文件）
- `python scripts/validate_art_pipeline.py`、README 相对链接检查、`git diff --check` 结果见本轮提交说明（校验只验证结构/路径/哈希一致性，不等于美术审核通过）
- Godot 4.8（Vulkan Forward+，窗口模式）实机渲染 1024×1024；未执行 ComfyUI 重绘