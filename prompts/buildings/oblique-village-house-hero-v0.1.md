# MONSTER Oblique Village House Hero Prompt（G0 整屋预制件）

**Prompt ID：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO`
**Version：** `0.1.0`
**Status：** `DRAFT`——MAP-PILOT-05 G0 整屋预制件主候选；未经真人美术、技术或法务审核。

## 1. 目标与任务类型

- `task_type`：`sprite`（31° 整屋预制件候选，非最终透明精灵；SDXL Base 输出不直接带 alpha）
- 用途：按 `docs/art-direction/asset-production/building-production-granularity-v0.1.md` 的 G0 门禁，先冻结 1 栋最终画质的 hero house，再决定整屋变体扩产或模块化分支。
- 本提示词只负责产出**单栋完整房屋**的候选，不生成村庄全景、院落、道路或农田场景，不生成墙/角/窗/屋顶接口件。

## 2. 设计依据

- VIS-019 / AGENTS.md §3.1：立体对象采用约偏离垂直 31° 的 3/4 鸟瞰近正交口径，等效视线相对水平约 59°，屏幕上方为北；房屋需同时读出屋顶、朝南立面/墙体、落地接触点与统一光照阴影。
- VIS-006/007/009：普通人类村庄住宅，小型紧凑，不生成城堡、大教堂、庄园或地标。
- 人类建筑章节：木骨架+灰泥、石基、陶瓦/木瓦/茅草等材料可在同一村庄自然共存；构造合理、比例可信。
- demo 参考：`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/reference/demo/demo-handpainted-river-village.png`，仅作氛围、比例和手绘材质参考，不复制具体房屋像素。

## 3. 公共正向文本

```text
One single complete ordinary medieval-fantasy village farmhouse, isolated as the only subject, centered with clear empty margin around the whole building. Near-orthographic elevated three-quarter bird's-eye view about 31 degrees off vertical (equivalent sightline about 59 degrees above horizontal), north toward the top of the image; we clearly see the pitched roof, the south-facing wall with door and windows, the stone foundation, and a grounded contact at the base. Steep readable gable roof with hand-painted tiles or shingles, aged lime plaster and restrained timber framing on the walls, rough stone base, small dark recessed windows, plank door, optional short stone chimney. Hand-painted strategy-map illustration, coherent soft daylight from upper left, muted warm earth colors and desaturated greens, weathered but clean silhouette, believable roof-wall-foundation connections. Plain flat neutral mid-grey background with no scenery, no ground texture, no neighboring buildings; only a faint soft contact shadow directly under the wall base. Internal CANDIDATE hero-house reference, not a final cutout sprite.
```

## 4. 变体文本

### 4.1 `hero-plaster-tile`

```text
Timber-framed farmhouse with aged cream lime plaster infill, dark oak frame, steep weathered terracotta clay-tile gable roof, rough grey stone foundation, one plank door on the south facade, two small shuttered windows, a short stone chimney near the ridge. Compact two-bay cottage proportions, single storey with attic gable.
```

### 4.2 `hero-stone-shingle`

```text
Small rural stone farmhouse with roughly coursed grey-brown fieldstone walls, steep grey-brown wooden shingle gable roof, lighter stone quoins, one plank door, two small deep-set windows with wooden shutters, low stone chimney. Slightly longer low silhouette, same 31-degree elevated map angle and hand-painted material language.
```

### 4.3 `hero-timber-thatch`

```text
Compact timber-and-daub cottage with thick muted golden-brown thatched gable roof, rough plaster walls with visible timber posts, low stone foundation, small plank door, two tiny windows, no chimney or a very small smoke vent. Simple honest rural silhouette suitable for a small village, same camera angle and hand-painted map finish.
```

### 4.4 `hero-plaster-tile-wing`

```text
Same plaster-and-timber clay-tile farmhouse as the base design, with one small low single-slope lean-to annex attached to one side of the main facade, lower eave, stone base continuing underneath, tiny window in the annex. The annex silhouette reads clearly as a secondary volume, not a separate house.
```

## 5. 公共负向文本

```text
multiple houses, village panorama, town skyline, street scene, road network, courtyard, fence cluster, fields, river, mountains, forest background, large castle, cathedral, church tower, manor mansion, market square, big landmark, text, labels, numbers, watermark, signature, UI, border, frame, flat 90-degree roof-plan-only symbol, straight top-down orthographic plan, isometric diamond grid, 45-degree isometric camera, low-angle eye-level perspective, extreme wide-angle distortion, fisheye, 3D glossy render, plastic toy look, low-poly, pixel art, anime outline, oversaturated neon colors, glowing magic, melted roof tiles, impossible windows, floating walls, duplicated doors, broken roof geometry, tall multi-storey townhouse, glass or modern materials, cars, power lines, concrete, dense props covering the building, large trees blocking the facade
```

## 6. 待定生成参数（G0 首轮建议，非既成事实）

| 变体 | 建议 seed（仅计划，使用后以生成记录为准） | 尺寸 |
|---|---:|---|
| `hero-plaster-tile` | `20261501` | 1024×1024 |
| `hero-stone-shingle` | `20261502` | 1024×1024 |
| `hero-timber-thatch` | `20261503` | 1024×1024 |
| `hero-plaster-tile-wing` | `20261504` | 1024×1024 |

建议公共参数：SDXL Base `sd_xl_base_1.0.safetensors`、steps 30、CFG 6.0、`dpmpp_2m/karras`；是否使用参考裁剪/Tile ControlNet 强度在首次运行前另行记录；不使用 LoRA，除非单独登记参数与许可证。服务端地址沿用 `http://10.1.1.200:8188`，连接不可用时报告阻塞，不伪造生成记录。

## 7. G0 验收边界

- 只接受“单栋完整房屋 + 干净背景”的候选；出现多栋房屋、道路、院落或完整场景即按不合格处理。
- 通过项与失败项须逐张记录；与 demo 的同尺度对照、4x 局部放大、像素尺寸与 SHA-256 一并归档。
- 不修改 `manifests/assets.yaml`，不创建 Release，不推进 `approved`，不修改主游戏仓库。
- 即使 G0 通过，后续仍需去底、统一锚点、阴影层、Scale/LOD、Godot 接入与真人双审核。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | G0 整屋预制件首个 hero house 提示词；4 个材料/附属体变体。 |