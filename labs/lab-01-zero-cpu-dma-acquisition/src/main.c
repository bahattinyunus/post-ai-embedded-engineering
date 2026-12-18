/**
 * @file main.c
 * @brief Lab 01: Zero-CPU Timer -> ADC -> DMA (Ping-Pong) acquisition skeleton.
 *
 * Adheres to AGENTS.md invariants:
 *  - Zero dynamic memory allocation (heap-free).
 *  - 32-byte cache-line aligned DMA buffer.
 *  - Minimal ISR (flag set only, no blocking calls or printf).
 *  - Hardware dependencies isolated behind platform hooks.
 */

#include <stdalign.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define HALF_BUF_LEN   128U                  /* 12.8 ms @ 10 kHz */
#define TOTAL_BUF_LEN  (HALF_BUF_LEN * 2U)
#define CACHE_LINE_SZ  32U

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
extern void hal_enter_sleep_wfi(void);
extern void hal_publish_rms(uint32_t mean_mv, uint32_t overruns);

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

/* ---- Deterministic fixed-point processing (integer only) ---- */
static uint32_t compute_mean_adc(const uint16_t *samples, size_t len) {
    uint32_t sum = 0U;
    for (size_t i = 0U; i < len; ++i) {
        sum += samples[i];
    }
    return sum / (uint32_t)len;
}

int main(void) {
    hal_platform_init();
    hal_timer_adc_dma_start(g_adc_dma_buf, TOTAL_BUF_LEN);

    for (;;) {
        /* Sleep until DMA Half-Transfer or Transfer-Complete IRQ wakes CPU. */
        while (g_ready_half == BUF_NONE) {
            hal_enter_sleep_wfi();
        }

        const dma_ready_t half = g_ready_half;
        g_ready_half = BUF_NONE;

        uint16_t *active_ptr = (half == BUF_FIRST_HALF)
                                   ? &g_adc_dma_buf[0]
                                   : &g_adc_dma_buf[HALF_BUF_LEN];
        const size_t active_bytes = HALF_BUF_LEN * sizeof(uint16_t);

        hal_debug_gpio_set(true);

        /* Ensure CPU reads fresh DMA data instead of stale D-Cache lines. */
        hal_dcache_invalidate(active_ptr, active_bytes);

        /* Convert 12-bit ADC raw average (0..4095) to millivolts (Vref = 3300 mV). */
        const uint32_t mean_raw = compute_mean_adc(active_ptr, HALF_BUF_LEN);
        const uint32_t mean_mv = (mean_raw * 3300U) / 4095U;

        hal_publish_rms(mean_mv, g_overrun_count);

        hal_debug_gpio_set(false);
    }

    return 0;
}
