from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Report:
    """Summary of a single organiser run."""

    source: Path
    destination: Path
    dry_run: bool = False
    scanned: int = 0
    moved: int = 0
    skipped: int = 0
    failed: int = 0
    by_category: Counter[str] = field(default_factory=Counter)
    errors: list[str] = field(default_factory=list)

    def record_moved(self, category: str) -> None:
        self.moved += 1
        self.by_category[category] += 1

    def record_skipped(self) -> None:
        self.skipped += 1

    def record_failed(self, path: Path, error: str) -> None:
        self.failed += 1
        self.errors.append(f"{path}: {error}")

    def summary(self) -> str:
        mode = "DRY RUN" if self.dry_run else "LIVE"
        lines = [
            f"Mode: {mode}",
            f"Source: {self.source}",
            f"Destination: {self.destination}",
            f"Scanned: {self.scanned}",
            f"Moved: {self.moved}",
            f"Skipped: {self.skipped}",
            f"Failed: {self.failed}",
        ]
        for category, count in sorted(self.by_category.items()):
            lines.append(f"  {category}: {count}")
        lines.extend(f"  ERROR {err}" for err in self.errors)
        return "\n".join(lines)
