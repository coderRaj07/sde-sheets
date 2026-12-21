# SDE Sheets

Company-wise software-engineering interview sheets: the questions candidates actually reported,
with worked solutions you can read, run and practise.

**Site:** https://coderraj07.github.io/sde-sheets/ — the home page lists companies; each company has one page
(`companies/<company>/index.html`) with chapters for DSA, SQL, system design, LLD, CS fundamentals, behavioural
and AI. Every question shows the problem, the approach and the full solution inline.

| Company | Role | DSA | SQL | HLD | LLD | CS | Behavioural + AI |
|---|---|---|---|---|---|---|---|
| [Smartsheet](companies/smartsheet/) | SDE / SDE-2 / Senior | 23 | 22 | 10 | 7 | 29 | 26 |

## Layout

```
companies/<company>/
  company.json          name, role, last updated, one-line summary
  README.md             rounds, sources, preparation priority, checklist
  dsa/qNN_<slug>.py     question (docstring) + Python solution + tests (__main__)
  dsa/qNN_<slug>.sql    optional SQL version of the same question
  sql/schema.sql        tables + seed data shared by every SQL question
  sql/qNN_<slug>.sql    question header (-- comments) + PostgreSQL solution
  sql/qNN_<slug>.py     optional Python version of the same question
  hld/hld.md            one "## H<n>." section per design question, ending in "What to watch / read"
  lld/lNN_<slug>.py     design notes (docstring) + Python classes + tests
  cs/cs.md              one "## C<n>." section per fundamentals question
  behavioural/behavioural.md   "## B<n>." behavioural and "## A<n>." AI questions
  index.html            the company page (generated)
assets/style.css        shared look (same design as System Design Notes)
assets/site.js          theme toggle, contents highlight, copy buttons, checklist
tools/parse.py          reads the company files
tools/build.py          writes index.html and companies/*/index.html (standard library only)
```

### File conventions

* **Python** — module docstring = question, approach, complexity (first line `Qn. Title  —  topic`).
  Everything above `if __name__ == "__main__":` is the solution; the block itself is the test suite.
  `python3 file.py` must print `... ok`.
* **SQL** — header lines start with `-- `: `# Qn. Title`, then `topic:`, `source:`,
  `check: ordered | unordered | none`, any number of `ref: Label | URL`, then markdown.
  The reference solution follows `-- @solution`; alternatives follow `-- @alt`.
* **Markdown sections** — `## <id>. Title`, then `topic:` and `source:` lines, then markdown.
  HLD sections end with `### What to watch / read` (Hello Interview, ShowOffer, system-design-notes).

## Add a company

1. Copy `companies/smartsheet/` to `companies/<new>/`, edit `company.json`, replace the files.
2. Check solutions: `for f in companies/<new>/{dsa,sql,lld}/*.py; do python3 "$f"; done`
   and run the SQL files against `schema.sql` in Postgres.
3. Rebuild the pages: `python3 tools/build.py` and commit the generated `index.html` files.
