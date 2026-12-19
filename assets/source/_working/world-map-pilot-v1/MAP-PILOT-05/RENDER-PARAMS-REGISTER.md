# 世界地图拼接渲染：参数 / 配色 / 工作流 登记（现行基线 p2z11-m8）

**状态：DRAFT（登记文档）** — 本文件只登记「现行 harness 里实际生效的值」和「这些值由哪个脚本/流程产生」，方便美术定版时逐项对照；其中所有颜色与权重都是 **CANDIDATE / PROPOSED 探针初值**，不构成美术定版，也不批准任何资产进入 approved。
**登记基线：** 分支 `asset-pilot/map-modular-sprites`，代码/产物提交 `9998485`（p2z11，复用 p2z10 沿街 OBB 布局，把正俯视屋顶符号改为约 31° 偏离垂直的屋顶 + 可见立面/落地接触程序化探针；p2z10 为 `fefec4e`，p2z9 为 `c474078`，p2z8 AI 房屋 prompt 未通过初筛、未接入引擎；桥体等宽问题仍按 p2z6 OPEN 延后）；harness 快照 [harness/godot-harness-p2z11-m8/](harness/godot-harness-p2z11-m8/)（与 `D:\kudi-godot\map-pilot05-p2z11-m8-harness` 同源）；布局数据沿用 [M8-FOREST/validation/village-layout-p2z10.json](M8-FOREST/validation/village-layout-p2z10.json)，实测数据见 [validation/godot/p2z11-m8/p2z11-m8-godot-stats.json](validation/godot/p2z11-m8/p2z11-m8-godot-stats.json)（p2z10 见 [validation/godot/p2z10-m8/p2z10-m8-godot-stats.json](validation/godot/p2z10-m8/p2z10-m8-godot-stats.json)，p2z9 见 [validation/godot/p2z9-m8/p2z9-m8-godot-stats.json](validation/godot/p2z9-m8/p2z9-m8-godot-stats.json)，p2z7 见 [validation/godot/p2z7-m8/p2z7-m8-godot-stats.json](validation/godot/p2z7-m8/p2z7-m8-godot-stats.json)，p2z6 见 [validation/godot/p2z6-m8/p2z6-m8-godot-stats.json](validation/godot/p2z6-m8/p2z6-m8-godot-stats.json)，p2z5 见 [validation/godot/p2z5-m8/p2z5-m8-godot-stats.json](validation/godot/p2z5-m8/p2z5-m8-godot-stats.json)，p2z4 见 [validation/godot/p2z4-m8/](validation/godot/p2z4-m8/)，p2z3 见 [validation/godot/p2z3-m8/](validation/godot/p2z3-m8/)，p2z2 见 [validation/godot/p2z2-m8/](validation/godot/p2z2-m8/)，p2z 见 [validation/godot/p2z-m8/](validation/godot/p2z-m8/)，p2y 见 [validation/godot/p2y-m8/](validation/godot/p2y-m8/)）。
**维护约定：** 之后每轮探针改动了实际生效的参数、颜色或流程，就在本文件对应表里更新并把「登记基线」改成新提交；历史轮次只在本文件 §8 变更记录里追加，不覆盖旧行。

## 1. 复现入口

| 项 | 值 |
| ---- | ---- |
| 引擎 | Godot 4.7.2-stable mono win64（`C:\App\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64_console.exe`） |
| 渲染 | 窗口模式、Vulkan Forward Plus、RTX 4060 Laptop、视口 1024×576 |
| 世界坐标 | 地形 ColorRect 位于 (−2048, −1152)，尺寸 4096×2304；`world_size=(4096, 2304)`；`zoom 1.0` = 游戏最大放大（1 世界 px = 1 屏幕 px） |
| 运行 | `Godot_v4.7.2-stable_mono_win64_console.exe --path "D:\kudi-godot\map-pilot05-p2z11-m8-harness" --resolution 1024x576`（`--headless` 渲染会卡住，仅 `--headless --import` 可用） |
| 产出 | `shots/m8-p2z11-{key}.png`，6 个固定视图 |
| AI 生图服务（仅 AI 候选） | **统一使用 `http://10.1.1.200:8188`**（局域网 ComfyUI；2026-12-19 p2z8 在线核验版本 0.42.1、RTX 5070 12 GB）。`submit_candidates*.py` 的 `SERVER` 均指向该地址；p2y–p2z7 的水面/岸带/桥/车辙、p2z9 屋顶、p2z10 布局和 p2z11 房屋立面均是 Godot/Python 程序化结果，不是 ComfyUI 出图；p2z8 仅生成失败的 AI 房屋候选 |

**6 个固定视图（`main.gd` 的 `SHOTS`）：**

| key | zoom | center（世界坐标） | 看什么 |
| ---- | ---- | ---- | ---- |
| map-fit | 0.25 | (0, 0) | 全图缩略 |
| out-2x | 0.50 | (0, 0) | 全图 1/2 缩放 |
| village | 1.00 | (−820, −460) | 聚落/农田近景 |
| village-wide | 0.50 | (−820, −460) | 聚落中景 |
| field-upper | 1.00 | (−1460, −760) | 上方农田近景（无水，作对照） |
| river-bank | 1.00 | (120, 120) | 河岸近景（水面材质主验收视图） |

**性能实测（p2z11）：** 放置精灵 **1007** 个、聚落房屋 **12** 栋（沿用 p2z10 沿街布局；p2z9 及更早为 14 栋随机椭圆占位）；纹理显存 107,657,728 B（p2z3–p2z11 未新增贴图）；稳态帧时间 6.50–6.77 ms（冷启动 8.07 ms）；各视图 draw call：map-fit 2127 / out-2x 755 / village 365 / village-wide 838 / field-upper 95 / river-bank 220。房屋仍为同一 `Node2D` 内的 `draw_*` 多边形/线段，未新增纹理；立面、门窗和山墙图元使聚落视图 draw call 上升，但本 harness 未做合批或 LOD。

## 2. 渲染层次（自下而上）

| 层 | z | 实现 | 说明 |
| ---- | ---- | ---- | ---- |
| 地形 + 水 + 路 + 田 | 0 | `stitch.gdshader` 单 pass（`main.gd` 给 1 个 ColorRect 挂 ShaderMaterial） | 片断内顺序：三层地形混合 → 河岸带（p2z）→ 水路叠加 → 路网叠加（陆地土路车辙 p2z7；跨河段换木板桥面 p2z5/p2z6）→ 农田叠加 |
| 阴影 | 1 | `shadow.gdshader`（`render_mode blend_mul`），每精灵 1 个 Sprite2D | 夹在地形与全部精灵之间；按 `strength` 逐精灵乘色 |
| 精灵 | `int(pos.y)+1500` | 树/灌木/碎石/芦苇 2D 精灵（`forest-layout.json` = `forest-layout-p2z2.json`，**1007 节点** = p2r 862 + 岸边装饰 145） | 既有 862 节点与 p2r 相同；p2z2 追加 60 丛 121 株芦苇 + 24 个缩小版岸石（见 §5 末行） |
| 聚落房屋 | `int(py)+1520`；根节点不旋转，`yaw` 传入房屋投影器 | `main.gd` 读取 `village-layout-p2z10.json`，内部类 `ObliqueHouse` 按 VIS-019 做约 31° 偏离垂直的分层投影，绘制屋顶、朝南/侧立面、山墙、门窗、石基和接触影；布局仍为 12 栋沿街 OBB（seed 20261230，道路椭圆拟合 `cx=-820, cy=-460, rx=390, ry=170`） | p2z11 仍是非批准 CANDIDATE/PROPOSED 建筑表现探针，不是最终村庄规划、可复用建筑资产或主游戏集成；无外部房屋贴图，建筑套件另做 |

`main.gd` 启动时把 `mean_grass/mean_soil/mean_rock` 按各 base 贴图实测平均亮度赋值（当前 0.5396 / 0.3478 / 0.4307），并设置 `tile_grass=(2048,2048)`、`tile_soil=(512,512)`、`tile_rock=(2048,2048)`、`water_tile=(256,256)`。

## 3. 颜色总表（shader uniform 与代码常量）

颜色在 shader 里是线性浮点三元组；下表「#近似」是按 `round(v×255)` 折算的 8-bit sRGB 参考值，仅供在取色器里对照，实际以浮点值为准。

### 3.1 水面（`stitch.gdshader`，p2y 现行）

| 用途 | uniform / 表达式 | 浮点 RGB | #近似 | 来源与状态 |
| ---- | ---- | ---- | ---- | ---- |
| 浅水底色 | `water_shallow` | (0.373, 0.482, 0.525) | #5F7B86 | demo 抽样起点，CANDIDATE |
| 深水底色 | `water_deep` | (0.290, 0.388, 0.424) | #4A636C | demo 抽样起点，CANDIDATE |
| 浅滩提亮色 | `water_shallow × 1.08` | (0.403, 0.521, 0.567) | #678591 | p2y 新增，PROPOSED |
| 大块柔和亮区（水光斑） | 代码常量 `vec3(0.62, 0.74, 0.78)` | (0.620, 0.740, 0.780) | #9EBDC7 | p2y 新增，PROPOSED |
| 稀疏碎亮斑（波光） | 代码常量 `vec3(0.80, 0.87, 0.89)` | (0.800, 0.870, 0.890) | #CCDEE3 | p2y 新增，PROPOSED |
| 湿泥岸带（基色，另乘颗粒 0.55–1.00） | 代码常量 `wet_mud` | (0.365, 0.330, 0.245) | #5D543E | p2z 新增，PROPOSED |
| 砂砾/干泥岸带（基色，另乘颗粒 0.60–1.00） | 代码常量 `sand` | (0.575, 0.515, 0.385) | #938362 | p2z 新增，PROPOSED |
| 水缘浅色细线 | 代码常量 `rim_color` | (0.700, 0.790, 0.800) | #B3C9CC | p2z 新增，PROPOSED |

### 3.2 路网、农田（`stitch.gdshader`，p2z7 增补车辙）

| 用途 | uniform / 表达式 | 浮点 RGB | #近似 | 状态 |
| ---- | ---- | ---- | ---- | ---- |
| 土路边 | `road_edge` | (0.553, 0.470, 0.294) | #8D784B | demo 抽样起点，CANDIDATE |
| 土路心 | `road_center` | (0.678, 0.592, 0.298) | #AD974C | demo 抽样起点，CANDIDATE |
| 车辙乘色目标（未按 alpha 混合；实际为 `road × vec3(0.78,0.745,0.665)`） | p2z7 代码常量 | 路心近似 (0.529, 0.441, 0.198) | #877032 | p2z7 新增，PROPOSED |
| 路心干土提亮 | p2z7 代码常量 | (0.720, 0.632, 0.392) | #B8A164 | p2z7 新增，PROPOSED；最大混合系数仅 0.045 |
| 金麦 | `field_wheat` | (0.824, 0.643, 0.302) | #D2A44D | demo 抽样起点，CANDIDATE |
| 绿菜 | `field_green` | (0.431, 0.518, 0.235) | #6E843C | demo 抽样起点，CANDIDATE |
| 桥面木板暗色 | 代码常量 `wood_dark` | (0.420, 0.355, 0.275) | #6B5B46 | p2z5 改（p2z4 旧值 (0.475,0.395,0.275)），PROPOSED |
| 桥面木板亮色 | 代码常量 `wood_light` | (0.545, 0.475, 0.375) | #8B7960 | p2z5 改（p2z4 旧值 (0.615,0.530,0.375)），PROPOSED |
| 栏杆栏顶色 | 代码常量 `rail_col` | (0.600, 0.520, 0.400) | #998566 | p2z5 新增，PROPOSED |
| 桥头暗土收口色 | 代码常量 `abut_col` | (0.395, 0.345, 0.275) | #655846 | p2z5 新增，PROPOSED |

