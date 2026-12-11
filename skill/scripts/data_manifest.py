# -*- coding: utf-8 -*-
# NOPMD: 判据全部依赖「表格行存在性 / 路径存在性 / 哈希比对」，必须就地写明各自证明的故障形态；删注释后无法复核判据是否仍成立。
"""data_manifest.py —— 数据清单门禁（DATA.md 校验和复核）

用法：python data_manifest.py <分析根> [--update]
何时跑：分析类任务提交前 / 换数据后（形态矩阵见 scripts/README.md）
依据：references/repro-quality.md §2

判据（都可变红）：
  §1 无 DATA.md → [待核]（无数据分析可忽略；有分析产出即证据不足）
  §2 数据条目列数不足 → [问题]（六要素没登全）
  §3 本地路径不存在 → [问题]（登记了却找不到——数据已丢或路径错）
  §4 校验和与实际文件不符 → [问题]（数据被替换未留痕，可重复性的根因之一）
  §5 条目缺校验和 → [待核]（待补，不算通过）
  --update：重算并回填校验和列（只改 DATA.md 表内该单元格，不动其他列；默认只读）。

退出码：0 全通过 · 1 有[问题] · 2 仅[待核] · 3 脚本自身错误。
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

#  不带 -B 手工运行时也不留字节码（同 check_promises 的 P2 补丁：跑门禁不留 __pycache__）
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import note, ok, problem, read, run, summary, tbd  # noqa: E402

SHA_RE = re.compile(r"\b[0-9a-fA-F]{64}\b")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_rows(txt: str):
    """解析数据清单表 → {行号: cells}；只认以 | 开头且首列是整数的行（数据条目行）。"""
    rows = {}
    for i, line in enumerate(txt.splitlines(), 1):
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells and re.fullmatch(r"\d+", cells[0]):
            rows[i] = cells
    return rows


def main() -> int:
    if len(sys.argv) < 2:
        print("用法：python data_manifest.py <分析根> [--update]")
        return 3
    update = "--update" in sys.argv
    root = Path(sys.argv[1])
    if not root.is_dir():
        problem("分析根不存在：%s" % root)
        return 3
    data_md = root / "DATA.md"
    txt = read(data_md)
    if txt is None:
        tbd("无 DATA.md——无数据分析可忽略；有分析产出即证据不足（判据见 references/repro-quality.md §2）")
        return summary()
    rows = parse_rows(txt)
    if not rows:
        tbd("DATA.md 无数据条目（新课题正常）——有数据后按 templates/DATA.template.md 登记"
            "六要素：来源 / 版本 / 路径 / 校验和 / 清洗步骤 / 许可")
        return summary()
    updates = {}  # 行号 -> 新校验和（--update 时回填）
    for lineno, cells in sorted(rows.items()):
        if len(cells) < 6:
            problem("DATA.md:%d 数据条目列数不足（机检读「本地路径」「sha256」两列，模板共 8 列，实得 %d）——按模板补齐"
                    % (lineno, len(cells)))
            continue
        raw_path, raw_sha = cells[4], cells[5]
        path = Path(raw_path.strip("`*_ \t").strip())
        if not path.is_absolute():
            path = root / path
        if not path.is_file():
            problem("DATA.md:%d 本地路径不存在：%s（登记了却找不到——数据已丢或路径错）" % (lineno, raw_path))
            continue
        actual = sha256_file(path)
        m = SHA_RE.search(raw_sha)
        if not m:
            tbd("DATA.md:%d 缺校验和（待补；可跑 --update 回填）：%s" % (lineno, path.name))
            updates[lineno] = actual
            continue
        if m.group(0).lower() != actual:
            problem("DATA.md:%d 校验和与文件不符：%s（登记 %s…，实测 %s…）——数据被替换未留痕"
                    % (lineno, path.name, m.group(0)[:12], actual[:12]))
            updates[lineno] = actual
            continue
        ok("校验和一致：%s" % path.name)
    if update and updates:
        lines = txt.splitlines()
        for lineno, new_sha in updates.items():
            cells = rows[lineno]
            while len(cells) < 8:
                cells.append("")
            cells[5] = new_sha
            lines[lineno - 1] = "| " + " | ".join(cells) + " |"
        tmp = data_md.with_name(data_md.name + ".tmp")
        tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.replace(tmp, data_md)
        note("--update 已回填 %d 条校验和（只改 sha256 列；回填后重跑本脚本应全绿）" % len(updates))
    elif update:
        note("--update：无需回填（校验和全部一致或无可回填条目）")
    return summary()


if __name__ == "__main__":
    sys.exit(run(main))
