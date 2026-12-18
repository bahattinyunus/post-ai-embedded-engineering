/**
 * @file main.c
 * @brief Lab 03: Multi-rate deterministic sensor fusion skeleton on Zephyr RTOS.
 *
 * Uses RMS priorities, drift-free absolute wakeups (K_TIMEOUT_ABS_MS),
 * and bounded k_msgq (no shared mutex -> no priority inversion).
 */

#include <zephyr/kernel.h>
#include <zephyr/sys/printk.h>
#include <stdint.h>

typedef struct {
    uint32_t timestamp_us;
    int16_t accel_z_mg;
} imu_sample_t;

typedef struct {
    uint32_t timestamp_us;
    int32_t altitude_mm;
} baro_sample_t;

typedef struct {
    uint32_t timestamp_us;
    int32_t lat_e7;
    int32_t lon_e7;
} gps_sample_t;

K_MSGQ_DEFINE(imu_q, sizeof(imu_sample_t), 32, 4);
K_MSGQ_DEFINE(baro_q, sizeof(baro_sample_t), 8, 4);
K_MSGQ_DEFINE(gps_q, sizeof(gps_sample_t), 4, 4);

static volatile uint32_t g_imu_drops = 0U;
static volatile uint32_t g_baro_drops = 0U;
static volatile uint32_t g_gps_drops = 0U;

static void imu_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    uint32_t tick = 0U;
    int64_t next_ms = k_uptime_get();

    for (;;) {
        imu_sample_t s = {
            .timestamp_us = k_cyc_to_us_floor32(k_cycle_get_32()),
            .accel_z_mg = (int16_t)(1000 + (int16_t)(tick % 16U) - 8)
        };
        /* Non-blocking push: never stall the 1 kHz sensor producer. */
        if (k_msgq_put(&imu_q, &s, K_NO_WAIT) != 0) {
            g_imu_drops++;
        }
        tick++;
        next_ms += 1;
        k_sleep(K_TIMEOUT_ABS_MS(next_ms));
    }
}

static void baro_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    int64_t next_ms = k_uptime_get();

    for (;;) {
        baro_sample_t s = {
            .timestamp_us = k_cyc_to_us_floor32(k_cycle_get_32()),
            .altitude_mm = 120500
        };
        if (k_msgq_put(&baro_q, &s, K_NO_WAIT) != 0) {
            g_baro_drops++;
        }
        next_ms += 10;
        k_sleep(K_TIMEOUT_ABS_MS(next_ms));
    }
}

static void gps_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    int64_t next_ms = k_uptime_get();

    for (;;) {
        gps_sample_t s = {
            .timestamp_us = k_cyc_to_us_floor32(k_cycle_get_32()),
            .lat_e7 = 410082000,
            .lon_e7 = 289784000
        };
        if (k_msgq_put(&gps_q, &s, K_NO_WAIT) != 0) {
            g_gps_drops++;
        }
        next_ms += 100;
        k_sleep(K_TIMEOUT_ABS_MS(next_ms));
    }
}

static void fusion_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    imu_sample_t imu;
    baro_sample_t baro = {0};
    gps_sample_t gps = {0};
    int32_t fused_alt_mm = 120500;
    uint32_t count = 0U;

    for (;;) {
        if (k_msgq_get(&imu_q, &imu, K_FOREVER) == 0) {
            if (k_msgq_get(&baro_q, &baro, K_NO_WAIT) == 0) {
                /* Fixed-point complementary update: 98% prediction + 2% baro */
                fused_alt_mm = (fused_alt_mm * 98 + baro.altitude_mm * 2) / 100;
            }
            while (k_msgq_get(&gps_q, &gps, K_NO_WAIT) == 0) {
                /* Drain GPS queue so slow consumer telemetry never stalls/overflows. */
            }
            if ((++count % 1000U) == 0U) {
                printk("[FUSION] t=%u us az=%d mg alt=%d mm gps=(%d,%d) drops=(%u,%u,%u)\n",
                       imu.timestamp_us,
                       imu.accel_z_mg,
                       fused_alt_mm,
                       gps.lat_e7,
                       gps.lon_e7,
                       g_imu_drops,
                       g_baro_drops,
                       g_gps_drops);
            }
        }
    }
}

K_THREAD_DEFINE(imu_tid,    1024, imu_thread,    NULL, NULL, NULL, 1, 0, 0);
K_THREAD_DEFINE(fusion_tid, 2048, fusion_thread, NULL, NULL, NULL, 2, 0, 0);
K_THREAD_DEFINE(baro_tid,   1024, baro_thread,   NULL, NULL, NULL, 3, 0, 0);
K_THREAD_DEFINE(gps_tid,    1024, gps_thread,    NULL, NULL, NULL, 4, 0, 0);
