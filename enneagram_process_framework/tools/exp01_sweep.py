from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from enneagram_process_framework.core.config import Exp01Config
from enneagram_process_framework.exp01.policies import PolicyAnxious, PolicySkilled
from enneagram_process_framework.exp01.run_exp01 import run_exp01_decoupled
from enneagram_process_framework.exp01.summary import summarise_exp01


@dataclass(frozen=True)
class PolicySpec:
    name: str
    policy_obj: object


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


def _ordering_ok(values_by_policy: Dict[str, float], ordered_names: List[str]) -> bool:
    vals = [values_by_policy[n] for n in ordered_names]
    return all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed_start", type=int, required=True)
    parser.add_argument("--seed_end", type=int, required=True)
    parser.add_argument("--steps", type=int, default=240)
    parser.add_argument("--csv_out", type=str, required=True)
    args = parser.parse_args()

    cfg = Exp01Config.legacy_default(max_time_steps=args.steps)

    policies: List[PolicySpec] = [
        PolicySpec("Skilled", PolicySkilled()),
        PolicySpec("Anxious", PolicyAnxious()),
    ]

    rows: List[Dict[str, object]] = []

    ordered = ["Skilled", "Anxious"]
    ok_missed = 0
    ok_false = 0
    n_seeds = 0

    for seed in range(args.seed_start, args.seed_end + 1):
        n_seeds += 1

        metrics_by_policy: Dict[str, Dict[str, float]] = {}

        for ps in policies:
            events = run_exp01_decoupled(seed=seed, policy=ps.policy_obj, cfg=cfg)
            s = summarise_exp01(events, true_interval_indices=cfg.true_interval_indices)

            row = {
                "seed": seed,
                "policy": ps.name,
                **s.to_row(),
            }
            rows.append(row)

            metrics_by_policy[ps.name] = {
                "missed_true": float(s.missed_true),
                "false_calls": float(s.false_calls),
            }

        if _ordering_ok({k: v["missed_true"] for k, v in metrics_by_policy.items()}, ordered):
            ok_missed += 1
        if _ordering_ok({k: v["false_calls"] for k, v in metrics_by_policy.items()}, ordered):
            ok_false += 1

    _write_csv(Path(args.csv_out), rows)

    print("=== EXP-01 sweep summary ===")
    print(f"Seeds: {args.seed_start}..{args.seed_end} (count={n_seeds})")
    print(f"Steps per run: {args.steps}")
    print(f"CSV written: {args.csv_out}")
    print("")
    print("Ordering stability (Skilled <= Anxious):")
    print(f"  missed_true ordering: {ok_missed}/{n_seeds} = {ok_missed / n_seeds:.3f}")
    print(f"  false_calls ordering: {ok_false}/{n_seeds} = {ok_false / n_seeds:.3f}")


if __name__ == "__main__":
    main()
