# MAP-PILOT-05 模型选型方案（PROPOSED / OPEN，待真人确认）

**状态：** 本文件是模型调研与建议记录，**不是已安装清单**。模型加装属于生成环境变更，须经确认后执行；许可以模型卡原文为准，未核实前不得用于正式资产。

## 1. 已核实的服务端现状（2026-12-15，ComfyUI 0.42.1 @ 10.1.1.200:8188）

| 类别 | 已安装 | 备注 |
|---|---|---|
| Checkpoint | `sd_xl_base_1.0.safetensors` | SDXL 1.0 基座，CreativeML OpenRAIL++-M；商业使用受许可条款约束 |
| LoRA | （空） | 服务端 `/models/loras` 无文件 |
| ControlNet | `SDXL/controlnet-tile-sdxl-1.0`、`instantid/diffusion_pytorch_model.safetensors` | Tile 用于纹理一致性；InstantID 偏人脸，不用于场景精灵 |
| VAE | （空） | SDXL Base checkpoint 内已带 VAE，暂不需要单独安装 |

硬件：RTX 5070 12GB；SDXL 全量 checkpoint + LoRA + 单个 ControlNet 在 12GB 显存内可行，但不宜同时叠加多个大 ControlNet。

## 2. 选型目标

对齐 demo 参考图的**手绘奇幻策略地图**观感：柔和笔触、自然有机的草地/农田/裸岩纹理、俯视正交；避免裸 SDXL Base 的写实摄影感、满屏场景与田块网格先验。视角仍以已确认决策 **VIS-017**（纯 2D 正俯视）为准，demo 的 3/4 斜视只作氛围参考。

## 3. 建议加装清单（按优先级）

### P1 — 手绘战役地图 LoRA（优先，体积小、直接对应地形素材）

| 项 | 值 |
|---|---|
| 模型 | Civitai 2164519 · *DnD Battlemaps Generator*（SDXL LoRA，v1.0） |
| 基座 | SDXL 1.0（与现有 Base 匹配） |
| 用途 | 俯视手绘有机地形（泥土、石地、草地、作物表面），压制等距/3D/网格 |
| 触发词 | `dnd battle map`、`top down view`、`2d` |
| 建议参数 | LoRA 权重 0.7–0.9（0.8 为参考甜点）；CFG 4.5–6.0；Steps 30–40；1024×1024 |
| 负向参考 | `blurry, grainy, 3d render, isometric, perspective, tilted, grid, watermark, text` |
| 安装路径 | `ComfyUI/models/loras/` |
| 许可 | **未核实**：本机无法访问 Civitai 模型卡；商用前必须先读模型卡许可条款，不得默认可商用 |

### P2 — 手绘风格 SDXL Checkpoint（可选，改变基底画风）

| 项 | 值 |
|---|---|
| 候选 | DreamShaper XL（Lykon），偏手绘/风格化游戏美术 |
| 体积 | 约 6.46 GB（fp16 safetensors） |
| 安装路径 | `ComfyUI/models/checkpoints/` |
| 许可风险 | **来源记录不一致**：一处标注 SDXL Turbo 非商业研究社区许可，另一处标注 OpenRAIL++；必须以 HF/Civitai 模型卡原文为准。若游戏为商用，未确认许可前不得入库使用 |
| 参数注意 | Turbo 基座采样口径不同（低 CFG、少步数），需单独保留一套参数预设，不能沿用 SDXL Base 的 28 steps / CFG 6.5 |
| 备选评估 | Juggernaut XL v9（OpenRAIL-M，偏写实人像，含付费 API 条款）、RealVisXL V5（OpenRAIL++，偏写实）；二者风格是否贴合手绘地图待网络恢复后实测 |

> 决策点：P2 是否加装取决于"是否需要换基底画风"。当前三轮证据显示，裸 Base 主要卡在写实感与场景先验；若 P1 LoRA 实测能把地形拉回手绘风，可暂不换 checkpoint。

### P3 — 精灵隔离用 ControlNet（暂缓，缺参考稿）

| 项 | 值 |
|---|---|
| 候选 | SDXL Canny / Depth ControlNet（`diffusers/controlnet-canny-sdxl-1.0`、`controlnet-depth-sdxl-1.0`），或 xinsir SDXL Union 合集 |
| 体积 | 单模约 1.4–4.7 GB（Union 合集更大） |
| 用途 | 待有手绘精灵参考稿/线稿后，用边缘或深度约束锁定轮廓与俯视视角，辅助单体精灵出图 |
| 现状 | 树/岩石单体三轮未成，纯 LoRA 风格不足以解决主体隔离；本轮先不下载 |

## 4. 明确暂不安装

- 动漫 / Pony / NoobAI 系：风格偏离奇幻手绘地图。
- Flux 系列：dev 为非商业许可；schnell 虽 Apache 2.0，但 12GB 显存与现有 SDXL 工作流生态不匹配，暂不切换。
- 放大模型、额外 VAE、InstantID 类人脸模型：本批地形/精灵素材用不上。

## 5. 安装通道与已验证阻塞

本机对服务端与模型源站的访问已逐项排查：

1. ComfyUI 服务 `10.1.1.200:8188` 仅 HTTP 可达；`/models/<folder>` 可读目录，但**无模型上传接口**（`/upload/<folder>` 返回 405，其余 404）。
2. 服务端 `custom_nodes` 仅有示例节点，**未安装 ComfyUI Manager**，因此没有远端一键安装通道；常见 Manager 路由均 404。
3. SSH 22 端口开放，但本会话没有该机器的账号/密钥记录；另一隔离云沙箱无法访问 10.1.1.200。
4. 本机出站到 Civitai / HuggingFace / HF 镜像的 TLS 握手失败（本地代理 127.0.0.1:10808 端口在听，但握手被阻断）。

**结论：当前会话无法把模型写入服务端。** 要落地加装，需要以下任一通道恢复：

- 提供 10.1.1.200 的 SSH / 桌面登录方式，由服务端把模型文件放入 `models/loras/`、`models/checkpoints/`；
- 或在服务端恢复出站网络并安装 ComfyUI Manager，再从 Manager 安装；
- 或提供可在本机访问的模型镜像下载地址与对应许可说明。

## 6. 待确认事项（OPEN）

- P1 战役地图 LoRA 许可是否允许商用；模型卡下载链接与版本号待补。
- 是否加装 P2 手绘 checkpoint；若加装，采用哪一版及其许可结论。
- P3 ControlNet 待精灵参考稿方向确定后再选型。
- 任何模型进入正式生产前，仍须按 `docs/asset-management/review-version-release-v1.md` 走真人审核；AI 不得自批模型或候选资产。
