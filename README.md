# ⚽ StadiumAI — FIFA World Cup 2026

## AI-Powered Stadium Operations & Fan Experience Platform

An intelligent, multimodal GenAI solution that enhances stadium operations and the overall tournament experience for fans, organizers, volunteers, and venue staff during the FIFA World Cup 2026.

---

## 🎯 Problem Statement

Managing 80,000+ fans across multiple stadiums during the FIFA World Cup presents massive challenges: navigation confusion, crowd bottlenecks, language barriers for international visitors, slow emergency response, and limited real-time operational intelligence. Traditional systems fail at scale.

## 💡 Solution

**StadiumAI** is a single multimodal AI pipeline that provides:

- **AI Navigation** — Fans find seats, facilities, and exits with natural language directions
- **Real-Time Crowd Monitoring** — Zone-level density tracking with AI-predicted hotspots
- **Multilingual Assistance** — Instant translation in 14+ languages with audio output
- **Voice Interface** — Speak questions in any language, get instant AI answers
- **Semantic Search** — RAG-powered knowledge base for stadium info
- **Operational Intelligence** — AI insights, emergency response plans, and staff recommendations
- **Accessibility First** — Wheelchair routes, accessible facilities, screen reader support

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Main LLM (Text + Vision) | Groq Llama 4 Scout 17B |
| Speech-to-Text | Groq Whisper Large V3 |
| Text-to-Speech | gTTS |
| RAG / Semantic Search | Chroma + Sentence-Transformers (all-MiniLM-L6-v2) |
| Main app database | SQLite |
| API backend | FastAPI |
| API database | Prisma Postgres |
| Frontend | Streamlit |
| Maps | Folium |
| Charts | Plotly |
| Language | Python 3.11 |

---

## 📁 Project Structure

```
stadiumai/
├── app.py                    # Streamlit UI (7 pages)
├── pipeline.py               # Core multimodal pipeline
├── tools/
│   ├── navigation_tool.py    # AI wayfinding & facility finder
│   ├── crowd_tool.py         # Crowd density & predictions
│   ├── multilingual_tool.py  # Translation & multilingual chat
│   ├── voice_tool.py         # Whisper STT + gTTS TTS
│   ├── sql_tool.py           # NL-to-SQL queries
│   └── rag_tool.py           # Semantic search with Chroma
├── data/
│   └── seed_data.py          # Synthetic data generator (8 stadiums)
├── core/
│   ├── crowd_engine.py       # Deterministic crowd-risk assessment
│   ├── monitoring.py         # Latest-per-zone monitoring
│   ├── alerts.py             # Deterministic alert rules
│   ├── routing.py            # Weighted synthetic-venue routing
│   └── venue_data.py         # Clearly labelled synthetic graph/zones
├── api/
│   ├── main.py               # FastAPI application
│   ├── db.py                 # Optional Postgres connectivity and persistence
│   ├── schemas.py            # Request validation
│   └── routers/              # Health, crowd, alerts, incidents, routes
├── prisma/
│   └── schema.prisma         # Prisma Postgres crowd-reading schema
├── tests/
│   └── test_tools.py         # Unit tests (pytest)
├── requirements.txt
├── requirements-api.txt      # Separate FastAPI dependencies
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 Setup & Deployment

### Local Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/StadiumAI.git
cd StadiumAI

# Install dependencies
pip install -r requirements.txt

# Set environment variable
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# Run the app
streamlit run app.py
```

### FastAPI Backend and Prisma Postgres

The API is separate from the existing Streamlit app. Deterministic assessment
uses `core/crowd_engine.py` and does not require Groq. The included
`Synthetic Stadium Demo (not a real venue)` zones, routes, and weights are
illustrative decision-support data, not a certified emergency-routing system.
`/health` does not contact the database. If `DATABASE_URL` is unset,
`POST /crowd/assess` remains available without persistence and reports that
database persistence is not configured. Persisted monitoring, alert listing,
and incident tracking require a configured database.

1. Create a Prisma Postgres project using its free tier, then copy its
   **server-side** connection URL. Do not expose this URL to a browser or
   commit it.
