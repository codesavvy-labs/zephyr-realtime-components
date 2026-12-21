#pragma once

#include <stdint.h>

struct Measurement {
    int64_t timestamp_ms;
    uint32_t sequence;
    int32_t temperature_mc;
};

static_assert(__is_trivially_copyable(Measurement));

class MovingAverage {
public:
    int32_t add(int32_t temperature_mc)
    {
        sum_ -= samples_[next_];
        samples_[next_] = temperature_mc;
        sum_ += temperature_mc;
        next_ = (next_ + 1) % window_size;
        if (count_ < window_size) {
            ++count_;
        }
        return static_cast<int32_t>(sum_ / count_);
    }

private:
    static constexpr unsigned window_size = 5;
    int32_t samples_[window_size]{};
    int64_t sum_{};
    unsigned next_{};
    unsigned count_{};
};
