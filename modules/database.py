import sqlite3
import numpy as np
from config import DB_PATH


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT,
            source TEXT,
            url TEXT UNIQUE,
            published_date TEXT,
            category TEXT,
            embedding BLOB,
            cluster_id INTEGER,
            fetched_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topics TEXT,
            keywords TEXT,
            tone TEXT
        )
    """)
    conn.commit()
    conn.close()


def insert_article(title, content, source, url, published_date):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT OR IGNORE INTO articles (title, content, source, url, published_date) VALUES (?, ?, ?, ?, ?)",
            (title, content, source, url, published_date),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def update_article_embedding(article_id, embedding):
    conn = get_connection()
    cursor = conn.cursor()
    embedding_bytes = embedding.tobytes()
    cursor.execute(
        "UPDATE articles SET embedding = ? WHERE id = ?",
        (embedding_bytes, article_id),
    )
    conn.commit()
    conn.close()


def update_article_category(article_id, category):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE articles SET category = ? WHERE id = ?",
        (category, article_id),
    )
    conn.commit()
    conn.close()


def update_article_cluster(article_id, cluster_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE articles SET cluster_id = ? WHERE id = ?",
        (cluster_id, article_id),
    )
    conn.commit()
    conn.close()


def get_all_articles():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM articles ORDER BY fetched_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_articles_by_category(category):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM articles WHERE category = ? ORDER BY fetched_at DESC",
        (category,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_article_by_id(article_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM articles WHERE id = ?", (article_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_articles_without_embeddings():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM articles WHERE embedding IS NULL")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_articles_without_category():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM articles WHERE category IS NULL")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_deduplicated_articles():
    conn = get_connection()
    cursor = conn.cursor()
    # Get representative articles (lowest id per cluster), plus unclustered
    cursor.execute("""
        SELECT * FROM articles
        WHERE cluster_id IS NULL
           OR id IN (SELECT MIN(id) FROM articles WHERE cluster_id IS NOT NULL GROUP BY cluster_id)
        ORDER BY fetched_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_cluster_sources(cluster_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT source, title, url FROM articles WHERE cluster_id = ?",
        (cluster_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def load_embedding(article):
    if article.get("embedding"):
        return np.frombuffer(article["embedding"], dtype=np.float32)
    return None


def clear_articles():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM articles")
    conn.commit()
    conn.close()


def get_article_count():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as count FROM articles")
    result = cursor.fetchone()
    conn.close()
    return result["count"]
