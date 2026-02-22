"""Фикстуры для тестов."""

import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def test_db_path():
    """Создание временной БД для тестов."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    # Очистка после тестов
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture(autouse=True)
def use_test_db(monkeypatch, test_db_path):
    """Подмена пути к БД на тестовую."""
    monkeypatch.setattr("app.database.DATABASE_PATH", Path(test_db_path))
