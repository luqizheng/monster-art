# p2z28：G0 Hero House 去灰底 RGBA 抠图 + 落地锚点校准 + 村庄地图尺度读感对照（CANDIDATE 探针）

状态：**CANDIDATE / 探针通过（抠图、锚点换算与地图尺度可读性成立；水墨软影仍烘焙在精灵中，4× 放大可见轻微灰边）**。未登记资产，不创建 Release，不修改主游戏仓库。

日期：2026-12-21

## 1. 任务来源

- p2z27（v0.4.0 提示词）4/4 手绘达标但输出为纯灰底 RGB PNG；进入下一步前需要验证：能否干净去灰底成透明精灵、落地锚点如何换算、放回村庄地图在 1× 地图尺度下是否可读。
- 输入：`outputs/house-repaint-{plaster-tile,stone-shingle,timber-thatch,plaster-tile-wing}-p2z27-s5.5-1536.png`（1536×1536，背景 RGB(127,127,127)）。
- 归档脚本：[`harness/p2z28_cutout_scale_check.py`](../../harness/p2z28_cutout_scale_check.py)

## 2. 抠图与锚点口径

| 项 | 值 |
|---|---|
| 去底方式 | 四角泛洪填充中性灰 `(127,127,127)`，容差 `thresh=12`（仅相连背景区域） |
| alpha 边缘 | `MinFilter(3)` + `GaussianBlur(0.8)` 反相为 alpha，消除 1px 灰晕 |
| 接触阴影 | 生成时已烘焙的灰褐水彩软影**保留为不透明像素**（暂未做半透明转换） |
| 锚点定义 | 地面投影的 footprint 中心（即 Godot harness 的 root） |
| 锚点换算 | 底模 1024² root `(512,668)`；p2z27 输出 1536² 等比 ×1.5 = **`(768,1002)`** |
| 锚点核对 | `p2z28-anchor-check.png`：底模与 p2z27 十字线落在正面墙同相对位置（门上方、墙高中下部），换算成立 |

注意：锚点 `(768,1002)` 并不是建筑正面墙脚底边，而是 Godot 透视投影下 footprint 中心在屏幕上的落点；精灵放置时应以该点对齐地块坐标，而不是用不透明 bbox 底边中心。

## 3. 地图尺度与读感

- 统一缩放系数：`0.03022`（由 `plaster-tile` 整张不透明主体宽度 1125 px 换算到地图 1× 目标宽 34 px），4 个变体使用同一系数以保持相互比例。
- 依据：demo 参考图（1942 宽）房屋高约 70 px → 换算到 1024 宽地图约 37 px；`m8-p2z10` 既有占位方块房约 20 px 宽。
- 合成底图：`validation/godot/p2z10-m8/m8-p2z10-village-wide.png`（1024×576），4 栋放在村庄环路附近，锚点对齐地面坐标。
- 读感对照：`p2z28-zoom-readability.png`，首行为 demo 房屋参考（1×/2×/4×），其后 4 行为 p2z27 四个变体在村庄草地上的 1×/2×/4×（整表 2× 显示以便观察）。

| 尺度 | 观察 |
|---|---|
| 1×（地图） | 4 个变体均可辨为独立房屋；红瓦/木瓦/茅草三种屋顶色在草地与土路上区分明显；灰泥墙与石基在 37px 高度下仍可读 |
| 2× | 门窗、屋脊、山墙朝向清楚；接触软影略重于 demo，但方向与 demo 一致（向右下） |
| 4× | 瓦片/木瓦/茅草手绘细节完整；阴影边缘可见浅灰 alpha 晕（尤其 `stone-shingle` 与 `timber-thatch` 茅草顶部细边），属已知残余 |

## 4. 归档文件

- `p2z28-cutout-{plaster-tile,stone-shingle,timber-thatch,plaster-tile-wing}.png`：4 张 1536² RGBA 透明精灵
- `p2z28-anchor-check.png`：底模 1024² root 与 p2z27 1536² 换算锚点对照
- `p2z28-cutout-on-grass.png`：4 张抠图叠加村庄草地裁块（1024²，2×2）
- `p2z28-village-map-1x.png`：4 张按 1× 地图尺度放入 `m8-p2z10` 村庄底图
- `p2z28-zoom-readability.png`：demo 参考 + 4 变体在 1×/2×/4× 的草地读感对照
- `p2z28-evidence-manifest.json`：归档文件字节数、SHA-256、锚点、比例系数与抠图规则

## 5. 验证记录与限制

- 脚本 `python harness/p2z28_cutout_scale_check.py` 执行成功，输出 8 个文件。
- 抠图仅针对纯中灰底有效的 p2z27 候选；对非纯灰底（如 p2z27 被拒首轮）不适用。
- 阴影仍为烘焙不透明水彩软影，与 `AGENTS.md` §3.1 “引擎阴影程序计算”的长期方向存在待议项；若后续改引擎阴影，需要从精灵中去掉烘焙阴影。
- 未在 Godot 4.8 内做 RGBA 精灵导入/渲染验证，未登记 `manifests/assets.yaml`，未推进 `approved`，未创建 Release。