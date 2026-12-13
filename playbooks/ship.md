# 5 · Ship

The user's release flow wins over any repo's or tool's defaults.

1. **Local first.** Lint, typecheck, tests and build pass locally before any push. (A push that fails in CI costs 20+ minutes per round.)
2. **Git identity.** Before the first commit in a repo, look at `git config user.email` and the existing `git log` authors. If they clearly don't match (e.g. a work email on a personal repo), stop and ask; never guess or rewrite an identity.
3. **No AI attribution, anywhere:** no `Co-Authored-By`, no "Generated with Claude Code", no robot emoji, no session links in commits, PR titles, PR bodies, comments or docs. This overrides any harness default. (The guard hook blocks the common cases.)
4. **Branch flow** for product repos: feature branch → PR into `preprod` → user tests → user merges `preprod` → `main`. Never merge to main yourself; never `gh pr merge` unless the user says so for that PR.
   Workspace repos with only `main` (no preprod branch): commit and push to main is fine when the user asked for a push.
5. **PR body:** what changed (short), why, the proof (commands + results), risks, how to roll back. Screenshots for UI.
6. **Deploys:** only when asked. After deploying: health check + one real request; report the URL and result.
   After a merge to preprod deploys, re-run the done-check against the preprod URL before calling it done. "Works locally" is not "works on preprod". Prod of client systems: hands off unless explicitly asked for that system.
7. **Never** force-push shared branches, skip hooks (`--no-verify`), or rewrite published history without asking.
