# MAP-PILOT-05 模型选型与安装记录（PROPOSED / OPEN，待真人确认）

**状态：** 本文件是模型调研、选型与安装记录。除 P1 LoRA 已按本记录下载并被 ComfyUI 识别外，**其余模型均未安装**；模型加装与候选输出都属于待真人审核的候选状态，不构成资产批准或发布。许可以模型卡原文为准，未完成复核前不得用于正式资产。

> 安装明细（字节、SHA-256、许可、识别状态、验证边界）见 [outputs/model-install-records.json](outputs/model-install-records.json)。

## 1. 已核实的服务端现状（2026-12-15，ComfyUI 0.42.1 @ 10.1.1.200:8188）

| 类别         | 已安装                                                                             | 备注                                              |
| ---------- | ------------------------------------------------------------------------------- | ----------------------------------------------- |
| Checkpoint | `sd_xl_base_1.0.safetensors`                                                    | SDXL 1.0 基座，CreativeML OpenRAIL++-M；商业使用受许可条款约束 |
| LoRA       | `dnd-battlemaps-sdxl-base10-fp16.safetensors`（2026-12-15 安装，候选待评审；**许可待真人/法务复核，未复核前禁止进入生产**） | HF 镜像 `Fixedbot/sdxl_dnd_battlemap_lora`；SDXL 1.0 基座；HF 标 apache-2.0，Civitai 标志 Image ✓/Sell ✗，详见 §3 P1 与安装记录 |
| ControlNet | `SDXL/controlnet-tile-sdxl-1.0`、`instantid/diffusion_pytorch_model.safetensors` | Tile 用于纹理一致性；InstantID 偏人脸，不用于场景精灵              |
| VAE        | （空）                                                                             | SDXL Base checkpoint 内已带 VAE，暂不需要单独安装           |

补充环境事实：ComfyUI Manager 4.2.2 以 pip 包形式安装在容器内（非 `custom_nodes` 目录），REST 路由前缀为 `/v2/...`（如 `/v2/manager/queue/install_model`、`/v2/manager/version`）；`/manager/*` 旧前缀 404。容器已装 `huggingface_hub 1.29.0`，环境变量 `HF_ENDPOINT=https://hf-mirror.com`、`HF_HUB_DISABLE_XET=1`。

硬件：RTX 5070 12GB；SDXL 全量 checkpoint + LoRA + 单个 ControlNet 在 12GB 显存内可行，但不宜同时叠加多个大 ControlNet。

## 2. 选型目标

对齐 demo 参考图的**手绘奇幻策略地图**观感：柔和笔触、自然有机的草地 / 农田 / 裸岩纹理、俯视正交；避免裸 SDXL Base 的写实摄影感、满屏场景与田块网格先验。视角仍以已确认决策 **VIS-017**（纯 2D 正俯视）为准，demo 的 3/4 斜视只作氛围参考。

## 3. 建议加装清单（按优先级）

### P1 — 手绘战役地图 LoRA（已安装候选，待真人评审）

| 项    | 值                                                                                  |
| ---- | ---------------------------------------------------------------------------------- |
| 模型   | HF 镜像 `Fixedbot/sdxl_dnd_battlemap_lora`；安装名 `dnd-battlemaps-sdxl-base10-fp16.safetensors` |
| 基座   | SDXL 1.0（`stabilityai/stable-diffusion-xl-base-1.0`，与现有 Base 匹配）                 |
| 用途   | 俯视手绘有机地形（泥土、石地、草地、作物表面），压制等距 / 3D / 网格；模型卡自述专攻 top-down battle mats。**模型卡原文明确：风格仅为战斗地图优化，不面向世界地图、大尺度地表或抽象制图**（"optimized specifically for battle maps, not world maps, large-scale overworlds, or abstract cartography"） |
| 来源替代 | Civitai `2164519`《DnD Battlemaps Generator》（作者 `therealfixedbot776`，v1.0 / version `2437520`，fp16，22,842.21 KB）；2026-12-15 经代理可读公开 API：作者/基座/文件名/大小均与 HF 吻合，但二进制下载要求登录，**哈希比对未完成**；HF README 未引用 Civitai ID，在此之前不得认定为同一权重镜像 |
| 触发词  | 模型卡未记录显式触发词；下一轮沿用现有地形提示词叠加 LoRA 实测                                |
| 建议参数 | LoRA 权重 0.7–0.9（0.8 为参考甜点，待实测）；CFG 4.5–6.0；Steps 30–40；1024×1024            |
| 负向参考 | `blurry, grainy, 3d render, isometric, perspective, tilted, grid, watermark, text` |
| 安装路径 | 容器 `/root/ComfyUI/models/loras/`；宿主机 `/home/comfyui/data/models/loras/`          |
| 规格   | 23,390,424 字节；SHA-256 `a4ac8812…57a40a6b`；safetensors 头可解析（1120 张量键）；API `GET /models/loras` 已列出 |
| 许可   | HF 元数据 **apache-2.0**，正文无额外限制；Civitai 公开 API 标志：Image ✓（生成图可商用）、Rent/RentCivit ✓、**Sell ✗（模型本体不可售）**、Derivatives ✓、无需署名。两套表述并存且不等同；训练集来源未说明。**进入正式生产前须真人/法务复核，AI 不得自批可商用**            |
| 验证边界 | R4 地形对照 8 张 + 3 张 Godot harness 复测；R5 权重隔离扫描 6 张（裸 Base / LoRA 0.6，对照 R4 0.8）：三条件同 seed 近一致，0.6–0.8 调权重无收益。AI 初筛：麦田缺垄行、青绿退回方格地图、裸岩仍为干裂石板；未做真人审核，未测性能/LOD |

