from collections import Counter

from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt

from embedder import check_ollama, build_embeddings
from clusterer import cluster
from namer import name_cluster

console = Console()
K_MIN, K_MAX = 2, 15


def truncate(s, n=40):
    return s if len(s) <= n else s[:n - 1] + "…"


def ensure_unique(named):
    counts = Counter(n for n, _ in named)
    dups = {n for n, c in counts.items() if c > 1}
    if not dups:
        return named

    console.print("[yellow]Multiple clusters share the same name. "
                  "Please rename to make them unique:[/yellow]")
    taken = set(counts)  # every original name persists (kept first copy); avoid all of them
    result, seen = [], set()
    for name, files in named:
        if name in dups and name in seen:  # keep first occurrence, rename the rest
            sample = ", ".join(files[:3])
            console.print(f"  [dim]'{name}' — {len(files)} files: {sample}[/dim]")
            while True:
                new = Prompt.ask("  New name").strip()
                if not new:
                    console.print("  [red]Name cannot be empty.[/red]")
                elif new in taken:
                    console.print(f"  [red]'{new}' is already used by another cluster.[/red]")
                else:
                    break
            name = new
        seen.add(name)
        taken.add(name)
        result.append((name, files))
    return result


def display(named):
    table = Table()
    table.add_column("Folder Name", style="cyan")
    table.add_column("File Count", justify="right")
    table.add_column("Sample Files")
    for name, files in named:
        sample = "\n".join(truncate(f) for f in files[:3])
        table.add_row(name, str(len(files)), sample)
    console.print(table)


if __name__ == "__main__":
    check_ollama()
    folder = input("Folder [~/Downloads]: ").strip() or "~/Downloads"
    items = build_embeddings(folder)

    k = 7
    while True:
        clusters = cluster(items, k)
        named = [(name_cluster(clusters[label]), clusters[label]) for label in sorted(clusters)]
        named = ensure_unique(named)
        console.print(f"\n[bold]Proposed structure[/bold] (k={k})")
        display(named)

        choice = Prompt.ask("[a] accept  [b] broader  [g] more granular  [q] quit",
                            choices=["a", "b", "g", "q"], default="a")
        if choice == "a":
            console.print("Proceeding to dry-run (next step)")
            break
        elif choice == "q":
            break
        elif choice == "b":
            k = max(K_MIN, k - 2)
        elif choice == "g":
            k = min(K_MAX, k + 2)
