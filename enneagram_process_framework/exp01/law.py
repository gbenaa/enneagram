from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Set

from enneagram_process_framework.core.types import ProcessEventTruth


@dataclass
class LawState:
    position_index: int


class ProcessLawEngineExp01:
    def __init__(self, octave_path: List[int], advance_steps: List[int], true_interval_indices: List[int]):
        self._octave_path = octave_path
        self._advance_steps = advance_steps
        self._true_interval_indices: Set[int] = set(true_interval_indices)

    def reset(self) -> LawState:
        return LawState(position_index=0)

    def step(self, rng: random.Random, t: int, state: LawState):
        if state.position_index >= len(self._octave_path) - 1:
            state = LawState(position_index=0)

        step_size = rng.choice(self._advance_steps)
        before = state.position_index
        after = min(before + step_size, len(self._octave_path) - 1)

        crossed = any(i in self._true_interval_indices for i in range(before + 1, after + 1))

        truth = ProcessEventTruth(
            t=t,
            position_index_before=before,
            position_index_after=after,
            step_size=step_size,
            crossed_true_interval=crossed,
        )

        return truth, LawState(position_index=after)

    @property
    def true_interval_indices_set(self) -> Set[int]:
        return self._true_interval_indices
