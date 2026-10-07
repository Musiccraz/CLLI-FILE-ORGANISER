import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from engineer_3.cli import main
from engineer_3.logging_config import LOG_PATH_ENV, get_log_path


@pytest.fixture(autouse=True)
def close_log_handlers() -> Iterator[None]:
    yield
    root = logging.getLogger()
    for handler in root.handlers[:]:
        handler.close()
        root.removeHandler(handler)


def test_missing_source_returns_error(tmp_path: Path) -> None:
    assert main(["--source", str(tmp_path / "nope")]) == 1


def test_log_path_comes_from_env(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    custom = tmp_path / "custom.log"
    monkeypatch.setenv(LOG_PATH_ENV, str(custom))
    assert get_log_path() == custom


def test_dry_run_leaves_files_in_place(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    source = tmp_path / "src"
    source.mkdir()
    (source / "pic.png").write_text("x")
    log_file = tmp_path / "logs" / "run.log"
    monkeypatch.setenv(LOG_PATH_ENV, str(log_file))

    code = main(["--source", str(source), "--dry-run"])

    assert code == 0
    assert (source / "pic.png").exists()
    assert log_file.exists()
    assert "DRY RUN" in capsys.readouterr().out
