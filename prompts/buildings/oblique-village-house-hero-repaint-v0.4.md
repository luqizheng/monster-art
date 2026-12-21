# MONSTER Oblique Village House Hero Repaint Prompt（p2z27 构图与结构锁定修订，40°）

**Prompt ID：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT`
**Version：** `0.4.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z27 参考图引导重绘第二版（在 v0.3.0 / p2z26 基础上锁定画面占比、墙面结构并保持纯灰背景，平台 `image_edit`，Seedream 5.5）；未经真人美术、技术或法务审核。

## 1. 目标与任务类型

- `task_type`：`sprite`（整屋预制件候选；参考图引导重绘，不是最终透明精灵）
- 起因：p2z26（v0.3.0）4/4 手绘材质达标、风格获用户认可（“非常好看”），但存在漂移：画面中建筑占比略放大、山墙新增外露木桁架/半木构框架、`stone-shingle` 墙体被改成通体毛石墙、`plaster-tile-wing` 披屋收窄。
- v0.4.0 保留 v0.3.0 的图 1（p2z24 40° 底模）+ 图 2（demo 手绘裁图）配置与工具适配层，只收紧提示词约束：① 保持图 1 中建筑的位置、大小与留白比例，不放大缩小移动；② 正面宽墙/右侧窄山墙比例不变；③ 只在图 1 已有墙面/屋面范围内画材质，不新增外露木桁架、半木构框架、柱子；④ `stone-shingle` 墙面保持灰褐抹灰墙，仅石基画毛石；⑤ `plaster-tile-wing` 披屋宽度/高度/坡向/位置与图 1 一致；⑥ 建筑与阴影外背景必须是与图 1 相同的纯中灰 RGB(127,127,127)（p2z27 `stone-shingle` 首轮因背景为 163,161,158 被判不合格并重出）。
- 仍是 CANDIDATE；不自动 `approved`，不创建 Release，不修改主游戏仓库。

## 2. 设计依据

- VIS-019 / AGENTS.md §3.1：建筑约偏离垂直 40° 的 3/4 鸟瞰近正交，屏幕上方为北；树木/植被仍为 31°（OPEN）。
- `docs/art-direction/asset-production/building-production-granularity-v0.1.md` G0 门禁与 `g0-hero-house-brief-v0.1.md` 验收清单。
- demo 参考：`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/reference/demo/demo-handpainted-river-village.png`，裁框 `(1035,470,1435,705)` 放大 3 倍。

## 3. 工具适配层（p2z27 实际使用）

| 项 | 值 |
|---|---|
| 工具 | 平台图像编辑工具 `image_edit`（多图参考编辑） |
| 模型版本 | `seedream_5.5` |
| 输入图 1（结构） | `harness/godot-harness-p2z24-hero-tilt40/shots/hero-base-<slug>.png`（1024×1024，灰底 0.5，40° 偏离垂直） |
| 输入图 2（风格） | `validation/buildings-p2z26-hero-repaint/p2z26-demo-style-ref-3x.png`（demo 裁框 3 倍放大，字节与 v0.3.0 所用一致） |
| 请求尺寸 | 1024×1024（1:1） |
| 输出尺寸 | 1536×1536（工具实际返回） |
| seed | 未暴露（记录留 `null`） |
| LoRA / ControlNet | 无 |

## 4. 公共正向意图（p2z27 实际提示词前缀）

```text
图1是建筑底模，图2仅提供手绘笔触与配色风格。严格按图1重绘：保持图1中房屋在画面里的位置、大小与留白比例完全相同，不放大、不缩小、不移动；保持图1的相机角度（约40°偏离垂直的3/4鸟瞰）、正面宽墙体与右侧窄山墙的比例、屋顶坡面与屋脊位置、墙体高度、门窗位置与落地接触阴影。只在图1已有的墙面和屋面范围内画材质，不要新增外露木桁架、半木构框架、柱子或任何新结构[...]。不要改变视角，不要添加天空、地平线、地面、道路、植被或其他建筑。手绘水彩水粉策略地图风格：[变体材质]。避免平涂矢量色块与光滑3D渲染。
```

## 5. 变体差异（实际中文提示词要点）

