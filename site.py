#!/usr/bin/env python3
"""Join the site's own pages (site/) with the book of the compiler's documentation.

  site.py before SNAPSHOT    after prep.py, before mdbook: pages, contents, theme, settings
  site.py after  SNAPSHOT    after mdbook: home page, playground, scripts, sitemap, descriptions
"""
import html
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
SITE, BUILD = HERE / "site", HERE / "build"
SRC, BOOK = BUILD / "src", BUILD / "book"
snapshot = pathlib.Path(sys.argv[2])
VERSION = max((p.stem for p in (snapshot / "docs/user/releases").glob("*.md") if re.fullmatch(r"\d+\.\d+\.\d+", p.stem)),
              key=lambda v: tuple(map(int, v.split("."))))
DOWNLOAD = f"https://github.com/Nazm-Lang/nazm/releases/download/v{VERSION}"
EXAMPLES = [("hello", "Hello"), ("words", "Count words"), ("shapes", "Shapes"), ("errors", "Handle a failure"), ("tasks", "Two tasks")]
ORIGIN = "https://nazm.dev"
# What a new user of one release would trip over, on the install page until a release mends it.
KNOWN = {"0.13.0": "> **In 0.13.0:** if `nazm run` seems to do nothing, press Enter and the output appears. This is a bug\n"
                   "> in 0.13.0 and will be fixed in the next release. `nazm run --interpret hello.nz` does not have it.\n\n"}


def fill(text, extra=()):
    for k, v in {"VERSION": VERSION, "DOWNLOAD": DOWNLOAD, "KNOWN": KNOWN.get(VERSION, ""), **dict(extra)}.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def swap(text, old, new):
    if text.count(old) != 1:
        sys.exit(f"site.py: {old!r} is in the text {text.count(old)} times, not once")
    return text.replace(old, new)


def before():
    lessons = []
    for page in sorted(SITE.rglob("*.md")):
        rel = page.relative_to(SITE)
        text = fill(page.read_text()).replace("```nazm,fails", "```nazm").replace("```nazm", "```text,nazm")
        text = text.replace("```output", "```text,output").replace("```input", "```text,input")
        (SRC / rel).parent.mkdir(parents=True, exist_ok=True)
        (SRC / rel).write_text(text)
        if rel.parts[0] == "learn" and rel.name != "index.md":
            lessons.append(f"  - [{text.splitlines()[0][2:].split('. ', 1)[1]}]({rel})")
    contents = SRC / "SUMMARY.md"
    s = swap(contents.read_text(), "[Introduction](README.md)", f"[About Nazm {VERSION}](about.md)")
    s = swap(s, "# Learn\n\n", "# Learn\n\n- [Install](install.md)\n- [Learn step by step](learn/index.md)\n" + "\n".join(lessons)
             + "\n- [Coming from Python, Go or Rust](from-other-languages.md)\n")
    contents.write_text(s)
    settings = BUILD / "book.toml"
    settings.write_text(swap(settings.read_text(), "[output.html]\n",
                             '[output.html]\ntheme = "theme"\nadditional-css = ["nazm.css"]\nadditional-js = ["nazm.js"]\n'))
    shutil.copytree(SITE / "theme", BUILD / "theme", dirs_exist_ok=True)
    for name in ("nazm.css", "nazm.js"):
        shutil.copy(SITE / "static" / name, BUILD / name)


def describe(page):
    """The first real sentence or two of a page, for search engines and link previews."""
    main = re.search(r"<main>(.*?)</main>", page, re.S)
    for p in re.findall(r"<p>(.*?)</p>", main[1] if main else "", re.S):
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", "", p)).split())
        if len(text) > 50:
            return text if len(text) <= 160 else text[:157].rsplit(" ", 1)[0] + "…"
    return None


def after():
    nav = (SITE / "theme/header.hbs").read_text()
    options = "".join(f'<option value="{i}">{label}</option>' for i, (_, label) in enumerate(EXAMPLES))
    programs = [{"code": (SITE / f"examples/{n}.nz").read_text().rstrip("\n"), "output": (SITE / f"examples/{n}.expected").read_text()}
                for n, _ in EXAMPLES]
    extra = {"NAV": nav, "OPTIONS": options, "FIRST": html.escape(programs[0]["code"]),
             "EXAMPLES": json.dumps(programs).replace("</", "<\\/")}
    for name in ("nazm.css", "nazm.js"):
        shutil.copy(SITE / "static" / name, BOOK / name)
    (BOOK / "play").mkdir(exist_ok=True)
    (BOOK / "index.html").write_text(fill((SITE / "home.html").read_text(), extra))
    (BOOK / "play/index.html").write_text(fill((SITE / "play.html").read_text(), extra))
    shutil.copy(SITE / "static/play/worker.js", BOOK / "play/worker.js")
    shutil.copy(HERE / "bin/nazm-play.wasm", BOOK / "play/nazm-play.wasm")
    icon = next(BOOK.glob("favicon-*.svg"), None)
    if icon:
        shutil.copy(icon, BOOK / "favicon.svg")
    urls = []
    for page in sorted(BOOK.rglob("*.html")):
        rel = page.relative_to(BOOK).as_posix()
        if rel in ("404.html", "toc.html"):
            continue
        url = f"{ORIGIN}/" + ("" if rel == "index.html" else rel.removesuffix("index.html") if rel == "play/index.html" else rel)
        urls.append(url)
        text = page.read_text()
        title = html.unescape(re.search(r"<title>(.*?)</title>", text, re.S)[1].strip())
        old = re.search(r'<meta name="description" content="(.*?)">', text)
        about = html.escape((describe(text) if "nz-brand" in text and rel not in ("index.html", "play/index.html") else None)
                            or html.unescape(old[1]), quote=True)
        head = (f'<meta name="description" content="{about}">\n<link rel="canonical" href="{url}">\n<meta property="og:type" content="website">\n'
                f'<meta property="og:site_name" content="Nazm">\n<meta property="og:title" content="{html.escape(title, quote=True)}">\n'
                f'<meta property="og:description" content="{about}">\n<meta property="og:url" content="{url}">')
        page.write_text(text[: old.start()] + head + text[old.end():])
    (BOOK / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (BOOK / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n")
    print(f"site: {len(urls)} pages, Nazm {VERSION}")


{"before": before, "after": after}[sys.argv[1]]()
