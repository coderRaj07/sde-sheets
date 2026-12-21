# Smartsheet — SDE / SDE-2 interview sheet

Research snapshot: **21 December 2026**. Built from candidate reports on Glassdoor, LeetCode
Discuss, Interview Query, UIRound and 2daysbeforeinterview (2025–2026 reports, plus older ones
where useful). Questions that candidates **reported** are kept separate from **preparation**
questions; each file says which it is.

| Section | Count | Folder | Solutions |
|---|---|---|---|
| Coding / DSA | 15 | [dsa/](dsa/) | Python (runnable, with tests); Q15 also SQL |
| SQL | 16 | [sql/](sql/) | PostgreSQL, tested on the seed data in [sql/schema.sql](sql/schema.sql); Q16 also Python |
| System design (HLD) | 8 | [hld/hld.md](hld/hld.md) | Answer outline + every follow-up + what to watch |
| Low-level design (LLD) | 5 | [lld/](lld/) | Python classes (runnable, with tests) |
| CS fundamentals | 24 | [cs/cs.md](cs/cs.md) | Short model answers |
| Behavioural + AI | 22 | [behavioural/behavioural.md](behavioural/behavioural.md) | STAR outlines |

Run everything locally:

```bash
for f in dsa/*.py sql/*.py lld/*.py; do python3 "$f"; done
psql -d interview -f sql/schema.sql && psql -d interview -f sql/q07_longest_streaks.sql
```

## Interview rounds reported

| Round | What candidates reported |
|---|---|
| HR screening | Background, experience, expectations |
| Hiring manager | Projects, technical decisions, leadership |
| Coding 1 | DSA / LeetCode-style problem |
| Coding 2 | Another coding problem or technical assessment |
| System design | HLD, database design, scalability |
| Technical loop | SQL, Docker, CS fundamentals |
| Culture fit | Behavioural and situational questions |

Not every candidate gets every round:

* **SDE-2, August 2025:** HR, assessment, hiring manager, senior engineer technical round (medium SQL, a Docker question, medium DSA, 3–4 CS fundamentals), principal engineer HLD.
* **Senior Engineer, November 2025:** coding, system design, Director-level hiring manager round.
* **Senior Engineer, February 2026:** DSA, two system-design exercises (live chat, Playo-like booking), hiring manager, aptitude assessment.
* **Senior Engineer, June 2025 (Bangalore):** HR, hiring manager, coding (group anagrams), system design (cloud resource scheduler).
* **Software Engineer, November 2026:** hiring manager, programming, system design (form submission + file upload), culture fit; AI-usage questions.

## Sources (first-hand reports)

* Glassdoor — [all Smartsheet interview reports](https://www.glassdoor.com/Interview/Smartsheet-Interview-Questions-E438753.htm) · [Software Engineer reports](https://www.glassdoor.sg/Interview/Smartsheet-Software-Engineer-Interview-Questions-EI_IE438753.0%2C10_KO11%2C28.htm)
* LeetCode Discuss — [Senior SWE, Bangalore, June 2025](https://leetcode.com/discuss/post/6968675/) · [Senior SWE, November 2025](https://leetcode.com/discuss/post/7326284/smartsheet-senior-software-engineer-bang-w0pk/) · [Senior SWE, February 2026](https://leetcode.com/discuss/post/7550997/) · [Onsite — matrix balloon problem](https://leetcode.com/discuss/post/1117988/smartsheet-onsite/)
* Collections — [Interview Query](https://www.interviewquery.com/guides/smartsheet-software-engineer) · [UIRound](https://uiround.com/companies/smartsheet) · [2daysbeforeinterview](https://2daysbeforeinterview.com/companies/smartsheet)

Glassdoor content is partly login-gated and LeetCode Discuss is not fully searchable, so this is
the set of questions that could be substantiated, not every question ever asked. The SQL list
comes from a Smartsheet question collection and is not all independently verified as asked.

## Study references used in this sheet

* SQL — [sql_for_interviews](https://coderraj07.github.io/sql_for_interviews/) (linked per question)
* System design — [system-design-notes](https://coderraj07.github.io/system-design-notes/) · [Hello Interview](https://www.youtube.com/@hello_interview) ([written breakdowns](https://www.hellointerview.com/learn/system-design/problem-breakdowns/overview)) · [ShowOffer](https://www.youtube.com/@ShowOffer)

## Preparation priority (backend: Python, Node.js/NestJS, PostgreSQL, Redis, AWS, Temporal)

Don't grind 100 random LeetCode problems. Prioritise medium DSA, two strong HLD exercises
(H4 scheduler and H5 spreadsheet fit your background best), SQL window functions, and a deep
explanation of your own backend projects.

### Checklist

**DSA**
- [ ] Group Anagrams
- [ ] Combination Sum I and II
- [ ] Roman to Integer
- [ ] Climbing Stairs
- [ ] Tree traversal / DFS / BFS
- [ ] Matrix flood fill + gravity
- [ ] Merge Sorted Lists

**System design**
- [ ] Real-time chat application
- [ ] Multi-user spreadsheet
- [ ] Cloud resource scheduler
- [ ] Outage detection system
- [ ] Playo / sports booking application
- [ ] Form submission + file upload

**Database**
- [ ] Second-highest salary and top N queries
- [ ] Window functions and ranking
- [ ] Indexes and query optimization
- [ ] Transactions and isolation levels
- [ ] Concurrency and database locking

**Backend / CS**
- [ ] Docker fundamentals
- [ ] Threads, processes and concurrency
- [ ] TCP, HTTP and WebSockets
- [ ] Idempotency and distributed retries
- [ ] Caching, rate limiting and circuit breakers

**Behavioural**
- [ ] Explain your most challenging project
- [ ] Production incident and resolution
- [ ] Technical decision and trade-offs
- [ ] Conflict resolution
- [ ] Using AI in development
