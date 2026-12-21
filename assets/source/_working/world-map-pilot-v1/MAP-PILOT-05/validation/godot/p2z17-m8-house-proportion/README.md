# p2z17：房屋比例与材质修正探针

状态：**CANDIDATE / ENGINE PASS；视觉相似度仍 FAIL，不是正式建筑资产或真人美术批准。**

日期：2026-12-21

## 1. 实验边界

p2z17 基于 [`../p2z16-m8-house-only/`](../p2z16-m8-house-only/README.md) 的可运行 Godot 4.8 基线，复制为独立工程：

[`harness/godot-harness-p2z17-house-proportion/`](../../../harness/godot-harness-p2z17-house-proportion/)

本轮只修改 `ObliqueHouse` 的绘制参数和少量轮廓细节；以下输入与 p2z16 完全相同：

- `village-layout-p2z10.json`：12 栋房屋、seed `20261230`、位置、占地、旋转和 `roof_kind`。
- 相机视图、缩放、输出分辨率和性能采样帧数。
- 占位地形、mask、道路、水面、农田和桥梁绘制。
- 缺失的 L3 精灵与软阴影贴图仍按既有逻辑跳过。

因此，p2z17 与 p2z16 的截图差异可归因于房屋绘制代码，而不是布局或相机变化。

## 2. 实际修改

| 参数 / 表现 | p2z16 | p2z17 | 目的 |
|---|---:|---:|---|
| `wall_h` | 12.5 | **13.4** | 略微增加可见墙身，避免屋顶直接压在地面上。 |
| `roof_h` | 10.5 | **14.6** | 提高屋顶占比和陡坡剪影，向 demo 的小尺度屋顶靠拢。 |
| `eave` | 1.5 | **2.2** | 增加檐口外挑，并绘制檐下窄暗面。 |
| 接触影偏移 | `(2.0, 3.0)` | `(3.0, 4.2)` | 配合更高体量，保持左上光、右下投影方向。 |
| 接触影 alpha | 0.15 | **0.18** | 加强落地感，但仍是硬边几何阴影。 |
| 墙面色板 | `#b9a585` / `#967d61` 等 | `#b29a72` / `#7f6349` 等 | 暖化并压暗向阳/背阳墙面。 |
| 木筋表现 | 全局 alpha 0.62，柱距约 11 px | 梁 alpha 0.34、柱 alpha 0.24，柱距约 13 px | 减少小尺度下的黑色栅栏噪声。 |
| 门高 | 至 z=7.1 | 至 z=6.1 | 适配墙身比例，避免门几乎顶到屋檐。 |
| 窗高 | z=4.1–7.0 | z=3.9–6.25 | 压低窗洞并保留简单十字分隔。 |
| 烟囱 | 无 | `variant % 3 == 0` 的 4 栋房屋 | 用确定性 index 生成少量轮廓变化，不引入随机 seed。 |

烟囱位置由房屋 `index` 和固定公式决定，位于朝相机一侧的坡面上；它是几何占位细节，不是手绘烟囱材质，也没有独立资产 ID。

## 3. 运行与产物

运行环境与 p2z16 相同：

- Godot `4.8.stable.mono.official.6b1d9928d`
- .NET SDK `10.0.405` / `Microsoft.NETCore.App 10.0.16`
- `NVIDIA GeForce RTX 4060 Laptop GPU`

完整日志：[`p2z17-run.log`](p2z17-run.log)

六张输出：

| 视图 | 文件 | zoom | 稳态耗时 |
|---|---|---:|---:|
| 全图适配 | [`m8-p2z17-proportion-map-fit.png`](m8-p2z17-proportion-map-fit.png) | 0.25 | 8.033 ms（首轮波动） |
| 全图 2x | [`m8-p2z17-proportion-out-2x.png`](m8-p2z17-proportion-out-2x.png) | 0.50 | 6.533 ms |
| 聚落近景 | [`m8-p2z17-proportion-village.png`](m8-p2z17-proportion-village.png) | 1.00 | 6.633 ms |
| 聚落中景 | [`m8-p2z17-proportion-village-wide.png`](m8-p2z17-proportion-village-wide.png) | 0.50 | 6.767 ms |
| 农田上方 | [`m8-p2z17-proportion-field-upper.png`](m8-p2z17-proportion-field-upper.png) | 1.00 | 6.767 ms |
| 河岸 | [`m8-p2z17-proportion-river-bank.png`](m8-p2z17-proportion-river-bank.png) | 1.00 | 6.500 ms |

