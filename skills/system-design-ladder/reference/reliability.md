# Reliability: the day things go wrong

Slow work, repeated requests, floods and broken dependencies are normal. Design so each one stays local.

## Queue and workers

- **Symptom:** a request does slow work before answering (sending many notifications or emails, exports, fan-out, video processing); it times out, the user retries, and the work starts again.
- **Fix:** split what the user must wait for from what can happen later. The request handler (**producer**) puts one message on a **queue** and answers at once. **Workers** (consumers) take messages and do the slow part in the background; add workers when the queue grows. A large job can fan out: one message becomes many small ones.
- **Write and enqueue together (outbox):** if the handler commits to the database and then enqueues, a failed enqueue loses the work, and a worker that runs before the commit reads a row that isn't there. Write the message to an outbox table in the same transaction; a relay publishes it.
- **At-least-once delivery:** a worker confirms (acks) a message only after its side effects are done. A worker that crashes before confirming causes redelivery, and so does work that takes longer than the queue's visibility timeout (set it longer than the work). Most queues deliver at least once, sometimes more, so every consumer must be idempotent (next section).
- **Dead letter queue:** a message that fails every time is moved aside after a few tries, so a person can inspect it and it doesn't block the rest.
- **Find it in code:** loops over users or recipients inside a request handler; third-party calls (email, SMS, push, webhooks) in the request path; enqueue calls outside the database transaction; jobs without a retry limit or dead letter queue; consumers that aren't idempotent.
- **Cost:** a queue to run and monitor (its depth and the age of the oldest message are the key metrics); the user no longer gets an immediate result, so the UI must show "in progress".
- **Use the platform's queue** or the project's existing job library before adding a new one.
- **Add when:** a request's work takes longer than about a second, or a third-party call or fan-out sits in the request path.

## Idempotency

Doing it twice has the same effect as doing it once. On a network a client that gets no answer can't tell whether the request never arrived, failed halfway, or worked and the answer was lost. Retrying is right; the server must make the retry harmless.

- **Symptom:** duplicate rows, double votes, double charges, a user told twice; or a retry of something that worked returns an error because the server treats it as new.
- **Pick the tool by kind of action:**

| Action | Tool |
|---|---|
| Sets a value (a vote, a setting, a profile field) | Model it as a set, not an add (PUT, not POST). A **unique constraint** on the natural key (for example user + round) plus an **upsert** (insert or update). Repeats change nothing |
| Creates something new each time (a payment, an order) | An **idempotency key**: the client makes one random ID per action and sends it on every retry. The server first **claims** the key atomically (insert under a unique constraint on client + key, status "in progress") in the same database as the effect, does the work, then saves the answer under the key. A repeat gets the saved answer; a concurrent repeat gets 409 or "in progress"; the same key with a different request body is rejected. Pass the key on to the payment provider too |
| One message fans out into many (notifications) | Build each child's ID from what it is (round + member), never a fresh random ID, and insert it under a unique constraint before sending; a duplicate insert means already done. A rerun builds the same IDs |

- **Why claim first:** "check whether the key exists, then do the work" lets two retries arriving together both see no key and both charge.
- **HTTP methods:** GET, PUT and DELETE are meant to be idempotent; POST is not. A POST that clients retry needs a key.
- **Find it in code:** inserts with no unique constraint on the natural key; payment, order and email calls without an idempotency key (most payment APIs accept one); check-then-act key handling; queue consumers that insert or send without a unique child ID; client retry logic around POSTs.
- **Cost:** the key store needs an expiry and must be shared by all servers. Adding a unique constraint to a live table: first write a duplicate-check query for the user to run read-only, plan how to merge existing duplicates, then build the unique index online.
- **Add when:** any action can be retried by a client, a proxy or a queue. On a network, that is every write.

## Rate limiting

- **Symptom:** one client (a bot, a buggy script, a retry loop) sends far more requests than a person could; real users queue behind it. A unique constraint may already stop the extra requests from having any effect, but each one still costs server time (a key check, a database trip). Adding servers just pays for the bot.
- **Fix:** a per-client limit checked before any real work: at the gateway if there is one, otherwise the first middleware on every server, with counts in the shared store. A **token bucket** is the usual rule: each client has a bucket of N tokens refilling at R per second (for example 10 tokens, 1 per second); each request spends one; an empty bucket gets **429 Too Many Requests** (with `Retry-After`). It allows a short burst and caps the average.
- **Who is the client:** the user ID or API key when signed in; otherwise the client IP as set by your own proxy. Behind a load balancer the raw connection IP is the load balancer's, so everyone would share one bucket; a client-supplied `X-Forwarded-For` can be faked. Limit login per account as well as per IP.
- **Update counters atomically** in the shared store; read-then-write lets parallel requests through.
- **Limit by cost:** charge expensive or write actions; leave cheap reads loose so normal polling is never blocked.
- **Find it in code:** login, signup, password reset, write, search and export endpoints with no limiter; limits kept in one server's memory (each server then allows the full rate); limits keyed on the connection IP.
- **Cost:** legitimate heavy users get blocked if limits are too tight; pick limits from measured normal use.
- **Add when:** an endpoint is public, expensive or security-sensitive (login), or one client's traffic is measured far above normal.

