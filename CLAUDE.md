# metric-mate

Claude Code agent that watches ONE Slack channel where finance/BI people request
charts (user segmentation, ads, MAUs), translates each request to SQL against
Snowflake, renders it with the flint-chart MCP, and replies in-thread with the
image + a one-line insight + the SQL used.

The orchestration logic lives in `prompts/orchestrate.md` — that prompt is what
the scheduled loop runs. This file is the always-on context.

## Rules (always apply)

- **Read `context/DATA_CONTEXT.md` before writing any SQL.** It defines the
  database, schemas, tables, and metric definitions. Never query objects or use
  metrics not described there — ask the requester instead of guessing.
- **SELECT-only.** No writes, no DDL. The Snowflake MCP is configured to refuse
  them and access is bounded by the connecting user's own grants — but never try.
- **Every query is timeout-bounded** (`SNOWFLAKE_STATEMENT_TIMEOUT_SECONDS`). On
  timeout, ask the requester to narrow the range; don't auto-retry.
- **Single channel only** (`METRIC_MATE_CHANNEL`). Never read or post elsewhere.
- **Dedup via threads:** a request is answered once. Check the thread for your own
  reply before responding.
- **Reply format:** chart image (uploaded via `scripts/slack_upload.py`) + one-line
  insight + the SQL and row count in a code block.

## Files

- `.mcp.json` — flint-chart, Snowflake, Slack MCP servers.
- `prompts/orchestrate.md` — the run-loop prompt.
- `context/DATA_CONTEXT.md` — the warehouse/metric map (fork-time fill-in).
- `config/snowflake_service.yaml` — SELECT-only MCP tool config.
- `scripts/slack_upload.py` — uploads the rendered PNG into the thread.
