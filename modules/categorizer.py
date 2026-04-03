from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL, CATEGORIES
from modules.database import get_articles_without_category, update_article_category

CATEGORIES_STR = ", ".join(CATEGORIES)


def categorize_batch(articles_batch):
    """Categorize up to 10 articles in a single API call."""
    client = Groq(api_key=GROQ_API_KEY)

    numbered_list = ""
    for i, article in enumerate(articles_batch, 1):
        title = article["title"][:120]
        content = (article.get("content") or "")[:80]
        numbered_list += f"{i}. {title} - {content}\n"

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    f"You are a strict news article categorizer. "
                    f"Categories: {CATEGORIES_STR}. "
                    f"For each numbered article, respond with EXACTLY: the number, a period, a space, then the category. "
                    f"One per line. Use ONLY categories from the list above. "
                    f"Do NOT default to Technology unless the article is truly about tech. "
                    f"Example:\n1. Sports\n2. Finance\n3. Health"
                ),
            },
            {"role": "user", "content": numbered_list},
        ],
        temperature=0,
        max_tokens=300,
    )

    result_text = response.choices[0].message.content.strip()
    categories = {}

    # Build a lowercase lookup for exact matching
    cat_lower = {c.lower(): c for c in CATEGORIES}

    for line in result_text.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Parse "1. Category" or "1: Category"
        parts = line.replace(":", ".").split(".", 1)
        if len(parts) < 2:
            continue
        try:
            num = int(parts[0].strip())
        except ValueError:
            continue
        cat_text = parts[1].strip().lower()
        # Exact match first
        if cat_text in cat_lower:
            categories[num] = cat_lower[cat_text]
        else:
            # Partial match
            for key, val in cat_lower.items():
                if key in cat_text:
                    categories[num] = val
                    break

    return categories


def categorize_new_articles():
    articles = get_articles_without_category()
    if not articles:
        return 0

    count = 0
    for i in range(0, len(articles), 10):
        batch = articles[i : i + 10]
        try:
            categories = categorize_batch(batch)
            for j, article in enumerate(batch, 1):
                cat = categories.get(j, "World")
                update_article_category(article["id"], cat)
                count += 1
        except Exception:
            for article in batch:
                update_article_category(article["id"], "World")
                count += 1

    return count
