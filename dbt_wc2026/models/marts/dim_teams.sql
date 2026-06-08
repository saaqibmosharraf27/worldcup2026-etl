select distinct
    team_id,
    team_name,
    team_code,
    crest_url
from {{ ref('stg_teams') }}