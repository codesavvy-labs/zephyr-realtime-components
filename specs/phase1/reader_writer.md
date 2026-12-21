# Multiple-reader/single-writer exchange

**Proposed.** Share coherent, read-mostly state such as sensor data with concurrent consumers. The [sensor application](../../apps/reader-writer/README.md) uses scoped guards, a reader count and field-level atomics. Its detected overlap and measured waits describe that demonstration only.

## Scope and assumptions

Multiple reader threads and one designated writer share a bounded record. A read interval covers authorized access to shared state. A retained independent copy can outlive that interval. Publish means making a complete update visible. Readers obey lifetime rules. Recursive access, lock upgrades, multiple writers, ISR calls and recovery from forced thread termination are outside this proposal. [Common conventions](README.md) apply.

## Proposed requirements

- **RW-01** — Initialization shall establish one complete initial snapshot before granting access. Invalid storage or exhausted resources shall leave no active exchange or leaked ownership.
- **RW-02** — At least two readers shall be able to hold overlapping read intervals in the absence of writer contention. No exclusive writer interval shall overlap a read interval or another exclusive interval.
- **RW-03** — Each successful read shall observe all fields of one complete published version, stable throughout its read interval. Repeated payloads shall not permit mixing fields from separate updates.
- **RW-04** — Publication shall take effect as one observable event. A read begun after publication completes shall observe that version or a later one. A read racing one or more publications shall observe the latest complete version at its ordered acquisition point. An abandoned or failed update shall leave the last published version visible.
- **RW-05** — The writer shall have sole modification rights during exclusive access. Readers shall have read-only rights. The exchange shall preserve referenced data until permitted access ends and shall not retain caller storage beyond its agreed lifetime.
- **RW-06** — Contended access shall support immediate busy, finite timeout and untimed waiting. Failed acquisition shall grant no rights, reserve no future access and leave publication unchanged.
- **RW-07** — In an open exchange with no competing arrivals, once current holders finish, all remaining eligible readers and any waiting writer shall eventually enter and finish or reach their requested timeout, assuming eventual dispatch and finite holding periods.
- **RW-08** — **Objective.** Characterize reader and writer starvation under sustained opposing arrivals and quantify priority inversion under mixed priorities. A fairness policy, admissible workload and maximum wait are TBD. No unconditional bounded progress is proposed.
- **RW-09** — Shutdown shall reject new access and resolve ungranted requests as closed. Existing holders shall be able to finish, including completing or abandoning an update. Completion shall wait for quiescence and end all exchange access to supplied storage.
- **RW-10** — Memory for records, admitted readers and waiting callers shall be bounded for a declared configuration. Exceeding a supported resource limit shall fail observably without stranding existing holders. Limits are TBD.

## Acceptance scenarios

Coordinate overlapping readers, then request exclusive access. Pause a writer partway through an update and check observations across publication, abandonment, expiry and shutdown. For a negative control, use individually race-free field accesses with synchronization deliberately bypassed and force a mixed snapshot. Require detection of both overlap and inconsistency. See the [matrix](verification_matrix.md).

Exclusion and coherence remain obligations for every supported scheduling configuration. Memory visibility must hold on the declared architecture, including across cores if supported. Dispatch policy, priority assignments, critical-section duration, interrupt load and CPU topology affect progress. A runnable thread may receive no CPU time under incompatible priorities. A preempted low-priority holder can delay a high-priority waiter. [Decisions](open_decisions.md) R1–R2 cover admission and lifetime choices.
