/**
 * @file fir_scalar.c
 * @brief Reference scalar Q15 FIR filter (zero-heap, saturating).
 */

#include <stddef.h>
#include <stdint.h>

static inline int16_t saturate_q15(int64_t acc) {
    /* Round Q30 -> Q15 */
    int64_t shifted = (acc + (1LL << 14)) >> 15;
    if (shifted > 32767LL) {
        return 32767;
    }
    if (shifted < -32768LL) {
        return -32768;
    }
    return (int16_t)shifted;
}

/**
 * @param input   Input samples of length (num_samples + num_taps - 1).
 * @param coeffs  FIR coefficients in Q15 of length num_taps.
 * @param output  Output samples in Q15 of length num_samples.
 */
void fir_q15_scalar(const int16_t *input,
                    const int16_t *coeffs,
                    int16_t *output,
                    size_t num_samples,
                    size_t num_taps) {
    for (size_t n = 0U; n < num_samples; ++n) {
        int64_t acc = 0;
        for (size_t k = 0U; k < num_taps; ++k) {
            acc += (int64_t)input[n + k] * (int64_t)coeffs[k];
        }
        output[n] = saturate_q15(acc);
    }
}
