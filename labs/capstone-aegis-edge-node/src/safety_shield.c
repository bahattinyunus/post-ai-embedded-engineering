#include "safety_shield.h"

#include <math.h>
#include <string.h>

static void blackbox_push(aegis_shield_t *s,
                          float pos_m,
                          float vel_mps,
                          float u_nom,
                          float u_safe,
                          aegis_event_t ev) {
    aegis_log_entry_t *slot = &s->log[s->log_head];
    slot->tick = s->tick;
    slot->pos_m = pos_m;
    slot->vel_mps = vel_mps;
    slot->u_nom = u_nom;
    slot->u_safe = u_safe;
    slot->event = ev;

    s->log_head = (s->log_head + 1U) % AEGIS_BLACKBOX_CAPACITY;
    if (s->log_count < AEGIS_BLACKBOX_CAPACITY) {
        s->log_count++;
    }
}

void aegis_init(aegis_shield_t *s, const aegis_config_t *cfg) {
    memset(s, 0, sizeof(*s));
    s->cfg = *cfg;
}

void aegis_ai_heartbeat(aegis_shield_t *s) {
    s->last_ai_tick = s->tick;
}

float aegis_filter(aegis_shield_t *s,
                   float pos_m,
                   float vel_mps,
                   float u_nom,
                   aegis_event_t *out_event) {
    s->tick++;
    aegis_event_t ev = AEGIS_EVENT_NONE;

    /* 1. Fail-safe on AI heartbeat watchdog timeout */
    if ((s->tick - s->last_ai_tick) > s->cfg.wdt_limit) {
        float u_brake = -s->cfg.a_max_brake;
        ev = AEGIS_EVENT_WATCHDOG_TIMEOUT;
        s->interventions++;
        blackbox_push(s, pos_m, vel_mps, u_nom, u_brake, ev);
        if (out_event) {
            *out_event = ev;
        }
        return u_brake;
    }

    /* 2. Clamp NaN/Inf or out-of-range nominal command */
    float u_safe = isfinite(u_nom) ? u_nom : -s->cfg.a_max_brake;
    if (u_safe > s->cfg.u_max) {
        u_safe = s->cfg.u_max;
        ev = AEGIS_EVENT_ACTUATOR_SAT;
    } else if (u_safe < s->cfg.u_min) {
        u_safe = s->cfg.u_min;
        ev = AEGIS_EVENT_ACTUATOR_SAT;
    }

    /*
     * 3. Stopping-distance CBF: h(x, v) = (x_max - x) - v^2 / (2 * a_max_brake) >= 0
     *    For v > 0: h_dot = -v - (v / a_max_brake) * u >= -alpha * h
     *    => u <= a_max_brake * (alpha * h / v - 1)
     */
    if (vel_mps > 0.01f) {
        float h = (s->cfg.x_max_m - pos_m) - (vel_mps * vel_mps) / (2.0f * s->cfg.a_max_brake);
        float u_cbf_max = s->cfg.a_max_brake * ((s->cfg.alpha * h) / vel_mps - 1.0f);
        if (u_safe > u_cbf_max) {
            u_safe = u_cbf_max;
            if (u_safe < s->cfg.u_min) {
                u_safe = s->cfg.u_min;
            }
            ev = AEGIS_EVENT_CBF_CLAMP;
        }
    } else if (pos_m >= s->cfg.x_max_m && u_safe > 0.0f) {
        u_safe = 0.0f;
        ev = AEGIS_EVENT_CBF_CLAMP;
    }

    if (ev != AEGIS_EVENT_NONE) {
        s->interventions++;
        blackbox_push(s, pos_m, vel_mps, u_nom, u_safe, ev);
    }
    if (out_event) {
        *out_event = ev;
    }
    return u_safe;
}
