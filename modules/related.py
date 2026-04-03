import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from modules.database import get_all_articles, load_embedding
from config import RELATED_COUNT


def find_related_articles(article_id, top_n=RELATED_COUNT):
    articles = get_all_articles()

    # Find the target article and its embedding
    target = None
    target_embedding = None
    other_articles = []
    other_embeddings = []

    for article in articles:
        emb = load_embedding(article)
        if emb is None:
            continue
        if article["id"] == article_id:
            target = article
            target_embedding = emb
        else:
            other_articles.append(article)
            other_embeddings.append(emb)

    if target_embedding is None or not other_embeddings:
        return []

    target_vec = target_embedding.reshape(1, -1)
    other_matrix = np.vstack(other_embeddings)
    similarities = cosine_similarity(target_vec, other_matrix)[0]

    # Get top-N most similar
    top_indices = similarities.argsort()[::-1][:top_n]

    related = []
    for idx in top_indices:
        article = other_articles[idx]
        article["similarity"] = round(float(similarities[idx]), 3)
        related.append(article)

    return related
