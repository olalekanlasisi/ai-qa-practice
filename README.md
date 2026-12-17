# MCP-Powered AI QA System: Personal Learning Project

You type a request in plain English, for example *"Create test cases for story GH-3, run them, and update the results"*. The AI agent gathers the context it needs from your tools through **MCP**, decides what to do, does it, looks at what happened, and repeats until the job is done.

---

## 1. The big picture (what each box in the diagram really is)

| Diagram box | What it actually is | In this project (free) |
|---|---|---|
| QA Engineer | You | You |
| Claude Code (Agent Runtime) | The program that runs the **agent loop**: it sends context to the model, executes the tools the model picks, and feeds results back | Claude Code (needs a Claude Pro plan). Fully free option: **Goose** or **OpenCode** with a local model via **Ollama** (see §6) |
| Skill Selection | Markdown playbooks (`SKILL.md`). Only their `description` is always in context, and the full body loads when a request matches | `.claude/skills/*` (5 skills) |
| Context Gathering & Routing | The model deciding *which* tools/sources to call | Instructions in `CLAUDE.md` + skills |
| ADO / Jira | Story & project data | **GitHub Issues** (free) via official GitHub MCP, or **Jira Free tier** (≤10 users) via open-source `mcp-atlassian` |
| Local Code Repository | Code analysis (selectors, routes, diffs) | Claude Code's built-in Read/Grep/Glob + `git` |
| Knowledge Base | Domain knowledge (YAML) | `knowledge/*.yaml` + **your own** `kb` MCP server |
| Semantic Retrieval | Vector search over knowledge | **ChromaDB** + local `all-MiniLM-L6-v2` embeddings (free, CPU) |
| Context Assembly | Everything placed in the model's context window | Happens automatically; you control it by keeping tool outputs small |
| Tokenization | The model API turns text into tokens | Nothing to build. MCP doesn't do this |
| Claude Inference | The model reasoning | Claude (or a local model) |
| GitLab | Repo, MRs, code ops | **GitHub** (free) via GitHub MCP. GitLab.com free tier also works |
| Playwright | Browser automation | **Playwright MCP** (`@playwright/mcp`, free, by Microsoft) + Playwright Test |
| Zephyr (paid) | Test case management | **Your own `tcm` MCP server** (SQLite). Upgrade: Kiwi TCMS (open source) |
| SQL Server | Test data validation | **Your own read-only `testdb` MCP server** (SQLite). Upgrade: PostgreSQL in Docker |
| Agent Loop | Tool call → observation → next inference | Built into Claude Code |
| App under test | (implied) | **Sauce Demo** (https://www.saucedemo.com), a free public practice site |

### The "Key Technical Principles", explained
1. **MCP is not the reasoning engine.** MCP is just a protocol (JSON-RPC) that lets an agent discover and call tools. The *model* does the thinking.
2. **MCP is not the tokenizer.** It passes text and JSON. Tokenization happens inside the model API.
3. **Expose capabilities, not data dumps.** Give the model `search_knowledge(query, area)`, not "here are 5,000 lines of docs".
4. **Retrieve only relevant context.** Filter by area or kind, use top-k, and keep chunks small. Context is limited and costs money.
5. **Optimize tool outputs.** Return compact JSON (see `list_test_cases` vs `get_test_case` in `tcm_server.py`).
6. **Iterative loop.** Reason → act (tool) → observe (result) → repeat until the goal is met.

---

## 2. Skills you need to learn (and where)

| Skill | Why | Free resources |
|---|---|---|
| Python basics, functions, type hints | MCP servers are written in Python here | docs.python.org tutorial |
| TypeScript basics | Playwright tests | Playwright docs "Getting started" |
| Playwright Test | Automation layer | playwright.dev (docs + "Learn" videos) |
| Git & GitHub | Repo, issues, diffs, CI | GitHub Skills (skills.github.com) |
| SQL basics | Test data validation | SQLBolt, sqlite.org |
| LLM fundamentals: tokens, context window, tool use | To understand *why* the design looks like this | Anthropic docs: "Tool use", "Prompt engineering" |
| MCP | The core of the project | modelcontextprotocol.io (spec + "Build a server" quickstart) |
| Claude Code | The agent runtime | docs.claude.com → Claude Code (MCP, skills, subagents, headless mode) |
| Embeddings / RAG | Semantic retrieval | ChromaDB docs "Getting started" |
| Test design | Good cases, not just many cases | ISTQB Foundation syllabus (free PDF): equivalence partitioning, boundary values |

---

## 3. Project structure

```
ai-qa-system/
├── CLAUDE.md                  # Always-loaded agent instructions (rules + workflow)
├── .mcp.json                  # Which MCP servers Claude Code starts
├── mcp_servers/
│   ├── tcm_server.py          # Zephyr replacement: cases, cycles, executions
│   ├── kb_server.py           # Knowledge base + semantic search (ChromaDB)
│   └── db_server.py           # Read-only test-data SQL
├── knowledge/*.yaml           # Domain knowledge: rules, scenarios, known issues
├── scripts/seed_db.py         # Creates test-data DB
├── .claude/skills/            # Playbooks: create / run / update / analyze / impact
├── .claude/agents/            # Subagents: test-designer, test-automator, failure-analyst
├── tests/e2e/login.spec.ts    # Sample Playwright tests
└── playwright.config.ts
```

---

## 4. Roadmap: build it in phases (about 6–8 weeks part-time)

Each phase ends with something working. Don't skip ahead, because each phase teaches one concept.

### Phase 0: Foundations (week 1)
- **Learn:** what an LLM agent is; tool calling; context windows; what MCP is (hosts, clients, servers, tools/resources/prompts).
- **Do:** install Node 20+, Python 3.11+, `uv`, Git, VS Code, and Claude Code (`npm install -g @anthropic-ai/claude-code`).
- **Done when:** you can explain the 6 principles above in your own words.

### Phase 1: Automation baseline + first off-the-shelf MCP (week 1–2)
- **Learn:** Playwright Test; Playwright MCP.
- **Do:**
  ```bash
  npm install && npx playwright install chromium
  npx playwright test
  ```
  Then open `claude` in the folder and ask: *"Use the playwright MCP to log into saucedemo as standard_user and tell me what products are listed."*
- **Done when:** the 3 sample tests pass, and you've watched Claude drive a browser via MCP.

### Phase 2: Build your first MCP server: `tcm` (week 2)
- **Learn:** `MCPServer` (MCP Python SDK v2; called FastMCP in v1 tutorials), `@mcp.tool()`, docstrings and type hints become the tool schema the model sees; stdio transport.
- **Do:**
  ```bash
  uv sync
  uv run mcp dev mcp_servers/tcm_server.py   # opens MCP Inspector in the browser
  ```
  Call `create_test_case` by hand in the Inspector. Then in Claude Code run `/mcp` to see it connected.
- **Exercise:** add an `update_test_case` tool yourself.
- **Done when:** Claude creates a case on request and you can see it with `sqlite3 data/tcm.db "select * from test_cases"`.

### Phase 3: Story source (week 3)
- **Option A (recommended): GitHub Issues.** Create a free repo, add 3–5 issues written as user stories with acceptance criteria, e.g.:
  > **As a shopper I can log in.** AC1: valid users reach inventory. AC2: locked users see an error. AC3: empty fields are rejected.
  The `github` server is already in `.mcp.json`. Its `headersHelper` reads your token from `~/.config/ai-qa/github_token`, which lives outside the repo, so the token is never committed. To set it up:
  1. GitHub → Settings → Developer settings → Fine-grained tokens → generate a token for **only** your practice repo, with Issues and Pull requests set to Read and write, and Contents and Metadata set to Read.
  2. Copy the token, then run `mkdir -p ~/.config/ai-qa && pbpaste > ~/.config/ai-qa/github_token && chmod 600 ~/.config/ai-qa/github_token`
  3. Start a new Claude Code session in this folder and approve the `github` server.
- **Option B: Jira Free.** Use the open-source `mcp-atlassian` server:
  ```bash
  claude mcp add atlassian -e JIRA_URL=https://<you>.atlassian.net -e JIRA_USERNAME=<email> -e JIRA_API_TOKEN=<token> -- uvx mcp-atlassian
  ```
- Keep tokens out of Git. Use a fine-grained PAT scoped to your one practice repo.
- **Done when:** *"Summarize issue #1 and its acceptance criteria"* works.

### Phase 4: Knowledge base + semantic retrieval (week 3–4)
- **Learn:** embeddings, vector search, chunking, metadata filters.
- **Do:**
  ```bash
  uv run python mcp_servers/kb_server.py --reindex
  ```
  Then ask Claude: *"Search the knowledge base for known issues with product images."* Add your own YAML files.
- **Exercise:** compare `search_knowledge` with and without `area=` and notice how filtering improves relevance.
- **Done when:** retrieval returns the right chunks with a sensible score.

### Phase 5: Skills (week 4–5)
- **Learn:** skills = reusable workflow + domain knowledge + guardrails. The model reads only each skill's `description` until a request matches (progressive disclosure, which saves context).
- **Do:** try each skill:
  - *"Create test cases for issue #1"* → `create-test-cases`
  - *"Automate and run the login cases"* → `run-tests`
  - *"Update test results in TCM"* → `update-test-results`
  - *"Why did the 'wrong password' test fail?"* (break it on purpose first) → `analyze-failures`
  - *"Analyze the impact of my last commit"* → `code-impact-analysis`
- **Done when:** the full example from the diagram works in one prompt:
  > *"Create test cases for issue #1, automate and run them, and update the test results."*

### Phase 6: Subagents and the test-data server (week 5–6)
- **Learn:** subagents have their **own context window** and a **restricted tool list**. That is how you get "context re-assembly" and least-privilege access.
- **Do:** `uv run python scripts/seed_db.py`, then: *"Use the test-designer agent for issue #2 (cart), then the test-automator agent, then run them; if anything fails use the failure-analyst agent."*
- **Done when:** you can explain why the failure analyst gets a clean context rather than the whole conversation.

### Phase 7: Automate the automation (week 6–7, optional)
- **Headless mode:** `claude -p "Run the smoke tests and update TCM results" --allowedTools "Bash,mcp__tcm__*"` lets you script it or run it from cron.
- **CI:** a GitHub Actions workflow on pull requests that runs `code-impact-analysis` + targeted tests. Note that CI requires an Anthropic **API key** (pay-per-use, usually cents for small runs) or a local model.
- **Small dashboard (stretch):** a Streamlit or plain-HTML page that reads `data/tcm.db` to show cycles and pass rates.

### Phase 8: Evaluate and harden (week 7–8)
- Make a tiny **eval set**: 5 stories with your own "ideal" test cases. Compare AI output for coverage, duplicates and hallucinated requirements.
- Add guardrails: read-only DB (already done), no deleting tests without asking, rate limits/timeouts.
- **Portfolio:** record a 2-minute demo, write up the architecture (your version of the diagram), and publish the repo.

---

## 5. The 13-step flow, mapped to what actually happens

Example: *"Create test cases for issue #1, run them, and update results."*

| # | Diagram step | What happens concretely |
|---|---|---|
| 1 | User request | You type it into `claude` |
| 2 | Agent runtime | Claude Code loads `CLAUDE.md`, skill descriptions and MCP tool lists into context |
| 3 | Skill selection | The model matches the request to `create-test-cases`, then `run-tests`, then `update-test-results` |
| 4 | Context gathering | The skill says: get the story, then the KB (filtered by area), then existing cases |
| 5 | Data retrieval | `github.get_issue`, `kb.search_knowledge(area="login")`, `Grep data-test` |
| 6 | Context assembly | Those small results sit in the context window together |
| 7 | Tokenization | The API tokenizes it. You do nothing here |
| 8 | Inference | The model designs ~6 cases |
| 9 | Tool selection | It picks `tcm.create_test_case` |
| 10 | Tool execution | Claude Code sends JSON-RPC over stdio to `tcm_server.py`, which writes to SQLite |
| 11 | Observation | `{"id": "TC-4", "status": "created"}` comes back |
| 12 | Context re-assembly | Claude Code compacts old context. Subagents keep noisy work out of the main thread |
| 13 | Next inference | Loop: write spec → `npx playwright test` → read JSON → `record_execution` … until done |
| ✔ | Outcome | Cases in TCM, tests in `tests/e2e`, a cycle report with pass/fail |

---

## 6. 100% free path (no Claude subscription)

MCP servers are **portable**, which is the whole point of MCP. Your `tcm`, `kb` and `testdb` servers work unchanged with:
- **Goose** (open source, by Block): add them as "extensions". Its "recipes" play the role of skills.
- **OpenCode** or **Cline/Continue** (VS Code): add them as MCP servers. Paste skill text into custom commands or rules.
- **Model:** run locally with **Ollama** using a tool-calling model (e.g. a Qwen 2.5/3 or Llama 3.x instruct model, 7–14B if your machine has 16 GB+ RAM). Expect weaker multi-step reasoning than Claude: keep tasks smaller and skills more explicit.

---

## 7. Quick start

```bash
cd ai-qa-system
uv sync                                        # Python deps (mcp, chromadb, pyyaml)
uv run python scripts/seed_db.py               # test data
uv run python mcp_servers/kb_server.py --reindex   # build vector index (downloads embedding model once)
npm install && npx playwright install chromium
npx playwright test                            # sanity check
claude                                         # start the agent; approve the project MCP servers; type /mcp to verify
```

## 8. Stretch ideas
- Replace SQLite TCM with **Kiwi TCMS** (Docker) and write an MCP wrapper over its JSON-RPC API.
- Add an `api_server.py` MCP server for API testing (httpx) against a free API like https://restful-booker.herokuapp.com.
- Visual regression with Playwright `toHaveScreenshot()` and AI triage of diffs.
- Notifications tool: post cycle reports to a free Discord or Slack webhook.
- Self-healing: when a selector breaks, `failure-analyst` proposes the new selector from a DOM snapshot.
