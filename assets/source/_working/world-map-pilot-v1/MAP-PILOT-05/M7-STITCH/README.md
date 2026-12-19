# M7 世界地图拼接预览：草地 + 裸土 + 裸岩（CANDIDATE 技术对照）

**状态：** CANDIDATE / PROPOSED。把 M1 草地、T1 裸土、M3 裸岩三套候选材质 + 程序化 one-hot 分区 mask 拼成 4096×2304 世界地图，单 Shader 三地形 detail-on-base 加权渲染，验证「程序化定结构 → 审核贴图定视觉 → 渲染层保一致」最小整图闭环与比例口径（`docs/art-direction/world-map-pipeline-standard-v1.0.md` §6.3.1）。分区几何是 PROPOSED 占位，不代表世界地图已定稿；三套材质各自的许可/色板/风格 OPEN 项全部继承；不登记 manifest，不进入 approved/Release。

## 1. 做了什么

| 步骤 | 脚本 / 工程 | 产物 |
| ---- | ---- | ---- |
| 三标签 one-hot mask + 离线合成 | `../harness/m7_stitch_preview.py` | `validation/stitch-onehot-2048x1152.png`（R=草 G=土 B=岩）、`stitch-offline-composite-2048x1152.png`、`stitch-offline-preview-1942x1214.png`（对齐 demo 图取景）、`stitch-offline-preview-1024x576.png`、`stitch-stats.json` |
| 引擎内单 Shader 三地形渲染 | `../harness/godot-harness-m7-stitch/`（工程 `D:\kudi-godot\map-pilot05-stitch-harness`） | `../validation/godot/m7-stitch/`（7 张截图 + `m7-stitch-godot-stats.json` + `m7-stitch-overview-sheet.png` + `m7-stitch-maxzoom-sheet.png`） |
| L4 水文 mask（探针，seed 20261226） | `../harness/m7_water_mask.py` | `validation/water-mask-2048x1152.png`（R=水路覆盖软边 / G=水深 0 岸→1 深）、`water-mask-preview.png`、`water-mask-stats.json`；引擎接入见 `../validation/godot/p2k-m8/` |
| L5 路网 mask（探针，seed 20261227） | `../harness/m7_road_mask.py` | `validation/road-mask-2048x1152.png`（R=路面覆盖软边 / G=磨损 0 边缘→1 路心）、`road-mask-preview.png`、`road-mask-stats.json`；引擎接入见 `../validation/godot/p2l-m8/` |
| L5 农田 mask（探针，seed 20261228） | `../harness/m7_field_mask.py` | `validation/field-mask-2048x1152.png`（R=地块覆盖软边 / G=作物类型 0 麦→1 菜）、`field-mask-preview.png`、`field-mask-stats.json`；引擎接入见 `../validation/godot/p2m-m8/` |

## 2. 分区 mask（确定性，seed 20261220，PROPOSED 占位）

- 底图坐标 2048×1152（= 世界 4096×2304 × 0.5；1 底图像素 = 2 世界 px）。
- 几何：裸岩 = 右上主丘陵（椭圆 0.74W/0.28H，半径 0.20W×0.20H）+ 左下小露头（0.14W/0.83H）；裸土 = 中下斑块（0.38W/0.69H）+ 主丘陵南麓裸土带（0.66W/0.47H）；草地 = 其余。边界加 2D fBm 扰动；软边半带宽 16–44 底图 px（≈ 32–88 世界 px）。
- 编码：逐标签 one-hot（R=草、G=土、B=岩，8-bit，三通道归一后加权），沿用探针 J 结论，避免单通道索引在多方邻接时插值出错误类别。
- 面积占比：草 0.723 / 土 0.0376 / 岩 0.1199 / 过渡带（任一标签 >0.02 且多标签）0.1123。
- 代表点（世界坐标，供 max zoom-in 截图）：草地 (-72, 21)、裸土 (-371, 349)、裸岩 (495, -244)、草↔土边界 (-122, 214)、草↔岩边界 (1308, -106)。

## 3. 离线合成

每类地形各自 detail-on-base（detail 1024 @ 周期 1024 底图 px = 2048 世界 px；base 低频 2048×1152），再按 mask 加权求和：luma mean 0.5064、sd 0.1267、低频 sd（32×18）0.0962、RGB mean 136.7 / 136.3 / 72.5。

