# p2z29：G0 Hero House 去烘焙阴影精灵 + 引擎程序绘制阴影（Godot 4.8 harness，CANDIDATE）

状态：**CANDIDATE / 探针通过（4/4 去影精灵本体零漂移；Godot 4.8 Forward+ 窗模式内引擎阴影已实装并出图）**。未登记资产，不创建 Release，不修改主游戏仓库。

日期：2026-12-21

## 1. 任务来源

- 用户在 2026-12-21 明确选择：**“引擎程序绘制阴影”**——房屋精灵不再把地面投影烘焙进贴图，改由 Godot 引擎按统一光向程序绘制。
- 输入：p2z27 四张 1536² 灰底候选（`outputs/house-repaint-*-p2z27-s5.5-1536.png`，背景 RGB(127,127,127)）。
- 去影提示词：[`MONSTER-OBLIQUE-VILLAGE-HOUSE-HERO-SHADOWLESS@0.1.0`](../../../../../../../prompts/buildings/oblique-village-house-hero-shadowless-v0.1.md)（DRAFT，平台 `image_edit`，Seedream 5.5）。
- 生成记录：[`outputs/generation-records-hero-shadowless-p2z29.json`](../../outputs/generation-records-hero-shadowless-p2z29.json)。
- 归档脚本：[`harness/p2z29_shadowless_cutout.py`](../../harness/p2z29_shadowless_cutout.py)、[`harness/p2z29_review_sheet.py`](../../harness/p2z29_review_sheet.py)；Godot harness：[`harness/godot-harness-p2z29-hero-engine-shadow/`](../../harness/godot-harness-p2z29-hero-engine-shadow/)（`main.gd` + `hero_shadow.gdshader`）。

## 2. 去烘焙阴影（p2z29a，实际生成参数）

| 项 | 值 |
|---|---|
| 工具 | 平台图像编辑工具 `image_edit`（单图编辑，4 个独立请求） |
| 模型版本 | `seedream_5.5` |
| 输入 | 对应 p2z27 候选（1536×1536，纯中灰底） |
| 请求尺寸 / 输出尺寸 | 1024×1024 / 1536×1536（工具实际返回） |
| seed | 工具不暴露，记录留 `null` |
| LoRA / ControlNet | 无 |

| 变体 | 输出文件 | 来源 URI | p2z27 非背景 bbox | p2z29a 非背景 bbox | 左上角一致 | 四角背景 |
|---|---|---|---|---|---|---|
| `shadowless-plaster-tile` | `outputs/house-shadowless-plaster-tile-p2z29a-s5.5-1536.png` | `https://aka.doubaocdn.com/s/qn7UgNMp1U` | (278,136,1396,1394) | (278,136,1250,1304) | 是 | (127,127,127) |
| `shadowless-stone-shingle` | `outputs/house-shadowless-stone-shingle-p2z29a-s5.5-1536.png` | `https://aka.doubaocdn.com/s/UJOOoyHShw` | (278,132,1532,1406) | (278,132,1254,1406) | 是 | (127,127,127) |
| `shadowless-timber-thatch` | `outputs/house-shadowless-timber-thatch-p2z29a-s5.5-1536.png` | `https://aka.doubaocdn.com/s/kxr8CuEK1U` | (254,106,1446,1392) | (254,106,1416,1314) | 是 | (127,127,127) |
| `shadowless-plaster-tile-wing` | `outputs/house-shadowless-plaster-tile-wing-p2z29a-s5.5-1536.png` | `https://aka.doubaocdn.com/s/eQ5IQUV6Ec` | (286,136,1478,1472) | (286,136,1242,1388) | 是 | (127,127,127) |

- **结论**：四张左上角包围盒与 p2z27 完全一致（建筑未移动、未缩放），右边/下边缩回到建筑本体轮廓，烘焙地面投影被完整移除；背景角点保持纯中灰 (127,127,127)。
- 抠图：沿用 p2z28 规则（中性灰泛洪容差 12、`MinFilter(3)`+`GaussianBlur(0.8)` 软边），因阴影已移除，RGBA 精灵只含建筑本体；锚点仍为 1536² 下的 `(768,1002)`（p2z28 校准）。
- `p2z29-compare-p2z27-baked-vs-shadowless-magenta.png`：品红底上 p2z27 带烘焙阴影抠图（左列）与 p2z29a 去影抠图（右列）对照。

## 3. 引擎阴影（Godot 4.8，CANDIDATE 参数）

