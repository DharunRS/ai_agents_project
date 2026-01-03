# AI Agents Project

A Python backend with FastAPI implementing four agents:
- Agent 1: Weather Intelligence (OpenWeatherMap)
- Agent 2: Document Understanding (MVP — text keyword/regex)
- Agent 3: Meeting Scheduling + Weather Reasoning
- Agent 4: Natural Language → Database Query (rule-based)

## Setup

1. Python 3.11+ recommended
2. Create virtual env and install deps: pip install -r requirements.txt
3. Set `OPENWEATHER_API_KEY` in your environment (or a .env loaded by your shell).
4. Run:uvicorn app.main:app --reload


## Endpoints

- GET `/weather?query=Weather in Chennai tomorrow`
- POST `/meetings/schedule-if-good?city=Chennai`
- POST `/nlq` (JSON: `{ "query": "Do we have any meetings today?" }`)
- POST `/documents/ask` (form-data: `file`, `question`)

## Notes

- SQLite file `agentic.db` will be created in project root.
- Forecast "yesterday" uses an approximation via forecast API (for demo).
- Improve Agent 2 with embeddings/RAG in `services/embeddings.py` later.
- Extend Agent 4 with robust date parsing and synonyms (e.g., standup, retro).