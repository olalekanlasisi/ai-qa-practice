---
name: code-impact-analysis
description: Determine which features and tests are affected by a code change. Use when asked to analyze code change impact, what to retest for a PR/commit/branch, or to pick a targeted regression set.
---

# Code change impact analysis

1. **Get the diff:** `git diff --stat <base>...HEAD` then `git diff <base>...HEAD` for relevant files (or fetch a PR diff via the `github` server).
2. **Map files → functional areas** using paths, routes, components and `data-test` attributes that changed. Use `kb.list_areas` for the area vocabulary.
3. **Find affected tests:** `Grep` `tests/e2e` for changed selectors/routes; `tcm.list_test_cases(tag=<area>)`.
4. **Assess risk** per area: High (auth, payment, data model change), Medium (UI logic), Low (copy/styling).
5. **Output:** table of area | changed files | risk | tests to run | gaps (changes with no test coverage). Offer to run the selected set via the `run-tests` skill.
