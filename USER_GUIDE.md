# MD Import 使用手册

你不需要记命令。打开一个能操作 Obsidian Vault 的 Agent，把安装链接和文件交给它即可。

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

当前版本是 `0.1.0rc3` 候选版。它可以把本地文本型 PDF 或 DOCX 转成 Markdown；不会上传文件，也不会修改 `.obsidian/` 配置。

## 你可以用它做什么

你只要告诉 Agent 两件事：

1. 要处理哪个 PDF 或 Word 文件；
2. Markdown 要保存到 Vault 的哪个目录。

其余步骤交给 Agent。

当前支持文本型 PDF 和 DOCX。扫描版 PDF 可以继续交给 MinerU；文件上传和 Obsidian 资源卡可以继续交给 Media Manager。

## 1. 打开 Agent

任选一种方式。

### 在 Obsidian 里使用

1. 打开 `Obsidian → 设置 → 第三方插件 → 浏览`；
2. 搜索并启用 `Claudian`；
3. 按照 Claudian 的提示连接 Codex 或 Claude Code；
4. 打开 Claudian 对话窗口。

具体安装要求以 [Claudian 官方仓库](https://github.com/YishenTu/claudian) 为准。

### 用 Codex 打开 Vault

如果你已经在使用 Codex，直接用 Codex 打开 Obsidian Vault 根目录。

## 2. 安装 MD Import

把这一句话直接复制给 Agent：

> 帮我安装这个 Skill：<https://github.com/wukongai/md-import-skill>

接下来按 Agent 的提示确认即可。安装完成后，它会告诉你是否可以开始转换。

![从安装到 Obsidian Vault 的四步流程](docs/images/md-import-workflow.png)

## 3. 一句话转换

把文件拖给 Agent、用 `@` 引用文件，或者告诉它文件的位置。

### Word 转 Markdown

> 帮我用 MD Import 把这个 Word 文件转成 Markdown，保存到当前 Vault 的 `00 Inbox`。

### PDF 转 Markdown

> 帮我用 MD Import 把这个 PDF 转成 Markdown，保存到当前 Vault 的 `00 Inbox`。

如果你想保存到其他目录，把 `00 Inbox` 换成你的目录即可。

### 完成后检查

- Agent 告诉你转换已经完成；
- 指定目录里出现新的 `.md` 文件；
- 打开后能看到完整正文；
- 原 PDF 或 Word 文件仍然保留；
- 已有同名结果不会被覆盖。

## 4. 扫描版 PDF

如果 Agent 告诉你这个 PDF 没有文字层或返回 `OCR_NOT_DELIVERED`，继续发送：

> 这个 PDF 需要 OCR，请帮我按照 MinerU 官方方案处理。

MinerU 需要单独安装，也可能下载模型。Agent 会先告诉你所需的空间、联网和环境变化，再请你确认。

MinerU 的安装方式以 [MinerU 官方仓库](https://github.com/opendatalab/MinerU) 为准。它不会自动改变 MD Import，也不会让 MD Import 自动切换 OCR。

![MD Import、MinerU 与 Media Manager 的能力边界](docs/images/md-import-boundaries.png)

## 5. 上传文件并生成资源卡

Markdown 转换完成后，如果你还想上传 PDF、图片、音频或视频，并在 Obsidian 里生成资源卡，继续发送：

> 帮我安装并使用这个 Skill 处理文件上传和 Obsidian 资源卡：<https://github.com/wukongai/obsidian-media-manager>

这一步由 Obsidian Media Manager 完成，只有你明确提出时才会执行。MD Import 本身不会自动上传，也不会读取 OSS 凭证或创建资源卡。

## 6. 遇到提示怎么办

- `DEPENDENCY_MISSING`：让 Agent 帮你准备缺少的依赖，然后重新检查。
- `OCR_NOT_DELIVERED`：按第 4 节继续使用 MinerU。
- `OUTPUT_EXISTS`：目标文件已经存在；告诉 Agent 换一个目录或文件名。
- `CONVERSION_FAILED` / `EMPTY_OUTPUT`：让 Agent 检查源文件后重试。

## 7. 更新、卸载与数据保留

更新：

> 帮我把当前项目里的 MD Import 更新到适合使用的最新版本，并在更新后检查一次。

卸载：

> 帮我卸载当前项目里的 MD Import。保留我的源文件、已经生成的 Markdown 和 Obsidian Vault。

## 8. 获取帮助

- 源码与版本：[MD Import GitHub 仓库](https://github.com/wukongai/md-import-skill)
- 使用问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)

提交问题时，请使用合成或脱敏样本，不要附带真实凭证、私人文档或 Vault 内容。

## 如果你想使用命令

一般不需要执行本节命令。它们只用于自动化和排错。

项目级安装：

```bash
npx skills add wukongai/md-import-skill
```

只读环境检查：

```bash
python3 ./.agents/skills/md-import-skill/scripts/check_environment.py --format all
```

安装 MarkItDown 的隔离环境示例：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "markitdown[pdf,docx]"
```

PDF 在 macOS 上额外安装 Poppler：

```bash
brew install poppler
```

Debian/Ubuntu：

```bash
sudo apt install poppler-utils
```

转换示例：

```bash
python3 ./.agents/skills/md-import-skill/scripts/md_import.py "./资料/report.docx" \
  --output-dir "./00 Inbox" \
  --json
```

更新和卸载：

```bash
npx skills update md-import-skill --project
npx skills remove md-import-skill
```

完整依赖说明见 `references/dependencies.md`，错误处理见 `references/troubleshooting.md`。
