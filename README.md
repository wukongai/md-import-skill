# MD Import Skill

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

MD Import Skill 把本地文本型 PDF 或 DOCX 转成 Markdown，并安全写入用户明确指定的目录。当前版本为 `0.1.0rc1`：可以作为候选版安装试用，但还不是 Stable，也没有 tag 或 GitHub Release。

## 当前交付

| 能力 | 状态 | 说明 |
|---|---|---|
| Local text PDF | built-in | 前五页文本层不少于 200 字符后使用 MarkItDown |
| Local DOCX | built-in | 使用本机 MarkItDown 离线转换 |
| Generic frontmatter | built-in | `source` 只记录 basename |
| Conflict protection | built-in | 目标存在即安全失败 |
| Scanned PDF OCR | contract-only | 返回 `OCR_NOT_DELIVERED` |
| MinerU / External OCR | contract-only | 可选外部路径，未接入自动 OCR |
| PPT / Excel / EPub / web / YouTube | planned | not delivered |
| Upload and note integrations | planned | not delivered |

## 安装

普通用户在自己的项目目录运行：

```bash
npx skills add wukongai/md-import-skill
```

安装器会让你选择 Agent 和安装范围。首次试用建议选择项目级安装，完成后重新启动或刷新 Agent 会话。完整手册见 [USER_GUIDE.md](USER_GUIDE.md)。

## 运行要求

- Python 3.10 或更高版本；
- [Microsoft MarkItDown](https://github.com/microsoft/markitdown) CLI；
- PDF 输入额外需要 Poppler 的 `pdftotext`。

本项目不打包或再分发 MarkItDown 与 Poppler。依赖说明见 `references/dependencies.md`。

首次使用先按 `USER_GUIDE.md` 执行无副作用环境检查。普通用户从依赖准备到输出 Obsidian Vault 的完整步骤也以该手册为准。

## 使用

在仓库根目录运行：

```bash
python3 scripts/md_import.py ./report.docx --output-dir ./converted --json
```

文本 PDF：

```bash
python3 scripts/md_import.py ./paper.pdf --output-dir ./converted --json
```

默认输出名为 `YYYY-MM-DD-<source-stem>.md`。如果目标已经存在，命令返回 `OUTPUT_EXISTS`，不会覆盖。

## 退出码

| 退出码 | 含义 |
|---:|---|
| 0 | 成功 |
| 2 | 输入、路径或格式无效 |
| 3 | 依赖缺失或 PDF 探测失败 |
| 4 | 低文本 PDF；OCR not delivered |
| 5 | 转换失败或空输出 |
| 6 | 输出冲突 |

## 安全边界

- 只读取用户指定的本地源文件；
- 只写入用户显式给出的输出目录；
- 不发起网络请求，不读取 token、cookie 或环境凭证；
- 不删除或修改源文件；
- 不调用 OSS、飞书、Obsidian、Media Manager 或私有后处理链；
- Skill 运行时不会创建 public remote，也不会执行 push、tag 或 Release；这些仓库操作始终需要项目维护者单独确认。

## 验证

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
```

详细流程、失败恢复与依赖见 `references/`。本项目使用 [Apache-2.0](LICENSE) 许可证。

如果转换完成后还需要上传媒体并生成 Obsidian 资源卡，请单独了解 [Obsidian Media Manager](https://github.com/wukongai/obsidian-media-manager)。它不是本 Skill 的运行依赖，MD Import 不会自动上传或调用它。

## 支持

- 源码：[github.com/wukongai/md-import-skill](https://github.com/wukongai/md-import-skill)
- 一般问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)

提交问题时请使用合成或脱敏样本，不要附带真实凭证、私有文档或 Vault 内容。
