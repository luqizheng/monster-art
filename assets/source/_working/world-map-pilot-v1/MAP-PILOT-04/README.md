# MAP-PILOT-04 — World-Scale Painterly Grassland（G 轮）

状态：**候选稿（CANDIDATE），未经过任何真人视觉审核，禁止进入正式资产或游戏交付。** 本轮交付 4 张原始候选 + 1 张无缝化成图，等待人工评审。

接续 [MAP-PILOT-03](../MAP-PILOT-03/)：以候选 **F** 为主参考（世界尺度、无可辨识草叶），以候选 **A** 为辅助风格参考（亮草绿 + 手绘语言），目标是「有手绘质感的世界地图草地」——F 的尺度不能丢，A 的手绘感要恢复，但不复制 A 的草叶密度。

## 生成环境（与 A/F 一致，可复现）

- ComfyUI 0.42.1 @ 10.1.1.200:8188，RTX 5070 12GB NORMAL 模式，`sd_xl_base_1.0.safetensors`
- 1024×1024 / batch 1 / steps 28 / cfg 6.5 / dpmpp_2m / karras / denoise 1.0；本轮不使用 ControlNet Tile
- 4 张候选使用 **4 个独立 seed**：20261231 / 20261232 / 20261233 / 20261234
- 工作流：[workflows/](workflows/)（`wf-g4-<seed>.json`，含最终逐字提示词与 prompt_id）

## 提示词迭代（G 轮 V1 不可直接使用）

任务发起人给的 G V1 提示词在 SDXL Base 上跑 4 个 seed，**全部回退成世界地图场景**（森林块、土路、湖面），无一可用。随后按仓库既有适配层做了三轮修正，每轮都用同一组 seed，使差异只归因于提示词：

| 轮次 | 提示词变动 | 4 张结果 | 处置 |
|---|---|---|---|
| G-V1 | 任务原文逐字 | 4/4 为地图场景（树木、土路、水系） | reject（`befaf33c` / `4a70940e` / `c41eeb5a` / `cb075147`） |
| G-V2 | + 贴图前置/正交后置 + 物件负向 | 4/4 退成平坦材质，但色调成灰橄榄/鼠尾草绿，与 A、F 的亮草绿不符，且有单向笔触流 | reject（`d45f2ff7` / `0c144357` / `5ca8ffff` / `305f1ac1`） |
| G-V3 | 把色调改回 bright grass green | 4/4 重新长出树木、溪流、岩石 | reject（`55702b64` / `b33699a2` / `06c4f0e4` / `b62f2482`） |
| **G-V4（本文件）** | 改为「材质样本」语汇（material swatch / ground material），亮草绿保留，负向追加 scenery / landscape painting / map illustration / 灰橄榄与单向笔触 | 4/4 为平坦亮草绿材质，无可辨识草叶、无物件 | 交付 |

关键观察：在 SDXL Base 上，**「亮草绿」与「手绘地图」两个方向同时出现会强烈拉回场景插画**；能同时成立的做法是把提示词主体改成材质样本，再让画笔感以「brush marks / paint passes」形式次要存在。

## 4 张候选（2026-12-15）

| 文件 | Seed | prompt_id | 大小 / SHA-256 | 目检 |
|---|---|---|---|---|
| [g-20261231](grassland-ground-texture-c04-g-20261231-1024.png) | 20261231 | `e1c6c5a7-8a06-4b31-863c-ba052acfbe9b` | 2,071,446 / `ab95d868…3ad41f7` | 偏浅偏洗，对比过低，接近空底色 |
| [g-20261232](grassland-ground-texture-c04-g-20261232-1024.png) | 20261232 | `9a5ba0d1-dc77-40f8-8473-8cb90bf366aa` | 2,120,426 / `4e622f00…6faecc` | 深绿、颗粒偏密偏匀，读作修剪草坪/噪声底 |
| [g-20261233](grassland-ground-texture-c04-g-20261233-1024.png) | 20261233 | `0ca7ab77-9205-4bfe-bdd8-bae33ac53573` | 1,997,483 / `cb8d67d0…c9aaa7` | 中性绿、细腻短笔触，最平静 |
| [**g-20261234**](grassland-ground-texture-c04-g-20261234-1024.png) | 20261234 | `44275c78-f2a8-47f6-965c-2aecd1855a83` | 2,059,713 / `59ca4a2c…42fb` | 亮草绿 + 可见短笔触与黄绿斑，手绘感最强 |

