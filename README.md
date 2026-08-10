# RAG Assistant

A retrieval-augmented generation (RAG) app: upload documents, then ask
questions and get answers grounded only in what those documents actually
say — the model is instructed to say "I don't know" rather than guess, and
every answer cites which excerpt it came from.

![RAG Assistant screenshot](docs/screenshot.png)

## How it works

1. **Upload** — a document (`.txt` or `.pdf`) is split into overlapping text
   chunks and embedded locally with a sentence-transformers model (no API
   cost for indexing).
2. **Ask** — the question is embedded the same way, and the most similar
   chunks are retrieved via cosine similarity.
3. **Answer** — those chunks are sent to Claude (Anthropic API) as context,
   along with the question. Claude answers using only that context and
   cites its sources.

## Stack

- **Backend:** Python, FastAPI, sentence-transformers (local embeddings),
  Anthropic API (generation), pypdf (PDF text extraction)
- **Frontend:** Next.js (App Router), TypeScript, Tailwind CSS
- **Tests:** pytest, with the Anthropic call mocked so the suite runs
  without an API key or network access

## Project structure

```
rag-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py       # API routes
│   │   ├── chunking.py   # text splitting
│   │   ├── store.py      # in-memory embeddings + cosine search
│   │   └── rag.py        # retrieval + Claude call
│   └── tests/
└── frontend/
    ├── app/
    ├── components/        # DocumentUploader, ChatPanel
    └── lib/api.ts
```

## Running locally

### Backend

```bash
cd backend
python -m venv venv
./venv/Scripts/activate   # venv/bin/activate on macOS/Linux
pip install -r requirements.txt
cp .env.example .env      # add your ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8001
```

Get an API key at [console.anthropic.com](https://console.anthropic.com/).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App available at `http://localhost:3000`.

## Running tests

```bash
cd backend
pytest -v
```

The retrieval and chunking logic is fully tested; the Anthropic API call is
mocked, so no key is required to run the suite.

## API endpoints

| Endpoint | Description |
|---|---|
| `GET /health` | Health check |
| `POST /documents` | Upload a `.txt` or `.pdf` file |
| `GET /documents` | List uploaded documents |
| `POST /ask` | `{"question": "..."}` → grounded answer with sources |

## Possible next steps

- Persist embeddings (currently in-memory, reset on restart)
- Support more file types (`.docx`, `.md`)
- Multi-turn conversation memory
- Deploy backend (Railway/Render) and frontend (Vercel)