### 3.3 阴影与聚落（`shadow.gdshader` / `main.gd`；p2z9 更新房屋）

| 用途 | 常量 | sRGB HEX / 浮点近似 | 状态 |
| ---- | ---- | ---- | ---- |
| 阴影乘色（blend_mul） | `SHADOW_TINT` | #707D8C / (0.44, 0.49, 0.55) | p2v 起，PROPOSED |
| p2n 历史占位墙体 | `wall_col` | #8C7A5C / (0.55, 0.48, 0.36) | 已被 p2z9 绘制替换，仅保留历史记录 |
| p2n 历史红褐屋顶 | `roof_red` | #8C4C33 / (0.55, 0.30, 0.20) | 已被 p2z9 绘制替换，仅保留历史记录 |
| p2n 历史深灰屋顶 | `roof_gray` | #61574C / (0.38, 0.34, 0.30) | 已被 p2z9 绘制替换，仅保留历史记录 |
| p2z9 红陶瓦亮坡 / 暗坡 | palette `tile_red.light/dark` | `#9D5437` / `#82402B` | p2z9 程序化屋顶，PROPOSED |
| p2z9 红陶瓦屋脊 / 檐口 | `tile_red.ridge/edge` | `#B67551` / `#5A382B` | p2z9，PROPOSED |
| p2z9 灰木瓦亮坡 / 暗坡 | `shingle_gray.light/dark` | `#776B5E` / `#62594F` | p2z9，PROPOSED |
| p2z9 灰木瓦屋脊 / 檐口 | `shingle_gray.ridge/edge` | `#928677` / `#453F38` | p2z9，PROPOSED |
| p2z9 茅草顶亮坡 / 暗坡 | `thatch_straw.light/dark` | `#AB9562` / `#917B50` | p2z9，PROPOSED |
| p2z9 茅草屋脊 / 檐口 | `thatch_straw.ridge/edge` | `#BEAB74` / `#5D4E33` | p2z9，PROPOSED |
| p2z9 屋面材质线 | 三类 `line` | 红 `rgba(0.24,0.105,0.065,0.14)`；灰 `rgba(0.16,0.14,0.12,0.16)`；草 `rgba(0.30,0.24,0.12,0.11)` | 1 px 顺坡行线，PROPOSED |
| p2z9 接触阴影 | 三层展开矩形 | `rgba(0.10,0.08,0.06,0.025/0.040/0.060)`，偏移约 `(1.8–2.2, 2.6–3.0)` | 近似软影，PROPOSED |

## 4. 水面材质（p2y 本轮重点）

### 4.1 参考口径（demo 实测）

demo 河面采样 59,184 px：平均 RGB (0.335, 0.441, 0.481)，亮度 p5 0.31 / p50 0.426 / p95 0.492。放大目视：平静蓝灰渐变、贴岸略暗、零星极淡柔和亮斑——**不是**焦散网、**不是**细线、**不是**高频白点。据此定下「只做克制处理」的口径。

### 4.2 水纹细节贴图 `water_detail.png`

| 项 | 值 |
| ---- | ---- |
| 文件 | `harness/godot-harness-p2y-m8/water_detail.png`（harness 运行路径 `textures/water_detail.png`） |
| 尺寸 / 格式 | 256×256 RGBA（A 恒 255；R/G/B 各司其职，不存色彩） |
| 字节 / SHA-256 | 98,472 B / `c29c3ff55209f19cb43c102ade193060f47f35f27e7a1c047e4040e540ccd4a4` |
| 随机种子 | `numpy.random.default_rng(20261217)` |
| 无缝原理 | 整数波矢平面波（周期 = 256 贴图像素）+ 卷积核 wrap 模式模糊；天然四方连续 |
| 生成脚本 | `harness/m8_water_detail.py`（无参运行；输出到 p2y harness `textures/`，同时写 `water_detail-meta.json` 与 2× 最近邻预览 `water_detail_preview.png`） |

**三通道生成参数（脚本内硬编码）：**

| 通道 | 角色 | 生成步骤 | 实测统计 |
| ---- | ---- | ---- | ---- |
| R | 柔和低频明暗起伏 | ① `waves(14, 3, 8)` ② `waves(12, 7, 12)` ③ `0.8×① + 0.2×②` → 归一化 0..1 ④ 高斯模糊 σ=1.2 ⑤ 再归一化 0..1 | mean 0.496 |
| G | 大块柔和亮区（水光斑） | ① `waves(16, 4, 10)` ② 脊状 `ridge = 1 − abs(①)` ③ `ridge²` 归一化 ④ 高斯模糊 σ=4.0 ⑤ 再归一化 | mean 0.515，p95 0.802 |
| B | 稀疏柔和碎亮斑 | ① 256×256 网格随机撒 180 个点（整数坐标），权重 U(0.6, 1.0) ② 高斯模糊 σ=1.7 ③ 归一化后 `×1.25` 并截到 0..1 | mean 0.0355，max 1.0，`B>0.25` 的像素 3560 个 |

其中 `waves(n, fmin, fmax)`：重复 n 次，每次随机取整数波数 `kx, ky ∈ ±round(U(fmin, fmax))`（各自随机正负；避免 (0,0)）与随机相位 φ∈[0,2π)，累加 `sin(2π(kx·x + ky·y) + φ)`（x,y 为 0..1 归一化贴图坐标），最后除以最大绝对值。`blur(a, σ)`：半径 `round(3σ)` 的高斯核，先横后纵，边界 wrap。

### 4.3 `stitch.gdshader` 水面段：现行公式（p2y 水材 + p2z 岸带）

采样：`water_mask` 用 `w / world_size`；`water_detail` 用 `w / water_tile`（`repeat_enable, filter_linear_mipmap`）；岸带斑驳 `bpos` 用 `w / (water_tile×1.75)`；土壤颗粒 `detail_soil` 用 `w / tile_soil`。`w = VERTEX`（0..4096 / 2304）。`wa_raw = clamp(wm.r, 0, 1)` 为 mask 原始覆盖度（软边）；`wa` 是 p2z 收窄后的水面覆盖；`d = clamp(wm.g, 0, 1)` 为水深。

```glsl
vec4 wm = texture(water_mask, w / world_size);
float wa_raw = clamp(wm.r, 0.0, 1.0);
float d = clamp(wm.g, 0.0, 1.0);
vec3 water = mix(water_shallow, water_deep, smoothstep(0.0, 1.0, d));
vec3 wd = texture(water_detail, w / water_tile).rgb;
float deep = smoothstep(0.05, 0.45, d);
water *= 1.0 + (wd.r - 0.5) * 0.16 * (0.5 + 0.5 * deep);            // p2y R 起伏
float sheen = smoothstep(0.55, 0.95, wd.g) * deep;
water = mix(water, vec3(0.62, 0.74, 0.78), sheen * 0.12);            // p2y G 亮区
float glint = smoothstep(0.25, 0.90, wd.b) * deep;
water = mix(water, vec3(0.80, 0.87, 0.89), glint * 0.18);            // p2y B 碎光
float bank = smoothstep(0.45, 0.88, wa_raw) * (1.0 - smoothstep(0.92, 1.0, wa_raw));
water *= 1.0 - 0.06 * bank;                                          // p2y 岸影
float shore = 1.0 - smoothstep(0.0, 0.22, d);
water = mix(water, water_shallow * 1.08, shore * 0.55);              // p2y 浅滩提亮
// ---- p2z 河岸带 ----
float wa = smoothstep(0.30, 0.70, wa_raw);                           // 收窄水陆过渡
float bpos = texture(water_detail, w / (water_tile * 1.75)).r;       // 大尺度断续斑驳
float bank_band = smoothstep(0.03, 0.22, wa_raw) * (1.0 - smoothstep(0.36, 0.62, wa_raw));
bank_band *= 0.35 + 0.65 * smoothstep(0.28, 0.62, bpos);
vec3 soil_t = texture(detail_soil, w / tile_soil).rgb / max(mean_soil, 1e-4);
float grain = clamp(dot(soil_t, vec3(0.299, 0.587, 0.114)), 0.4, 1.6);
vec3 wet_mud = vec3(0.365, 0.330, 0.245) * (0.55 + 0.45 * grain);
vec3 sand = vec3(0.575, 0.515, 0.385) * (0.60 + 0.40 * grain);
float wetw = smoothstep(0.10, 0.34, wa_raw);
vec3 bank_col = mix(sand, wet_mud, wetw);
col = mix(col, bank_col, bank_band);                                // 岸带压在陆地地形上
float rim = smoothstep(0.55, 0.63, wa_raw) * (1.0 - smoothstep(0.66, 0.80, wa_raw));
rim *= 0.30 + 0.70 * smoothstep(0.40, 0.62, bpos);
water = mix(water, vec3(0.70, 0.79, 0.80), rim * 0.17);             // 水缘浅色细线
col = mix(col, water, wa);
```

**参数表（`stitch.gdshader` uniform + 代码常量）：**

| 参数 | 值 | 位置 | 作用 |
| ---- | ---- | ---- | ---- |
| `water_detail` | `water_detail.png` | uniform（`main.gd` 载入） | 水纹细节贴图（p2y） |
| `water_tile` | (256.0, 256.0) 世界 px | uniform（`main.gd` 设定） | 水纹平铺尺度 |
| `water_shallow` | (0.373, 0.482, 0.525) | uniform | 浅水底色 |
| `water_deep` | (0.290, 0.388, 0.424) | uniform | 深水底色 |
| 深水权重 `deep` | `smoothstep(0.05, 0.45, d)` | 常量 | 亮区/碎光/大部分起伏只在离岸稍深后出现 |
| 起伏幅度 | `0.16 × (0.5 + 0.5·deep)` | 常量 | R 通道围绕 0.5 上下摆动 → 最大 ±8%（深水） |
| 亮区阈值 | `smoothstep(0.55, 0.95, wd.g)` | 常量 | 只取 G 通道最高的那一小片 |
| 亮区混色 | `× deep`，mix 0.12 → (0.62, 0.74, 0.78) | 常量 | 很淡的大块柔光 |
| 碎光阈值 | `smoothstep(0.25, 0.90, wd.b)` | 常量 | 只取 B 通道亮斑 |
| 碎光混色 | `× deep`，mix 0.18 → (0.80, 0.87, 0.89) | 常量 | 少量柔和亮点 |
| 岸影带（水侧） | `smoothstep(0.45, 0.88, wa_raw) × (1 − smoothstep(0.92, 1.0, wa_raw))` | 常量 | 取水覆盖软边中段 |
| 岸影压暗 | `× (1 − 0.06·bank)` | 常量 | 贴岸水色暗 6% |
| 浅滩范围 | `shore = 1 − smoothstep(0.0, 0.22, d)` | 常量 | 水深 < 0.22 视为浅滩 |
| 浅滩提亮 | `mix(water, water_shallow×1.08, shore×0.55)` | 常量 | 浅滩偏亮偏绿，压掉噪点 |
| 水面覆盖收窄（p2z） | `wa = smoothstep(0.30, 0.70, wa_raw)` | 常量 | 水陆过渡由旧 72 世界 px 模糊带收窄到约 44 世界 px |
| 岸带位置（p2z） | `smoothstep(0.03, 0.22, wa_raw) × (1 − smoothstep(0.36, 0.62, wa_raw))` | 常量 | 陆地侧贴水的窄环带（wa_raw 低=远离水，高=靠水/入水） |
| 岸带断续（p2z） | `× (0.35 + 0.65·smoothstep(0.28, 0.62, bpos))` | 常量 | 用大尺度低频值让岸带忽宽忽窄、时有时无 |
| 岸带斑驳采样（p2z） | `bpos = water_detail.r`，`w / (water_tile × 1.75)` = 448 世界 px 周期 | 常量 | 比水纹更大尺度；同时驱动断续与 rim 断续 |
| 湿泥色（p2z） | `wet_mud = (0.365, 0.330, 0.245) × (0.55 + 0.45·grain)` | 常量 | 靠水内圈，深色湿泥 |
| 砂砾色（p2z） | `sand = (0.575, 0.515, 0.385) × (0.60 + 0.40·grain)` | 常量 | 外圈，偏浅的砂砾/干泥 |
| 颗粒 `grain`（p2z） | `clamp(luma(detail_soil / mean_soil), 0.4, 1.6)` | 常量 | 复用土壤细节贴图做泥面颗粒 |
| 干湿过渡 `wetw`（p2z） | `smoothstep(0.10, 0.34, wa_raw)` | 常量 | 靠水取湿泥，远离水取砂砾，再往外淡入草地 |
| 岸带混合（p2z） | `col = mix(col, bank_col, bank_band)` | 常量 | 压在陆地地形 col 上，位于水混合之前 |
| 水线位置（p2z） | `smoothstep(0.55, 0.63, wa_raw) × (1 − smoothstep(0.66, 0.80, wa_raw))` | 常量 | 紧贴水缘的窄带（水侧） |
| 水线断续（p2z） | `× (0.30 + 0.70·smoothstep(0.40, 0.62, bpos))` | 常量 | 断成一段一段，避免整圈描边 |
| 水线混色（p2z） | `× 0.17` → (0.70, 0.79, 0.80) | 常量 | 极淡浅色水线，非白沫 |

