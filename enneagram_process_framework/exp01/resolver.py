from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Optional

from enneagram_process_framework.core.types import (
    ActionIntent,
    Cues,
    ProcessEventResolved,
    ProcessEventTruth,
)


@dataclass
class ResolverState:
    attention: int
    shocks: int
    fear: int
    recent_deviation: bool


class ResolverExp01:
    def __init__(self, deviation_deck: List[str]):
        self._deck = deviation_deck

    def reset(self, players: int, shocks_init: int) -> ResolverState:
        return ResolverState(players, shocks_init, 0, False)

    def resolve(
        self,
        rng: random.Random,
        truth: ProcessEventTruth,
        cues: Cues,
        intent: ActionIntent,
        state: ResolverState,
    ):
        crossed = truth.crossed_true_interval
        called = intent.called_interval

        missed = crossed and not called
        false = (not crossed) and called

        intervention = intent.intervention

        ab, sb, fb = state.attention, state.shocks, state.fear

        if intervention == "attention" and state.attention > 0:
            state.attention -= 1
        elif intervention == "shock" and state.shocks > 0:
            state.shocks -= 1
        elif intervention in ("attention", "shock"):
            intervention = "none"

        if state.attention == 0 and crossed:
            state.fear += 1

        deviation: Optional[str] = None
        if crossed and not (called and intervention in ("attention", "shock")):
            deviation = rng.choice(self._deck)

        state.recent_deviation = deviation is not None

        resolved = ProcessEventResolved(
            truth.t,
            truth.position_index_before,
            truth.position_index_after,
            truth.step_size,
            crossed,
            called,
            missed,
            false,
            intervention,
            ab,
            sb,
            fb,
            state.fear,
            deviation,
            cues.to_dict(),
        )

        return resolved, state
