# P6 自动化校验基线 v1

状态：**P6 第一阶段实施基线**。本阶段只自动化可确定、可重复的静态检查；不让 CI 代替视觉审核、技术审核、资产批准或正式发布。

## 1. 自动化范围

CI 在 Pull Request 和 main 分支变更相关文件时执行：

- 解析资产、提示词和 Release YAML 清单。
- 使用 JSON Schema 校验每条资产元数据和 Release 记录。
- 检查资产 ID、Release ID、Prompt ID/版本组合是否重复。
- 检查资产引用的 Prompt ID 与固定版本是否存在。
- 检查 Prompt 路径、资产文件路径均存在且不越出仓库。
- 对登记资产文件重新计算 SHA-256 与字节数，并核对登记值。
- 对已批准资产检查真人批准、批准版本与资产版本一致、视觉/技术审核均由真人完成，且两轮审核哈希、最终批准哈希均与当前文件哈希完全一致。
- 对已登记资产文件强制要求 SHA-256 与字节数，并核对登记值。
- 对 Prompt 记录检查非空 ID、语义化版本格式、唯一 ID/版本组合及仓库内真实路径。
- 对已发布 Release 检查真人发布人、发布时间、资产已批准、资产版本一致，以及发布文件哈希与批准资产一致；若登记导出包，则同时核对导出包路径、SHA-256 和字节数。

## 2. 本阶段不做的事

- 不生成或伪造审核人、批准记录、发布人和时间。
- 不把候选资产自动改为 approved，不把 candidate 自动改为 published。
- 不自动创建 Tag、GitHub Release 或发布二进制包。
- 不声称 Godot 导入通过；本阶段 CI 不安装 Godot，也不执行 headless 导入。
- 不对空清单报错。仓库当前没有真实登记资产时，CI 应通过并明确提示检查覆盖范围为空。

## 3. 本地运行

需要 Python 3.12+：

```bash
python -m pip install -r requirements-art.txt
python scripts/validate_art_pipeline.py
```

返回码 0 表示静态检查通过；返回码 1 表示发现错误。空资产/Release 清单会产生 WARNING，不会伪装成已检查真实资产。

## 4. 清单记录约定

- manifests/assets.yaml 的 assets 列表登记完整资产元数据对象，逐条符合 schemas/asset.schema.json。
- files[].path 是相对仓库根目录的真实文件路径；哈希必须来自文件字节。
- prompt_refs 必须固定引用 manifests/prompts.yaml 中存在的 ID 和版本。
- manifests/releases.yaml 的 releases 列表逐条符合 schemas/release.schema.json。
- 已发布 Release 只能引用资产清单中已批准的相同版本和相同文件哈希。
- 尚无真实资产时保持清单为空，不创建示例生产记录。

## 5. Godot 自动验证的后续门槛

Godot headless 验证暂不加入当前工作流。开始前必须确认 CI runner 可获得目标 Godot 4.7.2 .NET/Mono 可执行文件、导出模板/依赖（如需要）、项目 C# 构建环境和分发方式，并选定真实已发布资产及最小测试场景。未满足这些条件前，CI 只能报告文件级完整性，不能报告引擎导入成功。

## 6. P6 第一阶段加固规则

- `approved_asset_version` 必须等于资产当前 `asset_version`。
- `visual` 与 `technical` 审核记录均须为真人 `approved`，各自 `reviewed_file_hashes` 必须与资产当前全部文件哈希集合完全一致。
- 最终 `approval.approved_file_hashes` 必须与当前全部文件哈希集合完全一致。
- 每个登记资产文件必须提供 `sha256` 和 `size_bytes`；缺失也视为错误，而不是跳过检查。
- Prompt 版本必须符合 `MAJOR.MINOR.PATCH`。
- CI 触发器覆盖资产规范、校验脚本、P6 文档、依赖清单和 Agent 规则变更。

## 7. 完成定义

P6 第一阶段完成需满足：校验脚本可运行、GitHub Actions 工作流可执行、当前空清单安全通过、失败时非零退出并给出定位信息。真实资产端到端发布和 Godot headless 导入仍是后续试点，不属于本阶段已验证范围。
