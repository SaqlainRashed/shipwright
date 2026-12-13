# 4 · Prove, then judge

Run-proof first (cheap, catches "it compiles but doesn't work"), then multi-model judges on the evidence (catches what a run can't: design, edge cases, taste).

## A. Run-proof (every size)
Proxies don't count: "it compiles", "tsc passed", file timestamps, a worker's self-report, cached output. Run the real thing.

| Change | Proof |
|---|---|
| backend / API | tests + a real request (curl/script) showing the right response |
| data / migration | run it on a local or staging copy; show row counts before/after |
| UI (S) | open the page, see the change in light **and** dark mode |
| UI (M/L) | the real flow in a browser: click through, assert results in the DOM, then screenshots at desktop light, desktop dark and mobile width, and **look at them** for overlap, clipping and contrast; plus the worst-case data below |
| script / pipeline | run on a small real sample; show the output |
| infra / deploy | deploy to preprod/staging first: health check + one real request against that URL. Prod deploys come after judges, in ship.md |
| bug | the red → green from debug.md |

UI worst-case data (from break-ui): long names, an unbroken long email, one-letter names, empty list, 1,000 items, missing optional fields, huge numbers, non-Latin text. No overlap, nothing cut off, nothing broken.
Also run what CI will run (lint, typecheck, tests, build) **locally** before any push.

Evidence goes in the reply or STATUS.md: command → key output lines. If something couldn't be run, say "not run: <why>", never "passed".

## B. Result judges (multi-model, after run-proof passes)
| Size | Judges |
|---|---|
| S | none (run-proof is enough) |
| M | one judge: Codex low on the diff (or Sonnet if Codex is unavailable) |
| M touching money/auth/data | two: Codex low (or Sonnet) + Opus |
| L / prod | panel in parallel: Codex low or Sonnet (diff) + Opus (diff + evidence) → Fable verdict |

Judge brief:
```
Read ~/.claude/skills/shipwright/worker.md first. You are judging, not building.
Goal: <...>  Diff: <git diff range or files>  Evidence: <path to proof output>
Find real defects: bugs, missed edge cases, security/data risks, broken UI states, things the
evidence doesn't actually prove. Rank P0/P1/P2. A finding needs a concrete failure scenario.
Max 10. No style nits unless they hide a bug. No praise.
```
Severity rules (from gstack's review): a verified behavioural bug is P0 or P1, never downgraded to a nit; one root cause = one finding; simplification advice is advisory only.
A disputed finding is settled by running it (pstack: "a finding survives only when a run proves it"), not by arguing.

Loop: fix P0/P1 → re-run run-proof → re-judge only the changed parts. Stop when no P0/P1 remain, or after 3 rounds (then report what's left to the user).
