**简体中文**｜本仓库 [`skill/`](skill/) 即完整技能包。

# Agent 工作框架 · 科研记忆管理（ai-relay-pm-science）

> **最近更新：2026-12-12**（版本 **v4.3.0**）
>
> 通用型科研课题管理技能：**任务卡驱动接手 · 快照式状态 · 分析可重复性 · 分层索引 · 并发控制 · 审计与恢复 · 统计规范**。
> 纯文件 + 纯协议，不依赖任何平台私有接口——换研究员 / 换 AI / 换工作台之后**接得上**，方法**可追溯**，发现**可验证**。
>
> **包结构**：[`SKILL.md`](skill/SKILL.md)（只做路由）· [`MANIFEST.md`](skill/MANIFEST.md)（版本与清单唯一落点）· [`references/`](skill/references/)（协议正文，含 `repro-quality.md` 可重复性判据）· [`scripts/`](skill/scripts/)（可执行门禁 28 个）· `templates/` · `config/` · `adapters/` · `ci/` · `blueprint/`。

**核心哲学：课题可以复杂沉重，AI 接手只读所需——负担不随课题规模增长。**

---

## 语言版本（Language versions）

| 语言 | 技能包 | 说明文档 | 安装 |
|---|---|---|---|
| **简体中文** | [`skill/`](skill/) | 本文件 | 复制 `skill/` 到技能目录 |

---

## 一、特性

| 特性 | 说明 |
|---|---|
| **任务卡驱动接手** | 接手只读对应任务卡（假设 / 判据 / 数据集 / 方法 / 预期 / 实际与偏差），精准到达，不漫读全课题 |
| **覆盖式状态** | 任务卡 / STATE 永远覆盖为最新，不追加、不滚雪球；历史归 reports + INDEX |
| **分析可重复性判据** | `repro-quality.md`：数据源六要素 · 运行清单五件 · 结果留痕三节 · 偏差检查 · 统计规范（效应量+区间、多重比较声明、样本量依据、预注册轻量形态） |
| **三份科研产物** | `DATA.md`（数据源 / 版本 / 校验和 / 清洗）· `RUN.md`（命令 / 种子 / 环境锁 / 输出）· `RESULT.md`（结论 / 统计量 / 判据对照）——放**分析根**，跟代码走 |
| **两个可重复性门禁** | `check_repro.py`（运行清单 / 种子声明与代码一致性 / 环境锁 / 结果留痕）· `data_manifest.py`（校验和复核 + `--update` 回填） |
| **误伤边界明确** | 「一脚本一流程 100~150 行」是分析代码的合理形态，**不按规模三档打回**；工程形状规则归 `code-quality.md`，两本规范分工不重叠 |
| **机检边界诚实** | 门禁只证明「登记齐、可重放的**形**在」，不证明结论正确——这条写进 `repro-quality.md` §7，不靠读者猜 |
| **存量课题轻量接入** | 已开工课题「轻量登记 + 渐进整理」，不做深度历史整理（`LEGACY_ONBOARDING.md`） |
| **稳定标识** | `TASK-ID` / `EVENT-ID` / `DESIGN-ID` 创建后永不变更；文件名可改，引用只用 ID |
| **三种协作模式** | `light` / `standard` / `coordination`——各自的文件集、角色与检查、升级路径；升级即扩集，历史不回写 |
| **权限矩阵与单写者** | 执行 AI / 审计 AI / 管理者 / 恢复 AI 四角色权限清晰；单写者责任 + 冲突文件 `CONFLICT_*.md` |
| **多研究员边界** | 只做**并发控制**（互斥 / 租约 / 索引镜像 / 归档），不做通信协作；方案定稿与分工冲突需上层裁决 |
| **平台无关** | 纯文件 + 纯协议，不依赖任何平台私有接口、技能系统或 API；脚本仅依赖 Python 3 标准库 |

## 二、使用前提

**本地文件系统 + 命令/文件执行能力**（能落盘管理目录、读写任务卡与交接文件）。

平台按能力维度判定，不枚举平台名称——具备上述能力的平台（Harness 类 / IDE Agent / 桌面工作区 Agent 等）自动兼容。无本地文件能力的场景（网页对话 / 移动端 App / 纯对话 / API 裸调）不适用。

## 三、目录结构

