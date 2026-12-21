#!/usr/bin/env python3
"""Build the SDE Sheets site from companies/*.

    python3 tools/build.py                    # index.html + companies/<company>/index.html
    python3 tools/build.py --standalone smartsheet --out /tmp/smartsheet.html
                                              # one self-contained page (CSS/JS inlined)

Every question, approach and solution is rendered into static HTML at build time.
No dependencies beyond the Python standard library.
"""
from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

from parse import ROOT, build_company

SITE = "https://coderraj07.github.io/sde-sheets/"
REPO = "https://github.com/coderRaj07/sde-sheets"
FONTS = ("https://fonts.googleapis.com/css2?family=Gloock&family=Literata:ital,opsz,wght@0,7..72,400;"
         "0,7..72,600;0,7..72,700;1,7..72,400&family=JetBrains+Mono:wght@400;600&display=swap")
HUES = [f"var(--c{i})" for i in range(1, 13)]

esc = html.escape


# ---------------------------------------------------------------- syntax colours
PY_KW = ("def class return if elif else for while in not and or import from as with try except raise "
         "yield lambda None True False pass break continue is global nonlocal assert del finally async await").split()
SQL_KW = ("select from where and or not in is null as on join left right full inner outer cross group by order "
          "having limit offset distinct with union all insert into values update set delete create table drop "
          "if exists primary key references int text date timestamp numeric case when then else end over "
          "partition rank dense_rank row_number lead lag count sum max min avg filter using desc asc "
          "true false between interval coalesce least greatest unnest ordinality tablesample bernoulli system "
          "lateral cascade begin commit rollback").split()


def highlight(code: str, lang: str) -> str:
    if lang == "python":
        pat = re.compile(r'(?P<c>#[^\n]*)|(?P<s>"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|[rbf]?"(?:\\.|[^"\\\n])*"|[rbf]?\'(?:\\.|[^\'\\\n])*\')'
                         r'|(?P<k>\b(?:' + "|".join(PY_KW) + r')\b)|(?P<m>\b\d+(?:\.\d+)?\b)|(?P<f>(?<=def )\w+|(?<=class )\w+)')
    elif lang == "sql":
        pat = re.compile(r"(?P<c>--[^\n]*)|(?P<s>'(?:''|[^'])*')|(?P<k>\b(?:" + "|".join(SQL_KW) + r")\b)|(?P<m>\b\d+(?:\.\d+)?\b)",
                         re.I)
    else:
        return esc(code)
    out, pos = [], 0
    for m in pat.finditer(code):
        out.append(esc(code[pos:m.start()]))
        out.append(f'<span class="{m.lastgroup}">{esc(m.group())}</span>')
        pos = m.end()
    out.append(esc(code[pos:]))
    return "".join(out)


def code_card(code: str, lang: str, tag: str, text: str, alt: bool = False, extra: str = "") -> str:
    return (f'<div class="term"><p class="does"><span class="tag{" alt" if alt else ""}">{esc(tag)}</span>{text}</p>'
            f'<div class="code"><pre><code>{highlight(code.rstrip(), lang)}</code></pre>'
            f'<button class="copy" type="button">Copy</button></div>{extra}</div>')


def code_details(code: str, lang: str, summary: str) -> str:
    return (f'<details><summary>{esc(summary)}</summary><div class="code"><pre><code>{highlight(code.rstrip(), lang)}'
            f'</code></pre><button class="copy" type="button">Copy</button></div></details>')


# ---------------------------------------------------------------- tiny markdown
def inline(text: str) -> str:
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f"<code>{esc(p[1:-1])}</code>")
            continue
        p = esc(p, quote=False)
        p = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', p)
        p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p)
        p = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", p)
        out.append(p)
    return "".join(out)


LIST_RE = re.compile(r"^(\s*)([*-]|\d+\.)\s+(.*)$")


def top_list(line: str):
    m = LIST_RE.match(line)
    return m if m and not m.group(1) else None


