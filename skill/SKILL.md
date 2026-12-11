---
name: ai-relay-pm-science
version: 4.2.1
display_name: Agent 工作框架 · 科研记忆管理
display_name_en: Agent Work Framework · Research Memory
description_zh: |
  **服务的是研究，不是某个 AI。** 换 AI / 换对话 / 换工作台，科研记忆仍完整（假设可追问 / 方法可追溯 / 发现可验证）。
  语言和 AI 无关的科研管理协议：新建或接管课题按指针走；任务卡驱动 · 快照式状态 · 分层索引 · 并发控制 · 审计与恢复。
  多研究员边界：只做并发控制，不做通信协作；方案定稿与分工冲突需上层裁决。分析管线规范语言无关（Python 已接线，其余已登记未接通）。
description_en: |
  **It serves the research, not a particular AI.** Switch AI / conversation / workplace - the research memory stays intact: hypotheses interrogable, methods traceable, findings verifiable.
  A language- and AI-agnostic research management protocol: task-card driven, snapshot state, layered index, concurrency control, audit and recovery.
  Multi-researcher boundary: concurrency control only. Reproducibility rules: `references/repro-quality.md` (Python wired; R / Julia / Fortran / MATLAB probe-registered only, no adapters yet).

description: |
  **核心命题：Agent 工作框架 · 科研记忆管理 —— 服务的是研究，不是某个 AI。**
  换个研究员、换台计算机、换个工具，**研究不会断代**——这就是外部记忆。
  **多研究员边界**：只做**并发控制**（互斥 / 租约 / 索引镜像 / 归档），**不做通信协作**；**方案定稿与分工冲突需上层裁决**。

  **语言和 AI 无关的科研管理协议**：新建或接管课题 **按指针走**（AI 顺着指针进入学习区，建工作区并展开技能），**初次使用者可按引导逐步学习使用**；任务卡驱动接手 · 快照式状态 · 分析可重复性规范 · 提交流程 · 分层索引 · 并发控制 · 审计与恢复 · 设计研究。

  **分析可重复性规范（语言无关）**：不提升写分析代码的技术能力，只规定**跑出来的分析要长什么样、文档该写什么**——数据源 · 管线版本 · 随机播种 · 结果留痕 · 偏差检查。判据与模板见 `references/repro-quality.md`，机检 `scripts/check_repro.py` / `data_manifest.py`。工程形状规范（注释写「为什么」、规模三档、保下限不封上限）见 `references/code-quality.md`。**Python 已接线**；**R / Julia / Fortran / MATLAB 仅登记 Provider 探针档案（无适配器），尚未接通**（工具缺失报 [待核]，不报失败）。

  TRIGGER when: 新课题开工前初始化管理区 / 长期未动的课题需要接手 / 存量课题（已开工无管理结构）需要接入 / 多研究员或多会话协作同一课题 / 需要为课题建立交接与审计机制 / 定义或检查课题的分析可重复性规范 / 或用户显式点名本技能（如 use ai-relay-pm-science）。

  DO NOT TRIGGER when: 单轮问答与代码片段生成 / 与课题研究无关的纯技术问题 / 已有完整课题管理体系且本次只做业务研究。
compatibility: "需要本地文件系统与命令执行能力。纯对话、网页版、移动端、API 裸调等无本地文件能力的环境不适用。脚本仅依赖 Python 3 标准库。"
---

# Agent 工作框架 · 科研记忆管理（技能入口）

> **定位**：通用型课题管理技能，不为特定课题服务。
> **核心命题**：**Agent 工作框架 · 科研记忆管理**——服务的是**研究**，不是某个 AI；换执行者（换 AI / 换对话 / 换工作台），**科研记忆仍然完整**：**假设能追问、方法能追溯、发现能验证**。
>
> **多研究员边界（重要）**：
> - ✅ **本包做了**：多研究员 **同时读写**造成的**工作记录与产出混乱**的**并发控制**（互斥 / 租约 / 索引镜像 / 归档规则）。
> - ❌ **本包不做**：多研究员之间的**通信与协作** —— 那**不属于本包功能**，可另行拉取其它技能；
>   它与本协议**不冲突**，但**协作方仍须遵守本协议流程**（认领 / 记录 / 提交 / 归档）。
> - ⚠ **仍需人工或上层协调的**：**方案定稿的并发冲突**与**工作分工的并发冲突** —— 这两类**不是文件写冲突**，
>   脚本能检测到痕迹（同一设计卡被两处改、两张卡抢同一份分析产出），但**最终裁决在人或上层**。
> **L0 记忆优先（本协议生效时）**：**完整历史只作审计记录，不作工作记忆。**
> 开始任务前**先读** `STATE.md` + `MAP.md`；需要全局判断时跑 `scripts/overview.py`；
> **不凭聊天历史推断研究状态**。读后**写回**：结论 / 证据 / 未完成项 / 下一步指针。
## 启动先看四件事

