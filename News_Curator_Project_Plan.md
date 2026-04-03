# News Curator AI - Complete Project Documentation

## 1. Project Overview

**Project Title:** News Curator AI Agent

**Description:** An intelligent AI agent that scans RSS feeds and news APIs, filters articles based on user-selected topics and categories, removes duplicate stories, detects trending topics, and rewrites news in a user-chosen tone. Users can also get on-demand summaries and view related articles. Built with a Python Flask backend and a newspaper-style HTML/CSS/JS frontend, deployed on Railway.

**Problem Statement:** Users are overwhelmed by the volume of news from multiple sources. Most news feeds show everything without personalization, contain duplicate stories across outlets, and lack the ability to present information in a preferred reading style. There is a need for an intelligent system that curates, filters, deduplicates, and personalizes news content.

**Objective:** To build an AI-powered news curation agent that:
- Fetches news from multiple RSS feeds and news APIs
- Filters and sorts articles by user-selected topics and categories
- Removes duplicate stories across sources
- Detects trending topics
- Rewrites news in a user-chosen tone/persona
- Provides on-demand article summarization
- Recommends related articles
- Runs autonomously with realtime auto-fetching

---

## 2. Features

### 2.1 RSS/News API Ingestion (Core)
- Pulls articles from multiple RSS feeds and Google News RSS
- Extracts article title, content, source, published date, and URL
- Strips HTML tags from RSS content for clean text display
- Runs automatically every 3 minutes via a background thread, or on user request
- Stores fetched articles in SQLite to avoid re-fetching

### 2.2 Topic Filtering (Core)
- User selects topics of interest from predefined categories
- User can also enter custom keywords (e.g., "electric vehicles", "startups")
- Articles are filtered and ranked by relevance using sentence embeddings and cosine similarity
- Only articles matching the user's interests are displayed

### 2.3 Tone Rewriting (Core)
- Rewrites article headlines and summaries in a user-chosen persona/tone
- Available tones:
  - "Explain like I'm a Venture Capitalist"
  - "Explain like I'm 5 years old"
  - "Sarcastic Tech Blogger"
  - "Formal / Professional"
  - "Casual / Friendly"
  - Custom user-defined tone
- Powered by Groq API (Llama 3.3 70B model)
- User selects tone from a dropdown in the sidebar

### 2.4 Deduplication
- Clusters similar stories from different news sources into a single item
- Process:
  1. Generate sentence embeddings for each article title + description
  2. Compute pairwise cosine similarity
  3. Group articles with similarity above a threshold (0.85) using union-find clustering
  4. Display the best version and note other sources
- Prevents the user from seeing the same story repeated 5 times from 5 sources
- **AI Technique:** Semantic similarity, cosine distance, union-find clustering

### 2.5 Trending Detection
- Detects topics that are spiking across multiple news sources
- Process:
  1. Extract keywords from all fetched articles using TF-IDF
  2. Count keyword frequency across sources and time windows
  3. Identify keywords/topics with unusually high frequency
  4. Display a "Trending" section in the sidebar with numbered rankings
- Helps users discover what's hot right now without manually browsing
- **AI Technique:** TF-IDF, frequency analysis, keyword extraction

### 2.6 Category Sorting
- Automatically tags each article into categories: Technology, Finance, Health, Sports, Politics, Entertainment, Science, Business, World, Education
- Works even if the original source doesn't provide category metadata
- Uses Groq LLM batch categorization (10 articles per API call for efficiency)
- User can filter the entire feed by category using navigation tabs
- **AI Technique:** LLM-based classification, prompt engineering

### 2.7 Summarization (On-Demand)
- Articles are displayed with headline and source by default
- Each article has a "Summarize" button
- When clicked, the Groq API generates a 2-3 line summary of the full article
- On-demand approach saves API calls — only summarizes what the user actually wants to read
- **AI Technique:** Abstractive summarization via LLM

### 2.8 Display Related News
- When a user clicks "Related" on an article, 3-5 related articles are shown below
- Process:
  1. Compute the sentence embedding of the selected article
  2. Calculate cosine similarity with all other articles in the database
  3. Return the top 3-5 most similar articles
  4. Display as related items with similarity scores
