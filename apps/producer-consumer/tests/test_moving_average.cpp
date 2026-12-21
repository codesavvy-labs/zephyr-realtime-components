#include <cstddef>
#include <cstdio>

#include "temperature.hpp"

namespace {

struct AverageStep {
    int32_t sample;
    int32_t expected;
};

template <std::size_t count>
bool check(const char *name, const AverageStep (&steps)[count])
{
    MovingAverage average;
    for (std::size_t i = 0; i < count; ++i) {
        const auto &step = steps[i];
        const int32_t actual = average.add(step.sample);
        if (actual != step.expected) {
            std::fprintf(stderr, "FAIL %s at reading %zu: expected %ld, got %ld\n",
                         name, i + 1, static_cast<long>(step.expected),
                         static_cast<long>(actual));
            return false;
        }
    }
    std::printf("PASS %s\n", name);
    return true;
}

} // namespace

int main()
{
    const bool filling = check("initial filling", {
        {10000, 10000}, {20000, 15000}, {30000, 20000}, {40000, 25000}, {50000, 30000},
    });
    const bool wraparound = check("circular-buffer wraparound", {
        {10, 10}, {20, 15}, {30, 20}, {40, 25}, {50, 30}, {60, 40},
        {70, 50}, {80, 60}, {90, 70}, {100, 80}, {110, 90}, {120, 100},
    });
    const bool negative = check("negative temperatures", {
        {-10000, -10000}, {-14000, -12000}, {-12000, -12000},
        {-18000, -13500}, {-16000, -14000}, {-20000, -16000},
    });
    const bool positive_truncation = check("positive integer truncation", {
        {2, 2}, {3, 2}, {3, 2},
    });
    const bool negative_truncation = check("negative integer truncation toward zero", {
        {-2, -2}, {-3, -2}, {-3, -2},
    });

    return filling && wraparound && negative && positive_truncation && negative_truncation
               ? 0 : 1;
}
