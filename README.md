# Banking Agent Prototype

A RAG-based banking chatbot that answers customer queries using a curated knowledge base and Google Gemini.

**Stack:** FastAPI / Streamlit / Gemini API / Cloud Run

## How it works

1. User asks a question through the Streamlit frontend.
2. The backend retrieves the most relevant FAQ documents using keyword matching.
3. Retrieved context + the question are sent to Gemini, which generates an answer.
4. The answer and source references are displayed to the user.

## Project structure

```
├── backend/
│   ├── app.py               # FastAPI routes
│   ├── gemini_client.py      # Gemini API wrapper with retry logic
│   ├── prompt_builder.py     # Prompt template
│   ├── retrieval.py          # Document retrieval (keyword scoring)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── streamlit_app.py      # Chat UI
│   ├── requirements.txt
│   └── Dockerfile
├── data/
│   └── faqs/                 # Knowledge base (13 txt files)
├── deploy.bat                # GCP deploy script (Windows)
├── deploy.sh                 # GCP deploy script (Linux/Mac)
├── easy-deploy.bat           # Simplified deploy (Windows)
├── run-local.bat             # Run locally (Windows)
├── .env.example              # Env var template
└── CHECKLIST.md              # Pre-deployment checklist
```

## Quick start

```bash
# 1. clone and enter the project
git clone https://github.com/vv8446931264-max/Banking_Agent.git
cd Banking_Agent

# 2. create a virtual environment
python -m venv .venv
source .venv/bin/activate        # linux/mac
.venv\Scripts\activate           # windows

# 3. install backend deps
pip install -r backend/requirements.txt

# 4. set up env vars
cp .env.example .env
# edit .env and add your Gemini API key

# 5. start the backend
cd backend
uvicorn app:app --reload --port 8000

# 6. (in another terminal) start the frontend
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Or on Windows, just run `run-local.bat`.

## Deploy to GCP Cloud Run

See [CHECKLIST.md](CHECKLIST.md) for prerequisites, then:

```bash
# set your credentials
export GEMINI_API_KEY=your_key
export GCP_PROJECT_ID=your_project_id

# deploy (linux/mac)
chmod +x deploy.sh && ./deploy.sh

# deploy (windows)
easy-deploy.bat
```

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | yes | Google Gemini API key |
| `GCP_PROJECT_ID` | for deploy | GCP project ID |
| `GEMINI_BASE_URL` | no | Gemini endpoint (has default) |
| `BACKEND_URL` | no | Backend URL (defaults to localhost) |

## License

MIT
