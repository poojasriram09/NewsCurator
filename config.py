import os

# Groq API Key — set via environment variable or paste here for local dev
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

# Groq model to use
GROQ_MODEL = "llama-3.3-70b-versatile"

# Embedding model (runs locally)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Zero-shot classification model
CLASSIFIER_MODEL = "facebook/bart-large-mnli"

# Deduplication similarity threshold
DEDUP_THRESHOLD = 0.85

# Number of related articles to show
RELATED_COUNT = 5

# Categories for classification
CATEGORIES = [
    "Technology",
    "Finance",
    "Health",
    "Sports",
    "Politics",
    "Entertainment",
    "Science",
    "Business",
    "World",
    "Education",
]

# Available tones for rewriting
TONES = {
    "Explain like I'm a Venture Capitalist": "You are a sharp venture capitalist. Rewrite the following news in VC language — focus on market opportunity, disruption, TAM, and investment angles.",
    "Explain like I'm 5 years old": "You are explaining news to a 5-year-old child. Use very simple words, short sentences, and fun analogies.",
    "Sarcastic Tech Blogger": "You are a sarcastic tech blogger. Rewrite this news with witty commentary, dry humor, and a slightly cynical take.",
    "Formal / Professional": "You are a professional news editor. Rewrite this news in a formal, objective, and polished tone suitable for a business audience.",
    "Casual / Friendly": "You are a friendly person chatting with a friend. Rewrite this news in a casual, conversational, and approachable tone.",
}

# RSS Feed sources
RSS_FEEDS = {
    "Google News - Top Stories": "https://news.google.com/rss",
    "Google News - Technology": "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGRqTVhZU0FtVnVHZ0pWVXlnQVAB",
    "Google News - Business": "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx6TVdZU0FtVnVHZ0pWVXlnQVAB",
    "Google News - Science": "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRFp0Y1RjU0FtVnVHZ0pWVXlnQVAB",
    "Google News - Health": "https://news.google.com/rss/topics/CAAqIQgKIhtDQkFTRGdvSUwyMHZNR3QwTlRFU0FtVnVLQUFQAQ",
    "Google News - Sports": "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRFp1ZEdvU0FtVnVHZ0pWVXlnQVAB",
}

# SQLite database path
DB_PATH = "news_curator.db"