```
skill/                              # 技能本体（复制到你的技能目录即可用）
├── SKILL.md                        # 技能入口（定位 / 触发 / 路由 / 五条不变量）
├── MANIFEST.md                     # 版本与全量清单唯一落点
├── BLUEPRINT.md                    # 5 步上手学习路径
├── LEGACY_ONBOARDING.md            # 存量课题接入指南
├── references/                     # 协议正文
│   ├── repro-quality.md            #   ★ 分析可重复性判据（科研核心）
│   ├── code-quality.md             #   交付型模块代码的工程形状判据
│   ├── workflow.md                 #   认领 / 作业 / 提交 / 归档
│   ├── artifacts.md                #   卡 / 记录 / 索引 / 快照的字段与结构
│   ├── concurrency.md              #   谁持有卡 / 并发写规矩
│   ├── design.md / recovery.md / audit.md / collaboration.md / …
│   └── change-control.md           #   改本技能本身的六条门禁
├── scripts/                        # 可执行门禁（Python 3 标准库）
│   ├── check_repro.py              #   ★ 运行清单 / 种子 / 环境锁 / 结果留痕
│   ├── data_manifest.py            #   ★ 数据校验和复核 + --update 回填
│   ├── check_closeout.py           #   提交门禁
│   ├── check_index.py / check_size_budget.py / check_promises.py
│   ├── gen_views.py                #   派生视图一致性 + 发布卫生
│   ├── lease.py / locks.py         #   并发租约
│   └── closeout.py / stamp.py / audit_all.py / …
├── templates/                      # 骨架
│   ├── DATA.template.md            #   ★ 数据源登记
│   ├── RUN.template.md             #   ★ 运行清单
│   ├── RESULT.template.md          #   ★ 结果与判据
│   ├── tasks/TASK_CARD.template.md #   任务卡（含科研六字段）
│   └── MAP / STATE / INDEX / REVIEWS / designs / reports …
├── config/                         # 出厂阈值与 Provider 注册
├── adapters/                       # 按语言落地（c/cpp/go/java/js/py/rust/ts）
├── blueprint/                      # 进阶阅读（非必读）
├── ci/ · examples/ · locales/ · tools/ · archives/
└── README.md                       # 模板说明（给 AI 运行时读）
```

> **仓库根**只放本文件、`LICENSE`、`.gitignore`——包体一律在 `skill/`。这是包内发布卫生检查的硬约束（根目录白名单）。

## 四、安装方式

把 [`skill/`](skill/) 整个目录复制到你的技能目录即可，例如：

| 宿主 | 典型位置 |
|---|---|
| DeepSeek Harness | `<DSH_HOME>/skills/ai-relay-pm-science/` |
| 其他 Harness / IDE Agent | 该平台的 skills 目录 |

安装后目录内容应与本仓库 `skill/` 一致（129 个文件）。

## 五、快速上手

读 [`skill/BLUEPRINT.md`](skill/BLUEPRINT.md)，按 5 步走：

1. 判形态（卡片 / 轻量工作区 / 完整工作区）——**形态定错是唯一需要重建的决定**
2. 选定存储位置，建课题区 + 管理区
3. 最小上手四条命令（`validate_workspace` → 判形态 → `new-card` → `check_closeout`）
4. 跑通一轮：建卡 → 作业 → 写交接记录 → `check_closeout` 通过 → 归档
5. 按需深入（可重复性 / 设计 / 并发 / 恢复）

**门禁由退出码说话**：`0` 通过 · `1` 有问题 · `2` 仅待核 · `3` 脚本自身错。

## 六、与 [ai-relay-pm-zh](https://github.com/weidujianchazhe/ai-relay-pm-zh) 的关系

两者**同源**：指针链、租约、6+1 块、退出码语义、config 取值顺序等机制完全一致，
判定口径以「`ai-relay-pm-zh` v4.2.1 核心」为基线。

**本版相对核心的差异**（`skill/MANIFEST.md` 与 `skill/references/archives/version-history.md` §8.15 有逐条记录）：

- 新增：`references/repro-quality.md` · `scripts/check_repro.py` · `scripts/data_manifest.py` · `templates/{DATA,RUN,RESULT}.template.md`
- 改写：`SKILL.md`（科研定位与路由）· `MANIFEST.md` · 任务卡科研六字段 · `code-quality.md`（分工横幅）· `repro-quality.md` §2/§8（机检覆盖范围如实化）· `locales/` · `blueprint/` 若干 · `tools/` 若干
- 如实降级：R / Julia / Fortran / MATLAB **仅登记 Provider 探针档案（无适配器），尚未接通**

## 七、许可

[MIT](LICENSE) · Copyright (c) 2026 如天之星

> **引用说明**：本仓库尚无 DOI。正式引用请暂按仓库 URL + tag `v4.3.0`；Zenodo 归档与 `CITATION.cff` 待后续版本补。

## 制作者

**如天之星** · [@weidujianchazhe](https://github.com/weidujianchazhe)