### 5.1 `repaint-plaster-tile`

```text
图1未画木构的墙面就保持纯灰泥抹灰。红陶瓦屋顶逐片手绘瓦片与磨损青苔边缘、做旧灰泥墙带可见笔触与裂纹、极少量深色木梁、粗糙毛石基座、深凹小窗与木板门。
```

### 5.2 `repaint-stone-shingle`

```text
墙面保持图1的灰褐色做旧抹灰墙与纯抹灰山墙，不要改成通体毛石墙……只在石基座上画毛石。灰褐色风化木瓦屋顶逐片排列带手绘木纹与高低错落、粗糙石基座、深色木质门窗与深凹小窗。建筑与接触阴影以外的背景必须是与图1完全相同的纯中灰色（RGB 127,127,127）平涂，不要纸纹、不要渐变、不要暗角、不要画布边框。
```

### 5.3 `repaint-timber-thatch`

```text
木柱与木梁仅在图1已有的位置加手绘木纹。厚实金黄茅草屋顶带层次草束笔触与蓬松不规则屋檐、做旧暖色灰泥墙带可见笔触、粗糙毛石基座、深凹小窗与木板门。
```

### 5.4 `repaint-plaster-tile-wing`

```text
前方披屋的宽度、高度、屋顶坡向、位置与图1完全一致对齐，不要收窄、缩小或移动披屋。主屋与披屋红陶瓦逐片手绘、做旧灰泥墙带可见笔触与裂纹、极少量深色木梁、粗糙毛石基座、深凹小窗与木板门，披屋墙面灰泥带石基。
```

## 6. 产物与记录

| 变体 | 底模 | 输出文件 |
|---|---|---|
| `repaint-plaster-tile` | `hero-base-plaster-tile.png` | `outputs/house-repaint-plaster-tile-p2z27-s5.5-1536.png` |
| `repaint-stone-shingle` | `hero-base-stone-shingle.png` | `outputs/house-repaint-stone-shingle-p2z27-s5.5-1536.png`（第二次生成；首轮背景非纯灰已弃用） |
| `repaint-timber-thatch` | `hero-base-timber-thatch.png` | `outputs/house-repaint-timber-thatch-p2z27-s5.5-1536.png` |
| `repaint-plaster-tile-wing` | `hero-base-plaster-tile-wing.png` | `outputs/house-repaint-plaster-tile-wing-p2z27-s5.5-1536.png` |

生成记录：[`outputs/generation-records-hero-repaint-p2z27.json`](../../assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/outputs/generation-records-hero-repaint-p2z27.json)（底模与风格参考 SHA-256、工具/模型版本、输出 SHA-256 与来源 URI；seed 留空）。验证归档见 `validation/buildings-p2z27-hero-repaint/`。

## 7. 验收边界

- 以 `g0-hero-house-brief-v0.1.md` §4 的 G0 清单为准：单栋、40° 视角、构造合理、手绘完成度、背景可分离、尺度与锚点、记录完整。
- 若重绘后视角漂移、出现天空/地面/场景或以平视替换屋顶，直接判 FAIL 并记录。
- 不更新 `manifests/assets.yaml`，不创建 Release，不推进 `approved`。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | p2z20 首个“程序化 31° 底模 + img2img 受控重绘”提示词（ComfyUI SDXL Base）。 |
| 0.2.0 | DRAFT | 建筑倾角 31°→40°（用户 2026-12-21 确认），底模改用 p2z24 40° 渲染；p2z25 结果 G0 FAIL（平涂）。 |
| 0.3.0 | DRAFT | 工具适配层改为参考图引导图像编辑（平台 `image_edit`，Seedream 5.5）：图 1 为 p2z24 40° 底模，图 2 为 demo 手绘裁图；p2z26 4/4 手绘材质达标，用户认可风格但指出构图/局部漂移。 |
| 0.4.0 | DRAFT | 锁定画面占比与位置、正面/山墙比例、仅在底模已有范围画材质（不新增木桁架/半木构/柱子）、stone-shingle 墙面保持抹灰、披屋尺寸对齐、背景必须纯中灰 (127,127,127)；p2z27 候选。 |