## 4. 引擎内验证（Godot 4.7.2 / Forward Plus / RTX 4060 Laptop，1024×576）

- 结构：单个 ColorRect 4096×2304 + `stitch.gdshader`（`w = VERTEX`；底图/mask `uv = w/world_size`；detail `uv = w/tile` tile=2048；mask 归一 `m/max(sum,1e-4)`，只对 m>0.001 的地形采样）。`mean_grass` 0.5396 / `mean_soil` 0.3478 / `mean_rock` 0.4307 均由脚本从底图实测。
- 运行计数：**draw call 1**，纹理显存 **54,493,184 B**（7 张常驻纹理），稳态帧时间 **6.5–6.7 ms**（首个 shot 8.07 ms 冷启动）。

| 截图 | zoom | 含义 | 画面 luma mean / sd | 低频 sd |
| ---- | ---- | ---- | ---- | ---- |
| `m7-map-fit.png` | 0.25 | 整张世界地图 4096×2304 适配视口 | 0.5063 / 0.1219 | 0.0924 |
| `m7-out-2x.png` | 0.50 | 拉远 2×（≈ demo 1942 取景的半分辨率版） | 0.4996 / 0.1107 | 0.0737 |
| `m7-maxzoom-grass.png` | 1.00 | **max zoom-in**：草地 | 0.5179 / 0.1061 | 0.0819 |
| `m7-maxzoom-soil.png` | 1.00 | max zoom-in：裸土斑块 | 0.4826 / 0.0973 | 0.0772 |
| `m7-maxzoom-rock.png` | 1.00 | max zoom-in：裸岩丘陵 | 0.4668 / 0.1138 | 0.0845 |
| `m7-maxzoom-soil-boundary.png` | 1.00 | max zoom-in：草↔土边界 | 0.4996 / 0.1026 | 0.0810 |
| `m7-maxzoom-rock-boundary.png` | 1.00 | max zoom-in：草↔岩边界 | 0.4714 / 0.1096 | 0.0837 |

- 引擎 vs 离线：`m7-map-fit` 对离线合成 2048×1152→1024×576 Lanczos：**MAE 1.78 / corr 0.9982**（差异来自缩小滤波）；`m7-out-2x` 对离线 crop (512,288)–(1536,864)：**MAE 0.036 / corr 1.0000**。
- 目检（按 §6.3.1 比例基线，zoom 1.0 = max zoom-in）：三地形过渡带软、无硬切边；草↔土、草↔岩边界波浪自然；过渡带内两侧语汇可辨；max zoom-in 下细节粒度与参考图同量级；整图（zoom 0.25）布局为占位，观感与 demo 的丰富度差距主要在缺 L3 精灵（树/林团/建筑）、水系与道路（L4/L5），而非材质本身。

## 5. 未完成与 OPEN

- 分区几何/带宽/位置为 PROPOSED 占位；真实地图分区应由程序化地形层（探针 G 之后续）输出，不以此拼图为准。
- 三套材质的既有 OPEN 全部继承：CC0 许可待真人/法务复核；色板初值待美术定版；写实扫描与手绘草/参考图风格口径差异；裸岩苔斑去留。
- 未接 L3 装饰精灵（树/林团/灌木/岩石）；L4 水系已出占位探针（`water-mask-2048x1152.png` + p2k harness），最终水文几何/水色/波纹待美术与数据源；L5 路网已出占位探针（`road-mask-2048x1152.png` + p2l harness），p2z7 仅在 shader 中增加程序化车辙/路面层次，正式路网仍应接模拟层/中心线数据，房屋由建筑套件另接；L5 农田已出占位探针（`field-mask-2048x1152.png` + p2m harness），正式分区接模拟层/地理数据；L5 聚落已出位置/尺度占位探针（p2n harness，低模占位块，非建筑资产），真房舍走建筑套件；L3 分布层避让已出探针 p2o（精灵避开水路/路肩/农田/聚落环），避让半径/田内孤树/庭院树口径待美术定版、被移节点本轮未补发——demo 图观感的下一步主要缺口。
- 未做真实压缩/导入管线（`.import`）、LOD 切换、移动端编码、主游戏 `WorldMap` 拓扑接入与真实帧率预算。
- 全部 CANDIDATE，未通过真人双审核。

