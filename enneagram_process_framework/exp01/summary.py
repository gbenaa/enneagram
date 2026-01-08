from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from enneagram_process_framework.core.types import ProcessEventResolved


@dataclass(frozen=True)
class Exp01Summary:
    steps: int

    # = Interval recognition counts (crossing-based truth)
    true_intervals: int
    called_intervals: int
    correct_calls: int
    false_calls: int
    missed_true: int

    # = Cue-alignment diagnostics (landing-based)
    landed_on_interval: int
    crossed_not_landed: int
    step_size_2: int
    step_size_2_crossed_true: int

    # = Process side-effects
    deviations: int
    fear_final: int
    fear_mean: float

    def to_row(self) -> Dict[str, object]:
        return {
            "steps": self.steps,
            "true_intervals": self.true_intervals,
            "called_intervals": self.called_intervals,
            "correct_calls": self.correct_calls,
            "false_calls": self.false_calls,
            "missed_true": self.missed_true,
            "landed_on_interval": self.landed_on_interval,
            "crossed_not_landed": self.crossed_not_landed,
            "step_size_2": self.step_size_2,
            "step_size_2_crossed_true": self.step_size_2_crossed_true,
            "deviations": self.deviations,
            "fear_final": self.fear_final,
            "fear_mean": self.fear_mean,
        }


def summarise_exp01(events: List[ProcessEventResolved], true_interval_indices: List[int]) -> Exp01Summary:
    true_set = set(true_interval_indices)
    steps = len(events)

    true_intervals = sum(1 for e in events if e.true_interval)
    called_intervals = sum(1 for e in events if e.called_interval)

    correct_calls = sum(1 for e in events if e.true_interval and e.called_interval)
    false_calls = sum(1 for e in events if e.false_call)
    missed_true = sum(1 for e in events if e.missed_true)

    landed_on_interval = sum(1 for e in events if (e.position_index_after in true_set))
    crossed_not_landed = sum(1 for e in events if (e.true_interval and (e.position_index_after not in true_set)))

    step_size_2 = sum(1 for e in events if e.step_size == 2)
    step_size_2_crossed_true = sum(1 for e in events if (e.step_size == 2 and e.true_interval))

    deviations = sum(1 for e in events if e.deviation is not None)

    fear_final = events[-1].fear_after if events else 0
    fear_mean = (sum(e.fear_after for e in events) / steps) if steps else 0.0

    return Exp01Summary(
        steps=steps,
        true_intervals=true_intervals,
        called_intervals=called_intervals,
        correct_calls=correct_calls,
        false_calls=false_calls,
        missed_true=missed_true,
        landed_on_interval=landed_on_interval,
        crossed_not_landed=crossed_not_landed,
        step_size_2=step_size_2,
        step_size_2_crossed_true=step_size_2_crossed_true,
        deviations=deviations,
        fear_final=fear_final,
        fear_mean=float(fear_mean),
    )
