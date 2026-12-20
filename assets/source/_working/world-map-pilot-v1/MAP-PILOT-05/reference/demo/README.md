# MONSTER 世界地图 Demo 参考图

**状态：** 用户提供的内部视觉参考；不是已审核正式资产，不进入 `manifests/assets.yaml`，不构成发布或商用授权确认。

## 文件

| 归档文件 | 原始下载名 | SHA-256 | 说明 |
|---|---|---|---|
| [`demo-handpainted-river-village.png`](demo-handpainted-river-village.png) | `MONSTER游戏奇幻世界地图生成 (1).png` | `dce191fca0efcebb520f1f5e93e540eb5ead8f864ab3f3a488731842872d9ad0` | 手绘感河流、农田、林地与村庄斜俯视参考；用于配色、聚落密度、屋顶比例、立面和院落氛围讨论。 |
| [`demo-realistic-mountain-village.png`](demo-realistic-mountain-village.png) | `MONSTER游戏奇幻世界地图生成.png` | `7b7e0db4d4972fdcf21f1bdc6f12490a119328497b12acbc5687d3f4d7f4c63d` | 更写实的山地河谷聚落参考；仅作为备选视觉方向，尚未替代手绘基线。 |

尺寸均为 1942×1214。字节数、哈希、原始路径和首次入库提交见 [`demo-reference-provenance.json`](demo-reference-provenance.json)。

## 来源与权利限制

两张图均由用户作为 demo 提供，画面带有外部 AI 生成产品水印。当前只确认“用户提供给本项目作为内部参考”，未独立核验生成账号、商用许可、训练数据来源或再分发权利。因此：

- 不得把原图或其裁剪直接登记为 `approved` 游戏资产；
- 不得创建 Release 或复制到游戏仓库作为正式内容；
- 基于这些图的图生图/风格迁移候选仍需单独记录生成参数、模型许可和真人审核状态。

## 历史脚本说明

早期 M1/p2z 归档脚本中存在 `C:\Users\leo\Desktop\MONSTER游戏奇幻世界地图生成 (1).png` 的本机绝对路径，并在文件不存在时跳过 demo 裁剪。本次只整理仓库内归档位置和来源记录，没有批量改写这些历史脚本；复现旧对照图时可将上述归档文件临时放到脚本期望路径，或在新脚本中改用本目录的相对路径。