| 项 | 值 |
|---|---|
| 引擎 / 渲染器 | Godot `4.8.stable.mono.official.6b1d9928d`，Forward+（Vulkan，RTX 4060 Laptop，窗口模式运行） |
| 着色器 | `harness/godot-harness-p2z29-hero-engine-shadow/hero_shadow.gdshader`（`canvas_item`，`blend_mul` 乘色，保留地面草纹） |
| 阴影形状 | 程序化 SDF 圆角矩形，双层叠加：接触层（footprint 外扩 0.9、偏移 (3.0, 2.4)）+ 投射层（外扩 0.3、偏移 (8.2, 6.2)、权重 0.64） |
| 地面口径 | footprint 34×24 世界单位、yaw 0.45、40° 地面压缩 `ground_y=cos40°=0.766044`；每世界单位屏幕像素 = `k × 21.6`（1536 输出 = 1.5 × p2z24 1024 @14.4） |
| 光向 | 全局左上光 → 右下投影（与树影同侧） |
| 其他参数 | feather 2.8、strength 0.92、tint (0.46, 0.43, 0.40) 暖灰、grain 0.14（水彩浓淡扰动） |
| 阴影层 | 独立 ColorRect + ShaderMaterial，`z_index=1`（地面之上、房屋之下）；房屋 Sprite2D `z_index=2` |
| 尺寸 | 近景 k=0.25；村庄 1× 地图尺度 k=0.03022（与 p2z28 相同） |

## 4. 目检结论（烘焙 vs 引擎）

- 近景（`p2z29-compare-baked-vs-engine-closeup.png`）：去影后建筑本体与 p2z27 一致；引擎阴影紧贴右墙脚与屋后沿向右下柔化散开，方向与树影一致，保留草纹；比 p2z27 烘焙水彩色块更柔和、外扩更小。
- 村庄 1×（`p2z29-compare-baked-vs-engine-village-1x.png`）：1× 地图尺度下 4 栋房可读，引擎阴影收缩为脚边暖灰暗部，不再出现 p2z27 阴影贴右边缘/过宽的残留。
- 强度档位（`p2z29-engine-shadow-strength-sheet.png`）：0.70 偏淡、0.92 基线、1.10 较深（最接近 p2z27 烘焙浓度）；当前默认 0.92，可按美术意见调档。
- 已知残余：`timber-thatch` 茅草左上轮廓仍有 p2z27 原始手绘边缘的极细灰边（去影未新增，4× 近景可见）；引擎阴影目前为固定 2 层 SDF，尚未按屋顶高度分层/按朝向变化。

## 5. 归档文件

- `house-shadowless-*-p2z29a-s5.5-1536.png`：4 张去影候选副本
- `p2z29-shadowless-cutout-*.png`：4 张 RGBA 去影精灵（1536²，锚点 (768,1002)）
- `p2z29-compare-p2z27-baked-vs-shadowless-magenta.png`：品红底带烘焙阴影 vs 去影对照
- `p2z29-shadowless-cutouts-magenta.png`：去影精灵品红底检查
- `p2z29-engine-shadow-closeup.png`：Godot 近景 2×2 引擎阴影截图（k=0.25）
- `p2z29-engine-shadow-village-1x.png`：Godot 村庄 1× 引擎阴影截图（1024×576，k=0.03022）
- `p2z29-strength-{070,092,110}.png`：强度档位截图
- `p2z29-compare-baked-vs-engine-closeup.png`、`p2z29-compare-baked-vs-engine-village-1x.png`、`p2z29-engine-shadow-strength-sheet.png`：对照表
- `p2z29-evidence-manifest.json`：归档文件字节数、SHA-256、引擎参数与状态

## 6. 验证记录与限制

- 去影 4 张经 `image_edit`（`seedream_5.5`）实际生成并下载写入 `outputs/`；包围盒与背景角点由脚本实测。
- `python harness/p2z29_shadowless_cutout.py`、`python harness/p2z29_review_sheet.py` 执行成功。
- Godot 4.8 导入（`--import`）与窗口模式运行（`--resolution 1024x1024`）成功，输出 5 张截图。
- `python scripts/validate_art_pipeline.py`、manifest 哈希复算与 `git diff --check` 见提交说明（静态校验不等于美术审核通过）。
- 未登记 `manifests/assets.yaml`，未创建 Release，未推进 `approved`；未修改主游戏仓库；harness 使用草地/村庄截图副本作底图，未接入完整 M8 地形管线。