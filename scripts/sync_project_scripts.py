from __future__ import annotations

import argparse
import filecmp
import shutil
from pathlib import Path

from video_pipeline_common import DEFAULT_PROJECT_ROOT, PROJECT_SCRIPT_NAMES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", action="append", default=[], help="Project root to update. Can be repeated.")
    parser.add_argument("--all-default-projects", action="store_true", help="Update projects under the default Bilibili projects directory.")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def candidate_roots(args: argparse.Namespace) -> list[Path]:
    roots = [Path(item).resolve() for item in args.root]
    if args.all_default_projects and DEFAULT_PROJECT_ROOT.exists():
        for child in DEFAULT_PROJECT_ROOT.iterdir():
            if child.is_dir() and (child / "content" / "project.json").exists():
                roots.append(child.resolve())
    seen: set[str] = set()
    unique: list[Path] = []
    for root in roots:
        key = str(root).lower()
        if key not in seen:
            seen.add(key)
            unique.append(root)
    return unique


def sync_one(skill_scripts: Path, root: Path, dry_run: bool) -> tuple[int, int]:
    if not (root / "content" / "project.json").exists():
        print(f"[SKIP] {root} has no content/project.json")
        return 0, 0
    out = root / "scripts"
    changed = 0
    unchanged = 0
    for name in PROJECT_SCRIPT_NAMES:
        src = skill_scripts / name
        if not src.exists():
            continue
        dst = out / name
        if dst.exists() and filecmp.cmp(src, dst, shallow=False):
            unchanged += 1
            continue
        changed += 1
        print(f"[SYNC] {root.name}\\scripts\\{name}")
        if not dry_run:
            out.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    return changed, unchanged


def main() -> None:
    args = parse_args()
    roots = candidate_roots(args)
    if not roots:
        raise SystemExit("No project roots selected. Use --root or --all-default-projects.")
    skill_scripts = Path(__file__).resolve().parent
    total_changed = 0
    total_unchanged = 0
    for root in roots:
        changed, unchanged = sync_one(skill_scripts, root, args.dry_run)
        total_changed += changed
        total_unchanged += unchanged
    print(f"[OK] sync complete changed={total_changed} unchanged={total_unchanged} dry_run={args.dry_run}")


if __name__ == "__main__":
    main()
