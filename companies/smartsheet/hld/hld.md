## H1. Design a real-time chat application for users watching a live event
topic: WebSockets, ordering, fan-out, message history
source: Smartsheet Senior Software Engineer, February 2026, system design round 1 (LeetCode Discuss post 7550997): "a chat application for users watching a live event" — real-time messages, ordering, scalability, many concurrent users, "How to fetch old message", high-level architecture and data flow.

### Follow-ups asked
1. How do you support real-time messages?
2. How do you handle a large number of concurrent users?
3. How do you maintain message ordering?
4. How do you retrieve historical messages?
5. What does the high-level architecture look like?

### Requirements
* Functional: join an event's chat room, send a message, receive everyone's messages live,
  scroll back through history, moderation (delete / mute), optional reactions.
* Non-functional: < 500 ms delivery for most viewers, millions of viewers on one hot event,
  availability over strict consistency (a viewer missing one message for a second is fine),
  per-room ordering.

### Estimates (state them as assumptions)
* 1 M concurrent viewers on the biggest event, 1 % send → 10 K msgs/s in; fan-out
  10 K × 1 M = 10 B deliveries/s — **impossible to deliver every message to everyone**, so
  big rooms sample/aggregate (show a subset, reactions as counts). Say this early; it is
  the key insight of the question.
* One WebSocket server holds ~50–100 K connections → ~10–20 servers for 1 M viewers.

### API
* `GET /events/{id}/messages?before=<cursor>&limit=50` — history (cursor pagination).
* WebSocket `wss://chat/events/{id}`: client → `{type:"send", client_msg_id, text}`;
  server → `{type:"msg", id, seq, user, text, ts}`, `{type:"delete", id}`.
* `client_msg_id` makes sends idempotent (retries do not duplicate).

### Data model
* `messages(event_id, seq, message_id, user_id, text, created_at, deleted)` partitioned by
  `event_id`, clustered by `seq` — Cassandra/DynamoDB (write-heavy, range reads by room)
  or Postgres partitioned by event for a smaller scale.

### High-level design (answer to Q5)
Client ↔ load balancer (sticky by connection) ↔ **WebSocket gateway** fleet.
Send path: gateway → **Chat service** (auth, rate limit, moderation filter, assign seq) →
append to **Kafka topic partitioned by event_id** → consumers: (a) persist to the messages
store, (b) publish to **Redis Pub/Sub / a fan-out tier** keyed by event_id. Every gateway
that has viewers of that event subscribes to the event channel and pushes to its local
sockets. A **connection registry** (Redis: event_id → gateways) lets the fan-out send only
to gateways that have viewers.

### Deep dives
* **Real-time (Q1):** WebSockets (full duplex, one TCP connection). Mention the
  alternatives: SSE (server → client only, simpler, works through proxies; sends go via
  HTTP POST — often enough for live comments) and long polling (fallback). Heartbeats +
  reconnect with `last_seen_seq` to fill gaps.
* **Concurrency / scale (Q2):** stateless gateways scaled horizontally; per-event fan-out
  through pub/sub so a gateway only receives events its users watch; **hierarchical fan-out**
  for hot rooms (a regional relay receives once and fans out to its gateways);
  **sampling** for rooms above N viewers (each viewer sees ~20 msgs/s); rate limit per user;
  batch pushes every 100–200 ms to cut syscalls.
* **Ordering (Q3):** total order only *within a room*. Use one Kafka partition per event (or
  a Redis `INCR` per room) to assign a monotonically increasing `seq`; clients sort by
  seq and drop duplicates. Wall-clock timestamps from many servers are not reliable.
  Exactly-once delivery is not needed — at-least-once + dedupe by message id.
* **History (Q4):** clients request `before=<seq>` pages from the store; keep the last
  ~200 messages per room in a Redis list for the join burst (everyone joins at kick-off).
  Cold history from Cassandra by (event_id, seq DESC).
* **Moderation:** async classifier on the Kafka stream; deletes are broadcast as events.

### Trade-offs to say
WebSocket vs SSE; Redis Pub/Sub (fire-and-forget, fast) vs Kafka (durable, replay);
sampling (scales) vs full delivery (accurate); Cassandra (write scale) vs Postgres (simpler).

