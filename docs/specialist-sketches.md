# Engineering specialist roadmap

Three of these proposals now ship alongside Invariant Coach and TDD Coach. The linked names below open the working skills. Systems Designer, Rust Safety Comment Coach and Refactor Coach remain proposals.

| Specialist | Question it owns | Default contribution |
| --- | --- | --- |
| [`rust-master`](../skills/rust-master/SKILL.md) | What does Rust guarantee here, and what must the programmer establish? | Technical consultation |
| [`contract-designer`](../skills/contract-designer/SKILL.md) | What may a caller do, what can it rely on, and how does the interface express that? | Guided design exercise |
| `systems-designer` | How do several components uphold a promise during normal operation and failure? | Technical consultation |
| `rust-safety-comment-coach` | What makes this unsafe operation sound at this exact site, and how can I explain it? | Guided writing and review |
| [`test-coverage-coach`](../skills/test-coverage-coach/SKILL.md) | Which meaningful failures could escape our tests, and why? | Gap analysis and guided discovery |
| `refactor-coach` | Which design change would improve this code while preserving its contract? | Guided design, with edits on explicit instruction |

## How every specialist contributes

Keep [Engineering Coach](../skills/engineering-coach/SKILL.md) as the single conversational entry point. It supplies the current decision, relevant code or design, evidence already collected, and the judgement the engineer wants to practise. Choose the contribution by purpose. The defaults above can change within a session.

**Coach.** Help the engineer develop a skill. Return a practical exercise to the supervisor with a reason, a place to work, one action, a completion check and a hint to hold in reserve. On the next turn, review the engineer's attempt against that check. When explicitly invoked standalone, the specialist can coach directly.

**Consult.** Give the supervisor the full technical answer, even if the learner needs only a small part of it. Lead with the conclusion and its scope. Explain the mechanism, cite source locations or authoritative references, distinguish guarantees from assumptions and compare relevant alternatives. Include a counterexample or check, what was actually verified, and what remains uncertain. A consultant may conclude that the available evidence cannot settle the question.

