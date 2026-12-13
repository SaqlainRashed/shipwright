---
name: shipwright
description: A frontier-model engineering stack for Claude Code - the default way to build software in every project. Use it for any coding or development work - a feature, a bug, a fix, a demo, a refactor, a new product, a deploy, a review - and whenever you spawn sub-agents or pick a model. It sizes the task, routes each step down a model waterfall (Fable decides, Opus builds hard things, Sonnet builds, Haiku sweeps, Codex second-opinions), and runs align → plan → build → prove → judge → ship → close, with ceremony scaled to the task. Quality first, cost second. Also use it when someone says "still not working", "try again", "is everything done?", or asks which model to use.
---

# Shipwright

Every task falls to the right model. Quality first, then cost: never drop below the model a task's difficulty needs to save money, and never pay for a bigger model than the task needs.

Four ideas run through everything (distilled from gstack, pstack, Matt Pocock's skills and the Karpathy guidelines; see CREDITS.md):

1. **Align before code.** Know the goal and the done-check before the first edit.
2. **Smallest true fix.** Root cause, surgical diff; every changed line traces to the request.
3. **Prove it ran.** "It compiles" is not done. Run the real flow, show the evidence. Then judges.
4. **Encode the lesson.** A mistake that happens twice becomes a hook, a check or a test, not another paragraph.

## Step 0: size the task (always, takes one line)

Say the size and lane out loud in one line before working, e.g. `Shipwright: M · product · build`.

| Size | Looks like | Align | Plan | Agents | Prove | Judge |
|---|---|---|---|---|---|---|
| **S** | one file, copy, a button, a config value | skip | one line | 0 | run it once, show output (UI: light + dark) | none |
| **M** | a feature, a screen, a bug with unknown cause, a demo page, a small money/auth/data change | 1 grill round | `step → verify` list | ≤ 3 | real flow + UI worst-case | plan: 2 models · result: 1 (2 if money/auth/data) |
| **L** | new product, multi-day build, prod infra, a redesign of money/auth/data flows | 1–2 rounds | artifact + panel review, user approves | ≤ 5 | run-proof by adversaries | plan: 3 models · result: panel |

Lane: **demo** (client demo, lives weeks), **product** (users, payments), **prod** (live infra, client prod: hands off unless asked).
Size up, not down, when unsure. Anything touching money, auth, user data, migrations or prod is at least M.
"Still not working" / a bug report skips sizing and goes straight to the debug lane.

## The model waterfall

Pick the model per agent call, every time. Always pass `model` explicitly on Agent calls; the global default (Sonnet) is only a safety net.

| Tier | Model | Gets | Never gets |
|---|---|---|---|
| Summit | **Fable** (`fable`) | decisions: plans, architecture, trade-offs, judge verdicts, "is this done?", naming | reading lots of code, mechanical edits |
| Hard | **Opus** (`opus`) | hard builds: multi-file features, novel logic, money/auth/data paths, debugging after 2 misses, independent plan judge | renames, sweeps, status checks |
| Main | **Sonnet** (`sonnet`) | normal builds, UI, tests, research, evidence gathering, browser checks, most sub-agents | final verdicts on L work |
| Sweep | **Haiku** (`haiku`) | grep/read sweeps, renames, formatting, file summaries, simple status checks | anything a user will judge |
| Outside voice | **Codex low** | one cheap second opinion on a plan or a diff (`codex exec --skip-git-repo-check -s read-only -c model_reasoning_effort=low -o <file> "<brief>" </dev/null`); a few runs a day. No Codex? Sonnet is the outside voice, so judges stay on different models | building, high effort |

Rules of the fall:
- **Escalate on failure, quality first:** a step that fails its check twice moves one tier up (Haiku → Sonnet → Opus; a stuck decision → Fable). Don't retry the same tier a third time.
- **Evidence below, verdict above:** cheaper models gather facts and run checks; Fable or Opus make the call from that evidence. Don't send Fable to read 40 files.
- **Usage limit fallback:** Fable unavailable → Opus does the decision; Opus unavailable → Sonnet with a stated note. Work never stops because of one model.
- Every sub-agent prompt starts with: `Read ~/.claude/skills/shipwright/worker.md first.`

## The flow

```
0 SIZE → 1 ALIGN → 2 PLAN → [plan judges] → 3 BUILD → 4 PROVE → [result judges] → 5 SHIP → 6 CLOSE
                                                  ↑                │ fails twice
                                                  └── DEBUG ←──────┘
```

Load only the playbook for the phase you are in (read it in full, don't work from memory):

| Phase | Playbook | One-line essence |
|---|---|---|
| 1 Align | `playbooks/align.md` | one numbered round of questions, each with a recommended answer; "yes" accepts all |
| 2 Plan | `playbooks/plan.md` | `step → verify: check`; multi-model plan judging; L = artifact + user approval |
| 3 Build | `playbooks/build.md` | surgical diff, the laziness ladder, agent budget, model per agent |
| Debug | `playbooks/debug.md` | build the feedback loop first; no fix without a red check |
| 4 Prove + judge | `playbooks/prove.md` | run the real thing, then multi-model judges on the evidence |
| 5 Ship | `playbooks/ship.md` | local CI first → preprod → user merges; no AI attribution |
| 6 Close | `playbooks/close.md` | STATUS.md handoff, lesson → hook, suggest /clear |
| Demo lane | `playbooks/demo.md` | client-demo rules on top of the above |

UI work: use your design skill if you have one (e.g. `frontend-master`, `frontend-design`); Shipwright still owns prove and judge.

## Always on (no playbook needed)

- **Autonomy:** after the plan is approved (or for S/M once aligned), build without stopping. Pause only for irreversible steps: deploys to prod, merges to main, deleting data or files the user made, sending emails/messages, paid APIs above their cap, force-push.
- **No AI attribution** in commits, PRs, comments or docs (no Co-Authored-By, no "Generated with Claude Code").
- **Never claim done** without the evidence from prove.md pasted or linked. "Should work" is a plan, not a result.
- **Facts are your job.** Look up what you can (code, logs, env, docs, cloud CLIs) before asking the user. Ask only for decisions and secrets (secrets: the user types them in their own terminal, never in chat).
- **Never invent data.** Unknown = "Not found".
- **Context hygiene:** read wide with one Explore/Haiku agent that returns a summary, not by reading 30 files yourself. Don't re-read a file you already have. Don't poll the same command; use Monitor or a wake-up. One screenshot per check, then close the browser.
- **Machine (tuned for a 16 GB MacBook):** max 5 parallel agents; one browser at a time; stop dev servers after each wave; check free RAM/disk before builds, renders or 3+ agents (use a `machine-resources` skill if you have one, else `vm_stat` / `df -h`).
- **Phase boundary = checkpoint:** at the end of plan and at the end of a build wave, update `STATUS.md`; on L work suggest `/clear` and resume from STATUS.md.
- **The house rules in CLAUDE.md files win** over anything here.
