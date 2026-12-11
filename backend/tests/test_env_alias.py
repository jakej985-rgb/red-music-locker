"""Tests for the env_alias() helper in ytm_service.config."""

from ytm_service.config import env_alias

NEW = "RED_MUSIC_LOCKER_EXAMPLE"
OLD = "YTM_SYNC_EXAMPLE"


def test_new_name_wins_when_both_are_set(monkeypatch):
    monkeypatch.setenv(NEW, "new-value")
    monkeypatch.setenv(OLD, "old-value")
    assert env_alias("EXAMPLE") == "new-value"


def test_falls_back_to_old_name(monkeypatch):
    monkeypatch.delenv(NEW, raising=False)
    monkeypatch.setenv(OLD, "old-value")
    assert env_alias("EXAMPLE") == "old-value"


def test_blank_new_name_is_skipped(monkeypatch):
    monkeypatch.setenv(NEW, "   ")
    monkeypatch.setenv(OLD, "old-value")
    assert env_alias("EXAMPLE") == "old-value"
