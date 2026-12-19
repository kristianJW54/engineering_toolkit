# Choosing a test that can catch the defect

Start with the question the test must answer. Choose the smallest boundary where the wrong result becomes visible.

| Risk | First experiment | What escapes |
| --- | --- | --- |
| A length check rejects a legal frame | Unit test the exact boundary and its nearest illegal neighbour | Encoding overhead if the caller computes the length |
| The caller passes payload length instead of encoded length | Exercise the encoder and admission check together with a known byte budget | Physical write failures |
| A retry publishes twice | Script a transient failure and observe the committed effects by operation ID | Real transport and persistence semantics |
| A value vanishes on reopening | Write to an isolated temporary store and reopen through the public API | Process death or power loss during a write |
| Results depend on operation order | Generate operation sequences and compare each observation with a simpler model | Schedules outside the generator |

Assert returned values, visible state or externally promised interactions. Avoid locking in helper calls or private layout. Use real collaborators when cheap. Introduce a fake at the narrow source of uncertainty, such as a clock, transport or write boundary. Verify its assumptions against the real interface. Never inject faults into live data.

## From a feature to a second test

Suppose a reservation succeeds when the entire request fits and rejection leaves capacity unchanged. The API below is illustrative. Start with one accepted request.

```rust
#[test]
fn accepted_request_consumes_space() {
    let mut free = 5;
    assert!(reserve(&mut free, 3));
    assert_eq!(free, 2);
}
```

A stub returning false fails at acceptance. Returning true alone moves the failure to the remaining capacity. An implementation that always sets capacity to two still passes. Try reserving all five next. This changes one input, rules out the constant result and distinguishes strict from inclusive comparison. Then request six from five and check both rejection and unchanged capacity. Keep the cases separate so a failed reservation cannot inherit a previous mutation.

## From a symptom to a regression

A user reports that cancelling a booking twice adds capacity twice. Confirm whether retries should succeed or return an error. Either policy might forbid a second credit. Start with one booking, cancel it, observe capacity, repeat the same cancellation and observe again. Check the first credit too, since a no-op would satisfy equality alone. A second distinct booking checks whether the fix accidentally suppresses all subsequent credits.

## When the signal is noisy

- **Passes alone, fails in suite.** Record order and isolate shared directories, clocks, environment and global state. Reduce to a polluting test followed by the victim. Rerun both orders.
- **Timing dependent.** Replace sleeps with explicit events or a controllable clock. Preserve the legal interleaving. A barrier that prevents the disputed overlap can hide the defect.
- **Many inputs.** Start with a small example. For a property, vary the relevant dimension, include boundaries deliberately, and retain the minimized failing input and seed. Check that filtering or deduplication did not remove the history under test.
- **Blocked runner.** Record the command, selection and first blocker. Separate a prediction from a measured failure. For Rust, use the project's package and target options with `cargo test -- --list`, then pass the full test path and `-- --exact`. Check the executed count for the intended binary.
