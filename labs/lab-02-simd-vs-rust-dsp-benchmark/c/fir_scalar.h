#ifndef LAB02_FIR_SCALAR_H
#define LAB02_FIR_SCALAR_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Reference scalar Q15 FIR filter (zero-heap, saturating).
 *
 * @param input       Input samples of length (num_samples + num_taps - 1).
 * @param coeffs      FIR coefficients in Q15 of length num_taps.
 * @param output      Output samples in Q15 of length num_samples.
 * @param num_samples Number of output samples to produce.
 * @param num_taps    Number of filter taps.
 */
void fir_q15_scalar(const int16_t *input,
                    const int16_t *coeffs,
                    int16_t *output,
                    size_t num_samples,
                    size_t num_taps);

#ifdef __cplusplus
}
#endif

#endif /* LAB02_FIR_SCALAR_H */
