from pathlib import Path

import pytest

from engineer_3.scanner import FileScanner


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("photo.PNG", "images"),
        ("song.mp3", "audio"),
        ("movie.mp4", "videos"),
        ("report.pdf", "documents"),
        ("bundle.zip", "archives"),
        ("mystery.xyz", "other"),
    ],
)
def test_categorise(name: str, expected: str) -> None:
    assert FileScanner.categorise(Path(name)) == expected


@pytest.mark.asyncio
async def test_scan_finds_files_and_ignores_folders(tmp_path: Path) -> None:
    (tmp_path / "a.png").write_text("x")
    (tmp_path / "b.md").write_text("x")
    (tmp_path / "subfolder").mkdir()

    found = await FileScanner(tmp_path).scan()

    assert {f.path.name for f in found} == {"a.png", "b.md"}


@pytest.mark.asyncio
async def test_scan_applies_type_filter(tmp_path: Path) -> None:
    (tmp_path / "a.png").write_text("x")
    (tmp_path / "b.md").write_text("x")

    found = await FileScanner(tmp_path, {"images"}).scan()

    assert [f.path.name for f in found] == ["a.png"]
