# 📝 Problem Statement — CLI File Organiser

Build a **command-line tool** that scans a given directory, categorises files by type/extension, moves or copies them into organised subfolders, and generates a summary report.

## Must Include

* **OOP Design**

  * `FileScanner`
  * `FileOrganiser`
  * `Report`
  * Classes must have typed attributes

* **Async File Operations**

  * Scan and move files concurrently using `asyncio`

* **Type Hints Throughout**

  * Use type hints across the project
  * Include `TypedDict` or `dataclass` for the report structure

* **CLI Interface**

  * Include flags for:

    * Dry-run mode
    * Source directory
    * Destination directory
    * File type filter

* **Multithreading or Multiprocessing**

  * Use `ThreadPoolExecutor` for concurrent file moves

* **Standard Library**

  * Explore and use at least **2 standard library packages**
  * Examples:

    * `pathlib`
    * `shutil`
    * `mimetypes`

* **Environment Configuration**

  * Configure the log output path using an environment variable

* **Full Pytest Suite**

  * Minimum **8 tests**
  * Include mocking of filesystem operations

* **Pre-commit Hooks**

  * Configure `ruff` for:

    * Linting
    * Formatting
  * Hooks must pass on all commits

* **Makefile**

  * Include the following targets:

    * `install`
    * `lint`
    * `test`
    * `run`

* **pyenv + uv**

  * Declare the Python version using `.python-version`
  * Use `uv` for dependency management

* **Git**

  * Use feature branches
  * Follow conventional commits
  * Maintain a clean PR description