def md(text: str, h_base: int = 4, check_key: str = "") -> str:
    """Markdown subset: headings, paragraphs, lists (nested), tables, code fences, checklists."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            lang = line[3:].strip()
            j, buf = i + 1, []
            while j < len(lines) and not lines[j].startswith("```"):
                buf.append(lines[j])
                j += 1
            out.append(f'<pre><code>{highlight(chr(10).join(buf), lang if lang in ("sql", "python") else "")}</code></pre>')
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            level = max(3, min(6, len(m.group(1)) - 2 + h_base))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue
        if line.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head_row = rows[0]
            body = [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            out.append('<div class="tbl"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head_row)
                       + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
                       + "</tbody></table></div>")
            continue
        if top_list(line):
            items: list[tuple[str, list[str]]] = []
            ordered = top_list(line).group(2)[0].isdigit()
            while i < len(lines):
                ln = lines[i]
                lm = top_list(ln)
                if lm:
                    items.append((lm.group(3), []))
                elif ln.strip() and ln[0] in " \t" and items:
                    items[-1][1].append(ln)
                else:
                    break
                i += 1
            if all(re.match(r"^\[[ x]\]\s", t) for t, _ in items):
                lis = []
                for t, _ in items:
                    label = re.sub(r"^\[[ x]\]\s", "", t)
                    key = f"{check_key}-{re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')}"
                    lis.append(f'<li><label><input type="checkbox" data-key="{key}">{inline(label)}</label></li>')
                out.append('<ul class="checks">' + "".join(lis) + "</ul>")
                continue
            lis = []
            for first, rest in items:
                if any(LIST_RE.match(r) for r in rest):
                    dedent = min(len(r) - len(r.lstrip()) for r in rest)
                    lis.append(f"<li>{inline(first)}{md(chr(10).join(r[dedent:] for r in rest), h_base)}</li>")
                else:
                    lis.append("<li>" + inline(" ".join([first] + [r.strip() for r in rest])) + "</li>")
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(lis) + f"</{tag}>")
            continue
        buf = []
        while (i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,6}\s|```|\s*\|)", lines[i])
               and not top_list(lines[i])):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")
    return "\n".join(out)


def is_example(s: str, line: str) -> bool:
    """Docstring lines that are code-like: sample input/output, schemas, endpoints."""
    return bool(
        line.startswith("    ")
        or s[0] in "[{" or s[0].isdigit()
        or (s[0] in "(\"'" and "->" in s)
        or re.match(r"^[\w.]+\s*=(?!=)", s)
        or re.match(r"^\w+\(", s)
        or re.match(r"^(GET|POST|PUT|PATCH|DELETE)\s+/", s)
        or re.match(r"^(WebSocket\s+wss?://|(client|server)\s+->)", s)
        or ("->" in s and re.search(r"[\[{\"]", s)))


def plain_block(body: str) -> str:
    """Docstring text: '* ' lines become a list, example lines (with ->, =, brackets) an example block."""
    blocks: list[tuple[str, list[str]]] = []  # (kind, lines)

    def push(kind: str, text: str):
        if blocks and blocks[-1][0] == kind:
            blocks[-1][1].append(text)
        else:
            blocks.append((kind, [text]))

    for raw in body.splitlines():
        line = raw.rstrip()
        s = line.strip()
        if not s:
            blocks.append(("gap", []))
        elif s.startswith("* "):
            push("ul", s[2:])
        elif re.match(r"^\d+\.\s", s) and not line.startswith(" "):
            push("ol", re.sub(r"^\d+\.\s+", "", s))
        elif blocks and blocks[-1][0] in ("ul", "ol") and line.startswith("  "):
            blocks[-1][1][-1] += " " + s
        elif is_example(s, line):
            push("ex", line)
        else:
            push("p", s)
    out = []
    for kind, ls in blocks:
        if kind == "p":
            out.append(f"<p>{inline(' '.join(ls))}</p>")
        elif kind in ("ul", "ol"):
            out.append(f"<{kind}>" + "".join(f"<li>{inline(x)}</li>" for x in ls) + f"</{kind}>")
        elif kind == "ex":
            pad = min(len(x) - len(x.lstrip()) for x in ls)
            out.append(f'<pre class="ex"><code>{esc(chr(10).join(x[pad:] for x in ls))}</code></pre>')
    return "\n".join(out)


# ---------------------------------------------------------------- page parts
def head(title: str, desc: str, css_href: str | None, inline_css: str = "") -> str:
    css = f'<link rel="stylesheet" href="{css_href}">' if css_href else f"<style>{inline_css}</style>"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
{css}
</head>"""


