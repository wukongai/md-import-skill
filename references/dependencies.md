# Dependencies

## Python

需要 Python 3.10 或更高版本。运行时代码只使用 Python 标准库。

首次使用按根目录 `USER_GUIDE.md` 运行无副作用检查。检查只读取版本和命令位置，不安装软件、不联网、不修改 shell 配置。

## MarkItDown

DOCX 与文本 PDF 转换使用用户单独安装的 `markitdown` 命令。候选不启用 Document Intelligence、第三方插件或网络 provider。

虚拟环境、macOS/Linux 命令和 Windows 激活方式统一见 `USER_GUIDE.md`。启动 Agent 或执行转换时，必须保证 `markitdown` 位于当前 `PATH`。

缺失时转换返回 `DEPENDENCY_MISSING`。环境检查和 MD Import 都不会自动执行安装。

## Poppler pdftotext

PDF 输入还需要用户单独安装的 `pdftotext`。它只用于读取前五页文本层：

```bash
pdftotext -l 5 SOURCE -
```

各平台安装命令统一见 `USER_GUIDE.md`。

少于 200 个字符时停止，不调用 OCR。

## MinerU（可选）

MinerU 只作为扫描版 PDF 的外部可选路径，不是本候选的依赖或已接入 provider。安装 MinerU 不会自动开启 MD Import 的 OCR；低文本 PDF 仍返回 `OCR_NOT_DELIVERED`。

MinerU 本地部署可能下载模型并占用较多内存和磁盘。决定安装前先阅读 [MinerU 官方要求](https://github.com/opendatalab/MinerU)、许可证和数据边界。官方安装入口使用 `uv pip install -U "mineru[all]"`；隔离环境、CPU 示例和停止点见根目录 `USER_GUIDE.md`。

## 许可证边界

MarkItDown、Poppler 和用户自行选择的 MinerU 都是外部程序，本候选不打包、不修改、不再分发。MarkItDown 和 Poppler 的第三方说明记录在根目录 `NOTICE`；MinerU 不是发行依赖。
