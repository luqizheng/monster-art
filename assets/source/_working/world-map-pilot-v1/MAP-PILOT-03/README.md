# MAP-PILOT-03 — 草地地表贴图风格修正轮（Grassland Texture V0.2 Style Candidates）

状态：**候选稿（CANDIDATE），未经过任何真人视觉审核，禁止进入正式资产或游戏交付。本轮交付三档密度候选，等待人工选择美术方向。**

接续 [MAP-PILOT-02](../MAP-PILOT-02/)：该轮产出的草地贴图偏向写实宏观草叶摄影，不符合策略经营游戏方向。本轮只调整生成方向（不换模型、不动基础设施），使用风格化手绘提示词产出三档密度候选。

## 与已确认视觉决策的关系

- 符合 VIS-017（世界地图纯 2D 正上方 Top-down）。
- 本轮"风格化手绘地形"为任务发起人的最新明确决定；与 VIS-002（精致写实微缩模型感）的层级关系待真人评审后沉淀为正式视觉决策记录。

## 生成环境（CONFIRMED，2026-12-14）

与 MAP-PILOT-02 相同：ComfyUI 0.42.1 @ 10.1.1.200:8188，RTX 5070 12GB NORMAL 模式，`sd_xl_base_1.0.safetensors`。**本轮不使用 ControlNet Tile**。参数：1024×1024、batch 1、steps 28、cfg 6.5、dpmpp_2m/karras、denoise 1.0。

## 提示词

`MONSTER-GRASSLAND-GROUND-TEXTURE@2.0.0`（DRAFT）——[prompts/environments/grassland-ground-texture-v2.md](../../../../../prompts/environments/grassland-ground-texture-v2.md)。

**适配层说明（重要）**：任务文本逐字使用仍不足以压制 SDXL 的"游戏地图场景"先验——首轮三张全部长出树木/河流/路径/岩石（reject 记录留在生成侧工作区，未入库）。最终工作流在核心文本外增加了贴图语言前置、正交锚定后置与场景物件负向清单，详见 v2.0.0 文档与 workflows/ 各 JSON 的实际文本。

## 三档候选（等待人工选择）

| 候选 | 密度意图 | Seed | SHA-256 |
|---|---|---|---|
| [a-simple](grassland-ground-texture-c03-a-simple-1024.png) | 大面积统一绿色 + 少量柔和草叶点缀 | 20261220 | `6c98073f571c6de10374d8357e934cc1b9f2dfa21f94bba0478ea7419252ff83` |
| [b-standard](grassland-ground-texture-c03-b-standard-1024.png) | 适量描线草叶 + 柔和色彩变化 | 20261221 | `dc2f1cb4a13c5d60108bf8ceddbb0226e6b1b89c201a69f8cfae948d352ba9e2` |
| [c-rich](grassland-ground-texture-c03-c-rich-1024.png) | 满铺描线草丛，细节最丰富 | 20261222 | `dc4c76b3bae0fc7cefab0dda48c6c45a3fc21e1954ce2cfcf59657ab394e4101` |

密度梯度 A < B < C 成立；三张均为纯俯视、风格化手绘、无场景物件、无写实摄影感。
工作流 JSON（含最终逐字 prompt 与 prompt_id）：[workflows/](workflows/)。

## 平铺检查（技术校验 VALIDATED，证据见 validation/；本轮结论供方向评审参考）

| 候选 | H 接缝比 | V 接缝比 | 边缘色漂(0-255) | 观感 |
|---|---|---|---|---|
| a-simple | 2.22 | 2.98 | 9.0 / 7.4 | 近无缝；均匀绿场，3×3 无痕 |
| b-standard | 1.54 | 6.60 | 18.4 / 15.9 | 横向好；竖向描线流导致竖缝偏大 |
| c-rich | 2.46 | 8.49 | 20.5 / 20.6 | 同上，竖向最弱 |

说明：竖向比值的分母（内部基线）在描线风格下天然极小，比值被放大；3×3 视图（validation/）显示整屏尺度下 B/C 读作统一草丛纹理、无明显硬缝。**原始候选均未做无缝化处理**——按任务要求本轮先交候选选方向；方向选定后套用 MAP-PILOT-02 已验证的 offset+inpaint 无缝 pass（1024 双遍实测可过目检），再做放大。

## 已知限制（OPEN）

1. B/C 档笔触竖向流：平铺竖向接缝偏大，已用"varied stroke directions"部分缓解。
2. 密度控制词对 SDXL 先验压制有限：A 档两度迭代（过密→过空）后取中间点。
3. 提示词为 DRAFT；三档方向选择会决定 v2.0.0 的后续定稿与密度后缀的去留。

## 审核路径

三选一（或要求新档位）→ 人工确认后按 `docs/asset-management/review-version-release-v1.md` 走双审核；本 README 不构成 `manifests/assets.yaml` 登记。
