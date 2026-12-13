# 6 · Close

Goal: the next session (or the user, tomorrow) can pick up in one minute, and today's mistakes don't come back.

## 1. Handoff in STATUS.md (repo root)
```
# Status (updated <date>)
Done: <what works, with the proof command>
In progress: <what, where it stopped>
Next: <ordered list>
Decisions: <taste calls made, assumptions taken>
Open questions for the user: <...>
Gotchas: <env quirks, things that bit us>
```
Every claim must be true as written; point to files instead of copying them. No secrets.
"Is everything done?" questions get answered from this file in a fresh session, not by re-reading a huge old context.

## 2. Encode the lesson (pstack's /correct)
If the user corrected the same kind of mistake twice, or a bug was a repeat, fix it at the highest level that works:
1. architecture / types (make the mistake impossible)
2. a hook or setting (block it, e.g. `~/.claude/skills/shipwright/hooks/guard.py`)
3. a lint rule or CI check
4. a test
5. only then: a line in CLAUDE.md or a feedback memory
Tell the user which level you used. Don't add a memory note for something a hook now enforces.

## 3. Context
On L work, or when the session is long (lots of turns, big pastes, many agents): suggest `/clear` and resuming from STATUS.md. Say it in one line.

## 4. Clean up what you started
Stop dev servers, close browsers, remove your temp files and worktrees you created (never other agents' data, never the user's files).
