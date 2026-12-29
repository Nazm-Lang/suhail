#!/usr/bin/env python3
"""Run every Nazm program on the site's own pages, with the installed `nazm` and with the browser
module, and compare what each prints with the ```output block that follows it.

  ```nazm         must run; its output is exactly the next ```output block
  ```nazm,fails   must be refused or stop; the page shows the exact message
  ```input        between the two: the program's standard input

usage: check.py [--bless] [--no-wasm]     (--bless writes the messages of `fails` programs)
"""
import concurrent.futures as cf
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
WASM = pathlib.Path(os.environ.get("PLAY_WASM", HERE / "bin/nazm-play.wasm"))
BLOCK = re.compile(r"```nazm(,fails)?\n(.*?)```\n(?:\n```input\n(.*?)```\n)?(?:\n```output\n(.*?)```\n)?", re.S)


def message(text):
    """The error and its text: a compiled program and the interpreter lay out a stop differently."""
    m = re.search(r"error\[N\d+\]: .*?(?= at main\.nz:|\n)", text)
    return m and m[0]


def run(cmd, cwd, stdin):
    try:
        p = subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True, timeout=30)
        return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return "timeout", ""


def check(job):
    where, fails, code, stdin, want = job
    out = []
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d, "main.nz").write_text(code)
        engines = {"nazm": ["nazm", "run", "main.nz"]}
        if "--no-wasm" not in sys.argv:
            engines["browser"] = ["node", "--no-warnings", str(HERE / "play/run.mjs"), str(WASM), "run", "main.nz"]
        got = {}
        for name, cmd in engines.items():
            status, text = got[name] = run(cmd, d, stdin or "")
            if want is None:
                out.append(f"{where}: no output block")
            elif (status != 0) != bool(fails) or status == "timeout":
                out.append(f"{where}: {name} ended with {status}\n{text}")
            elif text != want and not (fails and ("--bless" in sys.argv or message(text) == message(want))):
                out.append(f"{where}: {name} printed\n{text}--- the page says\n{want}")
        fmt = run(["nazm", "check", "main.nz"], d, "") if not fails else (0, "")
        if fmt[0] != 0:
            out.append(f"{where}: check: {fmt[1]}")
    return out, got["nazm"][1]


def main():
    pages = sorted((HERE / "site").rglob("*.md"))
    programs = sorted((HERE / "site/examples").glob("*.nz"))
    jobs, spots = [], []
    for page in pages:
        text = page.read_text()
        for m in BLOCK.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            jobs.append((f"{page.relative_to(HERE)}:{line}", m[1], m[2], m[3], m[4]))
            spots.append((page, m))
    for p in programs:
        jobs.append((str(p.relative_to(HERE)), None, p.read_text(), None, p.with_suffix(".expected").read_text()))
    with cf.ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check, jobs))
    if "--bless" in sys.argv:
        for (page, m), (_, text) in reversed(list(zip(spots, results))):
            if m[1]:
                s = page.read_text()
                page.write_text(s[: m.start(4)] + text + s[m.end(4):])
    bad = [line for out, _ in results for line in out]
    print("\n".join(bad))
    print(f"{len(jobs)} programs, {len(bad)} problems")
    return bool(bad) or not jobs


sys.exit(main())
