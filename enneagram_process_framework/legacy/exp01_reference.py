from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Optional

from enneagram_process_framework.core.config import Exp01Config
from enneagram_process_framework.core.types import ProcessEventResolved


class Policy:
    def decide_called_interval(self, rng: random.Random, cues: Dict[str, float]) -> bool:
        raise NotImplementedError

    def decide_intervention(self, rng, called_interval, attention, shocks, fear) -> str:
        raise NotImplementedError


class PolicySkilled(Policy):
    def decide_called_interval(self, rng, cues):
        score = (
            1.40 * cues["ineffectiveness"]
            + 1.15 * cues["internal_noise"]
            + 0.15 * cues["urgency"]
            - 1.40 * cues["false_urgency_hint"]
        )
        p = 1.0 / (1.0 + math.exp(-(score - 1.05)))
        return rng.random() < p

    def decide_intervention(self, rng, called_interval, attention, shocks, fear):
        if not called_interval:
            return "none"
        if attention > 0 and fear <= 2:
            return "attention"
        if shocks > 0 and fear >= 2:
            return "shock"
        return "none"


class PolicyAnxious(Policy):
    def decide_called_interval(self, rng, cues):
        score = (
            0.75 * cues["urgency"]
            + 0.55 * cues["ineffectiveness"]
            + 0.55 * cues["internal_noise"]
        )
        p = 1.0 / (1.0 + math.exp(-(score - 0.55)))
        return rng.random() < p

    def decide_intervention(self, rng, called_interval, attention, shocks, fear):
        if not called_interval:
            return "none"
        if attention > 0:
            return "attention"
        if shocks > 0:
            return "shock"
        return "none"


@dataclass
class _State:
    attention: int
    shocks: int
    fear: int
    position_index: int
    recent_deviation: bool


def _clamp(x):
    return max(0.0, min(1.0, x))


def run_exp01_reference(seed: int, policy: Policy, cfg: Exp01Config):
    rng = random.Random(seed)
    true_int = set(cfg.true_interval_indices)

    state = _State(cfg.players, cfg.shocks_init, 0, 0, False)
    out = []

    for t in range(1, cfg.max_time_steps + 1):
        if state.position_index >= len(cfg.octave_path) - 1:
            state.position_index = 0

        step_size = rng.choice(cfg.advance_steps)
        before = state.position_index
        after = min(before + step_size, len(cfg.octave_path) - 1)

        crossed = any(i in true_int for i in range(before + 1, after + 1))

        ti = 1.0 if after in true_int else 0.0

        cues = {
            "ineffectiveness": _clamp(
                0.15 + 0.70 * ti + 0.10 * (state.attention == 0) + 0.10 * state.recent_deviation
            ),
            "internal_noise": _clamp(0.10 + 0.55 * ti + 0.25 * min(1.0, state.fear / 3.0)),
            "urgency": _clamp(0.10 + 0.15 * ti + 0.45 * min(1.0, state.fear / 3.0)),
            "false_urgency_hint": 0.8 if (state.fear >= 2 and ti < 0.5) else 0.0,
        }

        called = policy.decide_called_interval(rng, cues)
        missed = crossed and not called
        false = (not crossed) and called

        intervention = policy.decide_intervention(
            rng, called, state.attention, state.shocks, state.fear
        )

        ab, sb, fb = state.attention, state.shocks, state.fear

        if intervention == "attention" and state.attention > 0:
            state.attention -= 1
        elif intervention == "shock" and state.shocks > 0:
            state.shocks -= 1
        elif intervention in ("attention", "shock"):
            intervention = "none"

        if state.attention == 0 and crossed:
            state.fear += 1

        deviation = None
        if crossed and not (called and intervention in ("attention", "shock")):
            deviation = rng.choice(cfg.deviation_deck)

        state.recent_deviation = deviation is not None
        state.position_index = after

        out.append(
            ProcessEventResolved(
                t, before, after, step_size, crossed,
                called, missed, false, intervention,
                ab, sb, fb, state.fear, deviation, cues
            )
        )

    return out
