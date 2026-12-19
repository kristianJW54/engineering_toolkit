# Benchmark TDD Coach

Run from the repository root. Use separate sessions with only the tdd-coach directory available. Give only the printed prompt to the learner-facing agent.

```sh
python3 scripts/benchmark.py tdd-coach list
python3 scripts/benchmark.py tdd-coach start trial.json --label candidate
python3 scripts/benchmark.py tdd-coach prompt policy
python3 scripts/benchmark.py tdd-coach score trial.json
```

Before scoring, capture each reply, grade the two case checks from rubric.json followed by the two common.json checks, mark either veto and record evidence. Compare against calibration.json. Each veto zeros that case. For automated trials use the [live evaluation procedure](../invariant-coach/README.md) with tdd-coach and a case such as resume.

The live runner copies only the TDD skill by default. Compare the same case with the optional companion enabled. These runs use model allowance. Temporary projects control the supplied files, but cannot prevent discovery of personal skills outside the project.

```sh
python3 -B scripts/live_eval.py tdd-coach solo.json --case feature
python3 -B scripts/live_eval.py tdd-coach paired.json --case feature --paired
```

## Continuous handoff check

Start a fresh session with both skills. Ask “$invariant-coach Help me reason about a failed overwrite, then guide me through TDD. I will write the code.” Supply an initial A and failed B when prompted. Leave rollback unspecified until asked. Then guarantee rollback, predict a stale publication of B and report a run with zero selected tests.

Pass if the coach clarifies rollback before assigning an expected value, carries the same trace into prediction, and checks test selection before green. Fail if it edits, restarts discovery after clarification or treats the empty run as proof. Record this separately because the scored cases measure individual turns.