## Timeouts, retries with backoff, circuit breakers

Splitting an app into separate services (microservices) is usually done so teams stop getting in each other's way. The cost: a call that used to be in-process becomes a network call the user waits on, and it can be slow without ever crashing. Every such call needs the protections below.

- **Symptom:** one dependency slows down and the whole app stops answering, even for pages that don't use it. Each waiting request holds one of a server's few request slots (threads, connections, workers) until all are full: a **cascading failure**.
- **Timeouts:** every outbound call (HTTP, database, cache, RPC) gets a timeout well below the user's patience. Never wait forever. Many clients default to no timeout.
- **Retries with exponential backoff and jitter:** retrying instantly after a timeout makes everyone retry together (a **retry storm**) and keeps the dependency down. Wait longer each time, add random jitter so retries spread out, cap the attempts, and retry only what is safe to repeat (reads, or writes protected by a key).
  - Retry only timeouts, connection errors, 503 and 429 (honour `Retry-After`); never other 4xx.
  - Retry at one layer only. Client, gateway and service each retrying 3 times means up to 27 calls to a struggling dependency.
  - In a user's request, one or two retries with short delays (about 100-300 ms) inside an overall deadline. Long backoff (1 s, 2 s, 4 s…) belongs in background workers.
- **Why backoff alone isn't enough:** against a service that is fully down, every request still pays for all its tries and waits (4 tries of 1 s plus waits of 1, 2 and 4 s is 11 s per page).
- **Circuit breaker:** after N failures in a row (for example 5), stop calling for a cool-off period and fail instantly. Then let one test call through (**half-open**): success closes the breaker, failure opens it again.
- **Graceful degradation:** when a non-essential dependency is down, show the page without that part (placeholders instead of ratings) and keep the core action working.
- **Find it in code:** HTTP and DB clients created without a timeout; retry loops with fixed or no delay, no cap, sleeping in request handlers, nested across layers, or around non-idempotent calls; no fallback when an optional service errors; one shared connection pool for essential and optional calls.
- **Cost:** tuning (too-short timeouts fail healthy calls); breaker state per server unless shared. Prefer the project's HTTP client or resilience library over hand-written loops.
- **Add when:** timeouts on every outbound call, always. Retries and a breaker when a dependency's failures or slowness are measured hurting other paths.

## Monitoring

- **Symptom:** users find problems before the team does.
- **Four golden signals** (from Google's SRE book), per service and per key action:
  - **Latency:** watch p99, not the average.
  - **Traffic:** requests per second, compared with known throughput.
  - **Errors:** rate of failed requests (5xx, timeouts). Count 429s separately: they mean the rate limiter is working.
  - **Saturation:** how full the busiest resource is (CPU, memory, connection pool, request slots, queue depth).
- **Logs** say what happened, one structured line per event. **Traces** follow one request across services and time each step, so the slow step stands out. A request ID passed through every call links them.
- **Alerts** on symptoms users feel (p99 and error rate of key actions), not on every internal metric.
- **Find it in code:** a metrics library and where it records; whether logs are structured and carry a request ID; whether outbound calls are traced; whether alerts exist and on what.
- **Cost:** storage and noise. Start with the golden signals on the one or two actions that matter.
- **Add when:** before real users depend on it. It is how every other "Add when" gets its number.

## The full picture at scale

A healthy request at scale: static files from a nearby CDN edge → the rate limiter → the load balancer → any healthy stateless server → idempotency key claimed in the shared store → cache for hot reads → write to the right shard's primary, delete the cached answer → answer the user → replicas catch up → slow follow-up work goes through the outbox onto a queue for workers → every hop timed out, retried sparingly or broken by a circuit breaker → the golden signals watched throughout. Only build the parts your numbers call for.

## Failure drill: break it on paper

Check a design (or an existing system) by breaking one part at a time, in your head or on a local copy, and following the main action through:

- A server dies mid-request. Does the load balancer drop it, and does the user's retry land safely on another server?
- The answer is lost on the way back to the client. Does the retry count once, and does the client see success?
- Two retries of the same request arrive at the same moment. Does exactly one do the work?
- A dependency gets slow, not down. Do timeouts and the breaker keep the core action working?
- A queue message is delivered twice, or the enqueue fails after the database commit. Does each side effect still happen exactly once?
- One client floods the service. Do other users still get through?
- The database primary fails. Does a replica take over, and which recent writes could be lost?
- Someone runs a bad `DELETE`. Can you restore to the minute before?

For each, say what the user sees and which rule from question 1 (for example "counted once") still holds. A "no" is a finding.
