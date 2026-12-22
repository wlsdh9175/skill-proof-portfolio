/*
 * Lightweight C statistics utility for BTT paper-trading returns.
 * Computes count, mean, sample standard deviation, min, max, and win rate.
 *
 * NOTE: Not yet compiled/executed in the automated sandbox (gcc/cc not installed).
 * Compile & run locally:
 *   cc -O2 -Wall -Wextra signal_stats.c -lm -o signal_stats
 *   ./signal_stats
 */

#include <math.h>
#include <stdio.h>

int main(void) {
    /* Sample trade returns (%) derived from synthetic simulation */
    const double returns_pct[] = {
        5.0, 5.0, -5.0, 5.0, 5.0, -5.0, 5.0, 5.0, 5.0, -5.0
    };
    const int n = (int)(sizeof(returns_pct) / sizeof(returns_pct[0]));

    double sum = 0.0;
    double min_v = returns_pct[0];
    double max_v = returns_pct[0];
    int wins = 0;

    for (int i = 0; i < n; i++) {
        double v = returns_pct[i];
        sum += v;
        if (v < min_v) min_v = v;
        if (v > max_v) max_v = v;
        if (v > 0.0) wins++;
    }

    double mean = sum / n;
    double var_sum = 0.0;
    for (int i = 0; i < n; i++) {
        double diff = returns_pct[i] - mean;
        var_sum += diff * diff;
    }
    double std_dev = (n > 1) ? sqrt(var_sum / (n - 1)) : 0.0;

    printf("Trades: %d\n", n);
    printf("Mean return: %.2f%%\n", mean);
    printf("Sample std dev: %.2f%%\n", std_dev);
    printf("Min / Max: %.2f%% / %.2f%%\n", min_v, max_v);
    printf("Win rate: %.1f%%\n", (wins * 100.0) / n);
    return 0;
}
