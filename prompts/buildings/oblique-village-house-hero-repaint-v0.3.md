# MONSTER Oblique Village House Hero Repaint Prompt（p2z26 参考图引导图像编辑重绘，40°）

**Prompt ID：** `MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-REPAINT`
**Version：** `0.3.0`
**Status：** `DRAFT`——MAP-PILOT-05 p2z26 参考图引导重绘（建筑 40° 底模 + demo 手绘风格参考图，经平台图像编辑工具 Seedream 5.5）；未经真人美术、技术或法务审核。

## 1. 目标与任务类型

- `task_type`：`sprite`（整屋预制件候选；参考图引导重绘，不是最终透明精灵）
- 起因：p2z20（31°）与 p2z25（40°）使用本机 ComfyUI 的 SDXL Base img2img（含 Tile ControlNet / 水彩 LoRA 探索）均判 G0 FAIL——结构可锁但手绘材质始终平涂，提高 denoise 则漂移成矢量/光滑 3D。本版本改走**多图参考编辑**：图 1 为 p2z24 渲染的 40° 结构底模（锁相机角度、轮廓、比例、灰底），图 2 为 demo 村庄核心区域裁图（锁手绘水彩水粉笔触与配色），由平台图像编辑工具在保持图 1 结构的前提下按图 2 风格重绘表面。
- v0.2.0 的 40° 口径、正向/负向意图与本版本一致；本版本只更换工具适配层（供应商可替换，见 AGENTS.md §6）：由 ComfyUI/SDXL img2img 改为参考图引导图像编辑。
- 仍是 CANDIDATE；不自动 `approved`，不创建 Release，不修改主游戏仓库。

## 2. 设计依据

- VIS-019 / AGENTS.md §3.1：建筑约偏离垂直 40° 的 3/4 鸟瞰近正交，屏幕上方为北；需读出屋顶、朝南立面/墙体、落地接触点与统一光影；树木/植被仍为 31°（是否统一为 40° 为 OPEN），本提示词只覆盖建筑。
- `docs/art-direction/asset-production/building-production-granularity-v0.1.md` G0 门禁与 `g0-hero-house-brief-v0.1.md` 验收清单。
- demo 参考：`assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/reference/demo/demo-handpainted-river-village.png`（1942×1214），风格参考裁框 `(1035,470,1435,705)` 放大 3 倍为 1200×705。

## 3. 工具适配层（p2z26 实际使用）

| 项 | 值 |
|---|---|
| 工具 | 平台图像编辑工具 `image_edit`（多图参考编辑） |
| 模型版本 | `seedream_5.5` |
| 输入图 1（结构） | `harness/godot-harness-p2z24-hero-tilt40/shots/hero-base-<slug>.png`（1024×1024，灰底 0.5，40° 偏离垂直） |
| 输入图 2（风格） | `validation/buildings-p2z26-hero-repaint/p2z26-demo-style-ref-3x.png`（demo 裁框 `(1035,470,1435,705)` 放大 3 倍） |
| 请求尺寸 | 1024×1024（1:1，保持底模比例） |
| 输出尺寸 | 1536×1536（工具实际返回） |
| seed | 未暴露（工具不提供 seed 参数，记录留空） |
| LoRA / ControlNet | 无（平台工具内置管线） |

## 4. 公共正向意图（写入每个变体的提示词前缀）

```text
图1是建筑底模，图2是手绘风格参考。严格保持图1中房屋的相机角度（约40°偏离垂直的3/4鸟瞰）、轮廓、体块、屋顶坡面与屋脊位置、山墙、墙体高度、门窗位置与落地接触阴影，以及建筑外的纯中性灰背景不变；不要改变视角，不要添加天空、地平线、地面、道路、植被或其他建筑。仅重绘房屋表面为图2那种手绘水彩水粉策略地图插画风格
```

## 5. 变体文本（实际提交给工具的中文提示词）

### 5.1 `repaint-plaster-tile`

