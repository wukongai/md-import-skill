# 参与改进

MD Import 当前是 **v0.1.0 · 公开预览版**。欢迎报告安装、自动路由、转换结果和跨平台适配问题。

## 先提交问题

请优先在 [GitHub Issues](https://github.com/wukongai/md-import-skill/issues) 说明：

- 操作系统与 Python 版本；
- 输入类型：DOCX、文本型 PDF 或扫描 PDF；
- 实际使用的引擎：MarkItDown 或 MinerU；
- 完整错误信息、期望结果和可复现步骤；
- 是否可以使用合成样本复现。

问题与测试样本不包含真实私有文档、凭证、Cookie、Token、个人绝对路径或第三方隐私数据。

## 修改范围

- 当前已交付能力只包含本地 PDF、DOCX、自动路由、默认目录、本地图片和通用 frontmatter；
- PPT、Excel、EPub、网页、YouTube、上传与资源卡仍是 planned；
- MarkItDown、Poppler 和 MinerU 是外部依赖，不复制进本仓库；
- 行为变化先增加能够复现问题的回归测试，再修改实现或文档；
- 用户入口保持 Agent-first，命令只放在开发者或高级参考中。

## 完整测试

提交修改前运行：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/verify_release.py --json
git diff --check
```

如果修改 MinerU 路径，还需要在满足硬件和模型条件的隔离环境运行真实扫描 PDF 验证，并如实记录未覆盖的平台。

## 发布边界

Pull Request 只提交本次问题所需的最小改动。仓库自动化不执行 push、tag 或 Release；这些发布动作由维护者单独确认。不要在贡献流程中上传文件、调用 OSS、写资源卡或修改用户 Vault。
