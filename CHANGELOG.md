# Changelog

## 0.1.0rc5 - 2026-08-03

- 恢复私有原版的核心能力：PDF 自动判断并在 MarkItDown 与 MinerU 之间路由。
- 文本型 PDF 优先使用 MarkItDown；扫描件使用 MinerU；MarkItDown 原始结果小于 100 字节时自动回退 MinerU。
- MinerU 作为官方外部依赖接入，图片保存到 Markdown 旁边的本地 `.assets` 目录。
- 新增 Vault 内一次性默认目录配置，后续转换不必重复说明路径。
- 用户手册改为 Agent-first 自动转换视角；OSS、飞书、资源卡与尚未开放的 Media Manager 继续排除。
- 用户安装说明收敛为一句话；环境、依赖与样本验证仅保留在 Agent 和开发者文档。
- 公开平台证据边界：macOS 已真实验收，Linux 与 Windows 按实际 CI/冷启动证据分别声明。
- 遇到问题时由 Agent 在当前项目内诊断；Skill Engineering 仅作为可选的系统化改造入口。
- 新增自动分流、回退、本地图片、默认目录和依赖边界回归测试。
- 完成 Skill Engineering 1.1、Alibaba Skill Up 与 Microsoft Waza 三方评测；按 Waza 行为反馈收紧 Windows 承诺，并公开保留 Waza 500-token 静态限制。
- 修复首次 Windows CI 暴露的测试文件名与 UTF-8 读取兼容问题，不改变转换实现。

该版本是核心能力等价改造的 release candidate；不是 Stable，不创建 tag 或 GitHub Release。

## 0.1.0rc4 - 2026-08-03

- 修正 Media Manager 的产品类型：它是尚未开放的独立 Obsidian 插件，不是公开 Skill。
- 从 MD Import 安装与转换主流程中移除上传、资源卡和 Media Manager 安装提示。
- 仅在使用手册末尾保留未来插件预告，不提供安装链接。
- 新增回归测试，阻止再次把未开放插件描述成可安装 Skill。

该版本只修正文档与 Agent 边界，不改变当前转换实现；不是 Stable，不创建 tag 或 GitHub Release。

## 0.1.0rc3 - 2026-08-03

- 安装提示缩短为“帮我安装这个 Skill + GitHub 链接”，不再要求你复制依赖、权限和验证规则。
- 使用手册全部改成“你下一步做什么”的第二人称口吻，删除“用户只提出一次目标”等产品说明视角。
- Word、PDF、MinerU、Media Manager、更新和卸载提示词同步缩短；安全检查继续由 Agent 按 `SKILL.md` 执行。
- 保持转换实现、依赖确认、安全边界、退出码、私有流程与公开仓停止点不变。

该版本是面向使用体验修正的公开 release candidate；不是 Stable，不创建 tag 或 GitHub Release。

## 0.1.0rc2 - 2026-08-03

- 普通用户手册改为 Agent-first：先选择 Obsidian Claudian 或 Codex Vault，再复制一句话完成安装和转换。
- MarkItDown 与 Poppler 改为“只读检查 → 说明官方来源、联网和写入影响 → 用户确认 → Agent 代装 → 复检”的引导流程。
- 所有终端命令移到普通用户手册末尾的高级附录，不再作为主操作路径。
- MinerU 继续保持外部可选工具，只引导 Agent 按官方方案独立安装和调用，不打包、不自动接入 OCR。
- 保持原 PDF/DOCX 转换、退出码、安全停止、冲突保护与私有流程不变。

该版本是 Agent-first 公开 release candidate；不是 Stable，不创建 tag 或 GitHub Release。

## 0.1.0rc1 - 2026-08-01

- 增加公开仓库与标准安装入口 `npx skills add wukongai/md-import-skill`。
- 增加 GitHub Actions 的 Python 3.10/3.12、发行闭包、标准安装副本与真实 DOCX/PDF MUP。
- 增加普通用户手册封面、安装到 Vault 流程图和能力边界图。
- 确认 Apache-2.0 公开许可证，并补充 Issue 与安全问题入口。
- 修复实际转换后 Python 运行缓存导致 clean-room 测试误报的问题，同时继续阻止缓存或凭证文件进入 Git 跟踪发行内容。

该版本是可公开安装的 release candidate；不是 Stable，不创建 tag 或 GitHub Release。

## 0.1.0.dev2 - 2026-08-01

- 增加普通用户安装、依赖准备、Obsidian Vault 输出、更新与卸载手册。
- 增加只读首次环境检查，区分 DOCX、PDF 核心依赖与 MinerU 可选能力。
- 明确安装 MinerU 不会自动开启 OCR，低文本 PDF 继续安全返回 `OCR_NOT_DELIVERED`。
- 增加转换完成后通往 Obsidian Media Manager 的独立、显式下一步指引。

该版本仍是 development candidate，不是 RC、Stable 或 Release。

## 0.1.0.dev1 - 2026-07-31

- 增加本地文本 PDF 与 DOCX 转 Markdown 的最小公开单元。
- 增加 PDF 文本层阈值、扫描件安全停止和稳定退出码。
- 增加显式输出目录、冲突保护、原子写入与路径脱敏 frontmatter。
- 增加 clean-room、单元、集成、文档与发行候选验证。

该版本是 development candidate，不是 RC、Stable 或 Release。
