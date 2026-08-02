# Security Policy

## 支持范围

当前支持本地 PDF 与 DOCX。PDF 会自动选择 MarkItDown 或 MinerU；网络输入、上传与外部系统集成不在已交付范围。

## 安全承诺

- 子进程始终使用参数列表并关闭 shell；
- 不读取 `.env`、token、cookie、密钥链或用户 provider 配置；
- MD Import 自身不上传；MarkItDown 路径保持本地运行，MinerU 可能按其官方行为启动本地服务或获取尚未缓存的模型；
- 不删除或覆盖用户文件，目标 Markdown 或资源目录存在时安全失败；
- 外部依赖安装只在 Agent 说明官方来源、联网与写入影响并获得用户明确确认后执行；
- 输出 frontmatter 不记录绝对源路径；
- 默认目录只保存为 Vault 相对路径，不写入作者私人绝对路径；
- 临时文件只在默认或本次指定的输出目录内创建，失败时只清理本次创建的临时文件。

## 报告问题

请通过 [GitHub Security](https://github.com/wukongai/md-import-skill/security) 查看仓库当前提供的安全报告入口。请把复现步骤限制在合成样本，不要附带真实凭证或私有文档。

Skill 运行时不会创建 public remote，也不会执行 push、tag 或 Release。后续 tag、Release 和发布动作仍需项目维护者单独确认。
