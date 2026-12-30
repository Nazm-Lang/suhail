#!/usr/bin/env python3
"""Join the site's own pages (site/) with the book of the compiler's documentation.

  site.py before SNAPSHOT    after prep.py, before mdbook: the site's pages and the contents
  site.py after  SNAPSHOT    after mdbook: every page in the site's design (page.html), home page, playground, search, sitemap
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
                   "> in 0.13.0 and will be fixed in the next release. `nazm run --interpret hello.nz` does not have it.\n\n",
         "0.13.1": "> **On Windows in 0.13.1:** write file paths with `/`, for example `nazm run src/main.nz`. With `\\`, Nazm may\n"
                   "> not find the other files of your program. This is a bug in 0.13.1 and will be fixed in the next release.\n\n"}


# Above every program that is wrong on purpose, so that nobody takes its error for a fault of the page.
ON_PURPOSE = '<p class="nz-meant">This program has a mistake on purpose. Press Run to see how Nazm explains it.</p>\n\n'


# Addresses the site once had, and where a reader who kept one is sent.
MOVED = {"background.html": "about.html", "roadmap.html": "limitations.html", "migration-gate-2.html": f"releases/{VERSION}.html"}
MOVED |= {f"releases/{p.stem}.html": f"releases/{VERSION}.html" for p in (snapshot / "docs/user/releases").glob("*.md") if p.stem != VERSION}


def fill(text, extra=()):
    for k, v in {"VERSION": VERSION, "DOWNLOAD": DOWNLOAD, "KNOWN": KNOWN.get(VERSION, ""), **dict(extra)}.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def swap(text, old, new):
    if text.count(old) != 1:
        sys.exit(f"site.py: {old!r} is in the text {text.count(old)} times, not once")
    return text.replace(old, new)


def mark():
    """The programs of the repository's pages that the page itself checks with `nazm check FILE  # fails`."""
    for page in SRC.rglob("*.md"):
        text = page.read_text()
        for name in re.findall(r"^\$ nazm check (\S+)  # fails$", text, re.M):
            fence = f"<!-- file: {name} -->\n```text,nazm\n"
            text = swap(text, fence, ON_PURPOSE + fence)
        page.write_text(text)


def before():
    mark()
    lessons = []
    for page in sorted(SITE.rglob("*.md")):
        rel = page.relative_to(SITE)
        text = fill(page.read_text()).replace("```nazm,fails", ON_PURPOSE + "```nazm").replace("```nazm", "```text,nazm")
        text = text.replace("```output", "```text,output").replace("```input", "```text,input")
        (SRC / rel).parent.mkdir(parents=True, exist_ok=True)
        (SRC / rel).write_text(text)
        if rel.parts[0] == "learn" and rel.name != "index.md":
            lessons.append(f"  - [{text.splitlines()[0][2:].split('. ', 1)[1]}]({rel})")
    contents = SRC / "SUMMARY.md"
    contents.write_text(swap(contents.read_text(), "{{LESSONS}}", "\n".join(lessons)))


def describe(page):
    """The first real sentence or two of a page, for search engines and link previews."""
    main = re.search(r"<main[^>]*>(.*?)</main>", page, re.S)
    for p in re.findall(r"<p(?: class=\"lead\")?>(.*?)</p>", main[1] if main else "", re.S):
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


