# metric-mate

**Ask for a chart in Slack, get one back.** metric-mate is a small, forkable
Claude Code agent for finance/BI teams: drop a plain-English request
("MAUs by region, last 6 months") in a Slack channel, and it queries Snowflake,
renders the chart, and replies in the thread — with the chart, a one-line
insight, and the SQL it ran.

```
Slack message  ─▶  Claude Code  ─▶  Snowflake (SQL)  ─▶  flint-chart (render)  ─▶  reply in thread
```

No server, no daemon, no glue code to maintain. It's three MCP servers
(Slack · Snowflake · [flint-chart](https://github.com/microsoft/flint-chart))
wired to one orchestration prompt. Claude Code is the engine.

## Why it's easy to fork

You customize **two files** and fill **one `.env`**:

1. `.env` — your Slack + Snowflake credentials (copy from `.env.example`).
2. `context/DATA_CONTEXT.md` — your database, tables, and metric definitions.

That's it. See **[docs/SETUP.md](docs/SETUP.md)** for the 5-step walkthrough.

## Quick start

```bash
git clone <your-fork-url> metric-mate && cd metric-mate
cp .env.example .env                                        # fill it in
cp config/snowflake_service.yaml.example config/snowflake_service.yaml
# edit context/DATA_CONTEXT.md with your tables + metrics
set -a; source .env; set +a
claude -p "$(cat prompts/orchestrate.md)"                   # one pass
```

## Run it on a schedule (the loop)

metric-mate does one pass and stops, so schedule it. Two lazy options:

**cron** (runs unattended):
```cron
*/5 * * * * cd /path/to/metric-mate && set -a && . ./.env && set +a && claude -p "$(cat prompts/orchestrate.md)" >> loop.log 2>&1
```

**Claude Code `/loop`** (during a session): `/loop 5m` then run the prompt.

Pick an interval that matches how fast finance needs answers (5–15 min is plenty).

## Safety by design

- **SELECT-only** — the Snowflake MCP refuses writes/DDL; access is further
  bounded by the connecting user's own grants.
- **One channel** — the bot is invited to a single channel; it can't read or post
  anywhere else.
- **Query timeout** — every query is bounded by `SNOWFLAKE_STATEMENT_TIMEOUT_SECONDS`.
- **Answer-once** — dedup via Slack threads; no runaway re-replies.

## Docs

- [docs/SETUP.md](docs/SETUP.md) — full setup.
- [docs/FUNCTIONALITY.md](docs/FUNCTIONALITY.md) — capabilities, limits, how to extend.
- [docs/slack-channel-template.md](docs/slack-channel-template.md) — pin this in your channel.

## Layout

```
.mcp.json                 3 MCP servers (Slack, Snowflake, flint-chart)
.env.example              every var/secret (copy to .env)
CLAUDE.md                 always-on rules for the agent
prompts/orchestrate.md    the run-loop "brain"
context/DATA_CONTEXT.md   your warehouse + metrics (fill this in)
config/…yaml.example      SELECT-only Snowflake MCP config
scripts/slack_upload.py   uploads the rendered PNG into the thread
docs/                     setup, functionality, channel template
```
