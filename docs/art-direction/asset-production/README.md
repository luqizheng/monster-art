# 美术资产生产规范

本目录维护跨建筑类别的资产生产套件、模块接口、组合规则和资产交付规范。总体视觉方向以 [Art Bible](../art-bible-v0.1.md) 为准；通用模块化与实例化原则见 [模块化美术资产与实例化规范 V1.0](../modular-asset-and-instancing-standard-v1.0.md)。

## 当前规范

- [MONSTER 人类建筑基础模块套件 V1.0](human-building-modular-kit-v1.0.md)：首套人类普通住宅、农舍、手工业作坊和普通城市街屋的模块分类、接口原则与组合规则。
- [MONSTER 世界地图基础美术资产生产规范 V1.0](../world-map-asset-production-v1.0.md)：世界地图环境资产的分类、顶视构图、拼接、AI 生成、Meowa 试用与 Godot 试点验收（PROPOSED）。
- [World Map Art Pilot V1 生产 Brief](pilots/world-map-art-pilot-v1-brief.md)：首轮地表、森林、山地、河流四类素材的合成测试范围与验收标准（PROPOSED）。
- [World Map Art Pilot V1 Prompt Pack](pilots/world-map-art-pilot-v1-prompt-pack.md)：四类素材的工具中立可执行提示词草案与生成记录要求（PROPOSED）。

## 维护约定

- 本目录定义美术资产生产方式，不定义游戏模拟规则。
- 用户确认的视觉决策与生产建议必须区分；模块尺寸、接口数值和引擎参数在实测前保持 OPEN。
- 新套件优先复用已有接口；确需不兼容接口时，应说明原因并建立独立套件版本。
- AI 生成源稿不自动视为正式资产；入库前须经过结构、尺度、风格、来源和引擎验证。
- 地图资产必须遵循 VIS-017 的纯 2D 正上方 Top-down 基线；地图生产规范不得擅自改变 Art Bible 或自然环境专题的 CONFIRMED 规则。