2×2 总览：[validation/candidates-overview-g4-2x2.png](validation/candidates-overview-g4-2x2.png)

## 筛选过程（按任务书顺序）

1. **排除草叶过密**：4 张全部通过——没有任何可辨识草叶或草簇。
2. **排除绿色单调、像噪声底图**：20261231（过洗过平）、20261232（颗粒过密、读作草坪噪声）排除；保留 20261233、20261234。
3. **3×3 平铺**：两张原始候选均可用；20261234 的手绘笔触更有辨识度，选为定稿方向。
4. **最大缩放级别观感**：3×3 与缩远视图下，20261234 读作连续草地，无方块感。

## 无缝化（单遍，与 MAP-PILOT-02 方案同源但更轻）

- 方法：将 20261234 按 (512,512) 偏移使对接边移到画面中心 → 生成 110px 十字带 + 28px 高斯羽化的 alpha 遮罩 → SDXL inpaint（denoise 0.55、steps 24、cfg 6.5、seed 20261234）→ 解码后回滚 (512,512)。
- 工作流：[workflows/wf-g-seamfix-pass1.json](workflows/wf-g-seamfix-pass1.json)，prompt_id `27ced544-c90e-4c9b-9348-516d5195c874`。
- 成图：[grassland-ground-texture-c04-g-20261234-seamless-1024.png](grassland-ground-texture-c04-g-20261234-seamless-1024.png)，2,568,393 字节，SHA-256 `ba75ae00…133f726`。
- 3×3 检查：[validation/tiling3x3-view-g-20261234-seamless.png](validation/tiling3x3-view-g-20261234-seamless.png)。
- **与 MAP-PILOT-02 的差异**：本轮只做单遍、未加 ControlNet Tile（0.5）；MAP-PILOT-02 记录的是两遍 + CN。因此本轮的接缝指标不能与 MAP-PILOT-02 的 1.34/1.38 直接比较。

## 已知限制（OPEN）

1. **重复规律仍可见**：3×3 下同一块黄绿斑会规律复现，尚未做多块拼接去重复。
2. **手绘质感仍弱于 A**：笔触是短促的颜料颗粒，不是 A 那种清晰可辨的手绘草叶笔触；反过来也没有草叶密度问题——这是当前提示词能拿到的最优平衡点。
3. **无缝只做单遍、无 CN**：如果后续要求 100% 缩放也看不到任何过渡痕迹，需要补第二遍或加 CN Tile。
4. **未做**：未放大、未做游戏内（Godot）实际观感验证、未登记 `manifests/assets.yaml`、未进入任何 Release。

## 游戏内验证

2026-12-15 在 Godot 4.7.2 独立工程（不改主游戏）中对无缝成图做了游戏内验证：结果 **CONDITIONAL PASS**——世界尺度与"无草叶"成立、接缝不可测；不通过项是默认视角下的 4×2 重复复现、4× 放大后的笔触发虚、整体亮度偏高。详见 [GODOT-VALIDATION.md](GODOT-VALIDATION.md)，截图在 [validation/godot/](validation/godot/)，验证工程脚本在 [harness/](harness/)。

## 审核路径

待人工评审：在 G 轮四张中确认方向（当前建议 20261234 + 无缝成图）→ 通过后按 `docs/asset-management/review-version-release-v1.md` 走视觉/技术双审核 → 决定是否补第二遍无缝、放大与入库。本 README 不构成资产登记。