def contents():
    """SUMMARY.md as (part, [(depth, title, address)])."""
    parts = [("", [])]
    for line in (SRC / "SUMMARY.md").read_text().splitlines():
        if line.startswith("# ") and line != "# Summary":
            parts.append((line[2:], []))
        m = re.match(r"( *)(?:- )?\[(.+?)\]\((.+?)\.md\)", line)
        if m:
            parts[-1][1].append((len(m[1]) // 2, m[2], f"/{m[3]}.html"))
    return parts


def side(parts, here, main):
    """The contents list, with this page marked and its sections under it."""
    out = []
    for part, items in parts:
        out.append((f"<h2>{html.escape(part)}</h2>" if part else "") + "<ul>")
        inner = 0
        for depth, title, address in items:
            if depth > inner:
                out.append("<li><ol>")
            if depth < inner:
                out.append("</ol></li>")
            inner = depth
            n = re.search(r"/learn/(\d\d)-", address)
            label = html.escape(f"{int(n[1])}. {title}" if n else title)
            sections = ""
            if address == here:
                found = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', main, re.S)
                sections = '<ul class="here">' + "".join(f'<li><a href="#{a}">{re.sub(r"<[^>]+>", "", t).strip()}</a></li>' for a, t in found) + "</ul>" if found else ""
            out.append(f'<li><a href="{address}"' + (' aria-current="page"' if address == here else "") + f">{label}</a>{sections}</li>")
        out.append(("</ol></li>" if inner else "") + "</ul>")
    return "\n".join(out)


def page_of(text, rel, parts, shared):
    """A page mdBook made, in the site's own design: only its title and its text are kept."""
    here = "/" + rel
    main = re.search(r"<main>(.*?)</main>", text, re.S)[1].strip()
    # The documents name each other by their file in the repository: a link to the page, where there is one.
    known = {a: t for _, items in parts for _, t, a in items}
    main = re.sub(r"<a\b.*?</a>|<code>docs/user/([\w./-]+)\.md</code>", lambda m: f'<a href="/{m[1]}.html">{html.escape(known[f"/{m[1]}.html"])}</a>'
                  if m[1] and f"/{m[1]}.html" in known else m[0], main, flags=re.S)
    first = re.match(r'(<h1.*?</h1>\s*)<p>(.*?)</p>', main, re.S)
    if first and len(re.sub(r"<[^>]+>", "", first[2])) < 280:
        main = f'{first[1]}<p class="lead">{main[first.start(2):]}'
    title = re.search(r"<title>(.*?)</title>", text, re.S)[1].strip()
    order = [(t, a) for _, items in parts for _, t, a in items]
    at = [a for _, a in order].index(here)
    turn = (f'<a class="btn" href="{order[at - 1][1]}">Back: {html.escape(order[at - 1][0])}</a>' if at else "") + (
        f'<a class="btn main" href="{order[at + 1][1]}">Next: {html.escape(order[at + 1][0])}</a>' if at + 1 < len(order) else "")
    own = re.search(r'<ul class="here">.*?</ul>', side(parts, here, main), re.S)
    onpage = f'<nav class="onpage" aria-label="On this page"><h2>On this page</h2>{own[0].replace(chr(32) + 'class="here"', "")}</nav>' if own else ""
    out = (SITE / "page.html").read_text()
    for k, v in {"TITLE": title, "CONTENTS": side(parts, here, main), "TURN": turn, "ONPAGE": onpage, **shared, "MAIN": main}.items():
        out = out.replace("{{" + k + "}}", v, 1)
    return out


def entries(rel, main, title):
    """What the search looks through: each section's heading and text."""
    plain = lambda t: " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).split())
    cuts = [(m.start(), m[1], plain(m[2])) for m in re.finditer(r'<h[1-4] id="([^"]+)">(.*?)</h[1-4]>', main, re.S)]
    for n, (at, anchor, heading) in enumerate(cuts):
        end = cuts[n + 1][0] if n + 1 < len(cuts) else len(main)
        yield [f"/{rel}#{anchor}", title, heading, plain(main[at:end])[len(heading):].strip()]


def after():
    footer = fill((SITE / "footer.html").read_text())
    nav = (SITE / "nav.html").read_text()

    def marked(address):
        return nav.replace(f'<a href="{address}"', f'<a href="{address}" aria-current="true"')

    options = "".join(f'<option value="{i}">{label}</option>' for i, (_, label) in enumerate(EXAMPLES))
    programs = [{"code": (SITE / f"examples/{n}.nz").read_text().rstrip("\n"), "output": (SITE / f"examples/{n}.expected").read_text()}
                for n, _ in EXAMPLES]
    extra = {"FOOTER": footer, "OPTIONS": options, "FIRST": html.escape(programs[0]["code"]),
             "EXAMPLES": json.dumps(programs).replace("</", "<\\/")}
    icon = next(BOOK.glob("favicon-*.svg")).read_bytes()
    pages = {p.relative_to(BOOK).as_posix(): p.read_text() for p in BOOK.rglob("*.html") if p.name != "toc.html"}
    shutil.rmtree(BOOK)
    (BOOK / "play").mkdir(parents=True)
    (BOOK / "favicon.svg").write_bytes(icon)
    parts, search = contents(), []
    for rel, text in pages.items():
        if rel in ("index.html", "404.html"):
            continue
        section = "/learn/index.html" if rel.startswith("learn/") or rel in ("from-other-languages.html", "token-cost.html") else "/install.html" if rel == "install.html" \
            else "/quick-reference.html"
        out = page_of(text, rel, parts, {"NAV": marked(section), "FOOTER": footer})
        (BOOK / rel).parent.mkdir(parents=True, exist_ok=True)
        (BOOK / rel).write_text(out)
        name = next(t for _, items in parts for _, t, a in items if a == "/" + rel)
        search += entries(rel, re.search(r"<main>(.*?)</main>", text, re.S)[1], name)
    (BOOK / "search.json").write_text(json.dumps(search, ensure_ascii=False, separators=(",", ":")))
    for name in ("nazm.css", "nazm.js", "social.png"):
        shutil.copy(SITE / "static" / name, BOOK / name)
    (BOOK / "index.html").write_text(fill((SITE / "home.html").read_text(), {"NAV": nav, **extra}))
    (BOOK / "play/index.html").write_text(fill((SITE / "play.html").read_text(), {"NAV": marked("/play/"), **extra}))
    (BOOK / "404.html").write_text(fill((SITE / "404.html").read_text(), {"NAV": nav, **extra}))
    shutil.copy(SITE / "static/play/worker.js", BOOK / "play/worker.js")
    shutil.copy(HERE / "bin/nazm-play.wasm", BOOK / "play/nazm-play.wasm")
    urls = []
    for page in sorted(BOOK.rglob("*.html")):
        rel = page.relative_to(BOOK).as_posix()
        if rel == "404.html":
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
    for page in BOOK.rglob("*.html"):
        page.write_text(to_files(page.read_text()))
    (BOOK / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    for old, new in MOVED.items():
        (BOOK / old).write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>This page has moved - Nazm</title>
<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/{new}"><link rel="canonical" href="{ORIGIN}/{new}"></head>
<body><p>This page has moved to <a href="/{new}">{ORIGIN}/{new}</a>.</p></body></html>
''')
    (BOOK / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n")
    lessons = [(p.stem, p.read_text().splitlines()[0][2:]) for p in sorted((SITE / "learn").glob("[0-9]*.md"))]
    (BOOK / "llms.txt").write_text(f"# Nazm\n\n> Nazm is a programming language: checked before it runs, compiled to native code. Version {VERSION}, a preview.\n\n"
        + "## Learn\n\n" + "".join(f"- [{t}]({ORIGIN}/learn/{n}.html)\n" for n, t in lessons) + f"- [How Nazm lowers the cost of AI coding]({ORIGIN}/token-cost.html)\n"
        + "\n## Reference\n\n" + "".join(f"- [{t}]({ORIGIN}/{n}.html)\n" for n, t in (("install", "Install"), ("quick-reference", "Quick reference"),
          ("guide", "Language guide"), ("spec", "Specification"), ("diagnostics", "Error messages"), ("limitations", "What Nazm cannot do yet"))))
    print(f"site: {len(urls)} pages, Nazm {VERSION}")


{"before": before, "after": after}[sys.argv[1]]()
