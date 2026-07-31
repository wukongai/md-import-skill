# MD Import 普通用户手册

这份手册面向希望在 Codex、Claude Code 等 Agent 中，把本地文本型 PDF 或 DOCX 转成 Markdown 并保存到 Obsidian Vault 的用户。

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

当前版本是 `0.1.0rc1` 候选版，不是 Stable。它只处理本地转换，不联网、不上传，也不会修改 `.obsidian/` 配置。

## 一分钟理解

你提供一个本地 PDF 或 DOCX，以及一个明确的输出目录；MD Import 检查依赖和文件类型后生成新的 Markdown。原文件会保留，已存在的同名结果不会被覆盖。

当前支持：

- 文本型 PDF；
- DOCX；
- 通用 Markdown frontmatter；
- 输出冲突保护。

当前不支持：

- 扫描版 PDF 的自动 OCR；
- 网页、YouTube、PPT、Excel 和 EPUB；
- 自动上传 OSS 或自动创建资源卡。

## 1. 安装 Skill

进入你准备使用 MD Import 的项目目录，运行：

```bash
npx skills add wukongai/md-import-skill
```

这条命令从公开仓库下载 Skill。安装器会让你选择 Codex、Claude Code 等 Agent 和项目级/全局范围；首次试用建议选择项目级安装，不要急着加 `-g` 做全局安装。

安装完成后，终端会显示实际目录。Codex 的项目级复制安装通常是：

```text
./.agents/skills/md-import-skill
```

重新启动或刷新 Agent 会话，让宿主重新发现 Skill。你可以直接告诉 Agent：

> 检查 md-import 的运行环境；只检查，不要安装软件或修改配置。

