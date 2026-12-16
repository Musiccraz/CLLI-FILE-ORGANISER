from pathlib import Path

from engineer_3.report import Report


def make_report(dry_run: bool = False) -> Report:
    return Report(Path("src"), Path("dest"), dry_run)


def test_record_moved_updates_counts() -> None:
    report = make_report()
    report.record_moved("images")
    report.record_moved("images")
    assert report.moved == 2
    assert report.by_category["images"] == 2


def test_record_failed_stores_error() -> None:
    report = make_report()
    report.record_failed(Path("a.txt"), "denied")
    assert report.failed == 1
    assert "denied" in report.errors[0]


def test_summary_shows_mode() -> None:
    assert "DRY RUN" in make_report(dry_run=True).summary()
    assert "LIVE" in make_report(dry_run=False).summary()