### 4.4 输入 `water_mask.png`

| 项 | 值 |
| ---- | ---- |
| 文件 | `textures/water_mask.png`（harness 运行目录；由脚本生成，不随快照入库，重跑脚本即可复现） |
| 尺寸 / 格式 | 2048×1152 RGBA（1 底图像素 = 2 世界像素），135,761 B |
| 通道语义 | R = 水路覆盖强度（软边）；G = 水深（0 岸线 → 1 深水，按距岸距离）；B/A 留空 |
| 生成脚本 | `harness/m7_water_mask.py`（L4，确定性 fBm 扰动 + 正弦蜿蜒河 + 两个池塘，seed 20261226） |
| 实测（p2y harness 内） | R>0.5 的水域像素 77,088（底图像素计）；R>0.01 128,434；水域内 G 中位 0.808、p10 0.035 |
| 状态 | 几何为探针占位 CANDIDATE / PROPOSED，不是最终水文事实 |

### 4.5 试调轨迹（记录弃用原因，供美术对照）

| 版本 | 试了什么 | 结果 | 处置 |
| ---- | ---- | ---- | ---- |
| p2x 及以前 | 纯色插值 + 一条极弱正弦 | 读作「塑料带」 | 本轮替换 |
| p2y v1 | 细脊状 caustic 线（`smoothstep(0.80,0.98,wd.g)×0.28`）+ 高频亮点 | 像电路板纹路 | 弃用 |
| p2y v2 | 改宽缓柔和版，但 glint mix 0.50、岸影 0.10 | 白色亮点过密像撒糖；岸带偏泥 | 弃用 |
| p2y v3（现行水材） | 见 §4.3：ripple 0.16 / sheen 0.12 / glint 0.18 / bank 0.06 / shore 0.55 | 目视河岸与 out-2x 自然克制 | 定稿（探针初值，PROPOSED 待美术定版） |
| p2z v1 | 水陆过渡收窄为 smoothstep(0.30,0.70)；岸带 0.04–0.24 / 1−smoothstep(0.34,0.58)，斑驳 0.55+0.45；wet_mud (0.335,0.300,0.222)；水线 smoothstep(0.56,0.66)×(1−smoothstep(0.70,0.84)) ×0.22 | 窄河段整圈像等宽描边，水线偏亮 | 弃用 |
| **p2z v2（现行岸带）** | 见 §4.3：岸带 0.03–0.22 / 1−smoothstep(0.36,0.62)，斑驳 0.35+0.65；wet_mud (0.365,0.330,0.245)；水线 0.55–0.63 / 1−smoothstep(0.66,0.80) ×(0.30+0.70·bpos) ×0.17 | 河岸有了清楚的水陆边界与窄泥岸，窄河段不再像描边 | **定稿（探针初值，PROPOSED 待美术定版）** |

### 4.6 实测复核（p2z vs p2y，同视图逐像素 luma）

| 视图 | 变化均值 | 绝对差均值 | 最亮 / 最暗 | 差值 >0.02 的像素 | 差值 >0.05 的像素 |
| ---- | ---- | ---- | ---- | ---- | ---- |
| river-bank | −0.0003 | 0.0027 | +0.213 / −0.266 | 24,359 | 10,243 |
| out-2x | −0.0008 | 0.0017 | +0.209 / −0.320 | 14,390 | 6,363 |
| village-wide | −0.0013 | 0.0014 | +0.096 / −0.345 | 11,392 | 5,084 |
| village | −0.0005 | 0.0005 | +0.034 / −0.256 | 4,266 | 1,657 |
| map-fit | −0.0006 | 0.0012 | +0.219 / −0.368 | 10,201 | 4,554 |
| field-upper（无水） | 0.0000 | 0.0000 | 0 / 0 | 0 | 0 |

（上一轮 p2y 对 p2x 复核：river-bank 变化均值 +0.0008、|差|均值 0.0013、|差|>0.02 共 9359 px；水面类像素平均 RGB p2x (0.315,0.402,0.417) → p2y (0.319,0.406,0.420)，亮度 p5/p50/p95 0.352/0.374/0.424 → 0.353/0.376/0.430。）

p2z 结论：变化集中在河岸环带（岸带处比草地深、水线处略提亮，极值 +0.213/−0.266 即暗泥岸与浅水线），整图亮度均值变化 <0.0013；无水无岸的 field-upper 逐像素 0 变化；水色/水材/阴影/路网/农田/地形/精灵未改。

### 4.7 跨河桥面占位（p2z3）

路压在水面的路段（`wa_raw` 高）不再直接显示黄色路带，而在片断内换成程序化木板桥面（`stitch.gdshader` 路网段，位于 `col = mix(col, road, ra)` 之前）：

```glsl
float wsub = smoothstep(0.10, 0.38, wa_raw);
if (wsub > 0.001 && ra > 0.001) {
    float r = 30.0;  // 圆周半径（世界 px）
    float mxx = 0.0, mxy = 0.0, myy = 0.0;
    for (int k = 0; k < 12; k++) {
        float a = float(k) * 0.5235988;   // 30° 步进
        vec2 u = vec2(cos(a), sin(a));
        float rv = texture(road_mask, (w + u * r) / world_size).r;
        mxx += rv * u.x * u.x; mxy += rv * u.x * u.y; myy += rv * u.y * u.y;
    }
    float th = 0.5 * atan(2.0 * mxy, mxx - myy);          // 路切线（mod π）
    float thq = floor(th / 0.2617994 + 0.5) * 0.2617994;  // 量化 15° 步进
    vec2 tan = vec2(cos(thq), sin(thq));
    vec2 nrm = vec2(-tan.y, tan.x);
    float along = dot(w, tan);
    float across = dot(w, nrm);
    float plank = 0.5 + 0.5 * sin(along * 0.42 + 0.5 * sin(across * 0.05));
    float seam = smoothstep(0.86, 0.99, plank);
    vec3 wood = mix(vec3(0.43, 0.32, 0.20), vec3(0.64, 0.51, 0.33), plank);
    wood *= 0.96 + 0.04 * sin(across * 0.33 + along * 0.19);
    wood *= 1.0 - 0.38 * seam;
    float edge_dark = mix(0.50, 1.0, smoothstep(0.10, 0.50, wear));
    wood *= edge_dark;
    col = mix(col, mix(road, wood, wsub), ra);
} else {
    col = mix(col, road, ra);
}
```

| 参数 | 值 | 作用 |
| ---- | ---- | ---- |
| 触发 `wsub` | `smoothstep(0.10, 0.38, wa_raw)` | 路覆盖且水覆盖达到 0.10–0.38 起逐步换桥面；水外仍是土路 |
| 方向采样半径 `r` | 30 世界 px，12 方向（30° 步进） | 圆上取 `road_mask.r`（路面内 1、带外 0）做二阶矩；路半宽约 44 px 以内各向异性足够 |
| 路向 `th` | `0.5·atan(2mxy, mxx−myy)` | 主方向 = 沿路方向（实测中心区约 −40°~−55°，边缘少数乱值） |
| 方向量化 `thq` | 15°（0.2617994 rad）步进取整 | 同一桥段方向锁成常量，`dot(w,tan)` 沿直线推进；不量化会让条纹随方向渐变卷成指纹状 |
| 木板条纹 `plank` | `0.5 + 0.5·sin(along·0.42 + 0.5·sin(across·0.05))` | 沿路向周期 2π/0.42≈15 世界 px；across 慢摆 0.5 使木板略弯不完全笔直 |
| 板缝 `seam` | `smoothstep(0.86, 0.99, plank)`，`wood *= 1 − 0.38·seam` | 木板间深色缝 |
| 木色 | `mix((0.43,0.32,0.20), (0.64,0.51,0.33), plank)` | 深/浅木色随木板明暗摆动 |
| 木纹 | `× (0.96 + 0.04·sin(across·0.33 + along·0.19))` | 极弱低频木纹（旧版 `sin(across·2.1)` 周期 ~3 px 是细碎颗粒主因，已弃） |
| 边梁 `edge_dark` | `mix(0.50, 1.0, smoothstep(0.10, 0.50, wear))` | 路肩处（wear 低）压暗成深色边梁 |

**试调轨迹：**

| 版本 | 试了什么 | 结果 | 处置 |
| ---- | ---- | ---- | ---- |
| p2z3 v1 | `wear` G 世界梯度求法线 → 木纹 | G 是 0.8 平台，梯度只在边缘，中心无稳定方向 → 土色噪点 | 弃用 |
| p2z3 v2 | 12 向圆周二阶矩，r=16 | r≈16 < 路半宽 ~22 → 各向同性，theta 随机 → 细碎颗粒 | 弃用 |
| p2z3 v3 | r=30，保留 `sin(across·2.1)` 高频木纹 | 方向稳定但 3 px 周期颗粒盖住木板条 | 弃用 |
| p2z3 v4 | 去掉高频木纹（改 0.33/0.19 低频），方向随像素连续变化 | 条纹卷成指纹状漩涡（`dot(w,tan(w))` 中 ‖w‖·dθ/dx 项把相位梯度放大数倍） | 弃用 |
| **p2z3 v5（现行）** | 在 v4 基础上 theta 量化 15° 步进 | 跨河段出现清晰平行木板条 + 板缝 + 两侧深色边梁，三处跨河点（河岸视图右上、聚落环路、右下）均生效 | **定稿（探针初值，PROPOSED 待美术定版）** |

