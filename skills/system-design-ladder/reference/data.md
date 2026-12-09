# Data: past one database, and big files

Backups keep the data safe. Replicas copy the data so you can read more and survive a machine failure. Shards split the data so you can store and write more. Big files go to a store built for them and reach users from nearby.

## Backups first

- **Symptom:** the database is the only copy; one dead disk, bad migration or mistaken `DELETE` loses data.
- **Fix:** automated backups with point-in-time restore, kept apart from the database, and a restore you have actually tested. Managed databases offer this; check it is on.
- **Replicas are not backups:** a replica copies a bad `DELETE` or a broken migration within a second.
- **Find it in code:** infrastructure or database config for backup and retention settings; a documented, tested restore.
- **Add when:** before there is any data you can't lose.

## Read replicas and failover

- **Symptom:** after indexes and a cache, reads still overload the database; or one machine's failure means an outage.
- **Fix:** one **primary** takes every write and streams each change to two or more **read replicas**; servers spread reads across the replicas. If the primary dies, a replica is promoted (**failover**), ideally automatically.
- **Replication lag:** replicas are behind, usually well under a second, but minutes under heavy load, so they are **eventually consistent**. A user who writes and then reads from a replica may not see their own change and think it failed. Monitor the lag.
- **Read-your-writes:** after a user writes, read their own data from the primary (for that request, or for a window longer than the measured lag). Everything else can read replicas.
- **Failover can lose writes:** with asynchronous replication, the last writes that hadn't reached the replica are gone when it is promoted. If that is unacceptable for some data, use synchronous replication for it and accept slower writes.
- **Find it in code:** database connection config (one URL or a writer/reader pair), which code paths use the reader, and whether a read right after a write goes to the primary.
- **Cost:** stale reads to design around, more machines, and failover to test. Replicas do not help writes: every replica must apply every write too.
- **Add when:** reads are measured as the bottleneck after indexes and caching, or one machine's failure must not be an outage.

## Sharding

- **Symptom:** writes overload the single primary; adding replicas doesn't help.
- **Fix:** split the data into **shards**, each a separate database with its own primary and replicas. A router picks the shard from a **shard key**.
- **Choosing the shard key:** pick the value most requests already scope to (a tenant, group or account), so a common request hits one shard. A key that forces most requests to ask every shard defeats the point.
- **Hot spots:** one huge tenant puts all its load on one shard while others sit idle. Fix for that key only: split it by a second value (for example the member ID) across shards; reads for it now ask every shard and add up, so cache that total.
- **Resharding:** with a simple `key mod N` rule, going from N to N+1 shards moves most of the data (about 80% going from 4 to 5).
- **Consistent hashing:** place keys and shards on a ring by hash. A key's spot never depends on how many shards there are, so it doesn't move when shards are added. Each key belongs to the next shard clockwise; each shard takes several spots so slices even out. Adding a shard moves only about its fair share (about 1/N of the data). Many datastores do this for you.
- **Find it in code:** whether one tenant/group/account ID is on every hot query (the natural key); cross-tenant queries and joins that sharding would break; any `mod` routing.
- **Cost:** high and hard to undo. Cross-shard queries, transactions and joins get hard; migrations run per shard. Prefer a bigger primary, fewer writes (batching, queues) or a datastore that shards itself before hand-rolling this. Needs a spec with a gate.
- **Add when:** writes on the primary are measured as the bottleneck after scaling it up and cutting avoidable writes.

## Object storage

- **Symptom:** images, video, uploads or exports stored in the database or on server disk; the database and backups balloon, servers spend time streaming bytes.
- **Fix:** files go to object storage (a managed service built for many large files; each object is the file plus a little metadata, with its own address). The database stores the object key and metadata, not a URL that expires. The rule behind it: each kind of data lives in the store built for it.
- **Uploads:** clients upload directly with a short-lived signed URL, so the bytes never pass through your servers. Limit size and content type on the signed URL, and keep the bucket private unless the files are truly public. Store a small preview alongside large originals and load the original only on demand.
- **Find it in code:** BLOB/bytea columns, base64 file data in JSON, writes to a local `uploads/` folder, file bytes passed through API handlers, stored signed URLs.
- **Cost:** another service and its permissions; deleting a record must also delete its files (or a cleanup job must).
- **Add when:** the app stores user files at all. Moving files out later is a migration.

## CDN

- **Symptom:** users far from your servers wait seconds for images, scripts and styles; each request crosses an ocean.
- **Fix:** a CDN: edge servers around the world that cache files near users. First request in a region misses and fetches from the origin (object storage or your server); later ones are served from the edge.
- **Only for content that is the same for everyone:** static assets, public images, scripts. Personal, private or live data (counts, carts, anything per user) still goes to your servers.
- **Find it in code:** how static assets and uploads are served (from the app server or a CDN domain), cache headers (`Cache-Control`), and whether asset file names change when content changes (so long cache times are safe).
- **Cost:** cache purges when content changes, and a risk of caching private data if headers are wrong. Check that personal responses are marked `private` or `no-store`.
- **Add when:** a meaningful share of users is far from the servers, or static files are a large part of page load time.
