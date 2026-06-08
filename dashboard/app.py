import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(page_title="World Cup 2026 Analytics", layout="wide")
st.title("⚽ World Cup 2026 — Match Analytics")
st.caption("Data pipeline: football-data.org API → DuckDB → dbt star schema → Streamlit")

# Connect read-only so the dashboard never locks the database
con = duckdb.connect("data/warehouse.duckdb", read_only=True)

matches = con.execute("""
    select
        f.kickoff_utc,
        f.stage,
        f.status,
        h.team_name as home_team,
        f.home_goals,
        a.team_name as away_team,
        f.away_goals,
        f.total_goals
    from main.fct_matches f
    left join main.dim_teams h on f.home_team_id = h.team_id
    left join main.dim_teams a on f.away_team_id = a.team_id
    order by f.kickoff_utc
""").df()

teams = con.execute("select * from main.dim_teams order by team_name").df()
con.close()

# Top summary metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total matches", len(matches))
col2.metric("Teams", len(teams))
col3.metric("Matches played", int((matches.status == "FINISHED").sum()))
col4.metric("Goals scored", int(matches.total_goals.fillna(0).sum()))

# Fixtures / results table
st.subheader("Fixtures & Results")
st.dataframe(matches, use_container_width=True, hide_index=True)

# Matches per stage
st.subheader("Matches by stage")
st.bar_chart(matches.groupby("stage").size())

# Qualified teams
st.subheader("Qualified teams")
st.dataframe(teams[["team_name", "team_code"]], use_container_width=True, hide_index=True)