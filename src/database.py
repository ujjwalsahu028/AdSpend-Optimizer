import sqlite3
import pandas as pd
from .config import ROOT
from .data_generation import generate


def build():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript((ROOT / "sql/schema.sql").read_text())
    with db:
        for table, frame in generate().items():
            params = ",".join("?" for _ in frame.columns)
            db.executemany(
                f"INSERT INTO {table} VALUES ({params})",
                frame.itertuples(index=False, name=None),
            )
    from .data_validation import validate

    validate(db)
    return db


def query(db, name="facts", margin=0.4):
    sql = (
        "SELECT * FROM facts"
        if name == "facts"
        else (ROOT / "sql" / (name + ".sql")).read_text()
    )
    return pd.read_sql_query(sql, db, params={"margin": margin})
