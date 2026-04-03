from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL


def get_client():
    return Groq(api_key=GROQ_API_KEY)


def summarize_article(title, content):
    prompt = f"Summarize the following news article in 2-3 concise sentences.\n\nHeadline: {title}\n\nContent: {content}"

    client = get_client()
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": "You are a concise news summarizer. Provide a 2-3 sentence summary."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=200,
    )

    return response.choices[0].message.content
