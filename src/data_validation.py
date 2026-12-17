def validate(db):
    checks = {
        "foreign keys": "PRAGMA foreign_key_check",
        "ledger": "SELECT 1 FROM facts JOIN campaigns USING(campaign_id) WHERE conversions<>purchases OR day NOT BETWEEN start_date AND end_date OR spend_cents>daily_cap_cents",
        "acquisition": "SELECT 1 FROM customers c WHERE first_order_id IS NOT (SELECT min(order_id) FROM orders o WHERE c.customer_id=o.customer_id)",
        "coverage": "SELECT 1 FROM campaigns LEFT JOIN daily_performance USING(campaign_id) GROUP BY campaign_id HAVING count(day)<>1+julianday(end_date)-julianday(start_date)",
    }
    for label, sql in checks.items():
        if db.execute(sql).fetchone():
            raise ValueError(f"Failed {label} validation")
    if (
        db.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
        or not db.execute("SELECT count(*) FROM facts").fetchone()[0]
    ):
        raise ValueError("Invalid or empty database")
    return list(checks) + ["SQLite integrity"]
