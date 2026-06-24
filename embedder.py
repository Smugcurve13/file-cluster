import sys

import requests

from indexer import list_files

OLLAMA = "http://localhost:11434"


def check_ollama():
    try:
        requests.get(OLLAMA, timeout=3)
    except requests.RequestException:
        print("Ollama is not running. Start it with:\n"
              "  ollama serve            (or)\n"
              "  brew services start ollama")
        sys.exit(1)


def embed(name):
    r = requests.post(f"{OLLAMA}/api/embeddings",
                      json={"model": "nomic-embed-text", "prompt": name}, timeout=30)
    r.raise_for_status()
    return r.json()["embedding"]


def build_embeddings(folder):
    results = []
    for name in list_files(folder):
        try:
            results.append({"name": name, "embedding": embed(name)})
        except requests.RequestException as e:
            print(f"  skipped {name}: {e}")
    return results


if __name__ == "__main__":
    check_ollama()
    folder = input("Folder [~/Downloads]: ").strip() or "~/Downloads"
    results = build_embeddings(folder)
    dim = len(results[0]["embedding"]) if results else 0
    print(f"\n{len(results)} embeddings generated, dimension {dim}")
