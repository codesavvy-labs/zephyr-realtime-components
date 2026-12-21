# Zephyr C++17 temperature producer–consumer

This example runs two application threads on Zephyr's `native_sim/native/64`
board with the host toolchain. The producer generates a deterministic
temperature reading every 100 ms, beginning immediately. The consumer logs each
reading and the moving average of the latest five received readings. The
average uses the available readings until the window fills. Temperatures use
integer millidegrees Celsius, and the average is truncated to that unit.

## Build and run

From the application directory, use the existing virtual environment and
Zephyr checkout. `ZEPHYR_BASE` lets west locate the workspace from this
external application directory. The application keeps Zephyr's build cache
under the build directory.

```bash
source ~/projects/zephyr-venv/bin/activate
export ZEPHYR_BASE=~/projects/zephyrproject/zephyr
export ZEPHYR_TOOLCHAIN_VARIANT=host
west build -b native_sim/native/64 -d build .
west build -d build -t run
```

Build and run the overload configuration separately:

```bash
west build -b native_sim/native/64 -d build-overload . -- -DEXTRA_CONF_FILE=overload.conf
west build -d build-overload -t run
```

`CONFIG_APP_PRODUCTION_ATTEMPTS` defaults to 40 and accepts 1 through 1,000,000.
`CONFIG_APP_CONSUMER_DELAY_MS` defaults to 50 and accepts 0 through 60,000.
Set either value in a Kconfig fragment and select it with
`-DEXTRA_CONF_FILE=path/to/fragment.conf`. A delay of zero skips the processing
sleep.

## Threads and shutdown

- The producer runs at preemptive priority 4 and the consumer at priority 5.
  The producer runs first when both are ready. Its deadlines are relative to
  the initial uptime, so processing overhead does not accumulate into the
  production interval.
- The statically allocated `k_msgq` holds eight trivially copyable
  `Measurement` values. It copies each successful insertion from the producer's
  local variable and copies the oldest queued value into the consumer's local
  variable on retrieval. Thread stacks, queue storage, counters and moving
  average storage all have fixed sizes. The application does not allocate heap
  memory.
- Every insertion uses `K_NO_WAIT`. When the queue is full, the producer
  counts the new reading as dropped and continues with the next scheduled
  sequence number. Already queued readings retain their FIFO order. The
  producer samples the queue depth after each successful insertion, before
  the lower-priority consumer can run on the single-core target. The summary
  reports the largest depth as `queue_high_water_mark`.
- Each successful insertion gives the consumer's semaphore one token. After
  the final attempt the producer gives one extra token, even if the queue is
  full. The consumer takes a token before each read. A token paired with an
  empty queue marks the end of input, because all queued readings have been
  processed and the producer has finished sending. The main thread joins both
  workers, logs and checks the final totals, then exits the simulator. Each
  worker owns its counters until the join.
- Latency measures elapsed uptime from production to dequeue. The summary
  reports minimum, mean and maximum latency in milliseconds. It counts
  sequence gaps through the last received reading and reports missing
  sequences after it as `trailing_gaps`. Together, these account for all
  dropped readings.

With the default 50 ms delay, all 40 readings are enqueued and consumed.
With the 200 ms delay in `overload.conf`, the consumer processes readings at
roughly half the production rate. The queue reaches a high-water mark of eight,
the producer drops new readings, and latency increases for readings already
waiting. After production ends, the consumer finishes the remaining queue.
Both runs should finish with
`pending=0`, `enqueued=consumed`, and `produced=enqueued+dropped`.

## Automated tests

With the environment from **Build and run** active, run the full suite with
one command:

```bash
./tests/run_tests.sh
```

The script builds both simulator configurations and compiles and runs the
standalone C++17 tests for `MovingAverage` with the host compiler. The unit tests
exercise initial filling, circular-buffer wraparound, negative temperatures,
and integer truncation toward zero. They require no Zephyr runtime.

The integration tests check exit status, production cadence, FIFO sequence
order, moving average, message accounting, sequence gaps, latency, queue drain,
and an overload high-water mark of eight. The stress test launches ten
additional simulator processes per configuration with real-time pacing
disabled and repeats the same assertions on every run.

The cadence check allows a 10 ms deviation from the expected elapsed time by
default. Set `PRODUCER_TIMING_TOLERANCE_MS` to a nonnegative integer to adjust
that tolerance. For example, run
`PRODUCER_TIMING_TOLERANCE_MS=20 ./tests/run_tests.sh`.

### Original standalone setup

For the current root workflow and constrained dependencies, use the
[shared verification guide](../../docs/verification.md). The instructions below
record the original standalone setup.

Run the following from a clean application checkout on 64-bit Ubuntu 24.04.
This creates a separate west workspace at the same Zephyr commit used by CI.
West downloads the modules selected by that commit's manifest and installs
Python dependencies for Zephyr and those modules. The test script builds
both `native_sim/native/64` configurations with the host toolchain.

```bash
sudo apt-get update
sudo apt-get install -y build-essential cmake device-tree-compiler git ninja-build python3-venv

ci_dir="$(mktemp -d)"
python3 -m venv "$ci_dir/venv"
source "$ci_dir/venv/bin/activate"
python -m pip install west

export ZEPHYR_BASE="$ci_dir/workspace/zephyr"
export ZEPHYR_TOOLCHAIN_VARIANT=host
zephyr_revision=8e1681c1d83b6a441a064564e72ba3ab7f1df49f
git init "$ZEPHYR_BASE"
git -C "$ZEPHYR_BASE" fetch --depth 1 https://github.com/zephyrproject-rtos/zephyr.git "$zephyr_revision"
git -C "$ZEPHYR_BASE" checkout --detach FETCH_HEAD
west init -l "$ZEPHYR_BASE"
(
    cd "$ZEPHYR_BASE"
    west update --narrow --fetch-opt=--depth=1
    west packages pip --install
)

./tests/run_tests.sh
```
