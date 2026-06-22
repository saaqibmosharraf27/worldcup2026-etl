import duckdb
import glob

DB_PATH = "data/warehouse.duckdb"


def load_raw_to_duckdb():
    con = duckdb.connect(DB_PATH)
    con.execute("CREATE SCHEMA IF NOT EXISTS raw;")

    for name in ["matches", "standings", "teams"]:
        files = glob.glob(f"data/raw/{name}/**/*.json", recursive=True)
        all_dirs = glob.glob(f"data/raw/{name}/ingest_date=*")
        if not all_dirs:
            print(f"No files found for {name}, skipping.")
            continue
        latest_dir = max(all_dirs)  # picks the most recent date folder
        files = glob.glob(f"{latest_dir}/*.json")
        con.execute(f"""
            CREATE OR REPLACE TABLE raw.{name} AS
            SELECT * FROM read_json_auto({files!r}, union_by_name=true, maximum_object_size=20000000);
        """)
        print(f"Loaded raw.{name}")

    con.close()


if __name__ == "__main__":
    load_raw_to_duckdb()