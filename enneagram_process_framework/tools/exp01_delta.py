from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

from enneagram_process_framework.core.config import Exp01Config
from enneagram_process_framework.exp01.policies import PolicyAnxious, PolicySkilled
from enneagram_process_framework.exp01.run_exp01 import run_exp01_decoupled
from enneagram_process_framework.exp01.summary import summarise_exp01


def _write_csv(path: Path, rows: List[Dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError("No rows to write")
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed_start", type=int, required=True)
    parser.add_argument("--seed_end", type=int, required=True)
    parser.add_argument("--steps", type=int, default=240)
    parser.add_argument("--csv_out", type=str, required=True)
    args = parser.parse_args()

    cfg = Exp01Config.legacy_default(max_time_steps=args.steps)

    rows: List[Dict[str, object]] = []

    for seed in range(args.seed_start, args.seed_end + 1):
        ev_s = run_exp01_decoupled(seed=seed, policy=PolicySkilled(), cfg=cfg)
        ev_a = run_exp01_decoupled(seed=seed, policy=PolicyAnxious(), cfg=cfg)

        s = summarise_exp01(ev_s, true_interval_indices=cfg.true_interval_indices)
        a = summarise_exp01(ev_a, true_interval_indices=cfg.true_interval_indices)

        row = {
            "seed": seed,

            # = Core deltas (Skilled - Anxious)
            "delta_missed_true": s.missed_true - a.missed_true,
            "delta_false_calls": s.false_calls - a.false_calls,
            "delta_correct_calls": s.correct_calls - a.correct_calls,
            "delta_called_intervals": s.called_intervals - a.called_intervals,
            "delta_deviations": s.deviations - a.deviations,
            "delta_fear_final": s.fear_final - a.fear_final,
            "delta_fear_mean": s.fear_mean - a.fear_mean,

            # = Context (so you can interpret sign flips)
            "true_intervals_skilled": s.true_intervals,
            "true_intervals_anxious": a.true_intervals,
            "crossed_not_landed_skilled": s.crossed_not_landed,
            "crossed_not_landed_anxious": a.crossed_not_landed,
            "step_size_2_crossed_true_skilled": s.step_size_2_crossed_true,
            "step_size_2_crossed_true_anxious": a.step_size_2_crossed_true,
        }

        rows.append(row)

    _write_csv(Path(args.csv_out), rows)
    print(f"CSV written: {args.csv_out}")


if __name__ == "__main__":
    main()