**准入门槛（只此一条）**：**不先知道就会返工、或会破坏契约。**
不满足这条的，一律按需拉取——**把它们列进来只会让这一屏变成没人读的第二份目录**。

> **管理区**＝你为这个课题建的那套协作文件的落脚处（任务卡 / 索引 / 快照 / 记录 / 设计区）；**它是目录，不是平台**（默认与课题区同级、名 = `<课题名>-管理区`）。

```
① **什么形态** —— 卡片 / 轻量工作区 / 完整工作区？
     判据见 `references/onboarding.md` §1（命中即停，从严到宽）。**形态定错是唯一需要重建的决定。**
② **课题地图在哪** —— `MAP.md`：环境 / 规则 / 协议速记 / 路径注册表。
     **可单独使用**：只存在一个 MAP 也能回答「课题在哪、数据在哪、按什么规则运转」。
③ **分析产出的规矩** —— 速查卡 `references/cheatsheet.md`；**工程形状判据**（可机检）`references/code-quality.md` · **分析可重复性判据**（可机检）`references/repro-quality.md` · **风格**（靠人读）`references/code-style.md`。**非 Python 课题另见 code-quality §0.2 / §0.4。**
     **不先知道，跑出来的分析会被门禁拦下——那是返工，不是审查。**
④ **门禁怎么跑** —— 固定命令见 `references/cheatsheet.md` 末尾；门禁由「跑脚本看退出码」给出，不由「读文档判断」给出。
```

> ★ **第一次用 / 要新建工作区** → 读 **`BLUEPRINT.md`（学习路径）**：AI 顺着这个指针进入学习区，按 5 步建工作区（含「先选存储位置」与最小上手命令）；初始化细节在 `references/onboarding.md` 段 2。**入口只递钥匙，怎么学不在本文件。**

> **根目录入口优先级（两个视角，不要读串）**：
> - **使用者视角**——用本技能管课题：`references/README.md`（这是什么 / 怎么开始）→ 本文件（路由）。
> - **维护者视角**——改本技能本身：`MANIFEST.md`（清单与版本）→ `references/change-control.md`（改造门禁，六条缺一不得动手）。
> 两个视角的交集只有一处：**协议正文都在 `references/`**，入口文件从不承载细则。
> *（唯一例外：`references/README.md` 是**平台展示页**——技能规范不允许根目录放 README，故置于此，不属协议正文。）*

---

## 跑脚本：给执行 AI 的提醒（★ 软层：靠自觉，不靠门禁）

> ★ **本包的门禁是【拉式】的 —— 跑才查，不跑不查。** 所以下面三条**必须自己守住**（没有人替你拦）：
>
> ① **该跑时必须跑**：提交前 `check_closeout`；声明「定期排查：开」时按周期跑 `audit_all`。
> ② **跑完自己核对**：看**三态输出**与**退出码**（`0` 通过 / `1` 有问题 / `2` 仅待核 / `3` 脚本自身错）——**不看输出 = 没跑**。
> ③ **跑对脚本**：哪个形态跑哪几个，见 `scripts/README.md` 的**形态矩阵** —— **跑错 = 没跑**。
>
> ★ **利害（务必知道）**：**跳过不会被当场拦住，但问题会留到下一次接手**——
> 门禁能证明「跑过且通过」，**不能证明「你跑过」**；漏跑的代价通常在科研产出或换人接手时才暴露。
>
> ★ **指针**：`scripts/README.md`（完整清单 + 何时跑）· `references/onboarding.md` §4.0（形态矩阵与「为什么」）。


## 核心不变量（invariants — 改任何东西都不得破坏）

> 完整清单与理由见 `references/change-control.md`「不变量」节；此处只列**接手者必须知道**的五条。
> **本节用到少量简称**：`[接力]` 行 · 热区 / 冷区 · write-back——定义见 `references/glossary.md`（按需跳，不阻塞阅读）。

1. **记录指针链**：任务卡「上次交接」→ 记录「下一步」→ 索引 [接力] 行——上手成本恒定的承重墙。
2. **分层索引**：索引**热区**只保留最近若干行，**冷区**（归档文件）保有全量；行**移入不删除**。
3. **每篇记录最多被读一次**：读过即把增量**写回**任务卡（write-back）。
4. **档案只进不出**：`reports/` 与 `archives/` 下文件禁删禁移（唯一例外＝归档流程，且移后必须同步索引行指向）。
5. **数据诚实边界**：恢复不出的内容标「数据待补」，**禁止伪造**。

---

## 接手只做三件事

```
① 读任务卡     tasks/<卡>.md     —— 定位课题，不漫读全课题
② 沿指针读记录     卡上「上次交接」→ reports/<一篇>
③ 需要全局判断时     STATE.md（当前快照） / MAP.md（环境与结构）
```

