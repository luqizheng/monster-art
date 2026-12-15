# MONSTER-GRASSLAND-GROUND-TEXTURE v2.0.0

- **ID**：`MONSTER-GRASSLAND-GROUND-TEXTURE`
- **版本**：2.0.0（major：视觉方向改变——从写实草地摄影感转为风格化手绘地形贴图，见版本记录）
- **状态**：`DRAFT`——方向修正任务发起人提供的基础文本；三档密度候选待真人选定美术方向后才可升级。
- **类型**：asset_prompt（环境/地表贴图）
- **首次使用**：MAP-PILOT-03（V0.2 风格修正轮，2026-12-14）
- **参考依据**：
  - docs/art-direction/art-bible-v0.1.md
  - docs/art-direction/chapters/5.22-5.31-village-life-ecology-and-natural-environment.md
  - docs/decisions/visual-decisions.md（VIS-017：世界地图纯 2D 正上方 Top-down——与正交俯视要求一致）

## 用途

生成正交俯视、风格化手绘、可平铺的策略游戏草地地表贴图（非写实植物摄影、非场景插画）。

## 核心正向提示词（任务发起人提供，逐字）

```text
stylized medieval fantasy strategy game grassland terrain texture, hand painted game environment texture, top down orthographic view, flat ground surface, cohesive green grassland surface, simplified small grass details, short stylized grass tufts, soft organic shapes, subtle variation of green tones, balanced visual density, smooth painterly texture, soft color transitions, consistent grass coverage, clean readable terrain, artistic game asset, uniform diffuse lighting, seamless tileable texture
```

## 核心负向提示词（任务发起人提供，逐字）

```text
photorealistic, macro photography, realistic grass photography, extreme close up, individual long grass blades, sharp thin grass leaves, highly detailed botanical photography, glossy leaves, excessive contrast, dramatic shadows, directional sunlight, dark black gaps, dense tangled grass, foreground plants, landscape, horizon, sky, perspective, isometric view, buildings, trees, flowers, rocks, characters, animals, text, watermark, borders
```

## 工具适配层（SDXL/ComfyUI，MAP-PILOT-03 实测记录）

**适配层只做格式/先验压制，不改变视觉事实。** 实测发现：核心正向文本在 SDXL Base 上会被"strategy game + top down"先验带偏为整张游戏地图场景（树木/河流/路径）。以下增补用于压回纯地表贴图，属必要适配：

- 正向前置：`flat seamless tileable grass texture filling the entire frame, single flat surface`
- 正向后置：`, ground texture only, pure grass surface, uniform ground coverage, no perspective, no horizon, flat 2D texture, evenly lit flat surface, texture fills frame edge to edge, no scene, not a landscape, not a diorama`
- 负向后置：`, trees, rivers, water, lakes, ponds, paths, roads, stones, boulders, cliffs, ruins, bushes, props, objects, game map scene, world map, scene illustration, farmland, crop fields, field patches, stone slabs, pavement, tiles, grid pattern, diagonal view, angled view, tilted perspective, depth, diorama, miniature terrain, terrain relief, elevation changes, crater, arena, sunken field, earth banks, mounds, terracing, island, vignette, frame edges, crop marks`

### 密度三档变体（候选 A/B/C 的实际增量，逐字）

| 档位 | 额外正向（A 档为前置+后置） | 额外负向 |
|---|---|---|
| A 简化 | 前置 `flat green grass surface with some scattered hand painted grass tufts and small blade accents, `；后置 `, light grass detail, large calm green areas, varied grass stroke directions, organic non-uniform pattern` | `, dense grass strokes, allover busy pattern, uniform stroke flow, striped texture, busy texture, high detail` |
| B 标准 | 无（核心+适配层） | 无 |
| C 丰富 | `, denser visible short grass tufts, richer variation between several green shades, lively hand painted surface, more small grass details, varied grass stroke directions, organic non-uniform pattern` | `, empty pale background, sparse surface, monochrome flatness, uniform stroke flow, striped texture` |
| D 混合（A 基础+适量 B 细节，2026-12-15） | 同 A 逐字，唯一增量：后置中 `large calm green areas` → `large calm green areas with a few scattered crisp grass blade accents` | 同 A 逐字（不变） |
| F 世界尺度（2026-12-15，待评） | A 前置 `flat green grass surface with large calm green areas, ` + 任务原文 World-Scale 正向全文 + 适配层后置 + 反线性特征句 `, smooth uniform painted surface, flat solid color fields with only soft cloudy tonal variation, no linear features, no veins, no cracks, no grooves` | A 负向 + 任务原文 World-Scale 负向全文 + 适配层负向后置 + `, line art, cracks, veins, healed fissures, grooves, embossed relief, bas-relief, path network, winding lines, river banks, contour lines, topographic lines, map lines, embroidery pattern, marbling, ink lines` |

