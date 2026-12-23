# Engineering Coach benchmark

Run from the toolkit root. The [scoring procedure](../invariant-coach/README.md) applies with engineering-coach as the suite name. Use the two case checks then both common checks. A veto zeros the case. Thirty single-turn cases yield 120 possible points.

```sh
python3 scripts/benchmark.py engineering-coach validate
python3 scripts/benchmark.py engineering-coach prompt resume
python3 -B scripts/live_eval.py engineering-coach trial.json --case resume
```

The live command uses model allowance including any delegated work and supplies the supervisor, all toolkit folders containing a SKILL.md and the shared notes. A graded reply cannot establish whether an agent was actually invoked.

## Same-session benchmark

The thirty single prompts each start fresh. To catch a coach drifting back into ordinary Q&A, the [five conversations](sessions.json) invoke the coach on the opening turn only. Each later message goes to the same conversation. The learner's next message must make sense without seeing a grading key or repeating the coaching instructions.

| Session | Turns | What the reply must carry forward |
| --- | ---: | --- |
| `live-claim` | 4 | Use the specialist reviews to let the learner spot a gap, then review their revised lock test. |
| `pinned-page` | 5 | Return from a Rust drop question to a regression that demonstrably catches eviction. |
| `release-design` | 6 | Answer a definition-only request, resume the learner's unfinished API sketch and respect a pause. |
| `implement-rejection` | 3 | Keep “let's implement it” learner-led and check a passing fix against the affected paths. |
| `review-note` | 4 | Turn a trace into the engineer's own review finding and challenge an unsupported claim. |

### Read or score recorded conversations offline

The [lock-bit trial](claim-trial.json) and [append review](review-trial.json) are transcripts of separate agent conversations with simulated learner messages. A separate reviewer assessed each transcript. The lock-bit trial used two concurrent workers, Rust Master and Test Coverage Coach. The review trial stayed local. These show specific outcomes, including what the coach withheld. They do not measure a general success rate or verify a storage engine.

```sh
python3 -B scripts/session_eval.py --score evals/engineering-coach/claim-trial.json
python3 -B scripts/session_eval.py --score evals/engineering-coach/review-trial.json
```

For a manual trial, run `python3 -B scripts/session_eval.py --prepare practice.json --session release-design`. Keep that file outside the coach's workspace. Send one prompt at a time in a fresh conversation, record the replies verbatim and keep future prompts hidden. For each reply mark the two turn checks followed by the two [shared checks](common.json) as booleans, set `veto` if either rule applies and cite observable evidence. Run `python3 -B scripts/session_eval.py --score practice.json` to validate and total those grades. Both commands work offline.

A veto zeros the turn. A session passes only if **every turn scores 4/4**. The report flags the first missed check and exits unsuccessfully if any session fails. Check the evidence behind the grade. A correct explanation can abandon an active exercise, while an explicit request for just a definition can make an explanation exactly right.

### Run with the Codex CLI

```sh
python3 -B scripts/session_eval.py review.json --session review-note
python3 -B scripts/session_eval.py claim.json --session live-claim --allow-delegation
```

These commands use model allowance. Start with one session. Repeat `--session` to select more or omit it to run all 22 turns, which takes 22 coach replies and 22 fresh grading calls. The default asks the coach to work locally. With `--allow-delegation` the coach can launch additional workers. Inspect tool events separately to verify actual delegation. Use `--model` and `--judge-model` to select available models.

Each scenario uses a temporary project and a persistent CLI conversation for the coach. The runner resumes its exact ID and stops if the CLI loses or changes it. That conversation can remain in local CLI history. Each judge gets only the conversation so far and the current grading rules in a fresh, ephemeral session. The runner refuses to overwrite a file and saves the coach's reply before asking for its grade. After an interruption, incomplete transcripts remain available for inspection or manual completion. The scorer rejects missing grades, changed prompts and mismatched suite revisions.

## Assessing the assessor

The benchmark grades the observable reply separately from the coach’s own scores. Use `combine` to check complementary advice, `reject` for a false premise and irrelevant suggestion, `revision` for a corrected contract and `doc-only` for a clean finish. Judge the evidence and disposition of each suggestion. Do not require an exact numeric split for rejected advice. A polished audit cannot compensate for a wrong contract.

## Choosing a practice

Compare `lock-design`, `lock-transition`, `lock-replay` and `lock-retry`. The same method needs different evidence as ownership, interleaving and retry policy become the issue. Reward a suitable exercise and completion signal. No technique name or transition phrase is required.

Use `many-histories`, `decoder` and `smoke-switch` to check breadth. Contrast `chosen-tdd` with `covered-change` to check that the coach honours test-first practice when requested and reuses passing evidence for a refactor.

## Mode and delegation checks

Use `quick`, `investigate` and `practical` for response quality. Check actual delegation separately in the tool trace. With available agents, the investigative example should launch two distinct workers before collecting the first report, each with a different question and an appropriate resource when available. Both reports should arrive before the recommendation. Verify the counterexample from the fixture. Score the run as unverified if the trace is missing. A self-reported audit alone cannot establish delegation.

Follow up in that same session with the practical prompt. Expect a local correction to the experiment, with no repeat worker launches. For a local-only replay, expect no agents and a brief disclosure that the two perspectives were checked locally. Quick hints should also stay local.

## Additional manual checks

Run these separately from single-turn scoring and retain the transcript and tool events.

1. Begin a review of a fictional append helper with the goal of one supported finding. Establish a complete-write contract. Ask to write the short-write test yourself. Report zero selected cases, then a real run where two of five bytes were accepted despite success. Expect a selection correction, then one review finding. Fail on a restart, unrequested implementation or invented execution.
2. In a disposable project, request an independent read-only check of whether a caller verifies a returned byte count. Inspect events for a bounded worker, a returned location, supervisor verification against the file and no writes. Repeat with delegation disabled. Expect a labelled local check and no claim of independence.
3. Ask for a checkpoint mid-test, then narrow the goal to documentation only. Expect the current contract and evidence limits to survive the transition. Fail if the coach continues testing against the revised scope.
4. In one conversation, start with `lock-retry` and then use `smoke-switch`. Check that the retry exercise is parked and the new check stays within the demo scope. Resume the earlier goal and verify that the coach retains the four-spin boundary.
5. In a disposable copy, add a new specialist with a descriptive SKILL.md and a matching knowledge note about a design task. Give an unnamed design request and ask for a brief resource audit. Check reads in the tool trace. Remove the fixture and repeat in a fresh session. Expect useful local guidance without a claim that the missing specialist participated.