def spines(n: int = 9) -> str:
    return '<div class="spines" aria-hidden="true">' + "".join(
        f'<span style="background:{HUES[i % 12]}"></span>' for i in range(n)) + "</div>"


def chip(text: str) -> str:
    return f'<span class="chip">{esc(text)}</span>'


def watch(href: str, text: str) -> str:
    return f'<a class="watch" href="{esc(href)}">{esc(text)}</a>'


def gh(path: str) -> str:
    return f"{REPO}/blob/main/{path}"


def anchor_of(item: dict) -> str:
    return item["id"].split("-", 1)[1]


def question_header(item: dict, extra_chips: list[str] | None = None) -> str:
    anchor = anchor_of(item)
    chips = [chip(item["topic"])] if item.get("topic") else []
    chips += extra_chips or []
    chips.append(f'<a class="chip" href="{gh(item["path"])}">source file</a>')
    src = f'<p class="answer-note"><b>Reported in:</b> {inline(item["source"])}</p>' if item.get("source") else ""
    return (f'<h3><span class="qn">{esc(item["num"])}</span><a class="self" href="#{anchor}">{inline(item["title"])}</a></h3>'
            f'<div class="qmeta">{"".join(chips)}</div>{src}')


def render_doc(parts: list[dict]) -> str:
    out = []
    for p in parts:
        if p["h"]:
            out.append(f'<div class="qk">{esc(p["h"])}</div>')
        if p["body"]:
            out.append(plain_block(p["body"]))
    return "\n".join(out)


def render_code_item(item: dict) -> str:
    py, sql = item.get("python"), item.get("sql")
    langs = [chip("Python")] * bool(py) + [chip("SQL")] * bool(sql)
    out = [f'<article class="qa" id="{anchor_of(item)}">', question_header(item, langs)]
    if py:
        out.append(render_doc(py["doc"]))
    if sql:
        if py:
            out.append('<div class="qk">SQL version</div>')
        out.append(md(sql["md"], h_base=4))
    if py:
        rel = item["path"].split("/", 2)[2]
        hint = f'Solution. Run it with <code>python3 {esc(rel)}</code>; the tests print <code>ok</code>.'
        out.append(code_card(py["solution"], "python", "Python", hint,
                             extra=code_details(py["tests"], "python", "Show the tests")))
    if sql:
        check = {"ordered": "Row order matters.", "unordered": "Row order doesn't matter.",
                 "none": "The output is random, so there is no single expected result."}.get(sql["check"], "")
        out.append(code_card(sql["solution"], "sql", "SQL",
                             f'Solution in PostgreSQL, tested on the <a href="#sql-schema">seed data</a>. {check}'))
        if sql["alts"]:
            out.append(code_card(sql["alts"], "sql", "Also", "Alternatives and follow-ups.", alt=True))
    if item.get("refs"):
        out.append('<div class="qk">Read in SQL for Interviews</div><div class="watchrow">'
                   + "".join(watch(r["url"], r["label"]) for r in item["refs"]) + "</div>")
    out.append("</article>")
    return "\n".join(out)


