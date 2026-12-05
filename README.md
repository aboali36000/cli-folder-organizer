# CLI Folder Organizer

A lightweight Python command-line tool that recursively scans a messy directory and sorts files into categorized folders based on customizable rules in `config.json`.

## Features
- **Configurable Categories:** Map any file extension to custom folders via `config.json`.
- **Recursive Scanning & Cleanup:** Pulls files out of nested subfolders and automatically deletes empty directories afterward.
- **Safe Collision Handling:** Never overwrites existing files—duplicates are automatically renamed (`file_1.pdf`, `file_2.pdf`).
- **Dry-Run Mode:** Preview every move safely with `--dry-run` before touching your files.
- **Zero External Dependencies:** Built 100% with Python's standard library (`pathlib`, `shutil`, `json`, `argparse`).

## Usage

Run directly with a target folder path:
```bash
python main.py "C:\Users\YourName\Downloads"