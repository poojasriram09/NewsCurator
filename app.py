# -*- coding: utf-8 -*-
import sys, os, threading, time, logging
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, jsonify, request
from modules.database import (
    init_db, get_all_articles, get_deduplicated_articles,
    get_cluster_sources, get_article_count, clear_articles, load_embedding,
)
from modules.ingestion import ingest_feeds, ingest_keyword
from config import RSS_FEEDS, CATEGORIES, TONES

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("news-curator")
init_db()

# ── Background auto-fetch state ──
bg_status = {
    "running": False,
    "last_fetch": None,
    "last_new": 0,
    "total_fetches": 0,
}
FETCH_INTERVAL = 180  # 3 minutes


def background_fetcher():
    """Runs in a background thread — fetches, embeds, categorizes, deduplicates every 3 min."""
    time.sleep(30)  # Wait 30s for Flask to fully start before first fetch
    while True:
        try:
            bg_status["running"] = True
            logger.info("Auto-fetch: pulling new articles...")

            new_count = ingest_feeds(RSS_FEEDS)

            if new_count > 0:
                from modules.embeddings import generate_embeddings_for_new_articles
                generate_embeddings_for_new_articles()

                from modules.categorizer import categorize_new_articles
                categorize_new_articles()

                from modules.dedup import deduplicate_articles
                deduplicate_articles()

            bg_status["last_fetch"] = time.strftime("%Y-%m-%d %H:%M:%S")
            bg_status["last_new"] = new_count
            bg_status["total_fetches"] += 1
            bg_status["running"] = False

            logger.info(f"Auto-fetch done: {new_count} new articles")
        except Exception as e:
            logger.error(f"Auto-fetch error: {e}")
            bg_status["running"] = False

        time.sleep(FETCH_INTERVAL)


# Start background thread
fetcher_thread = threading.Thread(target=background_fetcher, daemon=True)
fetcher_thread.start()


@app.route("/")
def index():
    return render_template("index.html", categories=CATEGORIES, tones=list(TONES.keys()),
                           feeds=list(RSS_FEEDS.keys()))


@app.route("/api/stats")
def stats():
    count = get_article_count()
    articles = get_all_articles()
    cats = set(a.get("category", "") for a in articles if a.get("category"))
    return jsonify({
        "articles": count,
        "categories": len(cats),
        "last_fetch": bg_status["last_fetch"],
        "last_new": bg_status["last_new"],
        "fetching": bg_status["running"],
        "total_fetches": bg_status["total_fetches"],
    })


@app.route("/api/fetch-news", methods=["POST"])
def fetch_news():
    data = request.json or {}
    feeds = data.get("feeds", list(RSS_FEEDS.keys()))
    keywords = data.get("keywords", "")

    feeds_to_fetch = {k: v for k, v in RSS_FEEDS.items() if k in feeds}
    new_count = ingest_feeds(feeds_to_fetch)

    if keywords:
        for kw in keywords.split(","):
            kw = kw.strip()
            if kw:
                new_count += ingest_keyword(kw)

    from modules.embeddings import generate_embeddings_for_new_articles
    emb_count = generate_embeddings_for_new_articles()

    from modules.categorizer import categorize_new_articles
    cat_count = categorize_new_articles()

    from modules.dedup import deduplicate_articles
    dedup_count = deduplicate_articles()

    return jsonify({
        "new_articles": new_count,
        "embeddings": emb_count,
        "categorized": cat_count,
        "deduplicated": dedup_count,
    })


@app.route("/api/articles")
def get_articles():
    category = request.args.get("category", "All")
    keyword = request.args.get("keyword", "")

    articles = get_deduplicated_articles()

    import re
    def strip_html(text):
        if not text: return ""
        clean = re.sub(r'<[^>]+>', ' ', text)
        return re.sub(r'\s+', ' ', clean).strip()

    for a in articles:
        a.pop("embedding", None)
        if a.get("content"):
            a["content"] = strip_html(a["content"])

    if category and category != "All":
        articles = [a for a in articles if a.get("category") == category]

    if keyword:
        try:
            import numpy as np
            from sklearn.metrics.pairwise import cosine_similarity
            from modules.embeddings import generate_embedding
            from modules.database import get_deduplicated_articles as gda, load_embedding as le

            raw_articles = gda()
            kw_emb = generate_embedding(keyword)
            scored = []
            for a in raw_articles:
                emb = le(a)
                a.pop("embedding", None)
                if category and category != "All" and a.get("category") != category:
                    continue
                if emb is not None:
                    sim = float(cosine_similarity(kw_emb.reshape(1, -1), emb.reshape(1, -1))[0][0])
                    a["relevance"] = round(sim, 3)
                else:
                    a["relevance"] = 0.0
                scored.append(a)
            scored.sort(key=lambda x: x["relevance"], reverse=True)
            articles = scored
        except Exception:
            pass

    for a in articles:
        if a.get("cluster_id"):
            sources = get_cluster_sources(a["cluster_id"])
            a["other_sources"] = [s["source"] for s in sources if s["url"] != a["url"]]
        else:
            a["other_sources"] = []

    return jsonify(articles)


@app.route("/api/trending")
def trending():
    from modules.trending import detect_trending_topics
    topics = detect_trending_topics(top_n=10)
    return jsonify(topics)


@app.route("/api/summarize", methods=["POST"])
def summarize():
    data = request.json
    from modules.summarizer import summarize_article
    summary = summarize_article(data["title"], data["content"])
    return jsonify({"summary": summary})


@app.route("/api/rewrite", methods=["POST"])
def rewrite():
    data = request.json
    from modules.rewriter import rewrite_article
    result = rewrite_article(data["title"], data["content"], data["tone"], data.get("custom_tone", ""))
    return jsonify({"rewritten": result})


@app.route("/api/related/<int:article_id>")
def related(article_id):
    from modules.related import find_related_articles
    results = find_related_articles(article_id)
    for r in results:
        r.pop("embedding", None)
    return jsonify(results)


@app.route("/api/clear", methods=["POST"])
def clear():
    clear_articles()
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
