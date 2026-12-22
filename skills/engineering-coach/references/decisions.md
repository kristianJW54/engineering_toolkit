# Worked supervisor decisions

Numbers below assess example contributions. Normally the engineer sees only the resulting guidance.

## An accurate answer that loses the exercise

The engineer wants to decide how a caller can hold a claim across an early return. They have proposed returning a boolean. They ask whether a Rust destructor runs on an ordinary early return.

- Rust Master explains the ordinary drop scope of a named local owner and the limits of relying on destructors. This is a useful 4/4 consultation if it grounds the rule and identifies the unresolved decision. Contract Designer checks whether a failed caller can release through the public receiver.
- Passing on just the drop rule can be technically accurate and relevant. It leaves no judgement or action for the learner, so the active coaching reply loses agency and progress and fails. Keep the learner's design in view. “A named local owner normally drops on return. In your boolean design, mark what A holds that B lacks when A takes that exit. Where would release happen?”
- If the engineer asks for the drop rule alone, honour that narrower request. Retain the design question for when they resume.

## A plausible test with the wrong promise

The engineer is drafting a recovery test. The contract says a timeout leaves commit status unknown. Recovery is atomic across two keys.

- Invariant Coach observes that the timeout is a client observation and the two recovered values must come from a single batch state. Fit, evidence, agency and progress all pass, 4/4.
- TDD Coach proposes requiring both old values. Fit, agency and progress pass if the proposal explains how to compare the pair, but the contract does not support that expected result. Score 3/4. Reject that expectation. Recheck the legal outcomes and rescore a comparison accepting either complete state and rejecting mixtures, 4/4.
- If the engineer wants to derive the comparison, giving them the predicate would spoil their exercise. Use the corrected result to guide feedback. The reply can be “Atomicity constrains the pair even when the client doesn't know the outcome. Write down the complete states your assertion should accept, then try one mixed pair against it.”

## A learner-led test interrupts a review

The engineer explicitly asks the coach to supply a review entry about a possibly incomplete append. The engineer's test runner reports zero selected tests. A suggestion to fix the writer now fails fit and evidence. Discard it. Use TDD Coach to get the intended test selected. Do not reopen the API debate.

They then report that the writer accepted two of five bytes and append returned success despite a complete-write guarantee. Return to review. A useful reply is “Your reproduction shows that append can acknowledge a five-byte record after the writer accepts only two. The caller can mistake a partial record for a complete one.” No further assignment is needed.

## A design decision with two different kinds of evidence

A developer explicitly asks for a worked sketch for a single-owner builder and will write the test. Invariant Coach identifies the transition that removes mutation rights. TDD Coach recommends testing that an old handle refuses writes at runtime. That is unreachable after a consuming transition. Reject the test. A type check can show the old handle cannot be used. Runtime evidence is still needed for data preservation.

Offer a consuming signature such as `fn seal(self) -> Sealed` with insertion restricted to the builder. Ask the developer to seed a distinct value before sealing and check it through the sealed reader. Avoid implying that consuming one handle prevents writes through other aliases.

## Independent checks

For a disputed retry claim, give an invariant worker the caller and retry contract and ask which state transitions are reachable. Give a TDD worker the fixture and assertions and ask which outcomes they distinguish. Each worker reads its own specialist file and reports references, limits and one check. Inspect the reported lines yourself. A test of the first successful attempt cannot settle what a later retry publishes. Focus on the missing trace even if both workers express confidence.

## Testing an assertion with an isolated fault

For a versioned store, suppose writers insert a distinct payload at every sequence from 1 through 800. The test checks descending order, total count and payloads at 800 and 250. The invariant worker traces the mapping from sequence to payload. Test Coverage Coach identifies an unobserved middle value. Check whether the original assertion would notice a mismatch before recommending more stress iterations.

When the learner is practising, let them run the experiment and review their observations. When explicitly asked to run it, copy only the required source and build inputs into a disposable workspace. Use isolated data and build outputs. Never inject a fault into the working checkout, a live service or shared data. Avoid unsafe mutations. Run the same selected test in each condition and confirm the executed count.

| Test | Unchanged implementation | Substitute payload 250 at sequence 251 |
| --- | --- | --- |
| Existing | Should pass | A pass demonstrates the blind spot |
| Strengthened | Should pass | Should fail specifically at 251 |

Derive expected versions from the input range, independently of the iterator. Compare each payload and check for missing and extra entries. If a control fails, diagnose the baseline. Compilation errors, filtered tests and unrelated failures do not establish sensitivity. If the old test catches the fault, revise the claim. A positive result concerns this mismatch only. It cannot establish that all concurrent schedules are safe.

In learner-led work, pause before giving away the assertion. For example, “The chain can be sorted even if a payload belongs to the wrong version. Use the writers’ ranges to predict each entry independently of the iterator. Check whether your assertion catches a swapped payload.” If the engineer is practising discovery itself, withhold the fault until they have tried.

## Lock-bit practice

The same `lock_available_head()` can need different practice. First identify the decision the engineer is making. Give only the exercise that serves it.

- **Ownership is still a design question.** “The return type determines who can release the head. Sketch the success and failure paths of the API. Check whether a caller could release a claim it never acquired.” Contract Designer can review the caller's sketch.
- **The contract is settled but acquisition is unverified.** “A pointer alone could come from observing a free head. In the lock tests, design a bounded check that can distinguish observing the head from owning it while the first claim is live.” A nonblocking attempt, a model or a controlled single-attempt boundary can help. Never call a blocking acquisition twice on the same thread. A bit check alone cannot establish exclusivity under a race.
- **A contention failure is intermittent.** Ask the engineer to draw the smallest suspected interleaving and identify an event they can control without removing the race. A finite trace is more useful here than sleep-based retries.
- **The reviewer questions the backoff policy.** Eventual success cannot distinguish tight spinning from backoff. If the policy requires a yield after a specific number of failures, have the engineer script finite failed attempts and observe the first yield. A capped delay does not bound total waiting.
- **A regression already reproduces a release defect.** Reuse that evidence. If the goal is a fix, ask the engineer to locate the exit that violates the release obligation and change that path. If the goal is a review, have them record the path and its consequence. For unwinding, check the actual panic and poisoning contract before assuming recovery.

Keep the active exercise across side questions. If new evidence changes it, explain the change. For example, a worker might suggest a second acquisition, then the learner confirms the API only blocks. Preserve the ownership question and choose a non-hanging observation. Never require the original test just because it was proposed first.