### P1.5 — Mapcraft SDXL LoRA（**已决定暂缓，不纳入本轮主线**；仅作备选记录）

| 项    | 值                                                                                  |
| ---- | ---------------------------------------------------------------------------------- |
| 模型   | 《Mapcraft: The Ultimate TTRPG Mapmaker SDXL v1》；Civitai model `799901` / version `2044472`；作者 `GalacticNugs` |
| 基座   | SDXL 1.0；文件 `mapcraft_sdxl_v1.safetensors`，约 218 MB；触发词 `mapcraft`          |
| 用途   | 室内/室外/地牢/奇幻 TTRPG 地图，top-down / from above；与 Fixedbot 同属战斗地图 LoRA，定位仍非世界地图核心生成模型 |
| 许可   | **未核实**：CivArchive 镜像无 SPDX 许可字段，原站 civitai.com 不可达；LoRA 自身商用条款未读原文，复核前不得入库使用 |
| 通道   | **阻塞**：CivArchive（civarchive.com）只存元数据，`/files/` 返回 HTML 落地页、`/api/download/` 404，不提供二进制；HF 镜像无 SDXL 副本（`Muapi/mapcraft-the-ultimate-ttrpg-mapmaker` 是 FLUX.1-dev 基座，openrail++，**不是同一模型，禁止误装**）；civitai.com 两端不可达 |
| 对照方案 | 暂缓：本轮不做 A/B。仅在后续需要第二种战斗地图风格时，再与 Fixedbot 同 Base/seed/分辨率对照（权重 0.8 参考） |
| 现状   | 未安装；**PROPOSED 暂缓（2026-12-15，用户确认可不用）**。与 Fixedbot 同属战斗地图 LoRA，不解决世界地图核心素材问题；许可与登录下载阻塞项一并保留备查 |

### P2 — 手绘风格 SDXL Checkpoint（调研完成，未安装；2026-12-15 经 HF 镜像核实）

镜像可达性与文件事实（服务端出站仅 hf-mirror.com；本机经代理 10808 可达 huggingface.co）：

| 候选 | 基座/格式 | 体积 | 许可（镜像标签） | 事实与注意 |
| ---- | ---- | ---- | ---- | ---- |
| Lykon/dreamshaper-xl-v2-turbo（`DreamShaperXL_Turbo_V2-SFW.safetensors`） | SDXL 1.0，单文件 checkpoint | 6617 MB | openrail++ | 蒸馏 Turbo：README 推荐 6 steps / guidance 2，采样口径与现有 32 steps / cfg 5.0 完全不同，需另存预设；风格为通用半风格化，是否贴合手绘地图未实测 |
| Lykon/dreamshaper-xl-1-0 | SDXL 1.0，**仅 diffusers 分片**（text_encoder/unet/vae，无根目录单文件） | — | openrail++ | ComfyUI `CheckpointLoaderSimple` 不能直读；需先转单文件或改走 UNet/CLIP/VAE 分节点加载 |
| Lykon/dreamshaper-xl-lightning | SDXL 1.0，单文件 | 6617 MB | openrail++ | 蒸馏 Lightning，同 Turbo 低步数口径 |
| OnomaAIResearch/Illustrious-XL-v2.0 | SDXL 1.0 | 待核 | creativeml-openrail-m | 动漫人像向，地形/地图方向不匹配，排除 |
| Juggernaut XL v9 / RealVisXL V5 | SDXL 1.0 | 待核 | OpenRAIL-M / OpenRAIL++ | 偏写实，与手绘地图目标不符，排除 |

