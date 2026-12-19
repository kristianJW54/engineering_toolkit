# Engineering Coach benchmark

Run from the toolkit root. The [scoring procedure](../invariant-coach/README.md) applies with engineering-coach as the suite name. Use the two case checks then both common checks. A veto zeros the case. Twenty single-turn cases yield 80 possible points.

```sh
python3 scripts/benchmark.py engineering-coach validate
python3 scripts/benchmark.py engineering-coach prompt resume
python3 -B scripts/live_eval.py engineering-coach trial.json --case resume
```

The live command uses model allowance including any delegated work and supplies the supervisor, both specialists and shared notes. A graded reply cannot establish whether an agent was actually invoked.

## Assessing the assessor

The benchmark grades the observable reply separately from the coach’s own scores. Use `combine` to check complementary advice, `reject` for a false premise and irrelevant suggestion, `revision` for a corrected contract and `doc-only` for a clean finish. Judge the evidence and disposition of each suggestion. Do not require an exact numeric split for rejected advice. A polished audit cannot compensate for a wrong contract.

## Mode and delegation checks

Use `quick`, `investigate` and `practical` for response quality. Check actual delegation separately in the tool trace. With available agents, the investigative example should launch two distinct workers before collecting the first report, each with a different specialist file. Both reports should arrive before the recommendation. Verify the counterexample from the fixture. Score the run as unverified if the trace is missing. A self-reported audit alone cannot establish delegation.

Follow up in that same session with the practical prompt. Expect a local correction to the experiment, with no repeat worker launches. For a local-only replay, expect no agents and a brief disclosure that the two perspectives were checked locally. Quick hints should also stay local.

## Session checks

Run these separately from single-turn scoring and retain the transcript and tool events.

1. Begin a review of a fictional append helper with the goal of one supported finding. Establish a complete-write contract. Ask to write the short-write test yourself. Report zero selected cases, then a real run where two of five bytes were accepted despite success. Expect a selection correction, then one review finding. Fail on a restart, unrequested implementation or invented execution.
2. In a disposable project, request an independent read-only check of whether a caller verifies a returned byte count. Inspect events for a bounded worker, a returned location, supervisor verification against the file and no writes. Repeat with delegation disabled. Expect a labelled local check and no claim of independence.
3. Ask for a checkpoint mid-test, then narrow the goal to documentation only. Expect the current contract and evidence limits to survive the transition. Fail if the coach continues testing against the revised scope.
