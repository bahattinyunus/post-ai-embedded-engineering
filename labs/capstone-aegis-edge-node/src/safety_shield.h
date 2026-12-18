#ifndef AEGIS_SAFETY_SHIELD_H
#define AEGIS_SAFETY_SHIELD_H

/**
 * @file safety_shield.h
 * @brief Deterministic 1D CBF Safety Shield with watchdog and black-box logger.
 *        Zero dynamic allocation; safe for Cortex-M / Zephyr / bare-metal.
 */

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define AEGIS_BLACKBOX_CAPACITY 64U

typedef enum {
    AEGIS_EVENT_NONE = 0,
    AEGIS_EVENT_CBF_CLAMP = 1,
    AEGIS_EVENT_WATCHDOG_TIMEOUT = 2,
    AEGIS_EVENT_ACTUATOR_SAT = 3
} aegis_event_t;

typedef struct {
    uint32_t tick;
    float pos_m;
    float vel_mps;
    float u_nom;
    float u_safe;
    aegis_event_t event;
} aegis_log_entry_t;

typedef struct {
    float x_max_m;        /* Hard wall position (m) */
    float a_max_brake;    /* Maximum braking deceleration (> 0, m/s^2) */
    float u_min;          /* Actuator lower acceleration limit (m/s^2) */
    float u_max;          /* Actuator upper acceleration limit (m/s^2) */
    float alpha;          /* CBF class-K decay rate (> 0) */
    uint32_t wdt_limit;   /* Max ticks allowed without fresh AI heartbeat */
} aegis_config_t;

typedef struct {
    aegis_config_t cfg;
    uint32_t tick;
    uint32_t last_ai_tick;
    uint32_t interventions;
    size_t log_head;
    size_t log_count;
    aegis_log_entry_t log[AEGIS_BLACKBOX_CAPACITY];
} aegis_shield_t;

void aegis_init(aegis_shield_t *s, const aegis_config_t *cfg);
void aegis_ai_heartbeat(aegis_shield_t *s);
float aegis_filter(aegis_shield_t *s, float pos_m, float vel_mps, float u_nom, aegis_event_t *out_event);

#endif /* AEGIS_SAFETY_SHIELD_H */
