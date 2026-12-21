# MONSTER Oblique Village House Reference Prompt

**Prompt ID：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-REFERENCE`
**Version：** `0.1.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z14 参考图约束建筑探针；未经真人美术、技术或法务审核。

## 1. 实验目标

p2z8 的纯文本正俯视房屋探针在“透视英雄建筑”和“满幅屋面材质”之间摆动；p2z9–p2z12 的程序化房屋可验证布局、比例、朝向和 31° 立面结构，但手绘材质、院落细节和整体完成度不足。p2z14 回到用户提供的 demo 裁剪，用 SDXL Base + Tile ControlNet 测试两条最小分支：

1. 低重绘保留紧凑村庄构图，验证整体聚落风格和屋顶比例；
2. 高重绘 + 较低结构约束，尝试把紧凑裁剪重组为单栋/少栋房屋表现。

本轮输出仍是**完整场景候选图**，不是透明底单体精灵，不直接登记为 `approved` 资产，也不直接复制进 Godot 主工程。

## 2. 设计依据

- VIS-019：地形、道路、农田、水系、mask、碰撞和模拟 footprint 保持 2D 正俯视数据；房屋等立体对象采用约偏离垂直 31°、等效视线相对水平约 59° 的近正交 3/4 鸟瞰表现，屏幕上方为北。
- VIS-006/007/009：普通人类村庄建筑，小型紧凑，不生成城堡、大教堂或巨型庄园。
- 人类建筑章节：木石混合、灰泥墙、石基、陶瓦/木瓦/茅草等材料可在同一村庄自然共存；院落、围栏、路径和附属设施应自然但不要求每户全套。
- 参考图来自用户提供的 demo；其 AI 生成水印、训练数据、商用和再分发权利未独立核验，只能作为内部候选参考。

## 3. 公共正向文本

```text
Use the supplied reference crop only as a visual target for camera angle, roof pitch, hand-painted material language, muted color palette, house scale and rural atmosphere. The camera is a near-orthographic elevated three-quarter bird's-eye view about 31 degrees off vertical, with north toward the top of the image. Ordinary medieval-fantasy farmhouses have steep readable gable roofs, weathered red clay, grey-brown shingle or muted thatch, rough stone foundations, aged lime plaster, restrained timber framing, small dark windows and plank doors. Grounded hand-painted strategy-map art, coherent soft daylight, natural contact shadows, believable roof-wall-foundation connections, muted greens and warm earth colors, lived-in but clean silhouettes. This is an internal CANDIDATE concept probe, not a final cutout sprite.
```

## 4. 变体文本

### 4.1 `cluster-core`

```text
Preserve the compact village-core composition, curved packed-earth lanes, low fences, small yards and relative house scale from the reference. Refine the houses into structurally coherent small farmhouses with steep roofs, visible south-facing plaster or timber walls, stone bases, doors, windows and connected yards. Keep the same elevated 31-degree hand-painted map illustration language. Do not add a river, mountains, large fields, a castle, a town square, a cathedral or a new large landmark. No text, labels, UI or watermark.
```

### 4.2 `south-row-single`

```text
Recompose the south-row reference around one modest detached farmhouse as the main subject, preserving its roof pitch, material palette and 31-degree map angle. Show the complete roof, one readable long facade, stone foundation, door, a few windows and a grounded contact shadow. A short entrance path and at most one low fence segment are allowed; simplify neighboring buildings into quiet grass, low shrubs or partial fence rather than a dense village panorama. Do not add fields, river, mountains, castle or town square. No text, labels, UI or watermark.
```

### 4.3 `east-gable-single`

```text
Use the eastern gable shapes and weathered roof materials as the design reference for one compact gabled farmhouse. The complete building should read clearly from the same elevated near-orthographic 31-degree angle, with gable roof planes, a visible south or east wall, rough base, small windows, plank door and soft contact shadow. Keep the immediate ground quiet and uncluttered; remove extra houses, road junctions and dense yard props. Do not add a castle, church, manor, river or mountain panorama. No text, labels, UI or watermark.
```

### 4.4 `southwest-cottage-single`

```text
Focus on one small southwest cottage and its immediate roof-wall-foundation relationship. Preserve the demo's understated rural proportions and hand-painted texture, but simplify the roads, fences and neighboring roofs into a sparse grassy setting. The output may retain a short path or fence fragment, yet the single cottage silhouette and grounded base must remain dominant and readable at strategy-map scale. No village panorama, multiple prominent houses, fields, river, mountains, text or watermark.
```

## 5. 公共负向文本

```text
text, labels, numbers, watermark, signature, UI, border, frame, screenshot artifacts, modern objects, cars, power lines, concrete, glass skyscrapers, castle, cathedral, manor mansion, large landmark, glowing magic effects, cartoon chibi proportions, plastic toy render, glossy 3D render, low-poly, pixel art, anime outline, oversaturated neon colors, distorted roof geometry, melted tiles, impossible windows, floating walls, duplicated doors, broken perspective, isometric grid, exact 90-degree roof-plan-only symbol, dense crowd, large monsters, one giant hero building dominating the frame
```

## 6. 生成参数（p2z14 首轮）

| 变体 | 参考裁剪 | seed | denoise | Tile ControlNet strength |
|---|---|---:|---:|---:|
| `cluster-core` | `ref-village-core-1024.png` | `20261401` | 0.50 | 0.68 |
| `south-row-single` | `ref-south-row-1024.png` | `20261402` | 0.72 | 0.42 |
| `east-gable-single` | `ref-east-gables-1024.png` | `20261403` | 0.72 | 0.40 |
| `southwest-cottage-single` | `ref-southwest-cottage-1024.png` | `20261404` | 0.76 | 0.34 |

统一参数：1024×1024、batch 1、steps 30、CFG 6.0、`dpmpp_2m/karras`；Checkpoint `sd_xl_base_1.0.safetensors`；ControlNet `SDXL/controlnet-tile-sdxl-1.0/diffusion_pytorch_model.safetensors`；不使用 LoRA。

## 7. 验收边界

- 若仍生成多房屋、道路交叉口或完整院落场景，只能判定为聚落氛围/结构参考，不能称为单体精灵。
- 即使背景简化成功，也仍需后续去底、统一锚点、阴影、尺度、LOD、Godot 接入和真人双审核；本轮不执行这些步骤。
- 不更新 `manifests/assets.yaml`，不创建 Release，不修改主游戏仓库。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | p2z14 首个参考图约束版本；区分低重绘聚落整体与高重绘单体简化探针。 |