### 4.7.1 p2z4：桥面观感重做（现行）

p2z3 定稿后目视「像蹄纹/瓦楞板贴在黄路上、又红又暗、无立体感」，p2z4 只重做桥面片断（路向算法、触发条件、布局/贴图/阴影/其他层全部不变）：

```glsl
float wsub = smoothstep(0.10, 0.38, wa_raw);
if (wsub > 0.001) {   // 桥落影：向 (-7,-3.5) 偏移采 road_mask，仅水面侧形成软暗带
    float rail = smoothstep(0.20, 0.55, ra);
    float sh_r = texture(road_mask, (w - vec2(7.0, 3.5)) / world_size).r;
    col *= 1.0 - 0.26 * wsub * sh_r * (1.0 - rail) * wa;
}
if (wsub > 0.001 && ra > 0.001) {
    // 路向同 §4.7：12 向 r=30 二阶矩 + 15° 量化 → tan / nrm / along / across
    float plank = 0.5 + 0.5 * sin(along * 0.85 + 0.35 * sin(across * 0.05 + 1.3)); // 横向细木板，周期 ≈7.4 px
    float seam = smoothstep(0.76, 0.995, plank);
    float board = 0.5 + 0.5 * sin(along * 0.11 + 0.7);                               // 逐板深浅，~57 px 周期
    vec3 wood = mix(vec3(0.475, 0.395, 0.275), vec3(0.615, 0.530, 0.375), 0.60 * board + 0.40 * plank);
    wood *= 1.0 - 0.20 * seam;
    wood *= 0.96 + 0.04 * sin(across * 0.29 + along * 0.17);
    wood *= mix(0.60, 1.0, smoothstep(0.08, 0.42, wear));   // 纵向边梁压暗
    wood *= mix(0.72, 1.0, smoothstep(0.0, 0.10, wear));    // 最外缘再暗一圈
    wood *= mix(1.06, 1.0, smoothstep(0.10, 0.30, wa_raw)); // 桥头略提亮
    col = mix(col, mix(road, wood, wsub), ra);
} else {
    col = mix(col, road, ra);
}
```

| 参数 | p2z3（旧） | p2z4（现行） | 目的 |
| ---- | ---- | ---- | ---- |
| 木板周期 | 2π/0.42 ≈ 15 px | 2π/0.85 ≈ 7.4 px | 细密横板，俯视更像木栈桥 |
| 板缝对比 | `smoothstep(0.86,0.99)` ×0.38 | `smoothstep(0.76,0.995)` ×0.20 | 低对比，不再像斑马线 |
| 明暗变化 | 无（等距条纹） | 逐板深浅 `board`（0.60 权重）+ 木板波形（0.40） | 打散等距节奏 |
| 木色 | (0.43,0.32,0.20)→(0.64,0.51,0.33) | (0.475,0.395,0.275)→(0.615,0.530,0.375) | 降饱和、靠拢路面，不抢眼 |
| 木纹 | 0.96+0.04·sin(across·0.33+along·0.19) | 0.96+0.04·sin(across·0.29+along·0.17) | 极弱低频纹理 |
| 边梁 | mix(0.50,1.0,smoothstep(0.10,0.50,wear)) | mix(0.60,1.0,smoothstep(0.08,0.42,wear)) + 外缘 mix(0.72,1.0,smoothstep(0,0.10,wear)) | 纵向暗边梁 + 外缘厚度暗示 |
| 桥头 | 无 | `× mix(1.06,1.0,smoothstep(0.10,0.30,wa_raw))` | 靠岸处略提亮，与土路衔接 |
| 水面落影 | 无 | `col *= 1 − 0.26·wsub·sh_r·(1−rail)·wa`，`sh_r` = road_mask 偏移 (7,3.5) 采样 | 桥在水面留下偏光向软暗带 |

**p2z4 实测（p2z4 vs p2z3，逐像素 luma）：** river-bank |差|均值 0.00069、极值 +0.201/−0.141、|差|>0.02 共 6,264 px（1.06%）；village 4,944（0.84%）；out-2x 2,779（0.47%）；village-wide 1,217（0.21%）；map-fit 705（0.12%）；field-upper（无水）**0 px**。放大目视：桥面为低对比细横板 + 逐板明暗 + 两侧暗边梁，水面可见落影暗带。仍 OPEN：桥宽与路同宽，无栏杆/桥墩/桥头台阶，渡口未区分。

### 4.7.2 p2z5：桥的结构识别（现行）

美术评审 p2z4「桥面质感过了一半但不像桥」后，p2z5 在桥面片断上加结构（路向算法/触发/布局/贴图/阴影/其他层全不改）：

```glsl
// 横板周期 6 世界 px，逐板 hash 深浅（不用长周期正弦）
float pf = along / 6.0 + 0.30 * sin(across * 0.04);
float idx = floor(pf);
float h = fract(sin(idx * 12.9898 + 4.1) * 43758.5453);
float seam = 1.0 - smoothstep(0.03, 0.14, fract(pf));
vec3 wood = mix(vec3(0.420, 0.355, 0.275), vec3(0.545, 0.475, 0.375), h);
wood *= 1.0 - 0.22 * seam;
wood *= 0.96 + 0.04 * sin(across * 0.29 + along * 0.17);
// 两侧栏杆（wear 0.28–0.70 带内）+ 外缘暗边 + 立柱每 14 px
float railm = smoothstep(0.28, 0.42, wear) * (1.0 - smoothstep(0.52, 0.70, wear));
wood = mix(wood, vec3(0.60, 0.52, 0.40), railm * 0.85);
wood *= mix(0.78, 1.0, smoothstep(0.30, 0.50, wear));
float pfr = fract((along + 7.0) / 14.0);
float post = 1.0 - smoothstep(0.0, 0.16, min(pfr, 1.0 - pfr));
wood *= 1.0 - 0.30 * post * railm;
// 外侧立面压暗 + 桥头暗土收口
wood *= mix(0.45, 1.0, smoothstep(0.03, 0.26, wear));
float abut = 1.0 - smoothstep(0.14, 0.32, wa_raw);
wood = mix(wood, vec3(0.395, 0.345, 0.275) * (0.85 + 0.15 * h), abut * 0.75);
// 水面落影：偏移 (12,6) 采样 road_mask，强度 0.34
col *= 1.0 - 0.34 * wsub * texture(road_mask, (w - vec2(12.0, 6.0)) / world_size).r * (1.0 - smoothstep(0.15, 0.50, ra)) * wa;
```

| 参数 | p2z4（旧） | p2z5（现行） | 目的 |
| ---- | ---- | ---- | ---- |
| 木板周期 | 7.4 px | 6.0 px（`along/6.0 + 0.30·sin(across·0.04)`） | 更细密，桥头收口可读 |
| 逐板深浅 | `board=sin(along·0.11)` 长周期渐变 | 每板独立 hash `fract(sin(idx·12.9898+4.1)·43758.5453)` | 消除斜抹渐变，像逐块木板 |
| 板缝 | `smoothstep(0.76,0.995,plank)` ×0.20 | `1−smoothstep(0.03,0.14,fract(pf))` ×0.22 | 缝细而利落 |
| 木色 | (0.475,0.395,0.275)→(0.615,0.530,0.375) | (0.420,0.355,0.275)→(0.545,0.475,0.375) | 更灰更暗，靠栏杆对比提神 |
| 栏杆 | 无（仅暗边梁 mix 0.60） | wear 0.28–0.70 带内 mix 栏顶色 (0.60,0.52,0.40)×0.85；外缘 `mix(0.78,1.0,smoothstep(0.30,0.50,wear))`；立柱每 14 px 压暗 0.30 | 俯视两条纵向栏杆 + 短柱，远景可读出「桥」 |
| 外侧立面 | `mix(0.72,1.0,smoothstep(0,0.10,wear))` | `mix(0.45,1.0,smoothstep(0.03,0.26,wear))` | 右下侧更深的立面压暗，暗示桥面厚度 |
| 桥头 | `×mix(1.06,1.0,smoothstep(0.10,0.30,wa_raw))` | `abut=1−smoothstep(0.14,0.32,wa_raw)`，mix 暗土 (0.395,0.345,0.275)×(0.85+0.15h)×0.75 | 桥头混暗土收口，减轻木板硬切 |
| 水面落影 | 偏移 (7,3.5)、强度 0.26 | 偏移 (12,6)、强度 0.34、rail 带 `smoothstep(0.15,0.50,ra)` | 落影在桥右下水面可见 |

**p2z5 实测（p2z5 vs p2z4，逐像素 luma）：** river-bank |差|均值 0.00058、极值 +0.132/−0.181、|差|>0.02 共 6,231 px（1.06%）；village 4,835（0.82%）；out-2x 2,768（0.47%）；village-wide 1,211（0.21%）；map-fit 691（0.12%）；field-upper（无水）**0 px**。放大目视：桥面出现清晰横向板缝 + 逐板深浅、两侧栏杆带与立柱、桥头暗土收口，聚落宽桥在 zoom 1.0 可读出栏杆与木板。仍 OPEN：桥宽与路同宽；栏杆为程序化色带（无独立几何/立体柱）；无桥墩/独立桥台；渡口未区分。


### 4.7.3 p2z6：栏杆桥头淡出 + 外缘柱点（现行）

美术复审 p2z5 后判定「程序化桥方向成立，但栏杆在水线处硬切、立柱像横贯栏杆的短虚线」。p2z6 只改桥面分支的栏杆/立柱表达式；路向、触发、木板、木色、板缝、外侧立面、桥头混色、水面落影和其他图层全部不变。

```glsl
// 栏杆只在桥跨主体上出现，靠近两岸随 wsub 淡入/淡出。
float rail_fade = smoothstep(0.16, 0.50, wsub);
float railm = smoothstep(0.28, 0.42, wear) * (1.0 - smoothstep(0.52, 0.70, wear));
wood = mix(wood, rail_col, railm * 0.85 * rail_fade);

// 立柱：沿桥向仍是 14 px 周期，但 across 方向只落在每侧栏杆外半幅，形成小方点。
float pfr = fract((along + 7.0) / 14.0);
float post_along = 1.0 - smoothstep(0.0, 0.14, min(pfr, 1.0 - pfr));
float post_across = smoothstep(0.28, 0.34, wear) * (1.0 - smoothstep(0.40, 0.48, wear));
float post = post_along * post_across * rail_fade;
wood *= 1.0 - 0.34 * post;
```

| 参数 | p2z5（旧） | p2z6（现行） | 目的 |
| ---- | ---- | ---- | ---- |
| 栏杆端头 | `railm` 直接 mix，靠岸处随 `wsub` 桥面整体出现/消失 | `rail_fade=smoothstep(0.16,0.50,wsub)` 额外缩放栏杆色带 | 减轻栏杆线在水线/桥头突然截断 |
| 立柱纵向形状 | 14 px 周期，半宽 `smoothstep(0,0.16,...)`，压暗整条 `railm` | `post_along` 半宽收到 0.14，再乘外半幅 `post_across` | 从横向短杠/虚线改为栏杆外缘的小方点 |
| 立柱横向位置 | 整条栏杆宽度 | `wear 0.28–0.34` 起、`0.40–0.48` 结束的外侧窄带（两侧对称） | 柱点贴栏杆外缘，不压满栏板 |
| 立柱对比 | `wood *= 1−0.30·post·railm` | `wood *= 1−0.34·post`（`post` 已含 `rail_fade` 与横向遮罩） | 小面积点可以略加深，但总影响面积更小 |

