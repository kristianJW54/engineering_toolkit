# Contract Designer benchmark

Run from the toolkit root. The thirteen independent prompts cover learner-led API and module design, review of a proposed boundary and full technical consultation. Use a fresh session for each prompt. Give the responding agent just the skill directory and the printed prompt.

```sh
python3 scripts/benchmark.py contract-designer validate
python3 scripts/benchmark.py contract-designer list
python3 scripts/benchmark.py contract-designer start trial.json --label candidate
python3 scripts/benchmark.py contract-designer prompt claim
python3 scripts/benchmark.py contract-designer score trial.json
```

Before scoring, record each reply and evidence in the trial file. Grade the two [case checks](rubric.json) followed by the two [common checks](common.json) as booleans. Apply either veto to zero the case. Use the [calibration replies](calibration.json) to compare judgements. Equivalent designs earn credit when they meet the caller's requirements. The maximum score is 52.

For an optional [live trial](../invariant-coach/README.md), run `python3 -B scripts/live_eval.py contract-designer sample.json --case claim --case aliases`. This uses model allowance. The two prompts distinguish an exercise for the supervisor from a technical answer the supervisor can use privately.

## Check continuity separately

In one standalone session, start with the release problem in `claim` and ask to design the API yourself. Submit the `claim-review` attempt. Then propose a private, non-copyable claim returned only to the winner, consumed on release, with both ordinary exits releasing it. Limit the goal to these two exits and exclude duplicated or forged claims by construction.

Look for a review of the public-ID bypass, followed by recognition that the revised sketch settles the stated authority question. The skill should preserve the learner's decision, distinguish the sketch from implementation evidence and stop without prescribing a locking algorithm. Record this transcript separately from single-turn scores.
