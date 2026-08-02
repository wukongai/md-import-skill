# Troubleshooting

## `CONFIG_REQUIRED` / `INVALID_CONFIG`

第一次询问默认 Vault 目录，然后运行 `scripts/configure.py` 保存。配置必须是 Vault 相对路径，不能包含 `..` 或绝对路径。

## `SOURCE_NOT_FOUND` / `SOURCE_NOT_FILE`

确认输入是存在的本地普通文件。目录和 URL 不会被自动展开或下载。

## `UNSUPPORTED_FORMAT`

当前只交付 `.pdf` 与 `.docx`。其他格式是 planned。

## `DEPENDENCY_MISSING`

运行 `python3 scripts/check_environment.py --format docx|pdf --engine auto`，再按 `references/dependencies.md` 准备缺少的外部依赖。检查器不会自动安装或改写 shell 配置。

## `PDF_TEXT_PROBE_FAILED`

PDF 可能损坏、加密或不可读。失败时不猜测引擎，不把结果包装为成功。

## `CONVERSION_FAILED`

查看错误中标明的是 `markitdown` 还是 `mineru`。MinerU 还可能受到 `pipeline` 模型未就绪、本地服务、硬件、内存或模型下载连接影响；按 MinerU 官方文档诊断，不写入私人代理或凭证。首次长时间无进度时，检查本地 `/health` 状态与模型下载，而不是把进程静默留在后台。

## `MINERU_OUTPUT_NOT_FOUND` / `MINERU_OUTPUT_AMBIGUOUS`

MinerU 没有生成 Markdown，或生成了多个无法确定主文件的 Markdown。保留外部工具错误摘要，检查源文件与 MinerU 版本后重试。

## `EMPTY_OUTPUT`

最终正文为空。PDF 的 MarkItDown 结果小于 100 字节时会自动回退 MinerU；若 MinerU 仍为空则安全失败。

## `OUTPUT_EXISTS`

默认禁止覆盖 Markdown 和 `.assets` 目录。选择其他目录或先人工处理冲突，不自动删除已有结果。

## 恢复原则

- 不修改或删除源文件；
- 不覆盖已有输出；
- 不读取真实凭证；
- 不调用 OSS、飞书、资源卡或 Media Manager；
- 不执行 public remote、push、tag 或 Release；
- 只清理本轮创建的候选临时文件。
