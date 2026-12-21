# Proposed verification matrix

Every row is **unverified**. No component or component test exists. **Open** means a candidate observation is defined. **TBD** means a policy, supported profile or quantitative threshold still blocks full assessment. The [decision register](open_decisions.md) describes those dependencies. A pass on an existing application cannot close a row.

Methods distinguish host unit tests (unit), Zephyr native simulation (simulation), controlled concurrency with forced event order (controlled), repeated stress, fault injection (injection), static analysis (static), possible formal verification (model) and physical measurements (measurement). Host means a development computer, native means Zephyr native simulation, and board means future physical hardware. Model checks apply only to a future abstraction. Environments listed together indicate complementary evidence.

## [Bounded queue](bounded_queue.md)

| ID | Component | Observable acceptance criterion | Method | Environment | Limitation | Status |
|---|---|---|---|---|---|---|
| BQ-01 | Queue | Capacity one starts empty. Zero and unavailable storage fail distinctly with no live instance or retained allocation. | Unit + injection | Host, native | Requires observable resource ownership. | Open |
| BQ-02 | Queue | Overlapping operations admit a FIFO history with no duplicate deliveries and depth within 0…C across wraparound. | Controlled + stress + model | Native, host | Finite traces cannot cover all callers or interleavings. | Open |
| BQ-03 | Queue | With peer suspended, empty read and full write return without peer action. Full write reports full or approved replacement. | Controlled | Native | Cannot establish a wall-time bound. | Open |
| BQ-04 | Queue | Hold a peer, then make data or space available before, at and after expiry. Success before expiry transfers once. Timeout transfers nothing. Untimed waiter progresses when availability persists. | Controlled + unit | Native, host | Tie cases need controllable clock and acquisition order. | Open |
| BQ-05 | Queue | Saturation preserves existing order on rejection. Any replacement reports the displaced identity once. Waiting does not displace. | Simulation + stress | Native | Replacement profile awaits Q3. | TBD |
| BQ-06 | Queue | Track unique payloads through acceptance, failure, delivery and eviction. No loss of caller rights on failure or stale access after release. | Injection + static | Host, native | Custody and lifetime profile awaits X1. | TBD |
| BQ-07 | Queue | Reconstruct admission, eviction and delivery counts at each observation. Their balance equals measured depth even after rejected calls. | Unit + model | Host | Requires a consistent history, independent of counter width. | Open |
| BQ-08 | Queue | Close twice with blocked writers or empty readers. Waiters see closure or end as appropriate. No later admission succeeds. | Controlled | Native | Sampled races cannot prove all orderings. | Open |
| BQ-09 | Queue | Close a full queue, consume survivors in order, then observe end and zero pending. Completion never precedes last user exit. | Simulation + controlled | Native | Requires continued service and eventual dispatch. | Open |
| BQ-10 | Queue | At declared limits, allocation accounting stays within budget as traffic grows. Forced exhaustion leaves data intact and reports failure. | Static + injection + stress | Host, native | Storage and caller budgets await X1. | TBD |

## [Reader–writer exchange](reader_writer.md)

