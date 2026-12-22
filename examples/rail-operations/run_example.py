#!/usr/bin/env python3
"""Run the rail-operations example end to end (Python stdlib only).

Loads the synthetic CSV sources into SQLite, executes the SQL models in
``sql/`` (staging + quarantine, dimensions, fact, KPIs), then proves the
mart reconciles with the source before printing the KPIs:

- source movement rows = fact rows + quarantine rows
- sum of delay_minutes over valid staging rows = sum over the fact
- every quarantine row carries a reason

Exit code is non-zero if any reconciliation check fails, so this script
can gate CI. Usage: ``python3 run_example.py``
"""

import csv
import sqlite3
import sys
from pathlib import Path

EXAMPLE_DIR = Path(__file__).resolve().parent
DATA_DIR = EXAMPLE_DIR / "data"
SQL_DIR = EXAMPLE_DIR / "sql"

RAW_TABLES = {
    "raw_stations": "stations.csv",
    "raw_locomotives": "locomotives.csv",
    "raw_delay_causes": "delay_causes.csv",
    "raw_train_movements": "train_movements.csv",
}

SQL_FILES = ["01_staging.sql", "02_dimensions.sql", "03_fact.sql", "04_kpis.sql"]


def load_csv(conn, table, filename):
    with (DATA_DIR / filename).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    header, data = rows[0], rows[1:]
    columns = ", ".join(f'"{name}" text' for name in header)
    conn.execute(f"create table {table} ({columns})")
    placeholders = ", ".join("?" for _ in header)
    conn.executemany(f"insert into {table} values ({placeholders})", data)
    return len(data)


def build_database():
    """Build the whole mart in memory; return (connection, source_counts)."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    source_counts = {
        table: load_csv(conn, table, filename)
        for table, filename in RAW_TABLES.items()
    }
    for sql_file in SQL_FILES:
        conn.executescript((SQL_DIR / sql_file).read_text(encoding="utf-8"))
    return conn, source_counts


def scalar(conn, query):
    return conn.execute(query).fetchone()[0]


def reconcile(conn, source_counts):
    """Return a list of (check_name, expected, actual) reconciliation rows."""
    source_rows = source_counts["raw_train_movements"]
    fact_rows = scalar(conn, "select count(*) from fact_train_movement")
    quarantine_rows = scalar(
        conn, "select count(*) from quarantine_train_movements"
    )
    staging_delay = scalar(
        conn, "select coalesce(sum(delay_minutes), 0) from stg_train_movements"
    )
    fact_delay = scalar(
        conn, "select coalesce(sum(delay_minutes), 0) from fact_train_movement"
    )
    reasonless = scalar(
        conn,
        "select count(*) from quarantine_train_movements "
        "where quarantine_reason is null",
    )
    orphan_fact_rows = scalar(
        conn,
        "select count(*) from fact_train_movement as fact "
        "left join dim_station as station "
        "on station.station_code = fact.station_code "
        "left join dim_locomotive as locomotive "
        "on locomotive.locomotive_id = fact.locomotive_id "
        "left join dim_delay_cause as cause "
        "on cause.cause_code = fact.cause_code "
        "left join dim_date on dim_date.date_key = fact.date_key "
        "where station.station_code is null "
        "or locomotive.locomotive_id is null "
        "or cause.cause_code is null "
        "or dim_date.date_key is null",
    )
    return [
        ("source rows = fact rows + quarantine rows",
         source_rows, fact_rows + quarantine_rows),
        ("valid delay minutes: staging = fact", staging_delay, fact_delay),
        ("quarantine rows without a reason", 0, reasonless),
        ("fact rows with an orphan dimension key", 0, orphan_fact_rows),
    ]


def collect_results(conn, source_counts):
    kpi = dict(conn.execute("select * from kpi_summary").fetchone())
    by_cause = [
        dict(row)
        for row in conn.execute(
            "select * from kpi_delay_by_cause order by delay_minutes desc"
        )
    ]
    quarantine = [
        dict(row)
        for row in conn.execute(
            "select movement_id, quarantine_reason "
            "from quarantine_train_movements order by movement_id"
        )
    ]
    return {
        "source_counts": source_counts,
        "reconciliation": reconcile(conn, source_counts),
        "kpi": kpi,
        "delay_by_cause": by_cause,
        "quarantine": quarantine,
    }


def main():
    conn, source_counts = build_database()
    results = collect_results(conn, source_counts)
    kpi = results["kpi"]

    print("Rail operations example (synthetic data, fictional names)")
    print("=" * 62)
    print(
        "Source rows loaded: "
        + ", ".join(
            f"{table}={count}" for table, count in source_counts.items()
        )
    )
    print(
        f"Quarantine: {len(results['quarantine'])} row(s) rejected with reason:"
    )
    for row in results["quarantine"]:
        print(f"  - {row['movement_id']}: {row['quarantine_reason']}")

    print("\nReconciliation (source <-> mart), difference must be 0:")
    failed = False
    for name, expected, actual in results["reconciliation"]:
        status = "OK " if expected == actual else "FAIL"
        failed = failed or expected != actual
        print(
            f"  [{status}] {name}: expected {expected}, "
            f"actual {actual}, diff {actual - expected}"
        )
    if failed:
        print("\nRECONCILIATION FAILED - KPIs not trustworthy, aborting.")
        return 1

    print("\nKPIs (valid movements only, on-time = delay <= 5 min):")
    print(f"  Valid movements      : {kpi['valid_movements']}")
    print(f"  Total delay minutes  : {kpi['total_delay_minutes']}")
    print(f"  Average delay (min)  : {kpi['avg_delay_minutes']}")
    print(
        f"  On-time movements    : {kpi['on_time_movements']} "
        f"({kpi['on_time_pct']}%)"
    )
    print(f"  Worst delay (min)    : {kpi['max_delay_minutes']}")
    print("\nDelay minutes by cause:")
    for row in results["delay_by_cause"]:
        print(
            f"  {row['cause_code']:<9} {row['movements']:>3} movements  "
            f"{row['delay_minutes']:>4} min  ({row['delay_share_pct']}%)"
        )
    print("\nReconciliation passed: source and mart agree exactly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
