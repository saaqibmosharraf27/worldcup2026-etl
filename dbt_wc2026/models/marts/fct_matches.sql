select
    match_id,
    kickoff_utc,
    cast(kickoff_utc as date)            as date_key,
    status,
    matchday,
    stage,
    home_team_id,
    away_team_id,
    home_goals,
    away_goals,
    winner,
    case
        when status = 'FINISHED' and home_goals > away_goals then home_team_id
        when status = 'FINISHED' and away_goals > home_goals then away_team_id
        else null
    end as winning_team_id,
    coalesce(home_goals, 0) + coalesce(away_goals, 0)  as total_goals
from {{ ref('stg_matches') }}