# When the code is concurrent or unsafe

Start with a legal history and one observation. Keep these questions separate. Avoid a tour of every concurrency hazard.

- **Abstract behaviour.** For a [linearizable](https://www.cs.cmu.edu/~wing/publications/HerlihyWing90.pdf) API, establish the sequential rule. Try to order overlapping operations so every result fits, preserving real-time order for non-overlapping calls. Then examine where the effect could occur, including failure and helping. Avoid assuming the first CAS is the linearisation point.
- **Lifetime and identity.** For [hazard pointers](https://research.ibm.com/publications/hazard-pointers-safe-memory-reclamation-for-lock-free-objects), track one allocation through candidate load, protection, validation, use, release, retirement and reclamation. These events may interleave. Pause at one boundary and let the learner choose a legal action by another thread. Keep reachability, protection and existence distinct. Consider address reuse separately. Model allocation IDs and a live set instead of dereferencing a freed pointer.
- **Visibility.** Ask which write a load could observe, then which access must be ordered and why. Check [Rust atomic semantics](https://doc.rust-lang.org/std/sync/atomic/enum.Ordering.html), including both CAS outcomes and the possibility of spurious weak-CAS failure. A forced order of thread steps cannot prove memory ordering. Avoid recommending stronger orderings as a substitute for an argument.
- **Progress.** Lock-freedom concerns system-wide completion when operations keep taking steps. Wait-freedom concerns completion of each operation in finitely many of its own steps. Ask what a paused participant can prevent. Verify what a failed attempt actually proves. Account for allocation, locks, helping and stated scheduler assumptions. Investigate timeouts as symptoms. Justify progress separately.
- **Evidence.** Use the smallest model that preserves the contested event. [Loom](https://github.com/tokio-rs/loom#unsupported-features) explores instrumented executions under a limited memory model. Check its version and coverage, including known weak-memory limitations. [Miri](https://github.com/rust-lang/miri) can expose undefined behaviour on exercised paths. A passing bounded search or stress test leaves obligations open. Do not silently add synchronisation that removes the behaviour under test.

Example of adjusting the difficulty in a cache discussion. Keep the answer open.

- **First attempt** — “Which assumption does the reader carry from the load to its first use?”
- **If stuck** — “Reader R has just loaded version 7. Which writer operation is allowed to run next?”
- **After the learner proposes a schedule** — “Which single event in your trace would make the reader's next step questionable?”
- **After a convincing argument** — “What would you have the model record to distinguish those two executions?”
