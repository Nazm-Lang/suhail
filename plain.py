"""Take out of the repository's pages what only the people who build Nazm need: the names of its
milestones (N49, Gate 2, R1.5), dates of decisions, links to internal documents, and the history of a
rule. The documents in the repository keep all of it: `nazm docs` and the tests read them there.

Programs, `code` and error codes (N0300) are never changed.
"""
import re

FENCE = re.compile(r"(^ *(```+|~~~+).*?^ *\2 *$\n?)", re.S | re.M)
INSIDE = re.compile(r"docs/internal|openspec|architecture\.md|capability-matrix|general-purpose\.md|bootstrap\.md|performance-log"
                    r"|systems-domains|crates/|\.rs\b|^scripts/|^tests/|decisions-log|audit-n|SUPERSEDED|design\.md")
CODE = (r"(?:(?<![\w`.-])(?:N\d{1,3}(?!\d)(?:-[A-Z]\w*)?(?:\.\d+)?|Gate \d(?:-?[A-Z]\w*(?:-\w+)*)?|G\d-[A-Z]\w*|R[1-9](?:\.\d|[a-z])?(?![\w])"
        r"|5b\.\d+|Q1(?:-[\w-]+)?|EU\d+)(?![\w]))")
MANY = CODE + r"(?:(?:,| and|, and|–|/) ?" + CODE + r")*"
DATE = r"20\d\d-\d\d-\d\d"
WEAK = (r"(?:\b[A-Z]{1,2}\d+[a-z]?(?:\.\d+)*(?:-\w+)*(?![\w.]*\w)|§§?[\d.]+(?:[–-]§?[\d.]+)?|\b\d\.\d+(?:\.\d+)?\b|\x01\d+\x01|\bPart [A-Z](?:-[A-Z])?\b)")
STOCK = (r"\b(?:since|stable|closed|closes|closed at|until|then|v1|the|and|of|its|in|from|track|at|gate|area|areas|design|openspec|by|a|an|addition|is|"
         r"additions|x|holder's|decision|record|experimental|milestone|corrected|settled|narrowed|only|domains|for|to|items?)\b")
HISTORY = re.compile(r"(?:\*\*Applied to |\*History\.?\*|\*{1,2}Superseded|\*{1,2}Narrowed )")


def inner(m):
    """What is left of a parenthesis: its parts that say something to a reader."""
    body = m[1]
    if not re.search(CODE + "|" + DATE + r"|\x01|§|\bR1\b", body) and not re.fullmatch(r"[DLCSP]\d+[a-z]?(?:\.\d+)?(?:(?:, | and )[DLCSP]\d+[a-z]?)*", body):
        return m[0].replace("(", "\x02").replace(")", "\x03")
    keep = []
    for part in re.split(r"(?<=[,;]) |(?<=:) ", body):
        bare = re.sub("|".join((CODE, DATE, WEAK, r"\*")), " ", part)
        if re.search(r"\w", re.sub(STOCK, " ", bare, flags=re.I)):
            keep.append(phrases(part.strip()))
        elif not keep:
            continue
        elif part.rstrip()[-1:] not in ",;":
            keep[-1] = keep[-1].rstrip(",;")
    text = " ".join(keep).strip(" ,;:")
    return f" \x02{text}\x03" if text else ""


def phrases(t):
    """`since R1`, `in Gate 2` and their like within a sentence."""
    end = r"(?:, ?" + DATE + r")?"
    t = re.sub(r"(^|\s)\*\*[Ss]ince " + MANY + r"\*\*", "", t)
    t = re.sub(r"(\*\*|\*)(?:Since|In) " + MANY + end + r",?(\*?) (\w)", lambda m: m[1] + m[2] + (" " if m[2] else "") + m[3].upper(), t)
    t = re.sub(r"\b[Bb]efore " + MANY + end, "in earlier versions", t)
    t = re.sub(r"\*{0,2}\b[Uu]ntil " + MANY + end + r"(?:,? (?:the|a|an) )?", lambda m: "in earlier versions" + (" the " if m[0].endswith("the ") else ""), t)
    t = re.sub(r"(^|[.:|] |\n)(?:Since|In|From|After) " + MANY + end + r",? (\w)", lambda m: m[1] + m[2].upper(), t)
    t = re.sub(r",? \(?\b(?:new since|since|in|by|from|after|at|as of|with) " + MANY + end + r"(?: closed(?: \x02?\(?0\.\d+\.0\)?\x03?)?)?(?=[\s.,;:)*\x03|—]|$)", "", t)
    t = re.sub(r"(?<=[a-z,] )" + CODE + r"'s ", "the ", t)
    return t


def outside(block):
    """The paragraph, list item or table row without its sentences about a file of the repository's insides."""
    if "\x01" not in block:
        return block
    if "|" in block:
        cells = block.split("|")
        return "|".join(" " + (outside(c).strip() or c.strip()) + " " if "\x01" in c else c for c in cells)
    head = re.match(r"\s*(?:(?:[-*]|\d+\.) +)?", block)[0]
    kept = [x for x in re.split(r"(?<=[.:]) (?=[A-Z*`\x04\x01])|(?<=[.])\n(?=[A-Z*`\x04\x01])", block[len(head):]) if "\x01" not in x]
    return head + " ".join(kept) if kept else ""


