import argparse
import json
import logging
import shutil
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

SCRIPT_PATH = Path(__file__).resolve().parent
CONFIG_PATH = SCRIPT_PATH / "config.json"


def load_extension_lookup(config_path: Path) -> dict[str, str]:
    """Load category mappings from JSON and return a flat {'.ext': 'Folder'} lookup."""
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        category_map: dict[str, list[str]] = json.load(f)

    return {
        ext.lower(): folder
        for folder, extensions in category_map.items()
        for ext in extensions
    }


def get_unique_destination(target_folder: Path, filename: str) -> Path:
    """Return a non-colliding file path by appending _1, _2, etc. if needed."""
    destination = target_folder / filename
    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    counter = 1
    while destination.exists():
        destination = target_folder / f"{stem}_{counter}{suffix}"
        counter += 1
    return destination


def organize_folder(target_folder: str | Path, dry_run: bool = False) -> None:
    """Recursively sort files inside target_folder into category subfolders."""
    root_folder = Path(target_folder).expanduser().resolve()
    if not root_folder.exists() or not root_folder.is_dir():
        logging.error("Folder '%s' does not exist or is not a directory.", root_folder)
        return

    extension_lookup = load_extension_lookup(CONFIG_PATH)
    all_files = [item for item in root_folder.rglob("*") if item.is_file()]
    moved_count = 0

    for file in all_files:
        if file.name.startswith(".") or file.name.lower() == "desktop.ini":
            continue

        ext = file.suffix.lower()
        folder_name = extension_lookup.get(ext, "Others")
        destination_folder = root_folder / folder_name

        if file.parent == destination_folder:
            continue

        safe_destination = get_unique_destination(destination_folder, file.name)

        if dry_run:
            logging.info("[DRY RUN] %s -> %s/%s", file.name, folder_name, safe_destination.name)
        else:
            destination_folder.mkdir(exist_ok=True)
            shutil.move(str(file), str(safe_destination))
        moved_count += 1

    if not dry_run:
        for folder in sorted(root_folder.rglob("*"), key=lambda p: len(p.parts), reverse=True):
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()

    action = "would be moved" if dry_run else "moved"
    logging.info("Organization finished! %d file(s) %s.", moved_count, action)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automatically organize files in a directory into categorized subfolders."
    )
    parser.add_argument(
        "path",
        nargs="?",
        help="Path to the folder you want to organize (prompts interactively if omitted).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview file movements without actually modifying any files.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    target = args.path or input("Enter the folder path to organize: ").strip('"')
    organize_folder(target, dry_run=args.dry_run)