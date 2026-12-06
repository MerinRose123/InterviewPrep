# Design Patterns Interview Cheat Sheet

[Study index](README.md) · Related: [OOP/SOLID](../Cheatsheets/OOP.md), [microservices](Microservices.md), [workflows](Workflow_Orchestration.md).

Choose a pattern to solve an observed design pressure. Examples are Python/Java fragments with domain types omitted. A pattern name does not establish thread safety, durability, or correct transactions.

## Contents

- [What are the 23 Gang of Four design patterns?](#what-are-the-23-gang-of-four-design-patterns)
  - [Creational patterns](#creational-patterns)
  - [Structural patterns](#structural-patterns)
  - [Behavioral patterns](#behavioral-patterns)
- [1. Strategy vs. a simple conditional?](#1-strategy-vs-a-simple-conditional)
- [2. Factory, abstract factory, and builder?](#2-factory-abstract-factory-and-builder)
- [3. Adapter vs. facade vs. decorator vs. proxy?](#3-adapter-vs-facade-vs-decorator-vs-proxy)
- [4. Observer vs. durable events?](#4-observer-vs-durable-events)
- [5. State vs. strategy vs. template method?](#5-state-vs-strategy-vs-template-method)
- [6. Command, chain of responsibility, and middleware?](#6-command-chain-of-responsibility-and-middleware)
- [7. Singleton vs. dependency-injected lifecycle?](#7-singleton-vs-dependency-injected-lifecycle)
- [8. Repository, unit of work, and ports/adapters?](#8-repository-unit-of-work-and-portsadapters)
- [9. Which distributed patterns should a senior engineer know?](#9-which-distributed-patterns-should-a-senior-engineer-know)
- [Circuit breaker](#circuit-breaker)
- [10. How do you answer “Which patterns have you used?”](#10-how-do-you-answer-which-patterns-have-you-used)
- [References](#references)

## What are the 23 Gang of Four design patterns?

The Gang of Four (GoF) catalog contains **5 creational, 7 structural, and 11 behavioral** patterns. Remember **create → compose → collaborate**.

| Category | What it answers | Patterns |
|---|---|---|
| Creational (5) | How do we create objects? | Abstract Factory, Builder, Factory Method, Prototype, Singleton |
| Structural (7) | How do we compose classes and objects? | Adapter, Bridge, Composite, Decorator, Facade, Flyweight, Proxy |
| Behavioral (11) | How do objects communicate and share responsibilities? | Chain of Responsibility, Command, Interpreter, Iterator, Mediator, Memento, Observer, State, Strategy, Template Method, Visitor |

### Creational patterns

#### Abstract Factory

Create a family of related objects through one factory interface. A provisioning service uses the same interface to obtain compute and storage clients, and the selected factory supplies both for OCI or both for AWS. This keeps provider choices consistent across products that work together.

```mermaid
flowchart TD
    service["Provisioning service"] --> factory["Cloud factory interface"]
    factory --> oci["OCI factory"]
    factory --> aws["AWS factory"]
    oci --> oc["OCI compute client"]
    oci --> os["OCI storage client"]
    aws --> ac["AWS compute client"]
    aws --> as["AWS storage client"]
```

#### Builder

Assemble a complex object in steps and validate it when building the final result. An HTTP request builder collects a URL, headers, and a timeout, then returns a request from `build()`. This helps when construction has many optional settings or constraints across settings.

```mermaid
flowchart TD
    url["URL"] --> builder["Request builder"]
    headers["Headers"] --> builder
    timeout["Timeout"] --> builder
    builder -->|build and validate| request["HTTP request"]
```

#### Factory Method

Let a base class use a product through a shared interface and let subclasses decide which concrete product to create. A report exporter calls `create_writer()` in its export workflow. CSV and JSON exporter subclasses override that method to supply their respective writers.

```mermaid
flowchart TD
    base["Report exporter"] -->|calls| method["create_writer"]
    csv["CSV exporter"] -->|overrides| method
    json["JSON exporter"] -->|overrides| method
    csv -->|creates| csvWriter["CSV writer"]
    json -->|creates| jsonWriter["JSON writer"]
```

#### Prototype

Create an object by copying an existing, configured instance. A provisioner clones a deployment configuration and overrides the region for the new deployment. Copy mutable nested values when the clone needs to change them independently.

```mermaid
flowchart TD
    prototype["Deployment prototype"] -->|clone| first["Config A"]
    prototype -->|clone| second["Config B"]
    first -->|set region| a["Deployment A"]
    second -->|set region| b["Deployment B"]
```

#### Singleton

Ensure a class has one instance within a defined runtime scope and provide an access point to that instance. Two components in the same process can retrieve the same configuration registry. Concurrent initialization must be safe, and each service replica has its own process scope.

```mermaid
flowchart TD
    api["API handler"] --> accessor["Registry accessor"]
    worker["Background task"] --> accessor
    accessor -->|returns the same instance| registry["Configuration registry"]
```

### Structural patterns

#### Adapter

Translate between an interface a caller expects and an existing interface. A storage adapter implements the application's `upload()` contract using a vendor SDK's `put_object()` call, mapping parameters and errors at the boundary.

```mermaid
sequenceDiagram
    participant App as Application
    participant Adapter as Storage adapter
    participant SDK as Vendor SDK
    App->>Adapter: upload(document)
    Adapter->>SDK: put_object(bucket, key, bytes)
    SDK-->>Adapter: Vendor response
    Adapter-->>App: Upload result
```

#### Bridge

Separate an abstraction from its implementation so the two can vary independently. Alert and status notifications define different message behavior and each delegates delivery to an injected email or SMS sender. Adding another notification type or delivery channel requires extending only that side.

```mermaid
flowchart TD
    alert["Alert notification"] --> transport["Delivery interface"]
    status["Status notification"] --> transport
    transport --> email["Email sender"]
    transport --> sms["SMS sender"]
```

#### Composite

Give individual objects and groups the same interface so clients can treat a tree uniformly. A deployment step and a group of steps both implement `run()`. A group calls `run()` on each child, which can itself be a group.

```mermaid
flowchart TD
    workflow["Deployment group"] --> validate["Validate step"]
    workflow --> provision["Provisioning group"]
    provision --> network["Create network step"]
    provision --> compute["Create server step"]
```

#### Decorator

Wrap an object with another object that implements the same interface to add behavior. A metrics wrapper around a payment gateway records how long a charge takes, and a tracing wrapper can be stacked around it. Wrapper order determines which work each layer sees.

```mermaid
sequenceDiagram
    participant Client
    participant Trace as Tracing gateway
    participant Metrics as Metrics gateway
    participant Gateway as Payment gateway
    Client->>Trace: charge(request)
    Trace->>Metrics: charge(request)
    Metrics->>Gateway: charge(request)
    Gateway-->>Metrics: Receipt
    Metrics->>Metrics: Record duration
    Metrics-->>Trace: Receipt
    Trace-->>Client: Receipt
```

#### Facade

Expose a simple entry point for a common operation across a subsystem. A provisioning facade offers `create_environment()` and coordinates networking, compute, and storage behind that call. The caller can work with one operation and one result.

```mermaid
flowchart TD
    client["API handler"] --> facade["Provisioning facade"]
    facade --> network["Network service"]
    facade --> compute["Compute service"]
    facade --> storage["Storage service"]
```

#### Flyweight

Reduce memory by sharing immutable state across many objects and keeping per-object state separate. Millions of log entries can refer to a small set of shared format descriptors, while each entry stores its own timestamp and message values.

```mermaid
flowchart TD
    first["Entry A: timestamp and values"] --> shared["Shared format descriptor"]
    second["Entry B: timestamp and values"] --> shared
    third["Entry C: timestamp and values"] --> shared
```

#### Proxy

Place a stand-in in front of a real object to control access through the same interface. A document store proxy checks permissions before forwarding a read to the real store. Other proxies can defer initialization or forward operations to a remote service.

```mermaid
flowchart TD
    client["Document API"] --> proxy["Document store proxy"]
    proxy --> decision{"Read allowed?"}
    decision -->|yes| store["Real document store"]
    decision -->|no| denied["Access denied"]
```

### Behavioral patterns

#### Chain of Responsibility

Pass a request through linked handlers. Each handler decides whether to handle the request, reject it, or pass it onward. In an API chain, authentication and quota checks can each stop the request before it reaches the endpoint.

```mermaid
flowchart TD
    request["API request"] --> auth{"Authenticated?"}
    auth -->|yes| quota{"Quota available?"}
    auth -->|no| unauthorized["Unauthorized response"]
    quota -->|yes| endpoint["Endpoint handler"]
    quota -->|no| limited["Rate limit response"]
```

#### Command

Encapsulate a request as an object with an operation and the data it needs. A scheduler dispatches a `RotateSecret` command, and a worker executes it through a vault service. This decouples the caller that schedules the work from the component that performs it.

```mermaid
sequenceDiagram
    participant Scheduler
    participant Worker
    participant Command as RotateSecret command
    participant Vault as Vault service
    Scheduler->>Worker: Dispatch command with secret ID
    Worker->>Command: execute()
    Command->>Vault: rotate(secretId)
    Vault-->>Command: Result
    Command-->>Worker: Result
```

#### Interpreter

Represent a small language's grammar as expression objects that evaluate against a context. A search filter such as `status = open AND priority = high` becomes an `AND` expression with two comparison expressions. Each comparison evaluates against the same record, and `AND` combines the results.

```mermaid
flowchart TD
    filter["Filter text"] -->|parse| andExpr["AND expression"]
    andExpr --> status["Check open status"]
    andExpr --> priority["Check high priority"]
    status --> record["Record context"]
    priority --> record
```

#### Iterator

Traverse a collection through a common interface while the iterator manages position and traversal details. A paginated user iterator yields one user at a time and fetches the next page when its current page is exhausted.

```mermaid
sequenceDiagram
    participant Caller
    participant Iterator as User iterator
    participant API as Users API
    Caller->>Iterator: next()
    alt Current page has a user
        Iterator-->>Caller: Next user
    else Current page exhausted with cursor
        Iterator->>API: Fetch page using cursor
        API-->>Iterator: Users and next cursor
        Iterator-->>Caller: First user of new page
    else No more users
        Iterator-->>Caller: End of iteration
    end
```

#### Mediator

Move coordination rules into a mediator so participants can work through it. When a shipping address changes, a checkout mediator tells the shipping component to refresh its options and the totals component to recalculate. Each component can focus on its own behavior.

```mermaid
flowchart TD
    address["Address component"] -->|address changed| mediator["Checkout mediator"]
    mediator -->|refresh options| shipping["Shipping component"]
    mediator -->|recalculate total| total["Totals component"]
```

#### Memento

Capture an object's internal state so the object can restore it later. An editor creates a snapshot before each edit, and undo history stores that snapshot as an opaque token. The editor reads the snapshot when undoing the edit.

```mermaid
sequenceDiagram
    participant History as Undo history
    participant Editor
    History->>Editor: Request snapshot before edit
    Editor-->>History: Memento
    Editor->>Editor: Apply edit
    History->>Editor: Restore saved memento
    Editor->>Editor: Restore prior state
```

#### Observer

Let subscribers register for notifications when a subject changes. When an order changes status, the order subject notifies subscribers such as a UI updater and an audit listener. Subscribers can be registered independently of the subject.

```mermaid
flowchart TD
    change["Order status change"] --> subject["Order subject"]
    subject -->|notify| ui["UI updater"]
    subject -->|notify| audit["Audit listener"]
```

#### State

Delegate an object's behavior to the object representing its current state. An order in the unpaid state can accept payment and move to paid. Its paid state handles cancellation by requesting a refund. The same cancellation operation can have different behavior in the unpaid state.

```mermaid
stateDiagram-v2
    [*] --> Unpaid
    Unpaid --> Paid: Accept payment
    Unpaid --> Cancelled: Cancel order
    Paid --> RefundPending: Cancel and request refund
    RefundPending --> Cancelled: Refund confirmed
```

#### Strategy

Define interchangeable algorithms behind a common interface and let the caller or configuration select one. A checkout service can use a fixed-discount or percentage-discount strategy without changing its checkout flow.

```mermaid
flowchart TD
    config["Discount configuration"] -->|selects| strategy["Pricing strategy interface"]
    checkout["Checkout service"] -->|calculates total| strategy
    strategy --> fixed["Fixed discount"]
    strategy --> percentage["Percentage discount"]
```

#### Template Method

Define a workflow's step order in a base class and let subclasses implement selected steps. A provisioning workflow always validates, provisions, and verifies. OCI and AWS subclasses implement the provisioning step using their respective clients.

```mermaid
flowchart TD
    base["Base provisioning workflow"] --> validate["Validate"]
    validate --> provision["Provision hook"]
    provision --> verify["Verify"]
    oci["OCI workflow"] -->|implements| provision
    aws["AWS workflow"] -->|implements| provision
```

#### Visitor

Put an operation that applies to several element types in a separate visitor. Each element's `accept()` method calls the visitor method for its own type. A cost visitor can price compute and storage resources differently, and an audit visitor can be added using the same element classes. This works best when element types stay stable because new types require updates to existing visitors.

```mermaid
sequenceDiagram
    participant Scan as Resource scan
    participant Compute as Compute resource
    participant Storage as Storage resource
    participant Visitor as Cost visitor
    Scan->>Compute: accept(visitor)
    Compute->>Visitor: visitCompute(this)
    Scan->>Storage: accept(visitor)
    Storage->>Visitor: visitStorage(this)
```

## 1. Strategy vs. a simple conditional?

**Scenario:** checkout supports multiple pricing rules owned and tested independently. Strategy encapsulates interchangeable behavior behind a contract.

```python
from typing import Protocol
class PriceRule(Protocol):
    def total(self, subtotal: int) -> int: ...

class FixedDiscount:
    def __init__(self, discount: int):
        self.discount = discount
    def total(self, subtotal: int) -> int:
        return max(0, subtotal - self.discount)

def checkout(subtotal: int, rule: PriceRule) -> int:
    return rule.total(subtotal)
```

| Choice | Prefer when | Tradeoff |
|---|---|---|
| Conditional | Few stable, local branches | Grows unwieldy with independent variation |
| Strategy | Real interchangeable algorithms | More objects/interfaces and selection logic |
| Function parameter | Small stateless behavior | Needs clear callable contract and error policy |

**Dig deeper:** how is strategy selected from tenant config safely? Where do currency, rounding, invalid input, and failure contracts live? Do not create a class per trivial expression without a maintenance benefit.

## 2. Factory, abstract factory, and builder?

| Pattern | Trigger | Tradeoff |
|---|---|---|
| Factory | Hide construction/provider selection | Can become a service locator with hidden global dependencies |
| Abstract factory | Create compatible families of components | Extra abstraction; useful only if family consistency matters |
| Builder | Many optional fields with validation | Required/invalid combinations must still be enforced |

```java
HttpRequest request = HttpRequest.newBuilder(URI.create("https://example.com/orders"))
    .timeout(Duration.ofSeconds(2))
    .header("Accept", "application/json")
    .GET()
    .build();
```

**Scenario:** an OCI/AWS provider factory returns matching compute/storage adapters. Avoid exposing provider-specific objects everywhere if your domain needs a stable port, but do not erase meaningful capabilities into a misleading lowest-common-denominator interface.

**Dig deeper:** who owns and closes pooled clients returned by a factory? Why is `new Client()` per request often different from a shared managed client?

## 3. Adapter vs. facade vs. decorator vs. proxy?

| Pattern | Changes | Example | Trap |
|---|---|---|---|
| Adapter | Interface/representation | Map vendor SDK errors into domain failures | Losing retryability/error details |
| Facade | Simplifies a subsystem | One provisioning entry point coordinating several services | Growing into a god object |
| Decorator | Adds behavior under same contract | Metrics around payment gateway | Wrapper order changes meaning |
| Proxy | Controls access/lifecycle/location | Spring transaction proxy / remote client | Self-invocation or remote failures differ from ordinary calls |

```python
class TimedGateway:
    def __init__(self, wrapped, clock, record):
        self.wrapped, self.clock, self.record = wrapped, clock, record
    def charge(self, request):
        start = self.clock()
        try:
            return self.wrapped.charge(request)
        finally:
            self.record(self.clock() - start)  # recorder must not mask business result
```

**Dig deeper:** retry outside metrics measures attempts differently from metrics outside retry. Authentication around a client does not mean every operation is authorized. A remote proxy cannot hide distributed failure semantics safely.

### Java adapter and decorator example

```java
interface PaymentPort { Receipt charge(PaymentRequest request); }
final class VendorAdapter implements PaymentPort {
    private final VendorClient client;
    VendorAdapter(VendorClient client) { this.client = client; }
    public Receipt charge(PaymentRequest request) {
        return mapReceipt(client.pay(mapRequest(request)));
    }
    // mapRequest/mapReceipt translate vendor types and domain semantics.
}
final class MeteredPayments implements PaymentPort {
    private final PaymentPort next;
    MeteredPayments(PaymentPort next) { this.next = next; }
    public Receipt charge(PaymentRequest request) {
        long start = System.nanoTime();
        try { return next.charge(request); }
        finally { recordDuration(System.nanoTime() - start); }
    }
}
```

The adapter changes the interface boundary; the decorator retains it while adding behavior. Metrics callbacks should not replace a successful payment with an unrelated metrics failure.

**Dig deeper:** should retry wrap metrics or metrics wrap retry? One counts whole operations; the other can count attempts. Where is the idempotency key generated and retained?

## 4. Observer vs. durable events?

Observer notifies subscribed listeners when something changes. In-process listeners are useful for local reactions but can lose work on crash and can make synchronous errors/order surprising. A broker/outbox adds a durability boundary, not merely a different callback syntax.

| Mechanism | Strength | Cost |
|---|---|---|
| Synchronous observer | Immediate local reaction | Listener latency/failure affects caller |
| Async in-process observer | Decouple local timing | Process crash can lose queued work |
| Durable event + outbox | Recoverable delivery intent | Duplicate handling, lag, schema evolution |

**Dig deeper:** listener A succeeds and listener B fails—what is the invariant? Can replay send the same email twice? Are listeners part of the same transaction or reacting after commit?

## 5. State vs. strategy vs. template method?

State changes behavior as an object's lifecycle changes; strategy selects an algorithm; template method fixes an algorithm skeleton while subclasses implement selected steps.

```python
ALLOWED = {
    "CREATED": {"RESERVED", "CANCELLED"},
    "RESERVED": {"PAID", "CANCELLED"},
    "PAID": {"CONFIRMED", "REFUND_PENDING"},
}
def validate_transition(current, target):
    if target not in ALLOWED.get(current, set()):
        raise ValueError("invalid order transition")
```

An enum/table can be enough; dedicated state classes help when behavior per state becomes substantial. Persist transitions with version/lock checks for concurrent changes.

**Dig deeper:** in-memory state cannot recover a workflow after restart. Template-method hooks couple subclasses to base lifecycle; composition often makes varying steps easier to test.

## 6. Command, chain of responsibility, and middleware?

Command represents an action as data/object; middleware/chain passes a request through ordered handlers. Useful for jobs, undoable local actions, validation pipelines, and request filters.

```text
request -> correlation -> authentication -> authorization -> rate limit -> handler
```

Order matters: tenant identity may be needed before applying a tenant quota. A command intended for durable execution needs a versioned schema, operation identity, authorization, and retry policy; serializing an arbitrary Python callable is not a safe durable API.

**Dig deeper:** undo is not always possible for external effects. Does a chain stop on failure? How are partial side effects handled? Which middleware sees an error raised before the handler?

## 7. Singleton vs. dependency-injected lifecycle?

| Scope | Meaning | Risk |
|---|---|---|
| Process singleton | One instance under that process/class-loader convention | Shared mutable state and test coupling |
| Spring singleton | One bean per definition/container | Not automatically thread-safe |
| Cluster leader | One authoritative owner under protocol | Needs election, fencing, and failure handling |

Do not use a singleton object to claim “only one scheduler runs across replicas.” Use durable coordination and idempotent work design. Explicit ownership/lifecycle injection usually makes clients and caches easier to test than global accessors.

**Dig deeper:** can a singleton hold request/tenant state? Why can tests accidentally share stale state? What happens with two application contexts or multiple worker processes?

## 8. Repository, unit of work, and ports/adapters?

A repository exposes domain-oriented persistence operations; a unit of work coordinates tracked changes within a transaction; ports/adapters separate application contracts from infrastructure implementations.

| Benefit | Cost to defend |
|---|---|
| Replace vendor details behind owned contracts | Mapping and contract maintenance |
| Test domain rules without a database | Unit fakes cannot prove SQL/locking correctness |
| Explicit transaction boundary | Generic repositories can hide inefficient queries |

**Scenario:** `reserve_inventory` can be a better repository operation than exposing generic `get/set` that encourages race-prone read-modify-write. Avoid pretending one generic abstraction can erase every SQL/NoSQL capability difference.

## 9. Which distributed patterns should a senior engineer know?

| Pattern | Problem | Key caveat | Deep dive |
|---|---|---|---|
| Outbox/inbox | DB/event boundary and duplicate effects | Delivery still needs retries/dedup | [Messaging](../Cheatsheets/Kafka.md) |
| Saga | Multi-service business workflow | Compensation can fail | [Distributed systems](Distributed_Systems.md) |
| Circuit breaker | Avoid repeated calls to unhealthy dependencies | Failure policy, probe behavior, and state scope | [Circuit breaker](#circuit-breaker) |
| Bulkhead | Isolate resource usage between workloads | Limits and queues need capacity budgets | [Microservices](Microservices.md#5-timeouts-retries-circuit-breakers-bulkheads) |
| CQRS | Different read/write needs | Projection lag and operations | [Microservices](Microservices.md) |
| Strangler migration | Incrementally replace legacy paths | Data ownership during coexistence | [Microservices](Microservices.md) |
| Cache-aside | Reuse expensive reads | Stale data and stampedes | [Caching](Caching_Performance.md) |
| Reconciliation loop | Recover desired vs. actual state | Concurrent/stale controllers | [Workflows](Workflow_Orchestration.md) |

## Circuit breaker

A Circuit Breaker is a resilience design pattern: it temporarily rejects calls to an unhealthy dependency, then probes whether calls can resume. It is commonly discussed as an architectural/distributed-systems pattern rather than one of the original Gang of Four object-design patterns.

### States and recovery

| State | Behavior | Transition |
|---|---|---|
| Closed | Allow calls and observe relevant failures | Open when the configured failure policy is met |
| Open | Reject calls quickly without calling the dependency | After a recovery interval, allow limited probes |
| Half-open | Admit a limited trial workload | Close on the configured success condition; reopen on failure |

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: Failure threshold reached
    Open --> HalfOpen: Recovery interval elapsed
    HalfOpen --> Closed: Recovery probes succeed
    HalfOpen --> Open: Recovery probe fails
```

**Example:** a failing payment provider causes requests to occupy resources until timeout. The breaker stops repeated attempts and returns an explicit unavailable/pending outcome. It must not turn a failed payment into a fabricated success. Half-open probes prevent immediately flooding a recovering dependency.

### Circuit breaker vs. related controls

| Control | Responsibility |
|---|---|
| Circuit breaker | Stop repeated calls to a dependency judged unhealthy |
| Timeout | Bound how long an attempt waits |
| Retry | Repeat a classified transient failure within a budget |
| Bulkhead | Limit resource sharing and isolate failure impact |
| Rate limiter | Bound admission over time |

Use these together where required. A breaker cannot replace an I/O timeout or a concurrency bound. Retry/breaker wrapper order affects what gets counted; do not retry an open-circuit rejection in a tight loop. Thresholds, failure classification, probe count, and state scope depend on the implementation. [Circuit Breaker pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker).

### Python implementation example

Requires `pybreaker`; `payment_client` is an application collaborator. The values below are illustrative, not universal production settings.

```python
import pybreaker

# Keep one breaker per dependency, shared across requests in this process.
payment_breaker = pybreaker.CircuitBreaker(
    fail_max=3,       # open after 3 consecutive failures
    reset_timeout=30  # after 30 seconds, allow a trial call
)

@payment_breaker
def charge_payment(payment_id):
    return payment_client.charge(payment_id, timeout=2)

try:
    charge_payment("pay-123")
except pybreaker.CircuitBreakerError:
    # The breaker is open; return a fallback or report the service unavailable.
    print("Payments are temporarily unavailable")
```

Count only failures that indicate a dependency problem. For example, a bad customer request should usually not open a breaker. `pybreaker` supports excluded exception types. Always set a timeout on the underlying network/database call too; a breaker cannot help while a call hangs forever. A normal in-memory breaker is local to one process. `pybreaker` can use Redis storage when several processes need to share breaker state. Its async support is for Tornado; don't assume the decorator works directly with `asyncio` coroutines.

### What should you test and monitor?

Verify opening after the relevant failure policy, fast rejection while open, bounded half-open probes, recovery, business-error exclusion, and behavior under concurrent calls. Track state transitions, rejected calls, dependency latency/errors, and fallback outcomes. An in-process breaker is not automatically shared by every service replica.

Library API and optional shared-state support: [PyBreaker documentation](https://github.com/danielfm/pybreaker).

## 10. How do you answer “Which patterns have you used?”

Use a real problem → design pressure → chosen pattern → smallest code/architecture explanation → alternative rejected → failure case → evidence. Separate a pattern you recognize from one you personally implemented. Do not rename every ordinary class a factory or every function a strategy.

**Practice:** adapt two cloud providers, decorate a gateway with metrics, model an upgrade state machine, and explain why a durable command/outbox is needed after a crash. Test substitutability, wrapper ordering, transition races, and partial failure.

## References

- [Python protocols](https://docs.python.org/3/library/typing.html#typing.Protocol)
- [Java HttpRequest builder](https://docs.oracle.com/en/java/javase/21/docs/api/java.net.http/java/net/http/HttpRequest.Builder.html)
- [Spring AOP proxies](https://docs.spring.io/spring-framework/reference/core/aop/proxying.html)
- [Azure architecture patterns catalog](https://learn.microsoft.com/en-us/azure/architecture/patterns/)
