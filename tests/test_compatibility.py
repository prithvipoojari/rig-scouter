"""Check hypothetical combinations without changing any quoted configuration."""

from pathlib import Path

import duckdb
import pytest

from rig_scouter.catalog import load_catalog

FIXTURE = Path(__file__).parent / "fixtures" / "catalog.toml"


@pytest.fixture
def db():
    with duckdb.connect(":memory:") as connection:
        load_catalog(connection, FIXTURE)
        yield connection


def test_socket_check_preserves_laptops_and_requires_an_exact_desktop_board(db):
    db.execute("""
        INSERT INTO processors VALUES
            ('Candidate A', 'spec-sheet', 'AM5'),
            ('Candidate B', 'spec-sheet', 'LGA1851');
        INSERT INTO boards (motherboard, source_id, socket)
            VALUES ('Model X', 'spec-sheet', 'AM5');
    """)
    assert db.execute("SELECT count(*) FROM cpu_socket_checks").fetchone() == (0,)
    db.execute("UPDATE configurations SET system_type = 'desktop', motherboard = 'Model'")
    assert db.execute("SELECT socket_result FROM cpu_socket_checks").fetchall() == [
        ("insufficient_information",), ("insufficient_information",)
    ]
    db.execute("UPDATE configurations SET motherboard = 'Model X'")
    assert db.execute("""
        SELECT candidate_cpu, socket_result, listed_cpu
        FROM cpu_socket_checks ORDER BY candidate_cpu
    """).fetchall() == [
        ("Candidate A", "conditional", "Fixture CPU"),
        ("Candidate B", "incompatible", "Fixture CPU"),
    ]
    assert db.execute("SELECT count(*) FROM offer_history").fetchone() == (1,)


def test_noncanonical_socket_cannot_create_a_false_mismatch(db):
    with pytest.raises(duckdb.ConstraintException):
        db.execute("INSERT INTO processors VALUES ('Candidate', 'spec-sheet', 'LGA 1851')")


@pytest.mark.parametrize(("length", "limit", "margin", "result"), [
    (None, 300, None, "insufficient_information"),
    (300, None, None, "insufficient_information"),
    (300, 299, -1, "incompatible"),
    (300, 300, 0, "conditional"),
    (300, 301, 1, "conditional"),
])
def test_card_length_is_a_one_dimensional_check(db, length, limit, margin, result):
    db.execute("INSERT INTO chassis VALUES ('case', 'Test', 'spec-sheet', ?)", [limit])
    db.execute("""
        INSERT INTO graphics_cards (card, source_id, length_mm)
        VALUES ('Test GPU', 'spec-sheet', ?)
    """, [length])
    assert db.execute("SELECT margin_mm, length_result FROM gpu_length_checks").fetchone() == (
        margin, result
    )


def test_invalid_component_rolls_back_new_market_records(db, tmp_path):
    market = tmp_path / "market.toml"
    market.write_text(FIXTURE.read_text(encoding="utf-8").replace("unit-a", "unit-b")
                      .replace("0007", "0008"), encoding="utf-8")
    parts = tmp_path / "components.toml"
    parts.write_text("""
sources = []
processors = [{cpu = "CPU", source_id = "spec-sheet", socket = "AM5"}]
boards = []
graphics_cards = []
[[chassis]]
case_sku = "test-case"
case_model = "Test"
source_id = "spec-sheet"
max_gpu_length_mm = -1
""", encoding="utf-8")
    with pytest.raises(duckdb.ConstraintException):
        load_catalog(db, market, components=parts)
    assert db.execute("SELECT config_id FROM offer_history").fetchall() == [("unit-a",)]
    assert db.execute("SELECT count(*) FROM processors").fetchone() == (0,)
