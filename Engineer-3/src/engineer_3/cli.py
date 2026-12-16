import argparse
import asyncio
import sys
from pathlib import Path

from engineer_3.logging_config import setup_logging
from engineer_3.organiser import FileOrganiser
from engineer_3.report import Report
from engineer_3.scanner import FileScanner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="engineer_3",
        description="Organise files into category folders.",
    )
    parser.add_argument(
        "-s", "--source", type=Path, required=True, help="Folder to scan"
    )
    parser.add_argument(
        "-d",
        "--dest",
        type=Path,
        default=None,
        help="Destination folder (default: the source folder)",
    )
    parser.add_argument(
        "-t",
        "--type",
        dest="types",
        nargs="+",
        default=None,
        help="Only organise these categories, e.g. images documents",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Preview without changing any files"
    )
    parser.add_argument(
        "--copy", action="store_true", help="Copy files instead of moving them"
    )
    parser.add_argument("--workers", type=int, default=4, help="Number of threads")
    return parser


async def run(args: argparse.Namespace) -> Report:
    source: Path = args.source
    destination: Path = args.dest or source
    type_filter: set[str] | None = set(args.types) if args.types else None

    scanner = FileScanner(source, type_filter)
    organiser = FileOrganiser(destination, args.dry_run, args.copy, args.workers)
    report = Report(source, destination, args.dry_run)

    files = await scanner.scan()
    await organiser.organise(files, report)
    return report


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.source.is_dir():
        print(f"Error: {args.source} is not a directory", file=sys.stderr)
        return 1
    log_path = setup_logging()
    report = asyncio.run(run(args))
    print(report.summary())
    print(f"Log written to: {log_path}")
    return 0 if report.failed == 0 else 2
