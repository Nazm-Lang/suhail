#!/usr/bin/env python3
"""Join the site's own pages (site/) with the book of the compiler's documentation.

  site.py before SNAPSHOT    after prep.py, before mdbook: pages, contents, theme, settings
  site.py after  SNAPSHOT    after mdbook: home page, playground, scripts, sitemap, descriptions
"""
import base64
import hashlib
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


POLICY = (HERE / "server/nazm.dev.conf").read_text()


def to_files(text):
    """Move the inline scripts the server's security policy does not name into files of their own."""
    def move(m):
        body = m[2]
        if "src=" in m[1] or "json" in m[1] or not body:
            return m[0]
        digest = hashlib.sha256(body.encode()).digest()
        if "sha256-" + base64.b64encode(digest).decode() in POLICY:
            return m[0]
        name = f"page-{digest.hex()[:10]}.js"
        (BOOK / name).write_text(body)
        return f'<script src="/{name}"></script>'
    return re.sub(r"<script([^>]*)>(.*?)</script>", move, text, flags=re.S)


def facts(rel, url, title, about):
    """schema.org data: what the page is, and on the home page what Nazm is and whose site this is."""
    org = {"@type": "Organization", "@id": f"{ORIGIN}/#org", "name": "Nazm", "url": f"{ORIGIN}/", "logo": f"{ORIGIN}/social.png",
           "sameAs": ["https://github.com/Nazm-Lang"]}
    site = {"@type": "WebSite", "@id": f"{ORIGIN}/#site", "name": "Nazm", "url": f"{ORIGIN}/", "inLanguage": "en", "publisher": {"@id": org["@id"]}}
    if rel == "index.html":
        graph = [org, site, {"@type": "SoftwareApplication", "name": "Nazm", "description": about, "url": url, "softwareVersion": VERSION,
                             "applicationCategory": "DeveloperApplication", "operatingSystem": "macOS, Windows, Linux",
                             "downloadUrl": f"{ORIGIN}/install.html", "license": f"{ORIGIN}/licensing.html",
                             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}]
    else:
        kind = "LearningResource" if rel.startswith("learn/") else "WebPage" if rel == "play/index.html" else "TechArticle"
        graph = [org, site, {"@type": kind, "name": title, "headline": title, "description": about, "url": url, "inLanguage": "en",
                             "isPartOf": {"@id": site["@id"]}, "publisher": {"@id": org["@id"]}}]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")


def after():
    nav = (SITE / "theme/header.hbs").read_text()
    options = "".join(f'<option value="{i}">{label}</option>' for i, (_, label) in enumerate(EXAMPLES))
    programs = [{"code": (SITE / f"examples/{n}.nz").read_text().rstrip("\n"), "output": (SITE / f"examples/{n}.expected").read_text()}
                for n, _ in EXAMPLES]
    extra = {"NAV": nav, "OPTIONS": options, "FIRST": html.escape(programs[0]["code"]),
             "EXAMPLES": json.dumps(programs).replace("</", "<\\/")}
    for name in ("nazm.css", "nazm.js", "social.png"):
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
        about_text = ((describe(text) if "nz-brand" in text and rel not in ("index.html", "play/index.html") else None)
                            or html.unescape(old[1]))
        about = html.escape(about_text, quote=True)
        head = (f'<meta name="description" content="{about}">\n<link rel="canonical" href="{url}">\n<meta property="og:type" content="website">\n'
                f'<meta property="og:site_name" content="Nazm">\n<meta property="og:title" content="{html.escape(title, quote=True)}">\n'
                f'<meta property="og:description" content="{about}">\n<meta property="og:url" content="{url}">\n'
                f'<meta property="og:image" content="{ORIGIN}/social.png">\n<meta property="og:image:width" content="1200">\n'
                f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="Nazm, a programming language">\n'
                f'<meta name="twitter:card" content="summary_large_image">\n'
                f'<script type="application/ld+json">{facts(rel, url, title, about_text)}</script>')
        text = text[: old.start()] + head + text[old.end():]
        page.write_text(text)
    # mdBook's contents button is a <label>, which may not carry the state its script sets on it.
    for page in BOOK.rglob("*.html"):
        text = page.read_text().replace('<label id="mdbook-sidebar-toggle"', '<label id="mdbook-sidebar-toggle" role="button" tabindex="0"')
        page.write_text(to_files(text))
    (BOOK / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (BOOK / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n")
    lessons = [(p.stem, p.read_text().splitlines()[0][2:]) for p in sorted((SITE / "learn").glob("[0-9]*.md"))]
    (BOOK / "llms.txt").write_text(f"# Nazm\n\n> Nazm is a programming language: checked before it runs, compiled to native code. Version {VERSION}, a preview.\n\n"
        + "## Learn\n\n" + "".join(f"- [{t}]({ORIGIN}/learn/{n}.html)\n" for n, t in lessons)
        + "\n## Reference\n\n" + "".join(f"- [{t}]({ORIGIN}/{n}.html)\n" for n, t in (("install", "Install"), ("quick-reference", "Quick reference"),
          ("guide", "Language guide"), ("spec", "Specification"), ("diagnostics", "Error messages"), ("limitations", "What Nazm cannot do yet"))))
    print(f"site: {len(urls)} pages, Nazm {VERSION}")


{"before": before, "after": after}[sys.argv[1]]()
