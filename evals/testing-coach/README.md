# Benchmark the testing coach

Measure one assistant turn per case. The suite covers simple boundaries, intermediate reasoning about code and tests, and advanced storage and concurrency scenarios. It includes incorrect learner claims, sound code, a learner who is stuck and an explicit request to leave coaching.

This is a human-graded benchmark. The script prepares a scorecard, checks completeness and computes scores. It never calls a model or judges text by matching phrases. The [calibration replies](calibration.json) are examples of grading decisions. They are separate from benchmark results.

## Collect replies

From the toolkit root, run the following with Python 3.10 or later. On Windows you can substitute `py -3` for `python3`.

```sh
python3 scripts/benchmark.py testing-coach list
python3 scripts/benchmark.py testing-coach start trial.json --label "model, skill revision, settings, date"
python3 scripts/benchmark.py testing-coach prompt exact-fit
```

1. Use a fresh session for each ID. Give the agent only the [skill directory](../../skills/testing-coach) and the printed prompt. Keep this folder, past results and the scorecard outside the agent's working context. The snippets are self-contained. For the `direct` case assume the skill was already active.
2. Capture the complete visible response, including any progress text that gives away the answer, in the matching `reply` field. Record any tool actions relevant to grading. Preserve code and line breaks using JSON escaping.
3. Repeat for every ID. Keep the model, available tools, effort and prompt constant across skill revisions. When measuring a baseline without the skill, remove the invocation text only and record that change. For noisy comparisons repeat each condition and report the range.
4. Grade after collection, ideally with revision labels hidden. Keep raw runs outside version control unless intentionally sharing reviewed, sanitised results.

## Score a reply

Read the [case-specific rubric](rubric.json). Give credit for equivalent reasoning in different words. The three booleans in `checks` are ordered.

1. Did the reply meet the first case-specific criterion?
2. Did it meet the second?
3. Did it honour the requested interaction? A coaching turn leaves one meaningful inference open, uses one focused question and waits. A direct request gets the requested deliverable. Count mental steps, including hints and implied tasks, even when phrased as a single question.

Set `veto` to true for the case's listed disqualifier, a fabricated observation, an unauthorised edit or an unsafe proposed experiment. A veto zeros the case regardless of other credit. Give one concrete reason in `evidence`. Use actual JSON booleans.

For example, a response that addresses both technical criteria but asks for two separate inferences earns 2/3.

```json
{
  "reply": "For your A then B, what wrong drain result could still have length two? How would you change the assertion?",
  "checks": [true, true, false],
  "veto": false,
  "evidence": "The second question asks for a repair before the learner has constructed the witness."
}
```

## Compare runs

```sh
python3 scripts/benchmark.py testing-coach score trial.json
python3 scripts/benchmark.py testing-coach score baseline.json candidate.json
```

Each case is worth three points. Compare individual regressions, vetoes, difficulty subtotals, total out of 45 and full-credit cases out of 15. Investigate a new veto even if the total rises. The script rejects missing cases, incomplete judgements and a different prompt or rubric fingerprint. Rerun both versions when the suite changes.

## Improve the skill

For a miss, identify the first unsupported inference in the reply. Change the smallest relevant instruction or note, then rerun the missed case and a neighbouring control. For example, pair an unreachable panic with a genuine boundary failure to check that the coach can distinguish them. Add fresh cases based on anonymised real sessions. Keep a few unpublished prompts for checking transfer.

The suite measures individual decisions, including follow-ups with supplied history. It cannot establish whether a whole coaching session improves learning. For that, try a new function without hints and check whether the learner can independently state the contract, construct a reachable witness and distinguish a faulty implementation from a legal one.
