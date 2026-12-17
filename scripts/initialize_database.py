import sqlite3
from src.database import build
from src.config import DB

if __name__ == "__main__":
    DB.parent.mkdir(exist_ok=True)
    source = build()
    with sqlite3.connect(DB) as target:
        source.backup(target)
    print(DB.name, "generated and validated")
