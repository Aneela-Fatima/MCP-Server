import os
import trafilatura
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

def clean_html_to_text(html: str) -> str:
    try:
        text = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False,
            favor_recall=False,
        )
        return text or ""
    except Exception as e:
        raise RuntimeError(f"Error cleaning HTML: {e}")

def get_response_from_llm(user_prompt: str, system_prompt: str, model: str) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    client = Groq(api_key=api_key)
    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        model=model,
    )
    return chat_completion.choices[0].message.content