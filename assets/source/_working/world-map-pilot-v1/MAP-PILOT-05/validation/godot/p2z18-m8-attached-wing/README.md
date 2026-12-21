# p2z18：附属坡屋 / 结构剪影探针

状态：**CANDIDATE / ENGINE PASS；视觉相似度仍 FAIL。程序化几何微调的收益已明显收窄。**

日期：2026-12-21

## 1. 目标与边界

p2z18 基于 [`../p2z17-m8-house-proportion/README.md`](../p2z17-m8-house-proportion/README.md)，复制为独立工程：

[`harness/godot-harness-p2z18-attached-wing/`](../../../harness/godot-harness-p2z18-attached-wing/)

本轮只验证一个结构问题：在相同布局、seed、相机和主房屋参数下，给部分房屋增加低矮附属坡屋/披屋体量，是否能改善 demo 中常见的翼房、披屋和错落轮廓。

明确不做：

- 不修改 `village-layout-p2z10.json`、模拟 footprint、碰撞或道路退距。
- 不把附属坡屋登记为独立建筑模块或正式资产。
- 不生成院墙、篱笆、院落树、杂物和入户路径；这些属于后续院落/聚落层级。
- 不代表真人美术批准或目标游戏集成验证。

## 2. 实现内容

附属体量直接在 `ObliqueHouse` 内绘制，采用确定性规则：

- 候选条件：`variant % 5 == 1 or variant % 5 == 3`，且当前最可见立面长度 `edge_len >= 30`。
- 位置：主立面左侧或右侧，避开中央门洞；左右由 `variant` 奇偶决定。
- 宽度：约为可见立面的 37%–42%。
- 外挑深度：约 `4.8–6.2` 世界像素，由房屋 index 确定性计算。
- 高度：内墙接主墙约 `0.84 × wall_h`，外檐约 `0.58 × wall_h`，形成单坡低屋顶。
- 细节：外墙、石基、暗色退回墙、屋面行线、外檐线和一个小窗。
- 阴影：附属体量下方增加低透明度接触影。

该实现是“贴在主立面上的单坡附属空间”，不是完整 L 形建筑 footprint，也没有独立屋顶交接、山墙、门廊结构或内部空间。

## 3. 运行结果

环境与 p2z16/p2z17 相同：Godot `4.8.stable.mono.official.6b1d9928d`、.NET `10.0.405`、RTX 4060 Laptop GPU。

日志：[`p2z18-run.log`](p2z18-run.log)

| 视图 | 文件 | zoom | 稳态耗时 |
|---|---|---:|---:|
| map-fit | [`m8-p2z18-wing-map-fit.png`](m8-p2z18-wing-map-fit.png) | 0.25 | 8.067 ms（首轮波动） |
| out-2x | [`m8-p2z18-wing-out-2x.png`](m8-p2z18-wing-out-2x.png) | 0.50 | 6.733 ms |
| village | [`m8-p2z18-wing-village.png`](m8-p2z18-wing-village.png) | 1.00 | 6.600 ms |
| village-wide | [`m8-p2z18-wing-village-wide.png`](m8-p2z18-wing-village-wide.png) | 0.50 | 6.533 ms |
| field-upper | [`m8-p2z18-wing-field-upper.png`](m8-p2z18-wing-field-upper.png) | 1.00 | 6.767 ms |
| river-bank | [`m8-p2z18-wing-river-bank.png`](m8-p2z18-wing-river-bank.png) | 1.00 | 6.600 ms |

Draw calls 从 p2z17 的 **307 增至 372**；稳态耗时没有明显回退。

对照产物：

- [`p2z18-demo-p2z17-p2z18-wide.png`](p2z18-demo-p2z17-p2z18-wide.png)：demo、p2z17、p2z18 三联中景。
- [`p2z18-vs-p2z17-south-row.png`](p2z18-vs-p2z17-south-row.png)：南排 4x 上下对照。
- [`p2z18-vs-p2z17-ne-row.png`](p2z18-vs-p2z17-ne-row.png)：东北排 4x 上下对照。
- [`demo-village-core-3x.png`](demo-village-core-3x.png)：demo 核心裁剪。
- [`p2z18-pixel-diff.json`](p2z18-pixel-diff.json)：逐视图像素差异。
- [`p2z18-evidence-manifest.json`](p2z18-evidence-manifest.json)：文件 SHA 与来源清单。

像素差异：

| 视图 | 变化像素 | 占整图比例 |
|---|---:|---:|
| map-fit | 68 | 0.007% |
| out-2x | 258 | 0.028% |
| village | 1,054 | 0.114% |
| village-wide | 258 | 0.028% |
| field-upper | 0 | 0 |
| river-bank | 0 | 0 |

差异集中在聚落房屋近景，农田和河岸视图未变化。

## 4. 判定

### 4.1 技术验证

**PASS（独立 harness 限定）。** Godot 4.8 可解析、导入并窗口自动截图；相同布局和相机下可复现。仍不是主游戏 Godot 工程集成、导出、碰撞、导航或资源发布验证。

### 4.2 美术效果

**FAIL；只获得有限的近景结构变化。**

近景 4x 下，部分房屋能读出低矮附属屋面和错落关系；但在实际地图的中景/默认缩放中，新增体量只有数个像素，聚落整体仍由重复的小盒子组成。与 demo 相比，核心差距已经不只是屋顶高度、颜色或有无一个披屋，而是：

- 手绘屋面、石墙、抹灰、阴影和植被材质缺失；
- 院落、篱笆、院门、树、灌木、道路磨损和入户路径缺失；
- 多建筑组合、朝向、进深和公共建筑层级仍简单；
- 当前附属体量与主屋的交接、山墙、檐口和阴影仍是程序化示意。

因此，继续在同一 `_draw()` 房屋类中增加更多几何参数，预计只能带来很小的中远景收益，且会增加后续迁移到正式资产时的丢弃成本。

## 5. 建议路线

p2z16→p2z18 已完成“引擎恢复—比例材质—结构剪影”三步最小验证。建议建筑主线不再继续 p2z19 纯几何微调，而在以下两条生产路线中选择：

1. **整屋手绘候选 / 高分辨率重绘 + 人工 mask/inpaint**：以 demo 为氛围和比例参考，但解决 p2z14/p2z15 暴露的低分辨率、邻屋粘连和背景残留问题；需要高分辨率源或人工修图。
2. **真人美术统一整屋套件**：先冻结 31° 投影、落地锚点、阴影方向、屋面/墙面变体、尺度和 LOD；细粒度墙/门/窗模块可在整屋风格确定后再拆分。

若仍需程序化布局验证，可保留 p2z18 作为占位体量和朝向/密度测试工具，但不应把它推进为正式建筑资产。
