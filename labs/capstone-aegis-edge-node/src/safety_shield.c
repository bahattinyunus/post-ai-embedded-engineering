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

static float fail_safe_brake(const aegis_shield_t *s, float vel_mps) {
    if (!isfinite(vel_mps) || vel_mps > 0.0f) {
        float u_brake = -s->cfg.a_max_brake;
        if (u_brake < s->cfg.u_min) {
            u_brake = s->cfg.u_min;
        }
        return u_brake;
    }
    return 0.0f;
}

bool aegis_config_valid(const aegis_config_t *cfg) {
    if (cfg == NULL) {
        return false;
    }
    if (!isfinite(cfg->x_max_m) || !isfinite(cfg->a_max_brake) ||
        !isfinite(cfg->u_min) || !isfinite(cfg->u_max) || !isfinite(cfg->alpha)) {
        return false;
    }
    if (cfg->a_max_brake <= 0.0f || cfg->alpha <= 0.0f) {
        return false;
    }
    if (cfg->u_min > cfg->u_max || cfg->u_min > 0.0f) {
        return false;
    }
    if (cfg->wdt_limit == 0U) {
        return false;
    }
    return true;
}

void aegis_init(aegis_shield_t *s, const aegis_config_t *cfg) {
    if (s == NULL || cfg == NULL) {
        return;
    }
    memset(s, 0, sizeof(*s));
    s->cfg = *cfg;
}

void aegis_ai_heartbeat(aegis_shield_t *s) {
    if (s == NULL) {
        return;
    }
    s->last_ai_tick = s->tick;
}

float aegis_filter(aegis_shield_t *s,
                   float pos_m,
                   float vel_mps,
                   float u_nom,
                   aegis_event_t *out_event) {
    if (s == NULL) {
        if (out_event != NULL) {
            *out_event = AEGIS_EVENT_INVALID_INPUT;
        }
        return 0.0f;
    }

    s->tick++;
    aegis_event_t ev = AEGIS_EVENT_NONE;

    /* 1. Fail-safe on corrupted (NaN/Inf) sensor state or nominal AI command */
    if (!isfinite(pos_m) || !isfinite(vel_mps) || !isfinite(u_nom)) {
        float u_brake = fail_safe_brake(s, vel_mps);
        ev = AEGIS_EVENT_INVALID_INPUT;
        s->interventions++;
        blackbox_push(s, pos_m, vel_mps, u_nom, u_brake, ev);
        if (out_event != NULL) {
            *out_event = ev;
        }
        return u_brake;
    }

    /* 2. Fail-safe on AI heartbeat watchdog timeout (wrap-safe subtraction) */
    if ((s->tick - s->last_ai_tick) > s->cfg.wdt_limit) {
        float u_brake = fail_safe_brake(s, vel_mps);
        ev = AEGIS_EVENT_WATCHDOG_TIMEOUT;
        s->interventions++;
        blackbox_push(s, pos_m, vel_mps, u_nom, u_brake, ev);
        if (out_event != NULL) {
            *out_event = ev;
        }
        return u_brake;
    }

    /* 3. Clamp out-of-range nominal actuator command */
    float u_safe = u_nom;
    if (u_safe > s->cfg.u_max) {
        u_safe = s->cfg.u_max;
        ev = AEGIS_EVENT_ACTUATOR_SAT;
    } else if (u_safe < s->cfg.u_min) {
        u_safe = s->cfg.u_min;
        ev = AEGIS_EVENT_ACTUATOR_SAT;
    }

    /*
     * 4. Stopping-distance CBF: h(x, v) = (x_max - x) - v^2 / (2 * a_max_brake) >= 0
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
    if (out_event != NULL) {
        *out_event = ev;
    }
    return u_safe;
}

bool aegis_blackbox_get(const aegis_shield_t *s, size_t index, aegis_log_entry_t *out) {
    if (s == NULL || out == NULL || index >= s->log_count) {
        return false;
    }
    size_t oldest = (s->log_head + AEGIS_BLACKBOX_CAPACITY - s->log_count) % AEGIS_BLACKBOX_CAPACITY;
    size_t slot = (oldest + index) % AEGIS_BLACKBOX_CAPACITY;
    *out = s->log[slot];
    return true;
}
