# MONSTER Oblique Village House Hero Shadowless Prompt（去烘焙地面投影修订，40°）

**Prompt ID：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-SHADOWLESS`
**Version：** `0.1.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z29 去烘焙地面投影编辑提示词（平台 `image_edit`，Seedream 5.5）；未经真人美术、技术或法务审核。

## 1. 目标与任务类型

- `task_type`：`sprite`（整屋预制件候选的去影版；仍为纯灰底 RGB，不是最终透明精灵）
- 起因：用户在 2026-12-21 明确选择“**引擎程序绘制阴影**”，要求房屋精灵不再把地面投影烘焙进贴图，改由 Godot 引擎按统一光向程序绘制。
- 本提示词对 p2z27（v0.4.0）四张候选做最小编辑：只去掉房屋右侧和下方的整片地面投影/阴影，房屋本体（屋顶材质、墙体、门窗、石基、烟囱、造型、配色、在画面中的位置和大小）必须与输入完全一致，不做任何重绘或改动；移除阴影后的区域及其余背景全部为均匀纯中灰 RGB(127,127,127)。
- 仍是 CANDIDATE；不自动 `approved`，不创建 Release，不修改主游戏仓库。

## 2. 设计依据

- AGENTS.md §3.1：建筑约偏离垂直 40° 的 3/4 鸟瞰近正交；阴影由引擎程序计算而非烘焙在精灵图中（树影口径延伸至建筑，2026-12-21 用户选择）。
- `docs/art-direction/asset-production/building-production-granularity-v0.1.md` G0 门禁与 `g0-hero-house-brief-v0.1.md` 验收清单。
- 输入：p2z27 四张候选 `outputs/house-repaint-<slug>-p2z27-s5.5-1536.png`（背景 RGB(127,127,127)）。

## 3. 工具适配层（p2z29 实际使用）

| 项 | 值 |
|---|---|
| 工具 | 平台图像编辑工具 `image_edit` |
| 模型版本 | `seedream_5.5` |
| 输入图 1 | 对应的 p2z27 候选（1536×1536，纯中灰底） |
| 请求尺寸 | 1024×1024（1:1） |
| 输出尺寸 | 1536×1536（工具实际返回） |
| seed | 未暴露（记录留 `null`） |
| LoRA / ControlNet | 无 |

## 4. 变体提示词要点（实际中文提示词）

### 4.1 `shadowless-plaster-tile`

```text
图1是一栋手绘风格乡村房屋，背景为纯中灰RGB(127,127,127)，房屋右侧和下方有画上去的灰色地面投影。请只去掉房屋右侧和下方的整片地面投影与阴影，让房屋本体直接落地、边缘清晰；房屋本体（屋顶材质、墙体、门窗、石基、烟囱、造型、配色、在画面中的位置和大小）必须与图1完全一致，不做任何重绘或改动；移除阴影后的区域以及其余背景全部为均匀的纯中灰RGB(127,127,127)，不要新增任何阴影、地面、光晕或渐变。
```

### 4.2 `shadowless-stone-shingle`

```text
图1是一栋手绘风格乡村房屋，背景为纯中灰RGB(127,127,127)，房屋右侧和下方有画上去的深灰色地面投影。请只去掉房屋右侧和下方的整片地面投影与阴影，让房屋本体直接落地、边缘清晰；房屋本体（木瓦屋顶、抹灰墙、石基、门窗、烟囱、造型、配色、在画面中的位置和大小）必须与图1完全一致，不做任何重绘或改动；移除阴影后的区域以及其余背景全部为均匀的纯中灰RGB(127,127,127)，不要新增任何阴影、地面、光晕或渐变。
```

### 4.3 `shadowless-timber-thatch`

```text
图1是一栋手绘风格乡村茅草屋，背景为纯中灰RGB(127,127,127)，房屋右侧和下方有画上去的灰色地面投影。请只去掉房屋右侧和下方的整片地面投影与阴影，让房屋本体直接落地、边缘清晰；房屋本体（茅草屋顶、灰泥墙、石基、门窗、烟囱、造型、配色、在画面中的位置和大小）必须与图1完全一致，不做任何重绘或改动；移除阴影后的区域以及其余背景全部为均匀的纯中灰RGB(127,127,127)，不要新增任何阴影、地面、光晕或渐变。
```

### 4.4 `shadowless-plaster-tile-wing`

```text
图1是一栋带小披屋的手绘风格乡村房屋，背景为纯中灰RGB(127,127,127)，房屋右侧和下方有画上去的灰色地面投影。请只去掉房屋右侧和下方的整片地面投影与阴影，让房屋本体直接落地、边缘清晰；房屋本体（红瓦屋顶、披屋、灰泥墙、石基、门窗、烟囱、造型、配色、在画面中的位置和大小）必须与图1完全一致，不做任何重绘或改动；移除阴影后的区域以及其余背景全部为均匀的纯中灰RGB(127,127,127)，不要新增任何阴影、地面、光晕或渐变。
```

## 5. 产物与记录

| 变体 | 输入（p2z27） | 输出文件 |
|---|---|---|
| `shadowless-plaster-tile` | `outputs/house-repaint-plaster-tile-p2z27-s5.5-1536.png` | `outputs/house-shadowless-plaster-tile-p2z29a-s5.5-1536.png` |
| `shadowless-stone-shingle` | `outputs/house-repaint-stone-shingle-p2z27-s5.5-1536.png` | `outputs/house-shadowless-stone-shingle-p2z29a-s5.5-1536.png` |
| `shadowless-timber-thatch` | `outputs/house-repaint-timber-thatch-p2z27-s5.5-1536.png` | `outputs/house-shadowless-timber-thatch-p2z29a-s5.5-1536.png` |
| `shadowless-plaster-tile-wing` | `outputs/house-repaint-plaster-tile-wing-p2z27-s5.5-1536.png` | `outputs/house-shadowless-plaster-tile-wing-p2z29a-s5.5-1536.png` |

生成记录：[`outputs/generation-records-hero-shadowless-p2z29.json`](../../assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/outputs/generation-records-hero-shadowless-p2z29.json)。验证归档见 `validation/buildings-p2z29-hero-engine-shadow/`。

## 6. 验收边界

- 输入与输出的非背景包围盒左上角必须一致（保证位置不漂移），背景角点必须为 (127,127,127)。
- 房屋本体不得出现重绘漂移；若输出改动建筑本体或新增阴影，直接判 FAIL 并记录。
- 不更新 `manifests/assets.yaml`，不创建 Release，不推进 `approved`。

## 7. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | 首个去烘焙阴影提示词：去地面投影 + 纯中灰背景 + 本体零改动；p2z29a 候选。 |