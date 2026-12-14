# MAP-PILOT-02 — ComfyUI 草地地表贴图生产线试点（Grassland Texture V0.1/V0.2）

状态：**候选稿（CANDIDATE），未经过任何真人视觉审核，禁止进入正式资产或游戏交付。**

与 [MAP-PILOT-01](../MAP-PILOT-01/)（glm-image 单图候选）配对评审：本目录是 ComfyUI + SDXL 可复现生产线试点，产出草地地表贴图候选与完整的生成、验证记录。

## 生成环境（CONFIRMED，2026-12-14）

- 服务器：`http://10.1.1.200:8188/`，ComfyUI 0.42.1，NVIDIA GeForce RTX 5070（12GB，torch 可用 11773 MiB）。
- 显存模式：NORMAL（自动），无 lowvram/medvram 标志；阶段间通过 `POST /free {unload_models:true, free_memory:true}` 卸载模型。
- 模型：`sd_xl_base_1.0.safetensors`；`SDXL/controlnet-tile-sdxl-1.0/diffusion_pytorch_model.safetensors`（ControlNet Tile，SDXL 架构兼容已实测）；`RealESRGAN_x4plus.pth`。
- 显存实测记录：[workflows/vram-audit.json](workflows/vram-audit.json)（SDXL+TileCN 联合峰值消耗 9128 MiB；RealESRGAN 1024→4096 峰值仅 620 MiB；4096² inpaint 峰值 ~9.9GB；全程无 OOM）。
- 全链路固定 seed（20261214），三阶段重跑输出 sha256 逐字节一致（可复现性已验证）。

## 提示词

- `MONSTER-GRASSLAND-GROUND-TEXTURE@1.0.0`（DRAFT）——登记于 `manifests/prompts.yaml`；正文见 [prompts/environments/grassland-ground-texture-v1.md](../../../../../prompts/environments/grassland-ground-texture-v1.md)。正负向文本为任务发起人提供的试点用文本，尚未确认为正式生产基线。

## 生成记录（候选稿清单）

| 文件 | 来源工作流 | 尺寸 | SHA-256 |
|---|---|---|---|
| `grassland-ground-texture-c02-sdxl-base-1024.png` | wf1（SDXL txt2img, steps 25, cfg 6.5, dpmpp_2m/karras, denoise 1.0, seed 20261214） | 1024×1024 | `c01dfb30db66e5169cc9a2631f20f0a39abbc7bfec43214d2a9b3c269e86e644` |
| `grassland-ground-texture-c02-tile-enhanced-1024.png` | wf2（wf1 输入 + ControlNet Tile strength 0.7, img2img denoise 0.35, steps 20, cfg 5.5, seed 20261214） | 1024×1024 | `0fabe1300397190e06136ff6b131f5219a532f3599bddc16ebb61adfb1866f36` |
| `grassland-ground-texture-c02-upscaled-4096.png` | wf3（tile-enhanced 输入 × RealESRGAN x4plus） | 4096×4096 | `2ff4a42688225b30e595e499eacd80d7d1e59d0bc50d2d0f3e6a62c41a47ed62` |
| `grassland-ground-texture-c02-seamless-1024.png` | wf V0.2 ×2 遍（offset 50% + mask 十字区 inpaint，tile-CN 锚定结构；seed 20261214/20261215） | 1024×1024 | `4a4f307e38d0945d37191c8544ce4acd39304be517c1a668805563dc3ada00f1` |
| `grassland-ground-texture-c02-seamless-4096.png` | seamless-1024 × RealESRGAN + 4096 级 V0.2 pass（seed 20261216） | 4096×4096 | `21f8c96f5506ee3cbc5b0fd40ce5bce035234927e7a9000f4a12ebf96180b32a` |

工作流 JSON（ComfyUI API 格式，可复用）：[workflows/](workflows/)。各文件 `_meta` 含 prompt_id、执行状态与显存审计。

## 验证结果（技术校验 VALIDATED，附证据；视觉审核 PENDING）

无缝平铺验收（方法与阈值定义见各 report；`ratio = 接缝两侧列差 / 图像内部相邻列差基线`）：

| 图像 | 水平接缝比 | 垂直接缝比 | 边缘色漂(0-255) | 判定 |
|---|---|---|---|---|
| v0.1 sdxl-base | 1.89 | 2.18 | H 15.1 | 不通过（可见接缝） |
| v0.1 tile-enhanced | 2.71 | 3.20 | H 39.7 | 不通过（Tile CN 不解决接缝，色漂恶化） |
| **seamless V0.2 (1024, 2 遍)** | **1.34** | **1.38** | H 6.1 / V 2.3 | 技术通过；3×3 目检无缝 |
| seamless V0.2 (4096, +1 遍) | 1.47 | 1.91 | H 2.7 / V 1.3 | 接近无缝；100% 缩放下 V 向残余痕迹极轻微 |

证据（validation/）：3×3 重复网格视图 ×3、角点接缝切面 ×3、逐图 tiling report JSON ×4。
方法：`validate_tile.py`（PIL 列差指标 + 3×3 网格 + 切面导出），保留于生成侧工作区，未纳入本仓库。

## 已知限制（OPEN）

1. 草叶呈斜向"梳理"流，3×3 重复时形成方向性条纹——候选图的主要美术风险点，需真人评审裁决。
2. seamless-4096 在 100% 缩放角点处有极轻微 V 向过渡痕（V ratio 1.91）。
3. 提示词与 Art Bible/专题章节的对齐尚未经设计侧确认（prompt 为 DRAFT）。

## 审核路径

按 `docs/asset-management/review-version-release-v1.md` 走视觉/技术双审核；本 README 与工作流 JSON 仅为试点记录，不构成 `manifests/assets.yaml` 登记。