**除此之外的一切文件都是按需拉取**，不进接手路径；读完仍不够，再查本文件末尾的「用途路由」。

> **口径修正：「一份卡 + 一篇记录」说的是"读哪些"，不是"读多少"。**
> 成本要用**字符**量，不能用文件数量——实测某真实课题：卡中位 5,445、记录中位 3,505 字符，
> 即"两份文件"≈ 8,900 字符，而**单张卡最大 22,002 字符**。**文件数恒定 ≠ 成本恒定。**
> 量尺由 `scripts/overview.py` 给（「接手包」一行）：卡 + 指针记录字符数 vs `{{config:capacity.onboarding_max_chars}}`，
> 单卡上限 `{{config:capacity.card_max_chars}}`。**读进来的东西会留在上下文里**——
> 成本不是"读了几份"，是"带了多少字符走完整场对话"。
---

## 使用前提与边界

> 本节完整论证已下沉至 `references/README.md`「入口下沉：使用前提与边界」。

## 可独立使用的四个子能力

**这张表回答"我只要其中一件，行不行"**：行，每个都能单独用；最小集见 `MANIFEST.md`「子能力与最小集」。

| 子能力 | 一句话 | 单独使用时的入口 |
|---|---|---|
| **课题地图 MAP** | 课题在哪 / 数据在哪 / 按什么规则运转 | 一个 `MAP.md`（`templates/MAP.template.md`） |
| **任务卡** | 一件事一张卡，换人或换窗口时只读卡就能接上 | 单文件卡 `templates/CARD.md`；要索引与门禁时用 `templates/tasks/TASK_CARD.template.md` |
| **设计卡** | 先定方案：一屏**蓝图**给人看方向，**详述**留理由；未定稿不生成任务卡 | `references/design.md`（详述 + 蓝图两件套） |

| **分析可重复性规范** | 判据（可机检）+ 三份产物模板（DATA / RUN / RESULT） | `references/repro-quality.md` · `scripts/check_repro.py` · `scripts/data_manifest.py` |

> **启用设计卡门禁时**：未定稿不生成任务卡；该门禁默认关（`config/defaults.yml` 的 `design_cards_enabled`）。

> **不够再升**：从单件起步、按需扩集成完整工作区，**历史不回写**。
> **合起来用不用翻译**：四者共享同一套术语、字段名与取值口径——这是**有意的耦合**，拆开就破坏功能。

---

## Skill directory

按需加载，**不要一次全读**。

**按用途找**（文件名不一定记得住，用途记得住）：

| 你需要 | 读 |
|---|---|
| 判形态 / 首次接入 | `references/onboarding.md` · `references/cheatsheet.md` |
| 认领 / 作业 / 提交 / 归档 | `references/workflow.md` |
| 卡 / 记录 / 索引 / 快照的字段与结构 | `references/artifacts.md`（冻结区在此） |
| 谁持有卡 / 并发写规矩 | `references/concurrency.md`（实现内部见 `concurrency-internals.md`） |
| **出事了要恢复** | `references/recovery.md` |
| **审计与锚点** | `references/audit.md` |
| 分析相关的判据 / 呈现 | `references/code-quality.md` · `references/code-style.md` |
| **分析可重复性判据 / 统计规范** | `references/repro-quality.md`（配套模板与机检见其 §9） |
| 设计两件套 | `references/design.md` |
| 多个研究员分工 / 角色 | `references/collaboration.md` |
| **改本技能本身** | `references/change-control.md`（改造门禁，缺一不得动手） |
| **设计资产 / 研究验证材料** | 设计区自己的路由表（**工作区实例化后为 `designs/README.md`；包内模板 `templates/designs/README.template.md`**）：地图 + 该读哪个文件；管理区只到它，不逐项登记设计区文件 |
| **分析质量与多语言**（六份，按需取）| `references/language-adapters.md` · `references/version-boundaries.md` · `references/language-quality-adaptation-plan.md` · `references/multi-language-quality-gate-data-schema.md` · `references/quality-baseline-design.md` · `references/empirical-evidence/` |
| **证据与内部实现**（维护者向）| `references/self-gate-debt.md` · `references/provider-gates.md` · `references/concurrency-internals.md` |
| 想知道「为什么有这条规则」 | `references/history-policy.md`（**协议：历史不得耦合**）；实际历史在 `references/archives/`（非正文，接手不必读）|
| 术语 / 历史叫法 | `references/glossary.md` |
| 无自动加载能力的 Agent | `references/agent-compatibility.md` |
| 存量课题接入 | `LEGACY_ONBOARDING.md` |
| 骨架与出厂值 | `templates/` · `config/defaults.yml` |
| 按语言落地 | `adapters/`（**不属正文**） |
| 全量文件清单与版本 | `MANIFEST.md` |
| **想先学怎么用** / 设计蓝图 | **`BLUEPRINT.md`（5 步上手）**；想深入某域 → `blueprint/` |

---
