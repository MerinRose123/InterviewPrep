# System design interview questions

## 1. Design a chatbot like ChatGPT

> Design a chatbot that supports multi-turn conversations, stores chat history, and streams responses. Walk through the high-level design and database schema. How would you handle context limits, concurrent messages, and interrupted responses?

I’d use a chat API to authenticate the user, verify conversation ownership, and persist the user message with a client-generated request ID. A generation service would build the prompt and call the model. The API would stream response chunks using server-sent events and save the assistant reply with a status such as generating, completed, or failed.

I’d store conversations and messages in separate tables and index messages by conversation ID and sequence number. I’d allow one active generation per conversation to keep message order predictable. For long chats, I’d fit recent messages and a summary of older turns into the model’s context window. A reconnecting client could fetch the current generation status, and a repeated request ID would return the existing generation. I’d cap concurrent generations per user and monitor time to first token, completion latency, and token usage.

## 2. Design a food delivery system

> Design a food delivery system where customers browse menus, place orders, and track deliveries. Walk through the high-level design and database schema. How would you handle payment failures, restaurant rejection, and two couriers accepting the same delivery?

I’d define components for restaurant and menu browsing, order management, payments, and courier dispatch. The order service would record the order and its item prices at checkout, then coordinate payment authorization, restaurant acceptance, and dispatch. I’d publish order state changes through a transactional outbox so tracking and notifications can update asynchronously.

I’d use a relational database for restaurants, menu items, orders, order items, payments, and deliveries. I’d index orders by customer and creation time and keep the latest courier location in a separate store suited to frequent updates. I’d enforce valid order state transitions, use idempotency keys for checkout and payment requests, and release the payment authorization if the restaurant rejects the order. Dispatch would assign the courier with an atomic update that succeeds only while the delivery is unassigned.

## 3. Design a centralized logging service

> How would you design a centralized logging system for an application with multiple microservices? How would you follow a single request across services, including asynchronous jobs, and handle traffic spikes or a log storage outage?

I’d emit structured logs with a timestamp, severity, service name, environment, and a request or trace ID. I’d propagate that ID through HTTP calls and message headers so engineers can search for events from the same request. I’d redact secrets and sensitive fields before logs leave the service.

I’d use collectors to batch and forward logs to a searchable store. Bounded buffering would let collectors absorb short spikes and outages without blocking application requests. If buffers fill, I’d prioritize error logs, track dropped entries, and alert on forwarding lag. I’d set retention and access policies based on how the logs are used.

## 4. Design a notification service

> How would you design a notification service that accepts requests from multiple services and delivers email, SMS, and push notifications? How would you handle user preferences, traffic spikes, provider failures, and duplicate requests?

I’d accept requests with an idempotency key, persist each notification, and use a transactional outbox to queue it for delivery. Channel-specific workers would apply user preferences and provider rate limits, then record status per channel. Separate queues would let each channel scale independently.

I’d retry transient failures with bounded exponential backoff and route exhausted retries to a dead-letter queue. I’d use provider idempotency keys where supported and reconcile ambiguous timeouts before resending when possible. I’d use provider callbacks to track delivery and monitor queue age, failure rates, and delivery latency.

## 5. Design a chatbot for customer and order data

> Design a chatbot that answers customer questions about their orders using customer, billing, and order data stored in relational databases, along with product or service documents. Assume medium traffic and medium data volume. How would you handle conversational context, retrieve answers, and keep customer data safe?

I’d put an authenticated API or WebSocket gateway in front of a chat service. The gateway establishes the user identity; every data request is authorized for that user and tenant. I’d store conversations and messages in a relational database, keyed by conversation and ordered by sequence. A Redis cache can hold short-lived session state, but the database remains the durable history. I’d cap concurrent generations per conversation and use a request ID so a reconnect or retry does not create duplicate turns.

For product and service documents, I’d index approved content for retrieval and provide the model only the relevant passages with source references. For customer, billing, and order facts, I would not let the model issue arbitrary SQL. The service would map supported intents to parameterized, read-only queries or narrowly scoped tools, enforce row-level authorization in the data layer, limit returned fields and rows, and log access. The model can explain the authorized results but cannot change orders or billing. I’d protect against prompt injection in retrieved documents, redact sensitive values, and monitor answer quality, access denials, latency, and token use.

