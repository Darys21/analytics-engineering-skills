#!/usr/bin/env python3
"""Generate the deterministic synthetic source data for this example.

All names are fictional. The seed is fixed so the committed CSV files are
byte-for-byte reproducible: ``python3 generate_data.py`` rewrites ``data/``
with identical content. Five deliberately dirty movement rows are appended
(exact duplicate, orphan station key, orphan locomotive key, negative delay,
invalid date) so the pipeline can demonstrate quarantine.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
SEED = 42

STATIONS = [
    ("ST01", "Port-Azur", "Coastal"),
    ("ST02", "Valmont", "Central"),
    ("ST03", "Riveclaire", "Central"),
    ("ST04", "Montferrat", "Highland"),
    ("ST05", "Bois-Joli", "Forest"),
    ("ST06", "Cap-Lumiere", "Coastal"),
]

LOCOMOTIVES = [
    ("ENG-101", "diesel", "Port-Azur depot"),
    ("ENG-102", "diesel", "Port-Azur depot"),
    ("ENG-103", "electric", "Valmont depot"),
    ("ENG-104", "electric", "Valmont depot"),
    ("ENG-105", "diesel", "Montferrat depot"),
    ("ENG-106", "hybrid", "Montferrat depot"),
    ("ENG-107", "electric", "Cap-Lumiere depot"),
    ("ENG-108", "hybrid", "Cap-Lumiere depot"),
]

CAUSES = [
    ("NONE", "No delay cause recorded"),
    ("INFRA", "Infrastructure / track works"),
    ("TRACTION", "Locomotive or traction failure"),
    ("SIGNAL", "Signalling incident"),
    ("WEATHER", "Weather conditions"),
    ("CREW", "Crew availability"),
]

DELAY_CAUSES = ["INFRA", "TRACTION", "SIGNAL", "WEATHER", "CREW"]


def write_csv(name, header, rows):
    path = DATA_DIR / name
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    return path


def build_movements():
    rng = random.Random(SEED)
    start = date(2026, 1, 5)
    rows = []
    movement_id = 1
    for day_offset in range(8):  # 2026-01-05 .. 2026-01-12
        service_date = start + timedelta(days=day_offset)
        for slot in range(9):  # 9 movements per day, 72 valid rows
            station = STATIONS[rng.randrange(len(STATIONS))][0]
            locomotive = LOCOMOTIVES[rng.randrange(len(LOCOMOTIVES))][0]
            roll = rng.random()
            if roll < 0.55:
                delay = rng.randint(0, 5)
                cause = "NONE"
            elif roll < 0.85:
                delay = rng.randint(6, 25)
                cause = DELAY_CAUSES[rng.randrange(len(DELAY_CAUSES))]
            else:
                delay = rng.randint(26, 75)
                cause = DELAY_CAUSES[rng.randrange(len(DELAY_CAUSES))]
            rows.append(
                [
                    f"MVT-{movement_id:04d}",
                    f"TRN-{100 + slot}",
                    service_date.isoformat(),
                    station,
                    locomotive,
                    delay,
                    cause,
                ]
            )
            movement_id += 1

    dirty = [
        list(rows[0]),  # exact duplicate of MVT-0001
        ["MVT-9001", "TRN-100", "2026-01-06", "ST99", "ENG-101", 12, "INFRA"],
        ["MVT-9002", "TRN-101", "2026-01-07", "ST02", "ENG-999", 8, "TRACTION"],
        ["MVT-9003", "TRN-102", "2026-01-08", "ST03", "ENG-103", -15, "NONE"],
        ["MVT-9004", "TRN-103", "2026-13-40", "ST04", "ENG-104", 20, "SIGNAL"],
    ]
    return rows + dirty


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    write_csv("stations.csv", ["station_code", "station_name", "region"], STATIONS)
    write_csv(
        "locomotives.csv",
        ["locomotive_id", "traction_type", "home_depot"],
        LOCOMOTIVES,
    )
    write_csv("delay_causes.csv", ["cause_code", "cause_label"], CAUSES)
    movements = build_movements()
    write_csv(
        "train_movements.csv",
        [
            "movement_id",
            "train_no",
            "service_date",
            "station_code",
            "locomotive_id",
            "delay_minutes",
            "cause_code",
        ],
        movements,
    )
    print(f"Wrote {len(movements)} movement rows (72 valid + 5 dirty) to {DATA_DIR}")


if __name__ == "__main__":
    main()
