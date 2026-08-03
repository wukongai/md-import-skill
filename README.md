# MD Import Skill

![MD Import：PDF / Word 到 Obsidian Markdown](docs/images/md-import-cover.png)

把 PDF 或 Word 文件交给 Agent，MD Import 会自动转成 Markdown 并保存到 Obsidian Vault。当前版本是 **v0.1.0 · 公开预览版**。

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

## 安装说明

你只需要把上面的仓库链接交给 Agent，安装和后续准备都由 Agent 完成。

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

## 发布状态与系统范围

| 系统 | 当前证据 | 交付边界 |
|---|---|---|
| macOS | Word、普通 PDF、真实扫描 PDF 已验收 | 当前主要验证平台 |
| Linux | 标准安装、Word、普通 PDF 已在 CI 验证 | MinerU 冷启动未做真实验收 |
| Windows | 基础 CI、标准安装和 Word 验证 | PDF 自动路由、MinerU 与全新环境安装尚未完成真机验收 |

当前不宣称全平台已验证。遇到问题先把错误交给 Agent 在当前项目内诊断；无法安全解决时提交 [GitHub Issues](https://github.com/wukongai/md-import-skill/issues)。

## 支持

- 源码：[github.com/wukongai/md-import-skill](https://github.com/wukongai/md-import-skill)
- 一般问题与建议：[GitHub Issues](https://github.com/wukongai/md-import-skill/issues)
- 安全问题：[GitHub Security](https://github.com/wukongai/md-import-skill/security)
- 参与改进：[参与改进](CONTRIBUTING.md)

需要系统性评审或改造当前项目中的 Skill 时，可选使用 [Skill Engineering](https://github.com/wukongai/skill-engineering)。它不是 MD Import 的依赖，普通转换无需安装。

## 文档导航

- [普通使用手册](USER_GUIDE.md)
- [依赖与系统说明](references/dependencies.md)
- [转换工作流](references/workflow.md)
- [故障排查](references/troubleshooting.md)
- [安全策略](SECURITY.md)
- [版本记录](CHANGELOG.md)
