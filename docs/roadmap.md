# Development roadmap

The two [existing applications](architecture.md) provide workloads and test evidence for design discussions. The items below are opportunities for future work. No component API, implementation schedule or acceptance threshold has been agreed.

## Phase 1 specification candidates

The [preliminary specifications](../specs/phase1/README.md) are proposed requirements awaiting review. No reusable component exists yet. Review the [open decisions](../specs/phase1/open_decisions.md) alongside the [verification matrix](../specs/phase1/verification_matrix.md).

| Candidate | Starting point | Question for specification work |
|---|---|---|
| Bounded producer–consumer queues | The temperature application exercises saturation and drainage. | How should callers observe capacity, loss and end of input? |
| Multiple-reader/single-writer data exchange | The sensor application demonstrates concurrent readers and an exclusive writer. | What snapshot consistency and progress properties can callers rely on under contention? |
| Periodic task execution | The producer schedules against absolute time. | What should a task do when work extends beyond its next release? |

Next, review each proposal against caller needs, confirm supported operating profiles and agree on the evidence needed before design begins.

## Further opportunities

- **Deterministic resource management.** Explore fixed storage, lifetime rules and ways to measure stack and memory budgets.
- **ISR-to-thread communication.** Evaluate interrupt-safe handoff mechanisms and ways to report lost events during bursts.
- **Fault handling.** Explore how to expose failed operations, timeouts and incomplete shutdown to callers.
- **Hardware-based timing verification.** Select representative boards and workloads for measuring wake-up jitter, contention, interrupt latency and sustained operation.

The [technical debt register](technical_debt.md) tracks current verification limitations separately from these proposed features.