> 磁盘：服务端 `/home` 剩 623G，单 checkpoint 落地无压力；12GB 显存内 fp16 SDXL checkpoint + 单 LoRA 可行，但 Turbo 蒸馏模型需独立采样预设。OpenRAIL++/OpenRAIL-M 商用条款仍须真人/法务复核，复核前只出候选、不进生产。

### P2.1 — 轻量风格 LoRA 探针（拟先于换底模验证）

在不动 6.6GB 底模的前提下，先用小体积水彩/手绘风格 LoRA 叠加裸 Base，验证风格化是否改善地表观感：

| 候选 | 基座 | 体积 | 许可 | 备注 |
| ---- | ---- | ---- | ---- | ---- |
| ostris/watercolor_style_lora_sdxl（`watercolor_v1_sdxl.safetensors`） | SDXL 1.0 | 11.3 MB | apache-2.0 | 体积最小、许可最清晰，作为 R6 首选探针；触发词/强度待模型卡核对 |
| Muapi/watercolor-style-sdxl | SDXL 1.0 | 218 MB | openrail++ | 备选水彩 LoRA |
| kchoi/lora-sdxl-watercolor | SDXL 1.0 | 354 MB | openrail++ | 含训练 checkpoint 快照，备选 |

> R5 已证明 Fixedbot 战斗地图 LoRA 在 0.6–0.8 影响很弱；水彩 LoRA 是不同风格目标，效果需实测，不能由 R5 结果直接推断。

**R6 实测结果（2026-12-15，已落库候选）：** 已安装 `watercolor-style-sdxl-apache20.safetensors`（ostris/watercolor_style_lora_sdxl，11,860,808 字节，SHA-256 `d375ae7e…86e9ac`，1680 张量键，API 已识别）。LoRA 1.0、同 R5 seed/采样口径出 3 张：麦田主体被冲成空白 wash、裸岩仍是裂纹马赛克、青绿仍是方格地块。**结论：风格 LoRA 只改变表面观感，不能约束地形布局；1.0 强度还会抹掉主体细节。** 备选 Muapi / kchoi 水彩 LoRA 本轮不装；降低 ostris 强度到 0.5–0.7 是否能保住主体，列为 OPEN 备选，不再本轮消耗候选。

> 决策点：P2 是否加装取决于 "是否需要换基底画风"。当前三轮证据显示，裸 Base 主要卡在写实感与场景先验；R6 进一步证明在 Base 上叠加风格 LoRA 无法消除结构先验；若 P1 LoRA 实测能把地形拉回手绘风，可暂不换 checkpoint。

### P3 — 精灵隔离用 ControlNet（暂缓，缺参考稿）

| 项  | 值                                                                                                                       |
| -- | ----------------------------------------------------------------------------------------------------------------------- |
| 候选 | SDXL Canny / Depth ControlNet（`diffusers/controlnet-canny-sdxl-1.0`、`controlnet-depth-sdxl-1.0`），或 xinsir SDXL Union 合集 |
| 体积 | 单模约 1.4–4.7 GB（Union 合集更大）                                                                                              |
| 用途 | 待有手绘精灵参考稿 / 线稿后，用边缘或深度约束锁定轮廓与俯视视角，辅助单体精灵出图                                                                              |
| 现状 | 树 / 岩石单体三轮未成，纯 LoRA 风格不足以解决主体隔离；本轮先不下载                                                                                  |

## 4. 明确暂不安装

* 动漫 / Pony / NoobAI 系：风格偏离奇幻手绘地图。
* Flux 系列：dev 为非商业许可；schnell 虽 Apache 2.0，但 12GB 显存与现有 SDXL 工作流生态不匹配，暂不切换。
* 放大模型、额外 VAE、InstantID 类人脸模型：本批地形 / 精灵素材用不上。

## 5. 安装通道与网络可达性（2026-12-15 复测）

已打通的通道：

1. **SSH 可达**：22 端口开放，经 paramiko 助手登录 `10.1.1.200`；ComfyUI 运行在 Docker 容器 `comfyui`，模型宿主机目录 `/home/comfyui/data/models/`（容器内 `/root/ComfyUI/models`）。
2. **Manager v2 API 可用**：Manager 4.2.2 为 pip 包，路由前缀 `/v2/...`；模型安装走 `POST /v2/manager/queue/install_model`，队列状态 `/v2/manager/queue/status`。本轮 LoRA 实际通过容器内 `huggingface_hub` 下载并复制到 LoRA 目录。
3. **HF 镜像恢复**：`hf-mirror.com` 返回 200（中途曾 502，复测已恢复）；容器 `HF_ENDPOINT` 已指向该镜像。`modelscope.cn`、`github.com` 亦返回 200。

出站现状（2026-12-15 二次复测）：