### What to watch / read
* Hello Interview — [FB Live Comments breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/fb-live-comments) ·
  [WhatsApp breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/whatsapp) · [video search: live comments](https://www.youtube.com/@hello_interview/search?query=live%20comments) ·
  [video search: WhatsApp](https://www.youtube.com/@hello_interview/search?query=whatsapp)
* ShowOffer — [search: chat system](https://www.youtube.com/@ShowOffer/search?query=chat) · [search: live comments](https://www.youtube.com/@ShowOffer/search?query=live%20comments)
* System Design Notes — [Design live comments and reactions](https://coderraj07.github.io/system-design-notes/social/live-comments.html) ·
  [Design a chat system](https://coderraj07.github.io/system-design-notes/social/chat-system.html) ·
  [Building blocks 3: async, real-time and files](https://coderraj07.github.io/system-design-notes/foundations/blocks-async.html)

## H2. Design a Playo-like sports booking application
topic: Availability search, bookings, modifications, conflicts, admin
source: Smartsheet Senior Software Engineer, February 2026, system design round 2 (LeetCode Discuss post 7550997): "design an application similar to Playo" — users view free playgrounds, make and modify bookings, an admin revises bookings and manages data; entities, APIs, "Handling conflicts in bookings (most imp)", scalability.

### Follow-ups asked
1. Users can find available playgrounds.
2. Users can make and modify bookings.
3. Admins can revise bookings and manage data.
4. Design entities and APIs.
5. How do you prevent booking conflicts?
6. How do you scale the application?

### Requirements
* Functional: search venues near me by sport/date/time; see free slots; book; modify or
  cancel; pay; venue admins manage courts, prices, blackout dates and can move bookings.
* Non-functional: **no double booking** (strong consistency on the write path), search can be
  slightly stale (seconds), read-heavy (~100 searches per booking), peak at evenings/weekends.

### Entities (Q4)
`venue(id, name, location geography, city, owner_id)`,
`court(id, venue_id, sport, capacity)`,
`pricing_rule(court_id, day_of_week, start, end, price)`,
`slot(court_id, start_ts, end_ts)` — generated from opening hours (or computed on the fly),
`booking(id, court_id, user_id, start_ts, end_ts, status[HELD|CONFIRMED|CANCELLED],
version, hold_expires_at, payment_id)`,
`booking_change(booking_id, old_start, new_start, changed_by, reason)` — audit for admins.

### APIs (Q4)
* `GET /venues?lat&lng&radius&sport&date` → venues with free-slot counts
* `GET /courts/{id}/availability?date` → slots
* `POST /bookings` {court_id, start, end, idempotency_key} → HELD for 10 min
* `POST /bookings/{id}/confirm` (after payment webhook) → CONFIRMED
* `PATCH /bookings/{id}` {start, end, version} → modify;  `DELETE /bookings/{id}` → cancel
* Admin: `PUT /admin/courts/{id}`, `PATCH /admin/bookings/{id}` (override + reason),
  `POST /admin/blackouts`

### Preventing conflicts (Q5) — the core of the question
* **Database constraint (best answer in Postgres):** exclusion constraint
  `EXCLUDE USING gist (court_id WITH =, tstzrange(start_ts, end_ts) WITH &&)
  WHERE (status IN ('HELD','CONFIRMED'))` — two overlapping active bookings for one court cannot both
  commit, whatever the application does.
* For fixed slots: unique index on `(court_id, slot_start)` for active bookings — the second
  insert fails, return 409.
* Alternatives to discuss: `SELECT … FOR UPDATE` on the court row (pessimistic, serialises
  bookings per court), optimistic `version` column (retry on conflict), Redis lock with TTL
  (only as a fast pre-check, never as the source of truth).
* **Holds:** booking starts as HELD with `hold_expires_at`; a sweeper job flips expired
  holds to EXPIRED (the constraint's WHERE excludes EXPIRED/CANCELLED rows — it can't use
  `now()` because constraint predicates must be immutable), so abandoned payments don't
  block courts.
* **Idempotency key** on POST so a retried request does not create two bookings.

### Modifying a booking (Q2)
A modification is "book the new slot and release the old one" **in one transaction**: insert
or update the range — the exclusion constraint checks the new range; if it conflicts the
whole change rolls back and the user keeps the old slot. Use `version` for optimistic
concurrency so a user and an admin editing at once don't overwrite each other. Price
difference → charge or refund through the payment service; record in `booking_change`.

### Admin (Q3)
Separate admin API with RBAC (venue owner sees only their venues). Admin override can move
a booking even into a blocked slot, but goes through the same constraint, notifies the user
(notification service) and writes an audit row. Bulk ops (blackout a day) run as a job that
cancels/moves affected bookings and notifies users.

### Scaling (Q6)
* Search: venues in **Elasticsearch / PostGIS** with a geo index; availability summary per
  court per day cached in Redis (invalidated on booking events); CDN for images.
* Writes: bookings are small and partition naturally by **city / venue_id** → shard by
  venue; one Postgres primary per shard + read replicas for history pages.
* Async: booking events on a queue → notifications, search-index updates, analytics.
* Hot slots (Saturday 7 pm): the constraint serialises only per court, so contention is local.

### What to watch / read
* Hello Interview — [Ticketmaster breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ticketmaster) (holds, double-booking) ·
  [Yelp breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/yelp) (geo search) · [video search: Ticketmaster](https://www.youtube.com/@hello_interview/search?query=ticketmaster) ·
  [video search: hotel booking](https://www.youtube.com/@hello_interview/search?query=hotel%20booking)
* ShowOffer — [search: booking system](https://www.youtube.com/@ShowOffer/search?query=booking) · [search: hotel reservation](https://www.youtube.com/@ShowOffer/search?query=hotel)
* System Design Notes — [Design a hotel / rental booking system](https://coderraj07.github.io/system-design-notes/commerce/hotel-reservation.html) ·
  [Design a ticketing system](https://coderraj07.github.io/system-design-notes/commerce/ticketing-system.html) ·
  [Design a proximity service](https://coderraj07.github.io/system-design-notes/search/proximity-service.html)

## H3. Design an outage detector like the AWS outage-monitoring system
topic: Monitoring, event processing, alerting
source: Smartsheet Senior Software Engineer, Bangalore, November 2025 (LeetCode Discuss post 7326284): "Design a outage detector like the one happened at AWS". The candidate said there were lots of follow-ups and a couple of deep dives.

### Requirements
* Functional: probe many services/regions (synthetic checks) and ingest their metrics and
  user error reports; decide per service+region whether it is UP / DEGRADED / DOWN; show a
  public status page with history; alert on-call teams; avoid false alarms.
* Non-functional: detect within ~1 minute, the detector must be **more available than what
  it monitors** (run it outside the monitored infrastructure, multi-region), tolerate
  missing data.

### Estimates
10 K endpoints × 3 regions × probe every 10 s = 3 K probes/s; plus ~1 M metric
points/s from services; status reads are huge (everyone refreshes during an outage) →
status page must be static/CDN-cached.

### Design
1. **Probers** in several regions/providers run HTTP/TCP/DNS checks on a schedule and emit
   results `(target, region, prober_region, ok, latency, ts)` to **Kafka**.
2. **Metrics ingestion** (Prometheus remote-write / StatsD / OpenTelemetry) into a
   **time-series DB** (Prometheus/Thanos, InfluxDB, M3) — error rate, p99 latency, saturation.
3. **Stream processor** (Flink / Kafka Streams) computes windows per service+region:
   success ratio over 1 min, latency percentiles, and compares to baselines.
4. **Detection rules:** threshold (error rate > 5 % for 2 of 3 windows), **quorum across
   probers** (DOWN only if ≥ 2 of 3 prober regions agree — removes network-path false
   positives), anomaly detection against the same hour last week (EWMA / z-score), and
   **dependency awareness** (if the region's network is down, suppress child alerts).
5. **Incident manager:** state machine per service (OK → SUSPECT → DOWN → RECOVERING),
   dedupes alerts into one incident, routes to on-call (PagerDuty/Opsgenie), escalation
   policy, auto-resolve with hysteresis.
6. **Status page:** status service writes a small JSON to object storage + CDN on every
   state change; the page is static, so millions of refreshes never hit the backend.
7. **Storage:** raw probes 7 days, downsampled aggregates 1 year (status history).

### Deep dives to expect
* False positives vs detection speed — quorum + consecutive-window rules; tune per tier.
* "Who monitors the monitor?" — heartbeat (dead-man's switch) from the detector to an
  external service; run in two clouds.
* Alert fatigue — grouping, inhibition, severity levels, runbooks linked in alerts.
* Crowd signals (Downdetector style): user error reports per region compared to baseline.

### What to watch / read
* Hello Interview — [Metrics monitoring breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/metrics-monitoring) ·
  [Ad click aggregator](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ad-click-aggregator) (stream windows) ·
  [video search: metrics monitoring](https://www.youtube.com/@hello_interview/search?query=metrics%20monitoring)
* ShowOffer — [search: monitoring system](https://www.youtube.com/@ShowOffer/search?query=monitoring) · [search: alerting](https://www.youtube.com/@ShowOffer/search?query=alerting)
* System Design Notes — [Design a metrics and monitoring system](https://coderraj07.github.io/system-design-notes/platform/metrics-monitoring.html) ·
  [Design a logging platform](https://coderraj07.github.io/system-design-notes/platform/logging-platform.html) ·
  [Design ad-click aggregation and top-K](https://coderraj07.github.io/system-design-notes/platform/ad-click-aggregation.html)

## H4. Design a scheduler for millions of jobs that call AWS, Azure and GCP APIs
topic: Scheduling, retries, rate limits, credentials, data lakes
source: Smartsheet Senior Software Engineer, Bangalore, June 2025, 70-minute HLD round (LeetCode Discuss post 6968675)

### The question
A system stores millions of scheduled jobs in a database. Each job calls cloud-provider
APIs to retrieve compute, storage and memory usage, then stores the information in data
lakes for reporting.

### Follow-ups asked (all answered below)
1. Temporary REST API failures  2. Rate limiting  3. Invalid credentials
4. Users modifying schedules  5. Executing at the correct time  6. Logging and metrics
7. Notifying the team on critical failures  8. Scaling  9. Deployment

### Data model
`job(id, tenant_id, provider[aws|azure|gcp], account_ref, credential_ref, resource_types,
cron, timezone, next_run_at, status[ACTIVE|PAUSED|DISABLED_AUTH], version, owner_team)`
— index on `(status, next_run_at)`.
`job_run(id, job_id, scheduled_for, attempt, state, started_at, finished_at, error_code,
records_written)` — unique `(job_id, scheduled_for)` = idempotency key.
Credentials live in a secrets manager (Vault / AWS Secrets Manager), the DB stores only a
reference. Prefer **role assumption / workload identity federation** over long-lived keys.

### High-level design
1. **Scheduler (dispatcher)** — N stateless instances; each owns a set of DB partitions
   (hash of job_id). Every second it claims due jobs:
   `SELECT … WHERE status='ACTIVE' AND next_run_at <= now() + 30s
   ORDER BY next_run_at LIMIT 1000 FOR UPDATE SKIP LOCKED`, inserts `job_run` rows,
   advances `next_run_at` from the cron, and enqueues run messages.
2. **Queue per provider** (Kafka/SQS) with delayed delivery for the 30 s look-ahead.
3. **Workers per provider** pull runs, fetch credentials, call the provider APIs (paged),
   write raw results as **Parquet** to object storage (S3/ADLS/GCS) partitioned by
   `provider/date/tenant` — the data lake — and register partitions in a catalog
   (Glue/Hive/Iceberg) for reporting (Athena/Trino/Snowflake).
4. **Control API** for users to create/modify/pause jobs.
Option to mention: **Temporal** (durable timers, retries with backoff, per-workflow history,
signals for schedule changes) replaces the dispatcher + retry bookkeeping.

### Answers to each follow-up
1. **Temporary failures:** classify errors — 5xx, timeouts, 429 = retryable; 4xx (except
   429) = permanent. Retry with **exponential backoff + full jitter**, cap attempts (e.g. 5)
   and total time; honour `Retry-After`. Per-provider **circuit breaker**: when a provider
   region fails > X %, open the circuit and park runs instead of hammering it. Exhausted
   runs → dead-letter queue + `FAILED` state, picked up by the next schedule. Writes are
   idempotent (deterministic object key per job_run) so retries never duplicate data.
2. **Rate limiting:** limits exist **per provider × account × API**. Central **token
   bucket in Redis** (Lua script, atomic) keyed by `provider:account:api`; workers acquire a
   token before each call; on 429 shrink the rate (AIMD). Also cap concurrency per tenant
   so one big tenant can't starve others (fair queues / weighted round robin).
3. **Invalid credentials:** 401/403 is **not retryable**. Mark the run `AUTH_FAILED`, after
   N consecutive auth failures set job status `DISABLED_AUTH` (stop scheduling it), notify
   the job owner with a fix link, and re-enable automatically when credentials are updated.
   Validate credentials at job creation (dry-run call). Never log secrets.
4. **Schedule changes:** `PATCH /jobs/{id}` with optimistic `version`; recompute
   `next_run_at` in the same transaction. Already-enqueued runs carry the job version; a
   worker drops a run whose version is older than the job's (or Temporal: signal the
   workflow / update the Schedule). Pause/resume = status flip.
5. **Correct time:** store cron + IANA timezone, compute next run in UTC (handles DST);
   dispatcher polls every second with a look-ahead window and delayed delivery; **SKIP
   LOCKED** + unique `(job_id, scheduled_for)` means each occurrence runs exactly once even
   with many dispatchers; a lag metric (`now - scheduled_for` at start) with alerts; on
   recovery, a **misfire policy** decides catch-up (run once) vs skip. Spread jobs with the
   same cron (jitter) to avoid a thundering herd at 00:00.
6. **Logging & metrics:** structured JSON logs with `job_id`, `run_id`, `tenant`,
   `provider`, trace id; metrics: runs started/succeeded/failed by error class, schedule
   lag, API latency, 429 rate, queue depth, records written; OpenTelemetry traces across
   dispatcher → queue → worker → provider. Dashboards per provider.
7. **Critical failures:** alert rules on SLOs (e.g. success rate < 99 % for 10 min, lag > 5
   min, DLQ growing) → PagerDuty/Opsgenie to the owning team (`owner_team` on the job),
   Slack/email for tenant-level problems; group alerts per provider outage.
8. **Scaling:** partition jobs by hash; dispatchers own partitions (lease in DB/etcd);
   workers autoscale on queue depth (KEDA/HPA); Postgres partitioned by `next_run_at` or
   sharded by tenant; write Parquet in batches; data-lake compaction job.
9. **Deployment:** containers on Kubernetes (dispatcher Deployment with leader/partition
   leases, worker Deployments per provider), config/secrets via Secrets Manager + IRSA /
   workload identity, Terraform for infra, CI/CD with canary or blue-green, graceful
   shutdown (finish or re-queue in-flight runs), DB migrations backward-compatible.

### What to watch / read
* Hello Interview — [Job scheduler breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/job-scheduler) ·
  [Distributed rate limiter breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter) ·
  [video search: job scheduler](https://www.youtube.com/@hello_interview/search?query=job%20scheduler) · [video search: rate limiter](https://www.youtube.com/@hello_interview/search?query=rate%20limiter)
* ShowOffer — [search: job scheduler](https://www.youtube.com/@ShowOffer/search?query=scheduler) · [search: rate limiter](https://www.youtube.com/@ShowOffer/search?query=rate%20limiter)
* System Design Notes — [Design a distributed job scheduler](https://coderraj07.github.io/system-design-notes/core/job-scheduler.html) ·
  [Design a distributed rate limiter](https://coderraj07.github.io/system-design-notes/core/rate-limiter.html) ·
  [Design a message queue (Kafka)](https://coderraj07.github.io/system-design-notes/core/message-queue.html)

## H5. Design a multi-user spreadsheet application
topic: Concurrent edits, consistency, collaboration (Smartsheet's own product)
source: Smartsheet virtual onsite, design round (LeetCode Discuss post 634272, May 2020): "develop some online system where multiple user can edit excel document". It is Smartsheet's core product, so expect it.

### Requirements
* Functional: grid of rows/columns, cell values and formulas, many users editing one sheet
  at once, see others' cursors/presence, undo, history/versions, comments, sharing/permissions.
* Non-functional: local edits feel instant (< 50 ms), remote edits visible in < 1 s, **all
  clients converge to the same state**, no lost edits, sheets up to ~1 M cells.

### Key design choices
* **Operation-based sync** — clients send small ops, not whole sheets:
  `setCell(sheet, row_id, col_id, value, base_version)`, `insertRow(after_row_id)`,
  `deleteRow(row_id)`, `moveRow`. Use **stable row/column ids**, not indexes, so a
  concurrent row insert doesn't shift someone else's edit to the wrong row (this removes
  most OT transforms).
* **Server-ordered log per sheet** (simplest correct answer): a single **sheet session
  owner** (one server per sheet, chosen by consistent hashing) assigns a global sequence
  number to each op, applies it, persists it, broadcasts it. Clients apply ops optimistically
  and rebase pending ops on the server's order. Conflicts on the same cell: last writer wins
  by server order (cell-level LWW is acceptable for spreadsheets — say so), others' edits
  are shown, nothing is silently merged into garbage.
* **OT vs CRDT:** OT (Google Docs) needs a central server, transforms ops against
  concurrent ones; CRDT (Figma-like LWW registers per cell, sequence CRDT for row order)
  converges without a central order, good for offline. For a spreadsheet, per-cell LWW +
  server sequencing is enough; row ordering is the only part that needs care.
* **Formulas:** dependency graph (cell → cells that depend on it); on change, recompute
  dependants in topological order; detect cycles (`#REF!/#CYCLE`). Large sheets: compute on
  the server (authoritative) and push results; lazy recalc for off-screen cells.

### Architecture
Client ↔ WebSocket gateway ↔ **Collaboration service** (in-memory sheet state, per-sheet
owner) → **op log** (append-only; Kafka or a DB table `ops(sheet_id, seq, op, user, ts)`) →
**snapshot store** (periodic snapshot every N ops; load = snapshot + replay tail) in object
storage / DB. Presence (cursors) via Redis pub/sub, not persisted. REST for metadata,
sharing (ACL table), version history (named snapshots).

### Deep dives
* Reconnect: client sends last seen seq; server replays missing ops or a snapshot.
* Owner failover: lease in etcd/ZooKeeper; new owner loads snapshot + log tail.
* Permissions per sheet/row/column checked on every op.
* Scale: sheets are independent → shard by sheet_id; hot sheet (1,000 editors) → batch ops
  every 50 ms, throttle presence updates.
* Undo: per-user inverse ops, applied as new ops (never rewrite history).

### What to watch / read
* Hello Interview — [Google Docs breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/google-docs) ·
  [video search: Google Docs](https://www.youtube.com/@hello_interview/search?query=google%20docs)
* ShowOffer — [search: Google Docs](https://www.youtube.com/@ShowOffer/search?query=google%20docs) · [search: collaborative editing](https://www.youtube.com/@ShowOffer/search?query=collaborative)
* System Design Notes — [Design collaborative editing (Google Docs)](https://coderraj07.github.io/system-design-notes/media/collaborative-editing.html) ·
  [Design a chat system](https://coderraj07.github.io/system-design-notes/social/chat-system.html) (WebSocket fan-out)

## H6. Design a system for form submissions with file uploads
topic: API design, storage, validation, asynchronous processing
source: Smartsheet Senior Software Engineer, Glassdoor, November 2026

### Follow-ups asked
1. Design a form submission system.
2. Extend the design to support file uploads.
3. How does the new feature affect the original design?

### Part 1 — forms
* Entities: `form(id, owner, schema JSON, version, status)`,
  `submission(id, form_id, form_version, data JSONB, submitted_by, created_at, status)`.
* API: `GET /forms/{id}` (schema), `POST /forms/{id}/submissions` with
  `Idempotency-Key` header → 201; `GET /forms/{id}/submissions?cursor`.
* Validation on the server against the form schema version (types, required, regex,
  max length) — never trust client validation. Rate limit + CAPTCHA for public forms.
* Write path: API → Postgres (submission row) → outbox event → queue → consumers
  (write into the target sheet, webhooks, notification emails). Outbox pattern keeps the DB
  write and the event consistent.

### Part 2 — file uploads
* **Don't stream files through the API servers.** Flow:
  1. `POST /uploads` {form_id, field, filename, size, content_type} → server validates
     size/type limits and returns an `upload_id` + **pre-signed PUT URL** (S3/GCS, 15-min expiry)
     — for big files, **multipart upload** with per-part URLs (resumable).
  2. Browser uploads directly to object storage into a **quarantine** prefix.
  3. Storage event → **scanner worker**: verify magic bytes vs declared type, size, virus
     scan (ClamAV), strip EXIF, generate thumbnails → move to the clean bucket, mark upload
     `READY` (or `REJECTED`).
  4. Submission references `upload_id`s; server checks they belong to this user/form and
     are READY (or accepts PENDING and finalises async).
* Storage: `upload(id, form_id, owner, object_key, size, content_type, sha256, status,
  created_at)`; lifecycle rule deletes orphan uploads (never attached) after 24 h.
* Downloads via short-lived pre-signed GET URLs or a CDN with signed cookies; per-form ACL.

### Part 3 — how the new feature changes the original design
* Submission is no longer a single atomic request: it becomes **two-phase** (upload, then
  submit) → need upload states, orphan cleanup, and a submission status
  (`PENDING_FILES → COMPLETE`).
* New async pipeline (scan/thumbnail) → submissions may be accepted before files are
  verified; downstream consumers must wait for `COMPLETE`.
* Storage cost/quotas per workspace, retention and deletion (GDPR) now involve object storage.
* Security surface grows: malware, content-type spoofing, public URL leakage, zip bombs.
* API servers stay small because bytes bypass them; bandwidth moves to the storage/CDN.

### What to watch / read
* Hello Interview — [Dropbox breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/dropbox) (pre-signed URLs, chunked upload) ·
  [video search: Dropbox](https://www.youtube.com/@hello_interview/search?query=dropbox)
* ShowOffer — [search: file upload](https://www.youtube.com/@ShowOffer/search?query=file%20upload) · [search: Dropbox](https://www.youtube.com/@ShowOffer/search?query=dropbox)
* System Design Notes — [Design file storage and sync (Dropbox/Drive)](https://coderraj07.github.io/system-design-notes/media/file-sync.html) ·
  [Building blocks 3: async, real-time and files](https://coderraj07.github.io/system-design-notes/foundations/blocks-async.html)

## H7. Design a sports venue booking application
topic: Slot availability, concurrent reservations, admin operations
source: UIRound's summary of Smartsheet loops lists "a sports-venue booking app" — the same Playo question as H2 (LeetCode Discuss post 7550997)

This is the venue-owner view of H2. Reuse H2's entities, APIs and the conflict answer, and
add these points the variant focuses on:

### Slot availability
* Slots are derived from **opening hours + court + slot length − bookings − blackouts**.
  Store opening hours and blackouts as rules; materialise slots for the next N days (a
  nightly job) so availability is a cheap indexed query:
  `slot(court_id, start_ts, status[FREE|HELD|BOOKED|BLOCKED], booking_id, version)`.
* Availability cache per (court, date) in Redis; invalidated by booking events (or short
  TTL). Search reads the cache; booking always re-checks the DB.

### Concurrent reservations
* Materialised slots → **conditional update**:
  `UPDATE slot SET status='HELD', booking_id=, version=version+1
   WHERE court_id= AND start_ts= AND status='FREE'` — 1 row updated = you got it,
  0 rows = someone else did (409). Multi-slot booking (2 hours = 4 slots) in one
  transaction: update all, check the count, roll back if fewer.
* Hold with expiry while paying; expired holds return to FREE (sweeper or lazy check).
* Waitlist: on cancellation, publish `SlotFreed` → notify the first waitlisted user with a
  time-boxed hold.

### Admin operations
* Venue onboarding, courts, pricing rules (peak/off-peak, member discounts), blackouts
  (maintenance), manual bookings (walk-ins), move/cancel with reason and automatic refund,
  reports (utilisation per court, revenue) from a read replica / warehouse.
* Changing opening hours that collide with existing bookings → job lists conflicts for the
  admin to resolve; never silently cancel.
* RBAC: platform admin vs venue owner vs venue staff; audit log on every admin action.

### What to watch / read
* Hello Interview — [Ticketmaster breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ticketmaster) ·
  [Yelp breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/yelp) · [video search: Ticketmaster](https://www.youtube.com/@hello_interview/search?query=ticketmaster)
* ShowOffer — [search: booking system](https://www.youtube.com/@ShowOffer/search?query=booking) · [search: reservation](https://www.youtube.com/@ShowOffer/search?query=reservation)
* System Design Notes — [Design a hotel / rental booking system](https://coderraj07.github.io/system-design-notes/commerce/hotel-reservation.html) ·
  [Design a ticketing system](https://coderraj07.github.io/system-design-notes/commerce/ticketing-system.html) ·
  [Design e-commerce cart, inventory and checkout](https://coderraj07.github.io/system-design-notes/commerce/ecommerce-checkout.html)

## H8. Design a system that detects and handles failures in external REST APIs
topic: Timeouts, retries, circuit breakers, observability
source: preparation topic — the follow-ups of H4 (HTTP error handling, a REST API that is temporarily down, rate limits) asked as a design of its own

### Requirements
Your service depends on third-party REST APIs (payments, cloud providers, email). Detect
when they fail or slow down, keep your own service healthy, recover automatically, and
tell the right people.

### Layers of the answer
1. **Timeouts everywhere** — connect timeout (~1 s) and read timeout per endpoint from
   its p99; an overall deadline propagated through the call chain. No timeout = threads
   pile up = your outage.
2. **Retries done right** — only idempotent calls or calls with an idempotency key;
   only retryable errors (timeouts, 5xx, 429, connection reset); exponential backoff with
   jitter; retry budget (e.g. retries ≤ 10 % of requests) so retries don't multiply load
   during an outage; honour `Retry-After`.
3. **Circuit breaker** per dependency (and per endpoint/region): CLOSED → OPEN after the
   error rate in a sliding window exceeds a threshold (e.g. 50 % of ≥ 20 calls) → fail fast
   for 30 s → HALF-OPEN lets a few probe calls through → CLOSED on success.
4. **Bulkheads** — separate connection pools/thread pools/concurrency limits per dependency
   so one slow API can't take all workers.
5. **Fallbacks** — cached/stale data, default response, queue the work for later
   (outbox + async worker), degrade the feature, tell the user "processing".
6. **Rate limiting toward the provider** — client-side token bucket to stay under their
   quota; adaptive (AIMD) on 429.
7. **Detection & observability** — per-dependency RED metrics (rate, errors, duration
   p50/p99), breaker state as a metric, synthetic health probes, structured logs with
   dependency name and error class, traces showing the external span. Alerts on error-rate
   SLO burn and breaker open > N minutes; status-page subscription for the vendor.
8. **Error classification** — mapping provider responses to *your* error classes is where
   real outages hide: e.g. an auth error (401 after a key rotation) must not be reported as
   a different problem or counted as a normal retryable failure, and must alert a human
   instead of auto-disabling things.
9. **Gateway option** — put this logic in one place: an egress proxy / service mesh
   (Envoy: timeouts, retries, outlier detection) or a shared client library.

### What to watch / read
* Hello Interview — [Distributed rate limiter breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter) ·
  [Job scheduler breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/job-scheduler) (retries, DLQ) ·
  [video search: circuit breaker](https://www.youtube.com/@hello_interview/search?query=circuit%20breaker) · [video search: rate limiter](https://www.youtube.com/@hello_interview/search?query=rate%20limiter)
* ShowOffer — [search: circuit breaker](https://www.youtube.com/@ShowOffer/search?query=circuit%20breaker) · [search: API gateway](https://www.youtube.com/@ShowOffer/search?query=api%20gateway)
* System Design Notes — [Design an API gateway](https://coderraj07.github.io/system-design-notes/core/api-gateway.html) ·
  [Design a distributed rate limiter](https://coderraj07.github.io/system-design-notes/core/rate-limiter.html) ·
  [Building blocks 1: traffic and caching](https://coderraj07.github.io/system-design-notes/foundations/blocks-traffic.html)


## H9. Design a system that will build word clouds
topic: Text processing pipeline, batch + incremental aggregation, top-K, caching
source: Smartsheet Senior Software Engineer, system design round (Glassdoor, seen via search snippets): "Design a system that will build word clouds." The same loop's coding question was "return all words that occur in every book in the library" (DSA Q17); one summary says the word cloud was over a library of books, filterable by attributes such as year or author.

### Clarify first
* Input: a library of books (millions), each with metadata (author, year, genre, language).
* Output: the top N words (e.g. 100) with weights for any filter — whole library, one author,
  a year range, one book — rendered as a cloud (size ∝ frequency).
* Stop words removed, words normalised (case, stemming optional), per language.
* Read-heavy: many cloud requests; books are added occasionally. Freshness: minutes is fine.

### Estimates (assumptions)
1 M books × 100 K words = 10¹¹ word occurrences; ~1 M distinct words after normalisation.
Per-book top words are small (keep the top 1,000 per book: 1 M × 1 K = 10⁹ rows — too many to
merge per request for "whole library", so pre-aggregate by common filters).

### API
* `GET /wordclouds?author=&year_from=&year_to=&genre=&book_id=&limit=100` → `[{word, weight}]`
* `POST /books` (upload text + metadata) → `202 Accepted`, processed async.

### Design
1. **Ingest:** book text to object storage; a queue message per new book.
2. **Tokenise workers:** stream the book, normalise, drop stop words, count words →
   `book_word_counts(book_id, word, count)` (columnar store / Parquet), keeping the full counts
   or the top K per book.
3. **Aggregation:** precompute counts for the dimensions people filter by:
   `author_word_counts`, `year_word_counts`, `genre_word_counts`, and the whole library.
   Incremental: a new book adds its counts to each aggregate (a commutative merge — just sums).
4. **Serving:** for a filter that matches a precomputed aggregate, read its top N (kept sorted
   or with a heap). For arbitrary combinations (author + year range) query an OLAP store
   (ClickHouse / Druid / BigQuery) with `SUM(count) GROUP BY word ORDER BY 2 DESC LIMIT 100`.
5. **Cache:** cloud results in Redis keyed by the normalised filter, invalidated when a book in
   that slice is added. Rendering (layout of words) happens in the client.

### Deep dives
* **Top-K merge correctness:** merging per-book top-K lists is approximate (a word can be #1,001
  in every book but top overall). Keep full counts in the OLAP store, or use a Count-Min Sketch +
  heap for approximate streaming top-K and say so.
* **Scale of the batch:** map-reduce (Spark): map → (word, 1) per occurrence, combine per book,
  reduce by (dimension, word). Re-run nightly for full rebuilds, incremental for new books.
* **Hot filters:** precompute the top 100 for popular authors/years.
* **Multi-language:** tokenizer and stop-word list per language; CJK needs segmentation.

### What to watch / read
* Hello Interview — [Top-K / ad click aggregator breakdown](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ad-click-aggregator) · [video search: top k](https://www.youtube.com/@hello_interview/search?query=top%20k)
* ShowOffer — [search: top k](https://www.youtube.com/@ShowOffer/search?query=top%20k)
* System Design Notes — [Design ad-click aggregation and top-K](https://coderraj07.github.io/system-design-notes/platform/ad-click-aggregation.html) · [Design search autocomplete](https://coderraj07.github.io/system-design-notes/search/search-autocomplete.html)

## H10. Design a system to support 1-player and 2-player solitaire
topic: API design, game state machine, real-time turns, concurrency
source: Smartsheet Senior Software Engineer, "System design (API design round)" (Glassdoor India, seen via search snippets): "Design a system to support 1-player and 2-player solitaire." A 2021 LeetCode Discuss thread also mentions a separate "Api design interview" round at Smartsheet.

### Clarify first
* Which solitaire? Klondike for 1 player; 2-player = each player has their own tableau but
  shares the foundations (Double/"Russian Bank" style), or a race where both play the same deal.
* Features: new game (random or seeded deal), move a card, draw from stock, undo, hint,
  save/resume, scoring, timer; 2-player: matchmaking or invite, turns or simultaneous play.

### Domain model
`Card(suit, rank, face_up)`, `Pile(type: stock|waste|tableau|foundation, cards)`,
`Game(id, mode: single|duo, seed, state, version, players, status, created_at)`,
`Move(game_id, seq, player_id, from_pile, to_pile, count, created_at)`.
Store the seed + the move log: replaying them rebuilds any state, gives undo and replays for
free, and makes cheating easy to detect (the server validates every move).

### API (the focus of the round)
* `POST /games` `{mode, seed?}` → `{game_id, state, version}`
* `GET /games/{id}` → full state (each player sees only what they may see)
* `POST /games/{id}/moves` `{from, to, count, expected_version}` + `Idempotency-Key` →
  `200 {state, version}` or `409` (stale version) / `422` (illegal move, with reason)
* `POST /games/{id}/draw`, `POST /games/{id}/undo`, `GET /games/{id}/hint`
* 2-player: `POST /games/{id}/join`, a WebSocket `wss://…/games/{id}` that pushes
  `{type:"move", seq, player, from, to}` and `{type:"turn", player}`.
Server-authoritative: the client proposes, the server validates against the rules engine.

### Concurrency
* Optimistic concurrency: `expected_version` on every move; the server applies a move only if the
  version matches, then increments it. A stale client gets 409 and re-fetches.
* 2-player shared foundations: two players may race to put a card on the same foundation — the
  per-game version (or a per-game lock / single-threaded game actor) serialises moves; the loser
  gets "illegal now".
* Turn-based mode: the server rejects moves from the player whose turn it isn't.

### Scale and storage
Games are independent → shard by game_id; active games in memory/Redis (state is a few KB),
move log appended to a DB for history and replay; leaderboard with a Redis sorted set;
disconnected players resume from `GET /games/{id}`; abandoned games time out.

### What to watch / read
* Hello Interview — [video search: online game](https://www.youtube.com/@hello_interview/search?query=game) · [video search: API design](https://www.youtube.com/@hello_interview/search?query=api%20design)
* ShowOffer — [search: game design](https://www.youtube.com/@ShowOffer/search?query=game) · [search: API design](https://www.youtube.com/@ShowOffer/search?query=api%20design)
* System Design Notes — [Design a real-time leaderboard](https://coderraj07.github.io/system-design-notes/social/leaderboard.html) · [Design a chat system](https://coderraj07.github.io/system-design-notes/social/chat-system.html) (WebSocket push) · [How to approach a design question](https://coderraj07.github.io/system-design-notes/foundations/how-to-approach.html)