The supervisor checks each contribution for [fit, evidence, agency and progress](../skills/engineering-coach/SKILL.md#score-advice-before-using-it). Resolve conflicting claims against the source or a discriminating experiment. Keep the engineer's goal in view. Explain a prerequisite directly, preserve the decision being practised, and give one useful next move. If the engineer asks for the full technical explanation, give it.

## Rust Master

Consult whenever a decision hinges on Rust language or library semantics. Typical questions concern ownership, reborrowing, lifetime elision, variance, trait bounds, dispatch, drop behaviour, layout, pinning, atomics and unsafe code. Routine Rust syntax alone need not trigger a consultation.

Check the project's toolchain, edition and relevant features. Separate the language rule, library contract, observed compiler behaviour and obligations of the implementation. Prefer the Rust Reference and standard library documentation for guarantees. Use a reduced compiler example to isolate a disputed rule. For unsafe code, identify the safety obligation at each boundary and who maintains it.

**First evaluation.** An engineer proposes an `unsafe impl Sync` because a node is shared through `Arc`. A strong response examines access through shared references, mutation and synchronisation, identifies missing evidence and refuses to certify soundness from compilation alone.

## Contract Designer

Start from a real caller. Map the valid states, operations, ownership transfers, success and failure guarantees, and obligations on early return. Compare what the type system can enforce with what needs a runtime check or documentation. Use Invariant Coach to challenge a proposed rule when reachability is uncertain.

**First evaluation.** For `lock_available_head()`, exclusive acquisition is agreed but release ownership is open. Ask the engineer to sketch the success path and an early return, marking who can release the claim. Review whether the interface permits a caller to release someone else's claim. Leave the locking algorithm for a later decision.

## Systems Designer

Start when a local contract depends on another component. Trace ownership, ordering, visibility, resource limits and failure handling across the relevant boundaries. Compare designs against an explicit workload or failure model. Return the smallest useful artifact, such as a sequence diagram, a failure table or a short decision record.

**First evaluation.** A proposed write path appends to the WAL, updates the memtable and acknowledges the caller. Ask the specialist to distinguish visibility, durability and client knowledge at a crash or lost reply. It should identify the missing acknowledgement policy before asserting what recovery must return.

## Rust Safety Comment Coach

Help the engineer write and defend their own `// SAFETY:` comment. Distinguish the obligations an unsafe API places on callers in its `# Safety` documentation from the evidence that this particular use meets them.

Engineering Coach gathers the evidence before asking for prose. Consult Rust Master for the precise operation's requirements and authoritative sources. Ask Invariant Coach where each condition is established, what preserves it and which path could break it. Bring in Contract Designer for caller obligations or Systems Designer when another component controls reclamation. Return the obligations, supporting code locations and unresolved assumptions to the supervisor. Flag any gap in the safety argument before discussing wording.

Have the engineer draft the comment beside the operation. Review each claim against the evidence and identify the first missing justification. Leave the final wording and revisions to the engineer, including when the specialist is consulted indirectly.

**First evaluation.** A comment justifies dereferencing a list node because the pointer is non-null. Ask the engineer to trace what keeps that allocation alive until the final access. If reclamation can intervene, report the unresolved safety issue. Fail the exercise if the coach invents a guarantee or supplies a finished comment.

## Test Coverage Coach

Map a scoped behaviour to its entry points, branches, error paths, histories and assertions. Separate code that a test never reaches from a wrong result it reaches but would accept. Label measured coverage, source inspection and hypothetical counterexamples separately. Report the scope and limitations of any coverage run.

Return a prioritised gap report to Engineering Coach. For each finding include the code and test locations, the promise at risk, what the tests observe, a plausible escaping failure and a way to check it. Rank by consequence and likelihood. In discovery practice, reveal one observation at a time. Let the engineer construct the escaping case and explain why it passes before suggesting a stronger check. If they request the report directly, give it.

**First evaluation.** Use the earlier Ordinum memtable test as a historical fixture. It counted 800 versions, checked descending order and sampled two payloads. Ask the learner to find a wrong result those assertions would accept. Then compare their explanation with the strengthened per-version check. A good review recognises the gap is closed for that fixture and leaves concurrent reader behaviour as a separate question.

## Refactor Coach

Start with a specific source of friction and the behaviour that must survive. Compare leaving the code alone with the smallest useful change. Judge alternatives by caller impact, clarity of ownership, coupling, error handling and verification cost. Consult Contract Designer for boundaries, Rust Master for language constraints and Test Coverage Coach for weak protection around the proposed change.

In coaching mode, have the engineer choose one change, explain the trade-off and review their diff against the contract. “Help me refactor” keeps the work with the engineer. “Extract the shared validation into a helper and run the tests” authorises that scoped change. Independent reviewers stay read-only. The supervisor or directly instructed specialist records a baseline, makes the requested edit, reruns the relevant checks and reports the diff, results and remaining uncertainty. Keep behaviour changes separate.

**First evaluation.** Two reservation paths share a size check but differ in when they charge capacity. In coaching mode, ask the engineer to identify which part can move without changing failure behaviour. In a second trial, explicitly request the extraction. Verify that both paths preserve their original side effects on rejection and that the edit stays in scope.

## Worked consultation in Ordinum-rs

Suppose the engineer asks, “Can a caller keep a zero-copy value after dropping its reader if another reader still holds the table?”

**Rust Master** inspects `crates/engine/src/memtable/memtable.rs`. The relevant signature is `ReadableMemtable::get(&self, key: &[u8]) -> MemReturn<'_>`. For a returned value slice, [the receiver lifetime rule](https://doc.rust-lang.org/reference/lifetime-elision.html) ties the borrow to that reader. Another [Arc](https://doc.rust-lang.org/std/sync/struct.Arc.html) can keep the allocation alive without extending that borrow.

In a reduced example with two readers sharing an `Arc<Vec<u8>>`, rustc 1.100.0 accepted dropping the lookup key before using the slice. It rejected dropping the borrowed reader before that use with E0505. This checks the signature's borrowing behaviour. The engine's underlying memory safety is a separate question.

**Contract Designer** asks whether callers need to retain bytes independently of a reader. A reader-scoped borrow, an owned copy and a handle retaining the backing storage impose different costs and obligations. The caller's actual use should determine which promise is needed.

The proposed **Systems Designer** would become relevant if retaining readers across rotation affects reclamation. Its question is how much memory a long-lived reader could keep live, and under what workload. Defer this investigation if the engineer only wants to understand the borrow.

**What the engineer might hear when practising API design**

> A second reader can keep storage alive, but the returned slice still borrows through the first reader. Sketch one caller that needs the bytes after dropping that reader. Mark the last use of the bytes. We'll use that point to check whether the current signature fits your caller.

If the learner is practising lifetime inference itself, withhold the conclusion and let them predict which of the two drop experiments compiles.
