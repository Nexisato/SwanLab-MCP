"""Synchronize swanlab-skill from the upstream SwanLab-Skill repository."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = REPO_ROOT.parent / "SwanLab-Skill" / "skills" / "swanlab-skill"
TARGET_DIR = REPO_ROOT / "src" / "swanlab_mcp" / "skills" / "swanlab-skill"


def sync_skill(source: Path, target: Path) -> list[Path]:
    """Copy the upstream swanlab-skill directory verbatim into the package."""
    skill_md = source / "SKILL.md"
    if not skill_md.is_file():
        raise FileNotFoundError(f"Expected SKILL.md under {source}")

    if target.exists():
        shutil.rmtree(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )
    return sorted(p.relative_to(target) for p in target.rglob("*") if p.is_file())


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync swanlab-skill into src/swanlab_mcp/skills/.")
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Source swanlab-skill directory (default: {DEFAULT_SOURCE})",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=TARGET_DIR,
        help=f"Target directory inside swanlab_mcp (default: {TARGET_DIR})",
    )
    args = parser.parse_args()
    files = sync_skill(args.source.resolve(), args.target.resolve())
    print(f"Synced {len(files)} files to {args.target}:", file=sys.stderr)
    for rel in files:
        print(f"  - {rel.as_posix()}", file=sys.stderr)


if __name__ == "__main__":
    main()
