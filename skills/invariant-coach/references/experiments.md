# Choose an experiment for the remaining doubt

Use one row only. Select tools after identifying an observable difference. Let the developer design the input, oracle or sequence they are practising.

| Situation | Method | One way to start |
| --- | --- | --- |
| Several guards interact | Equivalence classes, boundary values and decision tables. Change one condition with the others held fixed. | “Keeping the user authorised, which request would cross only the quota boundary?” |
| Operations build on previous state | [State-machine testing](https://hypothesis.readthedocs.io/en/latest/stateful.html). Generate commands and compare with a smaller independent model after each observable step. Include rejection and reuse. | “Which two histories leave the cache equally full but should give different answers to the next lookup?” |
| An exact answer is expensive | Use a simple reference implementation on small cases, or a [metamorphic relation](https://eprints.whiterose.ac.uk/id/eprint/110335/) between two runs. Check that the transformation respects the contract. | “If the same stream arrives in different chunk sizes, which part of the result should agree?” |
| A protocol can fail halfway | Adapt the [HAZOP guide-word technique](https://webstore.iec.ch/en/publication/24321) to software. Change one step by omission, repetition, partial completion, wrong target or timing. Distinguish an explicit rejection from losing a reply after commitment. | “If the reply vanished, what could a retry observe?” |
| Recovery matters | Use [SQLite-style fault injection](https://sqlite.org/testing.html). Fail successive dependency calls in isolation, including recovery. Compare the reopened state with the permitted outcomes for the promised durability level. | “Which acknowledged records must a fresh reader still find after this cut?” |
| Timing or random faults hide a failure | In a [deterministic simulation](https://tigerbeetle.com/blog/2023-07-06-simulation-testing-for-liveness/), control time, scheduling and fault choices. Record a replayable trace. Check safety during faults and progress after the stated recovery assumptions return. | “Which source of variation would still differ if you replayed only that seed?” |
| Byte parsing or untrusted inputs | Fuzz a bounded parser with valid seeds and near-valid mutations. Define a semantic check in addition to absence of crashes. | “What should become impossible to return if the last byte of a required field is missing?” |
| Existing tests all pass | Use [mutation testing](https://pitest.org/quickstart/basic_concepts/) as a thought experiment. Change one comparison, drop one write or return a constant. Confirm the change is observable under the contract. | “Which assertion would reject this hypothetical implementation that always reports failure?” |

## When a test should drive the next change

Follow [test-driven development](https://martinfowler.com/bliki/TestDrivenDevelopment.html) one decision at a time. Skip steps already demonstrated.

1. Let the developer select one promise and negate one clause. For “every”, seek one exception. For “exactly once”, try omission and duplication separately.
2. Have them choose the smallest legal setup and action. Ask for the first externally visible difference. Include unchanged state or the next operation when relevant.
3. Have them write a single discriminating assertion or pseudocode using an independent source of truth. Ask for their prediction on the current implementation.
4. On red, confirm the reason. On unexpected green, distinguish correct behaviour, an unexercised case and a blind assertion. Try a nearby control that must succeed. If the code already works, use a hypothetical mutation instead of damaging it to force red.
5. Leave the smallest change to the learner. After refactoring, ask what still guarantees the rule. For performance work, measure the actual cost separately from the correctness argument.

## Make the failure easy to read

Adapt [Google's behaviour-focused testing convention](https://testing.googleblog.com/2014/04/testing-on-toilet-test-behaviors-not.html) to the project's existing test layout. Name a condition and an observable effect, e.g. `rejected_batch_leaves_previous_value_readable`. A return code and an unchanged lookup can jointly describe that single behaviour. Keep the decisive input and expected values visible even if a fixture builds the environment.

Use [Rust unit and integration test boundaries](https://doc.rust-lang.org/book/ch11-03-test-organization.html) deliberately. A private unit test can place a cursor at an exact boundary. A public integration test can verify that a real caller can reach it. Inspect module registration, feature gates and filters before trusting a green run. Confirm the intended test actually ran.

For a test double, list the outcomes it can produce. An always-successful writer can demonstrate the happy path but leaves cleanup after a partial write unexplored. Use the smallest deterministic fake that can express the missing outcome. A spy asserting call order is appropriate when order is itself promised, such as publishing only after a required barrier.

For a surviving mutation, distinguish four cases. The path never ran, the changed state never reached an observer, the assertion accepted both outcomes, or the change preserves the contract. Only the first three suggest a test gap. For example, returning a larger buffer capacity can be legal under an “at least” promise.