```mermaid
flowchart LR
    U[Customer] -->|Authenticated chat| G[API / WebSocket gateway]
    G --> C[Chat service]
    C <--> S[(Conversation and message store)]
    C --> O[Intent and policy layer]
    O -->|Scoped, read-only query| R[(Customer, billing, and order DB)]
    O -->|Search approved content| V[(Product/service document index)]
    R -->|Authorized facts| O
    V -->|Relevant passages with sources| O
    O --> M[Language model]
    M -->|Response grounded in retrieved data| C
    C -->|Stream response| G
    G --> U
```

The model receives only the authorized database results and retrieved document passages. It does not connect directly to either data store.

## 6. Design a multi-tenant advertiser analytics dashboard

> Design a dashboard where advertisers request visualizations for a date range using data from multiple tables. Include an API gateway, query builder, company-specific configuration for tables and charts, a recommendation service, and an analytical store such as Databricks. How would you isolate advertisers and keep queries responsive?

I’d authenticate the user at the gateway and resolve the advertiser from trusted identity or membership data, never from an unchecked request parameter. A dashboard API would validate the date range and requested chart or table against that advertiser’s saved configuration. The query builder would accept typed filters, metrics, dimensions, and sort options, then map them to an allow-listed schema and produce parameterized SQL. It would enforce tenant filters or use warehouse-native row-level policies as defense in depth, apply timeouts and result-size limits, and reject arbitrary SQL.

I’d send analytical queries to the warehouse through a bounded query service, with workload limits and caching keyed by advertiser, normalized query, and data version. Large or slow requests could run asynchronously and return a job ID; smaller ones could return a bounded result for charting. A recommendation service can use permitted aggregated history and expose its confidence or basis. Per-advertiser configuration should be versioned and validated when edited. I’d monitor query latency, scanned bytes, queue age, cache hit rate, and authorization failures, and test explicitly for cross-advertiser leakage.

## 7. Design a centralized rate-limiting platform

> Design a centralized rate-limiting platform used by multiple applications. It must handle high throughput, configurable limits by user, API key, IP address, and tenant, and support multiple rate-limiting algorithms. Keep the added request overhead below 5 ms. Explain the architecture, decision path, configuration flow, scaling strategy, and failure behavior.

### Requirements and API contract

I’d clarify whether the 5 ms requirement is a p99 budget and whether each limit must be exact across all app instances or may allow bounded overshoot during failures. I’ll assume a p99 incremental latency target, shared limits across applications in one region, and exact multi-dimension decisions during normal operation. A global limit spanning regions needs an explicit consistency/latency tradeoff.

Applications call a small SDK or sidecar API with the authenticated identity, tenant, API key fingerprint, source IP, route, and request cost. The platform derives keys from trusted identity data; it does not trust a caller-supplied tenant ID or forwarded IP unless a trusted proxy authenticated that header. A decision returns `allowed`, the matched policy IDs, remaining budget, and a retry time. Applications reject a denied request with HTTP 429 and `Retry-After`; the internal decision API should avoid returning sensitive raw identifiers.

### Architecture and request path

```mermaid
flowchart LR
    subgraph APPS[Applications]
        A1[Application A]
        A2[Application B]
        SDK[SDK or local sidecar]
    end
    A1 --> SDK
    A2 --> SDK
    SDK -->|Check identity, route, cost| GW[Regional decision endpoint]
    GW --> AUTH[Trusted identity and IP normalization]
    AUTH --> POL[Versioned policy cache]
    POL --> ROUTE[Select all applicable policies]
    ROUTE --> OWNER[Consistent-hash decision owner<br/>tenant and subject state]
    OWNER --> ATOMIC[Atomic check and consume<br/>all dimensions or none]
    ATOMIC <--> STATE[(Sharded hot limiter state<br/>token/window counters)]
    ATOMIC --> DEC[Allow or deny + retry metadata]
    DEC --> SDK
    SDK -->|Allow| HANDLER[Application handler]
    SDK -->|429 + Retry-After| CLIENT[Client]

    CP[Admin API / policy editor] --> VALIDATE[Validate, version, audit]
    VALIDATE --> CONFIG[(Durable policy store)]
    CONFIG -->|Watch / publish version| POL
    OBS[Metrics, traces, audit events] -.-> GW
    OBS -.-> OWNER
    OBS -.-> CP
```

