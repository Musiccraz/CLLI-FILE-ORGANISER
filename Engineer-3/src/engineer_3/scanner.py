import asyncio
import mimetypes
from dataclasses import dataclass
from pathlib import Path

EXTENSION_CATEGORIES: dict[str, str] = {
    ".zip": "archives",
    ".rar": "archives",
    ".7z": "archives",
    ".tar": "archives",
    ".gz": "archives",
    ".py": "code",
    ".js": "code",
    ".json": "code",
    ".pdf": "documents",
    ".doc": "documents",
    ".docx": "documents",
    ".xlsx": "documents",
    ".pptx": "documents",
    ".md": "documents",
}

MIME_CATEGORIES: dict[str, str] = {
    "image": "images",
    "video": "videos",
    "audio": "audio",
    "text": "documents",
}


@dataclass(frozen=True)
class ScannedFile:
    """A file found by the scanner and the category it belongs to."""

    path: Path
    category: str


class FileScanner:
    """Scans a folder and sorts each file into a category."""

    def __init__(self, source: Path, type_filter: set[str] | None = None) -> None:
        self.source: Path = source
        self.type_filter: set[str] | None = type_filter

    @staticmethod
    def categorise(path: Path) -> str:
        extension = path.suffix.lower()
        if extension in EXTENSION_CATEGORIES:
            return EXTENSION_CATEGORIES[extension]
        mime_type, _ = mimetypes.guess_type(path.name)
        if mime_type is None:
            return "other"
        return MIME_CATEGORIES.get(mime_type.split("/")[0], "other")

    def _list_files(self) -> list[Path]:
        return [p for p in self.source.iterdir() if p.is_file()]

    async def scan(self) -> list[ScannedFile]:
        paths = await asyncio.to_thread(self._list_files)
        categories = await asyncio.gather(
            *(asyncio.to_thread(self.categorise, p) for p in paths)
        )
        found = [ScannedFile(p, c) for p, c in zip(paths, categories, strict=True)]
        if self.type_filter is not None:
            found = [f for f in found if f.category in self.type_filter]
        return found
