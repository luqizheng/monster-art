# P6 后续阶段：正式 Release 打包 v1

状态：**已实现，GitHub Actions PASS**。该阶段只消费已经由真人发布的 Release；不会批准资产、发布 Release、创建 Git Tag 或替代视觉/技术审核。真实资产打包仍待首个正式 Release。

## 1. 目标

把 manifests/releases.yaml 中状态为 published 的 Release 转换为可重复、可校验的 ZIP 交付包，供后续复制到 monster 游戏仓库。没有真实资产时，不生成虚构包；通过合成临时测试数据验证打包器的拒绝与成功路径。

## 2. 命令

安装依赖后执行：

```bash
python scripts/package_art_release.py --release-id MON-ART-YYYYMMDD-NNN
```

默认输出到 dist/<release-id>.zip。也可指定 --output <path>。输出文件已存在时拒绝覆盖；需要新包时使用新路径。

## 3. 发布门禁

打包器必须同时验证：

- Release 存在且唯一，符合 Release JSON Schema，状态为 published。
- Release 有真人 publisher、publisher ID 和 published_at。
- 每个引用资产存在且唯一，符合 Asset JSON Schema，状态为 approved。
- 资产批准人为真人，批准版本与资产版本、Release 引用版本一致。
- 资产视觉与技术审核均为真人审核且 decision 为 approved。
- 重新读取资产源文件计算 SHA-256；当前文件哈希集合必须与真人批准哈希集合完全一致。
- Release 所列文件必须是该资产已批准文件中的同一路径、同一哈希；文件大小（若登记）必须一致。
- 拒绝绝对路径、路径穿越、仓库外路径、符号链接、重复包内路径、空 Release 和覆盖既有输出。

## 4. 包结构

```text
<release-id>.zip
├── release-manifest.json
└── assets/
    └── <asset-id>/
        └── <原始相对路径>
```

包内 manifest 固定记录 Release 快照、资产 ID/版本、源路径、包内路径、字节数和 SHA-256。ZIP 条目排序、时间戳和权限元数据固定，保证相同输入生成可复现包。工具输出包文件自身 SHA-256，供交付记录使用。

## 5. 权限边界

- 只能打包已发布 Release；draft/candidate/withdrawn 均拒绝。
- 不更改任何资产或 Release manifest，不自动补写审核信息。
- 不自动写回 Release 的 export 字段，不创建 GitHub Release 或 Tag。
- 生成包不等于 Godot 已导入；游戏仓库仍需按 P5 执行接收、导入和场景验证。
- 本仓库目前资产与 Release 清单为空，当前不能产出真实交付包。

## 6. 验证

```bash
python -m unittest discover -s tests -v
python scripts/validate_art_pipeline.py
```

测试使用临时目录中的合成资产，不写入生产 manifest，也不构成真实资产审核或发布。
