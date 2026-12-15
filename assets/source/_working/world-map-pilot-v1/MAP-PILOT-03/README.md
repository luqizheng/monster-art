# MAP-PILOT-03 — 草地地表贴图风格修正轮（Grassland Texture V0.2 Style Candidates）

状态：**候选稿（CANDIDATE），未经过任何真人视觉审核，禁止进入正式资产或游戏交付。本轮交付三档密度候选 + 方向确认后的混合候选 D，等待人工评审。**

接续 [MAP-PILOT-02](../MAP-PILOT-02/)：该轮产出的草地贴图偏向写实宏观草叶摄影，不符合策略经营游戏方向。本轮只调整生成方向（不换模型、不动基础设施），使用风格化手绘提示词产出三档密度候选。

**2026-12-15 方向输入**：任务发起人确认美术方向——以 A 为基础、适量吸收 B 的草叶细节、不采用 C；本轮据此新增候选 D（暂不定稿，不执行正式资产入库，不放大，不改游戏代码）。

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

## 候选 D — A 基础 + 适量 B 细节（2026-12-15，待人工评审）

[grassland-ground-texture-c03-d-hybrid-1024.png](grassland-ground-texture-c03-d-hybrid-1024.png) | Seed **20261220**（复用 A 的种子：同种子改提示词，使 A→D 差异完全归于提示词增量，可复现） | SHA-256 `8b750418a6d974b11035ecff651180d5eb46642e867d189c4dae95e4d7741459`

- **提示词**：A 档逐字（前置/核心/适配层/负向与 wf-a-simple.json 完全一致），唯一增量为后缀 `large calm green areas` → `large calm green areas with a few scattered crisp grass blade accents`。工作流与三轮迭代记录：[workflows/wf-d-hybrid.json](workflows/wf-d-hybrid.json)。
- **迭代记录**：v1/v2（seed 20261223）均因草叶词触发满铺竖向流被拒（印证 v2.0.0 文档已知限制 2）；v3 改为"calm areas 作主语"措辞后成立。备选 v3b（seed 20261224）可接受但偏离 A 构图，未交付。
- **目检**：色彩/密度/简洁度保持 A 档；草叶单体清晰度略高于 A（B 的细节感），远低于 B 的描线密度；纯俯视、无场景物件、无写实摄影感。

### D 平铺检查（同口径指标，证据见 validation/）

| 候选 | H 接缝比 | V 接缝比 | 边缘色漂(0-255) | 平坦区 | 观感 |
|---|---|---|---|---|---|
| a-simple（参照） | 2.22 | 2.98 | 9.0 / 7.4 | 5 | 近无缝 |
| **d-hybrid** | **2.12** | **3.24** | **5.5 / 9.3** | 4 | 近无缝，与 A 同级，远优于 B/C |
| b-standard（参照） | 1.54 | 6.60 | 18.4 / 15.9 | 0 | 竖缝偏大 |

3×3 预览与角点视图：[validation/tiling3x3-view-d-hybrid.png](validation/tiling3x3-view-d-hybrid.png)、[validation/seam-corner-d-hybrid.png](validation/seam-corner-d-hybrid.png)、[validation/tiling-report-d-hybrid.json](validation/tiling-report-d-hybrid.json)。A/B/D 三方对比图（整图 + 中心 256px 放大）：[comparison-a-b-d.png](comparison-a-b-d.png)。

**未做无缝化处理**：与 A/B/C 同口径交原始候选；方向定稿后统一套 MAP-PILOT-02 的 offset+inpaint 无缝 pass，再做放大。

## 候选 E — A 基准 + 显著降低草叶笔触覆盖率（2026-12-15，待人工评审）

[grassland-ground-texture-c03-e-sparse-blade-1536.png](grassland-ground-texture-c03-e-sparse-blade-1536.png) | 1536 × 1536 | 3,022,899 字节 | SHA-256 `1b66ce41b3b1a8c8a4e17467843cc21819416864f196246866f29155aa0f5744`

