# Property-based testing

Use [QuickCheck](https://research.chalmers.se/en/publication/?id=237427) reasoning before choosing syntax. Prefer the project's existing framework, such as [proptest](https://proptest-rs.github.io/proptest/intro.html) in Rust or [Hypothesis](https://hypothesis.readthedocs.io/en/latest/quickstart.html) in Python. Tiny finite domains can be enumerated directly.

Separate **what gets exercised** from **what a failure would look like**. For a green property, try both checks privately. Check reachability and detection separately.

1. **Quantify.** Complete “For every allowed ___, after ___, I expect ___.” Name relevant preconditions. Ask what a violation would look like on one hand-worked input.
2. **Challenge the generator.** Find an allowed witness that is impossible or unlikely to generate. Construct dependent values directly. Use tiny key pools, repetitions, empty inputs, boundary sizes and sequences with history. Check that the condition of an implication actually occurs. Keep specified invalid inputs in their own class.
3. **Challenge the oracle.** Hold the input fixed. Construct a wrong output that passes. Check an independent model, hand-derived result or second property. Round trips can hide matching encoder and decoder mistakes. Idempotence alone permits a constant result.
4. **Reduce and replay.** Shrink one failing input or trace while preserving its preconditions and the same defect. Record the reduced case and any seed or schedule needed. Keep the concrete regression alongside the broader property.
5. **Check sensitivity.** Predict which plausible faulty variant the test rejects and which nearby valid implementation it accepts. If nothing distinguishes them, work on the assertion before increasing the run count.

## Turn a claim into a generator and a check

Suppose a map promises that a successful replacement is visible to the next point read. Generating two unrelated 64-bit keys almost never exercises replacement. Draw one key twice and construct two distinct values. Repeated equal values are a useful separate control. Model only successful changes, following the contract for partial failures.

| Tool or technique | How to use it | What could still pass |
| --- | --- | --- |
| Tiny exhaustive table | Enumerate two keys, two values, puts, deletes and gets to a stated depth. Record which transitions occur. | A defect requiring a longer history. |
| [Proptest strategies](https://proptest-rs.github.io/proptest/intro.html) | Compose tuples and vectors. Derive dependent fields from a shared draw. Prefer construction over rejecting nearly all candidates. | A generator and oracle that both normalise a byte key incorrectly. |
| [Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) | Keep a simple map beside the system. Reuse keys from earlier commands, including deleted keys. Check reads and observable state after steps. | A per-key check that misses a scan returning keys out of order. |
| [Metamorphic testing](https://eprints.whiterose.ac.uk/id/eprint/110335/) | Replay the same logical records split across different chunk boundaries. Compare final decoded records if chunking is unobservable. | A decoder that always returns an empty result. Anchor one case by hand. |

When shrinking a command sequence, first remove unrelated commands, then simplify keys and values. A stale read after two writes must stay a stale read after reduction. Reject a smaller trace that instead trips a setup error. Preserve a literal regression plus tool version, seed, configuration and schedule where applicable. [Proptest's failure persistence](https://docs.rs/proptest/latest/proptest/test_runner/trait.FailurePersistence.html) can replay seeds, but changing the strategy can change what they produce.
