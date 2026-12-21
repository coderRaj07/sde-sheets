## C1. Process vs thread
topic: Operating systems
A **process** is a running program with its own virtual address space, file descriptors and
at least one thread; processes are isolated (a crash in one doesn't corrupt another) and talk
through IPC (pipes, sockets, shared memory). A **thread** is a unit of execution inside a
process; threads share the heap, globals and open files but each has its own stack and
registers. Threads are cheaper to create and switch, and share memory directly — which is
why they need synchronisation.
Python angle: the GIL lets only one thread run Python bytecode at a time → threads help
I/O-bound work, `multiprocessing`/processes help CPU-bound work; `asyncio` is one thread
with cooperative scheduling. Node.js: one event-loop thread + libuv thread pool.

## C2. Context switching
topic: Operating systems
The CPU stops one thread/process, saves its state (registers, program counter, stack pointer)
and loads another's. Triggers: time slice expires, blocking I/O, higher-priority work,
interrupts. **Process** switches also change the address space (page tables) and flush the
TLB, so they cost more than **thread** switches in the same process. Cost: ~1–5 µs direct
plus cold caches. Too many runnable threads → time lost switching (one reason event loops
and thread pools sized to cores exist).

## C3. Deadlocks
topic: Operating systems / concurrency
Two or more threads wait forever for each other's locks. The **four Coffman conditions** must
all hold: mutual exclusion, hold-and-wait, no preemption, circular wait. Break any one:
* **Lock ordering** (always acquire A before B) → no circular wait. (LLD L3 locks two
  courts in sorted order for exactly this reason.)
* `tryLock` with timeout and back off → no indefinite hold-and-wait.
* Acquire all locks at once / use one coarser lock.
Databases detect deadlocks (wait-for graph) and abort one transaction — the app must retry.
Related: **livelock** (threads keep reacting to each other, no progress), **starvation**.

## C4. Race conditions
topic: Concurrency
The result depends on the timing of threads that access shared data without coordination.
Classic: `count += 1` is read-modify-write; two threads read 5 and both write 6.
Check-then-act (`if not exists: insert`) is the same bug across services — fix with a unique
constraint, `INSERT … ON CONFLICT`, atomic `UPDATE … WHERE`, or a lock. Tools: atomics,
locks, immutable data, message passing, idempotency keys.

## C5. Locks, mutexes, semaphores and thread safety
topic: Concurrency
* **Mutex**: one owner at a time; the thread that locks must unlock.
* **Semaphore**: a counter — allows up to N concurrent holders (connection pools, rate of
  parallel calls). Binary semaphore ≈ mutex without ownership.
* **Read-write lock**: many readers or one writer.
* **Spinlock**: busy-waits — only for very short critical sections.
* **Condition variable**: wait until a predicate becomes true (producer/consumer).
* **Optimistic concurrency**: no lock; detect conflicts with a version and retry (CAS).
**Thread-safe** code gives correct results under concurrent calls: no shared mutable state,
or state guarded by one lock/atomic, and invariants never visible half-updated.
Distributed: Redis `SET key val NX PX 30000` lock + **fencing token** (lease can expire
while a GC pause happens), or rely on DB constraints.

## C6. TCP vs UDP
topic: Networking
| | TCP | UDP |
|---|---|---|
| Connection | 3-way handshake | none |
| Delivery | reliable, ordered, retransmits | best effort, may drop/reorder |
| Flow / congestion control | yes | no (app's job) |
| Header | 20+ bytes | 8 bytes |
| Use | HTTP/1.1, HTTP/2, DBs, SSH | DNS, video/voice, games, QUIC (HTTP/3) |
Say: TCP's head-of-line blocking is why HTTP/3 moved to QUIC over UDP (streams are
independent, faster handshakes with TLS 1.3 built in).

## C7. HTTP — versions, methods, status codes, what happens when you type a URL
topic: Networking
* **Flow:** DNS lookup → TCP handshake → TLS handshake → HTTP request → server (LB → app)
  → response → browser parses/renders, fetches sub-resources (cached via Cache-Control/ETag).
* **Versions:** 1.1 keep-alive, one request at a time per connection; 2 multiplexed streams
  over one TCP connection, header compression; 3 over QUIC/UDP.
* **Methods & idempotency:** GET/PUT/DELETE/HEAD idempotent; POST not (use an
  Idempotency-Key header); PATCH not necessarily.
* **Codes:** 200/201/204, 301/302/304, 400/401 (not authenticated)/403 (not allowed)/404/409
  (conflict)/422/429 (rate limited), 500/502 (bad gateway)/503 (unavailable)/504 (gateway timeout).
* HTTP is stateless → sessions via cookies/JWT.

## C8. WebSockets
topic: Networking
Start as an HTTP/1.1 request with `Upgrade: websocket`; server answers **101 Switching
Protocols**; then the same TCP connection carries full-duplex frames (text/binary/ping/pong).
Use for chat, live collaboration, presence. Concerns: stateful connections → sticky load
balancing, connection registry, fan-out via pub/sub, heartbeats, reconnect with resume
cursor, back-pressure, auth at handshake (token) and per message. Alternatives: **SSE**
(server→client only over plain HTTP, auto-reconnect), long polling.

## C9. ACID
topic: Databases
* **Atomicity** — all statements of a transaction apply or none (undo/WAL).
* **Consistency** — constraints (FK, unique, check) hold before and after.
* **Isolation** — concurrent transactions behave as if run in some order (to a configured level).
* **Durability** — once committed, it survives a crash (WAL fsync, replication).
Contrast BASE (basically available, soft state, eventual consistency) in many NoSQL stores.

## C10. Indexes and query optimization
topic: Databases
* **B-tree** (default): equality + range + ORDER BY; **hash**: equality only; **GIN**: arrays,
  JSONB, full-text; **GiST**: ranges, geo (and exclusion constraints); **BRIN**: huge
  append-only tables ordered by time.
* **Composite index** `(a, b)` serves `a` and `a,b` filters — leftmost prefix rule; put
  equality columns first, then the range column.
* **Covering index** (`INCLUDE`) → index-only scans. **Partial index** (`WHERE status='ACTIVE'`).
* Indexes cost write speed and space; low-selectivity columns rarely help.
* Index killers: functions on the column (`WHERE lower(email)=` → expression index),
  leading wildcard `LIKE '%x'`, implicit casts, `OR` across columns.
* Workflow: `EXPLAIN (ANALYZE, BUFFERS)` → look for Seq Scan on big tables, bad row
  estimates (`ANALYZE`), nested loops over many rows, sorts spilling to disk; fix with
  indexes, rewriting (EXISTS vs IN, avoid SELECT *), keyset pagination instead of big OFFSET.
* Reference: [Indexing and performance](https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-indexing-and-performance) ·
  [Optimize a slow query with joins and aggregations](https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_4.html#-7-optimize-a-slow-query-with-joins-and-aggregations) ·
  [Efficient pagination](https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#11-how-can-you-efficiently-paginate-query-results-in-postgresql)

## C11. Isolation levels and anomalies
topic: Databases
| Level | Dirty read | Non-repeatable read | Phantom | Notes |
|---|---|---|---|---|
| Read uncommitted | possible | possible | possible | Postgres treats as RC |
| Read committed (PG default) | no | possible | possible | each statement sees a fresh snapshot |
| Repeatable read (MySQL default) | no | no | PG: no; MySQL: gap locks | PG = snapshot isolation |
| Serializable | no | no | no | PG SSI aborts conflicting txns → retry |
Also **lost update** and **write skew** (two doctors both go off call): fixed by
`SELECT … FOR UPDATE`, a constraint, or SERIALIZABLE. Postgres uses **MVCC**: readers don't
block writers; old row versions cleaned by VACUUM.

## C12. Transactions, consistency and concurrent writes / locking
topic: Databases
Keep transactions short; do no network calls inside them. Options for concurrent writes:
1. **Atomic statement**: `UPDATE stock SET qty = qty - 1 WHERE id= AND qty > 0` — check rows affected.
2. **Pessimistic**: `SELECT … FOR UPDATE` (`SKIP LOCKED` for job queues, `NOWAIT` to fail fast).
3. **Optimistic**: `version` column, `UPDATE … WHERE id= AND version=`, retry on 0 rows.
4. **Constraints** as the final guard: unique, exclusion (no overlapping bookings), check.
5. **Advisory locks** for app-level critical sections.
Across services there is no global transaction: use the **outbox pattern** and **sagas**
with compensating actions; make consumers idempotent.

## C13. Relational vs NoSQL — how to choose
topic: Databases
* **Relational (Postgres/MySQL):** structured data with relations, joins, transactions,
  constraints, ad-hoc queries. Default choice; scales further than people think (replicas,
  partitioning, Citus).
* **Key-value (Redis, DynamoDB):** lookups by key, caching, sessions, counters.
* **Wide-column (Cassandra):** huge write volume, queries known up front by partition key
  (chat messages, time series).
* **Document (MongoDB):** flexible nested documents read/written as a whole.
* **Search (Elasticsearch):** full-text, faceting. **Graph (Neo4j):** deep relationship queries.
Decide from access patterns, consistency needs, scale and team skills; polyglot persistence is
normal (Postgres as truth + Redis cache + ES for search).

## C14. Database schema design and database scalability
topic: Databases
Schema: normalise to 3NF for writes (no update anomalies), denormalise read paths
deliberately (materialised views, counters); surrogate keys + natural unique constraints;
proper types (timestamptz, numeric for money); FKs and NOT NULL; index for the queries you have.
Scaling ladder: query/index tuning → connection pooling (PgBouncer) → caching → read replicas
(watch replication lag, read-your-writes) → vertical scale → partitioning (time/hash, drop old
partitions cheaply) → sharding by tenant/user (cross-shard queries and rebalancing become
your problem; consistent hashing) → CQRS / separate analytical store (warehouse).
MySQL-specific: InnoDB clustered primary key (use sequential PKs), gap locks in RR,
`ONLY_FULL_GROUP_BY`, online schema change tools (gh-ost, pt-osc).

## C15. Idempotency
topic: Distributed systems
An operation is idempotent if doing it twice has the same effect as once. Needed because
networks retry: client timeout ≠ server failure. Techniques: client-generated **idempotency
key** stored with the result (unique constraint, return stored response on repeat);
natural keys/upserts; deterministic IDs (e.g. `job_id + scheduled_for`); consumer-side dedupe
table for at-least-once queues; conditional writes (version / ETag `If-Match`).

## C16. Consistency models and the CAP / PACELC trade-off
topic: Distributed systems
* **Strong / linearizable**: every read sees the latest write (single leader, consensus).
* **Sequential, causal, read-your-writes, monotonic reads** — weaker but useful guarantees.
* **Eventual**: replicas converge if writes stop.
* **CAP**: during a network partition choose consistency (reject some requests) or
  availability (serve possibly stale data). **PACELC**: Else (no partition) choose latency vs
  consistency. Quorums: R + W > N gives overlap (Dynamo-style).
Pick per feature: bookings/payments → strong; feeds/likes/presence → eventual.

## C17. Retries and fault tolerance
topic: Distributed systems
Retry only idempotent operations and retryable errors; exponential backoff with jitter; retry
budget; deadlines propagated; **circuit breaker**, **bulkheads**, **timeouts**, **fallbacks**;
dead-letter queues; health checks + auto-replacement; replication and failover (leader
election via Raft/etcd); graceful degradation. See HLD H8 for the full answer.

## C18. Docker — images vs containers
topic: Docker
An **image** is a read-only, layered filesystem + metadata (entrypoint, env, ports) built
from a Dockerfile; each instruction adds a layer, cached by content. A **container** is a
running (or stopped) instance of an image: the image layers + a thin writable layer +
isolated process namespace (PID, network, mount, UTS, IPC, user) + cgroup limits (CPU,
memory). Containers share the host kernel — not VMs. Good Dockerfiles: small base
(slim/distroless), multi-stage builds, copy dependency manifests before source (cache), non-root
user, `.dockerignore`, one process per container, pinned versions.

## C19. Docker — volumes and storage
topic: Docker
The container's writable layer disappears with the container. Persist data with:
* **Named volumes** (`docker volume create`, managed by Docker, best for DB data),
* **Bind mounts** (host path → container path; dev hot reload, config files),
* **tmpfs** (in memory, secrets/scratch).
In Kubernetes the equivalents are PersistentVolumes/PVCs, ConfigMaps, Secrets, emptyDir.

## C20. Docker — networking
topic: Docker
Drivers: **bridge** (default; containers on a user-defined bridge resolve each other by name
via Docker's DNS), **host** (share the host network stack, no port mapping), **none**,
**overlay** (multi-host, Swarm). `-p 8080:80` publishes container port 80 on host 8080.
In docker-compose every service joins a project network and reaches others by service name
(`postgres:5432`). Common bug: `localhost` inside a container is the container itself.

## C21. REST API design and pagination
topic: Backend
Resources as nouns (`/sheets/{id}/rows`), HTTP verbs for actions, correct status codes,
versioning (`/v1` or header), consistent error body (`code, message, details`), filtering
and sorting via query params, idempotency keys on POST, ETags for caching and optimistic
concurrency (`If-Match`), auth (OAuth2/JWT), rate limits with `429` + `Retry-After`.
**Pagination:** offset/limit (simple, slow for deep pages, skips/duplicates under inserts)
vs **cursor/keyset** (`WHERE (created_at, id) < (, ) ORDER BY created_at DESC, id DESC
LIMIT 50`, stable and index-friendly; return an opaque `next_cursor`).

## C22. Caching
topic: Backend
Where: browser/CDN, API gateway, app memory, distributed cache (Redis), DB buffer cache.
Patterns: **cache-aside** (read: cache → miss → DB → set with TTL; write: update DB then
**delete** the key), write-through, write-behind, refresh-ahead. Problems: **stale data**
(TTL + invalidate on write), **stampede** on a hot key expiry (request coalescing /
single-flight, lock, early probabilistic refresh, jittered TTLs), **penetration** (cache
negative results, Bloom filter), hot keys (local cache, key replication). Eviction: LRU/LFU.

## C23. Rate limiting
topic: Backend
Algorithms: **token bucket** (allows bursts up to bucket size, refill rate r — most common),
leaky bucket (smooth output), fixed window (boundary bursts), sliding window log (exact,
memory-heavy), sliding window counter (approximate, cheap). Distributed: Redis + Lua for
atomic check-and-decrement, keyed by user/API key/IP/tenant; return `429` with
`Retry-After` and `X-RateLimit-*` headers; fail open vs closed when Redis is down
(decide per endpoint). Where: API gateway/edge for global limits, service-level for
expensive operations.

## C24. Circuit breakers
topic: Backend
State machine per dependency: **CLOSED** (calls pass, failures counted in a sliding window)
→ **OPEN** when failure rate/slow-call rate crosses a threshold (calls fail fast or use a
fallback, for a cool-down period) → **HALF-OPEN** (allow a few trial calls) → CLOSED if
they succeed, OPEN again if not. Protects your threads/connections and gives the dependency
time to recover. Libraries: resilience4j, Polly, pybreaker, opossum (Node), Envoy outlier
detection. Combine with timeouts, retries with budget and bulkheads.

## C25. Time complexity of hash table and binary tree operations
topic: Data structures · reported
source: Smartsheet Software Engineer technical screen (Glassdoor, seen via search snippets): "problem-solving questions with arrays (no coding required, just explanation)" and "time complexity of hash table and binary tree operations".
| Operation | Hash table (average) | Hash table (worst) | Balanced BST (AVL, red-black) | Unbalanced BST (worst) | Binary heap |
|---|---|---|---|---|---|
| Search | O(1) | O(n) | O(log n) | O(n) | O(n) |
| Insert | O(1) amortised | O(n) | O(log n) | O(n) | O(log n) |
| Delete | O(1) | O(n) | O(log n) | O(n) | O(log n) (top) |
| Min / max | O(n) | O(n) | O(log n) | O(n) | O(1) (one of them) |
| Ordered iteration / range query | not supported (O(n log n) to sort) | — | O(n) / O(log n + k) | O(n) | — |
Say the why, not just the table:
* **Hash table worst case** is O(n) when many keys land in one bucket (bad hash, adversarial keys). Resizing (doubling) costs O(n) but happens rarely, so inserts are O(1) **amortised**. Java 8+ turns long buckets into trees (O(log n) worst case); Python uses open addressing.
* **BST** is O(height): log n only if balanced. Inserting sorted keys into a plain BST makes a linked list (O(n)). Self-balancing trees rotate to keep the height O(log n).
* **Tree traversals** (in-order, BFS, DFS) visit every node: O(n) time; space O(h) for recursion (DFS) or O(width) for BFS.
* **Choose:** hash table for exact lookups; balanced tree when you need order — sorted iteration, range queries, floor/ceiling (Java TreeMap, C++ map, Python sortedcontainers, database B-tree indexes).

## C26. Where can you monitor metrics?
topic: Observability · reported
source: Smartsheet Senior Software Engineer, Edinburgh (Glassdoor, seen via search snippets): "Where can you monitor metrics?"
Answer by layer, then name the tools you have used:
* **Infrastructure:** CPU, memory, disk, network per host/container — node exporter + **Prometheus**, CloudWatch (AWS), Azure Monitor, Google Cloud Monitoring; Kubernetes via kube-state-metrics / metrics-server.
* **Application (RED/USE):** request rate, errors, duration per endpoint; queue depth; worker throughput — Prometheus client libraries or **OpenTelemetry** metrics, StatsD.
* **Dashboards and alerts:** **Grafana** on Prometheus; Datadog, New Relic, Dynatrace as SaaS; alert rules → Alertmanager → PagerDuty/Opsgenie/Slack.
* **Logs and traces** complete the picture: logs in ELK/OpenSearch or Loki; traces in Jaeger/Tempo/Datadog APM, linked by trace id.
* **Databases and managed services:** RDS Performance Insights, pg_stat_statements, Redis INFO, Kafka consumer lag.
* **Business metrics:** sign-ups, sheets created, automation runs — product analytics or the warehouse.
* **Workflow engines:** Temporal exposes SDK and server metrics to Prometheus and has its own Web UI for workflow state.
Close with SLOs: pick a few user-facing metrics (availability, p99 latency) with targets, and alert on error-budget burn rather than on every CPU spike.

## C27. How are LEAD() and LAG() similar, and how are they different?
topic: SQL · window functions (DataLemur practice set)
source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
Both are window functions that read a value from another row of the same window without a self-join: `LAG(col, n, default)` looks **n rows back**, `LEAD(col, n, default)` looks **n rows ahead**, in the order given by `OVER (PARTITION BY … ORDER BY …)`. Missing rows give NULL (or the default). Uses: change since the previous day (`value - LAG(value)`), time to next event, detecting gaps and streaks, building bigrams (SQL Q16).
```sql
SELECT user_id, created_at,
       LAG(created_at)  OVER (PARTITION BY user_id ORDER BY created_at) AS prev_visit,
       LEAD(created_at) OVER (PARTITION BY user_id ORDER BY created_at) AS next_visit
FROM events;
```
* Reference: [Window functions](https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_1.html#-%F0%9D%97%AA%F0%9D%97%B6%F0%9D%97%BB%F0%9D%97%B1%F0%9D%97%BC%F0%9D%98%84-%F0%9D%97%99%F0%9D%98%82%F0%9D%97%BB%F0%9D%97%B0%F0%9D%98%81%F0%9D%97%B6%F0%9D%97%BC%F0%9D%97%BB%F0%9D%98%80)

## C28. What is the difference between a LEFT JOIN and a RIGHT JOIN?
topic: SQL · joins (DataLemur practice set)
source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
* **LEFT JOIN** keeps every row of the left table and fills the right side with NULL where nothing matches.
* **RIGHT JOIN** keeps every row of the right table instead. `A RIGHT JOIN B` = `B LEFT JOIN A` (column order aside), so most teams only write LEFT JOINs.
* **INNER JOIN** keeps only matches; **FULL OUTER** keeps both sides.
* Traps: a filter on the right table in **WHERE** turns a LEFT JOIN into an INNER JOIN — put it in the ON clause (SQL Q11); duplicate keys multiply rows (SQL Q14); `NOT IN` with NULLs returns nothing (SQL Q13).
* Reference: [INNER vs LEFT vs RIGHT JOIN](https://coderraj07.github.io/sql_for_interviews/TOP_SQL_QUERIES_2.html#1-what-is-the-difference-between-inner-join-left-join-and-right-join)

## C29. What do stored procedures do, and when would you use one?
topic: SQL · stored procedures (DataLemur practice set)
source: DataLemur "Smartsheet SQL interview questions" — company-themed practice, not a candidate report
A stored procedure (or function, in Postgres) is named SQL/procedural code saved in the database and run with `CALL proc(...)` or `SELECT fn(...)`. It takes parameters, can run several statements, use variables and control flow (PL/pgSQL), and — for procedures — control transactions.
* **Use when:** logic must run next to the data (bulk updates without round trips), the same calculation is shared by many apps or reports, you need to enforce rules every client must follow, or for maintenance jobs.
* **Avoid when:** it's business logic that changes often — it's harder to version, test, review and deploy than application code, and it ties you to one database.
* Postgres: `CREATE FUNCTION` returns values (usable in SELECT); `CREATE PROCEDURE` (v11+) can COMMIT inside.
```sql
CREATE FUNCTION conversion_rate(from_d date, to_d date) RETURNS numeric AS $$
  SELECT COUNT(*) FILTER (WHERE event = 'conversion')::numeric
       / NULLIF(COUNT(*) FILTER (WHERE event = 'impression'), 0)
  FROM ad_events WHERE event_date BETWEEN from_d AND to_d;
$$ LANGUAGE sql STABLE;
```
