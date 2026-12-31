from datetime import date

import duckdb


def test_parquet_round_trip(tmp_path):
    """Check the local storage toolchain with one synthetic observation."""
    path = str(tmp_path / "synthetic.parquet")
    observation = ("0007", date(2026, 1, 1), 0)
    with duckdb.connect(":memory:") as db:
        db.values(list(observation)).write_parquet(path)
        assert db.read_parquet(path).fetchall() == [observation]
