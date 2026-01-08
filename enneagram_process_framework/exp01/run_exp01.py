from __future__ import annotations

import argparse
import random

from enneagram_process_framework.core.config import Exp01Config
from enneagram_process_framework.exp01.cues import CueContext, CueGeneratorExp01
from enneagram_process_framework.exp01.law import ProcessLawEngineExp01
from enneagram_process_framework.exp01.policies import PolicyAnxious, PolicySkilled
from enneagram_process_framework.exp01.resolver import ResolverExp01


def run_exp01_decoupled(seed: int, policy, cfg: Exp01Config):
    rng = random.Random(seed)

    law = ProcessLawEngineExp01(cfg.octave_path, cfg.advance_steps, cfg.true_interval_indices)
    law_state = law.reset()

    cue_gen = CueGeneratorExp01(law.true_interval_indices_set)

    resolver = ResolverExp01(cfg.deviation_deck)
    res_state = resolver.reset(cfg.players, cfg.shocks_init)

    out = []

    for t in range(1, cfg.max_time_steps + 1):
        truth, law_state = law.step(rng, t, law_state)

        cues = cue_gen.observe(
            truth,
            CueContext(
                attention=res_state.attention,
                fear=res_state.fear,
                recent_deviation=res_state.recent_deviation,
            ),
        )

        intent = policy.decide(
            rng,
            cues,
            res_state.attention,
            res_state.shocks,
            res_state.fear,
        )

        resolved, res_state = resolver.resolve(rng, truth, cues, intent, res_state)
        out.append(resolved)

    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--steps", type=int, default=240)
    parser.add_argument("--policy", choices=["skilled", "anxious"], default="skilled")
    args = parser.parse_args()

    cfg = Exp01Config.legacy_default(args.steps)
    policy = PolicySkilled() if args.policy == "skilled" else PolicyAnxious()

    events = run_exp01_decoupled(args.seed, policy, cfg)
    for e in events:
        print(e.to_json())


if __name__ == "__main__":
    main()