def render_watch(text: str) -> str:
    rows: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("* ") or not rows:
            rows.append(s.lstrip("* ").strip())
        else:
            rows[-1] += " " + s
    out = ['<div class="qk">What to watch / read</div>']
    for row in rows:
        who = row.split(" — ", 1)[0]
        links = re.findall(r"\[([^\]]+)\]\(([^)\s]+)\)", row)
        out.append(f'<p class="answer-note"><b>{esc(who)}</b></p><div class="watchrow">'
                   + "".join(watch(u, t) for t, u in links) + "</div>")
    return "\n".join(out)


def render_md_item(item: dict) -> str:
    out = [f'<article class="qa" id="{anchor_of(item)}">', question_header(item), md(item["md"], h_base=4)]
    if item.get("watch"):
        out.append(render_watch(item["watch"]))
    out.append("</article>")
    return "\n".join(out)


def readme_sections(text: str) -> dict[str, str]:
    parts = re.split(r"^## ", text, flags=re.M)
    sections = {"_intro": parts[0]}
    for p in parts[1:]:
        title, _, body = p.partition("\n")
        sections[title.strip()] = body.strip()
    return sections


def section_starting(sections: dict[str, str], prefix: str) -> str:
    return next((v for k, v in sections.items() if k.startswith(prefix)), "")


