## B1. Tell me about yourself
topic: Behavioural · opener
Use **present → past → future** in ~90 seconds:
* **Present:** "I'm a backend engineer working on <product>, mainly Python (FastAPI) and
  Node.js/NestJS services on PostgreSQL, Redis, AWS and Temporal workflows."
* **Past highlights (2–3, with numbers):** a pipeline you built or scaled, an outage you
  root-caused, a migration you led (e.g. moving secrets/config to AWS Secrets Manager).
* **Future:** "I want to work on a collaboration product at larger scale — which is why
  Smartsheet's real-time, multi-user platform interests me."
Avoid reciting the resume line by line; end on a hook they will ask about.

## B2. Explain your current project and architecture
topic: Behavioural · project deep dive
source: every reported loop opens with it — HR screen "current project, tech stack, how they handle scale and high-traffic scenarios" (LeetCode Discuss 7550997, Feb 2026); hiring manager "work experience in detail" (6968675, June 2025)
Draw it. Structure: **what it does for users → components → data flow → your part → scale
numbers → one hard problem → what you'd change.**
Example skeleton for a workflow/ingestion platform: scheduler triggers Temporal workflows →
activities fetch from external providers (RSS, social APIs, scraping) with retries and rate
limits → normalise + score with ML/LLM → Postgres/Mongo → APIs/UI. Have numbers ready
(items/day, run latency, nodes, cost) and label each as **measured** or **estimated**.
Expect follow-ups: why Temporal vs a cron + queue, how you handle provider failures, how you
deploy (Kubernetes/Helm), how you'd scale 10×.

## B3. What is the most challenging technical problem you have solved?
topic: Behavioural · reported
source: Smartsheet hiring manager round, Senior SWE Bangalore, June 2025 (LeetCode Discuss 6968675): "challenging project"; Feb 2026 (7550997): "technical challenges and learnings"
STAR, with most time on **Action** and a measurable **Result**:
* **Situation/Task:** one paragraph — what broke or what was hard, why it mattered (users,
  revenue, SLA).
* **Action:** how you narrowed it down (logs, metrics, reproductions, hypotheses you ruled
  out), the decision you made and the trade-off, how you verified.
* **Result:** numbers + what you changed so it can't recur (tests, alerts, runbook).
Good candidates from backend work: a production outage whose real root cause was hidden
behind a misleading error class; a throughput/capacity problem; a risky data migration.

## B4. Tell me about a project you are particularly proud of
topic: Behavioural
Pick something you **owned end to end** with visible impact. Cover why it was needed, your
design choices (and one you reversed), how you got it adopted, the measurable outcome, and
what you learned. Pride should come from the outcome and the craft, not only the tech stack.

## B5. How did you handle a production issue?
topic: Behavioural · incident
Walk the incident lifecycle: **detect** (alert/user report) → **triage** (scope, severity,
communicate in the incident channel) → **mitigate first** (rollback, feature flag, failover,
re-enable affected entities) → **root cause** (timeline from logs/metrics/traces; 5 whys) →
**fix** → **prevent** (alert on the real signal, error classification, tests, runbook,
blameless postmortem). Mention how you kept stakeholders updated and what you would detect
sooner next time. Example shape: a third-party credential rotation returned 401s that the
code mislabeled, auto-disabling many feeds; you found the mislabel, fixed classification,
bulk re-enabled the feeds and added an alert on auth errors.

## B6. Tell me about a time you improved system performance
topic: Behavioural
Baseline → bottleneck → change → result, all with numbers. "p95 went from X to Y",
"CPU from 100 % pinned to 40 %", "DB load down N %". Show method: profiled/measured first
(EXPLAIN ANALYZE, flame graph, Prometheus), changed one thing at a time, verified under
realistic load, watched for regressions. Typical fixes: indexes/query rewrite, batching,
caching, connection pooling, concurrency limits, moving work async, removing N+1 calls.

## B7. How do you handle disagreements with team members?
topic: Behavioural · reported
source: Glassdoor (question page "1. How do you resolve conflicts"); hiring manager round, Feb 2026 (LeetCode Discuss 7550997): "resolving conflicts within a team"
Example in STAR: understand their reasoning first (ask, restate it), move the debate to
**data and criteria** (latency, cost, risk, time), propose a small experiment or prototype,
agree on a decision owner/deadline, then **disagree and commit** and support the outcome.
Close with the relationship outcome, not just the technical one.

