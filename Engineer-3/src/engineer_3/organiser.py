import asyncio
import logging
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from engineer_3.report import Report
from engineer_3.scanner import ScannedFile

logger = logging.getLogger(__name__)


class FileOrganiser:
    """Moves or copies scanned files into per-category subfolders."""

    def __init__(
        self,
        destination: Path,
        dry_run: bool = False,
        copy: bool = False,
        max_workers: int = 4,
    ) -> None:
        self.destination: Path = destination
        self.dry_run: bool = dry_run
        self.copy: bool = copy
        self.max_workers: int = max_workers

    def _target_for(self, file: ScannedFile) -> Path:
        folder = self.destination / file.category
        target = folder / file.path.name
        counter = 1
        while target.exists():
            target = folder / f"{file.path.stem}_{counter}{file.path.suffix}"
            counter += 1
        return target

    def _transfer(self, file: ScannedFile) -> Path:
        target = self._target_for(file)
        if self.dry_run:
            return target
        target.parent.mkdir(parents=True, exist_ok=True)
        if self.copy:
            shutil.copy2(file.path, target)
        else:
            shutil.move(file.path, target)
        return target

    async def organise(self, files: list[ScannedFile], report: Report) -> None:
        report.scanned = len(files)
        loop = asyncio.get_running_loop()
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            results = await asyncio.gather(
                *(loop.run_in_executor(pool, self._transfer, f) for f in files),
                return_exceptions=True,
            )
        for file, result in zip(files, results, strict=True):
            if isinstance(result, BaseException):
                report.record_failed(file.path, str(result))
                logger.error("Failed %s: %s", file.path, result)
            else:
                report.record_moved(file.category)
                prefix = "[dry-run] " if self.dry_run else ""
                logger.info("%s%s -> %s", prefix, file.path, result)
