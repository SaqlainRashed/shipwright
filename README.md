# Shipwright

**A frontier-model stack for Claude Code.** One skill that sizes every task, sends each step to the right model, and refuses to call anything "done" until it has run.

Built for a solo builder shipping many products and client demos from a **16 GB MacBook Air**: quality first, cost second, RAM always.

```
            ┌─────────────── the model waterfall ───────────────┐
  Fable  ──▶│ decides   plans · architecture · judge verdicts   │
  Opus   ──▶│ hard      multi-file · money/auth/data · stuck bugs│
  Sonnet ──▶│ builds    features · UI · tests · evidence        │
  Haiku  ──▶│ sweeps    grep · renames · summaries              │
  Codex  ──▶│ 2nd voice one cheap review of a plan or diff      │
            └───────────────────────────────────────────────────┘
     fails twice at a tier → escalate one tier up (quality first)
```

## Why

Most of the time and tokens lost with coding agents come from the same handful of habits, measured over a few months of real Claude Code logs:

- **"It compiles" reported as done**, then "still not working" in the next message.
- **Sub-agents silently running on the most expensive model** for grunt work.
- **Endless sessions**: a giant context re-read on every turn (97% of tokens were cache reads).
- **Rules written in prose and then ignored.**

Shipwright fixes these with a short workflow, an explicit model per step, a settings safety net for sub-agent models, and a hook that guards every irreversible command.

## The four ideas

| | Idea | In practice |
|---|---|---|
| 1 | **Align before code** | one round of numbered questions, each with a recommended answer; "yes" accepts all |
| 2 | **Smallest true fix** | root cause, surgical diff, every changed line traces to the request |
| 3 | **Prove it ran** | run the real flow and paste the evidence, *then* multi-model judges |
| 4 | **Encode the lesson** | a mistake made twice becomes a hook, test or check, not another paragraph |

## The flow

```
0 SIZE → 1 ALIGN → 2 PLAN → [plan judges] → 3 BUILD → 4 PROVE → [result judges] → 5 SHIP → 6 CLOSE
                                                  ↑               │ fails twice
                                                  └── DEBUG ←─────┘
```

Ceremony scales with the task:

| Size | Example | Align | Plan judges | Agents | Proof |
|---|---|---|---|---|---|
| **S** | a button, copy, config | skip | none | 0 | run it once |
| **M** | a feature, a screen, an unknown bug | 1 round | 2 models | ≤ 3 | real flow + UI worst-case + 1 judge |
| **L** | new product, prod infra, money/auth | 1–2 rounds | 3 models + your approval | ≤ 5 | run-proof + judge panel |

## What's inside

```
SKILL.md            the router: size table, model waterfall, always-on rules (read every time)
worker.md           the first file every sub-agent reads
playbooks/          loaded only for the phase you're in
  align.md  plan.md  build.md  debug.md  prove.md  ship.md  close.md  demo.md
hooks/guard.py      PreToolUse guard (stdlib Python, 63 self-tests)
```

**The guard** blocks AI attribution in commits and PRs (including `-F` message files), and asks before force-pushes, remote branch deletes, PR merges, `reset --hard`, `rm -r` outside throwaway folders (node_modules, .next, dist, /tmp…), destructive SQL, database resets, cloud deletes, deploys, `terraform destroy`, skipping git hooks, and pushes to `main` in repos that use a preprod/staging branch.

## Tuned for a 16 GB Mac

- Max 5 parallel agents; one browser at a time, closed after each check.
- Dev servers stopped after every build wave (a Next.js dev server can climb to 8 GB).
- Wide code reading goes to one cheap Explore agent that returns a summary, not 30 file reads in the main context.
- No polling loops; a single screenshot per UI check, with DOM assertions doing the real work.
- Phase boundaries end with a `STATUS.md` handoff and a `/clear`, so contexts stay small.

## Install

```bash
git clone https://github.com/SaqlainRashed/shipwright ~/.claude/skills/shipwright
python3 ~/.claude/skills/shipwright/hooks/guard.py --test   # expect 63/63 passed
```

Then add to `~/.claude/settings.json` (merge with what you have):

```json
{
  "env": { "CLAUDE_CODE_SUBAGENT_MODEL": "sonnet" },
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash",
        "hooks": [{ "type": "command", "command": "python3 ~/.claude/skills/shipwright/hooks/guard.py" }] }
    ]
  }
}
```

`CLAUDE_CODE_SUBAGENT_MODEL` is the safety net: a sub-agent launched without an explicit model runs on Sonnet instead of your session's top model (agent definitions that set their own model keep it). Shipwright still names a model on every call.

Also recommended, so Claude Code never adds attribution itself:

```json
{ "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
```

Optionally add one line to `~/.claude/CLAUDE.md` so every project uses it:

```
For any coding or development work, use the shipwright skill.
```

**Optional:** the [Codex CLI](https://github.com/openai/codex) for the cheap second opinion; without it, the judge falls back to Opus.

**Overlaps:** Shipwright covers what brainstorm-first / TDD-everywhere / minimal-diff plugins do. If you run one of those, expect conflicting instructions; pick one.

## Credits

Ideas distilled (and paraphrased) from four MIT-licensed projects. See [CREDITS.md](CREDITS.md).

## License

MIT
