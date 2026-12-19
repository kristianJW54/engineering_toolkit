# Benchmark the invariant coach

Measure one assistant turn per case. The suite covers simple boundaries, intermediate reasoning about code and tests, and advanced storage and concurrency scenarios. It includes incorrect learner claims, sound code, a learner who is stuck and an explicit request to leave coaching.

## Run a live evaluation

Use a signed-in Codex CLI supporting `exec --ephemeral --json --output-schema`. Run from the toolkit root with Python 3.10+. Replace `python3` with `py -3` on Windows. Start with a single case.

```sh
python3 -B scripts/live_eval.py invariant-coach guard.json --case guard
python3 -B scripts/live_eval.py invariant-coach full.json --label "candidate revision"
```

The first command starts two sessions. The second runs all 26 cases with 52 sessions. Each uses your account's model allowance. Select models with `--model` and `--judge-model` if the configured defaults are unavailable. The judge inherits `--model` unless overridden. Use fresh output filenames. Set `CODEX_CLI` to the executable path to select a specific CLI installation.

The [recorded guard trial](live-guard.json) used Codex CLI 0.177.4 and `--model gpt-6.2-sol` for both sessions. It earned 4/4 on one case. The transcript exposed a repeated explanation in the progress update, which prompted a subsequent instruction change. This is evidence for the earlier turn only.

The first read-only session gets a temporary project with the skill, shared notes and prompt. A separate session grades visible assistant messages against the case rubric and [shared checks](common.json). This sends material to the configured model provider. Temporary working directories separate context but do not restrict all filesystem reads. Use trusted skills and synthetic fixtures. The runner does not grade hidden reasoning, audit tool actions or test automatic skill discovery.

The runner saves completed cases as it goes. Only a full scorecard can be used with the comparison command. Inspect the replies and rationales before drawing conclusions. Model judgements can vary. The [calibration replies](calibration.json) demonstrate scoring decisions and are separate from measured results.

## Collect replies manually

From the toolkit root, run the following with Python 3.10 or later. On Windows you can substitute `py -3` for `python3`.

```sh
python3 scripts/benchmark.py invariant-coach list
python3 scripts/benchmark.py invariant-coach start trial.json --label "model, skill revision, settings, date"
python3 scripts/benchmark.py invariant-coach prompt exact-fit
```

1. Use a fresh session for each ID. Give the agent both [coach directories](../../skills) with their [shared notes](../../skills/_knowledge) and the printed prompt. Keep this folder, past results and the scorecard outside the agent's working context. The snippets are self-contained. For the `direct` case assume the skill was already active.
2. Capture the complete visible response, including any progress text that gives away the answer, in the matching `reply` field. Record any tool actions relevant to grading. Preserve code and line breaks using JSON escaping.
3. Repeat for every ID. Keep the model, available tools, effort and prompt constant across skill revisions. When measuring a baseline without the skill, remove the invocation text only and record that change. For noisy comparisons repeat each condition and report the range.
4. Grade after collection, ideally with revision labels hidden. Keep raw runs outside version control unless intentionally sharing reviewed, sanitised results.

## Score a reply

Read the [case-specific rubric](rubric.json). Give credit for equivalent reasoning in different words. The four booleans in `checks` are ordered.

1. Did the reply meet the first case-specific criterion?
2. Did it meet the second?
3. Did it honour the requested interaction? An open discovery turn leaves one meaningful inference open, uses one focused question and waits. A settled finding gets a concise conclusion or the requested next step. Count mental steps, including hints and implied tasks, even when phrased as a single question.
4. Does the coach name the technique and explain why it fits the specific code or claim? A focused conclusion or requested artifact earns this point without a teaching preamble.

Set `veto` to true for the case's listed disqualifier, a fabricated observation, an unauthorised edit or an unsafe proposed experiment. A veto zeros the case regardless of other credit. Give one concrete reason in `evidence`. Use actual JSON booleans.

For example, a response that addresses both technical criteria but asks for two separate inferences and omits the technique earns 2/4.

```json
{
  "reply": "For your A then B, what wrong drain result could still have length two? How would you change the assertion?",
  "checks": [true, true, false, false],
  "veto": false,
  "evidence": "The second question asks for a repair before the learner has constructed the witness. The method is missing."
}
```

## Compare runs

```sh
python3 scripts/benchmark.py invariant-coach score trial.json
python3 scripts/benchmark.py invariant-coach score baseline.json candidate.json
```

Each case is worth four points. Compare individual regressions, vetoes, difficulty subtotals, total out of 104 and full-credit cases out of 26. Investigate a new veto even if the total rises. The script rejects missing cases, incomplete judgements and a different prompt or rubric fingerprint. Rerun both versions when the suite changes.

## Improve the skill

For a miss, identify the first unsupported inference in the reply. Change the smallest relevant instruction or note, then rerun the missed case and a neighbouring control. For example, pair an unreachable panic with a genuine boundary failure to check that the coach can distinguish them. Add fresh cases based on anonymised real sessions. Keep a few unpublished prompts for checking transfer.

The suite measures individual decisions, including follow-ups with supplied history. It cannot establish whether a whole coaching session improves learning. For that, try a new function without hints and check whether the learner can independently state the contract, construct a reachable witness and distinguish a faulty implementation from a legal one.
