import requests

from embedder import OLLAMA, check_ollama, build_embeddings
from clusterer import cluster

PROMPT = """
You will be given a list of filenames. Your job is to suggest a short, clear folder name (2-4 words, Title Case) that describes what these files have in common.

Look for patterns in:
- Company names or brand names mentioned
- File types (reports, invoices, photos, audio)
- Subject matter or topic

Examples of GOOD folder names: "Financial Services Reports", "WhatsApp Media", "Maxemo Brand Assets"
Examples of BAD folder names: "Documents", "Files", "Collaboration Tools", "Document Management"

Filenames:
{filenames}

Output exactly one folder name. Do not number it. Do not provide alternatives. Do not explain. Output only the folder name on a single line. No more, no less.

Folder name:
"""


def name_cluster(names):
    filenames = "\n".join(f"- {n}" for n in names)
    r = requests.post(f"{OLLAMA}/api/chat",
                      json={"model": "llama3.2:1b",
                            "messages": [{"role": "user", "content": PROMPT.format(filenames=filenames)}],
                            "stream": False}, timeout=60)
    r.raise_for_status()
    return clean(r.json()["message"]["content"])


def clean(text):
    line = text.strip().splitlines()[0] if text.strip() else ""
    return line.strip().strip('"\'.,:;-').strip()


if __name__ == "__main__":
    check_ollama()
    folder = input("Folder [~/Downloads]: ").strip() or "~/Downloads"
    clusters = cluster(build_embeddings(folder))

    for label in sorted(clusters):
        names = clusters[label]
        print(f"\nCluster {label}: {name_cluster(names)} ({len(names)} files)")
        for name in names:
            print(f"  - {name}")
