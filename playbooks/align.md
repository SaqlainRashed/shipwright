# 1 · Align

Goal: the user and you agree on what "done" looks like before code. One round, fast. Skip for S.

## First, find the facts yourself
Before asking anything, read what exists: the repo's CLAUDE.md, STATUS.md, relevant code, memory, the screenshot the user sent. Use a Haiku/Sonnet Explore agent for wide reading. Never ask the user something the code, logs or a CLI can answer.

## One grill round (Matt Pocock's grilling, made light)
Map the decision tree. Ask only the **frontier**: questions whose answers change what you build and whose prerequisites are settled. Number them. Each question carries your **recommended answer**, worded so "yes" accepts it.

```
Before I build, 4 quick calls (reply "yes" to take all my recommendations):
1. Where does the export button live? → Recommend: top-right of the table header, next to filters.
2. CSV or Excel? → Recommend: CSV (no new dependency).
3. All rows or the filtered view? → Recommend: the filtered view.
4. Done means: clicking it downloads the filtered rows with the visible columns. OK?
```

- Max ~6 questions. The last one is always the **done-check**.
- If the user already answered everything in their prompt, skip the round and state your assumptions in one line instead.
- Voice-dictated prompts and screenshots are short: restate the goal in one sentence first ("You want X so that Y").
- If the user is away (autonomous/overnight), take your recommended answers, write them in STATUS.md as "assumed", and go.

## New product or big bet only (L, product lane): the demand check
From gstack's office-hours. Ask once, briefly: what real evidence says people want this? Rank: paying user > signed contract > paid pilot > priced LOI > interest/praise. "Interest is not demand." Take a position; don't flatter the idea. One concrete next step at the end.

## Output
A short "We agreed" block (goal, done-check, assumptions), which becomes the top of the plan.
