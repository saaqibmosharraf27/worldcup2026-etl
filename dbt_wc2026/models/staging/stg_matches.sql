with raw as (
    select * from raw.matches
),

unnested as (
    select unnest(matches) as m
    from raw
)

select
    m.id                                 as match_id,
    m.utcDate                            as kickoff_utc,
    m.status                             as status,
    m.matchday                           as matchday,
    m.stage                              as stage,
    m.homeTeam.id                        as home_team_id,
    m.homeTeam.name                      as home_team_name,
    m.awayTeam.id                        as away_team_id,
    m.awayTeam.name                      as away_team_name,
    cast(m.score.fullTime.home as integer)   as home_goals,
    cast(m.score.fullTime.away as integer)   as away_goals,
    m.score.winner                       as winner
from unnested