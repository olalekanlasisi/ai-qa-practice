---
name: update-test-results
description: Record test execution results in the test management system (TCM). Use when asked to update test results, create a test cycle, or report a run.
---

# Update test results

1. Read `test-results/results.json` (latest Playwright run).
2. Map each Playwright test to a TCM case via its `automated_spec` / title (`tcm.list_test_cases`, then `tcm.get_test_case` only when needed).
3. Create a cycle: `tcm.create_test_cycle(name="<story or module> - <YYYY-MM-DD>", case_ids=[...])`.
4. For each test: `tcm.record_execution(cycle_id, case_id, status, notes, evidence)`
   - passed → PASS; failed/timedOut → FAIL; skipped → NOT_RUN; precondition broke (e.g. site down) → BLOCKED
   - notes: first line of the error; evidence: screenshot/trace path from the attachments
5. Return `tcm.get_cycle_report(cycle_id)` as a short summary. List any Playwright tests with no matching TCM case.
