# Architecture

## Implemented application boundaries

Each directory under `apps/` is a standalone Zephyr application with its own `main`, CMake target configuration, Kconfig root, `prj.conf` and tests. Neither links to the other. Both use the Zephyr kernel directly and request fixed 2,048-byte stacks for each worker. The verified target simulates one CPU.

### Temperature pipeline

[Application code](../apps/producer-consumer/src/main.cpp) creates a producer at priority 4 and a consumer at priority 5. Lower numeric priority takes precedence. The producer schedules 40 attempts by default, starting immediately and using absolute deadlines 100 ms apart.

1. The producer timestamps and numbers a synthetic reading. A nonblocking put copies it into an eight-slot FIFO. On a full queue it counts the new reading as dropped. An unexpected put error ends production.
2. Each successful put gives one semaphore token. The producer gives a final token after the loop. Capacity for nine tokens allows the final signal even when the queue is full.
3. The consumer takes a token and attempts a nonblocking read. An empty queue signals completion. For each received reading it records latency and sequence gaps and updates the [moving average](../apps/producer-consumer/include/temperature.hpp). Only received values enter the average.
4. Main joins both workers before checking totals, gaps and remaining depth. The overload fragment increases the consumer delay from 50 to 200 ms without changing the producer period.

The depth observation relies on the higher-priority producer running uninterrupted by the consumer on this target. The completion protocol assumes one producer and one consumer.

### Sensor snapshots

[Application code](../apps/reader-writer/src/main.cpp) starts control, diagnostics and telemetry readers and one writer, all at priority 1. Main owns the [reader–writer lock](../apps/reader-writer/include/reader_writer_lock.hpp) for the workers' lifetime.

- A gate mutex controls admission. A second mutex protects the reader count. The first reader takes a binary resource semaphore. The last reader releases it, potentially from a different thread.
- The writer holds the gate while waiting for the resource and updating the sample. Existing readers can leave without reacquiring the gate. New readers cannot enter while the writer owns it.
- Shared and exclusive guards pair acquisition and release. Individual fields use atomic accesses. The writer pauses between stores, so bypassing the guards can expose a mixture of updates. Readers validate fields and checksum. Separate atomic instrumentation detects overlapping access.

In finite mode main requests shutdown, joins workers and prints a JSON summary. The default window is 1,000 ms. Integration tests use 500 ms builds with and without guards. A zero-duration configuration runs continuously. Admission before gate acquisition has no general fairness bound. A writer waiting on the semaphore cannot transfer its priority to the reader group.

## Shared tooling

The [provisioner](../tools/provision.sh) obtains the pinned Zephyr checkout, active west modules and constrained Python environment. Each application uses the host compiler through Zephyr's CMake and Ninja build. Reader simulator exit handling directly depends on the native board interface.

The [verifier](../tools/verify.py) checks environment and revision pins, then stages each application's tracked working files in a separate temporary directory. The [producer runner](../apps/producer-consumer/tests/run_tests.sh) builds two images and a standalone host unit executable and runs [Python integration tests](../apps/producer-consumer/tests/test_pipeline.py). Reader verification runs the default image before the [integration suite](../apps/reader-writer/tests/test_integration.py) builds its own scenarios. The workflow delegates test decisions to these same entry points. See [local verification](verification.md).

## Proposed component boundaries

Future components could own a documented C++ interface, Zephyr-specific synchronization, a resource budget and contract tests. Example applications would retain synthetic workloads, instrumentation and simulator exit handling. A specification should identify execution contexts, lifecycle assumptions and observable failure behavior before an interface is selected. No component layer or shared firmware target exists today.