**p2z6 实测（p2z6 vs p2z5，逐像素 luma）：** river-bank |差|均值 0.00002、极值 +0.117/−0.052、|差|>0.02 共 **158 px（0.027%）**；village 143 px（0.024%）；out-2x 74；village-wide 35；map-fit 19；field-upper **0 px**。变化集中在栏杆端头和外缘柱点，整体桥形/木色/板缝与 p2z5 基本一致；这是低成本遮罩修正，不构成真实桥台、端柱或栏杆几何。

**p2z6 后美术复核遗留（2026-12-17，OPEN，本轮明确不改）：** 参考 `validation/godot/p2z6-m8/p2z6-bridge-detail-zoom.png`，桥体在视觉上应保持等宽，但当前桥面直接跟随 `road_mask` 的覆盖宽度、`wear` 剖面以及 `wsub` / `abut` / `rail_fade` 的软过渡，桥头和弯道处会显得收窄或大小不稳定。后续不应继续只调栏杆色带；需要独立桥体几何、沿道路中心线生成的固定宽度桥面 mask，或专用桥精灵/桥台套件来保证等宽与端头收口。OPEN 汇总见 §7。

### 4.7.4 p2z7：陆地土路车辙 / 路面层次第一版（现行）

p2z7 不碰桥分支、水面、岸带、植被、聚落和布局，只在普通陆地道路 `road` 调色后增加低对比车辙。第一版曾复用桥的 30 px 半径与 15° 方向量化：宽主干路在采样圆仍处于路面内部，二阶矩各向异性不足，车辙被方向置信度淡出；量化方向也不适合弯道。现行实现改为 **24/48 双尺度方向采样 + 连续切线 + 法线截面估宽**。

```glsl
// 仅陆地、非桥头水面段启用。
if (ra > 0.35 && wsub < 0.35) {
  // 12 方向 × 2 半径；近半径权重 0.65，远半径权重 1.0。
  // theta = 0.5 * atan(2*mxy, mxx-myy)；陆地道路不做 15° 量化。
  // 沿法线 -64..+64、步长 4 扫描 R>0.22，得到 min_s/max_s。
  center_s = (min_s + max_s) * 0.5;
  half_w   = clamp((max_s - min_s) * 0.5, 6.0, 42.0);
  lateral  = -center_s;

  // 左右辙距略不对称并沿纵向慢漂；辙宽随路宽缩放。
  wander  = sin(along * 0.028 + sin(along * 0.011) * 2.0);
  track_l = half_w * (0.395 + 0.022 * wander);
  track_r = half_w * (0.425 - 0.018 * wander);
  track_w = clamp(half_w * 0.17, 2.4, 4.6);

  patch = clamp(0.62 + 0.22*sin(along*0.045 + 1.7)
                    + 0.16*sin(along*0.013 + 4.2), 0.32, 1.0);
  rut = max(rut_l, rut_r) * patch * dir_fade * width_fade * shore_fade;

  rut_col = road * vec3(0.78, 0.745, 0.665);
  road = mix(road, rut_col, rut * 0.22);
}
```

| 参数 | p2z7 取值 | 目的 / 备注 |
| ---- | ---- | ---- |
| 启用门槛 | `ra>0.35`、`wsub<0.35` | 只在较实路面与非桥跨水段生成；桥头由 `shore_fade=1-smoothstep(0.05,0.30,wsub)` 淡出 |
| 方向采样 | 12 向；r=24 权重 0.65、r=48 权重 1.0 | 兼顾窄路与宽主干路；连续 `theta` 跟随弯道，15° 量化仍只用于桥横板 |
| 方向置信 | `smoothstep(0.16,0.34,anisotropy)` | 路口/近似块状区域各向异性低时减弱，不强行画辙 |
| 截面扫描 | 法线 ±64 world px、步长 4、覆盖阈值 R>0.22 | 估中心与半宽；`half_w` clamp 到 6–42 px |
| 辙痕位置 | 左 `0.395±0.022`、右 `0.425∓0.018` 倍半宽 | 避免完全等距轨道感；慢漂频率 0.028/0.011 |
| 辙痕宽度 | `clamp(half_w*0.17,2.4,4.6)` world px | 软边 `smoothstep(track_w*0.25,track_w,d)`，不是硬线 |
| 纵向断续 | 两个低频正弦叠加，clamp 0.32–1.0 | 表现压实程度变化；不使用高频颗粒，避免回到噪点路面 |
| 颜色强度 | `rut_col=road*(0.78,0.745,0.665)`，mix 系数 `rut*0.22` | 比固定深棕更贴近当前路色；整体保持低对比 |
| 路心尘土 | 高斯宽度 `half_w*0.16`，色 `(0.720,0.632,0.392)`，最大 0.045 | 轻微拉开两条辙之间的路心层次 |
| 宽路/路口淡出 | `1-smoothstep(40,52,half_w)` | 超宽路口、聚落广场等截面不稳定区域不画双辙 |

**p2z7 实测（p2z7 vs p2z6，逐像素 luma）：** village |差|均值 −0.00021、|差|>0.02 共 **1,853 px（0.314%）**；river-bank 1,572 px（0.267%）；out-2x 1,285 px（0.218%）；map-fit 471；village-wide 473；field-upper **0 px**；所有视图均无 |差|>0.05。变化仅落在道路范围，桥、水、岸、植被与农田未变。AI 初筛结论为 **CONDITIONAL PASS（仅作为低对比程序化车辙探针）**：zoom 1.0 主干路与聚落环路可读出压实辙痕，zoom 0.5 不抢整体地形；这不等于真人美术批准，也不代表真实道路系统已完成。对照图：`validation/godot/p2z7-m8/p2z7-vs-p2z6-road-rut-compare.png`、`p2z7-road-rut-detail-zoom.png`。

**p2z7 遗留 OPEN：** 当前没有道路中心线图/道路 UV/ signed distance，辙距与路宽靠逐片段法线扫描估计；急弯、岔口、广场和超宽路面会淡出或不稳定。车辙只是颜色变化，没有泥坑、碎石、积水、蹄印/脚印、道路等级差异或车辆模拟；后续若真人美术认可方向，应优先接正式道路中心线数据或专用道路材质/贴花，而不是继续堆全局 shader 分支。

### 4.7.5 p2z9 程序化正俯视屋顶（`main.gd::TopDownHouse`）

p2z8 的 ComfyUI 单体 prompt 未得到干净屋顶 footprint 后，p2z9 不改聚落数据，只替换房屋绘制。位置仍由 seed `20261229` 在椭圆 `cx=-820, cy=-460, rx=389, ry=173` 内采样 14 个点；宽 `30–44`、深 `26–38` world px 不变，`z_index=int(py)+1520` 不变。

| 参数 | 现行值 |
| ---- | ---- |
| 屋顶类型概率 | 红陶瓦 `roll<0.58`；灰木瓦 `0.58≤roll<0.82`；茅草 `roll≥0.82` |
| 朝向 | `rad>0.30` 时 62% 取椭圆切线、38% 取径向，再加 ±0.14 rad；内圈随机 ±0.32 rad |
| 檐口 | 底层深色矩形，屋面内缩 `eave=1.0 px` |
| 屋脊 | 沿较长轴；左/上亮坡与右/下暗坡模拟左上光照；1.5 px 深色脊底 + 0.8 px 亮色脊线 |
| 材质行间距 | 陶瓦 3.5 px、木瓦 2.9 px、茅草 3.9 px；1 px 低透明行线 |
| 单体色差 | 每栋亮度标量 `U(0.94,1.06)` |
| 阴影 | 三层低透明度展开矩形，右下偏移，最高 alpha 0.06；与树影方向一致 |
| 已移除 | 第一版 3 px 小烟囱在目标尺度读作杂点，美术收敛时删除；不代表最终不做烟囱 |

**p2z9 实测（p2z9 vs p2z7，逐像素 luma）：** village |差|均值 +0.00033、|差|>0.02 共 **31,422 px（5.327%）**；village-wide 7,865（1.333%）；out-2x 6,665（1.130%）；map-fit 1,997（0.339%）；field-upper 4,937（0.837%，差异包围盒 `(830,491)–(1023,575)`，为该视图右下边缘扫到的两栋房屋）；river-bank **0 px**。最大明暗差来自屋顶替换本身；地形、水、路、桥、农田和 1007 个精灵节点未改。AI 初筛为 **CONDITIONAL PASS（聚落屋顶体量/材质方向探针）**，不是真人美术批准或可复用建筑资产。对照：`validation/godot/p2z9-m8/p2z9-vs-p2z7-roof-compare.png`、`p2z9-roof-detail-zoom.png`。

**p2z9 遗留 OPEN：** 旧随机椭圆布局仍存在房屋重叠、压田和缺少院落/临街关系；朝向只是椭圆切线/径向启发式，不是道路中心线或入口解算。屋面线是程序示意，不是审核过的陶瓦/木瓦/茅草贴图或屋顶图集；无门窗、山墙、烟囱、老虎窗、L 形翼房、围栏、井、院落和公共建筑层级。zoom 0.25 下材质行会平均成色块，尚未设计建筑 LOD。

### 4.7.6 p2z10 沿街聚落布局修正（`m8_village_layout_p2z10.py` + `village-layout-p2z10.json`）

p2z10 不改 p2z9 屋顶绘制器，只替换房屋布局输入。道路中心线由 `road_mask.png` 拟合为椭圆 `cx=-820, cy=-460, rx=390, ry=170`；mask 为 2048×1152，1 mask px = 2 world px，地形原点 `(-2048,-1152)`。布局 seed `20261230`，在南弧 58°–146° 放 8 栋、东北弧 294°–334° 放 4 栋，共 **12** 栋；宽 31.0–39.1、深 28.0–34.0 world px。数量从 p2z9 的 14 降为 12 是因为本轮不移动/删除既有灌木，也不做正式地块征收；恢复 14 户或更高密度需要显式地块细分与灌木迁移，不能用重叠、压田或落水位置凑数。

| 参数 | p2z10 现行值 |
| ---- | ---- |
| 弧长开间 | 每段按弧长均分；候选角度仅在目标位附近 ±0.018 rad 修位，切向正弦抖动 ≤1.2 px |
| 法向退距 | 道路椭圆内侧 32–74 world px，按 2 px 步长搜索；经验偏好退距 40–48 px |
| 朝向 | 椭圆切线 + 确定性正弦微扰 ±0.012 rad；屋脊沿局部 x/长轴 |
| 房屋碰撞 | 含 1 px 檐口外扩的旋转矩形（OBB），SAT 轴分离检查，目标山墙/檐间净距 6 px |
| 道路阈值 | 足迹道路覆盖 `q90≤0.24` 且 `max≤0.52`；门前射线最大道路覆盖 ≥0.50、外侧均值 ≥0.28 |
| 农田/水阈值 | 农田 `q90≤0.18` 且 `max≤0.55`；水面 `max≤0.14` |
| 植被避让 | 按灌木/树/林团/岩石近似圆半径检查，足迹净距 ≥1.0 world px；1007 个森林节点位置不变 |
| 屋顶类型/色差 | 生成 JSON 时沿用 p2z9 阈值：红陶 `<0.58`、灰木 `<0.82`、茅草其余；每栋亮度 `U(0.94,1.06)` |

