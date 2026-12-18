/**
 * @file main.c
 * @brief Lab 01: Zero-CPU Timer -> ADC -> DMA (Ping-Pong) acquisition skeleton.
 *
 * Adheres to AGENTS.md invariants:
 *  - Zero dynamic memory allocation (heap-free).
 *  - 32-byte cache-line aligned DMA buffer.
 *  - Minimal ISR (flag set only, no blocking calls or printf).
 *  - Hardware dependencies isolated behind platform hooks.
 *  - Race-free WFI sleep entry (interrupts masked across flag check).
 */

#include <stdalign.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define HALF_BUF_LEN   128U                  /* 12.8 ms @ 10 kHz */
#define TOTAL_BUF_LEN  (HALF_BUF_LEN * 2U)
#define CACHE_LINE_SZ  32U
#define ADC_MAX_CODE   4095U                 /* 12-bit unsigned ADC */
#define ADC_VREF_MV    3300U

/* Place in .dma_buffer section so MPU can optionally mark it Non-Cacheable. */
#if defined(__GNUC__)
#define DMA_SECTION __attribute__((section(".dma_buffer"), aligned(CACHE_LINE_SZ)))
#else
#define DMA_SECTION alignas(CACHE_LINE_SZ)
#endif

static uint16_t g_adc_dma_buf[TOTAL_BUF_LEN] DMA_SECTION;

typedef enum {
    BUF_NONE = 0,
    BUF_FIRST_HALF = 1,
    BUF_SECOND_HALF = 2
} dma_ready_t;

static volatile dma_ready_t g_ready_half = BUF_NONE;
static volatile uint32_t g_overrun_count = 0U;

/* ---- Platform abstraction hooks (implement per MCU / board) ---- */
extern void hal_platform_init(void);
extern void hal_timer_adc_dma_start(uint16_t *buf, size_t len);
extern void hal_dcache_invalidate(void *addr, size_t size_bytes);
extern void hal_debug_gpio_set(bool high);
extern void hal_irq_disable(void);
extern void hal_irq_enable(void);
extern void hal_enter_sleep_wfi(void);
extern void hal_publish_rms(uint32_t rms_mv, uint32_t overruns);

/* ---- DMA Interrupt Callbacks (called from ISR context) ---- */
void dma_half_transfer_isr(void) {
    if (g_ready_half != BUF_NONE) {
        g_overrun_count++;
    }
    g_ready_half = BUF_FIRST_HALF;
}

void dma_transfer_complete_isr(void) {
    if (g_ready_half != BUF_NONE) {
        g_overrun_count++;
    }
    g_ready_half = BUF_SECOND_HALF;
}

/* ---- Deterministic integer square root (no libm, no floating point) ---- */
static uint32_t isqrt64(uint64_t n) {
    uint64_t res = 0ULL;
    uint64_t bit = 1ULL << 62;

    while (bit > n) {
        bit >>= 2;
    }
    while (bit != 0ULL) {
        if (n >= res + bit) {
            n -= res + bit;
            res = (res >> 1) + bit;
        } else {
            res >>= 1;
        }
        bit >>= 2;
    }
    return (uint32_t)res;
}

/* ---- Deterministic fixed-point RMS (integer only) ---- */
static uint32_t compute_rms_adc(const uint16_t *samples, size_t len) {
    if (samples == NULL || len == 0U) {
        return 0U;
    }
    uint64_t sum_sq = 0ULL;
    for (size_t i = 0U; i < len; ++i) {
        const uint64_t v = (uint64_t)samples[i];
        sum_sq += v * v;
    }
    const uint64_t mean_sq = sum_sq / (uint64_t)len;
    return isqrt64(mean_sq);
}

int main(void) {
    hal_platform_init();
    hal_timer_adc_dma_start(g_adc_dma_buf, TOTAL_BUF_LEN);

    for (;;) {
        /*
         * Race-free WFI sleep (ARM Cortex-M PRIMASK semantics):
         * Mask IRQs before inspecting g_ready_half so a DMA IRQ arriving
         * between the check and WFI cannot cause a lost wakeup.
         */
        hal_irq_disable();
        while (g_ready_half == BUF_NONE) {
            hal_enter_sleep_wfi();
            hal_irq_enable();
            hal_irq_disable();
        }
        const dma_ready_t half = g_ready_half;
        g_ready_half = BUF_NONE;
        const uint32_t overruns = g_overrun_count;
        hal_irq_enable();

        uint16_t *active_ptr = (half == BUF_FIRST_HALF)
                                   ? &g_adc_dma_buf[0]
                                   : &g_adc_dma_buf[HALF_BUF_LEN];
        const size_t active_bytes = HALF_BUF_LEN * sizeof(uint16_t);

        hal_debug_gpio_set(true);

        /* Ensure CPU reads fresh DMA data instead of stale D-Cache lines. */
        hal_dcache_invalidate(active_ptr, active_bytes);

        /* Convert 12-bit ADC RMS (0..4095) to millivolts (Vref = 3300 mV). */
        const uint32_t rms_raw = compute_rms_adc(active_ptr, HALF_BUF_LEN);
        const uint32_t rms_mv = (rms_raw * ADC_VREF_MV) / ADC_MAX_CODE;

        hal_publish_rms(rms_mv, overruns);

        hal_debug_gpio_set(false);
    }

    return 0;
}