源码、版本与变更记录在 [公开 GitHub 仓库](https://github.com/wukongai/md-import-skill)。

![从安装到 Obsidian Vault 的四步流程](docs/images/md-import-workflow.png)

## 2. 首次环境检查

优先让 Agent 按上一节的自然语言执行。如果你使用 Codex 的项目级复制安装，也可以在项目根目录直接运行：

```bash
python3 ./.agents/skills/md-import-skill/scripts/check_environment.py --format all
```

`python3` 是 Python 解释器；脚本路径指向已安装 Skill；`--format all` 同时检查 DOCX 和 PDF 所需依赖。它只读取 Python 版本和本机命令位置，不联网、不安装软件、不写配置。结果为 `MD_IMPORT_ENVIRONMENT_READY` 才进入第一次转换。

只处理 Word 时可以缩小检查范围：

```bash
python3 ./.agents/skills/md-import-skill/scripts/check_environment.py --format docx
```

只处理 PDF：

```bash
python3 ./.agents/skills/md-import-skill/scripts/check_environment.py --format pdf
```

如果安装器显示的目录不是 `./.agents/skills/md-import-skill`，请把上面三条命令中的 Skill 目录替换成终端显示的实际目录。

## 3. 安装核心依赖

### MarkItDown

MarkItDown 是 DOCX 和文本型 PDF 的核心转换器。建议在独立 Python 虚拟环境中安装：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "markitdown[pdf,docx]"
```

激活这个环境后启动你的 Agent，或者在同一个终端完成转换。Windows PowerShell 激活命令为：

```powershell
.\.venv\Scripts\Activate.ps1
```

### Poppler `pdftotext`

只有 PDF 输入需要 `pdftotext`，它用于判断 PDF 是否包含足够的文本层。

macOS：

```bash
brew install poppler
```

Debian/Ubuntu：

```bash
sudo apt install poppler-utils
```

其他系统请安装 Poppler，并确认 `pdftotext` 已进入 `PATH`。安装完成后重新运行环境检查。

## 4. 第一次转换到 Obsidian

假设你的 Vault 中有一个 `00 Inbox` 目录：

```bash
python3 ./.agents/skills/md-import-skill/scripts/md_import.py "./资料/report.docx" \
  --output-dir "/你的/Vault/00 Inbox" \
  --json
```

文本型 PDF：

```bash
python3 ./.agents/skills/md-import-skill/scripts/md_import.py "./资料/paper.pdf" \
  --output-dir "/你的/Vault/PDF Inbox" \
  --json
```

第一段路径是已安装 Skill 的转换脚本；第二段是本地源文件；`--output-dir` 是你明确允许写入的目录；`--json` 输出便于 Agent 检查的结构化结果。

也可以直接告诉 Agent：

> 把这个本地 DOCX 转成 Markdown，保存到我指定的 Obsidian Vault 收件箱。先检查依赖，不要覆盖已有文件。

Agent 必须先确认源文件和 `--output-dir`，不能自行猜测 Vault 位置。

### 成功标准

- 命令退出码是 `0`；
- JSON 中 `status` 是 `success`；
- `output` 指向一个实际存在且非空的 `.md` 文件；
- Markdown 的 `source` 只包含原文件名，不包含作者机器的绝对路径；
- 原 PDF/DOCX 没有被修改；
- 已存在的结果没有被覆盖。

## 5. 扫描版 PDF 与 MinerU

当 PDF 前五页提取到的文本少于 200 个字符时，MD Import 返回 `OCR_NOT_DELIVERED` 并停止。

MinerU 是可选的外部 OCR 工具，不是 MD Import 当前版本的运行依赖。安装 MinerU 不会自动开启 MD Import 的 OCR，也不会让 MD Import 自动下载模型或调用网络服务。

如果你确实需要处理扫描件：

1. 先阅读 [MinerU 官方安装要求](https://github.com/opendatalab/MinerU)，确认系统、Python、内存、磁盘、许可证和模型下载成本；
2. 建立独立环境后，按官方方式安装：

   ```bash
   python3 -m venv mineru-env
   source mineru-env/bin/activate
   python -m pip install --upgrade pip
   python -m pip install uv
   uv pip install -U "mineru[all]"
   ```

3. 单独运行 MinerU；CPU pipeline 示例：

   ```bash
   mineru -p "./扫描件.pdf" -o "./mineru-output" -b pipeline
   ```

4. 人工检查生成的 Markdown，再放入 Vault；
5. 不要把这条外部流程描述成 MD Import 已交付能力。

MinerU 安装和首次运行可能联网下载包或模型。MD Import 不会替你执行这些命令，也不会读取 MinerU 配置。

![MD Import、MinerU 与 Media Manager 的能力边界](docs/images/md-import-boundaries.png)

## 6. 可选下一步：上传与资源卡

MD Import 的职责到“本地 Markdown 已生成”结束。如果你还希望把 PDF、图片、音频或视频上传到对象存储，并在 Obsidian 中生成资源卡，可以单独了解 [Obsidian Media Manager](https://github.com/wukongai/obsidian-media-manager)。

这是另一个独立 Skill/产品，需要单独安装、完成自己的 onboarding，并由用户明确调用。MD Import 不会自动上传，不会读取 OSS 凭证，也不会自动创建资源卡。

## 7. 常见错误与恢复

- `DEPENDENCY_MISSING`：按 `references/dependencies.md` 安装缺失命令，再运行相同的环境检查。
- `OCR_NOT_DELIVERED`：这是安全停止，不是转换成功；参照 MinerU 可选路径。
- `OUTPUT_EXISTS`：保留已有文件，换一个输出目录或人工处理冲突。
- `CONVERSION_FAILED` / `EMPTY_OUTPUT`：检查源文件和 MarkItDown；失败不会留下最终 Markdown。

更完整的错误说明见 `references/troubleshooting.md`。

## 8. 更新、卸载与数据保留

更新前先查看 [CHANGELOG.md](CHANGELOG.md)，再在项目目录运行：

```bash
npx skills update md-import-skill --project
```

`update` 更新指定 Skill；`--project` 只处理当前项目范围。更新后重新运行环境检查和一份非敏感样本。

卸载项目级 Skill：

```bash
npx skills remove md-import-skill
```

安装器会显示将要移除的项目级 Skill 并等待确认。卸载前确认没有 Agent 正在运行转换任务。

卸载不会删除你的源 PDF/DOCX、已生成 Markdown、Obsidian Vault 或用户配置。MD Import 本身不建立云端账号，也没有远端数据需要清理。

## 9. 获取帮助

- 源码与版本：[MD Import GitHub 仓库](https://github.com/wukongai/md-import-skill)
- 使用问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)

提交问题时只使用合成或脱敏样本，不要上传真实凭证、客户文档或私人 Vault 内容。
