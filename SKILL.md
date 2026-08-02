---
name: md-import-skill
description: Use when the user asks to install MD Import or convert a local text PDF or DOCX into Markdown with an explicit output directory. Do not use for automatic scanned-PDF OCR, network sources, uploads, or public release actions.
---

# MD Import

把本地文本型 PDF 或 DOCX 转成带通用 frontmatter 的 Markdown。普通用户默认走 Agent-first 自然语言入口；命令属于 Agent 的执行细节。

## 输入与输出

- 输入：一个存在的本地 `.pdf` 或 `.docx` 普通文件，以及用户显式指定的输出目录。
- 输出：一个新的 Markdown 文件；`source` 仅记录输入文件名，不记录绝对路径。
- 停止：URL、目录、不存在文件、不支持格式、低文本 PDF、依赖缺失、目标冲突或空转换结果都必须失败，不得包装成成功。

## Agent-first 首次安装

1. 只做项目级 Skill 安装，不得默认 Global 或全局安装。
2. 安装后先运行 `scripts/check_environment.py --format docx|pdf` 做只读环境检查。
3. 环境已就绪时，使用非敏感样本验证后再处理用户文件。
4. 缺少依赖时，先向用户说明：
   - 安装对象及用途；
   - 官方来源；
   - 是否需要联网；
   - 写入范围和是否使用系统包管理器；
   - 安装后如何重新验证。
5. 只有获得用户明确确认后，才可以由 Agent 按 `references/dependencies.md` 代为安装。
6. 不得静默安装、修改凭证或扩大为全局 Skill。完成安装后必须重新运行环境检查。

用户只需表达安装目标；Agent 负责检查、解释、申请确认、执行和复检。安装依赖可能联网，但转换运行时仍保持本地离线。

## 转换工作流

1. 确认用户给出了源文件与输出目录；缺一项就询问，不能猜测 Vault。
2. 首次使用或依赖状态不明时，运行只读环境检查。
3. 仅接受本地 PDF 或 DOCX。
4. PDF 先检查前五页文本层。少于 200 个字符时，以 `OCR_NOT_DELIVERED` 停止。
5. 在用户显式输出目录运行 `scripts/md_import.py`。默认不覆盖已有结果。
6. 检查退出码、输出文件非空、源文件未变化，并确认 Markdown 不含绝对源路径。
7. 失败或部分成功处理按 `references/troubleshooting.md` 执行；完整分支见 `references/workflow.md`。

## MinerU 外部引导

MinerU 不是运行依赖，也未接入自动 OCR。用户希望继续处理扫描件时：

1. 引用 MinerU 官方要求，说明联网、模型、硬件和磁盘成本；
2. 获得用户明确确认后，按官方方案建立独立环境；
3. 单独调用 MinerU 并让用户检查结果。

安装 MinerU 不会自动切换 MD Import 的 OCR；不要把外部流程描述成 built-in。

## 能力状态

- `built-in`：本地文本 PDF、DOCX、文本层检测、通用 frontmatter、冲突保护、原子写入。
- `optional-provider`：当前没有已交付 provider。
- `contract-only`：扫描 PDF 可以单独交给 MinerU 等外部 OCR 工具。
- `planned`：自动 OCR、PPT、Excel、EPub、网页、YouTube 与上传集成均 not delivered。

## 安全与审批

- 转换运行时不联网、不上传、不读取凭证、不删除源文件。
- 不覆盖已有输出。
- 依赖安装必须先预览影响并获得用户明确确认。
- 未经单独确认，不创建 public remote，不执行 push、tag 或 Release。

## 验证

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
```

结构通过不等于真实效果已经验证；必须再使用与目标任务一致的本地样本试运行。

普通用户入口见 `USER_GUIDE.md`；依赖见 `references/dependencies.md`；完整转换流程见 `references/workflow.md`。

Obsidian Media Manager 是尚未开放的独立 Obsidian 插件，不是 Skill，也不是本 Skill 的安装项或转换步骤。不得提供安装链接或引导当前用户安装；只可在使用手册末尾将其标为未来扩展。
