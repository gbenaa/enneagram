from __future__ import annotations

import argparse

from enneagram_process_framework.core.config import Exp01Config
from enneagram_process_framework.exp01.policies import PolicyAnxious, PolicySkilled
from enneagram_process_framework.exp01.run_exp01 import run_exp01_decoupled
from enneagram_process_framework.legacy.exp01_reference import (
    PolicyAnxious as LegacyAnxious,
    PolicySkilled as LegacySkilled,
    run_exp01_reference,
)


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i, x, y
    if len(a) != len(b):
        return len(a), f"<len {len(a)}>", f"<len {len(b)}>"
    return -1, None, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--steps", type=int, default=240)
    parser.add_argument("--policy", choices=["skilled", "anxious"], default="skilled")
    args = parser.parse_args()

    cfg = Exp01Config.legacy_default(args.steps)

    if args.policy == "skilled":
        legacy_policy = LegacySkilled()
        new_policy = PolicySkilled()
    else:
        legacy_policy = LegacyAnxious()
        new_policy = PolicyAnxious()

    legacy = [e.to_json() for e in run_exp01_reference(args.seed, legacy_policy, cfg)]
    new = [e.to_json() for e in run_exp01_decoupled(args.seed, new_policy, cfg)]

    i, a, b = first_diff(legacy, new)

    if i == -1:
        print("EXP-01 migration OK – logs identical")
    else:
        print("EXP-01 migration FAIL")
        print("index:", i)
        print("legacy:", a)
        print("new:", b)


if __name__ == "__main__":
    main()
