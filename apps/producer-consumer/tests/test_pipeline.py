"""Integration tests for the default and overload native_sim executables."""

import os
from pathlib import Path
import re
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
ATTEMPTS = 40
PERIOD_MS = 100
WINDOW = 5
QUEUE_CAPACITY = 8
STRESS_RUNS = 10
PRODUCER_TIMING_TOLERANCE_MS = int(os.environ.get("PRODUCER_TIMING_TOLERANCE_MS", "10"))
if PRODUCER_TIMING_TOLERANCE_MS < 0:
    raise ValueError("PRODUCER_TIMING_TOLERANCE_MS must be nonnegative")


def fields(line):
    return {key: int(value) for key, value in re.findall(r"(\w+)=(-?\d+)", line)}


class PipelineTest(unittest.TestCase):
    def check_run(self, build_dir, consumer_delay_ms, *, fast=False):
        command = [ROOT / build_dir / "zephyr" / "zephyr.exe"]
        if fast:
            command.append("-no-rt")
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        events = [
            line for line in result.stdout.splitlines()
            if "sample seq=" in line or "summary produced=" in line
        ]
        summaries = [line for line in events if "summary produced=" in line]
        self.assertEqual(len(summaries), 1, output)
        self.assertEqual(events[-1], summaries[0], output)
        samples = [fields(line) for line in events[:-1]]
        summary = fields(summaries[0])

        self.assertEqual(summary["produced"], ATTEMPTS)
        self.assertEqual(summary["enqueued"] + summary["dropped"], ATTEMPTS)
        self.assertEqual(summary["enqueued"], summary["consumed"])
        self.assertEqual(summary["consumed"], len(samples))
        self.assertEqual(summary["pending"], 0)
        self.assertGreaterEqual(summary["queue_high_water_mark"], 1)
        self.assertLessEqual(summary["queue_high_water_mark"], QUEUE_CAPACITY)
        self.assertGreater(len(samples), WINDOW)

        last_sequence = 0
        gaps = 0
        temperatures = []
        latencies = []
        dequeue_times = []
        for sample in samples:
            sequence = sample["seq"]
            self.assertGreater(sequence, last_sequence)
            self.assertLessEqual(sequence, ATTEMPTS)
            gaps += sequence - last_sequence - 1
            last_sequence = sequence
            elapsed_ms = sample["timestamp_ms"] - samples[0]["timestamp_ms"]
            expected_ms = (sequence - samples[0]["seq"]) * PERIOD_MS
            self.assertLessEqual(
                abs(elapsed_ms - expected_ms), PRODUCER_TIMING_TOLERANCE_MS,
                f"{build_dir}: producer timing for sequence {sequence}",
            )
            self.assertEqual(sample["temp_mc"], 20000 + (sequence - 1) % 16 * 250)
            temperatures.append(sample["temp_mc"])
            window = temperatures[-WINDOW:]
            self.assertEqual(sample["average_mc"], sum(window) // len(window))
            self.assertGreaterEqual(sample["latency_ms"], 0)
            latencies.append(sample["latency_ms"])
            dequeue_times.append(sample["timestamp_ms"] + sample["latency_ms"])

        for previous, current in zip(dequeue_times, dequeue_times[1:]):
            self.assertGreaterEqual(current - previous, consumer_delay_ms)
        trailing_gaps = ATTEMPTS - last_sequence
        self.assertEqual(summary["sequence_gaps"], gaps)
        self.assertEqual(summary["trailing_gaps"], trailing_gaps)
        self.assertEqual(gaps + trailing_gaps, summary["dropped"])
        self.assertEqual(summary["latency_min_ms"], min(latencies))
        self.assertEqual(summary["latency_max_ms"], max(latencies))
        self.assertEqual(summary["latency_avg_ms"], sum(latencies) // len(latencies))
        return summary, dequeue_times[-1] - samples[0]["timestamp_ms"]

    def check_default(self, *, fast=False):
        summary, _ = self.check_run("build", 50, fast=fast)
        self.assertEqual(summary["dropped"], 0)
        self.assertLessEqual(summary["latency_max_ms"], 1)

    def check_overload(self, *, fast=False):
        summary, last_dequeue_ms = self.check_run("build-overload", 200, fast=fast)
        self.assertEqual(summary["queue_high_water_mark"], QUEUE_CAPACITY)
        self.assertGreater(summary["dropped"], 0)
        self.assertGreater(summary["sequence_gaps"], 0)
        self.assertGreater(summary["latency_max_ms"], PERIOD_MS)
        self.assertGreater(last_dequeue_ms, (ATTEMPTS - 1) * PERIOD_MS)

    def test_default(self):
        self.check_default()

    def test_overload(self):
        self.check_overload()

    def test_stress(self):
        for run in range(1, STRESS_RUNS + 1):
            for scenario in (self.check_default, self.check_overload):
                with self.subTest(run=run, scenario=scenario.__name__):
                    scenario(fast=True)


if __name__ == "__main__":
    unittest.main()
