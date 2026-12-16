# CLI File Organiser

A command-line tool that scans a folder, sorts files into category
subfolders (images, documents, audio, videos, archives, code, other)
and prints a summary report.

## Setup

Requires [pyenv](https://github.com/pyenv/pyenv) (pyenv-win on Windows),
[uv](https://docs.astral.sh/uv/) and `make`.

```bash
pyenv local 3.12.7
make install
```

## Usage

```bash
uv run python -m engineer_3 --source <folder> [options]
```

| Flag | Description |
| --- | --- |
| `-s`, `--source` | Folder to scan (required) |
| `-d`, `--dest` | Destination folder (default: the source folder) |
| `-t`, `--type` | Only organise these categories, e.g. `--type images documents` |
| `--dry-run` | Preview what would happen without changing any files |
| `--copy` | Copy files instead of moving them |
| `--workers` | Number of threads for file moves (default: 4) |

Example:

```bash
uv run python -m engineer_3 --source ~/Downloads --type images --dry-run
```

## Logging

The log file path is read from the `ORGANISER_LOG_PATH` environment
variable. If it isn't set, logs go to `organiser.log` in the current folder.

```powershell
$env:ORGANISER_LOG_PATH = "C:\logs\organiser.log"
```

## Make targets

| Target | What it does |
| --- | --- |
| `make install` | Install dependencies with uv |
| `make lint` | Run ruff check and format check |
| `make test` | Run the pytest suite |
| `make run` | Dry run on the current folder (`SRC=<folder> ARGS=` to override) |

## Project layout

- `scanner.py`: async `FileScanner` that categorises files with `pathlib` and `mimetypes`
- `organiser.py`: `FileOrganiser` that moves or copies files using `asyncio` and a `ThreadPoolExecutor`
- `report.py`: `Report` dataclass with the run summary
- `cli.py`: argument parsing and the entry point
- `logging_config.py`: logging setup driven by an environment variable