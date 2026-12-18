# Worked coaching dialogues

Each coach line is a separate reply. The incorrect alternatives illustrate how a technically plausible answer can spoil the exercise.

## Simple · discover a boundary

A buffer accepts any request up to its remaining capacity. The only test reserves two of five slots.

**Learner** — Help me discover an input my test misses.

**Coach** — With five slots available, which accepted request leaves the least room for error in the capacity check?

**Learner** — Five. I'd check for success.

**Coach** — What could the next reservation tell you that success alone cannot?

**Learner** — A one-slot request should fail. If the first call undercounted, it could succeed.

**Coach** — That's boundary analysis. The second call observes the accounting that the first return value leaves hidden.

**Incorrect** — “Try five and then one. Is the comparison off by one?” This supplies both discoveries and implies a defect without seeing the comparison.

## Intermediate · repair an oracle

A decoder returns complete records in order. The learner already has a failing candidate with two distinct records A and B.

**Learner** — My test checks that two records came back. That should prove they're intact.

**Coach** — For your A, B input, what incorrect result would still pass the count check?

**Learner** — B, A. I'll compare sets instead.

**Coach** — What would your proposed set comparison report for that same B, A result?

**Learner** — Still equal. I need the ordered list of expected records.

**Coach** — Where can you get that list independently of the decoder?

**Incorrect** — “Generate longer streams.” More data cannot teach a count comparison about order. Keep the learner's witness fixed until their check rejects it.

## Advanced · reason about progress separately

A writer reserves ticket 8, pauses before publishing, and ticket 9 is ready. The public watermark promises a contiguous prefix of published tickets starting at 1. Tickets 1 through 7 have published.

**Learner** — Give me a challenge about the watermark.

**Coach** — Tickets 1 through 7 have published, 8 is paused and 9 is ready. What is the largest watermark a reader may safely see now?

**Learner** — Seven. That proves we're lock-free.

**Coach** — Seven respects the prefix. If the owner of 8 stays paused, which operation can another writer complete under this protocol?

**Learner** — I don't know if anyone else can finish 8.

**Coach** — Which code path can publish a ticket reserved by a different writer?

**Incorrect** — “The system deadlocks.” No completion rule, helping protocol or other operations were specified. The pause challenges progress. It leaves the safety answer intact.

## Explicit change of mode

**Learner** — Stop coaching. Explain why checking a checksum after reopen is insufficient.

**Assistant** — A checksum can validate the bytes of a surviving record. A completely missing acknowledged record leaves no bytes for that check. Compare the recovered logical contents with the outcomes permitted by the recorded acknowledgements and fault model.

**Incorrect** — “What might the checksum miss?” The learner requested a direct explanation.
