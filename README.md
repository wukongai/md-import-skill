# MD Import Skill

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

把 PDF 或 Word 文件交给 Agent，MD Import 会自动转成 Markdown 并保存到 Obsidian Vault。当前版本是 `0.1.0rc5` 候选版。

## 直接交给 Agent

在 Claudian、Codex 或 Claude Code 中发送：

> 帮我安装这个 Skill：<https://github.com/wukongai/md-import-skill>

安装完成后，把文件交给 Agent：

> 帮我用 MD Import 把这个 PDF 转成 Markdown。

第一次会询问默认保存目录；设置一次后，后续转换不必再重复说明。

## PDF 会自动选方案

| PDF 情况 | 自动方案 | 说明 |
|---|---|---|
| 有正常文字层 | MarkItDown | 快速、轻量 |
| 扫描件或几乎没有文字层 | MinerU | OCR、复杂版面、公式、表格和图片 |
| MarkItDown 结果异常短 | 自动回退 MinerU | 避免把空结果当成功 |

也可以让 Agent 明确选择“更快的 MarkItDown”或“更精细的 MinerU”。

## 当前交付

| 能力 | 状态 |
|---|---|
| PDF 自动判断与双引擎路由 | built-in |
| MarkItDown 异常结果自动回退 | built-in |
| DOCX 转 Markdown | built-in |
| 一次设置默认 Vault 目录 | built-in |
| 通用 frontmatter、冲突保护、原子写入 | built-in |
| MarkItDown / Poppler / MinerU | external-runtime |
| PPT / Excel / EPub / web / YouTube | planned |
| 上传、资源卡、Media Manager 联动 | planned |

## 依赖边界

- [Microsoft MarkItDown](https://github.com/microsoft/markitdown)：Word 和文本型 PDF 的快速转换；
- Poppler `pdftotext`：判断 PDF 是否有文字层；
- [MinerU](https://github.com/opendatalab/MinerU)：扫描件和复杂版面的高质量解析。

这些工具不打包在仓库中。缺少时，Agent 会先说明官方来源、联网、模型、磁盘和环境变化，得到确认后再代为安装并复检。

## 如果你想使用 CLI

一般不需要执行这里的命令。

```bash
npx skills add wukongai/md-import-skill
python3 scripts/check_environment.py --format all --engine auto
python3 scripts/configure.py "04 Inbox/转换" --vault-root "/path/to/Vault"
python3 scripts/md_import.py ./report.pdf --vault-root "/path/to/Vault" --json
```

显式目录和引擎可以临时覆盖：

```bash
python3 scripts/md_import.py ./report.pdf \
  --output-dir ./converted \
  --engine mineru \
  --json
```

## 安全边界

- 只读取指定的本地源文件，只写入默认目录或本次指定目录；
- 不修改或删除源文件，不覆盖已有结果；
- 转换链不上传、不读凭证、不调用私人脚本；
- MinerU 图片保存在 Markdown 旁边的本地 `.assets` 目录；
- 不调用 OSS、飞书、资源卡或尚未开放的 Obsidian 插件；
- 未经单独确认，不创建 public remote，不执行 push、tag 或 Release。

## 验证

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
```

完整步骤见 [MD Import 使用手册](USER_GUIDE.md)。本项目使用 [Apache-2.0](LICENSE) 许可证。

## 支持

- 源码：[github.com/wukongai/md-import-skill](https://github.com/wukongai/md-import-skill)
- 一般问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)
