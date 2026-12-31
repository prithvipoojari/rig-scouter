"""All test mutations use a separate, explicitly synthetic catalog."""

from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

import duckdb
import pytest

from rig_scouter.catalog import load_catalog

FIXTURE = (Path(__file__).parent / "fixtures" / "catalog.toml").read_text(encoding="utf-8")


@pytest.fixture
def db():
    with duckdb.connect(":memory:") as connection:
        yield connection


@pytest.fixture
def batch(tmp_path):
    path = tmp_path / "test.toml"
    path.write_text(FIXTURE, encoding="utf-8")
    return path


def test_reviewed_catalog_replays_after_reopening(tmp_path):
    path = str(tmp_path / "catalog.duckdb")
    with duckdb.connect(path) as db:
        counts = load_catalog(db)
        assert all(count > 0 for count in counts.values())
    with duckdb.connect(path) as db:
        assert load_catalog(db) == {"sources": 0, "configurations": 0, "offers": 0}
        assert db.execute("SELECT count(*) FROM offer_history").fetchone() == (counts["offers"],)


def test_public_register_has_attributed_sources_outside_fixture_domain(db):
    load_catalog(db)
    sources = db.execute("SELECT publisher, accessed_on, url FROM sources").fetchall()
    assert sources
    for publisher, accessed_on, url in sources:
        assert publisher.strip() and isinstance(accessed_on, date)
        assert not urlsplit(url).hostname.endswith(".invalid")


def test_history_uses_offer_date_and_preserves_configuration(db, batch):
    load_catalog(db, batch)
    updated = (FIXTURE.replace("store-01", "store-02")
               .replace("2026-01-02", "2026-01-03")
               .replace("10001", "9999"))
    batch.write_text(updated, encoding="utf-8")
    assert load_catalog(db, batch) == {"sources": 1, "configurations": 0, "offers": 1}
    assert db.execute("""
        SELECT captured_on, sku, price_cents, spec_source_id
        FROM offer_history ORDER BY captured_on
    """).fetchall() == [
        (date(2026, 1, 2), "0007", 10001, "spec-sheet"),
        (date(2026, 1, 3), "0007", 9999, "spec-sheet"),
    ]
    assert db.execute("SELECT gpu, psu_watts FROM configurations").fetchone() == (
        "Fixture Laptop GPU", None
    )


def test_same_day_different_terms_do_not_replace_standalone_price(db, batch):
    load_catalog(db, batch)
    member = FIXTURE.replace("standalone", "membership").replace("10001", "9000")
    batch.write_text(member, encoding="utf-8")
    load_catalog(db, batch)
    assert db.execute("SELECT terms, price_cents FROM offers ORDER BY terms").fetchall() == [
        ("membership", 9000), ("standalone", 10001)
    ]


def test_revised_build_does_not_change_previously_quoted_specs(db, batch):
    load_catalog(db, batch)
    revision = (FIXTURE.replace("unit-a", "unit-b")
                .replace("revision = 1", "revision = 2")
                .replace("ram_gb = 16", "ram_gb = 32")
                .replace("store-01", "store-02")
                .replace("2026-01-02", "2026-01-03"))
    batch.write_text(revision, encoding="utf-8")
    assert load_catalog(db, batch) == {"sources": 1, "configurations": 1, "offers": 1}
    assert db.execute("""
        SELECT h.sku, h.revision, c.ram_gb
        FROM offer_history h JOIN configurations c USING (config_id)
        ORDER BY h.captured_on
    """).fetchall() == [("0007", 1, 16), ("0007", 2, 32)]


def test_duplicate_within_one_batch_is_counted_once(db, batch):
    batch.write_text(FIXTURE + "\n" + FIXTURE, encoding="utf-8")
    assert load_catalog(db, batch) == {"sources": 2, "configurations": 1, "offers": 1}


def test_conflict_rolls_back_even_valid_new_rows(db, batch):
    load_catalog(db, batch)
    extra_source = """
[[sources]]
source_id = "additional"
publisher = "Fixture Shop"
url = "https://fixture.invalid/extra"
accessed_on = 2026-01-03
"""
    batch.write_text(extra_source + FIXTURE.replace("10001", "9999"), encoding="utf-8")
    with pytest.raises(ValueError, match="Conflicting offers"):
        load_catalog(db, batch)
    assert db.execute("SELECT count(*) FROM sources").fetchone() == (2,)
    assert db.execute("SELECT price_cents FROM offers").fetchall() == [(10001,)]


@pytest.mark.parametrize(("before", "after", "error"), [
    ('"Fixture CPU"', '"Different CPU"', ValueError),
    ('"unit-a"', '"duplicate-config-id"', duckdb.ConstraintException),
    ('"store-01"', '"duplicate-source-id"', duckdb.ConstraintException),
])
def test_conflicting_or_relabelled_records(db, batch, before, after, error):
    load_catalog(db, batch)
    batch.write_text(FIXTURE.replace(before, after), encoding="utf-8")
    with pytest.raises(error):
        load_catalog(db, batch)


@pytest.mark.parametrize(("before", "after", "error"), [
    ('"0007"', '7', ValueError),
    ('"Fixture CPU"', '"  "', ValueError),
    ('"https://fixture.invalid/store"', '"file:///local"', ValueError),
    ('"https://fixture.invalid/store"', '"https://fixture.invalid/store#abc"', ValueError),
    ('"https://fixture.invalid/store"', '"https://fixture.invalid/store?token=x"', ValueError),
    ('"https://fixture.invalid/store"', '"https://127.0.0.1/store"', ValueError),
    ('"https://fixture.invalid/store"', '"https://user@fixture.invalid/store"', ValueError),
    ('2026-01-02', '"2026-01-02"', ValueError),
    ('accessed_on = 2026-01-02', '', duckdb.ConstraintException),
    ('publisher = "Fixture Shop"', '', duckdb.ConstraintException),
    ('price_cents = 10001', 'price_cents = 0', duckdb.ConstraintException),
    ('price_cents = 10001', 'price_cents = 100.01', ValueError),
    ('price_cents = 10001', 'price_cents = 13000', duckdb.ConstraintException),
    ('"USD"', '"usd"', duckdb.ConstraintException),
    ('"USD"', '"JPY"', duckdb.ConstraintException),
    ('ram_gb = 16', 'ram_gb = -1', duckdb.ConstraintException),
    ('ram_gb = 16', 'ram_mb = 16', ValueError),
])
def test_invalid_first_capture(db, batch, before, after, error):
    batch.write_text(FIXTURE.replace(before, after), encoding="utf-8")
    with pytest.raises(error):
        load_catalog(db, batch)


@pytest.mark.parametrize("field", ["source_id", "config_id"])
def test_orphan_offer_is_rejected(db, batch, field):
    header, offer = FIXTURE.split("[[offers]]")
    offer = offer.replace(f'{field} = "', f'{field} = "missing-')
    batch.write_text(header + "[[offers]]" + offer, encoding="utf-8")
    with pytest.raises(duckdb.ConstraintException, match="foreign key"):
        load_catalog(db, batch)
