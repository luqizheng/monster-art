# MONSTER Oblique Village House Hero Repaint Prompt（p2z25 40° 受控重绘）

**Prompt ID：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT`
**Version：** `0.2.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z25 结构底模受控重绘（建筑倾角 40°）；未经真人美术、技术或法务审核。

## 1. 目标与任务类型

- `task_type`：`sprite`（整屋预制件候选；img2img 低重绘，不是最终透明精灵）
- 本版本替代 v0.1.0 的 31° 视角口径：依据 2026-12-21 用户确认（VIS-019 / AGENTS.md §3.1），建筑（房屋）画面表现采用约 **40° 偏离垂直**（等效视线相对水平约 50°）的 3/4 鸟瞰近正交口径。底模改用 Godot harness `godot-harness-p2z24-hero-tilt40` 渲染的 40° 单栋房屋（比例沿用 p2z22：wall_h 26 / roof_h 26 / 34×24 / yaw 0.45；高墙、陡窄屋坡、可见山墙立面、石基、门窗、软接触影，中性纯灰底）。
- v0.1.0 在 31° 底模上的结论（p2z20）：视角/轮廓/灰底 PASS，手绘材质 FAIL；Tile ControlNet 高 denoise、水彩 LoRA、无 CN 高 denoise 均未改善。本版本保留受控 img2img 结构锁，并在正向文本中显式要求可见笔触与手绘颗粒、在负向文本中排除平涂/矢量色块/光滑 3D 着色。
- 仍是 CANDIDATE；不自动 `approved`，不创建 Release，不修改主游戏仓库。

## 2. 设计依据

- VIS-019 / AGENTS.md §3.1：建筑约偏离垂直 40° 的 3/4 鸟瞰近正交，屏幕上方为北；需读出屋顶、朝南立面/墙体、落地接触点与统一光影；树木/植被仍为 31°（是否统一为 40° 为 OPEN），本提示词只覆盖建筑。
- `docs/art-direction/asset-production/building-production-granularity-v0.1.md` G0 门禁与 `g0-hero-house-brief-v0.1.md` 验收清单。
- demo 参考：`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/reference/demo/demo-handpainted-river-village.png`，仅作手绘材质、比例和氛围参考。

## 3. 公共正向文本

```text
Keep the exact camera angle, building geometry, silhouette, footprint, roof planes, wall height, steep narrow roof pitch, gable wall, door and window positions, and the flat neutral grey background of the input image. The input is a near-orthographic 40-degree elevated three-quarter bird's-eye blockout of a single isolated medieval-fantasy farmhouse with north toward the top; do not change the viewpoint, do not add a horizon, sky, ground plane or scenery. Repaint only the building surface as a hand-painted strategy-map illustration: hand-painted roof tiles with individually brushed overlapping courses and mossy edge wear, aged lime plaster with visible brush strokes, pigment mottling and hairline cracks, restrained dark timber beams with hand-drawn grain, rough fieldstone foundation with individually painted stones, small dark recessed windows with painted wooden frames, hand-painted plank door, muted warm earth colors, soft daylight from upper left, visible gouache and watercolor brushwork, paper grain, subtle color variation, raw hand-drawn edges, clean readable silhouette at map scale. Avoid flat vector fills, smooth airbrushed gradients and glossy 3D render shading. Keep everything outside the building and its thin contact shadow a flat neutral mid-grey background.
```

## 4. 变体文本

### 4.1 `repaint-plaster-tile`

```text
Base: terracotta clay-tile gable roof, cream plaster walls with dark timber frame, grey stone foundation and short stone chimney. Repaint roof as weathered red-brown clay tiles with individual hand-brushed tile rows, chipped edges and mossy wear; plaster as aged warm off-white with visible brushwork, stains and cracks; timber as dark oak beams with brush-drawn grain; stone base as rough grey fieldstone.
```

### 4.2 `repaint-stone-shingle`

```text
Base: grey-brown wooden shingle roof, grey-brown wall palette, stone foundation. Repaint roof as weathered wooden shingles with hand-drawn grain and uneven overlapping boards; walls as rough coursed stone with warm grey-brown brushwork and mortar lines; keep door and windows dark recessed openings.
```

### 4.3 `repaint-timber-thatch`

```text
Base: muted golden-brown thatched roof, warm plaster and timber walls, stone foundation. Repaint roof as thick golden thatch with layered straw strokes, hand-drawn straw ends and soft irregular eave; walls as aged warm plaster with visible brush strokes and timber posts; foundation as rough painted stone.
```

### 4.4 `repaint-plaster-tile-wing`

```text
Base: plaster-and-timber clay-tile farmhouse with one lower single-slope lean-to annex attached to the front facade. Repaint the annex roof as matching hand-brushed terracotta tiles, the annex wall as painted plaster with stone base continuing underneath, keeping the annex silhouette and ground contact exactly as in the input.
```

## 5. 公共负向文本

```text
sky, clouds, sunset, landscape, horizon, trees, forest, grass field, road, path, fence, river, mountains, village, multiple houses, neighboring buildings, people, animals, text, labels, numbers, watermark, signature, frame, border, eye-level view, low-angle view, worm's-eye view, perspective distortion, fisheye, flat 90-degree roof-plan symbol, isometric diamond grid, 45-degree isometric camera, 3D glossy render, plastic toy look, low-poly, pixel art, anime outline, oversaturated neon colors, glowing magic, melted roof tiles, impossible windows, floating walls, duplicated doors, broken roof geometry, changed camera angle, changed building outline, altered footprint, extra buildings, extended ground plane, flat vector fill, solid flat color blocks, smooth airbrushed gradient, untextured surface, sterile CAD render
```

## 6. 生成参数（p2z25）

| 变体 | 底模（`godot-harness-p2z24-hero-tilt40/shots/`） | seed | denoise |
|---|---|---:|---:|
| `repaint-plaster-tile` | `hero-base-plaster-tile.png` | `20262501` | 0.62 |
| `repaint-stone-shingle` | `hero-base-stone-shingle.png` | `20262502` | 0.62 |
| `repaint-timber-thatch` | `hero-base-timber-thatch.png` | `20262503` | 0.62 |
| `repaint-plaster-tile-wing` | `hero-base-plaster-tile-wing.png` | `20262504` | 0.62 |

统一参数：SDXL Base `sd_xl_base_1.0.safetensors`、img2img、1024×1024、batch 1、steps 30、CFG 6.0、`dpmpp_2m/karras`、denoise 0.62；无 LoRA、无 ControlNet；底模由本仓库 Godot harness 实际渲染，SHA-256 与上传名写入生成记录。服务端当前无 depth/canny/lineart ControlNet、无可用 CLIPVision/StyleModel/IP-Adapter，故不启用风格 LoRA 或额外控制网。

## 7. 验收边界

- 以 `g0-hero-house-brief-v0.1.md` §4 的 G0 清单为准：单栋、40° 视角、构造合理、手绘完成度、背景可分离、尺度与锚点、记录完整。
- 若重绘后视角漂移、出现天空/地面/场景或以平视替换屋顶，直接判 FAIL 并记录。
- 不更新 `manifests/assets.yaml`，不创建 Release，不推进 `approved`。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | p2z20 首个“程序化 31° 底模 + img2img 受控重绘”提示词，4 个变体。 |
| 0.2.0 | DRAFT | 建筑倾角 31°→40°（用户 2026-12-21 确认），底模改用 p2z24 40° 渲染；正向文本显式要求手绘笔触/纸纹/颗粒并负向排除平涂与光滑 3D 着色；种子 20262501–20262504；提示词 ID 与版本策略不变。 |