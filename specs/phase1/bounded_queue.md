# Bounded producer–consumer queue

**Proposed.** Decouple a source of work from a slower processing thread while making loss and shutdown observable. The [temperature application](../../apps/producer-consumer/README.md) uses eight slots, immediate rejection on full and a final semaphore signal. Those choices illustrate one workload.

## Scope and assumptions

The minimum use case is one producer thread and one consumer thread sharing a live instance. Messages have a declared size bound. Delivery means a successful removal, independent of downstream processing. Persistence, processing acknowledgments, forced discard on shutdown and recovery from caller termination are excluded. See the [common timing and ordering rules](README.md).

## Proposed requirements

- **BQ-01** — Initialization shall establish an empty, open queue with fixed positive capacity C. Invalid capacity or unavailable storage shall produce a distinguishable failure without partial activation or retained resources.
- **BQ-02** — Thread operations shall support simultaneous production and consumption. Each accepted message shall occupy one position in admission order and be delivered at most once, FIFO among messages that survive any authorized eviction. Occupancy shall remain between zero and C inclusive.
- **BQ-03** — An immediate read on an open empty queue shall indicate empty. Immediate admission without space shall indicate full unless an explicitly approved replacement policy applies. Neither immediate operation shall wait for a peer.
- **BQ-04** — Blocking reads and backpressured writes shall await data and space respectively, with finite and untimed waits. A sole eligible waiter shall proceed when its condition persists. Timeout shall change neither queued data nor ownership.
- **BQ-05** — Saturation shall never silently lose a message. Rejection shall preserve all queued items. Any approved replacement shall report which admission was displaced and end its queue ownership exactly once. Blocking admission shall not evict.
- **BQ-06** — A producer shall keep its input valid until the operation resolves and retain ownership on failure. A successful custody transfer ends producer access at acceptance. Acceptance shall secure a stable value or exclusive custody through delivery or eviction. Delivery shall give the consumer a usable message for the agreed lifetime. No failed read shall convey ownership.
- **BQ-07** — At each consistent observation (one common point in the operation order), cumulative accepted admissions A, deliveries D, evictions E and current occupancy Q shall satisfy `A = D + E + Q` since initialization. Rejections and expired calls shall contribute no admissions. Each replacement counts one admission and one eviction. Logical counts need no particular public counter API.
- **BQ-08** — Closing admission shall be idempotent. It shall prevent new admissions, resolve waiting producers as closed and permit readers to consume all remaining entries. A read on the closed, empty queue shall report end of input, including for blocked readers.
- **BQ-09** — With continued consumption after closure, the queue shall reach drained state with Q zero and all surviving admissions delivered. Shutdown completion shall require drainage and quiescence. Without a consumer, retained entries may prevent completion.
- **BQ-10** — For fixed capacity, message bound and supported caller counts, component memory use shall have a documented upper bound independent of cumulative traffic. Resource failure during operation shall be reported without partial transfer or corruption. Storage and waiter budgets are TBD.

## Acceptance scenarios

Use distinct admission identities even for equal payloads. Exercise empty, one-slot and larger queues, wraparound, stalled peers and simultaneous operations. Race a slot release against expiry and closure. Drain a saturated queue and reconstruct balances from the event history. The [matrix](verification_matrix.md) defines passing observations. [Decisions](open_decisions.md) Q1–Q3 cover concurrency, ISR use and overload.