- Helps users explore topics in depth without searching manually
- **AI Technique:** Semantic similarity, nearest neighbor search, embeddings

### 2.9 Realtime Auto-Fetching
- Background daemon thread automatically fetches new articles every 3 minutes
- Generates embeddings, categorizes, and deduplicates — all without user intervention
- Frontend polls the server every 30 seconds for new data
- Live indicator in the top bar shows fetch status (LIVE / FETCHING / PAUSED)
- Toast notifications alert users when new articles arrive
- **Technique:** Python threading, daemon threads, AJAX polling

---

## 3. System Architecture

```
+-----------------------------------------------------+
|                    USER INTERFACE                     |
|          (Flask + HTML/CSS/JS Web Application)        |
|  - Newspaper-style layout with category nav tabs     |
|  - Sidebar: search, tone, trending, controls         |
|  - Realtime updates via AJAX polling (30s)           |
|  - Toast notifications for new articles              |
+---------------------------+-------------------------+
                            |
                            v
+---------------------------+-------------------------+
|                   FLASK API SERVER                    |
|  - RESTful API endpoints                             |
|  - Background auto-fetch thread (every 3 min)        |
|  - Gunicorn WSGI server (production)                 |
+---------------------------+-------------------------+
                            |
                            v
+---------------------------+-------------------------+
|                   INGESTION MODULE                   |
|  - feedparser (RSS feeds)                            |
|  - Google News RSS (no API key)                      |
|  - Fetches title, content, source, date, URL         |
|  - Strips HTML tags from content                     |
|  - Stores raw articles in SQLite                     |
+---------------------------+-------------------------+
                            |
                            v
+---------------------------+-------------------------+
|                 PROCESSING PIPELINE                  |
|                                                      |
|  +----------------+  +----------------------------+  |
|  | Category       |  | Embedding Generation       |  |
|  | Tagging        |  | (sentence-transformers)    |  |
|  | (Groq LLM     |  | all-MiniLM-L6-v2           |  |
|  |  batch calls)  |  +----------------------------+  |
|  +----------------+                                  |
|                                                      |
|  +----------------+  +----------------------------+  |
|  | Deduplication  |  | Trending Detection         |  |
|  | (cosine sim +  |  | (TF-IDF + frequency        |  |
|  |  union-find)   |  |  analysis)                  |  |
|  +----------------+  +----------------------------+  |
|                                                      |
|  +----------------+  +----------------------------+  |
|  | Topic          |  | Related News               |  |
|  | Filtering      |  | (nearest neighbor          |  |
|  | (embedding     |  |  search on embeddings)     |  |
|  |  similarity)   |  +----------------------------+  |
|  +----------------+                                  |
+---------------------------+-------------------------+
                            |
                            v
+---------------------------+-------------------------+
|                    LLM MODULE                        |
|                  (Groq API - Free)                   |
|  - Tone rewriting (Llama 3.3 70B)                   |
|  - On-demand summarization                           |
|  - Batch category tagging (10 per call)              |
+---------------------------+-------------------------+
                            |
                            v
+---------------------------+-------------------------+
|                     DATABASE                         |
|                     (SQLite)                         |
|  - Raw articles                                      |
|  - Embeddings cache (BLOB)                           |
|  - Category tags                                     |
|  - Cluster IDs (dedup groups)                        |
+-----------------------------------------------------+
```

---

## 4. Tech Stack

| Component | Tool | Cost |
|---|---|---|
| **Language** | Python 3.11 | Free |
| **Backend** | Flask | Free |
| **Frontend** | HTML + CSS + JavaScript | Free |
| **Production Server** | Gunicorn | Free |
| **News Sources** | feedparser, Google News RSS | Free, no API key |
| **LLM** | Groq API (Llama 3.3 70B) | Free tier |
| **Embeddings** | sentence-transformers (`all-MiniLM-L6-v2`) | Free, runs locally |
| **Keyword Extraction** | scikit-learn (TF-IDF), Python collections | Free |
| **Database** | SQLite (built into Python) | Free |
| **Deployment** | Railway | Free tier |
| **Version Control** | GitHub | Free |

### Python Libraries Required

```
flask
gunicorn
feedparser
requests
groq
sentence-transformers
scikit-learn
numpy
torch
```