| ID | Component | Observable acceptance criterion | Method | Environment | Limitation | Status |
|---|---|---|---|---|---|---|
| RW-01 | Exchange | First read matches the entire initial record. Failed initialization grants no access and retains no storage rights. | Unit + injection | Host, native | Requires an initialization failure model. | Open |
| RW-02 | Exchange | Hold two readers concurrently, request a writer, then release readers separately. Writer enters only after both leave. No reader enters during exclusive access. | Controlled + model | Native, host | Model coverage depends on allowed schedules. | Open |
| RW-03 | Exchange | Every guarded sample matches one complete version. A deliberately forced mixed sample with guards bypassed triggers both overlap and consistency detectors. | Controlled + injection | Native | Use race-free field access in the control. A silent control invalidates the detector. | Open |
| RW-04 | Exchange | Reads after publication see that version or newer. Races fit a single publication order. Failed and abandoned updates remain invisible. | Controlled + stress + measurement | Native, board | Target memory ordering and cross-core coverage await X2. | TBD |
| RW-05 | Exchange | Attempt reuse while access remains live. No overwrite or reclamation occurs before permitted release. No reader modifies shared data. | Static + controlled | Host, native | Retained-copy versus scoped lifetime awaits R2. | TBD |
| RW-06 | Exchange | With conflicting access held, immediate requests report busy and expired requests never gain access later. Releasing early permits acquisition. | Controlled | Native | Distinguish grant event from delayed return. | Open |
| RW-07 | Exchange | Stop arrivals with both roles queued. With eventual dispatch and finite holds, each pending request completes or expires. | Controlled + model | Native, host | Finite runs cannot prove general liveness. | Open |
| RW-08 | Exchange | Measure bypass counts and waits for each role under sustained traffic and with a preempted low-priority holder. Compare with approved limits. | Stress + measurement | Native, board | R1 and X2 limits TBD. Observed maxima are not bounds. | TBD |
| RW-09 | Exchange | Request shutdown with holders and waiters. New and waiting access fails closed. Completion follows last release and resolution of waiters. | Controlled | Native | A stalled holder can delay shutdown indefinitely. | Open |
| RW-10 | Exchange | At the declared resource limit, excess demand fails without losing an active holder or exceeding the budget. | Static + injection | Host, native | Limits await X1. | TBD |

## [Periodic executor](periodic_executor.md)

| ID | Component | Observable acceptance criterion | Method | Environment | Limitation | Status |
|---|---|---|---|---|---|---|
| PE-01 | Executor | Valid start establishes one run. Invalid times, exhaustion and duplicate starts produce no extra schedule. | Unit + injection | Host, native | Representable range depends on the clock. | Open |
| PE-02 | Executor | Across unequal job durations, nominal times match the selected recurrence exactly in declared clock units. No early release occurs. | Unit + simulation | Host, native | Mode and rounding await P1. | TBD |
| PE-03 | Executor | Each due identity has one state. Event order is monotonic within a job and work intervals never overlap under backlog. | Controlled + model | Native, host | Requires complete event ordering at equal ticks. | Open |
| PE-04 | Executor | Separately delay eligibility and dispatch. Report each difference correctly, omit skipped samples and expose invalid clock transitions. | Unit + injection | Host, native | Clock range, rollover and precision await P1. | TBD |
| PE-05 | Executor | Finish before, exactly at and after deadline. Only late outstanding jobs record a miss, once each, even if later cancelled. | Unit + controlled | Host, native | Boundary events need a controlled timeline. | Open |
| PE-06 | Executor | A short late job can miss without overrunning. A long job with a loose deadline overruns once without missing. Equality with P is no overrun. | Unit + simulation | Host, native | Elapsed duration includes preemption. | Open |
| PE-07 | Executor | Stall for multiple periods. All due identities reconcile with the chosen replay, skip, coalescing or stop behavior. Absolute phase remains unchanged. | Unit + stress | Host, native | Policy and backlog limit await P2. | TBD |
| PE-08 | Executor | Stop before first release, while pending and during work. Stop twice. No new release or pending start follows stop and no callback follows completion. | Controlled | Native | Requires returning or cooperative work. | Open |
| PE-09 | Executor | Race cancellation against dispatch and finish. Pending cancellation prevents execution. A running request stays distinguishable from confirmed termination. Relative continuation follows P3. | Controlled + model | Native, host | Cancellation points await P3. | TBD |
| PE-10 | Executor | Inject a work failure and a clock failure. Observe identity, category and selected continuation or stop without false success. | Injection | Host, native | Fault responses await P3. | TBD |
| PE-11 | Executor | Exhaust pending and diagnostic capacity. Storage stays bounded and job totals reconcile with the trace. At the horizon observe explicit termination or lossless transfer. | Static + injection + stress | Host, native | Limits and aggregation await X1 and P2. | TBD |
| PE-12 | Executor | Compare repeated nominal, release and start traces to the selected recurrence under idle and loaded conditions. Report drift and jitter against approved limits. | Stress + measurement | Native, board | Thresholds, duration and instrumentation accuracy await X2. | TBD |
