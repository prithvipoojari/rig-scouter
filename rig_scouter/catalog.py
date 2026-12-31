"""Import the reviewed market catalog into local DuckDB storage."""

import re
import tomllib
from datetime import date
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "market.toml"
COMPONENTS = ROOT / "catalog" / "components.toml"
SCHEMA = ROOT / "sql" / "catalog.sql"
DATABASE = ROOT / "data" / "rig_scouter.duckdb"

# Parent records must exist before their dependents. Only these identifiers
# are used to build SQL. Values from the catalog are always parameters.
KEYS = {
    "sources": ("source_id",),
    "configurations": ("config_id",),
    "offers": ("source_id", "config_id", "seller", "market", "currency", "terms"),
    "processors": ("cpu",),
    "boards": ("motherboard",),
    "graphics_cards": ("card",),
    "chassis": ("case_sku",),
}


def validate_value(column, sql_type, value):
    """Reject implicit DuckDB conversions such as fractional cents or numeric SKUs."""
    if sql_type == "VARCHAR":
        if not isinstance(value, str) or not value or value != value.strip():
            raise ValueError(f"{column} must be non-empty, trimmed text")
        if column == "url":
            # Accept plain product-page permalinks. Never store query tokens.
            if not re.fullmatch(r"https://(?:[a-z0-9-]+\.)+[a-z]{2,}/[^?#\s\\]*", value):
                raise ValueError("Expected an HTTPS permalink without credentials, query or fragment")
    elif sql_type == "DATE":
        if type(value) is not date:
            raise ValueError(f"{column} must be a TOML date")
    elif sql_type in ("INTEGER", "BIGINT"):
        if type(value) is not int:
            raise ValueError(f"{column} must be an integer")
    else:
        raise ValueError(f"Unsupported column type for {column}")


def import_table(db, table, records):
    """Skip exact replays and reject edits to a previously observed identity."""
    if not isinstance(records, list):
        raise ValueError(f"Expected an array of {table}")
    keys = KEYS[table]
    schema = db.execute(f"SELECT * FROM {table} LIMIT 0").description
    columns = {field[0]: str(field[1]) for field in schema}
    where = " AND ".join(f"{key} = ?" for key in keys)
    placeholders = ", ".join("?" for _ in columns)
    inserted = 0
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict) or record.keys() - columns.keys():
            raise ValueError(f"Invalid {table} record or unknown field at row {index}")
        for name, value in record.items():
            validate_value(name, columns[name], value)

        identity = [record.get(key) for key in keys]
        values = tuple(record.get(name) for name in columns)
        existing = db.execute(f"SELECT * FROM {table} WHERE {where}", identity).fetchone()
        if existing is None:
            db.execute(f"INSERT INTO {table} VALUES ({placeholders})", values)
            inserted += 1
        elif existing != values:
            raise ValueError(f"Conflicting {table} record at row {index} for {identity}")
    return inserted


def read_batch(path, tables):
    with path.open("rb") as stream:
        batch = tomllib.load(stream)
    if batch.keys() != tables or not isinstance(batch["sources"], list):
        raise ValueError(f"Invalid sections in {path.name}. Expected {sorted(tables)}")
    return batch


def load_catalog(db, path=None, *, components=None):
    """Load both reviewed files atomically. Custom markets opt into part data."""
    if path is None:
        path = CATALOG
        components = components or COMPONENTS
    batch = read_batch(path, {"sources", "configurations", "offers"})
    if components is not None:
        parts = read_batch(components, {"sources", "processors", "boards", "graphics_cards", "chassis"})
        batch["sources"].extend(parts.pop("sources"))
        batch.update(parts)

    db.begin()
    try:
        db.execute(SCHEMA.read_text(encoding="utf-8"))
        counts = {table: import_table(db, table, batch[table]) for table in KEYS if table in batch}
        db.commit()
    except Exception:
        db.rollback()
        raise
    return counts


if __name__ == "__main__":
    DATABASE.parent.mkdir(exist_ok=True)
    with duckdb.connect(str(DATABASE)) as connection:
        print("Inserted", load_catalog(connection))
