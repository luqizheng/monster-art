# p2z8 正俯视房屋精灵生成复核（CANDIDATE / FAILED PROMPT PROBE）

**日期：** 2026-12-19  
**状态：** AI 初筛 **不通过为运行时房屋精灵**；全部输出仍为 `CANDIDATE_UNREVIEWED`，不是正式资产，未进入 `manifests/assets.yaml`，未接入 Godot。  
**生成服务：** `http://10.1.1.200:8188`（ComfyUI 0.42.1，RTX 5070 12 GB）  
**模型：** `sd_xl_base_1.0.safetensors`；未使用 LoRA、ControlNet 或图生图。  
**Prompt：** `MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE@0.1.0`（R1）与 `@0.2.0`（R2）。

> 本文件只记录自动化生成结果和助手视觉初筛，不代表真人美术审核、技术审核或法务批准。

## 1. 结论

两轮共 8 张 1024×1024 候选均不能直接作为 MAP-PILOT-05 的正俯视村庄房屋精灵：

- R1 主要回到 **3/4 建筑 hero 插画**先验：可见立面、门窗、烟囱侧面、院落、铺地、围栏或材质参考表；不符合 VIS-017 正俯视地图资产要求，也无法干净去底为单一屋顶 footprint。
- R2 移除立面/烟囱/院落词后，红瓦、木瓦和 L 形变体变成**满幅屋面材质特写**，丢失完整建筑轮廓与灰底留白；茅草变体仍为带环境的透视小屋。它们最多作为屋面材质方向参考，不是可摆放的房屋精灵。
- 因没有可用单体轮廓，本轮未做抠图、缩放、轴心、阴影或 Godot 替换；现有 `p2n` 程序化占位块保持不变。

联系表：

- R1：[`p2z8-house-r1-contact.png`](p2z8-house-r1-contact.png)
- R2：[`p2z8-house-r2-contact.png`](p2z8-house-r2-contact.png)

## 2. R1 记录（prompt 0.1.0）

参数统一为 1024×1024、steps 28、CFG 6.5、`dpmpp_2m/karras`、denoise 1.0。完整服务 prompt ID、文件名、字节数与 SHA-256 见 [`../../outputs/generation-records-house-p2z8.json`](../../outputs/generation-records-house-p2z8.json)；workflow 见 `../../workflows/wf-house-*-p2z8-2026129*.json`。

| 变体 | seed | SHA-256 前缀 | AI 初筛 |
|---|---:|---|---|
| `rect-tile` | 20261291 | `b7d6c640f4aa` | 3/4 石木住宅，带铺地院落、独立柱/烟囱状构件和大量环境；非正俯视单体。 |
| `rect-shingle` | 20261292 | `04ee8d4e48ba` | 3/4 石墙住宅，旁边额外生成小屋顶/井状构件与地面阴影；非干净屋顶 footprint。 |
| `rect-thatch` | 20261293 | `e89b2b22a8d0` | 接近平面院落总图，但含围栏、院落铺地、杂物、立面入口和不规则白底；不是单一房屋屋顶。 |
| `lwing-tile` | 20261294 | `1505e4dd34be` | 3/4 L 形建筑，并生成材质样本/标注式版面与周边残墙；不可直接抠图使用。 |

## 3. R2 记录（prompt 0.2.0）

R2 将主体收窄为“扁平屋顶平面符号 / 垂直屋顶视图”，移除门窗、烟囱、墙基、院落和道具描述。完整记录见 [`../../outputs/generation-records-house-p2z8-r2.json`](../../outputs/generation-records-house-p2z8-r2.json)；workflow 见 `../../workflows/wf-house-*-p2z8-2026130*.json`。

| 变体 | seed | SHA-256 前缀 | AI 初筛 |
|---|---:|---|---|
| `rect-tile` | 20261301 | `9465918f4d96` | 满幅红瓦条纹材质，无完整屋顶轮廓、檐口外形或灰底；只能作为材质纹理实验。 |
| `rect-shingle` | 20261302 | `2e76cc3c7906` | 满幅灰褐木瓦材质，无建筑 footprint；可作屋面纹理参考而非精灵。 |
| `rect-thatch` | 20261303 | `ec4e69dddbc4` | 仍为带树木/草地环境的透视现代感小屋，视角和时代语汇均偏离。 |
| `lwing-tile` | 20261304 | `929e93f398a6` | 满幅红瓦/檐口条纹，无 L 形完整平面；不能作为 L 形房屋单体。 |

## 4. 下一步建议（PROPOSED，未执行）

1. **不再仅靠 SDXL Base 文本 prompt 硬抽正俯视房屋。** 两轮显示模型先验在“透视建筑 hero”和“满幅屋面材质”之间摆动，缺少可控的平面轮廓/拓扑约束。
2. 与 P4 主路线一致，优先做**程序化屋顶 footprint + 审核屋面材质/图集**：由多边形或简单几何决定矩形/L 形平面、屋脊、檐口和朝向，材质层负责陶瓦、木瓦、茅草色差；Godot 中先替换 `p2n` 纯色屋顶块。该方案可保证等宽、朝向、缩放和布局可控，也能避免 AI 把院落/道具焊进贴图。
3. 若继续探索 AI 单体，应先解决结构控制：专用俯视建筑/LoRA、图生图/ControlNet 轮廓约束，或可核验许可的建筑素材包；不得在许可和用途未确认前把 DnD/战斗地图 LoRA 当作正式世界地图建筑模型。
4. 任何候选接入仍需独立的去底、尺度、锚点、阴影、最大缩放/0.5 缩放检查、真人美术审核和技术审核；本轮不创建 Release、不登记 approved 资产、不修改主游戏仓库。
