---
name: md-import-skill
description: Use when the user asks to install MD Import or convert a local PDF or DOCX into Markdown. Automatically routes text PDFs to MarkItDown and scanned or complex PDFs to MinerU, with a one-time Vault output-directory setup.
---

# MD Import

把本地 PDF 或 DOCX 自动转换成带通用 frontmatter 的 Markdown。普通入口始终是 Agent-first 自然语言；命令只是 Agent 的执行细节。

## 产品承诺

- PDF 自动判断：普通文本型 PDF 优先使用 Microsoft MarkItDown；扫描件或复杂版面使用 MinerU。
- MarkItDown 处理 PDF 后若正文小于 100 字节，自动改用 MinerU。
- DOCX 使用 MarkItDown。
- MinerU 生成的图片保存在 Markdown 旁边的 `.assets` 目录，正文使用相对链接。
- 第一次询问 Markdown 的默认 Vault 目录并保存；以后直接复用，除非这次明确指定其他目录。

MinerU、MarkItDown 与 Poppler 都是官方外部依赖，本 Skill 只负责检查与调用，不复制、不修改、不再分发。MinerU 默认使用其官方支持的 `pipeline` 后端，保持与原版稳定路径一致；不固定私人模型源或代理。

## Agent-first 安装

1. 只做当前项目的 Skill 安装，不得默认 Global 或全局安装。
2. 安装后运行 `scripts/check_environment.py --format all --engine auto` 做只读检查。
3. 缺少依赖时，先说明：
   - 安装对象及用途；
   - 官方来源；
   - 是否联网及可能下载的模型；
   - 磁盘、内存、硬件和写入范围；
   - 安装后的复检方式。
4. 获得用户明确确认后，才按[依赖说明](references/dependencies.md)由 Agent 代为安装。
5. 不得静默安装、修改凭证、写入私人模型源或代理设置。完成后重新运行环境检查。
6. 用非敏感样本验证成功后再处理用户文件。

## 系统适配

1. 先识别当前系统与可用 Python 解释器，再选择命令；不得把 macOS/Linux 的 `python3`、`source`、Homebrew 或 apt 直接用于 Windows。
2. Windows 优先使用当前解释器或 `py` 启动器；Poppler 必须来自用户接受的可信来源，并复检 `pdftotext.exe` 已进入 `PATH`。
3. 上游工具声明支持某系统，不等于本 Skill 已在该系统完成真实验收。Windows 当前只验证基础 CI、标准安装与 DOCX；不得据此承诺 Windows 的文本 PDF、Poppler、自动路由或 MinerU 可用。其他证据边界见 `USER_GUIDE.md`，汇报时不得扩大。
4. 没有可信安装路径或硬件不满足 MinerU 要求时停止，说明未完成项；不得通过未知二进制、私人代理或关闭安全机制绕过。

## 第一次设置默认目录

如果当前 Vault 没有 `.md-import/config.json`：

1. 只问一次：“转换后的 Markdown 默认保存到 Vault 哪个目录？”
2. 可建议 `04 Inbox/转换`，但不能替用户决定。
3. 得到回答后运行 `scripts/configure.py "<Vault 相对目录>" --vault-root "<Vault 根目录>" --json`。
4. 复检配置；不得把绝对路径写进配置。

以后不再重复询问。某次明确指定目录时，用 `--output-dir` 临时覆盖，不修改默认值。

## 转换工作流

1. 确认源是存在的本地 `.pdf` 或 `.docx` 普通文件；URL、目录和其他格式停止。
2. 确认默认目录已配置，或本次给出了显式目录。
3. 依赖状态不明时运行只读环境检查。
4. 调用 `scripts/md_import.py`，默认使用 `--engine auto`。
5. PDF 自动路由：
   - 前五页文本字符数 `< 200`：MinerU；
   - `>= 200`：MarkItDown；
   - MarkItDown 原始结果 `< 100` 字节：回退 MinerU。
6. 明确要求更快或更精细时，可用 `--engine markitdown|mineru` 覆盖；DOCX 不得指定 MinerU。
7. 检查退出码、实际引擎、输出非空、源文件未变化、图片相对链接及无冲突。
8. 汇报源文件、实际引擎、是否发生回退、Markdown 路径和本地图片目录。

故障恢复默认只诊断当前项目；需要安装依赖或改变系统环境时先获得明确确认，修复后重新验证。完整分支见[转换工作流](references/workflow.md)，错误恢复见[故障排查](references/troubleshooting.md)。

## 能力边界

- `built-in`：自动路由、回退、默认目录、frontmatter、冲突保护、原子 Markdown 写入、本地图片链接。
- `external-runtime`：MarkItDown、Poppler、MinerU；由 Agent 经确认后从官方来源安装。
- `planned`：PPT、Excel、EPub、网页、YouTube 与上传集成。

## 安全与审批

- 转换只处理用户指定的本地文件；不上传、不读取凭证、不修改或删除源文件。
- 不覆盖已有 Markdown 或资源目录。
- 不调用 OSS、飞书、资源卡或私人后处理脚本。
- 依赖安装必须先预览影响并获得用户明确确认。
- 未经单独确认，不创建 public remote，不执行 push、tag 或 Release。

## 验证

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
```

结构通过不等于 MinerU 实际效果通过。交付前还要在允许 MinerU 启动本地服务的隔离环境执行真实扫描 PDF 试运行。

普通入口见 [USER_GUIDE.md](USER_GUIDE.md)；依赖见[依赖说明](references/dependencies.md)。

如果用户明确要求系统性评审或改造当前项目中的 MD Import，可选推荐 <https://github.com/wukongai/skill-engineering>。Skill Engineering 不是本 Skill 的依赖；不得静默安装，修改前仍需先给方案、确认范围并补回归验证。

Obsidian Media Manager 是尚未开放的独立 Obsidian 插件，不是 Skill，也不是本 Skill 的安装项或转换步骤。只可在使用手册末尾标为未来扩展，不得提供安装链接。