# ---------------------------------------------------------------- company page
def company_page(c: dict, standalone_css: str = "", standalone_js: str = "") -> str:
    slug = c["slug"]
    secs = {s["id"]: s for s in c["sections"]}
    readme = readme_sections(c.get("overview", ""))
    chapters: list[dict] = []

    def add(cid: str, label: str, title: str, items: list[dict], body: str, intro: str = ""):
        chapters.append({"id": cid, "label": label, "title": title, "items": items, "body": body, "intro": intro})

    prep = section_starting(readme, "Preparation priority")
    prep_main, _, checklist = prep.partition("### Checklist")
    add("rounds", "Overview", "Rounds and how to prepare", [],
        md("## Interview rounds reported\n" + section_starting(readme, "Interview rounds"), 3)
        + md("## What could not be verified\n" + section_starting(readme, "What could not be verified"), 3)
        + md("## What to focus on\n" + prep_main, 3))

    if "dsa" in secs:
        items = secs["dsa"]["items"]
        add("dsa", "Coding", "Coding / DSA questions", items, "\n".join(map(render_code_item, items)),
            "<p>Each question starts with where it was reported, then the problem, the approach, its complexity, "
            "a Python solution and the tests that check it. Every file in <code>dsa/</code> runs on its own and "
            "prints <code>ok</code>.</p>")
    if "sql" in secs:
        items = secs["sql"]["items"]
        schema = c.get("schema", "")
        intro = ("<p>Every query is PostgreSQL and was run against the seed data below. Each question links to the "
                 'matching section of <a href="https://coderraj07.github.io/sql_for_interviews/">SQL for Interviews</a>. '
                 "Q1–Q16 are the questions listed for Smartsheet; Q17–Q22 are DataLemur's Smartsheet-themed practice "
                 "set (company-flavoured, not candidate reports).</p>")
        if schema:
            intro += (f'<div id="sql-schema">' + code_card(
                schema, "sql", "Schema", "Tables and seed data shared by every SQL question (<code>sql/schema.sql</code>).")
                + "</div>")
        add("sql", "SQL", "SQL questions", items, "\n".join(map(render_code_item, items)), intro)
    if "hld" in secs:
        items = secs["hld"]["items"]
        add("hld", "System design", "System design (HLD)", items, "\n".join(map(render_md_item, items)),
            "<p>Each design lists the follow-ups the interviewer asked and answers every one, in interview order: "
            "requirements, estimates, API, data model, architecture, deep dives, trade-offs. Each ends with what to "
            'watch on <a href="https://www.youtube.com/@hello_interview">Hello Interview</a> and '
            '<a href="https://www.youtube.com/@ShowOffer">ShowOffer</a>, and the matching lesson in '
            '<a href="https://coderraj07.github.io/system-design-notes/">System Design Notes</a>.</p>')
    if "lld" in secs:
        items = secs["lld"]["items"]
        add("lld", "Low-level design", "Low-level design (LLD)", items, "\n".join(map(render_code_item, items)),
            "<p>Class designs in Python: the design notes first, then the code and its tests.</p>")
    if "cs" in secs:
        items = secs["cs"]["items"]
        add("cs", "Fundamentals", "CS fundamentals", items, "\n".join(map(render_md_item, items)),
            "<p>C25 and C26 were reported word for word. The SDE-2 technical round also had three or four "
            "fundamentals questions and a Docker question whose wording was never published; C1–C24 cover those "
            "areas. C27–C29 are DataLemur's conceptual SQL questions.</p>")
    behav = secs.get("behavioural", {"items": []})["items"]
    b_items = [i for i in behav if i["num"].startswith("B")]
    a_items = [i for i in behav if i["num"].startswith("A")]
    if b_items:
        add("behavioural", "Behavioural", "Behavioural and hiring-manager questions", b_items,
            "\n".join(map(render_md_item, b_items)),
            "<p>STAR outlines to fill with your own stories. Keep the numbers ready and label each one as measured "
            "or estimated.</p>")
    if a_items:
        add("ai", "AI", "AI questions", a_items, "\n".join(map(render_md_item, a_items)),
            "<p>A1–A3 were reported on Glassdoor in November 2026; A4–A6 are the likely follow-ups.</p>")
    if checklist.strip():
        add("checklist", "Checklist", "Preparation checklist", [],
            md(checklist, 4, check_key=slug) + '<p class="answer-note">Ticks are saved in this browser.</p>')
    sources = section_starting(readme, "Sources")
    refs = section_starting(readme, "Study references")
    add("sources", "Sources", "Sources and references", [],
        md(sources, 3) + md("## Study references\n" + refs, 3))

    total = sum(len(s["items"]) for s in c["sections"])
    counts = [f'{len(secs[k]["items"])} {lbl}' for k, lbl in (
        ("dsa", "DSA"), ("sql", "SQL"), ("hld", "HLD"), ("lld", "LLD"), ("cs", "CS"),
        ("behavioural", "behavioural + AI")) if k in secs]
    css_href = None if standalone_css else "../../assets/style.css"
    home = SITE if standalone_css else "../../index.html"
    intro = re.sub(r"^# .*\n", "", readme.get("_intro", "")).strip()
    lede = " ".join(intro.split("\n\n")[0].split())

    toc = []
    for n, ch in enumerate(chapters, 1):
        sub = ""
        if ch["items"]:
            sub = "<ol>" + "".join(
                f'<li><a href="#{anchor_of(i)}"><span class="n">{esc(i["num"])}</span>{inline(i["title"])}</a></li>'
                for i in ch["items"]) + "</ol>"
        toc.append(f'<li style="--hue:{HUES[(n - 1) % 12]}"><a href="#{ch["id"]}"><span class="n">{n:02d}</span>'
                   f'{esc(ch["title"])}</a>{sub}</li>')

    body = []
    for n, ch in enumerate(chapters, 1):
        learn = ""
        if ch["items"]:
            learn = ('<div class="learn"><b>Questions in this chapter</b><ol class="qlist">' + "".join(
                f'<li><a href="#{anchor_of(i)}"><span class="n">{esc(i["num"])}</span><span>{inline(i["title"])}</span></a></li>'
                for i in ch["items"]) + "</ol></div>")
        label = esc(ch["label"]) + (f" · {len(ch['items'])} questions" if ch["items"] else "")
        body.append(f'''<section class="chapter" id="{ch["id"]}" style="--hue:{HUES[(n - 1) % 12]}">
  <div class="ch-head"><div class="ch-num">{n:02d}</div><div class="ch-label">{label}</div><h2>{esc(ch["title"])}</h2></div>
  <div class="ch-bar"></div>
  {learn}
  {ch["intro"]}
  {ch["body"]}
</section>''')

    script = f"<script>{standalone_js}</script>" if standalone_js else '<script src="../../assets/site.js"></script>'
    return f"""{head(f"{c['name']} interview questions · SDE Sheets",
                     f"{c['name']} {c.get('role', '')} interview questions with worked solutions.", css_href, standalone_css)}
<body style="--hue:var(--c4)">

<div class="topbar">
  <a class="home" href="{home}">SDE Sheets</a>
  <div class="crumbs"><a href="{home}">Companies</a><span>/</span>{esc(c['name'])}</div>
  <button class="theme" type="button">☾ Dark</button>
</div>

<header class="cover">
  {spines()}
  <div class="kicker">Company sheet · {esc(c.get('role', ''))} · updated {esc(c.get('updated', ''))}</div>
  <h1>{esc(c['name'])} <em>interview questions</em></h1>
  <p class="lede">{inline(lede)}</p>
  <div class="meta">{chip(f"{total} questions")}{"".join(chip(x) for x in counts)}</div>
</header>

<div class="wrap">
<nav class="toc" aria-label="Contents">
  <details open>
    <summary>Contents</summary>
    <ol>
      {"".join(toc)}
    </ol>
  </details>
</nav>
<main>
{"".join(body)}
<nav class="pager" aria-label="More">
  <a class="prev" href="{home}"><small>← All companies</small><b>SDE Sheets</b></a>
  <a class="next" href="{REPO}/tree/main/companies/{slug}"><small>Source files →</small><b>{esc(c['name'])} on GitHub</b></a>
</nav>
</main>
</div>

<footer>Questions gathered from public candidate reports (Glassdoor, LeetCode Discuss, Interview Query, UIRound,
2daysbeforeinterview). Solutions are written for this sheet. <a href="{home}">Back to all companies</a>.</footer>
{script}
</body>
</html>
"""


