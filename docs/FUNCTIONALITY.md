# What metric-mate does (and doesn't)

## The loop, in one line

A scheduled Claude Code session reads unanswered messages in one Slack channel →
writes SELECT SQL from your `DATA_CONTEXT.md` → runs it on Snowflake →
renders a chart with flint-chart → replies in-thread with image + insight + SQL.

## What it can do

- Interpret natural-language chart requests ("MAUs by region, last 6 months",
  "ad revenue by placement this quarter", "segment breakdown of active users").
- Generate Snowflake SQL grounded in your documented tables/metrics.
- Pick a sensible chart type for the data shape and render a PNG (flint-chart
  supports 30+ types across Vega-Lite / ECharts / Chart.js).
- Reply in the message's thread with the chart, a one-line headline, and the SQL
  used (for transparency and reproducibility).
- Ask a clarifying question when a request is ambiguous or out of scope.

## What it deliberately doesn't do

- **No writes.** SELECT-only, enforced by the MCP config and the user's grants.
- **No cross-channel access.** One channel, by invite.
- **Not real-time.** Latency = your loop interval (see below). Good enough for
  finance reporting; not for instant chat replies.
- **No memory beyond Slack threads.** "Answered" = "the bot replied in the
  thread." No database, no state file.
- **Won't invent data.** If it isn't in `DATA_CONTEXT.md`, it asks.

## Guardrails

- Every query is bounded by `SNOWFLAKE_STATEMENT_TIMEOUT_SECONDS`; on timeout it
  asks the requester to narrow the range rather than retrying.
- Results are `LIMIT`-capped.
- Access is ultimately bounded by the Snowflake user's grants.

## Extending it

- **New metric or table:** add it to `context/DATA_CONTEXT.md` with a definition
  and an example query. No code change.
- **Change reply style / chart defaults:** edit `prompts/orchestrate.md`.
- **Tighten/loosen SQL permissions:** edit `config/snowflake_service.yaml`.

## Upgrade path: real-time

The loop is the lazy, infra-free runtime. If minute-level latency isn't enough,
replace the scheduler with a Slack app in **Socket Mode** that fires on each
`message` event and invokes the same `prompts/orchestrate.md`. That needs a
long-running process (and `connections:write` + an app-level token), which is why
it's not the default. The orchestration prompt and data context stay identical.
