with raw as (
    select * from raw.teams
),

unnested as (
    select unnest(teams) as t
    from raw
)

select
    t.id     as team_id,
    t.name   as team_name,
    t.tla    as team_code,
    t.crest  as crest_url
from unnested