import logging
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import pytest

from engineer_3.cli import build_parser, main
from engineer_3.logging_config import DEFAULT_LOG_PATH, LOG_PATH_ENV, get_log_path


@pytest.fixture(autouse=True)
def isolate_logging(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Send logs to a temp file and release it after each test."""
    monkeypatch.setenv(LOG_PATH_ENV, str(tmp_path / "logs" / "run.log"))
    yield
    root = logging.getLogger()
    for handler in root.handlers[:]:
        handler.close()
        root.removeHandler(handler)


def make_source(tmp_path: Path, names: list[str]) -> Path:
    source = tmp_path / "src"
    source.mkdir()
    for name in names:
        (source / name).write_text("x")
    return source


# --- bad input -------------------------------------------------------------


def test_missing_source_folder_returns_error(tmp_path: Path) -> None:
    assert main(["--source", str(tmp_path / "nope")]) == 1


def test_missing_source_flag_exits_with_2() -> None:
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2


def test_help_exits_cleanly(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    output = capsys.readouterr().out
    assert exc.value.code == 0
    assert "--source" in output
    assert "--dry-run" in output


def test_invalid_workers_value_exits_with_2(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--source", str(tmp_path), "--workers", "abc"])
    assert exc.value.code == 2


# --- parser ----------------------------------------------------------------


def test_parser_defaults() -> None:
    args = build_parser().parse_args(["--source", "x"])
    assert args.dest is None
    assert args.types is None
    assert args.dry_run is False
    assert args.copy is False
    assert args.workers == 4


def test_parser_short_flags_and_multiple_types() -> None:
    args = build_parser().parse_args(
        ["-s", "x", "-d", "y", "-t", "images", "documents"]
    )
    assert args.source == Path("x")
    assert args.dest == Path("y")
    assert args.types == ["images", "documents"]


# --- real runs -------------------------------------------------------------


def test_dry_run_leaves_files_in_place(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = make_source(tmp_path, ["pic.png"])

    code = main(["--source", str(source), "--dry-run"])

    assert code == 0
    assert (source / "pic.png").exists()
    assert not (source / "images").exists()
    assert "DRY RUN" in capsys.readouterr().out


def test_live_run_moves_files_into_category_folders(tmp_path: Path) -> None:
    source = make_source(tmp_path, ["a.png", "b.md"])

    code = main(["--source", str(source)])

    assert code == 0
    assert (source / "images" / "a.png").exists()
    assert (source / "documents" / "b.md").exists()
    assert not (source / "a.png").exists()


def test_dest_flag_sends_files_to_another_folder(tmp_path: Path) -> None:
    source = make_source(tmp_path, ["a.png"])
    dest = tmp_path / "out"

    main(["--source", str(source), "--dest", str(dest)])

    assert (dest / "images" / "a.png").exists()
    assert not (source / "a.png").exists()


def test_copy_flag_keeps_the_originals(tmp_path: Path) -> None:
    source = make_source(tmp_path, ["a.png"])

    main(["--source", str(source), "--copy"])

    assert (source / "a.png").exists()
    assert (source / "images" / "a.png").exists()


# --- filters ---------------------------------------------------------------


def test_type_filter_moves_only_selected_category(tmp_path: Path) -> None:
    source = make_source(tmp_path, ["a.png", "b.md", "c.mp3"])

    main(["--source", str(source), "--type", "images"])

    assert (source / "images" / "a.png").exists()
    assert (source / "b.md").exists()
    assert (source / "c.mp3").exists()


def test_multiple_types_filter(tmp_path: Path) -> None:
    source = make_source(tmp_path, ["a.png", "b.md", "c.mp3"])

    main(["--source", str(source), "--type", "images", "documents"])

    assert (source / "images" / "a.png").exists()
    assert (source / "documents" / "b.md").exists()
    assert (source / "c.mp3").exists()


# --- edge cases ------------------------------------------------------------


def test_empty_folder_reports_zero_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "src"
    source.mkdir()

    code = main(["--source", str(source)])

    assert code == 0
    assert "Scanned: 0" in capsys.readouterr().out


def test_failed_move_returns_exit_code_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = make_source(tmp_path, ["a.png"])

    with patch(
        "engineer_3.organiser.shutil.move", side_effect=PermissionError("denied")
    ):
        code = main(["--source", str(source)])

    output = capsys.readouterr().out
    assert code == 2
    assert "Failed: 1" in output
    assert "denied" in output


# --- logging ---------------------------------------------------------------


def test_log_file_records_each_file(tmp_path: Path) -> None:
    source = make_source(tmp_path, ["a.png"])
    log_file = tmp_path / "logs" / "run.log"

    main(["--source", str(source), "--dry-run"])

    assert log_file.exists()
    assert "a.png" in log_file.read_text()


def test_log_path_comes_from_env(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    custom = tmp_path / "custom.log"
    monkeypatch.setenv(LOG_PATH_ENV, str(custom))
    assert get_log_path() == custom


def test_log_path_defaults_when_env_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv(LOG_PATH_ENV, raising=False)
    assert get_log_path() == Path(DEFAULT_LOG_PATH)
