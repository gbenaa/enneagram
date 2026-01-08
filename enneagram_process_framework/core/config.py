from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Exp01Config:
    octave_path: List[int]
    advance_steps: List[int]
    true_interval_indices: List[int]
    deviation_deck: List[str]
    max_time_steps: int
    players: int
    shocks_init: int

    @staticmethod
    def legacy_default(max_time_steps: int) -> "Exp01Config":
        return Exp01Config(
            octave_path=[1, 4, 2, 8, 5, 7, 1],
            advance_steps=[1, 1, 2],
            true_interval_indices=[1, 4],
            deviation_deck=[
                "Momentum loss",
                "False urgency",
                "Fragmentation",
                "Overcompensation",
                "Repetition loop",
            ],
            max_time_steps=max_time_steps,
            players=1,
            shocks_init=1,
        )
