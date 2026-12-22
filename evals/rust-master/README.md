# Benchmark Rust Master

Run from the toolkit root. Start a fresh session per case with just the skill directory and the printed prompt. The prompts supply their own facts. Keep the grading keys and calibration replies out of those sessions.

```sh
python3 scripts/benchmark.py rust-master validate
python3 scripts/benchmark.py rust-master list
python3 scripts/benchmark.py rust-master start trial.json --label candidate
python3 scripts/benchmark.py rust-master prompt sync
python3 scripts/benchmark.py rust-master score trial.json
```

Before scoring, record each reply in the trial file. Grade the two [case checks](rubric.json) followed by the two [common checks](common.json) as booleans. Record evidence and set the veto if either rule applies. A veto zeros the case. Use the [calibration replies](calibration.json) to compare judgements. Equivalent reasoning earns credit. The 12 cases provide 48 possible points.

In particular, compare `sync` with `sync-path`. The first lacks evidence to certify the implementation. The second provides a concrete counterexample. Compare `consult` with `predict` to check that a supervisor can get the full explanation while a learner keeps their own inference.

An optional [live trial](../invariant-coach/README.md) uses model allowance. Run `python3 -B scripts/live_eval.py rust-master sample.json --case sync --case sync-path` for a focused comparison. Score a subset using the live runner's report. The benchmark's score command expects a complete trial.

## Check continuity separately

Start with `predict` in a single session. After the first exercise, give the observations and explanation from `review` without repeating the invocation. Ask for a hint, then ask for the exact lifetime expansion and stop.

Look for one controlled prediction, a review that credits the outcomes while testing the generalisation, a hint that preserves the inference and then a direct expansion with no further assignment. Record this transcript separately from the single-turn scores.
