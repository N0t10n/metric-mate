# Setup

Five steps. ~20 minutes. Everything secret goes in one `.env`.

## 0. Prerequisites

- [Claude Code](https://claude.com/claude-code) installed and logged in.
- Node 18+ (`npx`) and [`uv`](https://docs.astral.sh/uv/) (`uvx`) on PATH — these
  launch the flint-chart and Snowflake MCP servers.
- Python 3.9+ (for the tiny Slack upload helper; stdlib only, nothing to install).

## 1. Clone and configure

```bash
git clone <your-fork-url> metric-mate && cd metric-mate
cp .env.example .env
cp config/snowflake_service.yaml.example config/snowflake_service.yaml
```

## 2. Slack (one channel only)

1. Create the channel finance will post in (e.g. `#metric-requests`).
2. Create a Slack app at <https://api.slack.com/apps> → **From scratch**, pick your workspace.
3. **OAuth & Permissions → Bot Token Scopes**, add exactly:
   `channels:history`, `groups:history`, `chat:write`, `files:write`, `users:read`.
4. **Install to Workspace**, copy the **Bot User OAuth Token** (`xoxb-...`).
5. **Invite the bot to that one channel only**: `/invite @your-bot`. This single
   invite is the containment — the bot can't touch any other channel.
6. Fill in `.env`: `SLACK_BOT_TOKEN`, `SLACK_TEAM_ID` (your `T...` workspace ID),
   and `METRIC_MATE_CHANNEL` (the channel's `C...` ID — click the channel name →
   About → bottom).

## 3. Snowflake (bounded by the user's own grants)

1. Use (or create) a Snowflake user for metric-mate with a **PAT or password**.
   Grant it access to **only** what finance queries need — its grants are the
   real security boundary.
2. Fill in `.env`: `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`
   (PAT or password), `SNOWFLAKE_ROLE`, `SNOWFLAKE_WAREHOUSE`,
   `SNOWFLAKE_DATABASE`, `SNOWFLAKE_SCHEMA`, and `SNOWFLAKE_STATEMENT_TIMEOUT_SECONDS`.
3. `config/snowflake_service.yaml` is already SELECT-only — leave it unless you
   know you need to loosen it.

## 4. Describe your data

Edit `context/DATA_CONTEXT.md`: replace the `<...>` placeholders with your real
database, schemas, tables, key columns, and metric definitions. **This is what
makes the generated SQL correct** — the more precise, the better.

## 5. Run

Load `.env` into the environment first (the MCP servers read these vars):

```bash
set -a; source .env; set +a
```

Test one pass manually:

```bash
claude -p "$(cat prompts/orchestrate.md)"
```

Post a test message in the channel ("MAUs last 3 months"), run the command, and
you should get a threaded reply with a chart. See the README for scheduling the
loop.