**p2z10 实测布局极值：** 12 栋的足迹农田 `q90` 最大 **0.000**、水面 `max` 最大 **0.000**、道路 `q90` 最大 **0.2214**；最近植被近似净距 **1.82 px**；门前道路采样最大值最小 **1.000**、外侧均值最小 **0.792**。生成器最终成对 OBB（含檐口与 6 px 净距）检查通过。Godot 窗口渲染 placed 森林节点 **1007**、房屋 **12**，纹理 107,657,728 B，稳态 6.47–6.77 ms；draw call 为 map-fit 1879 / out-2x 528 / village 117 / village-wide 590 / field-upper 95 / river-bank 220。

**p2z10 vs p2z9 逐像素 luma：** village |差|>0.02 共 **33,870 px（5.742%）**、village-wide 8,479（1.438%）、out-2x 6,871（1.165%）、map-fit 2,136（0.362%）、field-upper 2,956（0.501%，来自视图边缘房屋位置变化）、river-bank **0 px**。地形、水、桥、车辙、农田和植被节点未改。AI 初筛为 **CONDITIONAL PASS（最小沿街布局/碰撞探针）**：重叠和压田问题在 mask/OBB 口径下消除，切线朝向使南弧与东北弧的沿街关系更易读；但这不是真人美术批准、最终村庄规划或主游戏集成。对照：`validation/godot/p2z10-m8/p2z10-vs-p2z9-layout-compare.png`、`p2z10-layout-detail-zoom.png`、`p2z10-layout-plan.png`。

**p2z10 遗留 OPEN：** 两排房屋仍偏稀疏、规整，缺少第二进/内圈院落、篱笆、入户小路、水井、公共建筑层级和真实入口解算；门前道路连通只由 mask 射线近似，不是门、院落路径或道路图。既有灌木仍限制可建地块，若恢复 14 栋或提高密度，需要地块编辑与灌木迁移；椭圆道路中心线不能替代未来模拟层路网、岔口和桥头几何。p2z9 屋面材质/构件 LOD 与 p2z6 桥等宽问题均未在本轮解决。

### 4.7.7 p2z11 31° 房屋立面/落地锚点探针（`ObliqueHouse`，复用 p2z10 布局）

p2z11 不改 p2z10 的位置、尺寸、`yaw`、道路/农田/水/植被 mask 或 OBB 碰撞数据，只替换 Godot 内房屋绘制方式。口径来自 AGENTS §3.1 与 VIS-019：地形、道路、农田、水系、mask、碰撞、选址和模拟 footprint 仍按 2D 正俯视数据组织；建筑作为立体表现对象，采用约 **31° 偏离垂直**（等效视线相对水平约 59°）的近正交投影，屏幕上方为北，相机从南侧观看。

| 参数 | p2z11 现行值 |
| ---- | ---- |
| 地面 y 投影系数 | `cos(31°)=0.85717` |
| 高度 z 投影系数 | `sin(31°)=0.51504`；屏幕坐标 `P(lx,ly,z)=R(yaw)·(lx,ly)·(1,0.85717)−(0,z·0.51504)` |
| 墙体/屋顶高度 | 墙高 12.5 local px，屋脊高 10.5 local px；檐口外挑 1.5 px |
| 可见立面选择 | 对 OBB 四边外法线做世界坐标变换，绘制世界 `+y`（朝南）分量为正的边；主门窗放在朝南程度最高的边 |
| 立面构件 | 石基高 2.1 px、顶梁/立柱 alpha 0.62、门宽约 4.6 px、窗宽约 3.4 px；长边 ≥31 px 时两窗，否则按边长减少窗数 |
| 墙面色板 | 红陶屋对应 `#B9A585/#967D61`，灰木屋 `#7D6D5B/#665748`，茅草屋 `#B8A171/#967D56`；屋顶三色沿用 p2z9 |
| 接触影 | 投影后的地面 OBB 向右下偏移 `(2.0,3.0)`，使用低透明暖黑多边形；不使用烘焙房屋阴影贴图 |
| 排序 | 房屋根节点仍为 `z_index=int(py)+1520`；竖向屋顶只改变绘制轮廓，不改变模拟 footprint 或排序数据 |

**p2z11 实测（p2z11 vs p2z10，逐像素 luma）：** village |差|>0.02 共 **15,653 px（2.654%）**、village-wide 3,932（0.667%）、out-2x 3,221（0.546%）、map-fit 980（0.166%）、field-upper **0 px**、river-bank **0 px**。Godot 窗口渲染 placed 森林节点 **1007**、房屋 **12**，纹理 107,657,728 B，稳态 6.50–6.77 ms（冷启动 8.07 ms）；draw call 为 map-fit 2127 / out-2x 755 / village 365 / village-wide 838 / field-upper 95 / river-bank 220。

**AI 初筛：CONDITIONAL PASS（最小 31° 体量/南墙/接触锚点探针），不是最终美术通过。** zoom 1 下房屋已从 p2z10 的无立面屋顶薄片变为可读出屋顶坡向、浅色墙面、门窗、石基和落地阴影的小体量；field-upper/river-bank 零像素变化，说明地形、桥、水和植被视图未被连带修改。对照：`validation/godot/p2z11-m8/p2z11-vs-p2z10-facade-compare.png`、`p2z11-facade-detail-zoom.png`、`m8-p2z11-maxzoom-sheet.png`。

**p2z11 遗留 OPEN：** 屋顶坡度、檐口厚度、山墙、门窗比例、墙面材质和 LOD 仍为程序示意，zoom 0.5 以下线条可能发碎；混合朝向的屋脊/山墙可见性、门向与真实入户路径仍需结合道路中心线复核；竖向轮廓不改变碰撞、选址、z 排序和模拟 footprint。p2z10 布局稀疏规整、院落/第二进/公共建筑缺失，以及 p2z6 桥等宽问题均未在本轮关闭。

### 4.8 实测复核（p2z3 vs p2z2，同视图逐像素 luma）

| 视图 | 变化均值 | 绝对差均值 | 最暗 | abs差>0.02 px | abs差>0.05 px | abs差>0.10 px |
| ---- | ---- | ---- | ---- | ---- | ---- | ---- |
| river-bank | −0.00164 | 0.00164 | −0.257 | 8,272（1.40%） | 6,974 | 4,654 |
| village | −0.00129 | 0.00129 | −0.254 | 6,708（1.14%） | 5,576 | 3,778 |
| out-2x | −0.00073 | 0.00073 | −0.255 | 3,741（0.63%） | 3,134 | 2,101 |
| village-wide | −0.00032 | 0.00032 | −0.254 | 1,679（0.28%） | 1,399 | 938 |
| map-fit | −0.00018 | 0.00018 | −0.246 | 947（0.16%） | 790 | 531 |
| field-upper（无水） | 0.0000 | 0.0000 | 0 | 0 | 0 | 0 |

变化只出现在桥面覆盖的路×水重叠像素（比黄路带暗约 0.25），整体亮度均值变化 ≤0.0017；无水无桥的 field-upper 逐像素 0 变化；其他层未改。

## 5. 其他图层现行参数（速查）

| 图层 | 参数 | 值 / 公式 |
| ---- | ---- | ---- |
| 地形混合 | one-hot mask `mask_tex`（R 草 / G 土 / B 岩）归一 | `m /= max(m.r+m.g+m.b, 1e-4)` |
| 地形着色 | `terrain()` | `bg = base(w/world_size)`；`lg = luma(bg)/mean_t`；`clamp(detail(w/tile_t)·lg, 0, 1)` |
| 路网 | 覆盖 `rm.r`、磨损 `rm.g` | `road = mix(road_edge, road_center, wear)`；斑驳 `road *= 0.95 + 0.05·sin(w.x×0.05)·sin(w.y×0.043)`；p2z7 在普通陆地路段追加低对比双车辙与路心尘土；叠在水面之上 |
| 陆地车辙（p2z7） | `ra>0.35`、`wsub<0.35` | 24/48 双尺度、12 向二阶矩连续路向；法线 ±64 px 扫描估中心/半宽；辙位 `0.395/0.425·half_w` 带慢漂移，辙宽 `clamp(half_w*0.17,2.4,4.6)`；`rut_col=road*(0.78,0.745,0.665)`、mix 强度 `rut*0.22`；方向/超宽路/桥头均 fade（详见 §4.7.4） |
| 跨河桥面（p2z6） | `wsub = smoothstep(0.10, 0.38, wa_raw)` 且 `ra>0.001` | 路向：12 向圆周（r=30）二阶矩 + 15° 量化；横板周期 6 px、逐板 hash 木色与板缝同 p2z5；栏杆 `railm` 乘 `rail_fade=smoothstep(0.16,0.50,wsub)`；柱点 `post_along`（14 px 周期）× `post_across`（wear 0.28–0.48 外半幅）× `rail_fade`，压暗 0.34；外侧立面、桥头暗土、水面落影同 p2z5（详见 §4.7.3）；p2z7 车辙在 `wsub` 段淡出且不进入该桥面分支 |
| 农田 | 覆盖 `fm.r`、作物 `fm.g`（0 麦 → 1 菜） | `field = mix(field_wheat, field_green, crop)`；垄行 `field *= 0.93 + 0.07·(0.5+0.5·sin(w.y×0.35 + w.x×0.12))`；低频 `field *= 0.97 + 0.03·sin(w.x×0.021)·sin(w.y×0.019)`；叠在路网之上 |
| 阴影着色 | `shadow.gdshader` | `blend_mul`；`a = tex.a × strength`；水面裁影 `a *= 1 − smoothstep(0.10, 0.35, water_mask.r)`；`COLOR = mix(1, tint, a)` |
| 阴影分型 | `SHADOW` | tree [0.30, 0.10, 1.00, 0.60]；bush [0.25, 0.08, 0.45, 0.55]；scree [0.20, 0.06, 0.35, 0.45]（依次为偏移 x、偏移 y、强度、宽比）；4 项里第 3 项作为 strength，树类改用剪影贴图时取 `strength × atten` |
| 暗斑宽 | `SHADOW_W` | 1.20 × 冠幅（灌木/碎石/芦苇贴地平斑） |
| 树冠剪影（p2v/p2w/p2x） | `shadow-crown-params-p2x.json` | `sigma_f=0.10`（×冠幅）；`smoothstep=[0.24, 0.90]`；`kx=0.62`、`ky=0.21`（投影方向，朝 +x 偏下）；`squash_y=0.72`；`cx_f=0.34`、`cy_f=0.10`；`taper=0.40` |
| 重叠软上限（p2w） | `shadow-overlap-atten.json` | `C_CAP=1.0`、`FOOT_R=0.55`；`f_i = 1/(1 + D_i/C_CAP)`；`D_i = Σ strength_j·clamp(1 − d_ij/(R_i+R_j), 0, 1)`；`R = FOOT_R×crown×scale`；862 个系数与 `forest-layout.json` 同序 |
| flip 镜像（p2w） | `forest-layout.json` 的 `flip` | 862 个树类精灵中 309 个启用（阔叶 b 97/173、c 100/175、针叶 a 46/97、b 41/79、林团 25/44） |
| 剪影贴图 | `shadow-crown-*.png` | 树类 5 模板 ×（正常 + flip）= 10 张，按画布像素 1:1 生成 |
| 岸边装饰（p2z2） | `forest-layout-p2z2.json`（`harness/m8_shore_decor_p2z2.py`，seed 20261232） | 成丛芦苇 60 丛 121 株：`l3-reed-cattail-a` 45% / `l3-reed-bundle-a` 55%，丛内 2–4 株（实得均值 2.0）、丛内距 5–12 px、丛心距既有 ≥14 px、scale 0.80–1.08、flip 50%、tint U(0.94,1.06) 带通道抖动；岸石 24 个：`l3-rock-scree-3q-b`，scale 0.34–0.52、water R<0.36、与任何精灵 ≥16 px、岸石间 ≥80 px、tint U(0.94,1.04)；均落在 p2q 岸带口径内（water R [0.05,0.30) 浅边环 + 紧邻外侧草地，grass_w>0.60，避开路网/农田/聚落/深水邻域，岸石不做深水邻域检查）；新增节点 `layer=shore / shore_rock`；新节点阴影衰减系数缺省 1.0（软上限只针对密林树类） |

