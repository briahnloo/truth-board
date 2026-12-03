# Truth Board

Truth Board groups news articles from many outlets into events and scores each event on how well independent sources corroborate it. When outlets that lean different ways describe the same event differently, it flags the conflict and shows the passages where their accounts split.

The score measures corroboration, not truth. A story that every wire service repeats wrongly still scores high.

The hosted version (Vercel frontend, Render API) is no longer running; to see it work, run it locally as below.

## How an event is built

1. Ingest. Workers pull articles from GDELT, RSS feeds, Reddit, and official feeds from USGS, WHO, NASA FIRMS, ReliefWeb and UN OCHA (`backend/app/services/fetch/`). NewsAPI and MediaStack fetchers exist but are optional.
2. Embed and cluster. Each article is embedded with `all-MiniLM-L6-v2`. New articles join an existing event when their cosine similarity clears 0.7; the rest are grouped with a sparse nearest-neighbor clustering that replaced an O(n²) DBSCAN pass (`cluster.py`, `sparse_clustering.py`).
3. Score. Each event gets a 0 to 100 confidence score (`score.py`).
4. Check coherence. Events with several sources get a coherence score, and low-coherence events with politically diverse sources are flagged as conflicts (`coherence.py`).
5. Fact-check. Extracted claims are matched against Google's Fact Check Tools API, and earthquake and disease claims are checked against USGS and WHO data (`fact_check.py`).

A tiered scheduler (`workers/tiered_scheduler.py`) runs ingestion often and the expensive steps (fact-checks, conflict excerpts) less often, in capped batches to hold memory down.

## Scoring

| Component | Points | Applies to |
|---|---|---|
| Source diversity | 0 to 25, full marks at 5 distinct outlets | All events |
| Geographic diversity | 0 to 40, by distinct country domains | All events |
| Primary evidence from an official source | 0 or 20 | Disasters and health |
| Official feed match | 0 or 15 | Disasters and health |
| Wire service or public broadcaster coverage (AP, Reuters, AFP, BBC, NPR, PBS) | 0 to 15 | Everything else |
| Coherence bonus | 0, 5, 10 or 15 at coherence of 70, 80 and 90 | Everything else |

Coherence is 60% mean embedding similarity, 25% named-entity overlap (spaCy) and 15% headline consistency. For flagged conflicts, GPT-4o-mini writes a short explanation and pulls the differing excerpts. Source lean comes from a per-domain table in `backend/app/data/source_bias_metadata.json`.

## Stack

FastAPI, SQLAlchemy and PostgreSQL on the backend; Next.js and TypeScript on the frontend; Docker Compose locally, Render and Vercel in deployment. CI runs Ruff, Black, 109 backend tests and a frontend lint and build on every push. Four tests that download embedding models are left out of CI; run them with `pytest -m needs_model`.

## Run it locally

```
cp .env.example .env      # set DATABASE_URL; GOOGLE_FACTCHECK_API_KEY and OPENAI_API_KEY are optional
make dev                  # builds and starts Postgres, the API on :8000 and the UI on :3000
make ingest-once          # one ingestion and scoring pass
make test
```

Without Docker:

```
cd backend && pip install -e ".[dev]" && python -m spacy download en_core_web_sm
uvicorn app.main:app --reload
cd ../frontend && npm install && npm run dev
```

## API

| Endpoint | Returns |
|---|---|
| `GET /events` | Events with scores, coherence and conflict flags |
| `GET /events/{id}` | One event with its articles, perspectives and fact-check flags |
| `GET /feeds/verified.xml` | RSS feed of events scoring 40 or more |
| `GET /health/ready` | Readiness check |

## Limitations

The lean table is hand-built and covers only the domains in it; an unknown outlet counts toward diversity but not toward the political-diversity check. Geographic diversity is read from country-code domains, so a `.com` outlet abroad looks American. The official-feed match gives full points whenever an official source sits in the cluster, without checking that the timestamps line up.

## How this was built

Parts of this code were written with AI coding assistants and reviewed by me.

## License

MIT
