#!/usr/bin/env python3
"""Turn a `git archive` snapshot of the Nazm repo (docs/user/ + README.md) into an mdBook src/ tree.

- docs/user/X.md          -> src/X.md      (every page; docs/user/ is the published set, built whole)
- docs/user/SUMMARY.md    -> src/SUMMARY.md (the table of contents, copied as written)
- README.md               -> src/about.md (about the release; the home page is site/home.html)
- docs/user/grammar.ebnf  -> src/grammar.md (wrapped in a code fence)
- Links to another published page are kept (made relative to the new location); links to anything
  else in the repository (docs/internal/, source, examples) point at it on GitHub, at the ref the
  site was built from.
- ```nazm fences become plain text of class `nazm`, which site/static/nazm.js colours and runs. (They
  were marked as Rust, and mdBook's button then sent Nazm programs to the Rust playground.)

usage: prep.py SNAPSHOT_DIR SRC_DIR GIT_REF
"""
import os
import posixpath
import re
import shutil
import sys

snap, src, ref = sys.argv[1], sys.argv[2], sys.argv[3]
GITHUB = "https://github.com/Nazm-Lang/nazm/blob/" + ref + "/"
USER = "docs/user"
user_dir = os.path.join(snap, USER)

# Everything under docs/user/ is published; nothing is listed here.
PUBLISHED = set()
for root, _, files in os.walk(user_dir):
    for name in files:
        rel = os.path.relpath(os.path.join(root, name), user_dir)
        if name.endswith(".md") and rel != "SUMMARY.md":
            PUBLISHED.add(rel)
PUBLISHED.add("grammar.md")
PUBLISHED.add("about.md")

LINK = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\s]+)\)")


def rewrite_link(m, origin_dir):
    bang, text, target = m.groups()
    if bang or re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
        return m.group(0)
    path, _, frag = target.partition("#")
    # origin_dir is the file's directory relative to the repo root, e.g. "docs/user/releases" or "".
    resolved = posixpath.normpath(posixpath.join(origin_dir, path))
    if not os.path.isfile(os.path.join(snap, resolved)) and path.startswith("docs/"):
        # Some pages write repo-root paths ("docs/user/roadmap.md") from inside docs/user/.
        resolved = posixpath.normpath(path)
    inner = resolved[len(USER) + 1:] if resolved.startswith(USER + "/") else None
    if inner == "grammar.ebnf":
        inner = "grammar.md"
    if resolved == "README.md":
        inner = "about.md"
    exists = os.path.exists(os.path.join(snap, resolved))
    if inner in PUBLISHED and exists:
        here = origin_dir[len(USER) + 1:] if origin_dir.startswith(USER + "/") else ""
        rel = posixpath.relpath(inner, here or ".")
        return f"[{text}]({rel}{'#' + frag if frag else ''})"
    # Not on the site: link the file in the public repository.
    return f"[{text}]({GITHUB}{resolved}{'#' + frag if frag else ''})"


def rewrite_line(line, origin_dir):
    # Skip links that start inside an inline code span (link text may itself contain code).
    spans = [m.span() for m in re.finditer(r"(`+)[^`]*?\1", line)]

    def sub(m):
        if any(a <= m.start() < b for a, b in spans):
            return m.group(0)
        return rewrite_link(m, origin_dir)

    return LINK.sub(sub, line)


def convert(src_path, dst_path, origin_dir):
    out, fence = [], None
    with open(src_path, encoding="utf-8") as f:
        for line in f:
            stripped = line.lstrip()
            m = re.match(r"(`{3,}|~{3,})(\S*)", stripped)
            if fence is None and m:
                fence = m.group(1)
                if m.group(2) == "nazm":
                    line = line.replace(fence + "nazm", fence + "text,nazm", 1)
            elif fence is not None and stripped.startswith(fence) and stripped.strip() == fence:
                fence = None
            elif fence is None:
                line = rewrite_line(line, origin_dir)
            out.append(line)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    with open(dst_path, "w", encoding="utf-8") as f:
        f.writelines(out)


shutil.rmtree(src, ignore_errors=True)
for rel in sorted(PUBLISHED):
    if rel in ("grammar.md", "about.md"):
        continue
    convert(os.path.join(user_dir, rel), os.path.join(src, rel),
            posixpath.join(USER, posixpath.dirname(rel)).rstrip("/"))

convert(os.path.join(snap, "README.md"), os.path.join(src, "about.md"), "")
shutil.copy(os.path.join(user_dir, "SUMMARY.md"), os.path.join(src, "SUMMARY.md"))

with open(os.path.join(user_dir, "grammar.ebnf"), encoding="utf-8") as f:
    grammar = f.read()
with open(os.path.join(src, "grammar.md"), "w", encoding="utf-8") as f:
    f.write("# Grammar\n\nThe Nazm grammar in EBNF, as committed in `docs/user/grammar.ebnf`.\n\n```ebnf\n")
    f.write(grammar.rstrip("\n") + "\n```\n")
