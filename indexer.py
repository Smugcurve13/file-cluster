from pathlib import Path

folder = input("Folder [~/Downloads]: ").strip() or "~/Downloads"

for f in sorted(Path(folder).expanduser().iterdir()):
    if f.is_file() and not f.name.startswith("."):
        print(f.name)