## B8. Tell me about a difficult technical decision you made
topic: Behavioural · reported
source: hiring manager round, Feb 2026 (LeetCode Discuss 7550997): "decision-making in difficult situations"
Show the options (at least two real ones), the criteria, the data you gathered, the trade-off
you accepted, how you de-risked it (flag, phased rollout, reversible design) and how it turned
out — including what you'd do differently. Examples: build vs buy a provider, Temporal vs
queues, relational vs NoSQL, migrate config to a secrets manager in one shot vs gradually.

## B9. Have you ever disagreed with your manager?
topic: Behavioural
Pick a respectful, outcome-focused story: you raised a concern with evidence (risk,
estimate, user impact) privately, offered an alternative, accepted the final call, and either
your proposal was adopted or you committed fully and the team learned from the result.
Never frame the manager as wrong-headed; show judgement about when to escalate.

## B10. How do you handle competing priorities?
topic: Behavioural
Make priorities explicit: impact × urgency, deadlines, dependencies; ask the stakeholder /
manager to rank when two "P0s" collide; communicate trade-offs early ("if I do A this week,
B moves to Monday"); timebox; protect production incidents first; keep a visible list.
Give a real example with the outcome.

## B11. How do you mentor or help other developers?
topic: Behavioural · reported
source: hiring manager round, Senior SWE Bangalore, June 2025 (LeetCode Discuss 6968675): "lead and management skills … situational questions for a lead role"; Director round, Nov 2025 (7326284): "Lots of scenario and leadership based questions"
Concrete practices: pairing on the first tickets, design reviews where you ask questions
instead of dictating, writing runbooks/docs (e.g. local e2e runbooks, ingestion docs),
thorough but kind code reviews, giving people ownership of a component, sharing incident
learnings. Include one person's growth as the result.

## B12. Tell me about a failure and what you learned
topic: Behavioural
source: preparation question (Glassdoor reports "Tell me about a mistake you made" — see B18)
Own a real mistake (shipped a bug, missed an estimate, an assumption that wasn't measured).
Spend 20 % on the failure and 80 % on the response and the lasting change (tests, alerting,
"label measured vs assumed numbers", review checklist). Don't pick a fake failure.

## B13. Why do you want to join Smartsheet?
topic: Behavioural · reported
source: Glassdoor Smartsheet reviews (Edinburgh and others): "Why do you want to work at Smartsheet?"
Connect **their product** to **your experience**: Smartsheet is a collaborative work-
management platform — sheets, automations (workflows), integrations, real-time multi-user
editing and enterprise scale. Your background in workflow orchestration (Temporal),
integrations with many external APIs, scheduling and data pipelines maps directly to
automations, connectors and the data platform. Mention their AI features and enterprise
customers, and that you want larger scale and stronger engineering culture. Read their
engineering blog and recent product news before the interview and cite one specific thing.

## B14. Why are you looking for a change?
topic: Behavioural
Positive and forward-looking: bigger scale, a product used by enterprises, deeper ownership,
learning from strong engineers. Never criticise the current employer; one sentence about
what you've achieved there, then what you're looking for next.

## B15. What would you improve in your current system?
topic: Behavioural
Show senior judgement: 2–3 improvements ranked by impact with the reason they aren't done yet
(trade-offs, time): e.g. better error classification and alerting on third-party providers,
replacing polling with event-driven triggers, capacity headroom on a saturated node, secret
rotation and least-privilege IAM, more end-to-end tests. Say how you'd measure success.

## B16. Leadership, situational and culture-fit questions (as reported)
topic: Behavioural · reported
source: Glassdoor and LeetCode Discuss reports: leadership, situational and culture-fit questions; a 2020 onsite also had a "product management" round (LeetCode Discuss 634272)
Prepare one short STAR story each for: leading without authority, a deadline you could not
meet, receiving hard feedback, helping a struggling teammate, pushing back on scope, a
customer-impacting decision, learning a new technology fast. Reuse stories across questions
but change the emphasis.

## A1. How do you use AI in your day-to-day work?
topic: AI · reported
source: Glassdoor Smartsheet Software Engineer review, November 2026. Related: the June 2025 coding round asked the candidate to solve Group Anagrams with an LLM tool and then add all test cases (LeetCode Discuss 6968675)
Be specific and show judgement: coding assistant (Claude Code / Copilot) for scaffolding,
refactors, tests and reading unfamiliar code; LLMs for debugging hypotheses, log/trace
summarisation, SQL drafting, writing docs/runbooks and PR descriptions; LLMs **inside the
product** (scoring/classifying content, structured outputs via OpenRouter/OpenAI-compatible
APIs). Always: I review every diff, run tests, and never paste secrets or customer data
into tools that aren't approved.

## A2. How do you use AI in your personal life?
topic: AI · reported
Learning (explain a concept, quiz me, build study notes — e.g. system-design and SQL notes
sites), planning (travel, fitness/training plans), writing help, small personal tools and
side projects. Keep it short and genuine; end with how it makes you learn faster.

## A3. Give an example where you used AI to improve a process
topic: AI · reported
STAR with numbers: e.g. used an agent to triage a production incident across logs, DB and
provider dashboards and found the root cause in hours instead of days; or automated
pre-review of PRs with a review checklist; or generated end-to-end test harnesses and
runbooks. Mention how you verified the output and the time saved.

## A4. How do you validate code generated by an LLM?
topic: AI · follow-up preparation
Treat it like a PR from a fast junior engineer: read every line; check it against the actual
APIs/versions (hallucinated functions and parameters are common); run it; write or extend
tests, including edge cases the model skipped; static checks (types, linters, security
scanners); verify behaviour in a real environment (staging); be extra strict on auth,
concurrency, SQL, migrations and anything destructive. Small diffs, one concern at a time.

## A5. How do you test AI-generated solutions?
topic: AI · follow-up preparation
Same bar as human code: unit tests with known answers, property-based tests / brute-force
comparisons (as in this repo's DSA files), integration tests against real dependencies,
replay of production inputs. For LLM **features**: an evaluation set with expected outputs,
metrics (accuracy, precision/recall, schema validity), regression runs on prompt/model
changes, LLM-as-judge only with human-checked samples, monitoring and fallbacks in production.

## A6. How do you identify incorrect AI-generated answers?
topic: AI · follow-up preparation
Signals: confident claims without sources, APIs or flags you can't find in the docs,
code that "works" only on the happy path, numbers that aren't labelled measured vs
estimated, answers that change when you rephrase. Techniques: ask for sources and check
them, reproduce claims yourself, cross-check with a second method, test edge cases, and
ask the model to argue against its own answer.

## B17. Tell me your technical weaknesses
topic: Behavioural · reported
source: Glassdoor Smartsheet interview reviews (seen via search snippets): "tell me your technical weaknesses."
Pick a real, non-fatal gap, show what you are doing about it, and show evidence of progress. Good shapes: "Front-end depth — I'm backend-heavy; I've been building small React tools and pairing with our front-end engineers." "Formal distributed-systems theory — I learned it on the job, so I'm reading DDIA and writing notes." Avoid fake weaknesses ("I work too hard") and anything core to the role.

## B18. Tell me about a mistake you made
topic: Behavioural · reported
source: Glassdoor Smartsheet Software Engineer intern review (seen via search snippets): "Tell me about a mistake you made."
STAR with ownership: what you did, its impact (users, time, data), how you noticed, how you fixed it, and what you changed so it can't happen again (a test, an alert, a review checklist, a runbook). Keep blame out of it. A deploy or config change that broke something you then rolled back and hardened is a strong, honest example.

## B19. How do you handle constructive criticism?
topic: Behavioural · reported
source: Glassdoor Smartsheet interview reviews (seen via search snippets): how you handle constructive criticism.
Show a loop: listen without defending, ask for a concrete example, agree on what "better" looks like, act on it, and follow up. Give one real example — review feedback on your design or code that you applied — and what changed in how you work.

## B20. Why are you interested in computer science?
topic: Behavioural · reported (intern / early career)
source: Glassdoor Smartsheet intern review, Edinburgh (seen via search snippets): interest in computer science.
Tell a short, specific origin story (the first thing you built, a problem you automated), then connect it to what you enjoy now (building systems people rely on) and to Smartsheet's product (collaboration and workflow automation at scale). Keep it to about a minute.
