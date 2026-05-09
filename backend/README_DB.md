PostgreSQL connection

Quick setup

- Install dependencies (from project root):

```bash
python -m pip install -r backend/requirements.txt
```

- Set `DATABASE_URL` environment variable, e.g.:

```bash
export DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/recensement_db"
# On Windows (PowerShell):
$env:DATABASE_URL = 'postgresql+psycopg2://postgres:postgres@localhost:5432/recensement_db'
```

- Run the FastAPI app:

```bash
uvicorn backend.app.main:app --reload --port 8000
```

- Verify health endpoint:

```bash
curl http://localhost:8000/health
```
