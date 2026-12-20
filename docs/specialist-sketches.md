# Proposed engineering specialists

Start with **Rust Master** and **Contract Designer**. Add **Systems Designer** when the question spans multiple components. These are proposals for the toolkit. None is installed.

| Specialist | Question it owns | Default contribution |
| --- | --- | --- |
| `rust-master` | What does Rust guarantee here, and what must the programmer establish? | Technical consultation |
| `contract-designer` | What may a caller do, what can it rely on, and how does the interface express that? | Guided design exercise |
| `systems-designer` | How do several components uphold a promise during normal operation and failure? | Technical consultation |

## How every specialist contributes

Keep [Engineering Coach](../skills/engineering-coach/SKILL.md) as the single conversational entry point. It supplies the current decision, relevant code or design, evidence already collected, and the judgement the engineer wants to practise. Choose the contribution by purpose. The defaults above can change within a session.

**Coach.** Help the engineer develop a skill. Return a practical exercise to the supervisor with a reason, a place to work, one action, a completion check and a hint to hold in reserve. On the next turn, review the engineer's attempt against that check. When explicitly invoked standalone, the specialist can coach directly.

**Consult.** Give the supervisor the full technical answer, even if the learner needs only a small part of it. Lead with the conclusion and its scope. Explain the mechanism, cite source locations or authoritative references, distinguish guarantees from assumptions and compare relevant alternatives. Include a counterexample or check, what was actually verified, and what remains uncertain. A consultant may conclude that the available evidence cannot settle the question.

The supervisor checks each contribution for [fit, evidence, learning and progress](../skills/engineering-coach/SKILL.md#score-advice-before-using-it). Resolve conflicting claims against the source or a discriminating experiment. Keep the engineer's goal in view. Explain a prerequisite directly, preserve the decision being practised, and give one useful next move. If the engineer asks for the full technical explanation, give it.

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

## Worked consultation in Ordinum-rs

Suppose the engineer asks, “Can a caller keep a zero-copy value after dropping its reader if another reader still holds the table?”

**Rust Master** inspects `crates/engine/src/memtable/memtable.rs`. The relevant signature is `ReadableMemtable::get(&self, key: &[u8]) -> MemReturn<'_>`. For a returned value slice, [the receiver lifetime rule](https://doc.rust-lang.org/reference/lifetime-elision.html) ties the borrow to that reader. Another [Arc](https://doc.rust-lang.org/std/sync/struct.Arc.html) can keep the allocation alive without extending that borrow.

In a reduced example with two readers sharing an `Arc<Vec<u8>>`, rustc 1.100.0 accepted dropping the lookup key before using the slice. It rejected dropping the borrowed reader before that use with E0505. This checks the signature's borrowing behaviour. The engine's underlying memory safety is a separate question.

**Contract Designer** asks whether callers need to retain bytes independently of a reader. A reader-scoped borrow, an owned copy and a handle retaining the backing storage impose different costs and obligations. The caller's actual use should determine which promise is needed.

**Systems Designer** becomes relevant if retaining readers across rotation affects reclamation. Its question is how much memory a long-lived reader could keep live, and under what workload. Defer this investigation if the engineer only wants to understand the borrow.

**What the engineer might hear when practising API design**

> A second reader can keep storage alive, but the returned slice still borrows through the first reader. Sketch one caller that needs the bytes after dropping that reader. Mark the last use of the bytes. We'll use that point to check whether the current signature fits your caller.

If the learner is practising lifetime inference itself, withhold the conclusion and let them predict which of the two drop experiments compiles.
