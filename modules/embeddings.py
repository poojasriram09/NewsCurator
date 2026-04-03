import numpy as np
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL
from modules.database import get_articles_without_embeddings, update_article_embedding

_model = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def generate_embedding(text):
    model = get_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.astype(np.float32)


def generate_embeddings_for_new_articles():
    articles = get_articles_without_embeddings()
    if not articles:
        return 0

    model = get_model()
    texts = [f"{a['title']} {a['content'] or ''}" for a in articles]
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)

    for article, embedding in zip(articles, embeddings):
        update_article_embedding(article["id"], embedding.astype(np.float32))

    return len(articles)