Draw calls 从 p2z16 的 273 增至 **307**，来自新增檐下多边形和 4 个烟囱；稳态帧时间没有可感知回退。

对照图：

- [`p2z17-demo-p2z16-p2z17-wide.png`](p2z17-demo-p2z16-p2z17-wide.png)：demo、p2z16、p2z17 三联中景。
- [`p2z17-vs-p2z16-south-row.png`](p2z17-vs-p2z16-south-row.png)：南排同裁剪 4x 上下对照。
- [`p2z17-vs-p2z16-ne-row.png`](p2z17-vs-p2z16-ne-row.png)：东北排同裁剪 4x 上下对照。
- [`demo-village-core-3x.png`](demo-village-core-3x.png)：demo 村庄核心参考裁剪。

证据清单：[`p2z17-evidence-manifest.json`](p2z17-evidence-manifest.json)

像素差异：[`p2z17-pixel-diff.json`](p2z17-pixel-diff.json)

| 视图 | 变化像素 | 占整图比例 | 说明 |
|---|---:|---:|---|
| map-fit | 1,203 | 0.131% | 仅聚落小范围变化。 |
| out-2x | 4,808 | 0.522% | 中景房屋轮廓变化。 |
| village | 19,171 | 2.080% | 近景房屋材质/比例/烟囱变化最明显。 |
| village-wide | 4,808 | 0.522% | 与 out-2x 同缩放口径。 |
| field-upper | 462 | 0.050% | 差异位于底边，来自更高房屋的边缘投影。 |
| river-bank | 0 | 0.000% | 河岸视图未受影响。 |

重新生成对照图：

```powershell
python "C:\projects\monster-art\assets\source\_working\world-map-pilot-v1\MAP-PILOT-05\harness\p2z17_review_sheet.py"
```

## 4. 判定

### 4.1 技术验证

**PASS（限定独立 harness）。** Godot 4.8 完成导入、窗口渲染和六视图自动截图；相同布局与相机下可复现。该结果仍不是目标游戏仓库集成、Godot 导出、碰撞/导航或运行时加载验证。

### 4.2 美术相似度

**FAIL；仅为小幅比例修正，不构成可交付建筑风格。**

可见改善：

- 屋顶占比和檐口阴影比 p2z16 更接近 demo 的陡坡小屋剪影。
- 墙面木筋噪声减弱，门窗比例更收敛。
- 少量烟囱打破了完全一致的屋顶轮廓。

仍未解决：

1. 中远景下 12 栋房屋仍是高度相似的程序化盒子，缺少 demo 的 L 形翼房、披屋、院墙、院落树、篱笆和入户路径。
2. 墙面和屋面为平涂色块，缺少手绘石材、抹灰、瓦缝、苔藓、磨损和环境色变化。
3. 烟囱等新增几何仍非常简化，近景放大后不能作为正式建筑细节。
4. 接触影仍是硬边偏移多边形，没有统一软阴影、环境遮挡和院落投影。
5. 当前地形与植被是占位输入，无法评估房屋与完整村庄环境的融合。

## 5. 下一步路线判断（PROPOSED）

继续微调 `wall_h/roof_h/颜色` 的收益已经较小。可选方向：

1. **p2z18 结构剪影探针**：只增加有限的 L 形翼房/披屋/院墙模块和屋脊朝向变体，验证“轮廓丰富度”是否显著改善；仍不制作正式资产。
2. **高分辨率整屋手绘/AI 重绘 + 精确 mask/inpaint**：p2z14/p2z15 表明低分辨率 demo 直接生成或抠图不稳定，需要更高分辨率输入或人工修图。
3. **真人美术整屋套件**：统一 31° 投影、锚点、阴影、墙面/屋顶变体和 LOD；细粒度 P0 墙/门/窗模块可后置。

在用户未明确选择前，p2z17 不登记为正式资产、不创建 Release、不推送。
