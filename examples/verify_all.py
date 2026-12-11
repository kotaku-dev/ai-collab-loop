#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_all.py —— 把一张判据表跑成回执（最小可用版）

为什么要有它：判据写在文档里会腐烂——半年后没人知道它还在不在生效。
把它写成「一张表 + 一条命令」，每次收工跑一遍，才知道自己到底核过什么。

三种结果，缺一不可：
  PASS    命令跑通且满足判据
  FAIL    命令跑通但不满足判据（或命令本身失败）
  SKIP    表里有这一行，但没配命令 —— **未覆盖是诚实的空白，不要粉饰成 PASS**

用法：
    python verify_all.py                  # 跑同目录的 verifiers.tsv
    python verify_all.py 表.tsv            # 跑指定的表
    python verify_all.py --self-test      # 证明判据真的会红（不碰你的文件）

表格式：制表符分隔，第一行表头
    场景词 | 验证器（怎么判过） | 自动判命令 | 判过 | 不通过怎么办
「判过」列只认两种写法，可用 && 连起来：
    rc:0            退出码为 0（也可以写 rc:0,3 表示都算过）
    re:PASS         输出里含这段正则

⚠ 一条命令「能报错」不等于「这条判据有效」。
   有效的判据是：**把你声称检查的那件事改坏，它确实会红**。用 --self-test 看一遍就知道区别。
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HEADER = ["场景词", "验证器（怎么判过）", "自动判命令", "判过", "不通过怎么办"]


def load(path):
    lines = [ln for ln in Path(path).read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    rows = []
    for ln in lines[1:]:
        cells = (ln.split("\t") + [""] * len(HEADER))[: len(HEADER)]
        rows.append(dict(zip(HEADER, cells)))
    return rows


def judge(cond, rc, out):
    """判过条件：rc:0 / rc:0,3 / re:xxx，&& 连接。"""
    for token in [t.strip() for t in (cond or "rc:0").split("&&") if t.strip()]:
        if token.lower().startswith("re:"):
            if not re.search(token[3:].strip(), out, re.S):
                return False, "输出里没有 %s" % token[3:][:30]
        elif token.lower().startswith("rc:"):
            ok = {int(x) for x in token[3:].replace(" ", "").split(",") if x}
            if rc not in ok:
                return False, "退出码 %s 不在 %s" % (rc, sorted(ok))
        else:
            return False, "看不懂的条件：%s" % token[:20]
    return True, ""


# ── 两个自带的最小检查，供样例表调用 ───────────────────────────────
def check_md_nonempty():
    files = sorted(Path(".").glob("*.md"))
    if not files:
        print("[FAIL] 当前目录没有 .md")
        return 1
    bad = [p.name for p in files if not p.read_text(encoding="utf-8").strip()]
    for n in bad:
        print("[FAIL] 空文件：%s" % n)
    print("扫了 %d 个 .md，%d 个空" % (len(files), len(bad)))
    return 1 if bad else 0


def check_no_todo():
    hits = []
    for p in sorted(Path(".").glob("*.md")):
        for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if "TODO" in ln:
                hits.append("%s:%d" % (p.name, i))
    for h in hits:
        print("[FAIL] 残留 TODO：%s" % h)
    print("命中 %d 处" % len(hits))
    return 1 if hits else 0


CHECKS = {"md-nonempty": check_md_nonempty, "no-todo": check_no_todo}


def self_test():
    """证明「改坏输入 → 判据变红」。跑在临时目录，不碰你的文件。"""
    print("=== self-test：判据会不会红 ===")
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "ok.md").write_text("# 有内容\n", encoding="utf-8")
        cwd = Path.cwd()
        try:
            import os
            os.chdir(root)
            print("\n[1] 正常输入，期望 PASS")
            r1 = check_md_nonempty()
            (root / "bad.md").write_text("   \n", encoding="utf-8")
            print("\n[2] 塞一个空文件，期望 FAIL")
            r2 = check_md_nonempty()
            (root / "bad.md").unlink()
            (root / "todo.md").write_text("- TODO 记得改\n", encoding="utf-8")
            print("\n[3] 塞一个 TODO，期望 no-todo 报红")
            r3 = check_no_todo()
        finally:
            os.chdir(cwd)
    ok = (r1 == 0 and r2 == 1 and r3 == 1)
    print("\n结论：", "判据确实会红，可信" if ok else "判据不会红——它现在只是装饰")
    return 0 if ok else 1


def main():
    if "--check" in sys.argv:
        name = sys.argv[sys.argv.index("--check") + 1]
        return CHECKS[name]()
    if "--self-test" in sys.argv:
        return self_test()

    table = next((a for a in sys.argv[1:] if not a.startswith("-")), "verifiers.tsv")
    if not Path(table).exists():
        print("找不到判据表：%s" % table)
        return 2

    rows = load(table)
    passed = failed = skipped = 0
    for r in rows:
        cmd = (r.get("自动判命令") or "").strip()
        scene = r.get("场景词", "").strip()
        if not cmd:
            skipped += 1
            print("[SKIP] %-22s 未覆盖：%s" % (scene, r.get("验证器（怎么判过）", "")[:40]))
            continue
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
        out = (p.stdout or "") + (p.stderr or "")
        ok, why = judge(r.get("判过"), p.returncode, out)
        if ok:
            passed += 1
            print("[PASS] %-22s %s" % (scene, r.get("验证器（怎么判过）", "")[:40]))
        else:
            failed += 1
            print("[FAIL] %-22s %s" % (scene, why))
            print("       → %s" % r.get("不通过怎么办", "（表里没写怎么办）"))

    print("-" * 56)
    print("%d 条：PASS %d / FAIL %d / SKIP %d" % (len(rows), passed, failed, skipped))
    if skipped:
        print("SKIP 不是通过。它意思是「这条我还没核」。")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
