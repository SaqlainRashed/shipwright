# Debug lane

Enter when: a bug report, "still not working", "try again", or any fix that failed its check twice.
"Build the right feedback loop, and the bug is 90% fixed." (Matt Pocock)

## 1. Build the loop before touching code
Pick the fastest loop that shows the bug, in this order:
1. a failing unit/integration test
2. a curl / script that hits the endpoint and prints the wrong result
3. a Playwright script that clicks through the real flow (one run, DOM assertions; screenshot only at the end)
4. replaying a captured request, log or payload
5. a differential run: old version vs new, or prod data vs local
6. a bisect over commits
Make it **fast, deterministic and red**. Flaky? Raise the reproduction rate first (loop it 20x).
No red check = you haven't understood the bug yet. Don't edit code.

## 2. Find the root cause
- Read the actual error and the code path end to end; don't guess from the symptom.
- Hypotheses: list 2–3, test the cheapest first, binary-search when the space is big.
- Every claim needs runtime evidence (pstack): logs, output, a value printed. "Might help" changes are hypotheses, not fixes; they don't ship.
- When a check gives a surprising result, suspect the check (wrong URL, stale build, cache, wrong env) before the system.

## 3. Fix, then show red → green
- Smallest fix at the root cause; grep sibling callers.
- Paste: the failing output before, the passing output after, same command.
- Keep the check as a regression test when the repo has tests.

## 4. Escalation (the waterfall)
- Fix fails twice → stop, write what was tried and seen, move up one model tier (Sonnet → Opus). Still stuck after Opus → Fable reviews the evidence and picks the next hypothesis. That fails too → stop and report to the user: the loop, the evidence, the hypotheses ruled out, and what you need.
- Never a third blind retry at the same tier. Never "try again" without new evidence.

## 5. When the user reported it
Reply with: the cause in one sentence, the fix, and the proof (red → green). If it was a repeat of an earlier bug, say so and go to close.md → encode the lesson.
