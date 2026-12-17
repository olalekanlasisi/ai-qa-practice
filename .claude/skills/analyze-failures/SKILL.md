---
name: analyze-failures
description: Find the root cause of failing tests. Use when asked why a test failed, to triage failures, or to analyze a red run.
---

# Analyze failures

For each failing test:
1. **Evidence:** error message + stack from `test-results/results.json`, the failure screenshot, and `npx playwright show-trace <trace.zip>` details if needed.
2. **Known issue?** `kb.search_knowledge(query=<error + feature>, kind="known_issues")`. If score is high and it matches, classify as KNOWN ISSUE.
3. **Reproduce** with the `playwright` MCP server: navigate, perform the steps, `browser_snapshot` to see the real DOM.
4. **Data check** if relevant: `testdb.run_select` (e.g. expected prices, user state).
5. **Recent changes:** `git log -p -n 5 -- <related files>` to see if a code/test change explains it.
6. **Classify:** PRODUCT BUG | TEST BUG (selector/timing/data) | ENVIRONMENT | KNOWN ISSUE.
7. **Output per failure:** classification, root cause in one sentence, evidence, suggested fix. For TEST BUG, propose the patch; for PRODUCT BUG, draft a bug report (title, steps, expected vs actual). Don't file the bug without the user's OK.
