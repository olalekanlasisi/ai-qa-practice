---
name: create-test-cases
description: Design and store test cases for a user story. Use when asked to create, design or write test cases for a story, issue or feature.
---

# Create test cases for a story

1. **Get the story.** Fetch it from the story source (GitHub issue or Jira) by key. Extract: goal, acceptance criteria, linked items.
2. **Identify the functional area** (e.g. `login`, `checkout`). Call `kb.list_areas` if unsure.
3. **Retrieve knowledge, filtered:**
   - `kb.search_knowledge(query=<acceptance criterion>, area=<area>, kind="rules")`
   - same with `kind="scenarios"` and `kind="known_issues"`
4. **Check the code (optional):** `Grep` for relevant `data-test` attributes or routes in the repo to ground the steps in real selectors.
5. **Check for existing cases:** `tcm.list_test_cases(story_key=...)`.
6. **Design cases.** For each acceptance criterion, write at least one positive and one negative/edge case. Apply equivalence partitioning and boundary values. Each case has:
   - clear title (this becomes the Playwright test title)
   - preconditions, numbered steps, one observable expected result
   - priority: High = acceptance criterion / money / auth, Medium = edge cases, Low = cosmetic
   - tags: area name, `smoke` for the happy path
7. **Store** each with `tcm.create_test_case`.
8. **Report** a table: id, title, priority, which criterion it covers. Flag any criterion you could not cover.

Guardrails: max ~10 cases per story unless asked; no duplicates; do not invent requirements, so list open questions instead.
