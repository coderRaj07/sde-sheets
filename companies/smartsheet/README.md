# Smartsheet — SDE / SDE-2 interview sheet

Research snapshot: **21 December 2026**. Built from candidate reports on LeetCode Discuss (read in
full), Glassdoor (search snippets only; the site blocks automated access), Interview Query,
UIRound, AmbitionBox, Blind, Prepfully and 2daysbeforeinterview, from 2020 to 2026. Every question
says where it was reported; preparation-only and practice questions are labelled as such.

| Section | Count | Folder | Solutions |
|---|---|---|---|
| Coding / DSA | 23 | [dsa/](dsa/) | Python (runnable, with tests); Q15 also SQL |
| SQL | 22 | [sql/](sql/) | PostgreSQL, tested on the seed data in [sql/schema.sql](sql/schema.sql); Q16 also Python. Q17–Q22 are DataLemur's Smartsheet-themed practice set |
| System design (HLD) | 10 | [hld/hld.md](hld/hld.md) | Answer outline + every follow-up + what to watch |
| Low-level design (LLD) | 7 | [lld/](lld/) | Python classes (runnable, with tests) |
| CS fundamentals | 29 | [cs/cs.md](cs/cs.md) | Short model answers |
| Behavioural + AI | 26 | [behavioural/behavioural.md](behavioural/behavioural.md) | STAR outlines |

Run everything locally:

```bash
for f in dsa/*.py sql/*.py lld/*.py; do python3 "$f"; done
psql -d interview -f sql/schema.sql && psql -d interview -f sql/q07_longest_streaks.sql
```

## Interview rounds reported

| Round | What candidates reported |
|---|---|
| HR screen | 15–30 min: current project, tech stack, handling scale, pay expectations |
| Assessment | SDE-2: a cognitive and personality test ("simple maths and reasoning", not disqualifying). Senior: a short aptitude test at the end |
| Hiring manager | Projects in depth, a challenging project, leadership and situational questions (a Director for senior roles) |
| Coding | 45–60 min, LeetCode easy/medium on CoderPad; in 2025 one round asked candidates to use an AI tool and then write all test cases |
| System design | 60–70 min HLD; some loops add a separate API design round |
| Technical (SDE-2) | A past project, one medium SQL question, one Docker question, one medium DSA question, 3–4 CS fundamentals |
| Culture fit / product | Behavioural questions; a 2020 loop had a product-management round |

Reported loops, newest first:

