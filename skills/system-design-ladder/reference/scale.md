# Scale: one server, then many

Each entry: the symptom that calls for it, the smallest fix, its cost, how to find it in code, and when to add it.

## One request, end to end

Before any box, trace one request through the code as it is:

- The **client** (browser, app, script) sends an **HTTP request** to the **server**. The server's **API** is the list of endpoints it answers; read it from the router or route files.
- The method says what the request does: GET reads, POST creates something new, PUT sets a value (replacing what was there), DELETE removes. This matters later for retries.
- The server runs the handler, and anything that must survive a restart goes to the **database** (a row in a table), not the server's memory.
- The response carries a status code: 200 worked, 429 slow down, 503 the server is too busy, 5xx something broke.

Every later problem shows up on this path, so map it first: which handlers, which queries, which outbound calls.

## Measure first: latency, throughput, p99

Trouble shows up first in these numbers, before users complain, so get them for the main actions.

- **Latency:** time for one request, from the user's action to the answer.
- **Throughput:** requests per second one server can finish. Peak traffic must stay under total throughput, or requests queue and latency climbs.
- **p99:** the time 99 of 100 requests finish within. An average hides the slow tail: if 2% of requests take 5 s and the rest 200 ms, the average looks fine (~300 ms) while p99 is 5 s, and at a million users that is thousands of people waiting.
- **Rough distances:** a round trip between continents is on the order of 150 ms. A page that makes many such trips is slow no matter how fast the server is.
- **Where to measure:** production metrics if they exist (read-only), otherwise a load test run locally. Load-test staging only with the user's OK, never production. Say which numbers are measured and which are estimates.
- **Which resource is full?** CPU, memory, database connections, request slots or queue depth. The saturated one is the bottleneck; fix that, not a guess.

## Scale up vs scale out

- **Symptom:** one server's CPU or memory near 100% at peak; latency climbs; 503 Service Unavailable.
- **First:** profile the hot path. A slow loop, a missing index or an N+1 query often explains the CPU, and fixing it is cheaper than any server.
- **Scale up (vertical):** a bigger machine. No code change. Good for steady growth; resizing usually means a restart, so it can't react to a sudden spike. Limits: cost rises faster than size, there is a ceiling, and one machine is still one point of failure.
- **Scale out (horizontal):** several ordinary servers running the same code, behind a load balancer, with stateless servers (below). Autoscaling out, or a queue, is what absorbs spikes.
- **Database connections multiply:** total connections = servers × pool size per server. Scaling out can pass the database's connection limit and take it down. Size pools to stay under it, or add a connection pooler.
- **Find it in code:** pool size settings in the database config; server count or autoscaling limits in deploy config.
- **Add when:** one server is measured as the bottleneck after the hot path is fixed.

## Load balancer and health checks

- **Symptom:** more than one server, or one server whose failure takes the whole app down.
- **Fix:** one entry point that spreads requests across servers (round robin is the simplest rule) and sends each server a periodic health check, dropping any that stop answering. Without health checks, round robin keeps sending a share of traffic to a dead server.
- **Health checks check the server, not its dependencies.** If every server's check includes the shared database, one database blip marks every server unhealthy and the load balancer drops them all. Liveness: the process answers. Readiness: this server can take traffic (started, warmed up), never a shared dependency all servers rely on.
- **Redundancy:** keep at least two of each part so one can fail without taking the app down; that includes the load balancer itself (managed ones handle this).
- **Find it in code:** deploy config (container replicas, autoscaling groups, ingress, reverse proxy), a health endpoint (`/health`, `/healthz`, `/ready`) and what it actually checks.
- **Cost:** another moving part to configure and pay for.
- **Add when:** you run two or more servers, or need one server's failure not to be an outage.

## Stateless servers

- **Symptom:** users get logged out, carts empty or uploads vanish when a request lands on a different server.
- **Fix:** a server keeps nothing about a user between requests. Sessions, carts and temp state go to a shared store (a small fast key-value store or the database), kept apart from the main data. Then any server can answer any request.
- **Find it in code:** in-memory session stores, module-level dicts or maps used as caches, files written to local disk then read on a later request, sticky-session settings on the load balancer, in-process schedulers that would run once per server.
- **Cost:** one network hop per session read; the shared store becomes something that must stay up.
- **Add when:** before running a second server. Also fixes sessions lost on every restart or deploy.

## Index, and N+1 queries

- **Symptom:** a query reads every row to find a few (full table scan); it gets slower as the table grows. `EXPLAIN` on a local copy (never `EXPLAIN ANALYZE` outside local) shows a sequential scan.
- **Fix:** an index on the column(s) you filter, join or sort by. A B-tree index finds rows in a few steps instead of reading millions, often turning seconds into milliseconds.
- **Build it online on a live table.** A plain index build can lock writes on a large table and cause an outage. Use the database's online option (for example Postgres `CREATE INDEX CONCURRENTLY`).
- **N+1:** a query inside a loop (one per item) is slow at any size, and an index won't fix it. Replace the loop with one query: `IN (...)`, a join, or the ORM's eager loading.
- **Find it in code:** `WHERE`, `JOIN`, `ORDER BY` columns in queries and ORM filters, compared against the migrations or schema for matching indexes; queries or ORM attribute access inside loops.
- **Cost:** every write also updates the index, and it takes disk. Index what queries use, not every column.
- **Add when:** a query on a hot path is measured slow or shows a scan on a large table. Don't add a cache until the slow query has the right index; a cache over a missing index hides the bug.

## Cache (cache-aside)

- **Symptom:** the same expensive answer (a count, a rendered page, a third-party lookup) is computed many times a second and is the same every time.
- **Fix (cache-aside):** the server checks the cache first. Hit: return it. Miss: ask the database, store the answer in the cache, return it. An in-memory store keeps hits fast. Keep it separate from the session store: the cache may drop entries at any time, sessions must not be dropped.
- **Stale data:** after a write, the cache still serves the old answer. Two defences, use both:
  - **Invalidation:** after the write commits, delete that cache entry. Delete, don't update: two writers updating the cache can land out of order and leave the wrong value. Refill a miss for just-written data from the primary, not a lagging replica.
  - **TTL:** every entry expires after a short time, so a lost invalidation is wrong for seconds, not forever.
- **Scope the key:** per-user or per-tenant data must have the user or tenant (and anything that changes what they may see) in the cache key, or one user is served another's data.
- **Trade-off:** a few seconds of freshness for a large drop in database load. Decide out loud whether the data can be a few seconds old. Balances, stock and permissions usually can't.
- **Find it in code:** cache `get`/`set` calls and decorators; for each cached key, find every write path that changes its source and check it deletes the key after commit; check every `set` has a TTL and per-user keys include the user.
- **Cost:** a second store to run, stale-read bugs, and a cold cache after a restart that sends all traffic to the database at once.
- **Add when:** a read is measured as a top database cost, is already indexed, and its answer can be slightly stale.