---

## 5. Data Flow

```
1. SERVER starts
   |-- Flask web server starts on port
   |-- Background daemon thread starts (auto-fetch every 3 min)
   |
2. INGESTION fetches articles (auto or manual)
   |-- Parses RSS feeds using feedparser
   |-- Fetches from Google News RSS based on keywords
   |-- Strips HTML tags from content
   |-- Stores raw articles in SQLite
   |
3. PROCESSING pipeline runs
   |-- Generate embeddings for all articles (sentence-transformers)
   |-- Auto-tag categories via Groq LLM (batch of 10)
   |-- Deduplicate (cosine similarity > 0.85 = same story, union-find clustering)
   |-- Detect trending topics (TF-IDF frequency spike)
   |
4. FRONTEND polls for updates (every 30 seconds)
   |-- Checks article count via /api/stats
   |-- If new articles found, refreshes the feed
   |-- Shows toast notification: "+N new articles added"
   |
5. USER interacts
   |-- Browse by category tabs
   |-- Filter by keywords (embedding similarity ranking)
   |-- Click "Summarize" -> Groq API generates summary
   |-- Click "Rewrite" -> Groq API rewrites in chosen tone
   |-- Click "Related" -> Show 5 most similar articles
```

---

## 6. Database Schema

### articles table
| Column | Type | Description |
|---|---|---|
| id | INTEGER (PK) | Auto-increment ID |
| title | TEXT | Article headline |
| content | TEXT | Full article text (HTML stripped) |
| source | TEXT | Source name (e.g., "BBC", "TechCrunch") |
| url | TEXT (UNIQUE) | Original article URL |
| published_date | TEXT | Publication date |
| category | TEXT | Auto-assigned category via Groq LLM |
| embedding | BLOB | Cached 384-dim sentence embedding (float32) |
| cluster_id | INTEGER | Dedup cluster group (union-find) |
| fetched_at | DATETIME | When the article was fetched |

### user_preferences table
| Column | Type | Description |
|---|---|---|
| id | INTEGER (PK) | Auto-increment ID |
| topics | TEXT | Comma-separated topics |
| keywords | TEXT | Custom keywords |
| tone | TEXT | Selected tone/persona |

---

## 7. AI Concepts Covered

| Feature | AI Concept | How It Works |
|---|---|---|
| **Topic Filtering** | Semantic similarity, vector search | Embed user keywords and article text, rank by cosine similarity |
| **Tone Rewriting** | LLM, NLP generation, prompt engineering | Prompt Groq LLM with persona instructions + article content |
| **Summarization** | Abstractive summarization | LLM condenses full article into 2-3 sentences |
| **Deduplication** | Clustering, cosine similarity | Group articles with embedding similarity > threshold using union-find |
| **Category Tagging** | LLM-based classification | Batch classify articles using Groq LLM prompt engineering |
| **Trending Detection** | TF-IDF, frequency analysis | Extract keywords, count frequency spikes across sources |
| **Related News** | Nearest neighbor search, embeddings | Find articles with highest embedding similarity to current one |

---

## 8. UI Layout (Flask + HTML/CSS/JS)

```
+----------------------------------------------------------+
| [dark top bar]  Thursday, April 3, 2026    LIVE - Updated 2m ago |
+----------------------------------------------------------+
|                                                          |
|              THE NEWS CURATOR                             |
|   Intelligent Curation · AI-Powered · Personalized       |
|                                                          |
+----------------------------------------------------------+
| [All] [Tech] [Finance] [Health] [Sports] [Politics] ...  |
+----------------------------------------------------------+
|                                      |                   |
|  ARTICLES (left column)              | SIDEBAR (right)   |
|                                      |                   |
|  TECHNOLOGY                          | TRENDING          |
|  OpenAI Raises $10B in New Round     | 1. AI       12    |
|  Source: TechCrunch | 2 hours ago    | 2. Elections 8    |
|  "OpenAI has secured a massive..."   | 3. Bitcoin   6    |
|                                      |                   |
|  [Rewrite] [Summarize] [Related]     | SEARCH            |
|  [Read Original →]                   | [keywords input]  |
|                                      |                   |
|  ─────────────────────────────────   | PREFERENCES       |
|                                      | Tone: [dropdown]  |
|  SPORTS                              |                   |
|  India's GDP Growth Hits 7.2%        | [Fetch News]      |
|  Source: Economic Times | 5 hrs ago  | [Clear All]       |
|                                      | 760 articles      |
|  [Rewrite] [Summarize] [Related]     |                   |
|  [Read Original →]                   |                   |
|                                      |                   |
+----------------------------------------------------------+
| News Curator AI · Powered by Groq, Sentence Transformers |
+----------------------------------------------------------+
```

