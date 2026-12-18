# Storage histories and fault models

Use a small history that two plausible implementations would answer differently. The contracts below are examples. Read the target's API, caller, configuration and tests before adopting one. If “commit” is ambiguous, ask what a successful caller may rely on after a specific failure.

## Separate the observers

| Claim | Observe through | Plausible false confidence |
| --- | --- | --- |
| Visible to new readers | A fresh read after the response, with the required read options | Reading through the writer's private batch |
| Stable for an existing snapshot | The same snapshot before and after publication or compaction | Reacquiring a newer snapshot |
| Durable under a named failure | Recovery from the model's surviving bytes with volatile state discarded | A graceful close that flushes pending data |
| Atomic batch | Both keys in one consistent view | Separate reads straddling publication |
| Reusable after rejection | The next operation, pool state or available permit | Checking only the error variant |

## Construct a crash test

1. Write down the fault model. Process exit may leave the OS cache intact. Power loss may erase unsynchronised writes. A failed call, torn record and lost response have different observables. Include only failures supported by the chosen model.
2. Draw actual events in order. Mark where bytes are accepted, a barrier completes, visibility changes and success is reported. Some engines deliberately expose writes before durable acknowledgement. For Rust, [Write::write](https://doc.rust-lang.org/std/io/trait.Write.html) can return a short success. Completing a write, flushing a buffer and [synchronising a file](https://doc.rust-lang.org/std/fs/struct.File.html#method.sync_all) are distinct. Check metadata and filesystem assumptions separately.
3. Use a fake device or disposable model. Choose one cut, discard volatile state, perform recovery and query through a fresh reader. Keep the original image for replay. Never fault a live store. Following [SQLite's anomaly tests](https://www.sqlite.org/testing.html), advance the failing call one at a time. Compare one-shot with persistent errors, then failures during recovery.
4. Define a **set** of permitted results from the promise before predicting a particular implementation. Check what must survive, what may survive and what must never appear. A timeout alone says little about the commit decision.

### Worked oracle

Assume serial, atomic batches, no later writes, durable success, and a device that can persist pending writes early. Initially both keys are 0. A single batch sets both to 1. Recovery must produce a usable database under the model.

| Cut | Permitted pair after recovery | Reason |
| --- | --- | --- |
| Before submission | (0,0) | Nothing submitted |
| After submission with outcome unknown | (0,0) or (1,1) | No additional commit evidence |
| After the complete batch and its commit decision are known durable, before reply | (1,1) | Losing the reply cannot undo that decision |
| After durable success | (1,1) | The caller can rely on the acknowledgement |

A mixed pair violates atomicity throughout. A later overwrite would require an oracle over the resulting history. Requiring every acknowledged value to remain individually readable would then be too strong. For retry semantics use a non-idempotent operation with a stable request identity if the API promises deduplication. Repeating the same put may conceal a duplicate effect.

## Compaction and snapshots

For a versioned map, build a slow reference from the original logical history. For each key and read sequence choose the latest eligible version under the project's comparator and visibility rule. A winning deletion yields absence. Compare point reads and ordered scans before and after the rewrite, including retained snapshots, range endpoints and keys whose older versions live outside the inputs.

[LevelDB's compaction description](https://github.com/google/leveldb/blob/main/doc/impl.md) and [implementation](https://github.com/google/leveldb/blob/main/db/db_impl.cc) motivate two independent checks. Could a reader still need a historical version? Could removing a deletion expose an older value elsewhere? A smaller output file and a sorted merge can satisfy both physical goals while changing a read. Check which files a pinned reader actually uses before claiming it observes the rewrite.

## Bound the experiment

Adapt [Mohan et al.'s bounded crash testing](https://www.usenix.org/conference/osdi18/presentation/mohan) by enumerating short histories over two keys and selected cut points. State the bound and omitted faults. Filesystem results do not establish engine correctness. For larger runs, record the operations, fault positions, schedule, seed and build. [TigerBeetle's simulation approach](https://tigerbeetle.com/blog/2023-07-06-simulation-testing-for-liveness/) separates safety during disruption from progress once stated recovery conditions return. A run that completes no operations can pass every assertion about successful replies.