```text
红陶瓦屋顶逐片手绘瓦片与磨损青苔边缘、做旧灰泥墙带可见笔触与裂纹、深色木梁、粗糙毛石基座、深凹小窗与木板门，柔和左上日光，暖调低饱和土色，清晰可读的轮廓，保留手绘笔触与纸纹颗粒；避免平涂矢量色块与光滑3D渲染。
```

### 5.2 `repaint-stone-shingle`

```text
灰褐色风化木瓦屋顶逐片排列带木纹与高低错落、粗砌毛石墙面、深色木质门窗与深凹小窗、粗糙石基座，柔和左上日光，暖调低饱和土色，清晰可读的轮廓，保留手绘笔触与纸纹颗粒；避免平涂矢量色块与光滑3D渲染。
```

### 5.3 `repaint-timber-thatch`

```text
厚实金黄茅草屋顶带层次草束笔触与蓬松不规则屋檐、做旧暖色灰泥墙带可见笔触与深色木柱、粗糙毛石基座、深凹小窗与木板门，柔和左上日光，暖调低饱和土色，清晰可读的轮廓，保留手绘笔触与纸纹颗粒；避免平涂矢量色块与光滑3D渲染。
```

### 5.4 `repaint-plaster-tile-wing`

```text
红陶瓦逐片手绘、做旧灰泥墙带可见笔触与裂纹、深色木梁、粗糙毛石基座、深凹小窗与木板门，披屋瓦面与主屋一致、披屋墙面灰泥带石基，柔和左上日光，暖调低饱和土色，清晰可读的轮廓，保留手绘笔触与纸纹颗粒；避免平涂矢量色块与光滑3D渲染。
```

（5.4 前缀中“主屋与前方披屋的轮廓”替代“轮廓”，其余相同。）

## 6. 产物与记录

| 变体 | 底模 | 输出文件 |
|---|---|---|
| `repaint-plaster-tile` | `hero-base-plaster-tile.png` | `outputs/house-repaint-plaster-tile-p2z26-s5.5-1536.png` |
| `repaint-stone-shingle` | `hero-base-stone-shingle.png` | `outputs/house-repaint-stone-shingle-p2z26-s5.5-1536.png` |
| `repaint-timber-thatch` | `hero-base-timber-thatch.png` | `outputs/house-repaint-timber-thatch-p2z26-s5.5-1536.png` |
| `repaint-plaster-tile-wing` | `hero-base-plaster-tile-wing.png` | `outputs/house-repaint-plaster-tile-wing-p2z26-s5.5-1536.png` |

生成记录：[`outputs/generation-records-hero-repaint-p2z26.json`](../../assets/source/_working/world-map-pilot-v1/MAP-PILOT-05/outputs/generation-records-hero-repaint-p2z26.json)（含底模与风格参考 SHA-256、工具/模型版本、输出 SHA-256 与来源 URI；seed 留空）。验证归档见 `validation/buildings-p2z26-hero-repaint/`。

## 7. 验收边界

- 以 `g0-hero-house-brief-v0.1.md` §4 的 G0 清单为准：单栋、40° 视角、构造合理、手绘完成度、背景可分离、尺度与锚点、记录完整。
- 若重绘后视角漂移、出现天空/地面/场景或以平视替换屋顶，直接判 FAIL 并记录。
- 不更新 `manifests/assets.yaml`，不创建 Release，不推进 `approved`。

## 8. 变更记录

| Version | Status | Change |
|---|---|---|
| 0.1.0 | DRAFT | p2z20 首个“程序化 31° 底模 + img2img 受控重绘”提示词，4 个变体（ComfyUI SDXL Base）。 |
| 0.2.0 | DRAFT | 建筑倾角 31°→40°（用户 2026-12-21 确认），底模改用 p2z24 40° 渲染；加强手绘笔触措辞；p2z25 结果 G0 FAIL（平涂）。 |
| 0.3.0 | DRAFT | 工具适配层改为参考图引导图像编辑（平台 `image_edit`，Seedream 5.5）：图 1 为 p2z24 40° 底模，图 2 为 demo 手绘风格裁图；4 个变体中文提示词；p2z26 候选。 |