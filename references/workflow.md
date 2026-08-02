# Workflow

## 决策路径

1. 以自然语言接收本地 PDF / DOCX。
2. 没有显式目录时读取 Vault 内 `.md-import/config.json`。
3. 配置不存在时只询问一次默认目录，并用 `scripts/configure.py` 保存 Vault 相对路径。
4. 运行 `scripts/check_environment.py --format docx|pdf --engine auto` 做只读检查。
5. 缺少依赖时先展示官方来源、联网、磁盘和写入影响；得到确认后安装并复检。
6. 验证输入不是 URL，且是存在的普通文件。
7. DOCX 直接使用 MarkItDown。
8. PDF `auto` 模式用 `pdftotext` 检查前五页：
   - `< 200` 字符：MinerU；
   - `>= 200` 字符：MarkItDown。
9. MarkItDown 的 PDF 原始 Markdown `< 100` 字节时回退 MinerU。
10. MinerU 使用官方 `pipeline` 后端运行在候选临时目录，从结果中确定主 Markdown。
11. 若 MinerU 生成 `images/`，复制到目标 Markdown 的 `.assets` 目录并改写相对链接。
12. 正文非空后添加通用 frontmatter。
13. 目标 Markdown 和资源目录都不存在时落盘；任一冲突都返回 `OUTPUT_EXISTS`。
14. 检查源文件未变化，汇报实际引擎、是否回退、Markdown 和资源目录。

显式 `--engine markitdown|mineru` 会跳过 PDF 文本层判断。DOCX 指定 MinerU 返回 `UNSUPPORTED_ENGINE_FOR_FORMAT`。

上传、OSS、资源卡与 Media Manager 不属于本转换工作流。

## 输出契约

```yaml
---
source: "report.pdf"
source_type: "pdf"
engine: "mineru"
created: "2026-08-03T09:30:00+08:00"
tags: ["import", "pdf"]
---
```

`source` 只记录文件名，不包含绝对路径。正文必须非空。

MinerU 有图片时：

```text
2026-08-03-report.md
2026-08-03-report.assets/
└── figure.jpg
```

正文使用 `![](2026-08-03-report.assets/figure.jpg)`。

## 部分成功

没有“带警告成功”。探测、转换、产物发现、读取、frontmatter 或落盘任一步失败，整体结果即失败。命令只清理本次候选临时文件，不删除源文件或已有目标。

## 发行停止点

候选验证通过后仍停在隔离目录。public remote、push、tag 与 Release 需要单独确认，不能由转换工作流触发。
