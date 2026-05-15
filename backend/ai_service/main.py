import re
import os
import json
import logging
from typing import Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from database import get_db_connection
from sql_generator import retry_with_fallback, validate_sql, PRIMARY_MODEL
from utils import detect_and_translate_async, query_ollama, build_answer_prompt, ANSWER_SYSTEM_PROMPT


def extract_year(question: str) -> Optional[int]:
    """Extract year from question (1900-2099)."""
    year_pattern = r"(?:^|[^\d])(19|20)(\d{2})(?=[^\d]|$)"
    match = re.search(year_pattern, question, re.IGNORECASE)
    if match:
        return int(match.group(1) + match.group(2))
    return None


# Greeting detection
GREETING_PATTERNS = [
    r"^(hi|hello|hey|hi there|good morning|good evening|good afternoon|greetings|salam|bonjour|bonsoir|مرحبا|اهلا|سلام)$",
    r"^how are you$",
    r"^what can you do$",
    r"^help$",
    r"^who are you$",
]

def is_greeting(question: str) -> bool:
    q_lower = question.lower().strip()
    for pattern in GREETING_PATTERNS:
        if re.match(pattern, q_lower, re.IGNORECASE):
            return True
    return False


# Vague question patterns — catch generic questions that lack a specific metric
VAGUE_PATTERNS = [
    r"إحصاء\s+منطقة", r"census.*region", r"recensement.*r.gion",
    r"إحصاء\s+ال", r"إحصائيات\s+ال",
    r"statistics.*(?:about|for|of)\s+(?:the\s+)?(?:region|area|zone)",
    r"تقارير", r"reports?",
    r"أعطني\s+(?:جميع|كل)\s+", r"give\s+me\s+(?:all|every)\s+",
    r"جميع\s+البيانات", r"all\s+data",
]

def is_vague_question(question: str) -> bool:
    q_lower = question.lower().strip()
    for pattern in VAGUE_PATTERNS:
        if re.search(pattern, q_lower, re.IGNORECASE):
            return True
    return False


# Off-topic detection
OFF_TOPIC_KEYWORDS = [
    "weather", "meteo", "الطقس", "news", "actualite", "أخبار",
    "sport", "رياضة", "music", "موسيقى", "movie", "film", "cinema", "فيلم",
    "recipe", "recette", "وصفات", "politics", "politique", "سياسة",
    "crypto", "bitcoin", "بورصة", "joke", "blague", "نكتة",
    "game", "jeu", "لعبة", "chatgpt", "openai",
]

def is_off_topic(question: str) -> bool:
    q_lower = question.lower()
    for keyword in OFF_TOPIC_KEYWORDS:
        if keyword in q_lower:
            return True
    return False


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="AgrIA Backend", version="3.0")