# What the rules above leave clumsy.
EDITS = (
    (" a 1.x addition takes it when its milestone closes, as the did at\n0.10.0.", ""),
    ("; a 1.x addition takes it when its milestone closes, as the did at\n0.10.0.", "."),
    (" and,, on", " and on"),
    ("before this milestone", "earlier"),
    ("If a later milestone gives", "If a later version gives"),
    ("a later milestone\nadds them", "a later version\nadds them"),
    ("where the milestone's scope is", "where the scope is"),
    ("up to that milestone", "before that"),
    ("*Corrected:* ", ""),
    ("That is a deliberate bootstrap trade", "That was a deliberate trade"),
    ("an ownership system the\nbootstrap does not", "an ownership system it\ndoes not"),
    ("That convention is not new — the conformance corpus has been compared that way since the\nfirst bootstrap script (removed in December 2026); the command makes it available to anything\nthat is not a script.", ""),
)


def prose(t):
    held = []

    def hold(m):
        held.append(m[0])
        mark = chr(1) if m[0][0] != "[" and INSIDE.search(m[0].strip("`")) else chr(4)
        return f"{mark}{len(held) - 1}{mark}"
    # A link and a piece of code are one word each while the text is changed.
    t = re.sub(r"\[[^\]\n]*\]\([^)\s]+\)|(`+)[^`](?:(?!\n\n|\|\n).)*?\1(?!`)|<!--.*?-->", hold, t, flags=re.S)
    # Whole paragraphs of history, and the sentence that dates a decision.
    out = []
    for block in re.split(r"(\n{2,})", t):
        if HISTORY.match(block):
            continue
        if re.match(r"\*{1,2}Corrected ", block) and re.match(r"\*{1,2}Corrected [^*]*\*{1,2}:?\s+(?:This|The (?:section|paragraph|N\d+)|[Ww]ritten|the)\b", block):
            continue
        out.append(block)
    t = "".join(out)
    t = re.sub(r"\*{0,2}\bSettled (?:by (?:" + CODE + r"|the)|for the 1\.0)[^\n]*?(?:\n[^\n]+?)*?\.\*{0,2}(?=\s|$)\s?", "", t)
    t = re.sub(r"\*{1,2}Corrected (?:again )?[^*]*?\*{1,2}:?\s+", "", t)
    t = re.sub(r"^\*(?:R\d|N\d|Gate)[^*\n]*(?:\*[^*\n]+\*)?[^*\n]*; EXPERIMENTAL[^*\n]*\*$", "*Experimental: this part may still change.*", t, flags=re.M)
    t = re.sub(r"^\*R1[^*\n]*stable since[^*\n]*\*$\n?", "", t, flags=re.M)
    t = re.sub(r"\b(are|is) stable since R1 closed \(0\.10\.0\)", r"\1 stable", t)
    t = re.sub(r";? (?:a 1\.x addition, )?stable since R1 closed \(0\.10\.0\)", "", t)
    # A milestone at the head of a table's cell or a paragraph: `| Gate 2: …`, `*R1b:* …`.
    t = re.sub(r"(^|\| |[.:] )(?:\*{1,2})?" + MANY + r"(?:, [DLCPS]\d+)?:(?:\*{1,2})?;? (\S)", lambda m: m[1] + m[2], t, flags=re.M)
    t = re.sub(r"(?:EXPERIMENTAL|[Ss]table) (?:until|when|once|at)\s(?:" + CODE + r"|the C gate|track C)[^|.;)\n]*", "may still change", t)
    t = re.sub(r"\| " + CODE + r"'s (\w)", lambda m: "| " + m[1].upper(), t)
    # Headings: what follows the name.
    t = re.sub(r"^(#+ .*?)(?: — | \(|, in )(?:" + CODE + r")[^\n]*$", r"\1", t, flags=re.M)
    for _ in range(4):
        t = re.sub(r"[ ]?\(([^()]*)\)", inner, t)
    t = phrases(t.replace("\x02", "(").replace("\x03", ")"))
    t = re.sub(r"\* \((?=" + CODE + ")", "(", t)
    t = re.sub(r"(?<=\w)  +(?=\w)| +(?=[.,;:](?:\s|$))", lambda m: " " if len(m[0]) > 1 and m.string[m.end():m.end() + 1].isalnum() else "", t)
    # What is still named was a sentence about the language: it is about Nazm.
    t = re.sub(r"(?m)^(\*{1,2})(?:Updated|Changed|Added|Achieved|Moved here from [^*\n]*?)(?: on)? " + DATE + r"([.:]\1|[.:])\s?", lambda m: "" if m[2].endswith("*") else m[1], t)
    t = re.sub(r" — " + CODE + r"(?=[.*])", "", t)
    t = re.sub(r"(?<=[.|] )" + CODE + r"[;.] ", "", t)
    t = re.sub(MANY + r"(?:'s)?", lambda m: "Nazm's" if m[0].endswith("'s") else "Nazm", t)
    t = re.sub(r"(^|\s)\(?(?:\*{1,2}(?:Corrected|Nazm)(?:, [DLCPS]\d+)?[.:]?\*{1,2}:?|Nazm,\.)\s", r"\1", t)
    t = re.sub(r"\bSince Nazm(?: \([^)]*\))? (\S)", lambda m: m[1].upper(), t)
    t = re.sub(r"(?:,| \bon| \bsince)?,? " + DATE + r"(?![T\d])", "", t)
    t = "".join(map(outside, re.split(r"(\n{2,}|\|\n|\n(?= *(?:[-*]|\d+\.) ))", t)))
    for old, new in EDITS:
        t = t.replace(old, new)
    for _ in range(2):
        t = re.sub(r"[\x01\x04](\d+)[\x01\x04]", lambda m: held[int(m[1])], t)
    return t


