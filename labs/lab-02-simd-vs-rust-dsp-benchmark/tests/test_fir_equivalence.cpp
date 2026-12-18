/**
 * @file test_fir_equivalence.cpp
 * @brief Bit-exact equivalence test between C11 scalar Q15 FIR and C++20 dsp::fir_q15.
 */

#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>

#include "../c/fir_scalar.h"
#include "../cpp/fir_simd.hpp"

int main() {
    // 1. Multi-tap impulse & mixed-sign signal
    const std::array<int16_t, 8> input = {1000, -2000, 4000, -8000, 16000, -16000, 32767, -32768};
    const std::array<int16_t, 4> coeffs = {8192, -4096, 16384, 2048};
    std::array<int16_t, 5> out_c{};
    std::array<int16_t, 5> out_cpp{};

    fir_q15_scalar(input.data(), coeffs.data(), out_c.data(), out_c.size(), coeffs.size());
    dsp::fir_q15(input, coeffs, out_cpp);

    for (std::size_t i = 0U; i < out_c.size(); ++i) {
        assert(out_c[i] == out_cpp[i]);
    }

    // 2. Positive & negative saturation check
    const std::array<int16_t, 3> sat_in = {-32768, -32768, -32768};
    const std::array<int16_t, 2> sat_pos_coeff = {-32768, -32768};
    const std::array<int16_t, 2> sat_neg_coeff = {32767, 32767};
    std::array<int16_t, 2> sat_c{};
    std::array<int16_t, 2> sat_cpp{};

    fir_q15_scalar(sat_in.data(), sat_pos_coeff.data(), sat_c.data(), sat_c.size(), sat_pos_coeff.size());
    dsp::fir_q15(sat_in, sat_pos_coeff, sat_cpp);
    assert(sat_c[0] == 32767 && sat_cpp[0] == 32767);

    fir_q15_scalar(sat_in.data(), sat_neg_coeff.data(), sat_c.data(), sat_c.size(), sat_neg_coeff.size());
    dsp::fir_q15(sat_in, sat_neg_coeff, sat_cpp);
    assert(sat_c[0] == -32768 && sat_cpp[0] == -32768);

    // 3. Zero-tap edge case
    std::array<int16_t, 4> z_out = {1, 2, 3, 4};
    dsp::fir_q15(input, std::span<const int16_t>{}, z_out);
    for (int16_t v : z_out) {
        assert(v == 0);
    }

    std::printf("[OK] C11 and C++20 Q15 FIR implementations are bit-exact.\n");
    return 0;
}
