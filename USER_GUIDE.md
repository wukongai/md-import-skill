# MD Import 使用手册

你不需要记命令。打开一个能操作 Obsidian Vault 的 Agent，把安装链接和 PDF 或 Word 文件交给它即可。

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

当前版本是 `0.1.0rc5` 候选版。PDF 进入后会自动选择处理方案：普通文本型 PDF 使用 Microsoft MarkItDown，扫描件或复杂版面使用 MinerU；Word 使用 MarkItDown。

## 你可以用它做什么

- 把本地 PDF 自动转成 Markdown；
- 把本地 Word 转成 Markdown；
- 自动识别扫描件并启用 MinerU；
- MarkItDown 抽取结果异常时自动切换 MinerU；
- 第一次选择默认目录，以后不必每次重复说明；
- 把 MinerU 抽出的图片保存在 Markdown 旁边，用相对链接打开。

## 1. 打开 Agent

任选一种方式。

### 在 Obsidian 里使用

1. 打开 `Obsidian → 设置 → 第三方插件 → 浏览`；
2. 搜索并启用 `Claudian`；
3. 按照 Claudian 的提示连接 Codex 或 Claude Code；
4. 打开 Claudian 对话窗口。

具体安装要求以 [Claudian 官方仓库](https://github.com/YishenTu/claudian) 为准。

### 用 Codex 打开 Vault

如果已经在使用 Codex，直接用 Codex 打开 Obsidian Vault 根目录。

## 2. 安装 MD Import

把这一句话直接复制给 Agent：

> 帮我安装这个 Skill：<https://github.com/wukongai/md-import-skill>

接下来按 Agent 的提示确认即可。它会检查 MarkItDown、Poppler 和 MinerU；如果缺少某项，会先说明官方来源、联网、模型下载、磁盘空间和环境变化，再询问是否代为安装。

![从安装到 Obsidian Vault 的四步流程](docs/images/md-import-workflow.png)

## 3. 一句话转换

把文件拖给 Agent、用 `@` 引用文件，或者告诉它文件的位置。

### 第一次：选择默认目录

直接发送：

> 帮我用 MD Import 把这个 PDF 转成 Markdown。

第一次会询问：

> 转换后的 Markdown 默认保存到 Vault 哪个目录？

回答一个 Vault 内目录，例如：

> `04 Inbox/转换`

这个选择会保存在当前 Vault 的 `.md-import/config.json`。以后继续发送文件即可，不必重复目录。

### 以后：直接交文件

PDF：

> 帮我用 MD Import 把这个 PDF 转成 Markdown。

Word：

> 帮我用 MD Import 把这个 Word 文件转成 Markdown。

某一次想换目录：

> 帮我把这个 PDF 转成 Markdown，这次保存到 `00 Inbox`。

这次的目录不会改掉已经保存的默认目录。

## 4. PDF 怎样自动选择

![MD Import 自动选择 MarkItDown 或 MinerU](docs/images/md-import-boundaries.png)

你不需要判断 PDF 类型：

1. MD Import 检查前五页是否有可提取文字；
2. 文字正常时使用 MarkItDown，速度更快；
3. 几乎没有文字时使用 MinerU，处理扫描件和复杂版面；
4. 如果 MarkItDown 得到的正文异常短，会自动改用 MinerU；
5. 完成后会告诉你实际用了哪个引擎。

如果更在意速度，可以说：

> 这个 PDF 请优先用 MarkItDown。

如果有多栏、公式、表格或复杂排版，可以说：

> 这个 PDF 请直接用 MinerU 做精细转换。

MinerU 是 MD Import 自动路由中的外部依赖，安装和运行要求以 [MinerU 官方仓库](https://github.com/opendatalab/MinerU) 为准。首次运行可能下载模型，也可能需要较长时间。

## 5. 完成后检查

- Agent 告诉你实际使用了 `markitdown` 或 `mineru`；
- 默认目录或本次指定目录中出现新的 `.md` 文件；
- 打开后能看到正文；
- MinerU 抽出图片时，旁边会有同名 `.assets` 目录；
- 原 PDF 或 Word 仍然保留；
- 已有同名 Markdown 或资源目录不会被覆盖。

## 6. 遇到提示怎么办

- `CONFIG_REQUIRED`：告诉 Agent 默认目录，设置一次即可。
- `DEPENDENCY_MISSING`：让 Agent 按官方来源准备缺少的依赖，然后重新检查。
- `PDF_TEXT_PROBE_FAILED`：PDF 可能损坏、加密或无法读取文字层。
- `CONVERSION_FAILED`：查看 Agent 给出的 MarkItDown 或 MinerU 错误摘要。
- `MINERU_OUTPUT_NOT_FOUND`：MinerU 没有生成可用 Markdown。
- `OUTPUT_EXISTS`：目标结果已经存在；换一个目录或先处理已有文件。

## 7. 更新、卸载与数据保留

更新：

> 帮我把当前项目里的 MD Import 更新到适合使用的最新版本，并在更新后检查一次。

卸载：

> 帮我卸载当前项目里的 MD Import。保留我的源文件、已经生成的 Markdown、`.assets` 图片和 Obsidian Vault。

## 8. 获取帮助

- 源码与版本：[MD Import GitHub 仓库](https://github.com/wukongai/md-import-skill)
- 使用问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)

提交问题时，请使用合成或脱敏样本，不要附带真实凭证或私人文档。

## 如果你想使用命令

一般不需要执行本节命令。它们只用于自动化和排错。

项目级安装：

```bash
npx skills add wukongai/md-import-skill
```

只读环境检查：

```bash
python3 ./.agents/skills/md-import-skill/scripts/check_environment.py \
  --format all \
  --engine auto
```

保存默认目录：

```bash
python3 ./.agents/skills/md-import-skill/scripts/configure.py \
  "04 Inbox/转换" \
  --vault-root "/path/to/Vault" \
  --json
```

自动转换：

```bash
python3 ./.agents/skills/md-import-skill/scripts/md_import.py "./资料/report.pdf" \
  --vault-root "/path/to/Vault" \
  --engine auto \
  --json
```

显式目录可用 `--output-dir` 覆盖；显式引擎可用 `--engine markitdown|mineru` 覆盖。

更新和卸载：

```bash
npx skills update md-import-skill --project
npx skills remove md-import-skill
```

完整依赖说明见 `references/dependencies.md`，错误处理见 `references/troubleshooting.md`。

## 后续扩展：Obsidian 插件

如果以后还需要上传文件并在 Obsidian 中生成资源卡，可以关注 Obsidian Media Manager。

它是独立的 Obsidian 插件，不是 MD Import Skill，目前尚未开放。这里不提供安装链接，也不属于本手册的操作流程。