# Pages of the repository that are for the people who build Nazm: not on the site.
NOT_HERE = {"background.md", "roadmap.md", "migration-gate-2.md"}
# Sections, by the start of their heading, that a page leaves out here.
SECTIONS = {
    "spec.md": ("Open — later", "Non-goals for", "What records are not", "What enums are not", "What generics are not", "Stability classification", "Settled\n"),
    "guide.md": ("Seeing what a program became", "The syntax"),
    "diagnostics.md": ("Codes of the toolchain written in Nazm",),
    "getting-started.md": ("1. Install the toolchain", "Where next"),
    "mcp.md": ("`nazm.repository_map` and",),
}
# Rows and lines that go with them.
LINES = {
    "guide.md": r"^\| \[?`?docs/internal/.*\n| \(`--backend cranelift`[^)]*\)",
    "mcp.md": r"^\| `nazm\.(?:repository_map|task_context)`.*\n",
    "diagnostics.md": r"^\| `nazm\.(?:repository-map|task-context|agent-benchmark|token-cost)/1`.*\n",
}


def without(text, names):
    """The page without the sections (heading and everything under it) that `names` lists."""
    out, skip, fence = [], 0, False
    for line in text.splitlines(True):
        if re.match(r" *(```|~~~)", line):
            fence = not fence
        m = None if fence else re.match(r"(#+) (.*)", line)
        if m and skip and len(m[1]) <= skip:
            skip = 0
        if m and not skip and any((m[2] + "\n").startswith(n) for n in names):
            skip = len(m[1])
        if not skip:
            out.append(line)
    return "".join(out)


SPEC = """# Nazm language specification

This page says exactly what each part of Nazm means. It is long, and written to be looked things up in: to learn
Nazm, start with the [lessons](learn/index.md) or the [language guide](guide.md).

It is the **draft of 1.0**. Until 1.0, a release may still change it, and the release notes say so. A part marked
*experimental* may change after 1.0 too. Where the compiler and this page disagree, one of them has a bug: please
[tell us](https://github.com/Nazm-Lang/nazm/issues). See [Versions and stability](stability.md).

"""


def page(rel, text):
    """One page as the site shows it."""
    kept = without(text, SECTIONS.get(rel, ()))
    got = plain(re.sub(LINES.get(rel, r"(?!)"), "", kept, flags=re.M))
    if rel == "spec.md":  # It opens with how its own sections came to be, and what 1.0 will promise of each.
        licence = re.search(r"\*\*Licence\.\*\*.*?\n\n", got, re.S)[0]
        got = SPEC + licence + "## The language" + got.split("\n## Settled for v0.1", 1)[1].split("\n", 1)[1].join(("\n", ""))
        got = re.sub(r"^## Settled for v0\.2.*$", "## Changing values, loops, and the rest of the language", got, flags=re.M)
    if rel == "getting-started.md":  # Its first step is the install page: the steps count from the next one.
        got = re.sub(r"^## (\d+)\.", lambda m: f"## {int(m[1]) - 1}.", got, flags=re.M)
        got = got.replace("\n## 1.", "\nFirst, [install Nazm](install.md).\n\n## 1.", 1) + (
            "\n## Where next\n\n- [Learn step by step](learn/index.md): ten short lessons.\n- [Quick reference](quick-reference.md): "
            "everyday spellings on one page.\n- [Language guide](guide.md): each idea, explained.\n")
    return got


def plain(text):
    return re.sub(r"\n{4,}", "\n\n\n", "".join(p if i % 3 == 1 else prose(p) for i, p in enumerate(FENCE.split(text)) if i % 3 != 2))


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        got = plain(open(f).read())
        open(f.replace(".md", ".plain"), "w").write(got)
        shown = "".join(p for i, p in enumerate(FENCE.split(got)) if i % 3 == 0)
        shown = re.sub(r"`[^`]*`", "", shown)
        left = [l for l in shown.splitlines() if re.search(CODE + "|" + DATE, l)]
        print(f, len(left), "lines still name a milestone or a date")
