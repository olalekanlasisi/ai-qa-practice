---
name: run-tests
description: Automate and execute tests with Playwright. Use when asked to run tests, run regression for a module, or automate test cases.
---

# Run tests

1. **Select scope.** From the request, pick: specific TCM cases, a tag (e.g. `smoke`), or a module/area (spec file).
2. **Automate missing cases** (if the selected TCM cases have `automated: false`):
   - Optionally explore the page with the `playwright` MCP server (`browser_navigate`, `browser_snapshot`) to confirm selectors.
   - Add any missing locators/actions to the page object in `tests/pages/` (create one and register it in `tests/fixtures.ts` if needed).
   - Write the test in `tests/e2e/<area>.spec.ts`, importing `test`/`expect` from `../fixtures`; the test title must equal the TCM case title.
   - `tcm.link_automation(case_id, "tests/e2e/<file> > <title>")`.
3. **Execute:**
   - module: `npx playwright test tests/e2e/<area>.spec.ts`
   - by title: `npx playwright test -g "<title>"`
4. **Read results** from `test-results/results.json`. Summarize only: title, status, duration, first line of the error. Do not paste the whole JSON into the conversation.
5. Hand off to the `update-test-results` skill if a TCM cycle should be updated, and to `analyze-failures` for any failures.
