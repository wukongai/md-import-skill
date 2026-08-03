# Dependencies

## Agent 安装原则

你不需要手动输入依赖命令。Agent 先运行只读环境检查；缺少依赖时，先说明安装对象、用途、官方来源、联网、模型、磁盘、硬件、写入范围和复检方式。只有获得用户明确确认后，才由 Agent 代为安装。

不得静默安装、写入凭证、修改代理、绑定私人模型源、默认全局安装 Skill，或把外部程序复制进本发行包。

## Python

需要 Python 3.10 或更高版本。运行时代码只使用 Python 标准库。缺少合适版本时应停止，让用户选择 Python 官方安装方式。

Agent 必须使用当前系统实际可用的解释器：macOS/Linux 常见为 `python3`，Windows 常见为 `py` 或 `python`。不要要求普通用户激活虚拟环境；Agent 可以直接调用隔离环境中的解释器。

## Microsoft MarkItDown

DOCX 与文本型 PDF 使用外部 `markitdown` 命令。安装和版本要求以 [Microsoft MarkItDown 官方仓库](https://github.com/microsoft/markitdown) 为准。

官方提供 `markitdown[pdf,docx]` 等可选依赖组合。Agent 应优先使用项目隔离环境，安装后复检 `markitdown` 是否进入当前执行环境的 `PATH`。

## Poppler `pdftotext`

PDF 的 `auto` 模式使用 `pdftotext` 读取前五页文字层：

- 少于 200 个字符：自动路由到 MinerU；
- 不少于 200 个字符：优先路由到 MarkItDown。

强制 `--engine markitdown` 或 `--engine mineru` 时不需要这次探测。DOCX 也不需要 Poppler。

## MinerU

扫描件、复杂版面和 MarkItDown 异常回退使用 MinerU 外部依赖。安装、系统要求和命令参数以 [MinerU 官方仓库](https://github.com/opendatalab/MinerU) 为准。

当前官方本地 CLI 入口为：

```bash
mineru -p "<input.pdf>" -o "<output-directory>" -b pipeline
```

MD Import 默认使用 MinerU 官方支持的 `pipeline` 后端，这与原版的稳定转换路径一致，也避免 MinerU 3.x 默认新后端在未说明时下载另一套大型模型。Agent 必须在安装或切换后端前说明：

- 支持的操作系统和 Python 版本；
- 联网与模型下载；
- 内存、磁盘和 GPU / Apple Silicon 要求；
- 首次启动耗时；
- 安装的隔离环境和回滚方法。

MinerU 是 MD Import 自动路由中已接入的外部依赖，但本仓库不打包、不修改、不再分发 MinerU，也不固定私人代理或模型镜像。`pipeline` 模型未缓存时仍可能下载；应按 MinerU 官方模型源说明和当前网络环境处理。

## 自动路由依赖矩阵

| 输入 / 模式 | MarkItDown | pdftotext | MinerU |
|---|---:|---:|---:|
| DOCX | 必需 | 不需要 | 不需要 |
| PDF `auto` | 必需 | 必需 | 必需 |
| PDF `markitdown` | 必需 | 不需要 | 结果异常回退时需要 |
| PDF `mineru` | 不需要 | 不需要 | 必需 |

## 高级命令参考

下面是 Agent 可能采用的示例，执行前仍需确认影响：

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

Windows：

- 不照搬 `brew`、`apt`、`source .venv/bin/activate` 或其他 POSIX 命令；
- 先核对用户接受的可信 Poppler 分发来源，再确保 `pdftotext.exe` 位于当前 Agent 的 `PATH`；
- MarkItDown 使用当前 Python 环境安装，MinerU 仅使用其官方当前支持的 Windows 与 Python 版本；
- 安装后重新运行环境检查，再用非敏感 DOCX、文本 PDF 和扫描 PDF 分别验证。

## 当前平台证据

| 系统 | 已验证 | 尚未验证 |
|---|---|---|
| macOS | Word、普通 PDF、真实扫描 PDF、MinerU `pipeline` | 全新用户冷启动安装 |
| Linux | CI 标准安装、Word、普通 PDF | 真实 MinerU 冷启动 |
| Windows | 基础 CI、标准安装、真实 DOCX | Poppler 冷启动、PDF 自动路由、真实 MinerU |

MinerU 的安装命令必须在操作时重新核对官方当前说明，不把旧命令当成永久契约。

## 许可证边界

MarkItDown、Poppler 和 MinerU 都是外部程序。MD Import 只通过命令行调用它们，不把其代码或模型纳入本发行包。第三方说明见根目录 `NOTICE`。
