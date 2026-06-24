from collections import defaultdict

from sklearn.cluster import KMeans

from embedder import check_ollama, build_embeddings

K = 7


def cluster(items, k=K):
    labels = KMeans(n_clusters=k, random_state=42).fit_predict(
        [it["embedding"] for it in items])
    clusters = defaultdict(list)
    for it, label in zip(items, labels):
        clusters[label].append(it["name"])
    return clusters


if __name__ == "__main__":
    check_ollama()
    folder = input("Folder [~/Downloads]: ").strip() or "~/Downloads"
    clusters = cluster(build_embeddings(folder))

    for label in sorted(clusters):
        names = clusters[label]
        print(f"\nCluster {label} ({len(names)} files):")
        for name in names:
            print(f"  - {name}")