2. Set up Python dependencies and environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-api.txt
   cp .env.example .env
   ```

   Replace the placeholder in `.env` with the database URL. To run the API
   without database persistence, clear the `DATABASE_URL` value.
3. From the repository root, create/update the Prisma-managed table:

   ```bash
   npx --yes prisma@6.19.0 db push --skip-generate --schema prisma/schema.prisma
   ```

   Node.js and npm are required for `npx`. Use Prisma Postgres's direct
   PostgreSQL connection URL, not a Prisma Accelerate URL.

   Review Prisma's proposed changes before confirming. The schema contains
   crowd readings, deduplicated alerts, and incidents. Do not use reset or
   destructive migration commands.
4. Start the API:

   ```bash
   uvicorn api.main:app --reload --env-file .env
   ```

   Open `http://127.0.0.1:8000/docs` for the API schema. `POST /crowd/assess`
   accepts a batch of readings and returns one latest assessment per zone,
   with stale, invalid, and missing monitored zones identified:

   ```json
   {
     "readings": [{
       "zone": "North Concourse",
       "estimated_count": 420,
       "max_capacity": 500,
       "recorded_at": "2026-12-23T13:55:00Z"
     }]
   }
   ```

   Supply a current UTC timestamp when trying the example; readings older than
   five minutes are assessed as stale.

   With a configured database, `GET /health/db` checks connectivity and
   readings and deduplicated alerts are persisted. `GET /crowd/latest` returns
   the latest persisted assessment per zone. `GET /alerts` lists saved alerts.
   Incidents can be created/listed at `/incidents` and resolved with
   `PATCH /incidents/{id}/resolve`.

   `POST /routes/calculate` accepts a `start_zone`, optional `destination_exit`,
   `unavailable_exits`, and `blocked_routes` (direct graph edges). It returns
   the minimum-weight available route or `status: "no_route"`. All route
   outputs use synthetic illustrative weights. Keep the existing Streamlit
   startup (`streamlit run app.py`) unchanged.

### Streamlit Cloud Deployment

1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo, set main file: `app.py`
4. In Advanced Settings → Secrets:
   ```toml
   GROQ_API_KEY = "your_groq_api_key_here"
   ```
5. Deploy!

---

## ✅ Features

### For Fans
- 🧭 **Find Facility** — Locate restrooms, food, first aid, ATMs, exits
- 🗺️ **Get Directions** — AI step-by-step navigation with accessibility options
- 🌐 **Multilingual Chat** — Ask questions in 14+ languages
- 🎤 **Voice Queries** — Speak and get instant answers
- 🔍 **Smart Search** — Semantic search over stadium knowledge

### For Organizers & Staff
- 👥 **Crowd Monitor** — Real-time zone density with treemap visualization
- 🔮 **AI Predictions** — 2-hour crowd flow forecasts
- 🚨 **Emergency Response** — AI-generated response plans with multilingual alerts
- 📊 **Operational Insights** — Actionable recommendations for staff deployment
- 💬 **Feedback Analysis** — Sentiment breakdown and category trends
- 🗄️ **NL Database Query** — Ask questions in plain English

### Accessibility
- ♿ Wheelchair-accessible route prioritization
- 🔊 Audio output for all responses
- ⌨️ Full keyboard navigation
- 📱 Responsive design
- 🏷️ ARIA labels and skip navigation

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=tools --cov-report=term-missing
```

---

## 🔒 Security

- All API keys stored as environment variables (never hardcoded)
- SQL injection prevention with query validation
- Dangerous SQL operations (DROP, DELETE, UPDATE, INSERT) are blocked
- Input sanitization on all user inputs
- No sensitive data in version control

---

## 📊 Data

The app auto-generates synthetic data on first run:
- 8 FIFA World Cup 2026 stadiums (USA, Mexico, Canada)
- 500+ facility locations per stadium
- Real-time crowd density simulation
- Match schedules, transport options, and fan feedback
- Multilingual announcements

---

## 🌍 Supported Languages

English, Spanish, French, Arabic, Hindi, Portuguese, German, Japanese, Korean, Mandarin Chinese, Italian, Dutch, Russian, Turkish

---

## 📄 License

MIT License

---

*Built for the Virtual PromptWars Hackathon — Build with AI 2026*
