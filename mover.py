import shutil
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.prompt import Confirm

console = Console()
LOG_DIR = Path("./logs")


def build_plan(base, named):
    """named: list of (folder_name, [filenames]) -> list of (src, target_dir, filename)."""
    return [(base / fn, base / name, fn) for name, files in named for fn in files]


def execute(plan, base, ts):
    """Move files. Never overwrite. Per-file errors are logged, not fatal."""
    moved = skipped = errors = 0
    lines = [f"Executed @ {ts}", f"Base: {base}", ""]
    for src, target, fn in plan:
        dest = target / fn
        try:
            if dest.exists():
                lines.append(f"SKIP (exists) {src} -> {dest}")
                skipped += 1
                continue
            target.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            lines.append(f"{src} -> {dest}")
            moved += 1
        except Exception as e:
            lines.append(f"ERROR {src} -> {dest}: {e}")
            errors += 1
    (LOG_DIR / f"executed_{ts}.txt").write_text("\n".join(lines) + "\n")
    return moved, skipped, errors


def run(folder, named):
    base = Path(folder).expanduser()
    LOG_DIR.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    plan = build_plan(base, named)
    folders = {target for _, target, _ in plan}

    # Dry-run: display + persist a record that survives even if execution is aborted.
    lines = [f"Dry run @ {ts}", f"Base: {base}",
             f"Would create {len(folders)} folders, move {len(plan)} files", ""]
    console.print(f"\n[bold]Would create {len(folders)} new folders[/bold]")
    console.print(f"[bold]Would move {len(plan)} files[/bold]\n")
    for name, files in named:
        target = base / name
        console.print(f"[cyan]{name}[/cyan]  {len(files)} files  [dim]{target}[/dim]")
        lines.append(f"{name} ({len(files)} files) -> {target}")
        lines += [f"    {fn}" for fn in files]
    dry_log = LOG_DIR / f"dryrun_{ts}.txt"
    dry_log.write_text("\n".join(lines) + "\n")
    console.print(f"\n[dim]Dry-run saved: {dry_log}[/dim]")

    if not Confirm.ask("Execute these moves?", default=False):
        console.print("Cancelled. No files touched.")
        return

    moved, skipped, errors = execute(plan, base, ts)
    console.print(f"\n[green]Moved {moved}[/green], skipped {skipped}, errors {errors}")
    console.print(f"[dim]Execution log: {LOG_DIR / f'executed_{ts}.txt'}[/dim]")
