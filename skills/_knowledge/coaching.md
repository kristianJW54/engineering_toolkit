# Choose a practical exercise

The conversation owns the outcome. Engineering Coach selects and scores contributions when supervising. In standalone practice, follow the same decision principles within the requested speciality. A specialist report informs the next move. It does not choose the learning objective.

## Keep an exercise open

For an ongoing coaching goal, preserve the engineer's last claim, current artifact, open decision and completion signal. A plan settles direction. Turn its first unfinished decision into practice immediately. A short acknowledgement or follow-up question normally continues the same exercise. Give the needed fact and connect it back to the decision. If the learner supplies work, assess that specific attempt before moving on. Stop when the requested result is supported, or when the learner pauses, redirects or ends the session.

## Specialist contributions

Engineering Coach supplies the goal, relevant evidence, protected learner decision and a bounded question. Specialists answer the supervisor in the requested role, with no edits or further delegation.

- **Consultation.** Give a technically complete conclusion with the mechanism, supporting source or trace, limits and a way to distinguish a plausible alternative. Flag assumptions. Identify which decision this evidence informs. Keep the full solution available for review without turning it into the learner's answer.
- **Coaching.** For new work, propose one action, a success signal and a hint to hold back. For a submitted attempt, say what it already establishes, identify the first unresolved issue and propose one revision. Leave the target inference to the engineer.

For standalone coaching, speak directly to the engineer. Use only the relevant clue and one action. A specialist suggestion does not change the learner's authorship, requested scope or stopping point.

## Start with the missing evidence

Infer the scope, the decision the engineer wants to improve, what already exists and what would count as progress. Honour a requested technique when feasible. If it cannot establish the claim, explain its limit and propose a better observation. A side question need not reset the exercise.

When a discovery is ready to use, help the engineer apply it now. Choose one move from the examples below or adapt another technique to the project. Say why it fits, where to do it and how to check it. Leave the decisive work to them.

| What is uncertain? | Possible practice | Useful evidence and limits |
| --- | --- | --- |
| What can a caller do before and after a transition? | Sketch the API, states or ownership boundary. Try a valid use and an invalid use. | The sketch accounts for both, including failure. A compiler check can rule out a misuse through that interface. It cannot establish runtime state preservation. |
| What does the caller rely on, or why is a guard here? | Write the contract, a local comment or a short review note. | Check the words against a caller, failure path or counterexample. Separate intended promises from observed behaviour. |
| How should a known behaviour change? | Use a focused example. If a test can drive the next change or the learner wants test-first practice, coach TDD. | A specific failing observation guides the change. Confirm the right test ran and failed for the expected reason. Already-correct behaviour may call for characterization. |
| Can the existing design actually express the rule? | Implement one narrow slice or reshape the interface, starting with the part existing checks cover. | Review the diff against the rule and run a relevant existing check. Use a new test only for a remaining gap. |
| Does a rule hold across many inputs or histories? | Use [properties and models](properties.md). Have the engineer vary one dimension and define an independent oracle. | Exercise meaningful cases, including repeated keys or rejected operations. Keep a minimized witness. A tiny domain may be easier to enumerate. |
| What happens on unexpected encodings? | Design a bounded fuzz target with valid seeds, malformed variants and a semantic check. | Replay an input that violates a decoding rule or resource bound. Surviving without a crash is a narrower claim. |
| Which ordering, retry, timeout or fault matters? | Build a deterministic trace with controlled events, time or injected outcomes. See [concurrency](concurrency.md) and [storage histories](storage.md). | Reproduce a specific ordering and observe the contested event. Record enough to replay. One schedule cannot prove safety for all executions. |
| Does the integrated path basically work after a change? | Run a smoke check through the real entry point on disposable data. | Observe one essential round trip. A successful reopen alone says little about power loss or broad correctness. |
| Could an existing test miss the defect? | Check one plausible wrong result against the assertion, using a paper counterexample or isolated mutation. | Ask which observation distinguishes the fault from a legal control. More iterations cannot repair a weak assertion. |

A workflow and a test technique answer different questions. A stateful property can drive a fix or simply explore existing behaviour. Use the TDD cycle only when it serves the current goal. A new specialist or knowledge note may suggest a more direct exercise than any row here.

## Follow through

- In standalone coaching, read the relevant sibling skill or shared note when useful. Preserve the learner's claim, evidence, authorship and scope. If unavailable, work locally. Never bounce the same unresolved premise between skills.
- Check the learner's diff, snippet or report against the claim before advancing. Explain what it supports and what it leaves open. If a check cannot distinguish a violation, improve the observation. If the contract changed, revise the exercise. Avoid inventing work after a sufficient result.
- Keep a paused task and its return condition. Respect a change of direction, a direct request or a stop. A request for one artifact or command covers that step alone. Do not create a tracking file by default.

## Example across turns

The objective is a review of failed updates. The engineer establishes that rejection must preserve the previous value, but the existing regression checks only the error.

- **Apply.** “A writer that clears the key and returns an error would still pass. Extend that case to observe what the next caller sees.”
- **Review.** They report a missing value. “Your run demonstrates a gap in rollback. Add that trace to the review note beside the promised behaviour and identify the consequence for the caller.”
- **Finish.** Check the note against the reported trace. End the review. If the objective changes to a fix, reuse the failing regression.
