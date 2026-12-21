#!/usr/bin/env python3
"""Build the SDE Sheets page from companies/*.

    python3 tools/build.py                                   # index.html, all companies
    python3 tools/build.py --company smartsheet --title "Smartsheet Interview questions" \
        --out /tmp/smartsheet.html --no-run                  # single-company standalone page

The page is one self-contained HTML file: data, CSS and JS are inlined; libraries come from
cdnjs / jsDelivr.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "tools" / "template.html"
CM_CSS = ROOT / "tools" / "vendor" / "codemirror.min.css"

# functions that stay complete in the practice starter (test helpers, brute-force oracles)
HELPERS = {"build", "to_list", "closest_sat_scores_bruteforce", "_null"}

SECTIONS = [
    ("dsa", "Coding / DSA", "files"),
    ("sql", "SQL", "files"),
    ("hld", "System design", "md"),
    ("lld", "Low-level design", "files"),
    ("cs", "CS fundamentals", "md"),
    ("behavioural", "Behavioural + AI", "md"),
]


# ---------------------------------------------------------------- python files
class Stubber(ast.NodeTransformer):
    def visit_FunctionDef(self, node: ast.FunctionDef):
        if node.name in HELPERS:
            return None  # helpers come from the reference at run time
        body: list[ast.stmt] = []
        doc = ast.get_docstring(node)
        if doc:
            body.append(ast.Expr(ast.Constant(doc)))
        body.append(ast.parse('raise NotImplementedError("__STUB__")').body[0])
        node.body = body
        return node

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node: ast.ClassDef):
        if node.name in HELPERS:
            return None
        self.generic_visit(node)
        return node


def doc_parts(text: str) -> list[dict]:
    """Split a docstring into [{"h": heading, "body": dedented text}] on unindented lines."""
    parts: list[dict] = []
    for line in text.splitlines():
        if line and not line[0].isspace():
            head, sep, inline = line.partition(":") if re.match(r"^[A-Z][\w /()+-]{0,40}:\s", line) else (line, "", "")
            parts.append({"h": head.strip(), "body": inline.strip()})
        else:
            if not parts:
                parts.append({"h": "", "body": ""})
            parts[-1]["body"] += ("\n" if parts[-1]["body"] else "") + line
    for p in parts:
        p["body"] = textwrap.dedent(p["body"]).strip("\n")
    return parts


def parse_python(path: Path) -> dict:
    src = path.read_text()
    tree = ast.parse(src)
    lines = src.splitlines()
    doc = ast.get_docstring(tree) or ""
    main = next((n for n in tree.body if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test)), None)
    first_code = tree.body[1].lineno if isinstance(tree.body[0], ast.Expr) and len(tree.body) > 1 else 1
    end = (main.lineno - 1) if main else len(lines)
    solution = "\n".join(lines[first_code - 1:end]).strip() + "\n"
    tests = ""
    if main:
        tests = textwrap.dedent("\n".join(lines[main.body[0].lineno - 1:main.end_lineno])) + "\n"
    stub_tree = ast.parse(solution)
    stub_tree = Stubber().visit(stub_tree)
    present = sorted(h for h in HELPERS if re.search(r"\b(def|class) " + h + r"\b", solution))
    helper_note = f"# Test helpers ({', '.join(present)}) are provided.\n" if present else ""
    starter = (
        "# Implement the functions below, then press Run.\n"
        "# Anything you leave as NotImplementedError falls back to the reference\n"
        "# solution so the tests can still run; only your own code counts.\n"
        + helper_note + "\n" + ast.unparse(stub_tree) + "\n"
    )
    first, _, rest = doc.partition("\n\n")
    head_lines, src_lines = [], []
    for line in first.splitlines():
        (src_lines if re.match(r"^(Reported|Source):", line) or src_lines else head_lines).append(line)
    title_line = " ".join(" ".join(head_lines).split())
    rest = "\n".join(src_lines) + ("\n\n" + rest if rest else "")
    title, topic = title_line, ""
    if " — " in title_line:
        title, topic = (s.strip() for s in title_line.rsplit(" — ", 1))
    source = ""
    m = re.search(r"^(Reported|Source):\s*(.+?)(?:\n\n|\Z)", rest, re.M | re.S)
    if m:
        source = " ".join(m.group(2).split())
        rest = rest.replace(m.group(0), "", 1)
    return {"title": title.strip(), "topic": topic, "source": source,
            "doc": doc_parts(textwrap.dedent(rest).strip()), "solution": solution,
            "starter": starter, "tests": tests}


# ---------------------------------------------------------------- sql files
def parse_sql(path: Path) -> dict:
    text = path.read_text()
    head, _, body = text.partition("-- @solution")
    solution, _, alts = body.partition("-- @alt")
    meta = {"title": "", "topic": "", "source": "", "check": "unordered", "refs": []}
    md_lines = []
    for raw in head.splitlines():
        line = raw[3:] if raw.startswith("-- ") else raw[2:] if raw.startswith("--") else raw
        if line.startswith("# ") and not meta["title"]:
            meta["title"] = line[2:].strip()
        elif re.match(r"^(topic|source|check):", line):
            k, v = line.split(":", 1)
            meta[k] = v.strip()
        elif line.startswith("ref:"):
            label, _, url = line[4:].partition("|")
            meta["refs"].append({"label": label.strip(), "url": url.strip()})
        else:
            md_lines.append(line)
    meta["md"] = "\n".join(md_lines).strip()
    meta["solution"] = solution.strip() + "\n"
    meta["alts"] = alts.strip()
    meta["starter"] = "-- Write your query, then press Run.\n-- Tables are listed under the editor.\n\nSELECT 1;\n"
    return meta


def split_title(title: str) -> tuple[str, str]:
    m = re.match(r"^([A-Z]?\d+)\.\s*(.+)$", title)
    return (m.group(1), m.group(2)) if m else ("", title)


def file_items(folder: Path, company: str, section: str) -> list[dict]:
    groups: dict[str, dict] = {}
    for path in sorted(folder.glob("*")):
        if path.suffix not in (".py", ".sql") or path.name == "schema.sql":
            continue
        g = groups.setdefault(path.stem, {"files": {}})
        g["files"][path.suffix] = path
    items = []
    for stem, g in groups.items():
        py = parse_python(g["files"][".py"]) if ".py" in g["files"] else None
        sql = parse_sql(g["files"][".sql"]) if ".sql" in g["files"] else None
        primary = py or sql
        num, title = split_title(primary["title"])
        if py and sql:
            title = re.sub(r"\s*\((SQL|Python) version.*?\)$", "", title)
            title = re.sub(r"\s*\(SQL version\)$", "", title)
        item = {"id": f"{company}-{section}-{stem.split('_')[0]}", "num": num, "title": title,
                "topic": (sql["topic"] if sql and section == "sql" else primary["topic"]), "source": primary["source"],
                "path": str(g["files"].get(".py", g["files"].get(".sql")).relative_to(ROOT))}
        if py:
            item["python"] = {k: py[k] for k in ("doc", "solution", "starter", "tests")}
        if sql:
            item["sql"] = {k: sql[k] for k in ("md", "solution", "alts", "check", "starter")}
            item["refs"] = sql["refs"]
        items.append(item)
    return items


# ---------------------------------------------------------------- markdown files
def md_items(folder: Path, company: str, section: str) -> list[dict]:
    items = []
    for path in sorted(folder.glob("*.md")):
        if path.name == "README.md":
            continue
        chunks = re.split(r"^## ", path.read_text(), flags=re.M)[1:]
        for chunk in chunks:
            head, _, body = chunk.partition("\n")
            num, title = split_title(head.strip())
            topic = source = ""
            lines = body.splitlines()
            while lines and re.match(r"^(topic|source):", lines[0]):
                k, v = lines.pop(0).split(":", 1)
                if k == "topic":
                    topic = v.strip()
                else:
                    source = v.strip()
            md = "\n".join(lines).strip()
            watch = ""
            if "### What to watch / read" in md:
                md, watch = md.split("### What to watch / read", 1)
            items.append({"id": f"{company}-{section}-{num.lower()}", "num": num, "title": title,
                          "topic": topic, "source": source, "md": md.strip(),
                          "watch": watch.strip(), "path": str(path.relative_to(ROOT))})
    return items


def build_company(folder: Path) -> dict:
    meta = json.loads((folder / "company.json").read_text())
    slug = folder.name
    sections = []
    for key, label, kind in SECTIONS:
        sub = folder / key
        if not sub.exists():
            continue
        items = file_items(sub, slug, key) if kind == "files" else md_items(sub, slug, key)
        if items:
            sections.append({"id": key, "label": label, "items": items})
    schema = folder / "sql" / "schema.sql"
    return {"slug": slug, **meta,
            "overview": (folder / "README.md").read_text() if (folder / "README.md").exists() else "",
            "schema": schema.read_text() if schema.exists() else "",
            "sections": sections}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--company", action="append", help="limit to these company folders")
    ap.add_argument("--title", default="SDE Sheets")
    ap.add_argument("--out", default=str(ROOT / "index.html"))
    ap.add_argument("--no-run", action="store_true", help="hide in-browser runners (artifact)")
    ap.add_argument("--site-url", default="https://coderraj07.github.io/sde-sheets/")
    args = ap.parse_args()

    folders = sorted(p for p in (ROOT / "companies").iterdir() if (p / "company.json").exists())
    if args.company:
        folders = [p for p in folders if p.name in args.company]
    data = {"companies": [build_company(p) for p in folders], "runEnabled": not args.no_run,
            "siteUrl": args.site_url, "repoUrl": "https://github.com/coderRaj07/sde-sheets"}
    html = TEMPLATE.read_text()
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = (html.replace("__TITLE__", args.title)
                .replace("/*__CM_CSS__*/", CM_CSS.read_text())
                .replace("__DATA__", payload))
    if not args.no_run:  # standalone site page needs its own document skeleton
        html = ('<!doctype html>\n<html lang="en">\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n' + html)
    Path(args.out).write_text(html)
    n = sum(len(s["items"]) for c in data["companies"] for s in c["sections"])
    print(f"wrote {args.out}: {len(data['companies'])} companies, {n} questions, {len(html)//1024} KB")


if __name__ == "__main__":
    main()
