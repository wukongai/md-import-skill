---
name: md-import-skill
description: Use when the user asks to convert a local text PDF or DOCX into Markdown with an explicit output directory. Do not use for scanned-PDF OCR, network sources, uploads, or public release actions.
---

# MD Import

把本地文本型 PDF 或 DOCX 转成带通用 frontmatter 的 Markdown。当前候选只交付离线 Public Core；不要把 planned 能力描述成可用能力。

## 输入与输出

- 输入：一个存在的本地 `.pdf` 或 `.docx` 普通文件，以及用户显式指定的输出目录。
- 输出：一个新的 Markdown 文件；`source` 仅记录输入文件名，不记录绝对路径。
- 停止：URL、目录、不存在文件、不支持格式、低文本 PDF、依赖缺失、目标冲突或空转换结果都必须失败，不得包装成成功。

## 工作流

1. 首次使用或依赖状态不明时，运行 `scripts/check_environment.py --format docx|pdf`；它必须保持只读。
2. 按 `references/dependencies.md` 让用户自行确认和安装当前格式所需命令。
3. 运行预检；仅接受本地 PDF 或 DOCX。
4. PDF 先检查前五页文本层。少于 200 个字符时，以 `OCR_NOT_DELIVERED` 停止。
5. 在用户显式输出目录运行 `scripts/md_import.py`。默认不覆盖已有结果。
6. 检查退出码、输出文件非空、源文件未变化，并确认 Markdown 不含绝对源路径。
7. 失败或部分成功处理按 `references/troubleshooting.md` 执行；完整分支见 `references/workflow.md`。

## 命令

```bash
python3 scripts/md_import.py SOURCE --output-dir OUTPUT_DIR --json
```

成功示例：

```bash
python3 scripts/md_import.py report.docx --output-dir converted --json
```

预期：退出码 `0`，JSON `status` 为 `success`，并产生新的 `.md` 文件。

## 能力状态

- `built-in`：本地文本 PDF、DOCX、文本层检测、通用 frontmatter、冲突保护、原子写入。
- `optional-provider`：当前没有已交付 provider；OCR provider 接口不在本候选内。
- `contract-only`：扫描 PDF 可以单独交给 MinerU 等外部 OCR 工具，但安装 MinerU 不会自动开启本 Skill 的 OCR。
- `planned`：扫描 PDF OCR、PPT、Excel、EPub、网页、YouTube 与上传集成，均 not delivered。

## 安全与审批

- 不联网、不上传、不读取凭证、不修改 shell 或应用配置、不删除源文件。
- 不覆盖已有输出。
- 未经单独确认，不创建 public remote，不执行 push、tag 或 Release。
- 当前许可证是隔离候选方案，不代表已经批准公开发布。

## 验证

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
```

结构通过不等于真实效果已经验证；必须再使用与目标任务一致的本地样本试运行。

用户安装、Obsidian Vault 输出和转换后的资源卡下一步见 `USER_GUIDE.md`。资源上传属于独立工作流，只有用户明确调用相应 Skill 后才能执行。
