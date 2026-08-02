# MD Import 普通用户手册

这份手册面向不想学习终端命令的普通用户。你只需要在 Obsidian 或 Codex 中打开一个 Agent，然后把下面的提示词直接复制给 Agent。

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

当前版本是 `0.1.0rc2` 候选版，不是 Stable。它可以把本地文本型 PDF 或 DOCX 转成 Markdown；不上传文件，也不会修改 `.obsidian/` 配置。

## 一分钟理解

你负责两件事：

1. 告诉 Agent 要处理哪个文件；
2. 告诉 Agent 保存到 Vault 的哪个目录。

Agent 负责安装 Skill、检查依赖、在获得确认后准备依赖、执行转换并检查结果。安装外部依赖可能联网或写入本机环境，Agent 必须先向你说明影响，不能静默安装。

当前支持文本型 PDF 和 DOCX。扫描版 PDF 的 OCR、MinerU、媒体上传和资源卡都是独立后续能力。

## 1. 选择你的 Agent 入口

### 方式 A：在 Obsidian 内使用 Claudian

Claudian 可以把 Claude Code、Codex 等 Agent 放进 Obsidian 侧边栏，并让当前 Vault 成为 Agent 的工作目录。

1. 打开 `Obsidian → 设置 → 第三方插件 → 浏览`；
2. 搜索 `Claudian`，安装并启用；
3. 按 Claudian 自己的说明连接 Claude Code 或 Codex；
4. 打开 Claudian 对话窗口。

Claudian 的要求、安装和隐私说明以 [Claudian 官方仓库](https://github.com/YishenTu/claudian) 为准。MD Import 不打包或维护 Claudian。

### 方式 B：用 Codex 打开 Vault

如果你已经使用 Codex，直接把 Obsidian Vault 根目录作为 Codex 项目打开。这样 Agent 可以在你明确指定的 Vault 子目录中生成 Markdown。

无论选择哪一种方式，都不要让 Agent 猜测 Vault 或输出目录。

## 2. 一句话安装

把下面整段直接复制给 Agent：

> 请在当前 Obsidian Vault 项目中，以项目级方式安装公开版 MD Import Skill：<https://github.com/wukongai/md-import-skill>。不要全局安装。安装后先运行只读环境检查。如果缺少 MarkItDown 或 PDF 所需的 Poppler，请先告诉我安装对象、官方来源、是否需要联网、会写入哪里；得到我的明确确认后再代我安装。安装完成后重新检查，并用一个非敏感样本验证。不要安装 MinerU，除非我之后明确要求。

这就是“一键安装”：用户只提出一次目标，Agent 负责后续检查和操作。它不是静默安装。Agent 遇到联网下载、系统包管理器、管理员权限或环境修改时，仍需向你确认。

安装成功时，Agent 应明确告诉你：

- Skill 安装在项目级还是全局；应为项目级；
- MarkItDown 是否可用；
- 处理 PDF 时 `pdftotext` 是否可用；
- 是否完成非敏感样本验证；
- 哪些操作没有执行。

![从安装到 Obsidian Vault 的四步流程](docs/images/md-import-workflow.png)

## 3. 一句话转换

### Word 转 Markdown

把文件拖给 Agent、用 `@` 引用文件，或告诉 Agent 文件在 Vault 中的位置，然后发送：

> 请用 MD Import 把这个 DOCX 转成 Markdown，保存到当前 Vault 的 `00 Inbox`。先检查依赖，不要覆盖已有文件；完成后检查 Markdown 是否非空、正文是否可读、`source` 是否只有原文件名，并告诉我生成位置。

### PDF 转 Markdown

> 请用 MD Import 把这个本地 PDF 转成 Markdown，保存到当前 Vault 的 `00 Inbox`。先检查它是否有文本层；不要覆盖已有文件。完成后检查结果并告诉我生成位置。

如果你没有明确文件或输出目录，Agent 应先询问，不得自行猜测。

### 成功标准

- Agent 明确报告转换成功；
- 指定目录出现新的 `.md` 文件；
- Markdown 正文非空且可读；
- `source` 只包含原文件名，不包含本机绝对路径；
- 原 PDF/DOCX 未被修改；
- 同名结果已存在时不会被覆盖。

## 4. 扫描版 PDF 与 MinerU

当 PDF 前五页几乎没有文本层时，MD Import 返回 `OCR_NOT_DELIVERED` 并停止。这是安全边界，不是程序损坏。

MinerU 是可选的外部 OCR 工具，不是 MD Import 的核心依赖，也没有打包在本 Skill 中。安装 MinerU 不会让 MD Import 自动切换 OCR。

需要继续处理扫描件时，可以直接复制给 Agent：

> 这个 PDF 返回了 `OCR_NOT_DELIVERED`。请先查看 MinerU 官方安装要求，告诉我系统兼容性、Python 版本、联网、模型下载、磁盘、内存和预计影响。不要修改 MD Import。得到我的明确确认后，再按照 MinerU 官方方案建立独立环境并安装；安装后单独调用 MinerU 处理这个文件，并让我检查结果。

Agent 应以 [MinerU 官方仓库](https://github.com/opendatalab/MinerU) 的当前说明为准。MinerU 的程序、模型、许可证和更新由其官方项目负责。

![MD Import、MinerU 与 Media Manager 的能力边界](docs/images/md-import-boundaries.png)

## 5. 可选下一步：上传与资源卡

MD Import 的职责到“本地 Markdown 已生成”结束。如果你还需要上传 PDF、图片、音频或视频，并在 Obsidian 中生成资源卡，可以让 Agent 单独安装和调用 [Obsidian Media Manager](https://github.com/wukongai/obsidian-media-manager)。

可以对 Agent 说：

> Markdown 转换已经完成。请先介绍 Obsidian Media Manager 的公开安装方式和数据边界；未经我确认不要上传。确认后再处理素材上传和资源卡。

MD Import 不会自动上传、读取 OSS 凭证或创建资源卡。

## 6. 常见问题

- `DEPENDENCY_MISSING`：让 Agent 说明缺少什么、官方来源和安装影响，确认后代为安装并复检。
- `OCR_NOT_DELIVERED`：当前 PDF 需要 OCR；按上一节单独评估 MinerU。
- `OUTPUT_EXISTS`：已有结果被保留；让 Agent 换目录或由你决定如何处理冲突。
- `CONVERSION_FAILED` / `EMPTY_OUTPUT`：让 Agent 检查源文件与 MarkItDown；失败不会留下最终 Markdown。

## 7. 更新、卸载与数据保留

更新时告诉 Agent：

> 请检查 MD Import 的公开变更记录。如果适合当前项目，只更新项目级安装；更新后重新做环境检查和非敏感样本验证，不要改成全局安装。

卸载时告诉 Agent：

> 请卸载当前项目中的 MD Import Skill。先告诉我将移除哪个目录；不要删除源 PDF/DOCX、已生成 Markdown、Obsidian Vault 或其他用户数据。

卸载不会删除源文件、已生成 Markdown 或 Vault 内容。MD Import 不建立云端账号。

## 8. 获取帮助

- 源码与版本：[MD Import GitHub 仓库](https://github.com/wukongai/md-import-skill)
- 使用问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)

提交问题时只使用合成或脱敏样本，不要上传真实凭证、客户文档或私人 Vault 内容。

## 高级用户：命令与排错

普通用户不需要执行本节命令。本节用于审计、自动化或 Agent 排障。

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

完整依赖细节见 `references/dependencies.md`，错误恢复见 `references/troubleshooting.md`。
