#pragma once

/**
 * @file fir_simd.hpp
 * @brief C++20 zero-cost Q15 FIR filter with optional ARM Cortex-M DSP SIMD (__SMLAD).
 *
 * Build with: -std=c++20 -O3 -fno-exceptions -fno-rtti
 */

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <span>

#if defined(__ARM_FEATURE_DSP)
#include <arm_acle.h>
#endif

namespace dsp {

[[nodiscard]] constexpr int16_t saturate_q15(int64_t acc) noexcept {
    const int64_t rounded = (acc + (1LL << 14)) >> 15;
    return static_cast<int16_t>(std::clamp<int64_t>(rounded, -32768LL, 32767LL));
}

inline void fir_q15(std::span<const int16_t> input,
                    std::span<const int16_t> coeffs,
                    std::span<int16_t> output) noexcept {
    const std::size_t taps = coeffs.size();
    const std::size_t samples = output.size();

    if (samples == 0U) {
        return;
    }
    if (taps == 0U) {
        std::fill(output.begin(), output.end(), static_cast<int16_t>(0));
        return;
    }
    if (input.size() < samples + taps - 1U) {
        return;
    }

    for (std::size_t n = 0U; n < samples; ++n) {
        int64_t acc = 0;
        std::size_t k = 0U;

#if defined(__ARM_FEATURE_DSP)
        int32_t acc32 = 0;
        for (; k + 1U < taps; k += 2U) {
            uint32_t x_pair = (static_cast<uint32_t>(static_cast<uint16_t>(input[n + k + 1U])) << 16) |
                               static_cast<uint32_t>(static_cast<uint16_t>(input[n + k]));
            uint32_t h_pair = (static_cast<uint32_t>(static_cast<uint16_t>(coeffs[k + 1U])) << 16) |
                               static_cast<uint32_t>(static_cast<uint16_t>(coeffs[k]));
            acc32 = __smlad(x_pair, h_pair, acc32);
        }
        acc = static_cast<int64_t>(acc32);
#endif

        for (; k < taps; ++k) {
            acc += static_cast<int64_t>(input[n + k]) * static_cast<int64_t>(coeffs[k]);
        }
        output[n] = saturate_q15(acc);
    }
}

}  // namespace dsp
