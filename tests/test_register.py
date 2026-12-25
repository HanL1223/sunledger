import sqlite3
from pathlib import Path

import pytest

from sunledger import register


@pytest.fixture
def con(tmp_path: Path) -> sqlite3.Connection:
    return register.connect(tmp_path / "register.db")


def add(con: sqlite3.Connection, owner: str, site: str = "home", on: str = "2026-12-08", in_dataset: bool = True) -> str:
    entry = register.Entry(in_dataset, "home", "VIC", "Brand", "Model", 2026, "installer", 13.5, 0, 11, 0.2, 0.81, "short", True, 1, [])
    return register.add(con, entry, owner, site, on)


def test_names_are_not_stored(con: sqlite3.Connection) -> None:
    add(con, "Jane Citizen", "12 Sample Street")
    stored = str(con.execute("select * from records").fetchall()).lower()
    assert "jane" not in stored
    assert "sample street" not in stored


def test_group_results_need_ten_different_owners(con: sqlite3.Connection) -> None:
    for n in range(12):
        add(con, "One owner", f"site {n}")
    assert register.dataset(con) == ([], 12)
    for n in range(9):
        add(con, f"Owner {n}")
    rows, held_back = register.dataset(con)
    assert (len(rows), held_back) == (1, 0)


def test_group_results_need_their_own_yes(con: sqlite3.Connection) -> None:
    for n in range(10):
        add(con, f"Owner {n}", in_dataset=False)
    assert register.dataset(con) == ([], 0)


def test_withdraw_deletes_the_site_and_blocks_it(con: sqlite3.Connection) -> None:
    receipt = add(con, "Owner")
    add(con, "Owner", on="2027-12-08")
    assert register.withdraw(con, receipt) == 2
    with pytest.raises(ValueError, match="withdrew"):
        add(con, "Owner", on="2028-12-08")


def test_withdrawn_text_leaves_the_file(tmp_path: Path) -> None:
    con = register.connect(tmp_path / "register.db")
    receipt = add(con, "Owner")
    register.withdraw(con, receipt)
    con.close()
    assert receipt.encode() not in (tmp_path / "register.db").read_bytes()


def test_the_wrong_key_does_not_open(tmp_path: Path) -> None:
    register.connect(tmp_path / "register.db").close()
    (tmp_path / "register.key").write_text("another key")
    with pytest.raises(ValueError, match="Wrong key"):
        register.connect(tmp_path / "register.db")


def test_a_register_without_its_key_does_not_open(tmp_path: Path) -> None:
    register.connect(tmp_path / "register.db").close()
    (tmp_path / "register.key").unlink()
    with pytest.raises(ValueError, match="key file is missing"):
        register.connect(tmp_path / "register.db")
