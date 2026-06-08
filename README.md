# ⚽ World Cup 2026 — End-to-End ELT Pipeline

An end-to-end data engineering pipeline that ingests live FIFA World Cup 2026 data, models it into a tested star schema, orchestrates the whole flow on a schedule, and serves it through an interactive dashboard.

Built entirely on a local-first, free stack (DuckDB + dbt + Dagster + Streamlit) that mirrors production patterns and swaps cleanly to cloud infrastructure (S3, Snowflake/BigQuery) at scale.

---

## Architecture

\`\`\`
football-data.org API
        │  (Extract — Python + requests)
        ▼
   data/raw/*.json          ← raw landing zone, partitioned by ingest_date (data lake)
        │  (Load — DuckDB read_json_auto)
        ▼
   raw.* tables in DuckDB    ← untransformed, schema-on-read
        │  (Transform — dbt)
        ▼
   staging → marts (star schema)
        │
        ▼
   Streamlit dashboard       ← reads the star schema (fact + dimension joins)
\`\`\`

All three steps (Extract → Load → Transform) are orchestrated as a dependent asset graph in Dagster, runnable on a daily schedule.

---

## Tech stack

| Layer | Tool | Why |
|---|---|---|
| Extract | Python, `requests` | Pull fixtures, standings, teams from the football-data.org API |
| Data lake | Local JSON, partitioned by date | Land raw, untransformed data (schema-on-read); mirrors an S3 layout |
| Warehouse | DuckDB | Fast analytical database, zero-config, runs as a single file |
| Transform | dbt (`dbt-duckdb`) | Staging + star schema models, with data-quality tests |
| Orchestration | Dagster | Asset-based pipeline, dependency ordering, scheduling, observability |
| Dashboard | Streamlit | Interactive front end over the modeled data |

---

## Data model (star schema)

A classic dimensional model: one central **fact** table surrounded by **dimensions**.

- **`fct_matches`** — one row per match (the event). Stores team IDs, kickoff time, stage, scores, and derived columns (`winning_team_id`, `total_goals`, `date_key`).
- **`dim_teams`** — one row per team (the descriptive context): name, three-letter code, crest.

Match rows store only team **IDs**; team names are resolved by joining to `dim_teams` at query time. This keeps the fact table lean and the dimensions reusable.

---

## Data quality

Six dbt tests run on every pipeline execution:

- `unique` and `not_null` on `fct_matches.match_id` and `dim_teams.team_id`
- `relationships` (referential integrity) — every `home_team_id` and `away_team_id` in `fct_matches` must exist in `dim_teams`

The pipeline fails loudly if any test fails, so bad data never reaches the dashboard.

---

## Project structure

\`\`\`
worldcup2026-etl/
├── ingestion/
│   ├── extract.py          # E — pull from API, land raw JSON
│   └── load.py             # L — load raw JSON into DuckDB
├── dbt_wc2026/
│   └── models/
│       ├── staging/        # stg_matches, stg_teams (clean + unnest)
│       └── marts/          # fct_matches, dim_teams (star schema) + tests
├── wc2026_pipeline/
│   └── definitions.py      # Dagster assets, job, daily schedule
├── dashboard/
│   └── app.py              # Streamlit dashboard
├── data/                   # raw JSON + warehouse.duckdb (gitignored)
├── .env                    # API key (gitignored)
└── .gitignore
\`\`\`

---

## Running it locally

**Prerequisites:** Python 3.12, a free [football-data.org](https://www.football-data.org/) API key.

\`\`\`bash
# 1. Set up environment
python -m venv .venv
.venv\Scripts\activate
pip install dagster dagster-webserver "dbt-core==1.8.7" "dbt-duckdb==1.8.4" duckdb requests python-dotenv streamlit pandas

# 2. Add your API key
echo "FOOTBALL_API_KEY=your_key_here" > .env

# 3. Run the pipeline manually, step by step
python ingestion/extract.py
python ingestion/load.py
cd dbt_wc2026 && dbt run && dbt test && cd ..

# 4. Or run the whole thing through Dagster
dagster dev -m wc2026_pipeline.definitions

# 5. Launch the dashboard
streamlit run dashboard/app.py
\`\`\`

---

## Design decisions

**ELT, not ETL.** Raw JSON is landed untransformed before any modeling, so transformations can be re-derived without re-hitting the rate-limited API — the raw layer is the source of truth.

**Idempotent ingestion.** Raw files are partitioned by `ingest_date`, and warehouse tables use `CREATE OR REPLACE`. Re-running is always safe — no duplicates, no corruption.

**Late-arriving data.** Pre-tournament, matches return `status = TIMED` with null scores; they become `FINISHED` with scores after kickoff. The models handle both states. Score fields are explicitly cast to integers because JSON APIs deliver untyped values.

**Configurability.** The competition is a single variable (`COMPETITION = "WC"`). The same pipeline points at any competition by changing one line.

**Local-first, cloud-ready.** DuckDB/Dagster/dbt run free locally but mirror production patterns. Scaling up means `land_raw()` writes to S3, the dbt target switches to Snowflake/BigQuery, and Dagster deploys to the cloud.

---

## Possible extensions

- Convert raw JSON to Parquet for a columnar, cheaper-to-query lake
- Add incremental dbt models once match data updates during the tournament
- Stream live match events (Kafka + Flink) during the tournament
- Deploy the dashboard publicly via Streamlit Community Cloud