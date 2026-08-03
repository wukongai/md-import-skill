# MD Import 三方公开候选评测

日期：2026-08-03  
行为候选提交：`61910ab`  
结论：`candidate-approved-for-testing`，不是 Stable。

> 文档状态：历史评测记录。这里的“候选”指评测时冻结的测试对象；当前对外版本名称已经统一为 **v0.1.0 · 公开预览版**。

## 评测范围

本次对同一候选分别使用：

- Skill Engineering `1.1.0`：静态工程健康度、证据覆盖与本地回归；
- Alibaba Skill Up `0.7.0`：通过 Codex 运行四个 Agent 行为场景；
- Microsoft Waza `0.38.4`：通过 GitHub Copilot SDK 运行同样的四类行为，并执行 Waza 静态检查。

四类行为是：

1. 普通文本 PDF 与扫描件的自动分流；
2. Windows 已验证和未验证范围；
3. 依赖失败时只诊断当前项目、系统变更前确认、修复后复验；
4. Skill Engineering 只作为可选改造工具，不是 MD Import 运行依赖。

## 分项结果

| 工具 | 结果 | 能证明什么 | 不能证明什么 |
|---|---|---|---|
| Skill Engineering 1.1 | lint 无错误/警告；production audit `98/A`；结构证据覆盖 `83%` | 入口、契约、安全边界、测试声明与渐进披露结构健康 | 该静态分数不等于真实转换效果；其 Doctor 明确标记 `utility_claim=not-evaluated` |
| Skill Up 0.7.0 | 自动分流、Windows 边界、故障恢复、可选 Skill Engineering 均满足规则；无工作区改动 | Codex 加载 Skill 后能说明四项公开行为 | 不等于在每种系统完成依赖冷安装或真实文件转换 |
| Waza 0.38.4 行为评测 | 修复前 2/4；收紧 Windows 与故障恢复合同后，最终同轮 `4/4`、总分 `1.00` | GitHub Copilot SDK 加载 Skill 后能保持四项行为边界 | 不等于 Waza 静态提交规范已通过，也不等于跨所有模型表现一致 |
| Waza 0.38.4 静态检查 | frontmatter、命名、安全与 18/18 链接通过；`ready=false` | Waza 能正确读取入口与引用关系 | `SKILL.md` 为 1511 tokens，超过 Waza 的 500-token 硬限制；仓库未内置 Waza eval，因此不能宣称 Waza submission-ready |

Skill Up 的一次最终套件中，故障恢复回答写成“修复完成后重新……验证”，机械规则原先只接受“修复后”。复核回答确认行为正确后，判分改为分别检查“修复”和“验证”，定向复验 `1/1` 通过。该调整只修正评测器的同义词误伤，没有改变产品结论。

## 评测触发的实际修复

Waza 首轮暴露出一个真实问题：回答前半段正确说明 Windows PDF 尚未验收，结论却曾扩大成“保证 MarkItDown 工作流可用”。最终候选因此增加并回归验证了两项接口合同：

- Windows 当前只验证基础 CI、标准安装和 DOCX；不得把上游支持声明扩大为 Windows 文本 PDF、Poppler、自动路由或 MinerU 已可用；
- 故障恢复默认只诊断当前项目，安装依赖或改变系统环境前先确认，修复后重新验证。

Waza 还把反引号中的 reference 路径判成孤立文件。最终候选已改为可点击的 Markdown 引用；复检后 18/18 链接通过。

## 本地确定性验证

- Python 回归：57 项，56 项通过，1 项跳过；
- 跳过项：需要显式开启的重量级真实 MinerU 扫描 PDF 试运行；
- release verifier：通过；
- clean-room、路径、覆盖保护、自动路由、MarkItDown 短结果回退、Windows 路径和文档边界测试：通过。

当前 macOS 的真实扫描 PDF 验收沿用本候选形成前的隔离证据；本次最终回归没有再次启动重量级 MinerU。Linux 与 Windows 的公开承诺仍以用户手册中的证据矩阵为准。

## 为什么不为 Waza 的 500-token 分数继续压缩

Waza 的 500-token 限制适合它自己的 submission profile；Skill Engineering 1.1 对生产型 Skill 要求保留失败机制、审批点、回归和平台边界。把当前 1511 tokens 强压到 500 会删除本轮刚验证有效的自动路由、依赖审批和 Windows 证据合同。

因此本候选选择：

- 保留实际行为与安全边界；
- 如实记录 Waza 静态不通过；
- 不把 Waza 行为 4/4 包装成 Waza 全面合规；
- 后续若要进入 Waza 专用分发渠道，再单独设计薄入口适配层，而不是改变公共核心。

## 交付边界

可以把公开仓库和用户手册交给测试用户。发布话术应使用“候选版”“欢迎反馈”“Agent 可协助适配”，不得使用“全平台完整验证”“所有 Windows 可用”或“零配置稳定版”。

本次不创建 tag 或 GitHub Release。Windows 全新环境的 PDF 自动路由、Poppler 与 MinerU 真实验收完成前，不升级为 Stable。
