"""Configuracion de pytest para el GameDev Agent Kit."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def pytest_addoption(parser):
    parser.addoption("--part", help="run one share of the tests: 2/3 is the second of three")


def pytest_configure(config):
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "asyncio: mark test as async")


def pytest_collection_modifyitems(config, items):
    for item in items:
        if "master_graph" in getattr(item, "fixturenames", []) or "orchestrator" in getattr(
            item, "fixturenames", []
        ):
            item.add_marker(pytest.mark.integration)
    if part := config.getoption("--part"):
        number, _, of = part.partition("/")
        if not 1 <= int(number) <= int(of):
            raise pytest.UsageError(f"--part {part}: write it as 1/3, 2/3 or 3/3")
        items[:] = items[int(number) - 1 :: int(of)]
