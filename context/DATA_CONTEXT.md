# Data context — FILL THIS IN before use

This is the single most important file to customize. Claude reads it before
writing **any** SQL, so it adapts every query to *your* warehouse. Describe the
database, schemas, tables/views, key columns, and how each metric is defined.
The more precise this is, the more correct the generated SQL.

The three sections below are pre-filled as **templates** for the brief's domains
(user segmentation, ads, MAUs). Replace the `<...>` placeholders with your real
objects and delete anything you don't use.

---

## Warehouse layout

- **Database:** `<DATABASE>`
- **Default schema:** `<SCHEMA>`
- Query the objects below. Do not assume anything not listed here — if a request
  needs data not described here, ask the requester instead of guessing.

---

## Monthly Active Users (MAU)

- **Table/view:** `<DATABASE>.<SCHEMA>.<MAU_TABLE>`
- **What it is:** one row per `<grain, e.g. user per day>`.
- **Key columns:**
  - `<user_id>` — unique user
  - `<event_date>` — activity date
  - `<region / country>` — for breakdowns
- **MAU definition:** distinct `<user_id>` active within a calendar month.
  Example: `COUNT(DISTINCT <user_id>)` grouped by `DATE_TRUNC('month', <event_date>)`.

## User segmentation

- **Table/view:** `<DATABASE>.<SCHEMA>.<SEGMENT_TABLE>`
- **What it is:** `<one row per user with segment attributes>`.
- **Key columns:**
  - `<user_id>`, `<segment>` (e.g. plan tier / cohort), `<signup_date>`, `<region>`
- **Segment definition:** `<how a segment is derived, if not a raw column>`.

## Ads

- **Table/view:** `<DATABASE>.<SCHEMA>.<ADS_TABLE>`
- **What it is:** `<one row per ad impression / daily ad-revenue rollup>`.
- **Key columns:**
  - `<date>`, `<revenue>`, `<impressions>`, `<placement / campaign>`
- **Metric definitions:** revenue = `SUM(<revenue>)`; eCPM = `SUM(<revenue>)/SUM(<impressions>)*1000`.

---

## Example requests → SQL (few-shot)

Give 2–3 real examples so Claude matches your style and column names.

**"MAUs by region, last 6 months"**
```sql
SELECT DATE_TRUNC('month', <event_date>) AS month,
       <region>,
       COUNT(DISTINCT <user_id>) AS mau
FROM <DATABASE>.<SCHEMA>.<MAU_TABLE>
WHERE <event_date> >= DATEADD('month', -6, CURRENT_DATE)
GROUP BY 1, 2
ORDER BY 1, 2
LIMIT 5000;
```

**"Ad revenue by placement this quarter"**
```sql
SELECT <placement>, SUM(<revenue>) AS revenue
FROM <DATABASE>.<SCHEMA>.<ADS_TABLE>
WHERE <date> >= DATE_TRUNC('quarter', CURRENT_DATE)
GROUP BY 1
ORDER BY revenue DESC
LIMIT 5000;
```