The control plane stores policies durably and publishes validated, versioned updates. It stays out of the request path. The data plane keeps active policies hot and makes decisions in a regional service close to the applications. For the latency target, I’d use pooled gRPC, avoid per-request DNS/TLS setup, keep state in the same region/AZ as the decision owner, and benchmark end-to-end p99 under realistic load. A remote call to another region cannot reliably meet a 5 ms overhead budget.

For each request, the decision service derives the applicable keys, for example `tenant:T7`, `api-key:K9`, `user:U42`, and `ip:203.0.113.8`, plus route or method where configured. It fetches their policies, then checks the tenant, API-key, user, IP, and any route-specific buckets. It consumes capacity only if every applicable policy allows the request; otherwise it returns the tightest retry time and consumes none. This prevents a request rejected by one dimension from accidentally spending another dimension’s quota.

To preserve that all-or-none decision at high throughput, I’d route all state for a decision scope to one owner and run one atomic check-and-consume operation there. A practical partition key is the tenant (with per-tenant user/API/IP counters colocated), which makes a very large tenant a potential hot partition. If an IP limit must be shared across tenants, that IP counter is a different scope; enforcing it together with a tenant counter exactly requires cross-shard coordination. I’d make the consistency choice explicit: use a shared owner/coordination path for strict enforcement, or distribute leased sub-budgets with a documented bounded overshoot for the low-latency, high-throughput path. I’d monitor hot keys and use hierarchical token leases or tenant sub-budgets to spread hot tenants across owners. If strict global tenant limits are mandatory, retain a single serialization point for that tenant and scale its owner carefully.

### Algorithms and policy configuration

Each policy selects an algorithm and parameters. I’d expose a small validated configuration model: scope/key dimensions, route match, algorithm, limit/rate, burst capacity, window or refill interval, request cost, enforcement mode, effective time, and failure policy. Policies have a stable ID and version, an owner, audit history, and optional expiry. Changes are validated, staged, then published; data-plane instances acknowledge the active version. During propagation, decisions include or log the version used.

| Algorithm | Good fit | Tradeoff |
|---|---|---|
| Token bucket | General API limits; configured refill rate plus burst capacity | Allows bursts up to bucket capacity; needs atomic refill and consume |
| Sliding window counter | Smoother approximation to a rolling quota with bounded memory | Approximate near window boundaries |
| Sliding log | Exact rolling window for low-volume or high-value quotas | Stores timestamps per request; memory and write cost grow with traffic |
| Fixed window | Simple, inexpensive quotas such as requests per calendar minute | Boundary bursts can approach twice the nominal limit |
| Leaky bucket / paced queue | Smooth downstream work at a steady rate | Queueing adds latency; queue size and deadlines must be bounded |

I’d make token bucket the default for interactive API traffic, then choose another strategy when a product requirement justifies its storage or burst behavior. The request’s cost can be greater than one for expensive operations. Separate policies can use different algorithms, but the platform should define conflict behavior when several limits apply: a request is allowed only when all of them allow it.

### Throughput, availability, and operations

I’d partition state by a stable hash and scale decision owners horizontally. Keep exact counters only for dimensions that require exact enforcement; use TTLs for inactive keys and cap key creation to resist attacker-created identity cardinality. Hash or HMAC user and API-key identifiers in storage and telemetry. IP limits need care around shared NATs, IPv6 prefix choices, and proxy trust; IP should generally complement authenticated identity rather than replace it.

Use bounded queues and backpressure; do not let limiter overload create an unbounded request backlog. Apply the failure policy by endpoint: fail closed for costly or abuse-sensitive operations, and consider fail open for low-risk availability-critical reads, with an emergency local coarse limit. Expose this choice in policy and alert when fallback is active. State loss on failover can temporarily reset budgets; replicate hot state or restore conservative snapshots where needed, while documenting whether the result is exact or allows overshoot. A regional outage should not silently route every request to one central region and violate the latency target.

I’d monitor allow/deny rates by policy and application, decision latency percentiles, state-store latency, hot partitions, cache/policy version lag, fallback use, and rejected retries. Cardinality-sensitive metrics should use bounded labels; raw user or API key values belong nowhere in general metrics. Load tests should cover burst traffic, hot tenants, policy rollout, owner failover, clock skew, concurrent requests at a bucket boundary, and whether multiple dimension checks remain atomic. The detailed algorithm tradeoffs are in [Token bucket vs. leaky bucket vs. windows](../System_Design/Algorithms_Data_Structures.md#7-token-bucket-vs-leaky-bucket-vs-windows).
