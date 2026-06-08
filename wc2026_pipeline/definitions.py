import os
import sys
import subprocess
from dagster import asset, Definitions, define_asset_job, ScheduleDefinition, AssetExecutionContext

# Make sure Python can find your ingestion scripts
sys.path.append(os.path.abspath("."))

from ingestion.extract import run_extract
from ingestion.load import load_raw_to_duckdb


@asset
def raw_landed(context: AssetExecutionContext):
    """E — pull data from the football API and land raw JSON files."""
    run_extract()
    context.log.info("Raw JSON landed in data/raw.")


@asset(deps=[raw_landed])
def loaded_to_warehouse(context: AssetExecutionContext):
    """L — load the raw JSON files into DuckDB."""
    load_raw_to_duckdb()
    context.log.info("Raw tables loaded into DuckDB.")


@asset(deps=[loaded_to_warehouse])
def dbt_models(context: AssetExecutionContext):
    """T — run and test dbt models to build the star schema."""
    subprocess.run(["dbt", "run"], cwd="dbt_wc2026", check=True)
    subprocess.run(["dbt", "test"], cwd="dbt_wc2026", check=True)
    context.log.info("dbt models built and tested.")


# A job that runs all three assets in order
elt_job = define_asset_job("elt_job", selection="*")

# Run daily at 6 AM (cron syntax). Adjust as you like.
daily_schedule = ScheduleDefinition(job=elt_job, cron_schedule="0 6 * * *")

defs = Definitions(
    assets=[raw_landed, loaded_to_warehouse, dbt_models],
    jobs=[elt_job],
    schedules=[daily_schedule],
)