# AgrIA — Agricultural Census AI Assistant

A natural language interface for the Algerian Agricultural Census database. Ask questions in Arabic, French, or English and get instant answers with visualizations.

## Features

- **Multilingual**: Arabic (العربية), French, English
- **Smart SQL Generation**: LLM first with template fallback for reliability
- **Visualizations**: Interactive charts (pie, bar, line) for data queries
- **Secure**: Read-only queries, parameterized input, row limits

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env  # Edit with your database URL

# Run server
uvicorn main:app --host 0.0.0.0 --port 8000

# Open in browser
http://localhost:8000
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection | `postgresql://user:pass@localhost:5432/agriculture_db` |
| `OLLAMA_MODEL` | LLM model | `qwen2.5-coder:7b-instruct` |
| `OLLAMA_FALLBACK` | Backup model | `sqlcoder:7b` |
| `OLLAMA_TIMEOUT` | LLM timeout (s) | `120` |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Database connection check |
| `/ask` | POST | Natural language → SQL → Results |
| `/execute-sql` | POST | Execute raw SELECT query |
| `/` | GET | Web UI |

## Example Queries

```bash
# Arabic
curl -X POST http://localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"message": "كم عدد المزارع؟"}'

# French
curl -X POST http://localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"message": "combien de wilayas?"}'

# English
curl -X POST http://localhost:8000/ask -H "Content-Type: application/json" \
  -d '{"message": "how many farms by wilaya?"}'
```

## Project Structure

```
agr-ai/
├── main.py              # FastAPI application
├── sql_generator.py   # SQL generation (LLM + templates)
├── utils.py            # Translation, Ollama client
├── database.py        # PostgreSQL connection
├── frontend/          # Web UI (HTML/CSS/JS)
├── CREATE_DB.sql     # Database schema
└── requirements.txt
```

## Requirements

- Python 3.10+
- PostgreSQL with census data
- Ollama running locally

## License

MIT
