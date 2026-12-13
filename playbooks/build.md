# 3 · Build

Goal: the smallest change that fully works, built by the right model.

## The laziness ladder (stop at the first rung that holds)
1. Does this need to exist at all? Speculative need → skip, say so in one line.
2. Already in this codebase? Reuse the helper, type or pattern. Look before you write.
3. Stdlib or the platform does it? (`<input type="date">`, CSS over JS, a DB constraint over app code.)
4. An installed dependency does it? Use it. Don't add a dependency for a few lines.
5. Only then: the minimum code that works.
Understand the problem fully first: trace the real flow end to end. The smallest change in the wrong place is a second bug.

## Surgical changes (Karpathy)
- Touch only what the task needs; match the file's existing style.
- Every changed line traces to the request. Unrelated dead code: mention it, don't delete it. Remove only what your change orphaned.
- No unrequested abstractions, config, or "for later" scaffolding.
- Never simplify away: input validation at trust boundaries, error handling that prevents data loss, security, accessibility basics.
- Bug fix = root cause. Grep every caller of the function you touch; fix it once where they all route through.

## Agent budget and routing
| Size | Agents | Who builds |
|---|---|---|
| S | 0 | you, directly |
| M | ≤ 3 | Sonnet workers; Opus for the one hard slice |
| L | ≤ 5 parallel | Sonnet by default, Opus for slices tagged hard in the plan |

- Every Agent call: explicit `model`, a brief that starts with `Read ~/.claude/skills/shipwright/worker.md first.`, the step, the files, the done-check. Pass file paths, not pasted file contents.
- Browser checks and dev servers: one per wave. Builder workers prove with tests/scripts; one QA worker (or the lead) runs the browser checks after the wave, serially.
- Parallel only when slices don't touch the same files; otherwise use worktrees or go sequential.
- Ask for short reports (worker.md format). Don't re-do a worker's job yourself; check its proof.
- Before 3+ agents or any browser/build: check free RAM and disk. After each wave: stop any dev server you started.

## Checkpoints
- Commit (no AI attribution) at each working slice on a feature branch, so a crash never loses work. Don't push until ship.md.
- Update STATUS.md at the end of each wave: done, in progress, next, open questions.
