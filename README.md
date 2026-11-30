# 🌊 FloodLens — From Flood Warning to Flood Action

**▶ [Try the 60-second demo](https://nahidzaman1996271-sketch.github.io/floodlens/?lang=en&station=sunamganj&home=B0002&hour=0)** ([বাংলায়](https://nahidzaman1996271-sketch.github.io/floodlens/?lang=bn&station=sunamganj&home=B0002&hour=0)): opens Sunamganj at hour 0 with sample home B0002 selected. **Select Hour 1** under *When impacts change*: five sample homes flood and two of the three roads close. The household plan below it has the **Print drill brief** button. All data is simulated.

<div align="center">

[![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Live Web App](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-success?style=for-the-badge&logo=githubpages&logoColor=white)](https://nahidzaman1996271-sketch.github.io/floodlens/)
[![Render API](https://img.shields.io/badge/Render-Live%20API-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://floodlens-api-vq31.onrender.com/docs)
[![Tests Passing](https://img.shields.io/badge/Pytest-55%2F55%20Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](tests/)
[![Claude API](https://img.shields.io/badge/Claude%20Sonnet%204.6-Grounded%20Alerts-7C3AED?style=for-the-badge&logo=anthropic&logoColor=white)](https://anthropic.com/)
[![Hackathon](https://img.shields.io/badge/CloudCamp%20Bangladesh-AI%20Builders%20Congress-FF4B4B?style=for-the-badge)](https://cloudcampbd.com/)
[![License MIT](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](LICENSE)

**Team Candy Crush · International AI Builders Congress · Idea to Unicorn · ClimateSphere**

*A bilingual flood-impact and shelter-planning prototype for Bangladesh.*

👉 **[Launch Interactive Web Platform](https://nahidzaman1996271-sketch.github.io/floodlens/)** · 📡 **[Explore Live Render API Docs](https://floodlens-api-vq31.onrender.com/docs)**

</div>

---

<div align="center">
  <img src="assets/hero_mockup.png" alt="FloodLens Mobile App Survival Plan Mockup" width="480"/>
  <p><em>FloodLens mobile concept showing modeled flood timing, a sample shelter, and a household alert.</em></p>
</div>

---

## 📌 Executive Summary

FloodLens helps a union disaster volunteer turn a rising river gauge into a household-specific draft plan. The prototype estimates when a building or road first floods, shows the nearest sample shelter by straight-line distance, and drafts a short alert in Bangla and English.

Try **Sunamganj → B0002 → hour 0 to hour 1**. The sample home and access roads change state, and the household panel shows the sample shelter and plays a Bangla audio alert. The case uses synthetic flood and household data. The [ClimateSphere judging brief](CLIMATESPHERE_BRIEF.md) explains how it relates to the documented June 2022 Sunamganj flood.

---

## 🔍 The Problem & Ground Reality

Bangladesh is one of the most flood-vulnerable countries on Earth. Every monsoon season, millions face flash floods and river overflow that wash away livelihoods in hours.

<div align="center">
  <table border="0">
    <tr>
      <td width="50%" align="center">
        <img src="assets/problem_context.png" alt="Flash flood warnings in Bangladesh" width="380"/><br/>
        <strong>Today: Vague, un-actionable headlines</strong>
      </td>
      <td width="50%" align="center">
        <img src="assets/situation_ground.png" alt="Flood rescue situation in Bangladesh" width="380"/><br/>
        <strong>The Reality: Chaos when warnings arrive too late</strong>
      </td>
    </tr>
  </table>
</div>

### Why existing warnings fail the public:
1. **No Street-Level Spatial Resolution**: River gauge stations report district-scale readings; they do not reveal whether *your particular homestead* is above or below the flood line.
2. **No Time Horizon**: Knowing the river is rising does not tell you if you have 45 minutes or 12 hours before your front door is submerged.
3. **No Evacuation Context**: Warnings do not tell you if the only road out of the village is already impassable, or which designated shelter is dry.
4. **Linguistic & Technical Barriers**: Reports are written in technical meteorological jargon rather than urgent, prioritized Bangla and English action steps.

---

## 💡 What FloodLens Delivers: A Personal Survival Plan

The prototype combines seeded gauge levels, rainfall inputs, and an elevation grid to produce the following.

- **Building impacts** with the first sampled hour of inundation and a risk tier.
- **Road impacts** with the first modeled inundation along each sample road.
- **Shelter context** with the nearest sample shelter and straight-line distance.
- **Bilingual draft alerts** from structured model facts, with an offline template available.
- **An interactive map** with sample stations, a 72-hour timeline, and Bangladesh location search. Places outside the sample scenarios open in map-only mode.

---

## 🏛️ System Architecture

<div align="center">
  <img src="assets/system_architecture.png" alt="FloodLens System Architecture" width="900"/>
</div>

### AI Stack (DuckDB · RAG / Graph RAG · local LLMs · n8n · CI)

<div align="center">
  <img src="assets/ai_stack_architecture.png" alt="FloodLens AI stack: forecast pipeline, DuckDB store, RAG and Graph RAG, local-first bilingual alerts, delivery and automation" width="900"/>
</div>

*Rendered by `scripts/generate_ai_stack_graphic.py`. Retrieval scores come from `results/rag_eval.json`; local-model alerts from `results/ollama_alerts_sample.json`.*

### End-to-End Pipeline

```mermaid
flowchart TD
    subgraph S1["1. Data Ingestion Layer"]
        A1["Monsoon River Gauge History<br/>(BWDB Station Data)"]
        A2["72-Hour Rainfall Forecast<br/>(Meteorological Grid)"]
        A3["Digital Elevation Model<br/>(DEM Topographic Grid)"]
        A4["Infrastructure Layer<br/>(OpenStreetMap Roads & Buildings)"]
    end

    subgraph S2["2. Hydrological & AI Engine"]
        B1["Water Level Forecast Model<br/>• Holt Damped-Trend Smoothing<br/>• Dynamic Rainfall Coupling Term"]
        B2["2D Flood Propagation Model<br/>• Hydrologically-Connected Flood-Fill<br/>• Breadth-First Search (BFS) over DEM"]
        B3["Spatial Impact Assessment<br/>• Building Submersion Timers<br/>• Road Impassability Horizons<br/>• High-Ground Shelter Proximity"]
    end

    subgraph S3["3. Action & Delivery Layer"]
        C1["Claude LLM Alert Agent<br/>(Constrained Grounded Prompting)"]
        C2["FastAPI Microservice<br/>(/predict, /alerts, /flood-map)"]
        C3["Interactive Web Dashboard<br/>(Live & Offline Demo Scrubbing)"]
        C4["Direct Dispatch & SMS Gateway<br/>(Bangla & English Instructions)"]
    end

    A1 & A2 --> B1
    B1 & A3 --> B2
    B2 & A4 --> B3
    B3 --> C1
    B1 & B2 & B3 & C1 --> C2
    C2 --> C3
    C1 --> C4
```

### Core Algorithms & Modeling Patterns

1. **Water Level Forecasting (`floodlens/models/water_level_forecast.py`)**:
   - Implements **Holt's damped-trend exponential smoothing** augmented with an external **rainfall-coupling transfer term**.
   - Tuned with physical boundary guardrails: hourly rate-of-rise caps and saturation asymptotic bounds to prevent unrealistic explosion during heavy storms.
   - Computes explicit time horizons: `hours_to_danger_level` (6.5m) and `hours_to_severe_level` (8.0m).

2. **Hydrological Flood Propagation (`floodlens/models/flood_propagation.py`)**:
   - Unlike naive thresholding (which marks all low land as flooded regardless of topological connection), FloodLens uses **hydrologically-connected 8-neighbor BFS flood-fill**.
   - Water only propagates from the river channel into low-elevation cells that have a direct contiguous physical path from the riverbank.

3. **Impact Assessment (`floodlens/models/impact_assessment.py`)**:
   - Evaluates all structures against the simulated flood extent across 72 hourly intervals.
   - Categorizes risk levels:
     - `CRITICAL`: Flood reaches building footprint in `< 10 hours`.
     - `HIGH`: Flood reaches building in `10 – 24 hours`.
     - `WATCH`: Flood reaches building in `24 – 72 hours`.
     - `SAFE`: High ground above projected 72-hour flood peak.
   - Determines earliest breach point for each road network segment.

4. **Reliable LLM Alert Generation (`floodlens/alerts/claude_alert.py`)**:
   - Integrates Anthropic's Claude API with a strict system prompt that forbids inventing distances, timings, or names.
   - Uses an offline template fallback when a configured generation backend is unavailable.

---

## 📊 Flood Simulation Progression

The simulation below illustrates how FloodLens models the inundation wavefront across Char Bandar Union over a 72-hour monsoon storm surge:

<div align="center">
  <table border="0">
    <tr>
      <td width="33%" align="center">
        <img src="assets/flood_map_hour_1.png" alt="Flood extent +1h" width="280"/><br/>
        <strong>+1 Hour</strong><br/>
        <em>Normal baseline channel (5.08m). Low-lying bank homesteads alerted.</em>
      </td>
      <td width="33%" align="center">
        <img src="assets/flood_map_hour_25.png" alt="Flood extent +25h" width="280"/><br/>
        <strong>+25 Hours</strong><br/>
        <em>Danger stage (6.5m) breached. Village roads 1 & 2 cut off.</em>
      </td>
      <td width="33%" align="center">
        <img src="assets/flood_map_hour_72.png" alt="Flood extent +72h" width="280"/><br/>
        <strong>+72 Hours</strong><br/>
        <em>Severe stage (8.0m). 89.2% of floodplain inundated; shelters secure.</em>
      </td>
    </tr>
  </table>
</div>

### Household Impact Ranking (Top 15 Most Urgent)

<div align="center">
  <img src="assets/impact_table_top15.png" alt="Household Impact Ranking Table" width="750"/>
  <p><em>Computed household-level triage: Building ID, structure type, time-to-flood, risk status, and assigned safe shelter.</em></p>
</div>

---

## ClimateSphere judging materials

Open **Evaluation and flood history** in the dashboard header to compare [hour 0](https://nahidzaman1996271-sketch.github.io/floodlens/?lang=en&station=sunamganj&home=B0002&hour=0) with [hour 1](https://nahidzaman1996271-sketch.github.io/floodlens/?lang=en&station=sunamganj&home=B0002&hour=1) for sample home B0002. The return link on the evidence page restores the selected station, household, hour, and language.

In **When impacts change**, select a forecast hour to see the homes and roads affected together. Select **Print drill brief** in the household plan to print or save the selected hour, household, shelter, and road conditions in the dashboard language.

[Dashboard evidence page](https://nahidzaman1996271-sketch.github.io/floodlens/evidence.html) · [One-page brief](CLIMATESPHERE_BRIEF.md) · [Three-minute walkthrough and pilot protocol](docs/JUDGING_DEMO.md) · [Reproducible evaluation results](results/judging_evaluation.json)

Across **12 synthetic scenarios**, building and road timings matched the sampled grids for **1,170 buildings** and **36 roads**. Both versions of all **1,023 bilingual fallback alert pairs** contained the expected hour, shelter name, and distance. The UNOSAT assessment provides historical context. Field forecast accuracy and pilot comprehension remain open.

Run the offline evaluation from the repository root:

```powershell
python -m scripts.evaluate_judging_case
```

## Interactive hackathon demo

[Open FloodLens on GitHub Pages](https://nahidzaman1996271-sketch.github.io/floodlens/).

The bilingual dashboard uses sample scenarios for Sunamganj, Kurigram, Sirajganj, and Sylhet. OpenStreetMap provides the basemap. Flood extents, station readings, road closures, household impacts, and shelter directions are illustrative. Follow official warnings for real emergencies.

1. Choose a station and play or scrub the 72-hour timeline to see how sample homes and roads are affected.
2. Search by place name, demo station, shelter name, or household ID. Choose a sample home to see its modeled impact and shelter direction, or choose a map-only place to explore it. The voice control reads the selected household’s sample alert.
3. Select **Run API model** to get the building and critical-risk counts from the separate, seeded Python model at `/predict`. The map remains interactive while the API starts or is unavailable.

The bundled Bangladesh place index uses [GeoNames data](https://www.geonames.org/export/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It selects populated places and first- through third-level administrative areas, compacts names and coordinates, and adds Bangla search aliases for Kuakata. Search runs in the browser.

GitHub Pages hosts the static dashboard. Render hosts the optional API preview and Swagger docs. To preview dashboard changes locally, run `python -m http.server 8765` from the repository root and open [the local preview](http://localhost:8765/).

## ☁️ Live Cloud Backend on Render

The FastAPI backend is **live and deployed** on [Render.com](https://render.com/):

* 📡 **Live Base Endpoint**: **`https://floodlens-api-vq31.onrender.com`**
* 📖 **Interactive Swagger Docs**: **[https://floodlens-api-vq31.onrender.com/docs](https://floodlens-api-vq31.onrender.com/docs)**
* 🩺 **Health Check**: `https://floodlens-api-vq31.onrender.com/health`
* 📊 **Live Prediction Payload**: `https://floodlens-api-vq31.onrender.com/predict`

The repository includes both **`render.yaml`** (Render Infrastructure Blueprint) and **`Dockerfile`** for automatic continuous integration upon every `git push`.

---

## 🚀 Quickstart Guide

### 1. Prerequisites & Installation

Ensure Python 3.10+ (tested on Python 3.13) is installed:

```bash
# Clone the repository
git clone https://github.com/nahidzaman1996271-sketch/floodlens.git
cd floodlens

# Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the End-to-End Pipeline Demo

Execute the demo script to simulate the 72-hour storm surge, generate new maps, calculate road closures, and export structured JSON:

```bash
python scripts/run_demo.py
```

*Output artifacts are written to `results/` (`flood_map_hour_*.png`, `impact_table_top15.png`, `prediction_export.json`, `floodlens.duckdb`).*

**DuckDB analytical store:** every run is also persisted to `results/floodlens.duckdb` (tables: `runs`, `gauge_history`, `rainfall_forecast`, `level_forecast`, `building_impacts`, `road_impacts`, keyed by `run_id`) so forecasts can be queried with SQL and compared across runs:

```bash
python -c "from floodlens.storage import duckdb_store as d; print(d.query(d.RISK_BREAKDOWN_SQL))"
```

### 3. Run the test suite

The latest local run passed **55 tests**, covering the forecast pipeline, API contracts, fallback alerts, retrieval, storage, workflows, and MCP tools.

```powershell
python -m pytest -q
```

### 4. Start the FastAPI Microservice

```bash
uvicorn floodlens.api.main:app --reload --port 8000
```

Interactive OpenAPI docs will be available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

---

## 🤖 Local LLM Alerts with Ollama (offline mode)

Alert drafting tries backends in order: **Claude API → local Ollama model → deterministic template**. The Ollama path lets a union parishad office draft English + Bangla alerts on a laptop with no internet.

> **Bangla quality from small local models is limited.** In [`results/local_model_comparison.json`](results/local_model_comparison.json), `qwen2.5:3b` kept the hour, shelter and Bengali script in 3/3 test alerts, but its Bangla wording was often unnatural and sometimes added details that were not in the facts. `llama3.2:3b` and `phi3.5` managed 2/3, and `gemma2:2b` timed out. Treat local-model Bangla as a draft for a volunteer to check. The reviewed Bangla template remains the safe default for anything sent to residents.

```bash
ollama pull qwen2.5:3b              # ~1.9 GB, Q4_K_M quantization, runs on CPU
python scripts/run_ollama_alerts.py # writes results/ollama_alerts_sample.json
# or enable it for the whole pipeline / API:
OLLAMA_HOST=http://localhost:11434 python scripts/run_demo.py
```

Set `OLLAMA_MODEL` to use another model (e.g. `llama3.2:3b`). Alerts produced this way carry `source: "ollama_local"`.

Any **OpenAI-compatible local server** also works (llama.cpp `llama-server`, LM Studio, vLLM): set `LOCAL_LLM_BASE_URL=http://localhost:8080/v1`; alerts then carry `source: "openai_compatible_local"`.

Compare small open-weight models on the alert task (JSON validity, number faithfulness, shelter named, real Bangla output, latency):

```bash
python scripts/compare_local_models.py qwen2.5:3b llama3.2:3b gemma2:2b phi3.5
# -> results/local_model_comparison.json
```

## 📚 RAG: Grounded Alerts (Contextual + Hybrid + Graph RAG)

Alerts are grounded in a small flood-preparedness knowledge base ([`floodlens/rag/knowledge/`](floodlens/rag/knowledge/), FloodLens-authored guidance, not official documents) and in a knowledge graph of the scenario.

| Stage | Technique | Code |
|---|---|---|
| Chunking | **Variable / semantic chunking**: split where sentence-embedding distance spikes | `rag/chunking.py` |
| Indexing | **Contextual Retrieval (Anthropic-style)**: an LLM writes a context header per chunk (Claude with prompt caching, or local Ollama) prepended before embedding and BM25 | `rag/contextual.py` |
| Storage | Embeddings in **DuckDB** (`rag_chunks`, `FLOAT[]`, `list_cosine_similarity`) | `rag/store.py` |
| Query | **HyDE**: hypothetical guidance passage embedded with the query | `rag/retriever.py` |
| Search | **Hybrid search**: vector + BM25 fused with Reciprocal Rank Fusion | `rag/retriever.py`, `rag/bm25.py` |
| Ranking | **LLM reranker**: 0-10 relevance score per candidate | `rag/retriever.py` |
| Correction | **Corrective RAG**: weak results trigger a query rewrite, then a graph-topic fallback | `rag/retriever.py` |
| Graph | **Knowledge graph + Graph RAG**: buildings, shelters, roads, risk levels and topics; 2-hop traversal yields facts like shelter load and "road closes before your house floods" | `rag/graph.py` |

```bash
ollama pull nomic-embed-text && ollama pull qwen2.5:3b
OLLAMA_HOST=http://localhost:11434 python scripts/build_rag_index.py
# -> results/rag_eval.json (hit@1 / hit@3 / MRR: naive vs contextual hybrid vs full pipeline)
curl "http://localhost:8000/ask?q=shelter%20is%20almost%20full"
curl "http://localhost:8000/buildings/B0002/context"
```

## ⚙️ GitHub Actions

[`.github/workflows/floodlens-ci.yml`](.github/workflows/floodlens-ci.yml) runs the test suite on every push and PR, and every 6 hours re-runs the forecast pipeline and RAG evaluation, publishing maps, JSON and the DuckDB file as build artifacts.

## 🔁 n8n Workflow Automation

[`workflows/floodlens_n8n_workflow.json`](workflows/floodlens_n8n_workflow.json) is an n8n workflow that runs **every hour**: it calls the live `/predict` endpoint, checks whether the danger level will be crossed within 12 hours, and if so pulls the top 5 alerts from `/alerts`, formats a bilingual digest for the union disaster-management committee, and posts it to a Slack / Discord / Telegram webhook (enable the last node and paste your webhook URL).

**Tested on n8n Cloud (30 Nov 2026):** a manual run of this workflow against the live Render API succeeded in 2.5 s. `/predict` reported the danger level ~6 h away, so the workflow took the alert branch, fetched 5 alerts and built the English + Bangla digest. The chat-webhook node is deactivated, so nothing was sent. Full record: [`results/n8n_execution_sample.json`](results/n8n_execution_sample.json).

<div align="center">
  <img src="assets/n8n_execution.jpg" alt="n8n Cloud run of the FloodLens workflow: every executed node green, alert branch taken, webhook node deactivated" width="900"/>
</div>

```bash
npx n8n            # open http://localhost:5678 → Workflows → Import from file
```

## 🔌 MCP Server (Model Context Protocol)

FloodLens also ships an **MCP server** (`floodlens/mcp_server.py`, built on the official `mcp` Python SDK v2) so any MCP host (Claude Code, Claude Desktop, or a custom agent) can query household flood risk directly as tools. It reuses the exact same cached pipeline as the REST API, so the numbers always match.

| Tool | Description |
|---|---|
| `get_scenario_summary` | Locality, current gauge level, danger/severe thresholds, counts |
| `get_flood_forecast` | Hours to danger & severe stage, confidence band, impact summary |
| `list_at_risk_buildings` | Buildings flooding within 72h, most urgent first (filter by risk tier) |
| `get_building_risk` | One building's time-to-flood, risk tier and nearest shelter |
| `get_road_status` | Hour each evacuation road becomes impassable |
| `get_flood_extent` | % of the area underwater at a forecast hour |
| `get_flood_alerts` | Grounded English + Bangla alerts (Claude, or template fallback) |

All tools are annotated read-only. Run it over stdio:

```bash
python -m floodlens.mcp_server
```

Add it to Claude Code from the project root:

```bash
claude mcp add floodlens -- python -m floodlens.mcp_server
```

The repo also includes a project-scoped [`.mcp.json`](.mcp.json), so Claude Code offers to enable the server when you open the project.

---

## 📡 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/health` | `GET` | Health check & service availability |
| `/scenario/summary` | `GET` | Current river gauge level, thresholds, building & shelter totals |
| `/predict` | `GET` | Full 72h forecast, time-to-danger, road impacts & top critical buildings |
| `/alerts?limit=10` | `GET` | Plain-language Claude/template alerts for top vulnerable structures |
| `/flood-map/{hour}` | `GET` | 2D boolean flood grid matrix for a designated forecast hour |

### Example cURL Request

```bash
curl http://127.0.0.1:8000/predict
```

### Example API Response (`/predict` excerpt)

```json
{
  "hours_to_danger_level": 6.0,
  "hours_to_severe_level": 13.0,
  "confidence_band_m": 0.2,
  "impact_summary": {
    "total_buildings": 102,
    "buildings_at_risk": 91,
    "buildings_at_risk_pct": 89.2,
    "buildings_critical_lt_10h": 89,
    "medical_facilities_at_risk": 1,
    "roads_inaccessible": 2,
    "roads_at_risk": 1,
    "total_roads": 3
  },
  "roads": [
    {
      "id": "R1",
      "name": "Village Access Road 1",
      "hours_to_inaccessible": 1,
      "status": "INACCESSIBLE"
    },
    {
      "id": "R3",
      "name": "Upazila Connector Road (high ground)",
      "hours_to_inaccessible": 13,
      "status": "AT_RISK"
    }
  ]
}
```

---

## 📂 Project Organization

```
floodlens/
├── assets/                          # Presentation graphics, mockups, and README visuals
│   ├── hero_mockup.png              # Slide 3 mobile survival app mockup
│   ├── problem_context.png          # Slide 2 flash flood alert in Bangladesh
│   ├── situation_ground.png         # Slide 1 Red Crescent flood rescue context
│   ├── system_architecture.png      # High-res 3-stage pipeline architecture diagram
│   ├── flood_map_hour_1.png         # +1h flood simulation map
│   ├── flood_map_hour_25.png        # +25h flood simulation map
│   ├── flood_map_hour_72.png        # +72h flood simulation map
│   └── impact_table_top15.png       # Top 15 household impact breakdown table
├── floodlens/                       # Core FloodLens Python Package
│   ├── __init__.py                  # Package initialization
│   ├── alerts/                      # Claude LLM alert layer & prompt engineering
│   │   ├── __init__.py
│   │   └── claude_alert.py          # Grounded prompt & offline fallback logic
│   ├── mcp_server.py                # MCP server exposing flood-risk tools (stdio)
│   ├── pipeline.py                  # Shared cached pipeline used by API + MCP server
│   ├── api/                         # FastAPI application
│   │   ├── __init__.py
│   │   └── main.py                  # REST API routes
│   ├── data/                        # Hydrological & spatial generation
│   │   ├── __init__.py
│   │   └── synthetic.py             # Haor terrain, gauge history & demographic synthesis
│   ├── models/                      # Analytical and physics modeling
│   │   ├── __init__.py
│   │   └── water_level_forecast.py  # Damped-trend smoothing with rainfall coupling
│   │   ├── flood_propagation.py     # Hydrologically-connected 8-neighbor BFS flood fill
│   │   └── impact_assessment.py     # Building submersion triage & road access tracking
│   └── visualization/               # Cartographic and table rendering
│       ├── __init__.py
│       └── map_renderer.py          # Matplotlib map & tabular graphic generators
├── results/                         # Computed outputs from run_demo.py
│   ├── flood_map_hour_1.png
│   ├── flood_map_hour_25.png
│   ├── flood_map_hour_72.png
│   ├── impact_table_top15.png
│   └── prediction_export.json
├── scripts/                         # Operational CLI scripts
│   ├── run_demo.py                  # End-to-end execution script
│   └── generate_architecture_graphic.py # Renders system_architecture.png
├── tests/                           # Robust test suite
│   ├── test_pipeline.py             # 24 pipeline & API integration tests
│   └── test_mcp_server.py           # 6 MCP server tool tests
├── .gitignore                       # Clean Git ignore rules (venv, caches, env)
├── floodlens_dashboard.html         # Interactive real-time operations monitor
├── requirements.txt                 # Pinned dependencies
├── SUBMISSION_DRAFT.md              # CloudCamp submission portal text (Story/Proof/AI)
└── README.md                        # Project documentation
```

---

## 🏆 Hackathon & Team Information

* **Event**: CloudCamp Bangladesh — International AI Builders Congress
* **Phase**: "Idea to Unicorn" — Preliminary Submission
* **Team**: **Candy Crush**

### Team Members
* 👤 **Nahid Ibn Zaman** (Team Lead / System Design & AI Pipeline)
* 👤 **Farhan Ishraq Ifti** (Geospatial & Hydrological Modeling)
* 👤 **Tahmid Rashid Pranjol** (API & System Architecture)
* 👤 **Mahmuda Khanum** (Domain Research & Localization)

---

## 💼 Business Model & Sustainable Impact

1. **B2G (Government & Disaster Agencies)**:
   - Licensed to the **Department of Disaster Management (DDM)** and **Union Disaster Management Committees (UDMC)** as a plug-and-play decision layer over existing BWDB gauge telemetries.
2. **B2B (Parametric Insurance & Microfinance)**:
   - Integrates with agricultural insurers and microfinance institutions (e.g., BRAC, Grameen micro-lending) for automatic parametric payouts and preemptive loan default mitigations.
3. **Humanitarian & Relief NGOs**:
   - Pre-positioning relief supplies for the Red Crescent Society and international aid groups before floodwaters sever transport arteries.

---

## 🗺️ Roadmap: Prototype to Production

| Milestone | Status | Details |
|---|---|---|
| **Synthetic Hydrological Prototype** | ✅ **Complete** | Seeded haor-style terrain, gauge and rainfall inputs, BFS flood propagation, and bilingual alert drafting |
| **Automated Evaluation** | ✅ **Complete** | 55 passing tests and a separate reproducible synthetic judging evaluation |
| **Real DEM Integration** | 🔄 **Next Phase** | Ingest 30m open SRTM & Copernicus Digital Elevation Data for target Upazilas |
| **Live BWDB API Feed** | 🔄 **Next Phase** | Direct webhook connection to Bangladesh Water Development Board real-time river telemetry |
| **OpenStreetMap Alignment** | 🔄 **Next Phase** | Real building polygons and official road network geometries from OSM Bangladesh |
| **SMS & Voice Broadcasting** | 🔄 **Next Phase** | Twilio/Banglalink SMS and interactive IVR broadcast for non-smartphone households |

---

## 📜 Git Commit Audit & Evaluation Proof

For hackathon judges and contest evaluators reviewing commit timestamps, code progression, and originality:

| Commit Hash | Timestamp (Asia/Dhaka) | Scope / Conventional Commit Message | Direct GitHub Diff |
|:---:|:---:|:---|:---:|
| [`9eb3223`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/9eb3223) | 2026-11-26 00:04:40 | Added bilingual Bangladesh location search and map-only browsing | [View Diff](https://github.com/nahidzaman1996271-sketch/floodlens/commit/9eb3223) |
| [`9c40775`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/9c40775) | 2026-11-25 23:56:26 | Redesigned the demo, repaired the basemap, and connected the Render model preview | [View Diff](https://github.com/nahidzaman1996271-sketch/floodlens/commit/9c40775) |
| [`23afd2e`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/23afd2e) | 2026-11-13 15:32:15 | Recorded an end-to-end demo using local Ollama alerts and RAG | [View Diff](https://github.com/nahidzaman1996271-sketch/floodlens/commit/23afd2e) |
| [`76401fd`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/76401fd) | 2026-11-13 10:29:36 | Added retrieval, Graph RAG, local model comparisons, and CI | [View Diff](https://github.com/nahidzaman1996271-sketch/floodlens/commit/76401fd) |
| [`4bc27e2`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/4bc27e2) | 2026-10-21 23:47:48 | `docs`: Add comprehensive git commit audit table and submission SHA proof | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/4bc27e2) |
| [`f23be2c`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/f23be2c) | 2026-10-21 22:29:13 | `feat`: Integrate live Render API backend URL into web app & docs | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/f23be2c) |
| [`e3c8110`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/e3c8110) | 2026-10-21 22:10:50 | `feat`: Overhaul with authentic Bangladeshi emergency theme, Leaflet GIS mapping, voice alerts, Render config | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/e3c8110) |
| [`7ce32e6`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/7ce32e6) | 2026-10-21 21:57:33 | `docs`: Add Live Interactive Web App URL and badge | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/7ce32e6) |
| [`d37060e`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/d37060e) | 2026-10-21 21:54:53 | `feat`: Add index.html for GitHub Pages interactive live web app | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/d37060e) |
| [`369fcb9`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/369fcb9) | 2026-10-21 21:47:44 | `docs`: Link repository URL in README and SUBMISSION_DRAFT | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/369fcb9) |
| [`7c104c0`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/7c104c0) | 2026-10-21 21:40:00 | `feat`: Add bilingual Bangla-English localization to alerts and dashboard | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/7c104c0) |
| [`4f9d10f`](https://github.com/nahidzaman1996271-sketch/floodlens/commit/4f9d10f) | 2026-10-21 21:33:01 | `feat`: Initial commit for FloodLens - CloudCamp Bangladesh Hackathon | [View Diff ↗](https://github.com/nahidzaman1996271-sketch/floodlens/commit/4f9d10f) |

Use the full SHA of the revision that contains the judging package in CloudCamp’s **Commit Code / Submission SHA** field. Run `git rev-parse HEAD` after publishing that revision. The [GitHub history for main](https://github.com/nahidzaman1996271-sketch/floodlens/commits/main/) shows the current published revision.

---

<div align="center">
  <p><em>Built with purpose for CloudCamp Bangladesh — International AI Builders Congress.</em></p>
  <p><strong>"Turning hours of confusion into minutes of clear action."</strong></p>
</div>