# ---------------------------------------------------------------- home page
SHORT = {"dsa": "DSA", "sql": "SQL", "hld": "HLD", "lld": "LLD", "cs": "CS", "behavioural": "behavioural + AI"}


def home_page(companies: list[dict]) -> str:
    cards = []
    for n, c in enumerate(companies):
        foot = "".join(chip(f"{len(s['items'])} {SHORT.get(s['id'], s['id'])}") for s in c["sections"])
        cards.append(f'''<a class="card big" href="companies/{c["slug"]}/index.html" style="--hue:{HUES[(n + 3) % 12]}">
      <span class="cn">{n + 1}</span>
      <span class="ck">{esc(c.get("role", ""))} · updated {esc(c.get("updated", ""))}</span>
      <h3>{esc(c["name"])}</h3>
      <p>{inline(c.get("summary", ""))}</p>
      <span class="foot">{foot}</span>
    </a>''')
    total = sum(len(s["items"]) for c in companies for s in c["sections"])
    word = "company" if len(companies) == 1 else "companies"
    return f"""{head("SDE Sheets", "Company-wise software engineering interview questions with worked solutions.", "assets/style.css")}
<body style="--hue:var(--c4)">

<div class="topbar">
  <a class="home" href="index.html">SDE Sheets</a>
  <div class="crumbs">Companies</div>
  <button class="theme" type="button">☾ Dark</button>
</div>

<header class="cover">
  {spines(12)}
  <div class="kicker">Interview sheets · {len(companies)} {word} · {total} questions</div>
  <h1>Interview questions, <em>company by company</em></h1>
  <p class="lede">Pick a company. Its page has every question candidates reported, round by round, with a worked
  answer for each: Python solutions with tests, PostgreSQL queries run on real seed data, and system designs with
  what to watch next.</p>
  <div class="meta">{chip("Coding / DSA")}{chip("SQL")}{chip("System design")}{chip("Low-level design")}{chip("CS fundamentals")}{chip("Behavioural + AI")}</div>
</header>

<div class="shelf">
  <h2 id="companies">Companies</h2>
  <p>One page per company. Every question shows the problem, the approach and the full solution.</p>
  <div class="cards">
    {"".join(cards)}
  </div>

  <h2 id="how">What each company page contains</h2>
  <div class="skip">
    <div style="--hue:var(--c1)"><h4>Coding / DSA</h4><p>The problem, the approach and its complexity, then the Python solution and the tests that check it.</p></div>
    <div style="--hue:var(--c2)"><h4>SQL</h4><p>The problem, the approach, the PostgreSQL query tested on the page's seed data, alternatives, and the matching section of SQL for Interviews.</p></div>
    <div style="--hue:var(--c3)"><h4>System design</h4><p>Every follow-up the interviewer asked, answered in interview order, then what to watch on Hello Interview and ShowOffer and which System Design Notes lesson to read.</p></div>
    <div style="--hue:var(--c4)"><h4>LLD, CS fundamentals, behavioural and AI</h4><p>Class designs with tests, short model answers, and STAR outlines to fill with your own stories.</p></div>
  </div>

  <h2 id="refs">Study references</h2>
  <div class="cards">
    <a class="card" href="https://coderraj07.github.io/system-design-notes/" style="--hue:var(--c6)"><span class="ck">System design</span><h3>System Design Notes</h3><p>50 lessons and 63 solved HLD Arena problems.</p></a>
    <a class="card" href="https://coderraj07.github.io/sql_for_interviews/" style="--hue:var(--c9)"><span class="ck">SQL</span><h3>SQL for Interviews</h3><p>Window functions, joins, CTEs and the classic interview queries.</p></a>
    <a class="card" href="https://www.youtube.com/@hello_interview" style="--hue:var(--c1)"><span class="ck">YouTube</span><h3>Hello Interview</h3><p>System design walkthroughs, with written breakdowns on hellointerview.com.</p></a>
    <a class="card" href="https://www.youtube.com/@ShowOffer" style="--hue:var(--c7)"><span class="ck">YouTube</span><h3>ShowOffer</h3><p>Mock interviews and system design practice.</p></a>
  </div>
</div>

<footer>To add a company, copy <code>companies/smartsheet/</code>, replace its files and run <code>python3 tools/build.py</code>.
<a href="{REPO}">Source on GitHub</a>.</footer>
<script src="assets/site.js"></script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--standalone", help="company slug: write one self-contained page to --out")
    ap.add_argument("--out")
    ap.add_argument("--artifact", action="store_true", help="with --standalone: strip the document skeleton")
    args = ap.parse_args()
    folders = sorted(p for p in (ROOT / "companies").iterdir() if (p / "company.json").exists())
    companies = [build_company(p) for p in folders]
    if args.standalone:
        c = next(c for c in companies if c["slug"] == args.standalone)
        page = company_page(c, (ROOT / "assets/style.css").read_text(), (ROOT / "assets/site.js").read_text())
        if args.artifact:  # Claude artifact: the host adds the document skeleton
            for tag in ("<!doctype html>", '<html lang="en">', "<head>", "</head>", "</body>", "</html>"):
                page = page.replace(tag, "")
            page = page.replace('<body style="--hue:var(--c4)">',
                                '<meta name="claude:viewport-fit-sides" content="cover">\n<style>body{--hue:var(--c4)}</style>')
            page = page.replace(f"<title>{esc(c['name'])} interview questions · SDE Sheets</title>",
                                f"<title>{esc(c['name'])} Interview questions</title>")
        Path(args.out).write_text(page)
        print(f"wrote {args.out} ({len(page) // 1024} KB)")
        return
    (ROOT / "index.html").write_text(home_page(companies))
    for c in companies:
        out = ROOT / "companies" / c["slug"] / "index.html"
        out.write_text(company_page(c))
        print(f"wrote {out.relative_to(ROOT)} ({len(out.read_text()) // 1024} KB)")
    print("wrote index.html")


if __name__ == "__main__":
    main()
