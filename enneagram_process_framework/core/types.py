from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Dict, Optional


@dataclass(frozen=True)
class ProcessEventTruth:
    t: int
    position_index_before: int
    position_index_after: int
    step_size: int
    crossed_true_interval: bool


@dataclass(frozen=True)
class Cues:
    ineffectiveness: float
    urgency: float
    internal_noise: float
    false_urgency_hint: float

    def to_dict(self) -> Dict[str, float]:
        return {
            "ineffectiveness": float(self.ineffectiveness),
            "urgency": float(self.urgency),
            "internal_noise": float(self.internal_noise),
            "false_urgency_hint": float(self.false_urgency_hint),
        }


@dataclass(frozen=True)
class ActionIntent:
    called_interval: bool
    intervention: str


@dataclass(frozen=True)
class ProcessEventResolved:
    t: int
    position_index_before: int
    position_index_after: int
    step_size: int
    true_interval: bool
    called_interval: bool
    missed_true: bool
    false_call: bool
    intervention: str
    attention_before: int
    shocks_before: int
    fear_before: int
    fear_after: int
    deviation: Optional[str]
    cues: Dict[str, float]

    def to_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True)
