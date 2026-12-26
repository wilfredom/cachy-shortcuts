"""What has the keyboard, as a panel says it itself (context.py)."""

import os

import pytest

from cachy_shortcuts import cheatsheets, context


@pytest.fixture
def announce(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))

    def write(text):
        file = tmp_path / "cachy-shortcuts" / "context"
        file.parent.mkdir(exist_ok=True)
        file.write_text(text, encoding="utf-8")

    return write


def test_nothing_is_announced(announce):
    assert context.announced() is None


def test_a_live_program_is_named(announce):
    announce(f"cachy-tower {os.getpid()}\n")
    assert context.announced() == "cachy-tower"


@pytest.mark.parametrize(
    "text", ["", "cachy-tower", "cachy-tower x", "a b c", "cachy-tower 4194999", "cachy-tower 0", "cachy-tower -1", "a 99999999999999999999"]
)
def test_a_line_without_a_live_process_does_not_count(announce, text):
    announce(text)
    assert context.announced() is None


def test_without_a_runtime_dir(monkeypatch):
    monkeypatch.delenv("XDG_RUNTIME_DIR", raising=False)
    assert context.announced() is None


def test_the_tower_has_a_pack_and_each_key_in_it_is_read():
    pack = next(p for p in cheatsheets.available_packs() if p.name == "Cachy tower")
    entries = cheatsheets.load_for("cachy-tower")
    assert len(entries) == len(pack.entries) > 20
    assert len({s.chord for s in entries}) == len(entries)
