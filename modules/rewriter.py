from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL, TONES


def get_client():
    return Groq(api_key=GROQ_API_KEY)


def rewrite_article(title, content, tone_name, custom_tone=None):
    if tone_name == "Custom" and custom_tone:
        system_prompt = f"You are rewriting news in this style: {custom_tone}. Rewrite the following news headline and summary in that style."
    elif tone_name in TONES:
        system_prompt = TONES[tone_name]
    else:
        system_prompt = "Rewrite the following news in a neutral tone."

    user_prompt = f"Headline: {title}\n\nContent: {content}\n\nRewrite the headline and a short summary (2-3 sentences) in the specified tone."

    client = get_client()
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=300,
    )

    return response.choices[0].message.content