* **Senior Software Engineer, February 2026** ([LeetCode Discuss 7550997](https://leetcode.com/discuss/post/7550997/)): HR screen → DSA (Combination Sum, then the "use each number only as often as it appears" follow-up) → system design: live-event chat → system design: Playo-like booking → hiring manager → short aptitude test. Selected.
* **Senior Software Engineer, Bangalore, November 2025** ([LeetCode Discuss 7326284](https://leetcode.com/discuss/post/7326284/smartsheet-senior-software-engineer-bang-w0pk/)): coding (Roman to Integer) → design an outage detector "like the one happened at AWS" (many follow-ups, a couple of deep dives) → Director of Engineering (scenario and leadership questions). Offer the next day.
* **SDE-2, August 2025** ([LeetCode Discuss 7065841](https://leetcode.com/discuss/post/7065841/)): HR → cognitive and personality assessment → hiring manager → senior engineer (past project, medium SQL, Docker, medium DSA, 3–4 CS fundamentals; the exact questions were never shared) → principal engineer (medium HLD).
* **Senior Software Engineer, Bangalore, June 2025** ([LeetCode Discuss 6968675](https://leetcode.com/discuss/post/6968675/)): HR (30 min) → hiring manager (70 min) → coding (60 min, Group Anagrams with an LLM tool plus all test cases) → HLD (70 min, cloud-API job scheduler). Offer.
* **Software Engineer, November 2026** (Glassdoor): hiring manager → programming → system design (form submission, then add file upload) → culture fit; AI-usage questions.
* **Senior Software Engineer, other Glassdoor reports** (dates mostly unknown): coding "return all words that occur in every book in the library" with design "a system that will build word clouds"; an API design round "a system to support 1-player and 2-player solitaire"; "an OOD diagram to represent a parking garage"; "Trees, Db design and HLD" (India); "Where can you monitor metrics?" (Edinburgh).
* **Software Engineer, other Glassdoor reports:** phone screen of 1–2 easy array and hash problems; "time complexity of hash table and binary tree operations"; a paired live coding challenge "count unique words in an array" followed by a 3-hour loop; "given a string, determine if that string exists in a matrix".
* **Onsite, 2021–2022** ([LeetCode Discuss 1117988](https://leetcode.com/discuss/post/1117988/smartsheet-onsite/)): 45-minute coding round with the balloon pop + gravity matrix problem. A hired candidate added that the onsite was mostly coding, "all mediums at best", with an LLD round like "design tic-tac-toe" and "design a data structure", plus a product-manager round; API design is "fair game" for Senior SE 1 and above.
* **Senior, May 2020** ([LeetCode Discuss 634272](https://leetcode.com/discuss/post/634272/)): phone screen "return the first character in string which is repeated" → onsite of 5: an easy string problem (follow-ups on Unicode and testing), a priority-queue problem (follow-up: data doesn't fit in memory), leadership, product management, design of "some online system where multiple user can edit excel document".

Online assessment formats reported on Glassdoor: interns — about 74 minutes with 7 multiple-choice questions and 1 LeetCode problem (one run on Hired.com), or 3 timed questions (easy, easy-medium, medium-hard) plus 20 minutes of aptitude; Bengaluru Software Engineer, August 2026 — "DSA questions from OA".

## What could not be verified

* **The tree question.** No public source names it. The only tree items reported are "Trees, Db design and HLD" (Senior SWE, India) and the hash table / binary tree complexity question (CS C25). DSA Q6 covers the most likely problems and says so.
* **The SDE-2 SQL, Docker and CS questions (August 2025).** The candidate listed the topics only and never answered requests for details.
* **Interview Query's table schemas.** Its pages block automated reading, so the statements here come from search snippets and the schemas are reconstructed; column names may differ slightly.
* **Glassdoor.** Read only through search-engine snippets; the wording is close but may not be exact, and most dates are unknown.
* **DSA Q8** (digits of an integer as characters) has no source beyond the original compilation.

## Sources (first-hand reports)

* LeetCode Discuss (read in full) — [Senior SWE, Feb 2026](https://leetcode.com/discuss/post/7550997/) · [Senior SWE, Bangalore, Nov 2025](https://leetcode.com/discuss/post/7326284/smartsheet-senior-software-engineer-bang-w0pk/) · [SDE-2, Aug 2025](https://leetcode.com/discuss/post/7065841/) · [Senior SWE, Bangalore, June 2025](https://leetcode.com/discuss/post/6968675/) · [Onsite — balloon problem, 2021](https://leetcode.com/discuss/post/1117988/smartsheet-onsite/) · [Multi-company loop incl. Smartsheet, May 2020](https://leetcode.com/discuss/post/634272/) · [Android, 2020](https://leetcode.com/discuss/post/904010/)
* Glassdoor — [all Smartsheet interview reports](https://www.glassdoor.com/Interview/Smartsheet-Interview-Questions-E438753.htm) · [Software Engineer](https://www.glassdoor.com/Interview/Smartsheet-Software-Engineer-Interview-Questions-EI_IE438753.0,10_KO11,28.htm) · [Senior Software Engineer](https://www.glassdoor.com/Interview/Smartsheet-Senior-Software-Engineer-Interview-Questions-EI_IE438753.0,10_KO11,35.htm) · [Edinburgh](https://www.glassdoor.co.uk/Interview/Smartsheet-Edinburgh-Interview-Questions-EI_IE438753.0,10_IL.11,20_IM1150.htm)
* Question banks — [Interview Query, Smartsheet Software Engineer](https://www.interviewquery.com/interview-guides/smartsheet-software-engineer) · [Prepfully](https://prepfully.com/interview-questions/smartsheet) · [DataLemur, Smartsheet SQL questions](https://datalemur.com/blog/smartsheet-sql-interview-questions) · [UIRound](https://uiround.com/companies/smartsheet) · [2daysbeforeinterview](https://2daysbeforeinterview.com/companies/smartsheet) · [AmbitionBox](https://www.ambitionbox.com/interviews/smartsheet-interview-questions)

## Study references used in this sheet

* SQL — [sql_for_interviews](https://coderraj07.github.io/sql_for_interviews/) (linked per question)
* System design — [system-design-notes](https://coderraj07.github.io/system-design-notes/) · [Hello Interview](https://www.youtube.com/@hello_interview) ([written breakdowns](https://www.hellointerview.com/learn/system-design/problem-breakdowns/overview)) · [ShowOffer](https://www.youtube.com/@ShowOffer)

## Preparation priority (backend: Python, Node.js/NestJS, PostgreSQL, Redis, AWS, Temporal)

Don't grind 100 random LeetCode problems. The reported coding questions are LeetCode easy/medium:
hashing and strings, backtracking, grids (flood fill, word search), intervals, and top-K with a
heap. Prepare two system designs deeply (H4 scheduler and H5 spreadsheet fit your background best),
SQL window functions, and a detailed walk-through of your own backend projects. Expect to use an AI
tool in a coding round and to be asked how you test its output.

### Checklist

**DSA**
- [ ] Group Anagrams (with an AI tool, then all test cases)
- [ ] Combination Sum I and II
- [ ] Roman to Integer
- [ ] Balloon pop + gravity (flood fill)
- [ ] Words common to every book; word search in a matrix
- [ ] Merge intervals and insert interval
- [ ] Top K frequent words, and the data-doesn't-fit-in-memory follow-up
- [ ] Tree traversal / DFS / BFS, right side view

**System design**
- [ ] Real-time chat for a live event
- [ ] Multi-user spreadsheet
- [ ] Cloud-API job scheduler
- [ ] Outage detector
- [ ] Playo / sports booking
- [ ] Form submission + file upload
- [ ] Word clouds; 1- and 2-player solitaire API

**Database**
- [ ] Second-highest salary and top N per group
- [ ] Window functions: RANK, ROW_NUMBER, LEAD/LAG, rolling windows
- [ ] Gaps and islands (streaks)
- [ ] Indexes and query optimization
- [ ] Transactions, isolation levels and locking

**Backend / CS**
- [ ] Docker fundamentals
- [ ] Hash table vs binary tree complexity
- [ ] Threads, processes and concurrency
- [ ] TCP, HTTP and WebSockets
- [ ] Idempotency, retries, rate limiting, circuit breakers
- [ ] Monitoring and metrics

**Behavioural**
- [ ] Your most challenging project
- [ ] A production incident and how you resolved it
- [ ] A technical decision and its trade-offs
- [ ] Conflict resolution
- [ ] A mistake and what you learned
- [ ] Using AI in development
