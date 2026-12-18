"""Link toolkit skills into an existing project's Codex discovery directory."""

import argparse
import os
from pathlib import Path
import stat

SKILLS = Path(__file__).resolve().parents[1] / "skills"


def link_kind(path):
    """Inspect the directory entry itself, including dangling links."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode):
        return "symlink"
    if os.name == "nt" and info.st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT:
        return "junction"
    return "existing path"


def create_link(source, destination):
    try:
        destination.symlink_to(source, target_is_directory=True)
        return "symlink"
    except OSError as error:
        if os.name != "nt" or error.winerror != 1314:
            raise
        # Windows without Developer Mode or the symbolic link privilege.
        # Use CPython's native junction API so paths never enter a shell command.
        import _winapi

        _winapi.CreateJunction(str(source), str(destination))
        return "junction"


def manage(action, project, names):
    project = project.expanduser().resolve(strict=True)
    if not project.is_dir():
        raise ValueError(f"Expected a project directory at {project}")
    available = {p.name: p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file()}
    if not available:
        raise ValueError(f"No skills found in {SKILLS}")
    unknown = set(names) - available.keys()
    if unknown:
        raise ValueError(f"Unknown skills: {', '.join(sorted(unknown))}")

    folder = project / ".agents" / "skills"
    for parent in (folder.parent, folder):
        kind = link_kind(parent)
        if kind and (kind != "existing path" or not parent.is_dir()):
            raise ValueError(f"Expected a local directory at {parent}, found {kind}")

    # Check all destinations before making changes, including on uninstall.
    planned = []
    selected = set(names) or set(available)
    shared = SKILLS / "_knowledge"
    if shared.is_dir():
        # Keep the common notes while any other installed toolkit skill needs them.
        remaining = any(link_kind(folder / key) in ("symlink", "junction")
                        and (folder / key).resolve() == available[key].resolve()
                        for key in available.keys() - selected)
        if action == "install" or not remaining:
            available[shared.name] = shared
            selected.add(shared.name)
    for name in sorted(selected):
        source = available[name]
        dest = folder / name
        kind = link_kind(dest)
        if kind and (kind == "existing path" or dest.resolve() != source.resolve()):
            raise ValueError(f"Refusing to replace or remove unrelated {kind} at {dest}")
        planned.append((source, dest, kind))

    if action == "install":
        folder.mkdir(parents=True, exist_ok=True)
    for source, dest, kind in planned:
        if action == "install":
            status = "Already linked" if kind else "Linked"
            kind = kind or create_link(source, dest)
            if not dest.samefile(source):
                raise ValueError(f"Cannot verify {dest}")
            print(f"{status} ({kind}) {dest} -> {source}")
        elif kind:
            # Remove only the link itself. Never recurse into its target.
            if kind == "junction":
                dest.rmdir()
            else:
                dest.unlink()
            print(f"Removed {kind} {dest}")
        else:
            print(f"Already absent {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"))
    parser.add_argument("--user", action="store_true", help="use ~/.agents/skills instead of a project")
    parser.add_argument("skills", nargs="*", help="skill names (default: all toolkit skills)")
    args = parser.parse_intermixed_args()
    try:
        if not args.user and not args.skills:
            parser.error("provide a project directory or --user")
        project = Path.home() if args.user else Path(args.skills.pop(0))
        manage(args.action, project, args.skills)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))