---

## 9. Key Points for AI Viva/Report

### AI Techniques Used
- **Embedding-based semantic filtering** — sentence-transformers encode text into 384-dimensional vectors for similarity comparison
- **LLM prompt engineering** — carefully crafted prompts for tone rewriting, summarization, and batch categorization via Groq API
- **LLM-based classification** — categorize articles into 10 categories using batch Groq LLM calls (10 per request)
- **Cosine similarity for deduplication** — detect duplicate stories across sources by comparing embedding vectors, grouped via union-find clustering
- **TF-IDF for trending detection** — identify keywords with unusually high frequency across news sources
- **Nearest neighbor search** — find related articles by computing embedding distances

### Evaluation Metrics
- **Summarization:** ROUGE score (comparing generated summaries with reference summaries)
- **Category Tagging:** Accuracy, Precision, Recall (compare auto-tags with manual labels)
- **Deduplication:** Precision (are grouped articles actually about the same story?)
- **Related News:** User relevance rating (are suggested articles actually related?)

### Why This Qualifies as an AI Agent
This system qualifies as an intelligent agent because it:
1. **Perceives** — scans and ingests news from multiple RSS feeds automatically every 3 minutes
2. **Reasons** — filters, classifies, deduplicates, and ranks articles using AI models
3. **Acts** — rewrites content in chosen tone, generates summaries, recommends related articles
4. **Adapts** — responds to user preference changes in real-time
5. **Autonomous** — background thread continuously fetches and processes news without human intervention

---

## 10. Project Structure

```
news-curator-ai/
|
|-- app.py                  # Flask backend with API routes + background auto-fetcher
|-- requirements.txt        # Python dependencies
|-- Procfile                # Railway start command
|-- nixpacks.toml           # Railway build config
|-- render.yaml             # Render config (backup)
|
|-- templates/
|   |-- index.html          # Full newspaper-style frontend (HTML/CSS/JS)
|
|-- modules/
|   |-- ingestion.py        # RSS feed fetching + HTML stripping
|   |-- embeddings.py       # Sentence embedding generation and caching
|   |-- dedup.py            # Deduplication logic (cosine similarity + union-find)
|   |-- categorizer.py      # Batch category tagging via Groq LLM
|   |-- trending.py         # Trending topic detection (TF-IDF)
|   |-- rewriter.py         # Tone rewriting via Groq API
|   |-- summarizer.py       # On-demand summarization via Groq API
|   |-- related.py          # Related news recommendation (nearest neighbor)
|   |-- database.py         # SQLite database operations
|
|-- config.py               # API keys, RSS feed URLs, settings
|-- news_curator.db         # SQLite database (auto-created)
```

---

## 11. Deployment (Railway)

### Steps to Deploy
1. Push code to a GitHub repository
2. Install Railway CLI: `npm install -g @railway/cli`
3. Login: `railway login`
4. Initialize project: `railway init --name NewsCuratorAI`
5. Link service: `railway service NewsCuratorAI`
6. Set environment variable: `railway variables set GROQ_API_KEY=your_key_here`
7. Generate domain: `railway domain`
8. Deploy: `railway up`

### Live URL
**https://newscuratorai-production.up.railway.app**

### GitHub Repository
**https://github.com/poojasriram09/NewsCurator**

### requirements.txt
```
flask
gunicorn
feedparser
requests
groq
sentence-transformers
scikit-learn
numpy
torch
```

---

## 12. Future Enhancements (Optional)

- Sentiment analysis (positive/negative/neutral tagging)
- Daily digest email notifications
- User preference learning (track clicks to refine recommendations)
- Multi-language translation support
- Fake news / credibility scoring
- Interactive chat ("Tell me more about this story")
