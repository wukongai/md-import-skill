# MD Import 可信候选版收口设计

> 文档状态：历史设计记录。这里保留实施时的候选对象术语；当前对外版本名称已经统一为 **v0.1.0 · 公开预览版**。

## 目标

把 MD Import 作为边界透明、可持续改进的公开候选版交给测试用户，同时避免把 macOS 证据外推成全平台承诺。

## 用户承诺

- 安装入口仍是一句话，不要求普通使用者记命令。
- 用户手册在主流程前明确发布状态：macOS 已完成真实转换验收；Linux 有标准安装与普通文件 CI；Windows 可参与测试，但 PDF 自动路由和 MinerU 冷启动尚未真机验收。
- 安装或转换失败时，用户只需把错误交给 Agent。Agent 先在当前项目内诊断，安装依赖或改变系统环境前继续执行原有确认门。
- 无法在当前项目安全解决时，引导用户提交 GitHub Issue。
- 需要系统性修改 Skill 时，可选安装 Skill Engineering；它不是 MD Import 的依赖。

## Agent 契约

- 根据当前操作系统选择解释器和安装方式，不照搬其他系统的命令。
- Windows 使用当前 Python 解释器或 `py` 启动器，不假定存在 `python3`、`source`、Homebrew 或 apt。
- 只引用外部工具当前官方说明；找不到可信 Windows 安装路径时停止并说明，不静默采用未知二进制。
- 修改已安装 Skill 前先保留项目级差异，补回归测试并验证；推荐 Skill Engineering 只作为可选工程化路径。

## 验证设计

- 文档测试固定平台矩阵、候选版措辞、Agent 协作入口和 Skill Engineering 可选关系。
- Windows GitHub Actions 验证 Python 3.12、完整确定性测试、发行闭包、标准项目级安装和真实 DOCX 转换。
- Windows PDF 自动路由与 MinerU 不因基础 CI 通过而升级为“已验证”。
- 同一冻结候选分别接受 Skill Engineering、Alibaba Skill Up 和 Microsoft Waza 评测，报告分别陈述结构、真实 Codex 行为与跨宿主可移植性，禁止合成虚假的总分。

## 发布边界

本次允许更新已有公开仓库与已有布丁文章；不创建新远端、tag 或 GitHub Release。最终状态保持 release candidate。
