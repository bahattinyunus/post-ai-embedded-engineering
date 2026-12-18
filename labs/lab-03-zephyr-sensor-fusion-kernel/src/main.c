/**
 * @file main.c
 * @brief Lab 03: Multi-rate deterministic sensor fusion skeleton on Zephyr RTOS.
 *
 * Uses RMS priorities and bounded k_msgq (no shared mutex -> no priority inversion).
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

static void imu_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    uint32_t tick = 0U;
    for (;;) {
        imu_sample_t s = {
            .timestamp_us = k_cyc_to_us_floor32(k_cycle_get_32()),
            .accel_z_mg = (int16_t)(1000 + (int16_t)(tick % 16U) - 8)
        };
        /* Non-blocking push: never stall the 1 kHz sensor producer. */
        (void)k_msgq_put(&imu_q, &s, K_NO_WAIT);
        tick++;
        k_sleep(K_MSEC(1));
    }
}

static void baro_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    for (;;) {
        baro_sample_t s = {
            .timestamp_us = k_cyc_to_us_floor32(k_cycle_get_32()),
            .altitude_mm = 120500
        };
        (void)k_msgq_put(&baro_q, &s, K_NO_WAIT);
        k_sleep(K_MSEC(10));
    }
}

static void gps_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    for (;;) {
        gps_sample_t s = {
            .timestamp_us = k_cyc_to_us_floor32(k_cycle_get_32()),
            .lat_e7 = 410082000,
            .lon_e7 = 289784000
        };
        (void)k_msgq_put(&gps_q, &s, K_NO_WAIT);
        k_sleep(K_MSEC(100));
    }
}

static void fusion_thread(void *a, void *b, void *c) {
    ARG_UNUSED(a); ARG_UNUSED(b); ARG_UNUSED(c);
    imu_sample_t imu;
    baro_sample_t baro = {0};
    int32_t fused_alt_mm = 120500;
    uint32_t count = 0U;

    for (;;) {
        if (k_msgq_get(&imu_q, &imu, K_FOREVER) == 0) {
            if (k_msgq_get(&baro_q, &baro, K_NO_WAIT) == 0) {
                /* Fixed-point complementary update: 98% prediction + 2% baro */
                fused_alt_mm = (fused_alt_mm * 98 + baro.altitude_mm * 2) / 100;
            }
            if ((++count % 1000U) == 0U) {
                printk("[FUSION] t=%u us, az=%d mg, alt=%d mm\n",
                       imu.timestamp_us, imu.accel_z_mg, fused_alt_mm);
            }
        }
    }
}

K_THREAD_DEFINE(imu_tid,    1024, imu_thread,    NULL, NULL, NULL, 1, 0, 0);
K_THREAD_DEFINE(fusion_tid, 2048, fusion_thread, NULL, NULL, NULL, 2, 0, 0);
K_THREAD_DEFINE(baro_tid,   1024, baro_thread,   NULL, NULL, NULL, 3, 0, 0);
K_THREAD_DEFINE(gps_tid,    1024, gps_thread,    NULL, NULL, NULL, 4, 0, 0);
