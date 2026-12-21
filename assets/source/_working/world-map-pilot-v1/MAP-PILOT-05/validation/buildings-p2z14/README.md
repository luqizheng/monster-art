# p2z14 参考图约束房屋生成复核（CANDIDATE / 单体抽取未通过）

**日期：** 2026-12-21  
**状态：** AI 初筛为 **聚落氛围参考 CONDITIONAL PASS；可摆放单体房屋精灵 FAIL**。全部输出均为 `CANDIDATE_UNREVIEWED`，不是正式资产，未进入 `manifests/assets.yaml`，未接入 Godot 或主游戏仓库。  
**生成服务：** `http://10.1.1.200:8188`（ComfyUI 0.42.1，RTX 5070 12 GB）  
**模型：** `sd_xl_base_1.0.safetensors` + Tile ControlNet `SDXL/controlnet-tile-sdxl-1.0`；未使用 LoRA。  
**Prompt：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-REFERENCE@0.1.0`。

> 本文件只记录自动化生成结果和助手视觉初筛，不代表真人美术审核、技术审核、法务批准或发布决定。

## 1. 结论

| 目标 | 裁决 | 说明 |
|---|---|---|
| 从 demo 紧凑裁剪生成可抠图的单体房屋 | **FAIL** | 三个高重绘“single”变体仍保留多栋房屋、道路交叉口、围栏、院落和植被；没有干净外轮廓、透明背景或统一落地锚点，不能直接切为运行时精灵。 |
| 低重绘保持村庄整体风格/尺度/屋顶比例 | **CONDITIONAL PASS** | `cluster-core` 的聚落密度、31° 鸟瞰角度、陶瓦/灰瓦、石基灰墙和土路院落氛围接近参考方向；只能作为聚落概念与美术讨论参考，不是模块化建筑资产。 |
| 接入 p2z10 Godot 布局 | **未执行** | 本轮没有可独立摆放、去底、校准锚点和阴影的单体输出；现有程序化占位/立面探针不被替换。 |

对照图：[`p2z14-reference-output-compare.png`](p2z14-reference-output-compare.png)

## 2. 参考裁剪

参考图来自已入库的用户 demo：

- 源文件：[`../../reference/demo/demo-handpainted-river-village.png`](../../reference/demo/demo-handpainted-river-village.png)
- 裁剪联系表：[`reference/p2z14-reference-contact.png`](reference/p2z14-reference-contact.png)
- 裁剪坐标、尺寸和 SHA-256：[`reference/p2z14-reference-provenance.json`](reference/p2z14-reference-provenance.json)

| 裁剪 | 源图坐标 `(x1,y1,x2,y2)` | 用途 |
|---|---|---|
| `village-core` | `(1078,420,1428,770)` | 村庄核心构图、屋顶比例和院落密度。 |
| `south-row` | `(1052,552,1352,852)` | 南排房屋、檐口、墙面和入户路径。 |
| `east-gables` | `(1258,424,1478,644)` | 东侧山墙轮廓和屋顶坡度。 |
| `southwest-cottage` | `(1070,584,1250,764)` | 尽量紧凑的小屋与墙基关系。 |

**源图限制：** demo 为 1942×1214，单栋房屋在原始图中通常只有约 40–100 px。即使 180–350 px 的裁剪放大到 1024²，也缺少可核验的门窗、木构架和材质细节；模型会补画大量细节，因此不能把放大结果视为原始 demo 的高分辨率重建。

## 3. 生成记录

统一参数：1024×1024、batch 1、steps 30、CFG 6.0、`dpmpp_2m/karras`。完整字节数、SHA-256、服务文件名、参考图哈希和参数见 [`../../outputs/generation-records-house-p2z14.json`](../../outputs/generation-records-house-p2z14.json)；API workflow 见 `../../workflows/wf-house-*-p2z14-*.json`。

| 变体 | seed | denoise / Tile | ComfyUI prompt ID | SHA-256 前缀 | AI 初筛 |
|---|---:|---:|---|---|---|
| `cluster-core` | 20261401 | 0.50 / 0.68 | `40544176-f5a5-4582-8cd6-5c50d659805d` | `98c645a07342` | **CONDITIONAL PASS（聚落参考）**：整体角度、屋顶色彩、道路院落和密度连贯；仍是完整村庄场景，不是单体。 |
| `south-row-single` | 20261402 | 0.72 / 0.42 | `b0746905-0f6a-4a1d-b238-c06ac931cdb9` | `ce50a4399f3b` | **FAIL（单体抽取）**：岔路、多栋房屋、围栏和院落仍占满画面；主体不唯一。 |
| `east-gable-single` | 20261403 | 0.72 / 0.40 | `b175c6cc-a90e-4126-b086-98b9dcfab1d0` | `df4b5d10d732` | **FAIL（单体抽取）**：多个山墙、道路和树木保留；没有干净背景或单一轮廓。 |
| `southwest-cottage-single` | 20261404 | 0.76 / 0.34 | `06a46793-5569-465d-b983-349dba8894c0` | `504cd9919bf4` | **FAIL（单体抽取）**：虽提高重绘并降低 ControlNet，仍生成路口、邻屋和围栏；不能直接抠图。 |

## 4. 与既有实验的关系

- p2z8 已证明纯 SDXL 文本 prompt 会在“3/4 建筑 hero 插画”和“满幅屋面材质”之间摆动。
- p2z9–p2z12 程序化几何可控制 footprint、朝向、31° 立面、锚点和阴影，但手绘完成度不足。
- p2z14 进一步证明：在只有整张村庄 demo、没有精确房屋 mask/单体参考/专用建筑模型的情况下，Tile ControlNet 更擅长保持**聚落整体构图**，不会因为 prompt 中写了“single house”就稳定移除道路、邻屋和院落。

## 5. 下一步建议（PROPOSED，未执行）

1. **不要继续用同一全图 img2img/Tile 路线反复调 seed 来硬抽单体。** 本轮三个高重绘变体的失败模式一致，继续微调 prompt 的预期收益低。
2. 若继续 AI 辅助单体路线，需要先解决输入控制：
   - 人工或分割模型生成精确房屋 mask，再做局部 inpaint/背景替换；
   - 使用真正的单体 3/4 建筑参考图、专用建筑 LoRA 或许可可核验的模块化素材包；
   - 为每栋房屋单独定义落地锚点、阴影方向、尺度和朝向，而不是从村庄全景中自动抠取。
3. 若优先保证 p2z10 布局可接入，建议进入**统一视角/锚点/光照规范的手绘模块化建筑套件**：程序控制位置和 footprint，美术模块提供屋顶、墙面、门窗、基础和阴影；AI 图仅作氛围与材质参考。
4. 任何候选进入 Godot 前仍需去底、尺度归一、contact anchor、阴影、LOD、最大/缩小缩放检查、视觉/技术双审核和真人批准。

## 6. 复现命令

```powershell
python assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/harness/p2z14_prepare_references.py
python assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/harness/submit_house_p2z14.py
python assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/harness/p2z14_review_sheet.py
```

脚本对已存在的同名输出会跳过生成；如需重新跑同一 seed，应先移走旧输出或更换 seed/输出目录。
