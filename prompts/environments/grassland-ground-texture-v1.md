# MONSTER-GRASSLAND-GROUND-TEXTURE v1.0.0

- **ID**：`MONSTER-GRASSLAND-GROUND-TEXTURE`
- **版本**：1.0.0
- **状态**：`DRAFT` —— 试点任务发起人提供的文本，用于 MAP-PILOT-02 生产线验证；尚未确认为正式生产基线，未与 Art Bible 完成设计侧对齐。
- **类型**：asset_prompt（环境/地表贴图）
- **首次使用**：MAP-PILOT-02（ComfyUI 草地贴图生产线试点，2026-12-14）
- **参考依据**：
  - docs/art-direction/art-bible-v0.1.md
  - docs/art-direction/chapters/5.22-5.31-village-life-ecology-and-natural-environment.md

## 用途

生成正交俯视、可无缝平铺的草地地表贴图（游戏地图地表），非风景插画。

## 正向提示词（逐字使用）

```text
seamless tileable grass ground texture, orthographic top-down view, uniformly distributed short green grass, subtle natural variation in grass density, fine individual grass blades, consistent surface coverage, stylized medieval fantasy strategy game terrain, hand painted game texture, natural green color palette, soft diffuse lighting, uniform illumination, flat ground surface, high quality game environment texture, no perspective, no horizon
```

## 负向提示词（逐字使用）

```text
landscape, scenery, horizon, sky, mountains, buildings, trees, forest, rocks, large flowers, animals, characters, roads, paths, perspective, isometric view, directional shadows, strong lighting gradients, sunlight beams, depth of field, text, watermark, border, frame, visible seams, repetitive patterns, large empty patches
```

## 基准参数（SDXL/ComfyUI 适配层，详见 MAP-PILOT-02 工作流 JSON）

| 参数 | 值 |
|---|---|
| 分辨率 | 1024×1024（生成），4096×4096（交付候选） |
| Steps / CFG | 25 / 6.5（txt2img）；20 / 5.5（tile 增强） |
| Sampler / Scheduler | dpmpp_2m / karras |
| ControlNet Tile | strength 0.7，denoise 0.35（仅细节整合，不产生无缝） |
| Seed | 20261214（固定，可复现） |
| 无缝化 | offset 50% + 十字 mask inpaint ×2 遍（MAP-PILOT-02 wf V0.2） |

## 已知限制（来自 MAP-PILOT-02 实测）

- 草叶易出现斜向"梳理"流，平铺时形成方向性条纹；后续版本需在正向约束中弱化方向性并做多 seed 挑选。
- ControlNet Tile 只做细节整合，不解决边缘无缝；无缝必须走 offset+inpaint（V0.2）类后处理。

## 版本记录

- 1.0.0（2026-12-14）：初版，MAP-PILOT-02 试点文本原文登记。
