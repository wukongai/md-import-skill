# MD Import 使用手册

你不需要记命令。打开一个能操作 Obsidian Vault 的 Agent，把安装链接和 PDF 或 Word 文件交给它即可。

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

当前版本是 `0.1.0rc5` 候选版。PDF 进入后会自动选择处理方案：普通文本型 PDF 使用 Microsoft MarkItDown，扫描件或复杂版面使用 MinerU；Word 使用 MarkItDown。

## 发布状态与系统范围

- `macOS`：已经完成 Word、普通 PDF 和真实扫描 PDF 转换验收；
- `Linux`：已经在 CI 中完成标准安装、Word 和普通 PDF 验证；
- `Windows`：已经在 CI 中完成标准安装与 Word 验证，可以参与候选版测试；PDF 自动路由、Poppler、MinerU 和全新环境安装尚未完成 Windows 真机验收。

你可以按照下面的步骤安装和使用。当前仍是候选版，不是“所有电脑零问题”的 Stable 版本。遇到安装或转换问题，把错误原样交给 Agent：

> 请根据当前系统诊断这个问题，只修改当前项目；需要安装依赖或改变系统环境时先告诉我，修复后重新验证 MD Import。

如果当前 Agent 仍无法解决，请提交到 [GitHub Issues](https://github.com/wukongai/md-import-skill/issues)。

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

安装完成后，Agent 会告诉你可以开始使用。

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

## 5. 完成后检查

- Agent 告诉你实际使用了 `markitdown` 或 `mineru`；
- 默认目录或本次指定目录中出现新的 `.md` 文件；
- 打开后能看到正文；
- MinerU 抽出图片时，旁边会有同名 `.assets` 目录；
- 原 PDF 或 Word 仍然保留；
- 已有同名 Markdown 或资源目录不会被覆盖。

## 6. 遇到提示怎么办

- 如果还没有默认目录，告诉 Agent 想保存到 Vault 的哪个目录；
- 如果转换工具还没有准备好，直接回复“请帮我继续安装并完成转换”；
- 如果文件损坏、加密或目标文件已经存在，Agent 会告诉你原因和下一步怎么做。

## 7. 更新、卸载与数据保留

更新：

> 帮我把当前项目里的 MD Import 更新到适合使用的最新版本，并在更新后检查一次。

卸载：

> 帮我卸载当前项目里的 MD Import。保留我的源文件、已经生成的 Markdown、`.assets` 图片和 Obsidian Vault。

## 8. 获取帮助

- 源码与版本：[MD Import GitHub 仓库](https://github.com/wukongai/md-import-skill)
- 使用问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)

### 可选：继续优化这个 Skill

如果希望让 Agent 系统地评审、测试或改造当前项目中的 MD Import，可以选择 [Skill Engineering](https://github.com/wukongai/skill-engineering)。它不是 MD Import 的依赖，也不需要为了正常转换而安装。

可以把这句话交给 Agent：

> 帮我安装这个 Skill Engineering 项目：<https://github.com/wukongai/skill-engineering>，然后只针对当前项目里的 MD Import 先做评审和改造方案；我确认后再修改，并在修改后运行完整测试。

## 后续扩展：Obsidian 插件

如果以后还需要上传文件并在 Obsidian 中生成资源卡，可以关注 Obsidian Media Manager。

它是独立的 Obsidian 插件，不是 MD Import Skill，目前尚未开放。这里不提供安装链接，也不属于本手册的操作流程。
