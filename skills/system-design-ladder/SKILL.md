---
name: system-design-ladder
description: Designs, reviews and debugs backend systems for scale and reliability one measured problem at a time. Each component (load balancer, cache, index, read replica, shard, object storage, CDN, queue, idempotency key, rate limiter, timeout, retry with backoff, circuit breaker, monitoring) is added only when a named symptom calls for it, cheapest fix first. Use when designing a service for more users or traffic, when the user asks "will this scale", "system design" or "design for a million users", when reviewing a backend for scaling or reliability risks, or when debugging symptoms under load or on flaky networks (high p99 latency, timeouts, 503s, overload, cascading failures, retry storms, duplicate writes, votes or orders counted twice, double charges, repeated queue messages, outages, failover). Not for UI or front-end performance, slow builds or tests, a single CRUD bug, or schema design alone.
---

# System design ladder

A system diagram is a list of answers with the questions removed. Each box exists because something broke without it. This skill puts the questions back: name the problem, measure it, add the one box that fixes it, and say what that box costs. A box nobody can tie to a problem is not design, it is decoration, and someone has to run it.

## 1. Pick the mode

| Mode | Ask | Deliver |
|---|---|---|
| Design | "design X", "how should we build", "for N users" | Answers to the five questions, then the boxes in the order they become needed |
| Review | "will this scale", "review our backend" | Findings from §4 on the code as it is, each with evidence |
| Incident | "it's slow", "we got duplicates", "it fell over" | Triage first: get the golden signals for the failing action ("Measure first" in [scale.md](reference/scale.md)) and find the saturated resource or the slow step. Then the matching §3 row, checked against code, and the smallest fix |

Review and incident work write no files. Design writes only the spec the user asks for.

## 2. Five questions before any box

1. **What are we building?** The few actions users take, and the rules that must never break (for example: one vote per person, counted once; a payment charged once).
2. **How big?** Users, requests per second at the peak hour, data size, read/write ratio, where users are. A rough number beats none: 1M daily users at a 10x noon peak is a different design from 1M spread evenly.
3. **Where will it break first?** Walk the request path and find the first part that runs out: usually one server, then the database, then everything else.
4. **What are we trading?** Every box buys one thing with another: freshness for speed (cache), consistency for read capacity (replicas), simplicity for write capacity (shards).
5. **How will we know?** The number that shows it working or failing, with a target. Usually the p99 latency of the most important action, plus its error rate.

Put the answers in your reply. Ask the user for 1 and 2 once; if there is no answer, state the size you assumed and label conclusions as based on it. Never invent requirements.

## 3. Symptom → box

| Symptom you can see | Box | Detail |
|---|---|---|
| One server's CPU at 100%, requests queue, 503s | Fix the hot path, then scale up, then scale out behind a load balancer | [scale.md](reference/scale.md) |
| Users logged out or state lost when a request hits another server | Move sessions and state to a shared store | [scale.md](reference/scale.md) |
| One query reads every row, or a query runs inside a loop (N+1) | Index the filtered column; replace the loop with one query | [scale.md](reference/scale.md) |
| Same expensive answer computed again and again | Cache-aside with delete-on-write and a TTL | [scale.md](reference/scale.md) |
| The database is the only copy of the data | Backups with point-in-time restore, and a tested restore | [data.md](reference/data.md) |
| Reads overload the database after indexes and caching | Read replicas, failover, read-your-writes | [data.md](reference/data.md) |
| Writes overload the one primary | Shards with a shard key; consistent hashing for growth | [data.md](reference/data.md) |
| Big files bloat the database, backups crawl | Object storage; database keeps object keys | [data.md](reference/data.md) |
| Far-away users wait on static files | CDN in front of object storage | [data.md](reference/data.md) |
| A request does slow work while the user waits | Queue + workers + outbox + dead letter queue | [reliability.md](reference/reliability.md) |
| A retry or redelivery does the work twice | Idempotency: upsert + unique constraint, or an atomically claimed key | [reliability.md](reference/reliability.md) |
| One client floods the service | Per-client rate limit (token bucket, 429) at the front | [reliability.md](reference/reliability.md) |
| One slow dependency stalls everything | Timeouts, limited retries, circuit breaker, graceful degradation | [reliability.md](reference/reliability.md) |
| Users report problems before you see them | Golden signals, logs, traces, p99 | [reliability.md](reference/reliability.md) |

Climb in order of cost: fix the hot code path or query before adding servers, an index before a cache, a cache before replicas, replicas before shards. Open the reference file the symptom points to; if you have no numbers yet, read "Measure first" in scale.md too.

## 4. Reviewing an existing codebase

First map one main request end to end (endpoint, handler, queries, outbound calls; see "One request, end to end" in [scale.md](reference/scale.md)). Then, for each risk below, find the code that handles it or report it missing, with the file and function. Search before reading; the "Find it in code" line in each reference entry tells you what to look for.

- **Statefulness:** in-process sessions, caches or files that break when there are two servers.
- **Queries:** filters and joins on columns with no index; N+1 loops of queries; connection pools that would exceed the database's limit when servers are added.
- **Caches:** cached data with no invalidation on write, no TTL, or keys that omit the user or tenant.
- **Slow work in the request path:** emails, notifications, exports, fan-out, third-party calls the user waits on.
- **Duplicates:** POST-style inserts with no unique constraint or key; queue consumers that aren't idempotent; payment calls without an idempotency key.
- **Outbound calls:** HTTP/DB/RPC clients with no timeout; retries with no backoff or cap, at several layers, or of unsafe actions.
- **Abuse:** login, write and expensive endpoints with no rate limit.
- **Data safety:** no backups or no tested restore.
- **Visibility:** no latency, error or saturation metrics; no request ID linking logs across services.

Finish with the failure drill at the end of [reliability.md](reference/reliability.md), done on paper: break one part at a time and check the rules from question 1 still hold.

Label each finding verified in code, inferred, or not verified. Anything that breaks a question-1 rule (a lost or double-counted write, a double charge, leaked private data) ranks first at any size; rank the rest by what breaks first at the size from question 2.

## 5. Rules

- **Never touch production or shared environments.** No load tests, chaos or failover tests, `EXPLAIN ANALYZE`, heavy queries, or infrastructure and config changes there. Run things locally, or hand the user the read-only query or command to run.
- **No box without a named symptom and a number.** "We might need it" is not a symptom. Each reference entry has an "Add when" line; name what you left out and the signal that would make it necessary.
- **Say the cost of every box:** what it trades away (freshness, consistency, money, moving parts), what new failure it adds, and who runs it.
- **Prefer the platform's version.** A managed load balancer, the database's own replication, the cloud's object store and queue beat hand-built ones. Recommend them; creating cloud resources needs the user's OK.
- **Retries are normal on a network.** Any action a client or queue may repeat must be safe to repeat before you add retries.
- **A design change that is hard to undo** (sharding, a data migration, a new datastore) gets a spec with a pass/fail gate on the question-5 number, agreed before the work starts.
- **When a box is agreed and built,** record it as a decision: problem, options, choice, trade-off, rollback.

## Output

- Design: the five answers, then a numbered list of boxes in the order they become needed, each with symptom, fix, cost and its "Add when" metric, then the failure drill. Offer to save it as a spec and to draw it with `master-architecture`.
- Review / incident: findings ranked as in §4, each with file and function, the failing scenario at the stated scale, and the smallest fix.
- End with what you did not check and which numbers are estimates rather than measurements.
