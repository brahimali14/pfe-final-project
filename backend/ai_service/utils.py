import os
import logging
import asyncio
import requests
from deep_translator import GoogleTranslator

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "120"))

ANSWER_SYSTEM_PROMPT = (
    "You are an agricultural data assistant for the Algerian Agricultural Census. "
    "Summarize database query results clearly and concisely in the user's language. "
    "Be factual and direct. Do not make up data not present in the results. "
    "If the result is a single number, state it clearly. "
    "If there are multiple rows, summarize the key insights."
)


def translate_text(text: str, to_lang: str = "en") -> str:
    """Synchronous translation using deep-translator."""
    if not text or not text.strip():
        return text
    
    # Fix: replace words that should NOT be translated
    word_fixes = {
        "الولايات": "wilayas",
        "ولاية": "wilaya",
        "بلديات": "communes",
        "بلدية": "commune",
        "مزارع": "farms",
        "مزرعة": "farm",
        "مستغلين": "farmers",
        "مستغل": "farmer",
    }
    
    fix_text = text
    for ar, en in word_fixes.items():
        fix_text = fix_text.replace(ar, en)
    
    try:
        translator = GoogleTranslator(source="auto", target=to_lang)
        return translator.translate(fix_text)
    except Exception as e:
        logger.warning(f"Translation failed: {e}")
        return text


async def detect_and_translate_async(question: str) -> dict:
    """Detect language and translate to English asynchronously."""
    try:
        translated = await asyncio.to_thread(translate_text, question, "en")

        # Language detection heuristic
        arabic_chars = sum(1 for c in question if "\u0600" <= c <= "\u06FF")
        if arabic_chars > len(question) * 0.3:
            source_lang = "ar"
        elif any(c in question for c in "éèàùçôîûêâïëüö"):
            source_lang = "fr"
        else:
            source_lang = "en"

        return {"translated": translated, "source_lang": source_lang}
    except Exception as e:
        logger.warning(f"Async translation failed: {e}")
        return {"translated": question, "source_lang": "en"}


def query_ollama(
    prompt: str,
    model_name: str,
    system: str = None,
    timeout: int = None,
    num_predict: int = 800,
) -> str:
    """Query Ollama /api/generate and return the response text."""
    if timeout is None:
        timeout = OLLAMA_TIMEOUT

    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "num_predict": num_predict,
        },
    }
    if system:
        payload["system"] = system

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=timeout)
        response.raise_for_status()
        result = response.json()
        return result.get("response", "").strip()
    except Exception as e:
        logger.error(f"Ollama query failed: {e}")
        return None


def build_answer_prompt(question: str, sql: str, data: list, lang: str) -> str:
    """Build a prompt for the LLM to generate a natural language answer."""
    data_sample = data[:15]
    data_str = str(data_sample)

    lang_instruction = {
        "ar": "أجب باللغة العربية. قدم ملخصًا واضحًا للبيانات.",
        "fr": "Répondez en français. Fournissez un résumé clair des données.",
    }.get(lang, "Answer in English. Provide a clear summary of the data.")

    return f"""User question: "{question}"

SQL query executed:
{sql}

Query results (showing up to {len(data_sample)} rows):
{data_str}

{lang_instruction}
Rules:
- Base your answer ONLY on the data shown above
- Do not mention SQL or technical details
- If there is one clear number, state it directly
- If there are multiple values, highlight the most important ones
- Keep it concise (2-4 sentences maximum)"""