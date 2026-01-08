from __future__ import annotations

from dataclasses import dataclass
from typing import Set

from enneagram_process_framework.core.types import Cues, ProcessEventTruth


def _clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


@dataclass
class CueContext:
    attention: int
    fear: int
    recent_deviation: bool


class CueGeneratorExp01:
    def __init__(self, true_interval_indices_set: Set[int]):
        self._true_interval_indices_set = true_interval_indices_set

    def observe(self, truth: ProcessEventTruth, ctx: CueContext) -> Cues:
        ti = 1.0 if truth.position_index_after in self._true_interval_indices_set else 0.0

        ineffectiveness = 0.15 + 0.70 * ti
        ineffectiveness += 0.10 * (1.0 if ctx.attention == 0 else 0.0)
        ineffectiveness += 0.10 * (1.0 if ctx.recent_deviation else 0.0)

        internal_noise = 0.10 + 0.55 * ti
        internal_noise += 0.25 * min(1.0, ctx.fear / 3.0)

        urgency = 0.10 + 0.15 * ti
        urgency += 0.45 * min(1.0, ctx.fear / 3.0)

        false_urgency_hint = 0.8 if (ctx.fear >= 2 and ti < 0.5) else 0.0

        return Cues(
            ineffectiveness=_clamp(ineffectiveness),
            urgency=_clamp(urgency),
            internal_noise=_clamp(internal_noise),
            false_urgency_hint=_clamp(false_urgency_hint),
        )
