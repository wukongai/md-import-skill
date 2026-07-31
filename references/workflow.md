# Workflow

## 决策路径

1. 首次使用时运行 `scripts/check_environment.py --format docx|pdf`；检查不得安装软件、联网或写配置。
2. 验证输入不是 URL，且是存在的普通文件。
3. 扩展名必须是 `.pdf` 或 `.docx`。
4. DOCX 直接进入离线 MarkItDown 转换。
5. PDF 先用 `pdftotext` 检查前五页：
   - 文本不少于 200 字符：进入离线 MarkItDown 转换；
   - 文本少于 200 字符：返回 `OCR_NOT_DELIVERED`。
6. 转换结果先写入输出目录中的候选临时文件。
7. 结果非空后添加通用 frontmatter。
8. 最终文件不存在时原子落盘；存在时返回 `OUTPUT_EXISTS`。
9. 检查源文件未修改，返回结果。

成功后的本地 Markdown 可以保存到用户显式指定的 Obsidian Vault 目录。上传和资源卡属于独立 Media Manager 工作流，不由 MD Import 自动触发。

## 输出契约

```yaml
---
source: "report.docx"
source_type: "docx"
engine: "markitdown"
created: "2026-07-31T09:30:00+08:00"
tags: ["import", "docx"]
---
```

`source` 禁止包含绝对路径。正文必须非空。

## 部分成功

没有“带警告成功”状态。只要探测、转换、读取、frontmatter 或原子落盘任一步失败，整体结果即失败。命令只清理本次创建的候选临时文件，不删除源文件或已有目标。

## 发行停止点

候选验证通过后仍停在本地隔离目录。public remote、push、tag 与 Release 需要单独确认，不能由转换工作流触发。
