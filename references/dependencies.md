# Dependencies

## Agent 安装原则

普通用户不需要手动输入安装命令。Agent 先运行只读环境检查；缺少依赖时，先说明安装对象、用途、官方来源、联网、写入范围和复检方式。只有获得用户明确确认后，才由 Agent 代为安装。

不得静默安装、写入凭证、默认全局安装 Skill，或把外部程序复制进本发行包。安装阶段可能联网；PDF/DOCX 转换运行时仍保持离线。

## Python

需要 Python 3.10 或更高版本。运行时代码只使用 Python 标准库。缺少合适的 Python 时，Agent 应停止并让用户选择官方安装方式，不能自行替换系统 Python。

## MarkItDown

DOCX 与文本 PDF 转换使用外部 `markitdown` 命令。安装和版本要求以 [Microsoft MarkItDown 官方仓库](https://github.com/microsoft/markitdown) 为准。

Agent 应优先建立项目隔离的 Python 虚拟环境，再安装当前交付格式所需的 `markitdown[pdf,docx]`。启动转换时必须让该环境中的 `markitdown` 位于 `PATH`。候选不启用第三方插件或网络 Provider。

缺失时返回 `DEPENDENCY_MISSING`。环境检查本身始终只读；用户确认后才进入独立的依赖安装动作，安装结束后重新运行环境检查。

## Poppler `pdftotext`

PDF 输入还需要外部 `pdftotext`，用于读取前五页文本层。Agent 应识别操作系统，说明将使用的官方或系统包管理器来源，得到用户确认后安装 Poppler，再复检 `pdftotext` 是否进入 `PATH`。

少于 200 个字符时停止，不调用 OCR。DOCX 不需要 Poppler。

## MinerU（可选外部工具）

MinerU 只作为扫描版 PDF 的外部可选路径，不是本候选的依赖或已接入 Provider。安装要求以 [MinerU 官方仓库](https://github.com/opendatalab/MinerU) 为准。

Agent 必须先说明系统兼容性、Python 版本、联网、模型、磁盘、内存与硬件成本；获得用户明确确认后，再按官方方案建立独立环境。安装完成后由 Agent 独立调用 MinerU，并让用户检查生成结果。

安装 MinerU 不会自动切换 MD Import 的 OCR；低文本 PDF 仍返回 `OCR_NOT_DELIVERED`。自动路由是未来功能，不得描述成当前已交付能力。

## 高级命令参考

下面是 Agent 可能采用的命令示例，普通用户不需要手动执行：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "markitdown[pdf,docx]"
```

macOS Poppler：

```bash
brew install poppler
```

Debian/Ubuntu：

```bash
sudo apt install poppler-utils
```

MinerU 的安装命令不得脱离官方当前说明单独承诺；Agent 每次安装前都应核对官方仓库。

## 许可证边界

MarkItDown、Poppler 和用户选择的 MinerU 都是外部程序，本候选不打包、不修改、不再分发。MarkItDown 和 Poppler 的第三方说明记录在根目录 `NOTICE`；MinerU 不是发行依赖。
