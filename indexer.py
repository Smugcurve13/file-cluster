from pathlib import Path


def list_files(folder):
    return [f.name for f in sorted(Path(folder).expanduser().iterdir())
            if f.is_file() and not f.name.startswith(".")]


if __name__ == "__main__":
    folder = input("Folder [~/Downloads]: ").strip() or "~/Downloads"
    for name in list_files(folder):
        print(name)
