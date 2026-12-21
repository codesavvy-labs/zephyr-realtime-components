# Phase 1 behavioral specifications

**Proposed for review.** No reusable component has been implemented or verified. The [existing applications](../../docs/architecture.md) illustrate workloads. Their passing tests, capacities, priorities, timeouts and synchronization mechanisms do not establish component requirements.

| Candidate | Question for review |
|---|---|
| [Bounded queue](bounded_queue.md) | What happens to each message when storage fills or admission closes? |
| [Reader–writer exchange](reader_writer.md) | Which publication can a reader observe, and when can each side make progress? |
| [Periodic executor](periodic_executor.md) | How are due, late and missed jobs distinguished during execution and shutdown? |

## Reading and maintaining the specifications

Each document opens with purpose, scope, exclusions, operating assumptions and evidence from the examples. Numbered statements cover functional behavior, concurrency, invariants, resource limits, lifecycle and failures. Each ends with verification scenarios and links to [open decisions](open_decisions.md). The [verification matrix](verification_matrix.md) supplies one acceptance criterion and evidence plan per statement.

- IDs consist of a component prefix and permanent sequence number. Keep IDs when moving text. Retire superseded IDs without reuse and assign new IDs to split requirements.
- **Shall** denotes a proposed obligation. **Objective** identifies a target whose acceptance needs more evidence or owner approval. A conditional obligation applies only when its profile is selected. Alternatives and scenarios do not independently impose requirements.
- **TBD** means no approved value or choice exists. No timing threshold follows from a default workload, simulator clock resolution or observed maximum.
- Observable events describe behavior, independent of API shape. Concurrent operations may be ordered anywhere between invocation and response consistent with completed-before-invoked order. An operation has one outcome. A failure cannot later become a success.
- For timed resource acquisition, no-wait means no waiting for availability. For a positive finite wait, measure one monotonic budget from entry, without resetting it on retry. Acquisition must occur before expiry. Expiry wins an exact tie. A response may arrive later because of dispatch delay. A terminal state reached before expiry ends an unresolved wait for the affected operation. Closing queue admission does not end a read while data remains. A grant preceding closure or expiry stands even if its response is delayed. Untimed waits remain subject to shutdown.
- Quiescence means no active users, outstanding component access to caller storage or unresolved calls. Callers keep instances and required storage alive through quiescence and do not destroy active threads. Progress assumes a functioning scheduler, eventual dispatch of eligible threads and completion of admitted work.

## Evidence expectations

For a future evaluation, identify the requirement, profile, source and dependency revisions, local changes, target, timebase, priorities, workload and observed events. Compare the trace against the criterion and record limitations, including unreached cases. A failed negative control invalidates the detection evidence. Simulation can expose counterexamples without proving freedom from races or bounding execution time. See the [verification guide](../../docs/verification.md) and [technical debt](../../docs/technical_debt.md) for the current tooling boundary.
