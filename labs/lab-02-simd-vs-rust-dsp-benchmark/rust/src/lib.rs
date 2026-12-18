#![no_std]

//! Zero-heap, `#![no_std]` Q15 FIR filter with saturating arithmetic.

/// Rounds and saturates a Q30 accumulator back into Q15 (`i16`).
#[inline]
pub fn saturate_q15(acc: i64) -> i16 {
    let rounded = (acc.saturating_add(1 << 14)) >> 15;
    rounded.clamp(i16::MIN as i64, i16::MAX as i64) as i16
}

/// Computes `output[n] = sum_{k=0}^{taps-1} input[n + k] * coeffs[k]` in Q15.
///
/// # Panics
/// Panics if `input.len() < output.len() + coeffs.len().saturating_sub(1)`.
pub fn fir_q15(input: &[i16], coeffs: &[i16], output: &mut [i16]) {
    let taps = coeffs.len();
    if taps == 0 {
        output.fill(0);
        return;
    }
    assert!(
        input.len() >= output.len() + taps - 1,
        "input slice too short for requested output and tap count"
    );

    for (n, out_slot) in output.iter_mut().enumerate() {
        let window = &input[n..n + taps];
        let mut acc: i64 = 0;
        for (&x, &h) in window.iter().zip(coeffs.iter()) {
            acc += (x as i64) * (h as i64);
        }
        *out_slot = saturate_q15(acc);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn identity_impulse_response() {
        // Q15 representation of ~0.5 is 16384
        let input = [1000i16, 2000, -4000, 8000];
        let coeffs = [16384i16];
        let mut out = [0i16; 4];
        fir_q15(&input, &coeffs, &mut out);
        assert_eq!(out, [500, 1000, -2000, 4000]);
    }

    #[test]
    fn saturation_bounds() {
        let input = [-32768i16, -32768, -32768];
        let pos_coeffs = [-32768i16, -32768];
        let neg_coeffs = [32767i16, 32767];
        let mut out = [0i16; 2];

        fir_q15(&input, &pos_coeffs, &mut out);
        assert_eq!(out, [32767, 32767]);

        fir_q15(&input, &neg_coeffs, &mut out);
        assert_eq!(out, [-32768, -32768]);
    }

    #[test]
    fn empty_taps_zeroes_output() {
        let input = [123i16, 456];
        let mut out = [99i16, -99];
        fir_q15(&input, &[], &mut out);
        assert_eq!(out, [0, 0]);
    }
}
