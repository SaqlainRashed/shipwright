# 2 · Plan

Goal: a plan where every step carries its own proof, judged by more than one model before code.

## Format (Karpathy's goal-driven execution)
```
Goal: <one sentence>        Done-check: <the command/flow that proves it>
1. <step> → verify: <check>              [model: sonnet]
2. <step> → verify: <check>              [model: opus, reason: auth path]
3. <step> → verify: <check>              [model: haiku]
Risks: <what could break, what's irreversible>
Out of scope: <what we are deliberately not doing>
```
- Turn vague tasks into checks: "fix the bug" → "a test that reproduces it fails, then passes".
- Tag each step with its model tier (see the waterfall in SKILL.md) and a reason when it's Opus or Fable.
- Steps are vertical slices (tracer bullets): each one works end to end and can be shown, not "all the backend, then all the UI".
- Don't put code or exact line numbers in plans; they rot. File names are fine.

## Who writes it
- S: no written plan; one line.
- M: you (the lead) write it. Fable writes it if the design choice is genuinely hard.
- L: **Fable writes it**, from evidence that Sonnet/Haiku agents gathered.

## Plan judges (multi-model, the user wants multiple opinions)
Judges get the plan and the goal, not your reasoning. Each returns findings ranked P0/P1/P2 with a one-line reason.

| Size | Judges (run in parallel) |
|---|---|
| M | Codex low (or Sonnet) + one Opus or Fable (whichever didn't write it) |
| L | Codex low (or Sonnet) + Opus + Fable (Fable gives the final verdict over all findings) |

Judge brief template:
```
Read ~/.claude/skills/shipwright/worker.md first. You are judging a plan, not building.
Goal: <...>  Plan: <path>
Find: missing steps, wrong order, steps without a real check, simpler alternatives,
risks to prod/data/money, scope creep. Rank P0 (blocks), P1 (should fix), P2 (nice).
Disagree with the plan if it's wrong. Max 10 findings. No praise.
```
Then: fix every P0, fix P1s or say why not, ignore P2 unless cheap. Revise once; re-judge only if a P0 changed the design.

Decision taxonomy (from gstack's autoplan) while revising:
- **Mechanical** (one right answer): decide silently.
- **Taste** (reasonable people differ): decide, list them for the user at the end.
- **User challenge** (changes scope, cost, or what the user asked for): never decide alone; ask.

## L only: artifact before build
Think through the user journey, make the plan a visual HTML page (local file, opened in the browser, not published unless asked), get the user's approval, then build. Save the plan as `PLAN.md` (or the repo's plans folder) and point STATUS.md at it.
