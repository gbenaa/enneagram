from __future__ import annotations

import math
import random

from enneagram_process_framework.core.types import ActionIntent, Cues


class PolicySkilled:
    def decide(self, rng: random.Random, cues: Cues, attention: int, shocks: int, fear: int) -> ActionIntent:
        c = cues.to_dict()

        score = (
            1.40 * c["ineffectiveness"]
            + 1.15 * c["internal_noise"]
            + 0.15 * c["urgency"]
            - 1.40 * c["false_urgency_hint"]
        )
        p = 1.0 / (1.0 + math.exp(-(score - 1.05)))
        called = rng.random() < p

        if not called:
            intervention = "none"
        elif attention > 0 and fear <= 2:
            intervention = "attention"
        elif shocks > 0 and fear >= 2:
            intervention = "shock"
        else:
            intervention = "none"

        return ActionIntent(called, intervention)


class PolicyAnxious:
    def decide(self, rng: random.Random, cues: Cues, attention: int, shocks: int, fear: int) -> ActionIntent:
        c = cues.to_dict()

        score = (
            0.75 * c["urgency"]
            + 0.55 * c["ineffectiveness"]
            + 0.55 * c["internal_noise"]
        )
        p = 1.0 / (1.0 + math.exp(-(score - 0.55)))
        called = rng.random() < p

        if not called:
            intervention = "none"
        elif attention > 0:
            intervention = "attention"
        elif shocks > 0:
            intervention = "shock"
        else:
            intervention = "none"

        return ActionIntent(called, intervention)
