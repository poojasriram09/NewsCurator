import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from modules.database import (
    get_all_articles,
    update_article_cluster,
    load_embedding,
)
from config import DEDUP_THRESHOLD


def deduplicate_articles():
    articles = get_all_articles()

    # Filter to articles that have embeddings
    embedded_articles = []
    embeddings = []
    for article in articles:
        emb = load_embedding(article)
        if emb is not None:
            embedded_articles.append(article)
            embeddings.append(emb)

    if len(embeddings) < 2:
        return 0

    embeddings_matrix = np.vstack(embeddings)
    sim_matrix = cosine_similarity(embeddings_matrix)

    # Union-Find for clustering
    n = len(embedded_articles)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py

    for i in range(n):
        for j in range(i + 1, n):
            if sim_matrix[i][j] >= DEDUP_THRESHOLD:
                union(i, j)

    # Assign cluster IDs
    clusters = {}
    cluster_id = 1
    updates = 0
    for i in range(n):
        root = find(i)
        if root not in clusters:
            clusters[root] = cluster_id
            cluster_id += 1

    # Only assign cluster_id if article is part of a group (>1 member)
    cluster_members = {}
    for i in range(n):
        root = find(i)
        cluster_members.setdefault(clusters[root], []).append(i)

    for cid, members in cluster_members.items():
        if len(members) > 1:
            for idx in members:
                update_article_cluster(embedded_articles[idx]["id"], cid)
                updates += 1

    return updates
