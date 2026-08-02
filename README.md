# MD Import Skill

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

MD Import Skill 把本地文本型 PDF 或 DOCX 转成 Markdown，并安全写入用户明确指定的目录。当前版本为 `0.1.0rc2`：可以公开安装试用，但还不是 Stable，也没有 tag 或 GitHub Release。

## 普通用户：直接交给 Agent

你不需要记命令。可以在 Obsidian 内使用 [Claudian](https://github.com/YishenTu/claudian)，或直接用 Codex / Claude Code 打开 Obsidian Vault，然后对 Agent 说：

> 请在当前 Vault 项目中以项目级方式安装公开版 MD Import：<https://github.com/wukongai/md-import-skill>。不要全局安装。安装后先做只读环境检查；缺少 MarkItDown 或 Poppler 时，先说明官方来源、联网和写入影响，得到我确认后再代为安装。完成后重新检查并用非敏感样本验证。

第一次转换：

> 请用 MD Import 把这个本地 PDF 或 DOCX 转成 Markdown，保存到我指定的 Vault 目录。先检查依赖，不要覆盖已有文件；完成后检查结果并告诉我生成位置。

完整的傻瓜式安装、转换、MinerU 和 Media Manager 边界见 [普通用户手册](USER_GUIDE.md)。

## 当前交付

| 能力 | 状态 | 说明 |
|---|---|---|
| Local text PDF | built-in | 前五页文本层不少于 200 字符后使用 MarkItDown |
| Local DOCX | built-in | 使用本机 MarkItDown 离线转换 |
| Generic frontmatter | built-in | `source` 只记录 basename |
| Conflict protection | built-in | 目标存在即安全失败 |
| Scanned PDF OCR | contract-only | 返回 `OCR_NOT_DELIVERED` |
| MinerU / External OCR | contract-only | Agent 可按官方方案引导安装并独立调用，未接入自动 OCR |
| PPT / Excel / EPub / web / YouTube | planned | not delivered |
| Upload and note integrations | planned | not delivered |

## 依赖边界

- Python 3.10 或更高版本；
- [Microsoft MarkItDown](https://github.com/microsoft/markitdown)；
- PDF 输入额外需要 Poppler 的 `pdftotext`。

MarkItDown 与 Poppler 不打包在本仓库中。Agent 可以在说明影响并获得用户确认后按官方方式安装。MinerU 是扫描件的可选外部工具，不是核心依赖。

## 高级用户 CLI

普通用户不需要执行这里的命令。

```bash
npx skills add wukongai/md-import-skill
python3 scripts/check_environment.py --format all
python3 scripts/md_import.py ./report.docx --output-dir ./converted --json
```

默认输出名为 `YYYY-MM-DD-<source-stem>.md`。如果目标已经存在，返回 `OUTPUT_EXISTS`，不会覆盖。

## 安全边界

- 转换只读取用户指定的本地源文件，只写入显式输出目录；
- 转换运行时不联网、不读取凭证、不修改或删除源文件；
- 外部依赖安装必须先说明影响并获得用户确认；
- 不调用 OSS、飞书、Media Manager 或私有后处理链；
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

提交问题时请使用合成或脱敏样本，不要附带真实凭证、私有文档或 Vault 内容。