## 6. 记录

| 版本 | 日期 | 内容 | 状态 |
| ---- | ---- | ---- | ---- |
| 0.1.0 | 2026-12-16 | 初版：三标签 one-hot mask（seed 20261220）+ 离线 detail-on-base 合成 + 单 Shader 三地形引擎渲染（draw call 1、54.5MB、帧 6.5–6.7ms；z0.5 对离线 MAE 0.036 / corr 1.0000；7 张截图含 max zoom-in 五点位） | CANDIDATE / PROPOSED |
| 0.1.1 | 2026-12-16 | L4 水文 mask 探针（seed 20261226）：纵向蜿蜒河 + 两池塘，R=覆盖软边 / G=水深；p2k harness 叠加独立水路路、深浅水色插值、岸线软过渡（`validation/godot/p2k-m8/`，纹理 87.2 MB、稳态 6.53–6.67 ms）；几何为占位探针，水色/波纹/岸线植被待美术定版 | CANDIDATE / PROPOSED |
| 0.1.2 | 2026-12-17 | L5 路网 mask 探针（seed 20261227）：斜向主干 + 两岔路 + 聚落环路，R=覆盖软边 / G=磨损；p2l harness 叠加独立路网路、土路边缘→路心调色、软边衔接（`validation/godot/p2l-m8/`，纹理 96.6 MB、稳态 6.53–6.77 ms）；正式路网接模拟层、房屋由建筑套件另接，土路色板/辙印/渡口待美术定版 | CANDIDATE / PROPOSED |
| 0.1.3 | 2026-12-17 | L5 农田 mask 探针（seed 20261228）：两组团 8 块田，R=覆盖软边 / G=作物类型 0 麦→1 菜；p2m harness 叠加独立农田层、金麦↔绿菜调色 + 垄行 + 软边衔接（`validation/godot/p2m-m8/`，纹理 106.0 MB、稳态 6.53–6.67 ms）；正式分区接模拟层/地理数据，作物色板/垄行/田埂围栏待美术定版 | CANDIDATE / PROPOSED |
| 0.1.4 | 2026-12-17 | L5 聚落占位探针 p2n：环路内 14 个程序化低模房屋占位块验证位置/间距/尺度，非可复用资产；p2n harness 复测 5 截图（`validation/godot/p2n-m8/`，纹理 106.0 MB、稳态 6.53–6.73 ms）；正式聚落接模拟层、真房舍走建筑套件 P0 | CANDIDATE / PROPOSED |
| 0.1.5 | 2026-12-17 | L3 分布层避让探针 p2o：精灵避开水路/路网路肩/农田/聚落环，770→622（移除 148），环内仅留灌木；p2o harness 复测 5 截图（`validation/godot/p2o-m8/`，纹理 106.0 MB、稳态 6.63–6.73 ms）；避让口径 PROPOSED 待美术定版，被移节点本轮不补发 | CANDIDATE / PROPOSED |
| 0.1.6 | 2026-12-17 | L3 林带补密探针 p2p：避让可行域内按密度加权补抽乔木/灌木，622→742（补 90 树 + 30 灌木，碎石不补）；p2p harness 复测 5 截图（`validation/godot/p2p-m8/`，纹理 106.0 MB、稳态 6.50–6.70 ms）；避让复核全 0，补密数量/权重 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.7 | 2026-12-17 | 岸线过渡植被探针 p2q：沿水路浅边及紧邻草地放矮丛占位（复用灌木精灵），742→862（岸线 +120）；p2q harness 复测 6 截图（`validation/godot/p2q-m8/`，纹理 106.0 MB、稳态 6.57–6.63 ms）；避让复核全 0，芦苇专用精灵/种类/密度/色板 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.8 | 2026-12-17 | 岸线专用精灵对照 p2r：新生成香蒲/芦苇候选替换 p2q 占位灌木，位置不变（862，岸线替换 120）；p2r harness 复测 6 截图（`validation/godot/p2r-m8/`，纹理 106.1 MB、稳态 6.53–6.60 ms）；避让复核全 0，新精灵待双审核/法务复核 | CANDIDATE / PROPOSED |
| 0.1.9 | 2026-12-17 | 阴影口径探针 p2t：贴地平台型暗斑 × 乘色（保留草纹）+ 独立阴影层（z=1），中心=接触点+(0.30,0.10)×冠幅；布局/精灵不变（862）；p2t harness 复测 6 截图（`validation/godot/p2t-m8/`，含新旧与 demo 对照，纹理 106.1 MB、稳态 6.53–6.70 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.10 | 2026-12-17 | 阴影口径探针第二轮 p2u：平台 0.42→0.24 + 沿光向尾淡 40% + 长轴倾斜 18.4°，灌木 0.65→0.45、碎石 0.50→0.35；布局/精灵不变（862）；p2u harness 复测 6 截图（`validation/godot/p2u-m8/`，含三栏对照，纹理 106.1 MB、稳态 6.53–6.70 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.11 | 2026-12-17 | 阴影口径探针第三轮 p2v：树类换树冠剪影投影（剪切+压扁+模糊+尾淡），灌木/碎石/芦苇沿用 p2u 暗斑；着色器增水面裁影；布局/精灵不变（862）；p2v harness 复测 6 截图（`validation/godot/p2v-m8/`，含三栏对照，纹理 106.8 MB、稳态 6.67–6.90 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.12 | 2026-12-17 | 阴影口径探针第四轮 p2w：树类 flip 镜像剪影贴图（-flip.png，投影前镜像、光向不变；309/862 启用）+ 密林重叠软上限（f_i=1/(1+D_i/C_CAP)，C_CAP=1.0、FOOT_R=0.55；离线 max 覆盖 1.984→1.000、>1.0 像素 8215→0）；布局/精灵不变（862）；p2w harness 复测 6 截图（`validation/godot/p2w-m8/`，含 p2v/p2w 对照与 flip 离线对照，纹理 107.5 MB、稳态 6.50–6.73 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.13 | 2026-12-17 | 阴影口径探针第五轮 p2x：树冠剪影投影加叶簇边缘细节（σ 0.14→0.10×冠幅、smoothstep (0.22,0.95)→(0.24,0.90)，σ 阶梯 .14/.10/.085/.06 后取 .10）；几何/flip 镜像/重叠上限表/tint/z/水面裁影不变；布局/精灵不变（862）；p2x harness 复测 6 截图（`validation/godot/p2x-m8/`，含 p2w/p2x/demo 三栏与 σ 阶梯，纹理 107.3 MB、稳态 6.43–6.70 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.14 | 2026-12-17 | 水面材质探针 p2y：stitch.gdshader 水路段落接入程序化无缝水纹贴图 water_detail.png（256²；R 柔和起伏 / G 大块亮区 / B 稀疏碎光；起伏 ±8%、亮区 mix 0.12、碎光 mix 0.18、岸影 ×0.94、浅滩提亮）；水色/mask/阴影/地形/精灵不变；p2y harness 复测 6 截图（`validation/godot/p2y-m8/`，含 p2x/p2y/demo 三栏与水纹贴图离线对照，纹理 107.7 MB、稳态 6.50–6.73 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.15 | 2026-12-17 | 河岸带探针 p2z：stitch.gdshader 水面段加程序化河岸带（水陆覆盖收窄 smoothstep(0.30,0.70,wa)；陆地侧断续湿泥→砂砾窄岸带 wet_mud (0.365,0.330,0.245) / sand (0.575,0.515,0.385)，复用 water_detail.r 与 detail_soil 颗粒；水侧断续淡色水线 (0.70,0.79,0.80)×0.17）；不新增贴图，水色/mask/阴影/路网/农田/地形/精灵不变；p2z harness 复测 6 截图（`validation/godot/p2z-m8/`，含 p2y/p2z/demo 三栏，纹理 107.7 MB、稳态 6.67–6.77 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.16 | 2026-12-17 | 跨河桥面占位探针 p2z3：stitch.gdshader 路网段加 `wsub` 桥面分支（`smoothstep(0.10,0.38,wa_raw)` 且 `ra>0.001` 时以木板桥面替换土路）——12 向圆周（r=30）采 road_mask.r 二阶矩求路切向 → 15° 量化锁方向 → `plank=0.5+0.5·sin(along·0.42+0.5·sin(across·0.05))`、`seam=smoothstep(0.86,0.99,plank)` ×0.38、木色 (0.43,0.32,0.20)→(0.64,0.51,0.33)、木纹 ×(0.96+0.04·sin(across·0.33+along·0.19))、边梁 `mix(0.50,1.0,smoothstep(0.10,0.50,wear))`；不新增贴图，布局/阴影/水面/岸带/农田不变；p2z3 harness 复测 6 截图（`validation/godot/p2z3-m8/`，含 p2z2/p2z3/demo 三栏，纹理 107.7 MB、稳态 6.47–6.73 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.17 | 2026-12-17 | 桥面观感重做探针 p2z4：bridge 分支改细横板（`plank=0.5+0.5·sin(along·0.85+0.35·sin(across·0.05+1.3))`，周期 ≈7.4 px）、板缝 `smoothstep(0.76,0.995)`×0.20、逐板深浅 `board=0.5+0.5·sin(along·0.11+0.7)`、木色 (0.475,0.395,0.275)→(0.615,0.530,0.375)、边梁 `mix(0.60,1.0,smoothstep(0.08,0.42,wear))` + 外缘 `mix(0.72,1.0,smoothstep(0,0.10,wear))`、桥头 `×mix(1.06,1.0,smoothstep(0.10,0.30,wa_raw))`、水面落影 `col *= 1−0.26·wsub·sh_r·(1−rail)·wa`（road_mask 偏移 (7,3.5)）；路向/触发/布局/其他层不变；p2z4 harness 复测 6 截图（`validation/godot/p2z4-m8/`，含 p2z3/p2z4/demo 三栏，纹理 107.7 MB、稳态 6.47–6.73 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.18 | 2026-12-17 | 桥结构识别探针 p2z5：桥面改 6 px 横板 + 逐板 hash 深浅 `(0.420,0.355,0.275)→(0.545,0.475,0.375)`、板缝 `1−smoothstep(0.03,0.14,fract(pf))`×0.22；两侧栏杆带 `wear 0.28–0.70` mix `(0.60,0.52,0.40)`×0.85 + 外缘 mix(0.78,1.0,smoothstep(0.30,0.50,wear)) + 立柱每 14 px ×0.30；外侧立面 `mix(0.45,1.0,smoothstep(0.03,0.26,wear))`；桥头 `abut=1−smoothstep(0.14,0.32,wa_raw)` 混 `(0.395,0.345,0.275)`×0.75；水面落影偏移 (12,6) 强度 0.34；路向/触发/布局/其他层不变；p2z5 harness 复测 6 截图（`validation/godot/p2z5-m8/`，含 p2z4/p2z5/demo 三栏，纹理 107.7 MB、稳态 6.47–6.73 ms）；参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.19 | 2026-12-17 | 桥栏杆修正探针 p2z6：在 p2z5 桥面上加 `rail_fade=smoothstep(0.16,0.50,wsub)`，栏杆色带与立柱靠岸淡出；立柱改为 `post_along`（14 px 周期、半宽 0.14）× `post_across`（wear 0.28–0.48 外半幅）的小方点，压暗 0.34；路向/木板/木色/桥头/落影/布局/其他层不变；p2z6 harness 复测 6 截图（`validation/godot/p2z6-m8/`，含 p2z5/p2z6/demo 三栏与 4× 局部对照，纹理 107.7 MB、稳态 6.53–6.73 ms）；仍无真实桥台/桥墩/独立栏杆几何，参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
| 0.1.20 | 2026-12-19 | 陆地土路车辙探针 p2z7：普通道路段用 24/48 双尺度 12 向二阶矩求连续切线，沿法线 ±64 px 扫描 R>0.22 估路宽/中心，生成左右软车辙（约半宽 0.395/0.425、宽 2.4–4.6 px、`road*(0.78,0.745,0.665)`、mix 0.22）与弱路心尘土；低各向异性、超宽路和桥头段淡出，桥分支不变；p2z7 harness 复测 6 截图（`validation/godot/p2z7-m8/`，含 p2z6/p2z7 对照与局部放大，纹理 107.7 MB、稳态 6.50–6.77 ms）；无中心线/道路 UV/真实车辙贴花，参数 PROPOSED 待美术定版 | CANDIDATE / PROPOSED |
