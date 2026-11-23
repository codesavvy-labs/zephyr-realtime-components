#include <errno.h>
#include <inttypes.h>

#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>

#if defined(CONFIG_BOARD_NATIVE_SIM)
#include "posix_board_if.h"
#endif

#include "temperature.hpp"

LOG_MODULE_REGISTER(temperature_pipeline, LOG_LEVEL_INF);

namespace {

constexpr int queue_capacity = 8;
constexpr int64_t production_period_ms = 100;
constexpr uint32_t production_attempts = CONFIG_APP_PRODUCTION_ATTEMPTS;
constexpr int producer_priority = 4;
constexpr int consumer_priority = 5;

K_MSGQ_DEFINE(measurements, sizeof(Measurement), queue_capacity, alignof(Measurement));
// One token per queued measurement plus one final token for end of input.
K_SEM_DEFINE(available, 0, queue_capacity + 1);

K_THREAD_STACK_DEFINE(producer_stack, 2048);
K_THREAD_STACK_DEFINE(consumer_stack, 2048);
k_thread producer_thread;
k_thread consumer_thread;

struct {
    uint32_t produced;
    uint32_t enqueued;
    uint32_t dropped;
    uint32_t queue_high_water_mark;
    int error;
} producer_stats;

struct {
    uint32_t consumed;
    uint32_t sequence_gaps;
    uint32_t last_sequence;
    int64_t latency_min_ms;
    int64_t latency_max_ms;
    int64_t latency_sum_ms;
} consumer_stats;

void produce(void *, void *, void *)
{
    const int64_t start_ms = k_uptime_get();

    for (uint32_t sequence = 1; sequence <= production_attempts; ++sequence) {
        const Measurement sample{
            k_uptime_get(),
            sequence,
            20000 + static_cast<int32_t>((sequence - 1) % 16) * 250,
        };
        ++producer_stats.produced;
        const int result = k_msgq_put(&measurements, &sample, K_NO_WAIT);
        if (result == 0) {
            ++producer_stats.enqueued;
            // On the single-core target the lower-priority consumer cannot
            // dequeue between the insertion and this depth sample.
            const uint32_t depth = k_msgq_num_used_get(&measurements);
            if (depth > producer_stats.queue_high_water_mark) {
                producer_stats.queue_high_water_mark = depth;
            }
            k_sem_give(&available);
        } else if (result == -ENOMSG) {
            ++producer_stats.dropped;
        } else {
            producer_stats.error = result;
            LOG_ERR("Queue insertion failed with %d", result);
            break;
        }

        if (sequence < production_attempts) {
            k_sleep(K_TIMEOUT_ABS_MS(start_ms + sequence * production_period_ms));
        }
    }

    k_sem_give(&available);
}

void consume(void *, void *, void *)
{
    MovingAverage average;

    while (true) {
        k_sem_take(&available, K_FOREVER);
        Measurement sample{};
        if (k_msgq_get(&measurements, &sample, K_NO_WAIT) != 0) {
            // Only the end-of-input token can reach an empty queue.
            return;
        }

        const int64_t dequeued_ms = k_uptime_get();
        const int64_t latency_ms = dequeued_ms - sample.timestamp_ms;
        auto &stats = consumer_stats;
        if (stats.consumed == 0 || latency_ms < stats.latency_min_ms) {
            stats.latency_min_ms = latency_ms;
        }
        if (latency_ms > stats.latency_max_ms) {
            stats.latency_max_ms = latency_ms;
        }
        stats.latency_sum_ms += latency_ms;
        stats.sequence_gaps += sample.sequence - stats.last_sequence - 1;
        stats.last_sequence = sample.sequence;
        ++stats.consumed;

        const int32_t average_mc = average.add(sample.temperature_mc);
        LOG_INF("sample seq=%" PRIu32 " timestamp_ms=%" PRId64
                " temp_mc=%" PRId32 " average_mc=%" PRId32 " latency_ms=%" PRId64,
                sample.sequence, sample.timestamp_ms, sample.temperature_mc,
                average_mc, latency_ms);

        if constexpr (CONFIG_APP_CONSUMER_DELAY_MS > 0) {
            k_sleep(K_TIMEOUT_ABS_MS(dequeued_ms + CONFIG_APP_CONSUMER_DELAY_MS));
        }
    }
}

} // namespace

int main()
{
    k_thread_create(&consumer_thread, consumer_stack, K_THREAD_STACK_SIZEOF(consumer_stack),
                    consume, nullptr, nullptr, nullptr, consumer_priority, 0, K_NO_WAIT);
    k_thread_create(&producer_thread, producer_stack, K_THREAD_STACK_SIZEOF(producer_stack),
                    produce, nullptr, nullptr, nullptr, producer_priority, 0, K_NO_WAIT);

    k_thread_join(&producer_thread, K_FOREVER);
    k_thread_join(&consumer_thread, K_FOREVER);

    const auto &producer = producer_stats;
    const auto &consumer = consumer_stats;
    const uint32_t pending = k_msgq_num_used_get(&measurements);
    const uint32_t trailing_gaps = producer.produced - consumer.last_sequence;
    const int64_t latency_avg_ms =
        consumer.consumed == 0 ? 0 : consumer.latency_sum_ms / consumer.consumed;

    LOG_INF("summary produced=%" PRIu32 " enqueued=%" PRIu32 " consumed=%" PRIu32
            " dropped=%" PRIu32 " pending=%" PRIu32 " queue_high_water_mark=%" PRIu32
            " sequence_gaps=%" PRIu32
            " trailing_gaps=%" PRIu32 " latency_min_ms=%" PRId64
            " latency_avg_ms=%" PRId64 " latency_max_ms=%" PRId64,
            producer.produced, producer.enqueued, consumer.consumed, producer.dropped,
            pending, producer.queue_high_water_mark, consumer.sequence_gaps, trailing_gaps,
            consumer.latency_min_ms, latency_avg_ms, consumer.latency_max_ms);

    const bool success = producer.error == 0 && producer.produced == production_attempts &&
                         producer.produced == producer.enqueued + producer.dropped &&
                         producer.enqueued == consumer.consumed && pending == 0 &&
                         consumer.sequence_gaps + trailing_gaps == producer.dropped;
    if (!success) {
        LOG_ERR("Pipeline accounting failed");
    }

#if defined(CONFIG_BOARD_NATIVE_SIM)
    posix_exit(success ? 0 : 1);
#endif
    return success ? 0 : 1;
}
