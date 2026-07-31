# Troubleshooting

## `SOURCE_NOT_FOUND` / `SOURCE_NOT_FILE`

确认输入是存在的本地普通文件。目录和 URL 不会被自动展开或下载。

## `UNSUPPORTED_FORMAT`

当前只交付 `.pdf` 与 `.docx`。其他格式是 planned，not delivered。

## `DEPENDENCY_MISSING`

先运行 `python3 scripts/check_environment.py --format docx|pdf`，再按 `references/dependencies.md` 安装当前格式所需命令。检查器不会自动安装依赖或改写用户 shell 配置。

## `PDF_TEXT_PROBE_FAILED`

先直接运行 `pdftotext -l 5 SOURCE -` 检查 PDF 是否损坏、加密或不可读。失败时不进入 MarkItDown。

## `OCR_NOT_DELIVERED`

PDF 前五页文本少于 200 字符。当前候选不执行 OCR，不下载模型，也不路由到私有 provider。安装 MinerU 不会自动改变这个行为；可选人工路径见 `USER_GUIDE.md`。

## `CONVERSION_FAILED` / `EMPTY_OUTPUT`

保留 stderr 摘要用于诊断，不把失败包装为成功。确认没有生成最终 Markdown；候选临时文件应已清理。

## `OUTPUT_EXISTS`

默认禁止覆盖。请让用户选择新的输出目录或先人工处理冲突；不要自动重命名或删除已有结果。

## 恢复原则

- 不修改源文件；
- 不删除已有输出；
- 不读取真实凭证；
- 不执行 public remote、push、tag 或 Release；
- 只有本轮创建的候选临时文件允许被清理。
