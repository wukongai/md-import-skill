# MD Import Skill

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

MD Import Skill 可以把本地文本型 PDF 或 DOCX 转成 Markdown，并保存到你指定的目录。当前版本是 `0.1.0rc4` 候选版。

## 直接交给 Agent

在 Claudian、Codex 或 Claude Code 中发送：

> 帮我安装这个 Skill：<https://github.com/wukongai/md-import-skill>

安装完成后，把文件交给 Agent：

> 帮我用 MD Import 把这个 PDF 或 Word 文件转成 Markdown，保存到当前 Vault 的 `00 Inbox`。

完整步骤见 [MD Import 使用手册](USER_GUIDE.md)。

## 当前交付

| 能力 | 状态 | 说明 |
|---|---|---|
| Local text PDF | built-in | 前五页文本层不少于 200 字符后使用 MarkItDown |
| Local DOCX | built-in | 使用本机 MarkItDown 离线转换 |
| Generic frontmatter | built-in | `source` 只记录 basename |
| Conflict protection | built-in | 目标存在即安全失败 |
| Scanned PDF OCR | contract-only | 返回 `OCR_NOT_DELIVERED` |
| MinerU / External OCR | contract-only | Agent 按官方方案独立处理，不接入自动 OCR |
| PPT / Excel / EPub / web / YouTube | planned | not delivered |
| Upload and note integrations | planned | not delivered |

## 依赖边界

- Python 3.10 或更高版本；
- [Microsoft MarkItDown](https://github.com/microsoft/markitdown)；
- PDF 输入额外需要 Poppler 的 `pdftotext`。

MarkItDown 与 Poppler 不打包在本仓库中。需要安装时，Agent 会先说明联网、权限和环境变化，再请你确认。MinerU 是扫描件的可选外部工具，不是核心依赖。

## 如果你想使用 CLI

一般不需要执行这里的命令。

```bash
npx skills add wukongai/md-import-skill
python3 scripts/check_environment.py --format all
python3 scripts/md_import.py ./report.docx --output-dir ./converted --json
```

默认输出名为 `YYYY-MM-DD-<source-stem>.md`。如果目标已经存在，会返回 `OUTPUT_EXISTS`，不会覆盖。

## 安全边界

- 只读取你指定的本地源文件，只写入你指定的输出目录；
- 转换时不联网、不读取凭证、不修改或删除源文件；
- 外部依赖安装前必须先向你说明影响并获得确认；
- 不调用 OSS、飞书、尚未开放的 Obsidian 上传插件或私有后处理链；
- 未经单独确认，不创建 public remote，不执行 push、tag 或 Release。

## 验证

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
```

本项目使用 [Apache-2.0](LICENSE) 许可证。

## 支持

- 源码：[github.com/wukongai/md-import-skill](https://github.com/wukongai/md-import-skill)
- 一般问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)

提交问题时，请使用合成或脱敏样本，不要附带真实凭证、私人文档或 Vault 内容。
