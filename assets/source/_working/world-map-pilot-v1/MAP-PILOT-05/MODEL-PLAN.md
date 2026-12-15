# MAP-PILOT-05 模型选型与安装记录（PROPOSED / OPEN，待真人确认）

**状态：** 本文件是模型调研、选型与安装记录。除 P1 LoRA 已按本记录下载并被 ComfyUI 识别外，**其余模型均未安装**；模型加装与候选输出都属于待真人审核的候选状态，不构成资产批准或发布。许可以模型卡原文为准，未完成复核前不得用于正式资产。

> 安装明细（字节、SHA-256、许可、识别状态、验证边界）见 [outputs/model-install-records.json](outputs/model-install-records.json)。

## 1. 已核实的服务端现状（2026-12-15，ComfyUI 0.42.1 @ 10.1.1.200:8188）

| 类别         | 已安装                                                                             | 备注                                              |
| ---------- | ------------------------------------------------------------------------------- | ----------------------------------------------- |
| Checkpoint | `sd_xl_base_1.0.safetensors`                                                    | SDXL 1.0 基座，CreativeML OpenRAIL++-M；商业使用受许可条款约束 |
| LoRA       | `dnd-battlemaps-sdxl-base10-fp16.safetensors`（2026-12-15 安装，候选待评审）        | HF 镜像 `Fixedbot/sdxl_dnd_battlemap_lora`；SDXL 1.0 基座；许可 apache-2.0（待真人复核） |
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
| 用途   | 俯视手绘有机地形（泥土、石地、草地、作物表面），压制等距 / 3D / 网格；模型卡自述专攻 top-down battle mats |
| 来源替代 | 原计划 Civitai `2164519`《DnD Battlemaps Generator》（作者 `therealfixedbot776`，v1.0 / version `2437520`，fp16；模型页 civitai.com/models/2164519）两端不可达；本模型为同一目标类别 HF 替代，选型待确认。二者作者名相似，是否同源未证实 |
| 触发词  | 模型卡未记录显式触发词；下一轮沿用现有地形提示词叠加 LoRA 实测                                |
| 建议参数 | LoRA 权重 0.7–0.9（0.8 为参考甜点，待实测）；CFG 4.5–6.0；Steps 30–40；1024×1024            |
| 负向参考 | `blurry, grainy, 3d render, isometric, perspective, tilted, grid, watermark, text` |
| 安装路径 | 容器 `/root/ComfyUI/models/loras/`；宿主机 `/home/comfyui/data/models/loras/`          |
| 规格   | 23,390,424 字节；SHA-256 `a4ac8812…57a40a6b`；safetensors 头可解析（1120 张量键）；API `GET /models/loras` 已列出 |
| 许可   | 模型卡元数据标注 **apache-2.0**；仍须真人复核模型卡原文与商用条款，复核前不得进入正式生产            |
| 验证边界 | 已跑 R4 地形对照 8 张（提示词沿用 R3）+ 3 张代表候选 Godot harness 复测；AI 初筛结论：手绘色调变柔，但麦田缺垄行、青绿退回方格地图、裸岩仍为干裂石板。未做真人审核，未测性能/LOD |

### P2 — 手绘风格 SDXL Checkpoint（可选，改变基底画风）

| 项    | 值                                                                                                 |
| ---- | ------------------------------------------------------------------------------------------------- |
| 候选   | DreamShaper XL（Lykon），偏手绘 / 风格化游戏美术                                                               |
| 体积   | 约 6.46 GB（fp16 safetensors）                                                                       |
| 安装路径 | `ComfyUI/models/checkpoints/`                                                                     |
| 许可风险 | **来源记录不一致**：一处标注 SDXL Turbo 非商业研究社区许可，另一处标注 OpenRAIL++；必须以 HF/Civitai 模型卡原文为准。若游戏为商用，未确认许可前不得入库使用 |
| 参数注意 | Turbo 基座采样口径不同（低 CFG、少步数），需单独保留一套参数预设，不能沿用 SDXL Base 的 28 steps / CFG 6.5                         |
| 备选评估 | Juggernaut XL v9（OpenRAIL-M，偏写实人像，含付费 API 条款）、RealVisXL V5（OpenRAIL++，偏写实）；二者风格是否贴合手绘地图待网络恢复后实测   |

> 决策点：P2 是否加装取决于 "是否需要换基底画风"。当前三轮证据显示，裸 Base 主要卡在写实感与场景先验；若 P1 LoRA 实测能把地形拉回手绘风，可暂不换 checkpoint。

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

仍不可达：

* `huggingface.co`：DNS 不解析；`civitai.com` / `image.civitai.com`：连接失败（000）。Civitai 模型与许可在本轮无法读取。
* 本机侧 `hf-mirror.com` 仍可能 TLS 握手失败；下载以服务端容器内出站为准。

**结论：** 服务端可经 SSH + HF 镜像写入模型；P1 LoRA 已落地。后续加装 P2 checkpoint 前，需先在模型源站可读时核对许可。

## 6. 待确认事项（OPEN）

* P1 LoRA 已安装为候选并完成 R4 对照 + Godot harness 复测；其替代选型是否认可、apache-2.0 商用条款复核结论，仍须真人确认。R4 未达到 demo 手绘观感，是否继续调 LoRA 权重/参数，或转 P2 换底模 / P3 参考图约束，待方向确认。
* 是否加装 P2 手绘 checkpoint；若加装，采用哪一版及其许可结论。
* P3 ControlNet 待精灵参考稿方向确定后再选型。
* 任何模型进入正式生产前，仍须按 `docs/asset-management/review-version-release-v1.md` 走真人审核；AI 不得自批模型或候选资产。
