/**
 * @file test_safety_shield.c
 * @brief Host unit tests for Aegis-Edge deterministic CBF safety shield.
 */

#include "safety_shield.h"

#include <assert.h>
#include <math.h>
#include <stdio.h>

static aegis_config_t default_cfg(void) {
    aegis_config_t cfg = {
        .x_max_m = 10.0f,
        .a_max_brake = 4.0f,
        .u_min = -4.0f,
        .u_max = 3.0f,
        .alpha = 2.0f,
        .wdt_limit = 10U
    };
    return cfg;
}

static void test_config_validation(void) {
    aegis_config_t cfg = default_cfg();
    assert(aegis_config_valid(&cfg));
    assert(!aegis_config_valid(NULL));

    aegis_config_t bad = cfg;
    bad.a_max_brake = 0.0f;
    assert(!aegis_config_valid(&bad));

    bad = cfg;
    bad.alpha = -1.0f;
    assert(!aegis_config_valid(&bad));

    bad = cfg;
    bad.u_min = 4.0f;
    assert(!aegis_config_valid(&bad));

    bad = cfg;
    bad.wdt_limit = 0U;
    assert(!aegis_config_valid(&bad));

    bad = cfg;
    bad.x_max_m = NAN;
    assert(!aegis_config_valid(&bad));
}

static void test_nominal_and_saturation(void) {
    aegis_shield_t s;
    aegis_config_t cfg = default_cfg();
    aegis_init(&s, &cfg);

    aegis_event_t ev = AEGIS_EVENT_INVALID_INPUT;
    aegis_ai_heartbeat(&s);
    float u = aegis_filter(&s, 1.0f, 0.5f, 1.5f, &ev);
    assert(ev == AEGIS_EVENT_NONE);
    assert(fabsf(u - 1.5f) < 1e-6f);
    assert(s.interventions == 0U);

    aegis_ai_heartbeat(&s);
    u = aegis_filter(&s, 1.0f, 0.5f, 10.0f, &ev);
    assert(ev == AEGIS_EVENT_ACTUATOR_SAT);
    assert(fabsf(u - 3.0f) < 1e-6f);
    assert(s.interventions == 1U);

    aegis_ai_heartbeat(&s);
    u = aegis_filter(&s, 1.0f, 0.5f, -99.0f, &ev);
    assert(ev == AEGIS_EVENT_ACTUATOR_SAT);
    assert(fabsf(u - (-4.0f)) < 1e-6f);
}

static void test_invalid_inputs_logged(void) {
    aegis_shield_t s;
    aegis_config_t cfg = default_cfg();
    aegis_init(&s, &cfg);

    aegis_event_t ev = AEGIS_EVENT_NONE;
    aegis_ai_heartbeat(&s);
    float u = aegis_filter(&s, 2.0f, 1.0f, NAN, &ev);
    assert(ev == AEGIS_EVENT_INVALID_INPUT);
    assert(fabsf(u - (-4.0f)) < 1e-6f);

    aegis_ai_heartbeat(&s);
    u = aegis_filter(&s, INFINITY, 1.0f, 0.0f, &ev);
    assert(ev == AEGIS_EVENT_INVALID_INPUT);
    assert(fabsf(u - (-4.0f)) < 1e-6f);

    aegis_ai_heartbeat(&s);
    u = aegis_filter(&s, 2.0f, -INFINITY, 1.0f, &ev);
    assert(ev == AEGIS_EVENT_INVALID_INPUT);
    assert(fabsf(u - (-4.0f)) < 1e-6f);

    aegis_ai_heartbeat(&s);
    u = aegis_filter(&s, 2.0f, 0.0f, NAN, &ev);
    assert(ev == AEGIS_EVENT_INVALID_INPUT);
    assert(fabsf(u - 0.0f) < 1e-6f);

    assert(s.interventions == 4U);
    assert(s.log_count == 4U);
}

static void test_cbf_and_watchdog_rollout(void) {
    aegis_shield_t s;
    aegis_config_t cfg = default_cfg();
    aegis_init(&s, &cfg);

    const float dt = 0.01f;
    float x = 0.0f;
    float v = 0.0f;
    float max_x = 0.0f;
    uint32_t cbf_hits = 0U;
    uint32_t wdt_hits = 0U;

    for (uint32_t step = 1U; step <= 600U; ++step) {
        if (step <= 480U) {
            aegis_ai_heartbeat(&s);
        }
        aegis_event_t ev = AEGIS_EVENT_NONE;
        float u = aegis_filter(&s, x, v, 3.0f, &ev);
        if (ev == AEGIS_EVENT_CBF_CLAMP) {
            cbf_hits++;
        } else if (ev == AEGIS_EVENT_WATCHDOG_TIMEOUT) {
            wdt_hits++;
        }
        float v_next = v + u * dt;
        if (v_next < 0.0f) {
            v_next = 0.0f;
        }
        x += v_next * dt;
        v = v_next;
        if (x > max_x) {
            max_x = x;
        }
    }

    assert(max_x <= cfg.x_max_m + 0.01f);
    assert(cbf_hits > 0U);
    assert(wdt_hits > 0U);
    assert(s.log_count == AEGIS_BLACKBOX_CAPACITY);

    /* Verify chronological order of ring buffer entries after wrap-around */
    aegis_log_entry_t prev;
    aegis_log_entry_t curr;
    assert(aegis_blackbox_get(&s, 0U, &prev));
    for (size_t i = 1U; i < s.log_count; ++i) {
        assert(aegis_blackbox_get(&s, i, &curr));
        assert(curr.tick > prev.tick);
        prev = curr;
    }
    assert(!aegis_blackbox_get(&s, AEGIS_BLACKBOX_CAPACITY, &curr));
}

int main(void) {
    test_config_validation();
    test_nominal_and_saturation();
    test_invalid_inputs_logged();
    test_cbf_and_watchdog_rollout();
    printf("[OK] All Aegis-Edge C11 safety shield tests passed.\n");
    return 0;
}