- **实验设计**：以候选 A（`grassland-ground-texture-c03-a-simple-1024.png`，SHA-256 `6c98073f571c6de10374d8357e934cc1b9f2dfa21f94bba0478ea7419252ff83`，与上表登记一致）为视觉基准，唯一变量是**显著降低草叶笔触的空间覆盖率**。不降清晰度、不做模糊、不降分辨率、不改色调与光照、不增加草叶总量。
- **产出方式（与 A–D 不同，重要）**：本轮为对话侧图像参考编辑工具产出，**不是 ComfyUI 工作流**，因此没有 seed、prompt_id 和工作流 JSON 可归档，生成模型版本亦未记录。该候选**不可按 A–D 的方式复现**，仅作方向评审稿。
- **目检**：草绿主色、柔和日光、手绘笔触语言与 A 同级；画面绝大部分为平静草皮底色（柔和明暗起伏 + 极细色斑）；草叶只出现在少量离散小簇内，簇内笔触清晰锐利、方向不一；无石块、花朵、树木或独立物体；正交俯视、无透视、无起伏暗示、无地平线；无边框、无文字、无水印。
- **未做**：未无缝化、未放大、未后期调色。
- **已知限制（OPEN）**：
  1. 分辨率 1536 × 1536 与 A/B/C/D 的 1024 × 1024 不同，**未做同口径平铺测量**，不能与上表接缝数值直接比较。
  2. 个别草叶簇偏「分组笔画」、少数为孤立单叶，与 A 满铺笔画的质地仍略有差异。
  3. 无 seed 与工作流，若该方向通过评审，需用 `MONSTER-GRASSLAND-GROUND-TEXTURE@2.0.0` 在 ComfyUI 内重做一版可复现的正式候选。

## 候选 F — World-Scale 世界尺度地表（2026-12-15，待人工评审）

[grassland-ground-texture-c03-f-world-scale-1024.png](grassland-ground-texture-c03-f-world-scale-1024.png) | 1024 × 1024 | 1,930,456 字节 | SHA-256 `5e1267fd7d577272bdf54e2f09c6226822a4182953948ae5799c2d87cbbc74c1` | prompt_id `f975f73d-63b0-4305-a6f4-d6823bb0fffb`

- **实验设计**：变量是**观察尺度与地表细节尺度**，不是草叶数量。目标是彻底取消可辨识的草叶个体，把草地表达为一大片连续地表。风格基准仍是 A（亮草绿 + 手绘语言）。
- **生成环境（与 A/B/C/D 一致，可复现）**：ComfyUI 0.42.1 @ 10.1.1.200:8188，RTX 5070 12GB NORMAL，`sd_xl_base_1.0.safetensors`，1024×1024 / batch 1 / steps 28 / cfg 6.5 / dpmpp_2m / karras / denoise 1.0，**seed 20261220（复用 A 种子，使 A→F 差异归因于提示词）**；不使用 ControlNet Tile。工作流：[workflows/wf-f-world-scale.json](workflows/wf-f-world-scale.json)。
- **三轮记录（v1/v2 为 reject，未入库）**：

| 轮次 | 提示词构成 | 结果 | 处置 |
|---|---|---|---|
| v1 | 任务原文逐字 + 原有负向 | 回退成"世界地图场景"：森林块、道路、丘陵台地 | reject（`0188ced1-b9cb-4b82-bab8-c6fe2e9a655f`） |
| v2 | + v2.0.0 适配层（贴图前置/正交后置/物件负向） | 平坦绿地，但出现蜿蜒的裂缝/道路状线性纹 | reject（`2cb69833-2212-4c1e-b62b-c872d76d4276`） |
| **v3（本文件）** | v2 + 正向 `smooth uniform painted surface, flat solid color fields with only soft cloudy tonal variation, no linear features, no veins, no cracks, no grooves` + 负向追加 `line art, cracks, veins, healed fissures, grooves, embossed relief, bas-relief, path network, winding lines, river banks, contour lines, topographic lines, map lines, embroidery pattern, marbling, ink lines` | 连续草绿地表，无可辨识草叶/草簇，无线性纹、无物件 | 交付 |

- **目检**：大面积连续亮草绿；柔和明暗起伏与低频色斑，低对比；边缘到边缘连续；无草叶、草簇、草丛、灌木、石块、道路、地平线、透视；画面无边框、文字、水印。画面内有个别极细小的深色颗粒（单像素级噪点），未视为缺陷。
- **平铺**：3×3 整屏尺度未见接缝，见 [validation/tiling3x3-view-f-world-scale.png](validation/tiling3x3-view-f-world-scale.png)。**未重算 A/D 同口径的接缝比值**——该测量脚本未入库、定义不可复现，因此本文不给 ratio 数值，也不与该表横向比较。
- **已知限制（OPEN）**：
  1. 表面偏「平滑噪声/柔雾」，手绘笔触感明显弱于 A；若要保住 A 的画笔质感，需要另加 painterly 描述并再跑一轮。
  2. A→F 的差异同时含「取消草叶」与「SDXL 在低细节区转向平滑噪声」两层，两者尚未分离。
  3. 未做无缝化 pass、未放大；平铺仅目检。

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

~~三选一（或要求新档位）~~ → 2026-12-15 方向已确认为"以 A 为基础 + 适量 B 细节"，候选 D 即该方向的落地稿；**待人工评审 D** → 通过后按 `docs/asset-management/review-version-release-v1.md` 走双审核并执行无缝化 pass 与放大；本 README 不构成 `manifests/assets.yaml` 登记。
