# MONSTER Oblique Village House Hero Repaint Prompt（p2z20 受控重绘）

**Prompt ID：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT`
**Version：** `0.1.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z20 结构底模受控重绘；未经真人美术、技术或法务审核。

## 1. 目标与任务类型

- `task_type`：`sprite`（整屋预制件候选；img2img 低重绘，不是最终透明精灵）
- 起因：p2z19 的纯文本 G0 候选全部 FAIL——SDXL Base 回落到平视/低机位故事书插画。p2z20 改为 **程序化 31° 底模 → img2img 受控重绘**：由 Godot harness `godot-harness-p2z20-hero-base` 渲染单栋 31° 房屋结构图（屋顶、南立面、侧墙、石基、门窗、接触影，中性纯灰底），作为 img2img 输入锁住视角与轮廓，再用低 denoise 补手绘材质。
- 仍是 CANDIDATE；不自动 `approved`，不创建 Release，不修改主游戏仓库。

## 2. 设计依据

- VIS-019 / AGENTS.md §3.1：约偏离垂直 31° 的 3/4 鸟瞰近正交，屏幕上方为北；需读出屋顶、朝南立面/墙体、落地接触点与统一光影。
- `docs/art-direction/asset-production/building-production-granularity-v0.1.md` G0 门禁与 `g0-hero-house-brief-v0.1.md` 验收清单。
- demo 参考：`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/reference/demo/demo-handpainted-river-village.png`，仅作手绘材质、比例和氛围参考。

## 3. 公共正向文本

```text
Keep the exact camera angle, building geometry, silhouette, footprint, roof planes, wall placement, door and window positions, and the flat neutral grey background of the input image. The input is a near-orthographic 31-degree elevated three-quarter bird's-eye blockout of a single isolated medieval-fantasy farmhouse with north toward the top; do not change the viewpoint, do not add a horizon, sky, ground plane or scenery. Repaint only the building surface with hand-painted strategy-map illustration: weathered roof tiles or shingles with readable courses, aged lime plaster, restrained dark timber beams, rough stone foundation, small dark recessed windows, plank door, muted warm earth colors, soft daylight from upper left, subtle hand-painted texture and brushwork, clean readable silhouette at map scale. Keep everything outside the building and its thin contact shadow a flat neutral mid-grey background.
```

## 4. 变体文本

### 4.1 `repaint-plaster-tile`

```text
Base: terracotta clay-tile gable roof, cream plaster walls with dark timber frame, grey stone foundation and short stone chimney. Repaint roof as weathered red-brown clay tiles with individual tile rows and mossy edge wear; plaster as aged warm off-white with subtle stains and cracks; timber as dark oak beams; stone base as rough grey fieldstone.
```

### 4.2 `repaint-stone-shingle`

```text
Base: grey-brown wooden shingle roof, grey-brown wall palette, stone foundation. Repaint roof as weathered wooden shingles with grain and uneven overlapping boards; walls as rough coursed stone with warm grey-brown variation; keep door and windows dark recessed openings.
```

### 4.3 `repaint-timber-thatch`

```text
Base: muted golden-brown thatched roof, warm plaster and timber walls, stone foundation. Repaint roof as thick golden thatch with layered straw strokes and soft irregular eave; walls as aged warm plaster with visible timber posts; foundation as rough stone.
```

### 4.4 `repaint-plaster-tile-wing`

```text
Base: plaster-and-timber clay-tile farmhouse with one lower single-slope lean-to annex attached to the front facade. Repaint the annex roof as matching terracotta tiles, the annex wall as plaster with stone base continuing underneath, keeping the annex silhouette and ground contact exactly as in the input.
```

## 5. 公共负向文本

```text
sky, clouds, sunset, landscape, horizon, trees, forest, grass field, road, path, fence, river, mountains, village, multiple houses, neighboring buildings, people, animals, text, labels, numbers, watermark, signature, frame, border, eye-level view, low-angle view, worm's-eye view, perspective distortion, fisheye, flat 90-degree roof-plan symbol, isometric diamond grid, 45-degree isometric camera, 3D glossy render, plastic toy look, low-poly, pixel art, anime outline, oversaturated neon colors, glowing magic, melted roof tiles, impossible windows, floating walls, duplicated doors, broken roof geometry, changed camera angle, changed building outline, altered footprint, extra buildings, extended ground plane
```

## 6. 首轮生成参数（p2z20）

| 变体 | 底模（`godot-harness-p2z20-hero-base/shots/`） | seed | denoise |
|---|---|---:|---:|
| `repaint-plaster-tile` | `hero-base-plaster-tile.png` | `20262001` | 0.62 |
| `repaint-stone-shingle` | `hero-base-stone-shingle.png` | `20262002` | 0.62 |
| `repaint-timber-thatch` | `hero-base-timber-thatch.png` | `20262003` | 0.62 |
| `repaint-plaster-tile-wing` | `hero-base-plaster-tile-wing.png` | `20262004` | 0.62 |

统一参数：SDXL Base `sd_xl_base_1.0.safetensors`、img2img、1024×1024、batch 1、steps 30、CFG 6.0、`dpmpp_2m/karras`、denoise 0.62；无 LoRA、无 ControlNet；底模由本仓库 Godot harness 实际渲染，SHA-256 与上传名写入生成记录。

## 7. 验收边界

- 以 `g0-hero-house-brief-v0.1.md` §4 的 G0 清单为准：单栋、31° 视角、构造合理、手绘完成度、背景可分离、尺度与锚点、记录完整。
- 若重绘后视角漂移、出现天空/地面/场景或以平视替换屋顶，直接判 FAIL 并记录。
- 不更新 `manifests/assets.yaml`，不创建 Release，不推进 `approved`。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | p2z20 首个“程序化 31° 底模 + img2img 受控重绘”提示词，4 个变体。 |