from pathlib import Path
from unittest.mock import patch

import pytest

from engineer_3.organiser import FileOrganiser
from engineer_3.report import Report
from engineer_3.scanner import ScannedFile


def make_report(dest: Path, dry_run: bool = False) -> Report:
    return Report(Path("src"), dest, dry_run)


@pytest.mark.asyncio
async def test_dry_run_does_not_touch_files(tmp_path: Path) -> None:
    files = [ScannedFile(Path("fake/a.png"), "images")]
    report = make_report(tmp_path, dry_run=True)

    with patch("engineer_3.organiser.shutil.move") as mock_move:
        await FileOrganiser(tmp_path, dry_run=True).organise(files, report)

    mock_move.assert_not_called()
    assert report.moved == 1
    assert not (tmp_path / "images").exists()


@pytest.mark.asyncio
async def test_live_run_moves_file(tmp_path: Path) -> None:
    file = ScannedFile(Path("fake/a.png"), "images")
    report = make_report(tmp_path)

    with patch("engineer_3.organiser.shutil.move") as mock_move:
        await FileOrganiser(tmp_path).organise([file], report)

    mock_move.assert_called_once_with(file.path, tmp_path / "images" / "a.png")
    assert report.by_category["images"] == 1


@pytest.mark.asyncio
async def test_copy_mode_uses_copy2(tmp_path: Path) -> None:
    file = ScannedFile(Path("fake/a.png"), "images")
    report = make_report(tmp_path)

    with (
        patch("engineer_3.organiser.shutil.copy2") as mock_copy,
        patch("engineer_3.organiser.shutil.move") as mock_move,
    ):
        await FileOrganiser(tmp_path, copy=True).organise([file], report)

    mock_copy.assert_called_once()
    mock_move.assert_not_called()


@pytest.mark.asyncio
async def test_failure_is_recorded_and_does_not_crash(tmp_path: Path) -> None:
    file = ScannedFile(Path("fake/a.png"), "images")
    report = make_report(tmp_path)

    with patch(
        "engineer_3.organiser.shutil.move", side_effect=PermissionError("denied")
    ):
        await FileOrganiser(tmp_path).organise([file], report)

    assert report.failed == 1
    assert report.moved == 0
    assert "denied" in report.errors[0]


def test_duplicate_name_gets_numbered_suffix(tmp_path: Path) -> None:
    folder = tmp_path / "documents"
    folder.mkdir()
    (folder / "a.md").write_text("x")

    target = FileOrganiser(tmp_path)._target_for(ScannedFile(Path("a.md"), "documents"))

    assert target.name == "a_1.md"
