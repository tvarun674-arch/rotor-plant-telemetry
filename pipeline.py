import os, json, sqlite3, zipfile
from pathlib import Path
import pandas as pd
import numpy as np

root = Path(os.getenv("DATA_DIR", "."))
db = sqlite3.connect("work.sqlite")


def save(df, name):
    df.to_sql(name, db, index=False, if_exists="replace", chunksize=5000)


def sql(query):
    return pd.read_sql_query(query, db)


def publish(frame):
    assert len(frame) and not frame.isna().any().any()
    save(frame, "report")
    Path("report.tmp").write_text(frame.to_json(orient="records", double_precision=3))
    Path("report.tmp").replace("report.json")
    print(frame.shape, frame.head(2))


rng = np.random.default_rng(81)
for machine in range(10):
    n = int(os.getenv("READINGS", "1000000"))
    vibration = rng.gamma(2, 1 + machine / 18, n)
    heat = 62 + vibration * 3 + rng.normal(0, 3, n)
    running = vibration < 7
    good = running & (heat < 79)
    df = pd.DataFrame(
        dict(
            shift=np.arange(n) * 24 // n,
            heat=heat,
            vibration=vibration,
            running=running,
            good=good,
            alarm=(heat > 83) | (vibration > 7),
        )
    )
    frame = df.groupby("shift").agg(
        {
            "heat": "mean",
            "vibration": "max",
            "running": "sum",
            "good": "sum",
            "alarm": "sum",
        }
    )
    frame["samples"] = df.groupby("shift").size()
    frame["machine"] = machine + 1
    frame.reset_index().to_sql(
        "shifts", db, index=False, if_exists="append" if machine else "replace"
    )
# One planned unit per tick, fixed speed while running.
publish(sql("select *,100.0*good/samples oee from shifts"))