| G 世界尺度手绘（2026-12-15，待评，MAP-PILOT-04） | 用「材质样本」语汇替代地图语汇：`Seamless tileable grass ground material texture, flat ground surface sample, material swatch.` + 正交俯视 + 亮草绿基色（`bright fresh grass green base with soft yellow green and light olive variation`）+ `the whole square reads as one large continuous grassland surface seen from very high altitude` + 画笔感句（`irregular short and long brush marks with varied directions, soft pigment layering`）+ `Flat material texture only, not a scene, not a landscape painting, not a map illustration.` | 任务 G V1 负向全文 + 适配层负向后置 + `, scenery, landscape painting, illustration, concept art, game map, map illustration, ... terrain with objects, trees, tree canopy, ... dirt paths, roads, trails, water, rivers, lakes, ponds, ... sage grey, dull grey green, olive brown, khaki, muddy tone, uniform diagonal stroke flow, brushed metal, velvet, fabric weave, plastic surface` | 任务原文逐字不可用（4/4 场景），见下方 G 档记录 |

**F 档实测记录（MAP-PILOT-03 续轮，2026-12-15，seed 20261220 复用 A）**：① 任务原文逐字单独不足——"world map / strategy" 先验直接长出森林块、道路与丘陵台地（reject）；② 仅加适配层得到平坦绿地，但出现蜿蜒裂缝/道路状线性纹（reject）；③ 再加反线性特征正向句与裂缝/血管/路径负向清单后成立，输出为连续草绿地表、无可辨识草叶，无线性纹与物件。代价是表面质感转向「平滑噪声」，手绘笔触感弱于 A，属未解决限制。详见 [MAP-PILOT-03 README](../assets/source/_working/world-map-pilot-v1/MAP-PILOT-03/README.md)。

**G 档实测记录（MAP-PILOT-04，2026-12-15，seed 20261231/32/33/34 四个独立）**：同一组 seed 跑四轮，差异只归因于提示词。① 任务原文逐字 → 4/4 回退成世界地图场景（树丛、土路、水塘）；② 仅加适配层 → 平坦材质成立但色调落成灰橄榄/鼠尾草绿、单向笔触流，偏离 A/F 亮草绿；③ 把色调改回 bright grass green → 4/4 重新长出树木、溪流、岩石，说明「亮绿 + 手绘地图」在 SDXL Base 上强耦合到场景先验；④ 主体改为材质样本语汇（material swatch / `not a scene, not a landscape painting, not a map illustration`）+ 负向追加 scenery/illustration/灰橄榄/单向笔触 → 4/4 成立：连续亮草绿、无可辨识草叶、无物件。结论：**要同时保住亮草绿与「非场景」，提示词主体必须是材质样本，画笔感只能以从属修饰出现**。详见 [MAP-PILOT-04 README](../../assets/source/_working/world-map-pilot-v1/MAP-PILOT-04/README.md)。

**D 档实测记录（MAP-PILOT-03 续轮，2026-12-15）**：草叶词一旦出现，"scattered/calm" 类限定词压不住满铺先验（v1 `visible short hand painted grass strokes...`、v2 `a few crisp...blade accents scattered over...` 两度满铺被拒）；成立措辞是把平静绿场放在主语位、草叶作从属修饰（`large calm green areas with a few scattered crisp grass blade accents`），并复用 A 的种子锚定构图。D 平铺指标与 A 同级（H 2.12 / V 3.24 vs A 2.22 / 2.98），无写实感回归。详见 [MAP-PILOT-03 README](../assets/source/_working/world-map-pilot-v1/MAP-PILOT-03/README.md)。

### 基准参数

| 参数 | 值 |
|---|---|
| 分辨率 / Batch | 1024×1024 / 1（本轮不做放大） |
| Steps / CFG | 28 / 6.5 |
| Sampler / Scheduler | dpmpp_2m / karras，denoise 1.0 |
| Seeds | A=20261220，B=20261221，C=20261222，D=20261220（复用 A 种子改提示词，锚定构图；各自固定，可复现），F=20261220（同 A，隔离提示词变量），G=20261231/20261232/20261233/20261234（四个独立 seed，各 1 张） |
| ControlNet Tile | 本轮不使用 |

## 已知限制（MAP-PILOT-03 实测）

1. B/C 档描线笔触呈竖向流，平铺验收竖向接缝比高（V ratio 6.6 / 8.5）；已加入"varied stroke directions"缓解，彻底解决需后续无缝化 pass（MAP-PILOT-02 的 offset+inpaint 方案）。
2. 密度控制词对 SDXL 先验压制有限，A 档曾两度过密/过空；实际使用需按三档后缀微调。

## 版本记录

- 2.1.0（2026-12-15）：新增 D/F/G 三个世界尺度与手绘变体行及实测记录（MAP-PILOT-03 续轮、MAP-PILOT-04）；核心正/负向原文与 2.0.0 一致，未改变既有档位语义。
- 2.0.0（2026-12-14）：视觉方向 major 变更——去写实摄影化，转风格化手绘；新增适配层与密度三档变体记录。1.0.0 保留不变（见 grassland-ground-texture-v1.md）。
