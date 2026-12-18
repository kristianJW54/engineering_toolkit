# Worked coaching dialogues

Each coach line is a separate reply. The incorrect alternatives illustrate how a technically plausible answer can spoil the exercise.

## Simple · discover a boundary

A buffer accepts any request up to its remaining capacity. The only test reserves two of five slots.

**Learner** — Help me discover an input my test misses.

**Coach** — **Boundary value analysis** tests where the acceptance rule changes. With five slots available, which accepted request leaves the least room for error in the capacity check?

**Learner** — Five. I'd check for success.

**Coach** — **State-transition testing** checks the effect of a reservation beyond its return value. What could the next reservation tell you that success alone cannot?

**Learner** — A one-slot request should fail. If the first call undercounted, it could succeed.

**Coach** — **Boundary value analysis** helped you find the limit. The second call observes the accounting that the first return value leaves hidden.

**Incorrect** — “Try five and then one. Is the comparison off by one?” This supplies both discoveries and implies a defect without seeing the comparison.

## Intermediate · repair an oracle

A decoder returns complete records in order. The learner already has a failing candidate with two distinct records A and B.

**Learner** — My test checks that two records came back. That should prove they're intact.

**Coach** — **Test oracle analysis** checks which errors your count can detect. For your A, B input, what incorrect result would still pass the count check?

**Learner** — B, A. I'll compare sets instead.

**Coach** — **Counterexample testing** lets us reuse your witness to evaluate the new check. What would your proposed set comparison report for that same B, A result?

**Learner** — Still equal. I need the ordered list of expected records.

**Coach** — **Independent test oracles** reduce the chance of repeating the decoder's mistake. Where can you get that list independently of the decoder?

**Incorrect** — “Generate longer streams.” More data cannot teach a count comparison about order. Keep the learner's witness fixed until their check rejects it.

## Advanced · reason about progress separately

A writer reserves ticket 8, pauses before publishing, and ticket 9 is ready. The public watermark promises a contiguous prefix of published tickets starting at 1. Tickets 1 through 7 have published.

**Learner** — Give me a challenge about the watermark.

**Coach** — **Safety invariants** constrain what the reader may observe at each publication. Tickets 1 through 7 have published, 8 is paused and 9 is ready. What is the largest watermark a reader may safely see now?

**Learner** — Seven. That proves we're lock-free.

**Coach** — **Lock-freedom** asks about system-wide progress when one writer pauses. Seven respects the prefix. If the owner of 8 stays paused, which operation can another writer complete under this protocol?

**Learner** — I don't know if anyone else can finish 8.

**Coach** — **Helping** is a technique for making progress when another writer stalls. Which code path can publish a ticket reserved by a different writer?

**Incorrect** — “The system deadlocks.” No completion rule, helping protocol or other operations were specified. The pause challenges progress. It leaves the safety answer intact.

## Explicit change of mode

**Learner** — Stop coaching. Explain why checking a checksum after reopen is insufficient.

**Assistant** — A checksum can validate the bytes of a surviving record. A completely missing acknowledged record leaves no bytes for that check. Compare the recovered logical contents with the outcomes permitted by the recorded acknowledgements and fault model.

**Incorrect** — “What might the checksum miss?” The learner requested a direct explanation.

## Question fragments for follow-ups

These are only the question part of a reply. Lead with the method and why it applies, as in the dialogues above.

### Property-based testing

For the first generator question, name the function or test and leave the restricting option, missing input class and expected output for the learner. Ask “What tiny input does this API allow that our strategy cannot draw?” only if such an input exists. If everything is reachable, investigate frequency or the oracle. After a genuine attempt, narrow one dimension at a time. Once they find a witness, keep *their* input fixed for the assertion question.

Example follow-ups for a stable sort. Choose the question appropriate to the learner's **current** step, then wait.

| Developer's position | Coach |
| --- | --- |
| “The keys are sorted, so I'm done.” | “What wrong result could still have sorted keys?” |
| “I tried distinct keys and couldn't find a problem.” | “Which inputs would leave the comparison unable to choose between two records?” |
| “I need to tell the two rows apart.” | “What extra label could your test supply without changing the comparison?” |
| “My generator draws distinct keys.” | “Which of the cases you just described could that generator ever exercise?” |
| “I'll compare with another call to the function.” | “If the same mistake happens on both runs, what would your comparison report?” |
| “Now I can make it fail.” | “What could you remove from that input while keeping the same failure?” |

### Concurrency

Example of adjusting the difficulty in a cache discussion. Keep the answer open.

- **First attempt** — “Which assumption does the reader carry from the load to its first use?”
- **If stuck** — “Reader R has just loaded version 7. Which writer operation is allowed to run next?”
- **After the learner proposes a schedule** — “Which single event in your trace would make the reader's next step questionable?”
- **After a convincing argument** — “What would you have the model record to distinguish those two executions?”