## 6. 工作流（用了哪些 workflow）

**结论先说：p2y 水面材质、p2z 岸带、p2z3–p2z6 桥面、p2z7 陆地车辙、p2z9 屋顶、p2z10 聚落布局和 p2z11 房屋立面均未使用任何 AI 生图 / ComfyUI workflow。** `workflows/` 目录下的 `wf-green-a-*/wf-rock-a-*/wf-wheat-a-*/wf-tree-a-*`（R1–R6）是地表与树的 AI 候选生成记录；`wf-house-*-p2z8-*` 是房屋 AI 探针且未通过初筛。水面、岸线、桥、车辙、p2z9 屋顶和 p2z10 布局均为 **100% 程序化**（数值脚本生成贴图/布局、Godot shader 或 `_draw()` 图元），可离线复算、无模型许可负担。

**后续若生成桥、河岸装饰、建筑或其他 AI 图片候选，统一提交到 ComfyUI 地址 `http://10.1.1.200:8188`**；必须保存 API workflow JSON、提示词 ID/版本、模型/LoRA、seed、输出文件哈希、ComfyUI `prompt_id` 与生成时间，不能把 Godot 截图或程序化 shader 输出登记为 ComfyUI 生成。

**p2y 水面链路（按执行顺序）：**

| 步 | 做什么 | 脚本 / 文件 | 输入 → 输出 | 产物入库位置 |
| ---- | ---- | ---- | ---- | ---- |
| 1 | L4 水文 mask（覆盖 + 水深） | `harness/m7_water_mask.py` | 确定性公式 + seed 20261226 → `water_mask.png` | 沿用 L4，harness 快照内 |
| 2 | 生成水纹细节贴图 | `harness/m8_water_detail.py` | seed 20261217 → `water_detail.png`、`water_detail-meta.json`、`water_detail_preview.png` | `harness/godot-harness-p2y-m8/`（三件均入库） |
| 3 | 改 shader 水面段 | `harness/godot-harness-p2y-m8/stitch.gdshader` | 接入 `water_detail` / `water_tile`，§4.3 公式 | 快照内 |
| 4 | 改载入与输出 | `harness/godot-harness-p2y-m8/main.gd` | 读 `water_detail.png`、设 `water_tile=(256,256)`、ROOT 指 p2y、截图前缀 `m8-p2y-` | 快照内 |
| 5 | 引擎渲染 6 视图 | Godot 4.7.2 窗口模式 | §1 命令 → `shots/m8-p2y-*.png` | 运行目录（快照外） |
| 6 | 验收归档 | `harness/p2y_m8_archive.py` | 截图 + 逐像素 luma 对比 → `validation/godot/p2y-m8/` | 6 图、overview/maxzoom sheet、`p2y-vs-p2x-water-compare.png`、`p2y-water-detail-offline.png`、`p2y-m8-godot-stats.json` |
| 7 | 回写文档与校验 | 文档提交 + `python scripts/validate_art_pipeline.py` + `python -m unittest discover -s tests` | — | `PASS:`，单测 4 项 OK |
| 8（p2z） | 河岸带 | 无新脚本/新贴图；只改 `harness/godot-harness-p2z-m8/stitch.gdshader` 水面段（复用 `water_detail.r` 与 `detail_soil` 做斑驳与颗粒）+ `main.gd` 改 ROOT/前缀 | 同上 Godot 渲染 6 视图 | `harness/godot-harness-p2z-m8/`；`harness/p2z_m8_archive.py` → `validation/godot/p2z-m8/`（6 图、overview/maxzoom sheet、`p2z-vs-p2y-bank-compare.png` 三栏、`p2z-m8-godot-stats.json`） |
| 9（p2z2） | 岸边装饰加密 | `harness/m8_shore_decor_p2z2.py`（seed 20261232）：在 `forest-layout-p2r.json` 之后追加成丛芦苇 + 缩小版岸石 → `M8-FOREST/validation/forest-layout-p2z2.json` + stats；`D:\kudi-godot\map-pilot05-p2z2-m8-harness`（p2z 拷贝，仅换 ROOT/前缀与 forest-layout.json） | Godot 渲染 6 视图 | `harness/godot-harness-p2z2-m8/`；`harness/p2z2_m8_archive.py` → `validation/godot/p2z2-m8/`（6 图、overview/maxzoom sheet、`p2z2-vs-p2z-shore-compare.png` 三栏、`p2z2-m8-godot-stats.json`）；layout 与 stats 在 `M8-FOREST/validation/` |

| 10（p2z3） | 跨河桥面占位 | 无新脚本/新贴图；只改 `harness/godot-harness-p2z3-m8/stitch.gdshader` 路网段（`wsub` 桥面分支，§4.7 公式）+ `main.gd` 改 ROOT/前缀；harness `D:\kudi-godot\map-pilot05-p2z3-m8-harness`（p2z2 拷贝） | Godot 渲染 6 视图 | `harness/godot-harness-p2z3-m8/`；`harness/p2z3_m8_archive.py` → `validation/godot/p2z3-m8/`（6 图、overview/maxzoom sheet、`p2z3-vs-p2z2-bridge-compare.png` 三栏、`p2z3-m8-godot-stats.json`） |
| 12（p2z5） | 桥结构识别 | 无新脚本/新贴图；只改 `harness/godot-harness-p2z5-m8/stitch.gdshader` 路网段桥面分支（栏杆/立柱/外侧立面/桥头暗土/逐板 hash/落影加大，§4.7.2）+ `main.gd` 改 ROOT/前缀；harness `D:\kudi-godot\map-pilot05-p2z5-m8-harness`（p2z4 拷贝） | Godot 渲染 6 视图 | `harness/godot-harness-p2z5-m8/`；`harness/p2z5_m8_archive.py` → `validation/godot/p2z5-m8/`（6 图、overview/maxzoom sheet、`p2z5-vs-p2z4-bridge-compare.png` 三栏、`p2z5-m8-godot-stats.json`） |
| 11（p2z4） | 桥面观感重做 | 无新脚本/新贴图；只改 `harness/godot-harness-p2z4-m8/stitch.gdshader` 路网段桥面分支（细横板 + 逐板深浅 + 边梁/外缘 + 桥头提亮 + 水面落影，§4.7.1）+ `main.gd` 改 ROOT/前缀；harness `D:\kudi-godot\map-pilot05-p2z4-m8-harness`（p2z3 拷贝） | Godot 渲染 6 视图 | `harness/godot-harness-p2z4-m8/`；`harness/p2z4_m8_archive.py` → `validation/godot/p2z4-m8/`（6 图、overview/maxzoom sheet、`p2z4-vs-p2z3-bridge-compare.png` 三栏、`p2z4-m8-godot-stats.json`） |
| 13（p2z6） | 栏杆端头/柱点修正 | 无新脚本/新贴图；只改 `harness/godot-harness-p2z6-m8/stitch.gdshader` 桥面栏杆段（`rail_fade`、`post_along×post_across`，§4.7.3）+ `main.gd` 改 ROOT/前缀；harness `D:\kudi-godot\map-pilot05-p2z6-m8-harness`（p2z5 拷贝） | Godot 渲染 6 视图 | `harness/godot-harness-p2z6-m8/`；`harness/p2z6_m8_archive.py` → `validation/godot/p2z6-m8/`（6 图、overview/maxzoom sheet、`p2z6-vs-p2z5-bridge-compare.png`、`p2z6-bridge-detail-zoom.png`、stats） |
| 14（p2z7） | 陆地土路车辙/路面层次 | 无新生成贴图；复用 `road_mask.png`，只改 `harness/godot-harness-p2z7-m8/stitch.gdshader` 普通道路段（双尺度路向、法线估宽、软车辙/路心尘土，§4.7.4）+ `main.gd` 改 ROOT/前缀；harness `D:\kudi-godot\map-pilot05-p2z7-m8-harness`（p2z6 拷贝） | Godot 窗口模式渲染 6 视图 | `harness/godot-harness-p2z7-m8/`（含 `road_mask.png`）；`harness/p2z7_m8_archive.py` → `validation/godot/p2z7-m8/`（6 图、overview/maxzoom sheet、`p2z7-vs-p2z6-road-rut-compare.png`、`p2z7-road-rut-detail-zoom.png`、stats） |
| 15（p2z8） | 聚落房屋 AI 精灵探针（未接入 Godot） | ComfyUI `http://10.1.1.200:8188` + `sd_xl_base_1.0.safetensors`；prompt `MONSTER-TOP-DOWN-VILLAGE-HOUSE-SPRITE@0.1.0/0.2.0`；脚本 `harness/submit_house_p2z8.py`、`submit_house_p2z8_r2.py`；R1 seeds 20261291–20261294，R2 seeds 20261301–20261304 | 仅生成/下载/联系表初筛；未改 Godot harness、布局或占位房屋 | `outputs/house-*-p2z8-*.png`、两份 generation JSON、`workflows/wf-house-*-p2z8-*.json`、`validation/buildings-p2z8/`；AI 初筛不通过，详见该目录 README |
| 16（p2z9） | 程序化正俯视屋顶 | 无 ComfyUI/新贴图；p2z7 harness 拷贝为 `D:\kudi-godot\map-pilot05-p2z9-m8-harness`，只改 `main.gd` 的 ROOT/截图前缀、`_place_village_placeholders()` 朝向/类型与新增 `TopDownHouse` 绘制类（§3.3、§4.7.5） | Godot 窗口模式渲染 6 视图 | `harness/godot-harness-p2z9-m8/`；`harness/p2z9_m8_archive.py` → `validation/godot/p2z9-m8/`（6 图、overview/maxzoom sheet、`p2z9-vs-p2z7-roof-compare.png`、`p2z9-roof-detail-zoom.png`、stats） |
| 17（p2z10） | 沿街聚落布局修正 | `harness/m8_village_layout_p2z10.py` 读取 p2z9 harness masks 与 `forest-layout.json`，输出 `M8-FOREST/validation/village-layout-p2z10.json` 和布局预览；p2z9 harness 拷贝为 `D:\kudi-godot\map-pilot05-p2z10-m8-harness`，`main.gd` 改为读取布局 JSON，屋顶绘制类不变（§4.7.6） | Godot 窗口模式渲染 6 视图；`harness/p2z10_m8_archive.py` 归档对照、放大和 stats | `harness/godot-harness-p2z10-m8/`；`validation/godot/p2z10-m8/`（6 图、overview/maxzoom sheet、布局预览、`p2z10-vs-p2z9-layout-compare.png`、`p2z10-layout-detail-zoom.png`、stats） |
| 18（p2z11） | 31° 房屋立面/锚点探针 | p2z10 harness 拷贝为 `D:\kudi-godot\map-pilot05-p2z11-m8-harness`；布局 JSON 不变，`main.gd` 取消房屋根节点旋转，新增 `ObliqueHouse` 投影器，按世界南向选择可见墙/山墙并绘制门窗、石基和接触影（§4.7.7） | Godot 窗口模式渲染 6 视图并保存 `p2z11-run.log`；`harness/p2z11_m8_archive.py` 归档 p2z10/p2z11 对照、3× 放大和 stats | `harness/godot-harness-p2z11-m8/`；`validation/godot/p2z11-m8/`（6 图、overview/maxzoom sheet、`p2z11-vs-p2z10-facade-compare.png`、`p2z11-facade-detail-zoom.png`、stats、日志） |

