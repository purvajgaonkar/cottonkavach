"""
Minimal schema upgrades for existing databases.

`Base.metadata.create_all` creates missing tables but never adds columns to
a table that already exists. This adds any model column that is missing from
its table (as a nullable column), which covers the additive changes this
prototype needs. Switch to Alembic before production.
"""
from sqlalchemy import inspect, text


def add_missing_columns(engine, base) -> list[str]:
    added = []
    inspector = inspect(engine)

    with engine.begin() as conn:
        for table in base.metadata.sorted_tables:
            if not inspector.has_table(table.name):
                continue
            existing = {col["name"] for col in inspector.get_columns(table.name)}
            for column in table.columns:
                if column.name in existing:
                    continue
                col_type = column.type.compile(dialect=engine.dialect)
                conn.execute(text(f'ALTER TABLE "{table.name}" ADD COLUMN "{column.name}" {col_type}'))
                added.append(f"{table.name}.{column.name}")

    return added
