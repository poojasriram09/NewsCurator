from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter
from modules.database import get_all_articles


def detect_trending_topics(top_n=10):
    articles = get_all_articles()
    if not articles:
        return []

    texts = [f"{a['title']} {a['content'] or ''}" for a in articles]

    vectorizer = TfidfVectorizer(
        max_features=1000,
        stop_words="english",
        ngram_range=(1, 2),
        min_df=2,
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(texts)
    except ValueError:
        return []

    feature_names = vectorizer.get_feature_names_out()

    # Sum TF-IDF scores across all documents for each term
    tfidf_scores = tfidf_matrix.sum(axis=0).A1
    scored_terms = list(zip(feature_names, tfidf_scores))
    scored_terms.sort(key=lambda x: x[1], reverse=True)

    # Also count how many articles each term appears in (document frequency)
    doc_freq = (tfidf_matrix > 0).sum(axis=0).A1
    term_doc_freq = dict(zip(feature_names, doc_freq))

    # Trending = high TF-IDF score AND appears in multiple articles
    trending = []
    for term, score in scored_terms:
        if term_doc_freq.get(term, 0) >= 2:
            trending.append({"topic": term, "score": round(score, 2), "articles": int(term_doc_freq[term])})
        if len(trending) >= top_n:
            break

    return trending