**相关但本轮未改的既往工作流（同链路引用）：**

| 轮次 | 脚本 | 作用 |
| ---- | ---- | ---- |
| L4 | `harness/m7_water_mask.py` | 水文 mask（水域覆盖/水深） |
| L5 | `harness/m7_road_mask.py`、`harness/m7_field_mask.py` | 路网 mask、农田 mask |
| p2o/p2p | `harness/m8_forest_layout_p2o.py`、`m8_forest_layout_p2p.py` | 林带避让水域/路网/农田/聚落 + 补密（862 节点布局，沿用） |
| p2q/p2r | `harness/m8_shore_layout_p2q.py`、`m8_shore_layout_p2r.py` | 岸线过渡植被（芦苇/矮丛）布局 |
| p2v | `harness/m8_shadow_crown.py` | 树冠剪影投影贴图 + `shadow.gdshader` |
| p2w | `harness/m8_shadow_crown_p2w.py`、`m8_shadow_overlap.py` | 剪影 flip 镜像贴图；密林重叠软上限系数表 |
| p2x | `harness/m8_shadow_crown_p2x.py` | 剪影 sigma/smoothstep 定稿（§5 参数） |
| — | `harness/p2w_m8_archive.py`、`p2x_m8_archive.py`、`p2y_m8_archive.py` | 各轮验收归档（sheet、对照图、stats） |

**复现命令（PowerShell 7）：**

```powershell
# 1) p2z11 复用已生成的 p2z10 沿街布局；如需重算布局才运行：
python harness\m8_village_layout_p2z10.py
# 2) 同步 JSON 到 p2z11 harness 后，窗口模式渲染 6 视图（--headless 渲染会卡住）
Copy-Item "M8-FOREST\validation\village-layout-p2z10.json" "D:\kudi-godot\map-pilot05-p2z11-m8-harness\village-layout-p2z10.json" -Force
& "C:\App\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64_console.exe" --path "D:\kudi-godot\map-pilot05-p2z11-m8-harness" --resolution 1024x576 2>&1 | Tee-Object -FilePath "D:\kudi-godot\map-pilot05-p2z11-m8-harness\shots\p2z11-run.log"
# 3) 归档 + 校验
python harness\p2z11_m8_archive.py
python scripts\validate_art_pipeline.py
python -m unittest discover -s tests
```

## 7. 状态与 OPEN

- **颜色与权重全部是探针初值（CANDIDATE / PROPOSED）**，待真人美术定版；本文件只做事实登记，不改变任何资产状态。
- 河岸带（p2z）为程序化环带：只按 mask 覆盖度 `wa_raw` 取环，未区分受光/背光岸；岸带宽度/干湿色/断续强度均为初值。
- 岸边装饰（p2z2）为探针初值：成丛芦苇 60 丛 121 株 + 岸石 24 个；岸石复用碎石堆精灵缩小（非专用岸石素材）；无倒木/独立浅滩碎石精灵；密度、丛大小、岸石数量/尺度均待真人美术定版；芦苇/香蒲精灵本身为 AI 候选未过双审核/法务。
- 水纹为程序化噪声，不是手绘/实拍水体；**无流向**（未随河道方向拉伸/旋转水纹）、**无动画**（波纹流动/闪动）、**无方向性高光/反射**；`water_tile` 与各权重为试调取值。
- 岸影带只按 mask 的覆盖软边 `wa` 取中段（贴岸暗圈），未区分受光/背光岸。
- 调色板 `water_shallow/water_deep` 是 demo 抽样起点，p2y 未改，仍待美术定版。
- 跨河桥面（p2z6）为程序化木板占位 v4：木板/木色/桥头/落影参数沿用 p2z5（横板周期 6 世界 px、逐板 hash 深浅 (0.420,0.355,0.275)→(0.545,0.475,0.375)、板缝 0.22、外侧立面压暗 0.45、桥头暗土收口 (0.395,0.345,0.275)×0.75、水面落影偏移 (12,6) 强度 0.34、15° 量化与 r=30 采样）；p2z6 增加 `rail_fade=smoothstep(0.16,0.50,wsub)`，立柱改为 `post_along×post_across` 外缘小方点（每 14 px、压暗 0.34）；均为 PROPOSED。**逻辑桥面宽度当前跟随道路 mask，尚未满足“桥体等宽”的美术要求：道路宽度/磨损剖面变化、`wsub` 软过渡、桥头 `abut` 混色和栏杆淡出会让桥头或弯道视觉收窄、大小不稳定；该问题已记录为后续独立桥体几何/固定宽度桥面 mask/专用桥套件事项，不在 p2z6 继续微调。栏杆仍是程序化色带（无独立立体几何/端柱）；桥头淡入不是真实桥台；无桥墩；渡口未单独区分**；桥面风格待真人美术定版。
- 陆地土路车辙（p2z7）只是第一版程序化路面层次：依靠 `road_mask` 局部二阶矩与法线扫描估向/估宽，没有道路中心线、道路 UV、signed distance 或车辆轨迹数据；急弯、岔口、超宽路面、广场和桥头会淡出或不稳定。当前仅为低对比压实色差，不含泥坑、碎石、积水、脚印/蹄印、车辙深度、道路等级与磨损差异；是否采用该视觉方向仍待真人美术评审。
- 聚落布局（p2z10）只是最小沿街 footprint/碰撞探针：12 栋房屋在 mask/OBB 口径下避免重叠、压田和落水，并沿南弧/东北弧切线布置，但仍稀疏规整，无第二进院落、入户路径、篱笆、水井、公共建筑层级、真实门向/道路图解算；灌木未迁移，恢复 14 栋或加密需地块编辑。p2z11 已把建筑表现推进到 31° 屋顶 + 南/侧立面 + 落地接触的程序化探针，但屋面材质、门窗比例、山墙/烟囱/翼房、院落构件、建筑 LOD 和真人美术审核仍未完成；竖向投影不改变模拟 footprint。是否沿“模拟层/地块数据 + 程序化 footprint + 审核建筑图集/模型”继续，待真人美术评审。
- 其他 OPEN：岸坡裸土滩地口径（p2z 岸带为其程序化近似，非手绘滩地）、岸线专用精灵（AI 候选未过双审核/法务）、农田垄向、聚落院落/公共建筑与可复用建筑套件（P0）、密林偏疏、纹理移动端压缩未评估。

## 8. 变更记录

| 日期 | 基线提交 | 变更 |
| ---- | ---- | ---- |
| 2026-12-17 | `acfbaca`（p2y） | 初版登记：参数/配色/工作流为 p2y-m8 现行基线（水面水纹细节贴图为本轮新增；阴影/路网/农田/聚落为既往轮次沿用）。 |
| 2026-12-17 | `7298ce4`（p2z） | 河岸带探针：§3.1 增 3 色（湿泥/砂砾/水线）；§4.3 公式更新为 p2y 水材 + p2z 岸带（收窄水陆过渡、岸带断续、干湿渐变、水线断续，12 项新参数）；§4.5 增 p2z v1/v2；§4.6 增 p2z vs p2y 实测；§6 增第 8 步；基线改为 `7298ce4`。 |
| 2026-12-17 | `903ab22`（p2z2） | 岸边装饰加密探针：§2 精灵行改为 1007 节点；§5 增「岸边装饰（p2z2）」行（60 丛 121 株芦苇 + 24 岸石的分布/尺度/密度参数，seed 20261232）；§6 增第 9 步；§7 更新；基线改为 `903ab22`。 |
| 2026-12-17 | `d0007fe`（p2z3） | 跨河桥/渡口占位探针：§3.2 增木色 2 色（wood_dark/wood_light）；§4.7 增桥面片断公式、参数表（r=30/12 向、15° 量化、plank 0.42、seam 0.86–0.99 ×0.38、木纹、边梁）与 v1–v5 试调轨迹；§4.8 增 p2z3 vs p2z2 实测；§5 增「跨河桥面（p2z3）」行、路网行去掉「跨河为占位桥」括注；§6 增第 10 步；§7 更新；基线改为 `d0007fe`。 |
| 2026-12-17 | `8eba001`（p2z4） | 桥面观感重做：§3.2 木色改为 (0.475,0.395,0.275)/(0.615,0.530,0.375)；§4.7.1 增 p2z4 公式、参数对照表与实测；§5 跨河桥面行改为 p2z4；§6 增第 11 步；§7 更新；基线改为 `8eba001`。 |
| 2026-12-17 | `2e6b801`（p2z5） | 桥结构识别：§3.2 木色改 (0.420,0.355,0.275)/(0.545,0.475,0.375)，新增栏杆色/桥头暗土色；§4.7.2 增 p2z5 公式、参数对照表与实测；§5 跨河桥面行改为 p2z5；§6 增第 12 步；§7 更新；基线改为 `2e6b801`。 |
| 2026-12-17 | `45d480c`（p2z6） | 栏杆端头/柱点修正：§4.7.3 增 `rail_fade` 与 `post_along×post_across` 公式、对照表和像素实测；§5 跨河桥面行改为 p2z6；§6 增第 13 步；§7 更新；基线改为 `45d480c`。 |
| 2026-12-19 | `9c95b65`（p2z7） | 陆地土路车辙第一版：§3.2 增车辙乘色/路心尘土；§4.7.4 增双尺度路向、法线估宽、辙位/辙宽/断续/淡出公式与 luma 实测；§5 增陆地车辙行并更新路网/桥面边界；§6 增第 14 步与 p2z7 复现命令；§7 更新车辙 OPEN；基线改为 `9c95b65`。 |
| 2026-12-19 | `574b0b5`（p2z8 生成记录） | 聚落房屋 ComfyUI 探针 R1/R2 共 8 张；AI 初筛未得到可用正俯视单体，§6 增第 15 步与 `validation/buildings-p2z8/` 结论；不改变 p2z7 渲染基线。 |
| 2026-12-19 | `c474078`（p2z9） | 程序化正俯视屋顶第一版：§3.3 增陶瓦/木瓦/茅草与阴影色板；§4.7.5 增朝向、屋脊、材质行、阴影和 luma 实测；§6 增第 16 步与 p2z9 复现命令；§7 更新聚落 OPEN；基线改为 `c474078`。 |
| 2026-12-19 | `fefec4e`（p2z10） | 沿街聚落布局修正：§1/§2 更新为 12 栋 JSON 驱动布局与 p2z10 性能；§4.7.6 增椭圆中心线、弧段、mask/SAT/门前采样约束、实测极值和 luma；§6 增第 17 步与 p2z10 复现命令；§7 更新聚落 OPEN；基线改为 `fefec4e`。 |
| 2026-12-19 | `9998485`（p2z11） | 31° 房屋立面/锚点探针：复用 p2z10 布局，§1/§2 更新为 `ObliqueHouse`、yaw 投影和 p2z11 性能；§4.7.7 增 31° 分层投影、南墙/山墙/门窗/石基/接触影参数与 luma；§6 增第 18 步和复现命令；§7 更新建筑表现 OPEN；基线改为 `9998485`。 |
