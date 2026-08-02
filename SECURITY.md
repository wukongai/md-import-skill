# Security Policy

## 支持范围

当前仅支持本地文本型 PDF 与 DOCX。扫描件 OCR、网络输入、上传与外部系统集成不在已交付范围。

## 安全承诺

- 子进程始终使用参数列表并关闭 shell；
- 不读取 `.env`、token、cookie、密钥链或用户 provider 配置；
- PDF/DOCX 转换运行时不联网，不上传，不删除或覆盖用户文件；
- 外部依赖安装只在 Agent 说明官方来源、联网与写入影响并获得用户明确确认后执行；
- 输出 frontmatter 不记录绝对源路径；
- 临时文件只在用户指定的输出目录内创建，失败时只清理本次创建的临时文件。

## 报告问题

请通过 [GitHub Security](https://github.com/wukongai/md-import-skill/security) 查看仓库当前提供的安全报告入口。请把复现步骤限制在合成样本，不要附带真实凭证或私有文档。

Skill 运行时不会创建 public remote，也不会执行 push、tag 或 Release。后续 tag、Release 和发布动作仍需项目维护者单独确认。