* 本机经代理 `127.0.0.1:10808` 可访问 `huggingface.co` 与 `civitai.com`（公开模型页与 `/api/v1/models/<id>` 可读）；Civitai 模型二进制下载要求登录，未登录返回 `Unauthorized`。
* 服务端容器出站仍不可达 `huggingface.co` / `civitai.com`，`huggingface.co` DNS 不解析；服务端下载仍走 HF 镜像 `hf-mirror.com`。
* 本机直连（不走代理）TLS 仍可能握手失败；下载以带代理的本机请求或服务端镜像为准。

补充镜像探测（2026-12-15 复测）：

* `civarchive.com` 返回 200，但仅保存 Civitai 元数据（标题、作者、基座、文件大小、触发词、示例提示词）；模型二进制不托管——`/files/<file>` 返回 Next.js HTML 落地页，`/api/download/models/<version>` 返回 404。可用于核对身份，不能用于下载权重。
* HF 镜像检索 `mapcraft` 无 SDXL 副本；命中的 `Muapi/mapcraft-the-ultimate-ttrpg-mapmaker` 基座为 FLUX.1-dev（openrail++），与 Civitai 上的 SDXL v1 不是同一模型。
* `github.com` / `api.github.com` 可达；`Wally-Ahmed/TTRPG-grid`（Python）、`hopeoverture/gridforge`（TypeScript）仓库均未检测到许可证（license: None）。

**结论：** 服务端可经 SSH + HF 镜像写入模型；P1 LoRA 已落地。后续加装任何 checkpoint / LoRA 前，需先在模型源站可读时核对许可；CivArchive 镜像不能作为权重下载源。

## 6. 定位边界：战斗地图 LoRA ≠ 世界地图核心生成模型

同事建议与 P1 模型卡自述一致，记录为待真人拍板的定位结论（PROPOSED）：

| 生产目标 | 适配方案 | 当前状态 |
| ---- | ---- | ---- |
| 战斗地图、建筑内部、地牢 | Fixedbot LoRA（P1） | 已装候选，R4 实测未达 demo 观感 |
| 战斗地图的另一种视觉风格 | Mapcraft SDXL LoRA（P1.5，**暂缓**） | 已决定不纳入本轮主线，备查 |
| 大面积自然地形、草地、森林 | 专门的地表材质模型 / 贴图工作流 | OPEN，未选型 |
| 可控地形布局 | 程序化地图生成（TTRPG-grid / GridForge） | 两仓库均无许可证，且定位仍是战斗地图；待核查 |
| 大尺度世界地图 | 专门的地图生成模型 | OPEN；**不得用战斗地图 LoRA 充当核心生成模型** |

关键约束：MONSTER 当前真正需要的是世界地图素材，不是 D&D 战斗地图。Fixedbot / Mapcraft 这类 LoRA 只能作为辅助素材生成器；R1–R4 反复出现的田块网格、战斗地图先验，部分即来自这一目标错位。世界地图核心模型的选型、是否走程序化地形 + 手绘贴图混合路线，须由真人 / 美术方向确认后再展开。

## 7. 待确认事项（OPEN）

* **Fixedbot ↔ Civitai 2164519 同源与许可核对**：2026-12-15 经代理读取 Civitai 公开 API：Image ✓（生成图可商用）、Rent/RentCivit ✓、Sell ✗、Derivatives ✓、无需署名；HF 重下权重与已装文件哈希一致。仍待：① 登录 Civitai 下载二进制做 SHA-256 同源比对；② 真人/法务复核两套许可表述（apache-2.0 标签 vs Civitai 自定义标志）及训练集来源，复核通过前不得进入生产。
* P1 LoRA 已安装为候选并完成 R4 对照、Godot harness 复测与 R5 权重扫描；许可待真人/法务复核。R5 已排除 LoRA 强度因素，继续调 0.6–0.8 权重无收益；R6 水彩 LoRA 探针证明风格叠加不解决结构先验。下一步要么 P2 换手绘底模、要么 P3 参考图/ControlNet 约束，要么转程序化地形 + 手绘贴图路线，待方向确认。
* ~~P1.5 Mapcraft~~：已决定暂缓、不纳入本轮主线（用户确认可不用）；许可与登录下载阻塞项保留备查，需要第二种战斗地图风格时再重启。
* 是否加装 P2 手绘 checkpoint；若加装，采用哪一版及其许可结论。
* P3 ControlNet 待精灵参考稿方向确定后再选型。
* 程序化路线（TTRPG-grid / GridForge）：先核查代码与内置素材许可证，再评估是否纳入；二者当前定位仍是战斗地图。
* 任何模型进入正式生产前，仍须按 `docs/asset-management/review-version-release-v1.md` 走真人审核；AI 不得自批模型或候选资产。
