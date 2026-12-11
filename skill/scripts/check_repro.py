# -*- coding: utf-8 -*-
# NOPMD: 判据全部依赖「字段存在性 / 声明与代码一致性 / 节在位」，必须就地写明各自证明的故障形态；删注释后无法复核判据是否仍成立。
"""check_repro.py —— 分析可重复性门禁

用法：python check_repro.py <分析根>
何时跑：分析类任务提交前（失败即阻塞提交）
依据：references/repro-quality.md §2–§6

判据（都可变红）：
  §1 无 RUN.md → [待核]（无运行清单 = 不可重放）
  §2 RUN.md 必填五件缺失（入口命令 / 随机种子 / 环境锁 / 数据 / 输出路径）→ [问题]
  §3 随机种子未登记 → [问题]；声明「无随机性」但代码使用随机模块 → [问题]
  §4 环境锁：声明「未锁定」→ [待核]；锁文件不存在 → [问题]
  §5 数据字段引用 DATA.md 但文件不存在 → [问题]
  §6 已有输出但无 RESULT.md → [问题]；RESULT.md 缺「结论 / 统计量 / 判据对照」节（按标题行判定，
      否定式标题如「待补 / TODO」不算在位）→ [问题]

退出码：0 全通过 · 1 有[问题] · 2 仅[待核] · 3 脚本自身错误。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import note, ok, problem, read, run, strip_code, summary, tbd  # noqa: E402

REQUIRED = ["入口命令", "随机种子", "环境锁", "数据", "输出路径"]
RESULT_SECTIONS = ["结论", "统计量", "判据对照"]
#: 节标题行的识别（P1 补丁：子串判定会把「散文里出现过三个词」当成「三节在位」）
HEADING_RE = re.compile(r"^#{2,6}\s*(.+?)\s*$", re.M)
#: 否定式标题不算在位：`## 结论（待补）` / `## 统计量 TODO` 是「抄了模板还没填」的形态（P1 窄口补丁）
DONE_NEG = re.compile(r"待补|待填|未做|未完成|TODO|TBD")
#: 代码侧随机性的识别形态（静态子串；宁多勿漏——漏报会放过「声明无随机性却在掷骰子」）
RAND_PAT = re.compile(r"np\.random|numpy\.random|default_rng|\brandom\.|torch\.manual_seed|set\.seed|runif|rnorm")

FIELD_RE = re.compile(r"^[-*]\s*\*\*([^*]+)\*\*[：:]\s*(.*)$")


def parse_fields(txt: str):
    """解析「- **字段**：值」形态的清单 → {字段: 值}（RUN.md 的必填字段用此形态）。"""
    fields = {}
    for line in txt.splitlines():
        m = FIELD_RE.match(line.strip())
        if m:
            fields.setdefault(m.group(1).strip(), m.group(2).strip())
    return fields


def _code_uses_random(root: Path) -> bool:
    for p in sorted(root.rglob("*")):
        if p.suffix not in (".py", ".r", ".jl", ".ipynb") or not p.is_file():
            continue
        if RAND_PAT.search(read(p) or ""):
            return True
    return False


def main() -> int:
    if len(sys.argv) < 2:
        print("用法：python check_repro.py <分析根>")
        return 3
    root = Path(sys.argv[1])
    if not root.is_dir():
        problem("分析根不存在：%s" % root)
        return 3

    print("== 1. RUN.md 存在 ==")
    run_md = root / "RUN.md"
    run_txt = read(run_md)
    if run_txt is None:
        tbd("无 RUN.md——无运行清单 = 不可重放（判据见 references/repro-quality.md §3；"
            "无分析产出可忽略，有即证据不足）")
        return summary()
    fields = parse_fields(run_txt)

    print("== 2. 必填五件（入口命令 / 随机种子 / 环境锁 / 数据 / 输出路径） ==")
    lack = [k for k in REQUIRED if not fields.get(k) or fields.get(k, "").strip() in ("—", "[待填]", "")]
    if lack:
        problem("RUN.md 缺必填字段：%s——缺一件，接手者就重跑不了" % "、".join(lack))
    else:
        ok("RUN.md 必填五件齐全")

    print("== 3. 随机种子（显式或声明无随机性；声明与代码不得矛盾） ==")
    seed = fields.get("随机种子", "").strip()
    if not seed or seed in ("—", "[待填]"):
        problem("随机种子未登记——留空的种子等于没种子（随机结果不可复现）")
    elif "无随机性" in seed:
        if _code_uses_random(root):
            problem("RUN.md 声明「无随机性」，但分析代码使用了随机模块——声明与代码矛盾，属假账")
        else:
            ok("随机种子：声明无随机性，且代码扫描未发现随机模块")
    elif re.fullmatch(r"-?\d+", seed):
        ok("随机种子已登记（整数：%s）" % seed)
    else:
        tbd("随机种子写法不可判定（%r）——应为整数或「无随机性（依据：…）」" % seed[:40])

    print("== 4. 环境锁（锁文件存在；「未锁定」只算待核） ==")
    env = fields.get("环境锁", "").strip()
    if "未锁定" in env:
        tbd("环境未锁定——依赖版本无锁，可重放性证据不足（不算通过）")
    elif env:
        token = env.strip("`*_ \t").split()[0] if env.strip("`*_ \t").split() else ""
        lock = Path(token)
        if not lock.is_absolute():
            lock = root / lock
        if lock.is_file():
            ok("环境锁文件存在：%s" % token)
        else:
            problem("环境锁文件不存在：%s（登记了却找不到）" % token)

    print("== 5. 数据登记（引用 DATA.md 则必须存在） ==")
    data = fields.get("数据", "").strip()
    if not data or data in ("—", "[待填]"):
        problem("数据字段未登记（填 DATA.md 条目编号，或「无外部数据」）")
    elif "无外部数据" in data:
        note("声明无外部数据——若实际用了数据集，此处即漏登")
    elif "DATA" in data:
        if (root / "DATA.md").is_file():
            ok("数据字段引用 DATA.md，文件存在")
        else:
            problem("数据字段引用 DATA.md，但分析根无 DATA.md——数据源未登记")
    else:
        tbd("数据字段写法不可判定（%r）——按模板填 DATA.md 条目编号" % data[:40])

    print("== 6. 结果留痕（有输出必须有 RESULT.md；三节在位） ==")
    out = fields.get("输出路径", "").strip().strip("`*_ \t").split()[0] if fields.get("输出路径", "").strip() else ""
    out_path = Path(out) if out else None
    if out_path is not None and not out_path.is_absolute():
        out_path = root / out_path
    result_md = root / "RESULT.md"
    if out_path is not None and out_path.exists() and not result_md.is_file():
        problem("输出已产出（%s）但无 RESULT.md——结果没留痕 = 没做完" % out)
    elif not result_md.is_file():
        tbd("无 RESULT.md——输出尚未产出，无法核对结果留痕（出结果后必须补）")
    else:
        #  判「节在位」必须按**标题行**判，不能按子串判（2026-10 外部评审 P1 实测）：
        #  三个关键词以散文形式出现在正文里也曾判通过——那正是「把失败伪装成成功」。
        #  标题级判定 + 剥掉围栏代码块（文档里的示例不是数据，复用 _common.strip_code）。
        rtxt = strip_code(read(result_md) or "")
        heads = [m.group(1) for m in HEADING_RE.finditer(rtxt)]
        lack_sec = [s for s in RESULT_SECTIONS
                    if not any(s in h and not DONE_NEG.search(h) for h in heads)]
        if lack_sec:
            problem("RESULT.md 缺节：%s——结论 / 统计量 / 判据对照三节缺一不可（按标题行判定）" % "、".join(lack_sec))
        else:
            ok("RESULT.md 三节齐全（结论 / 统计量 / 判据对照）")

    return summary()


if __name__ == "__main__":
    sys.exit(run(main))
