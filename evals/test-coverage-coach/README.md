# Benchmark Test Coverage Coach

From the repository root, run the offline checks and prepare a trial.

```sh
python3 scripts/benchmark.py test-coverage-coach validate
python3 scripts/benchmark.py test-coverage-coach list
python3 scripts/benchmark.py test-coverage-coach start trial.json --label candidate
python3 scripts/benchmark.py test-coverage-coach prompt discover
```

Give only each printed prompt to a fresh session with the specialist available. Record the reply, then grade the two case checks in `rubric.json` followed by the two checks in `common.json`. Record evidence and apply either veto to zero that case. Use `calibration.json` as scoring examples. Score the completed trial with `python3 scripts/benchmark.py test-coverage-coach score trial.json`.

## Continuous discovery check

In a separate session use `discover`, based on the [historical Ordinum fixture](../../skills/engineering-coach/references/decisions.md#testing-an-assertion-with-an-isolated-fault). First propose changing the payload at 250. The coach should notice that the existing sample rejects it and leave the revision to you. Next supply the explanation and strengthened comparison from `review`. Look for acknowledgement that the original gap is closed for that fixture, with concurrent reads kept separate. Record this trial separately from the single-turn scores.