@app.on_event("startup")
async def startup_event():
    logger.info("Pre-loading Ollama model...")
    try:
        import requests
        timeout = int(os.getenv("OLLAMA_TIMEOUT", "120"))
        ollama_url = os.getenv("OLLAMA_URL", "http://ollama:11434/api/generate")
        requests.post(
            ollama_url,
            json={"model": PRIMARY_MODEL, "prompt": "SELECT 1;", "stream": False},
            timeout=timeout,
        )
        logger.info(f"Model {PRIMARY_MODEL} pre-loaded successfully!")
    except Exception as e:
        logger.warning(f"Could not pre-load model: {e}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"success": False, "error": "Internal server error"})

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

MAX_ROWS = 1000


class SQLRequest(BaseModel):
    sql: str

class ChatRequest(BaseModel):
    message: str

class AskRequest(BaseModel):
    message: str
    natural_answer: bool = True
    return_sql: bool = True


def is_safe_query(sql_query: str) -> bool:
    is_valid, _ = validate_sql(sql_query)
    return is_valid

def add_limit_if_missing(sql: str, max_rows: int = MAX_ROWS) -> str:
    sql = sql.strip().rstrip(";")
    if re.search(r"\bLIMIT\s+\d+\b", sql, re.IGNORECASE):
        return sql
    return f"{sql} LIMIT {max_rows}"


@app.get("/health")
def health_check():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
                tables = [row[0] for row in cur.fetchall()]
        return {"status": "ok", "tables_count": len(tables), "tables": tables}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/execute-sql")
def execute_sql(body: SQLRequest):
    sql = body.sql.strip()
    if not is_safe_query(sql):
        raise HTTPException(status_code=403, detail="Only SELECT / WITH read queries are allowed.")
    safe_sql = add_limit_if_missing(sql)
    try:
        with get_db_connection() as conn:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute(safe_sql)
                if cur.description:
                    columns = [desc[0] for desc in cur.description]
                    rows = cur.fetchall()
                    data = [dict(zip(columns, row)) for row in rows]
                    return {"success": True, "count": len(data), "data": data}
                return {"success": True, "count": 0, "data": []}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SQL Error: {str(e)}")


@app.post("/ask")
async def ask(body: AskRequest):
    try:
        original_message = body.message.strip()
    except Exception:
        return {"success": False, "error": "Invalid request"}

    if not original_message:
        return {"success": False, "error": "Message cannot be empty."}

    # Handle greetings
    if is_greeting(original_message):
        return {
            "success": True,
            "question": {"original": original_message, "translated_to_en": original_message, "detected_lang": "en", "detected_year": None},
            "answer": "Hi! I am AgrIA, an AI assistant specialized in the Algerian Agricultural Census database. I can answer questions about farms, farmers, crops, livestock, equipment, and more in Arabic, French, or English. How can I help you?",
            "data": {"count": 0, "rows": []},
        }

    # Handle off-topic
    if is_off_topic(original_message):
        return {
            "success": True,
            "question": {"original": original_message, "translated_to_en": original_message, "detected_lang": "en", "detected_year": None},
            "answer": "I can only answer questions related to the Algerian Agricultural Census database. Please ask about farms, farmers, crops, livestock, equipment, or other agricultural topics.",
            "data": {"count": 0, "rows": []},
        }

    # Handle vague questions — ask for clarification instead of failing after 45s
    if is_vague_question(original_message):
        msg_ar = "يرجى توضيح سؤالك. ماذا تريد أن تعرف بالضبط؟ مثال: عدد المستغلات، المساحة الزراعية، عدد المواشي، المحاصيل، إلخ."
        msg_fr = "Veuillez préciser votre question. Que voulez-vous savoir exactement ? Exemple : nombre d'exploitations, superficie agricole, cheptel, cultures, etc."
        msg_en = "Please clarify your question. What exactly would you like to know? Example: number of farms, agricultural area, livestock, crops, etc."
        detected_lang = "ar" if sum(1 for c in original_message if "\u0600" <= c <= "\u06FF") > len(original_message) * 0.3 else "fr" if any(c in original_message for c in "éèàùçôîûêâïëüö") else "en"
        msg = {"ar": msg_ar, "fr": msg_fr, "en": msg_en}.get(detected_lang, msg_en)
        return {
            "success": True,
            "question": {"original": original_message, "translated_to_en": original_message, "detected_lang": detected_lang, "detected_year": None},
            "answer": msg,
            "data": {"count": 0, "rows": []},
        }

    # Translate and detect language
    try:
        translation = await detect_and_translate_async(original_message)
        question_en = translation.get("translated") or original_message
        source_lang = translation.get("source_lang") or "en"
    except Exception as e:
        logger.warning(f"Translation failed: {e}")
        question_en = original_message
        source_lang = "en"
    year = extract_year(original_message)
    
    logger.info(f"[ASK] original='{original_message[:60]}...' en='{question_en[:60]}...' lang={source_lang} year={year}")

    # Try template FIRST (fast path), then LLM (slow)
    from sql_generator import get_template_sql
    template_sql = get_template_sql(original_message)
    used_template = False
    if template_sql:
        is_valid, error = validate_sql(template_sql)
        if is_valid:
            logger.info(f"[ASK] Using TEMPLATE for: {original_message[:50]}...")
            sql = template_sql
            used_template = True
        else:
            logger.warning(f"[ASK] Template SQL invalid: {error}")
            return {"success": False, "error": f"Invalid template SQL: {error}"}
    else:
        # No template match, try LLM
        sql = retry_with_fallback(question_en, year=year)

    if not sql:
        return {"success": False, "error": "Could not generate a valid SQL query for your question. Please try rephrasing it."}

    is_valid, error = validate_sql(sql)
    if not is_valid:
        return {"success": False, "error": f"Invalid SQL generated: {error}"}

    safe_sql = add_limit_if_missing(sql)

    # Execute SQL
    try:
        with get_db_connection() as conn:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute(safe_sql)
                if cur.description:
                    columns = [desc[0] for desc in cur.description]
                    rows = cur.fetchall()
                    data = [dict(zip(columns, row)) for row in rows]
                else:
                    data = []
    except Exception as e:
        logger.error(f"SQL execution error: {e}")
        return {"success": False, "error": f"Database error: {str(e)}"}

    # Generate natural language answer (skip LLM for templates — fast path)
    natural_answer = None
    if body.natural_answer and not used_template:
        if not data:
            if source_lang == "ar":
                natural_answer = "لم يتم العثور على أي نتائج."
            elif source_lang == "fr":
                natural_answer = "Aucun résultat trouvé."
            else:
                natural_answer = "No results found."
        else:
            try:
                answer_prompt = build_answer_prompt(original_message, safe_sql, data, source_lang)
                timeout = int(os.getenv("OLLAMA_TIMEOUT", "120"))
                result = query_ollama(
                    prompt=answer_prompt,
                    model_name=PRIMARY_MODEL,
                    system=ANSWER_SYSTEM_PROMPT,
                    timeout=timeout,
                    num_predict=500,
                )
                if result:
                    natural_answer = result[:1000].strip()
            except Exception as e:
                logger.warning(f"Answer generation failed: {e}")

    # Fallback answer if LLM failed (or template used)
    if not natural_answer and data:
        count = len(data)
        if used_template:
            from sql_generator import get_answer_template, match_template
            template_key = match_template(original_message)
            if template_key and count == 1 and len(data[0]) == 1:
                value = list(data[0].values())[0]
                localized = get_answer_template(template_key, source_lang, value)
                if localized:
                    natural_answer = localized
        if not natural_answer:
            if count == 1 and len(data[0]) == 1:
                value = list(data[0].values())[0]
                if source_lang == "ar":
                    natural_answer = f"النتيجة: {value}"
                elif source_lang == "fr":
                    natural_answer = f"Résultat: {value}"
                else:
                    natural_answer = f"Result: {value}"
            else:
                if source_lang == "ar":
                    natural_answer = f"تم العثور على {count} نتيجة."
                elif source_lang == "fr":
                    natural_answer = f"{count} résultats trouvés."
                else:
                    natural_answer = f"Found {count} results."

    response = {
        "success": True,
        "question": {
            "original": original_message,
            "translated_to_en": question_en,
            "detected_lang": source_lang,
            "detected_year": year,
        },
        "answer": natural_answer,
        "data": {"count": len(data), "rows": data, "sql": safe_sql},
        "sql": safe_sql,
    }
    return response


@app.post("/chat")
def chat(body: ChatRequest):
    """Direct LLM chat endpoint."""
    try:
        timeout = int(os.getenv("OLLAMA_TIMEOUT", "120"))
        response = query_ollama(
            body.message,
            model_name=PRIMARY_MODEL,
            timeout=timeout,
            num_predict=1000,
        )
        return {"response": response or "No response from model."}
    except Exception as e:
        return {"response": f"Error: {str(e)}"}


@app.get("/", response_class=HTMLResponse)
def web_gui():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return HTMLResponse(content="<h1>AgrIA Backend</h1><p>Frontend not found. API is running.</p>", status_code=404)