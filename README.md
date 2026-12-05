# Multi-Agent Trip Planning with Google ADK

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4?logo=google&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-2.0%20Flash-8E75B2?logo=googlegemini&logoColor=white)

Four ways to orchestrate the same set of travel agents with Google's Agent Development Kit, side by side.

> [!NOTE]
> Fork of [MagnIeeT/google-adk-workflows](https://github.com/MagnIeeT/google-adk-workflows), co-authored by Ashwini Kumar. Featured in the Google Cloud blog post [Build multi-agentic systems using Google ADK](https://cloud.google.com/blog/products/ai-machine-learning/build-multi-agentic-systems-using-google-adk).

## Overview

A single prompt that handles flights, hotels, sightseeing and an itinerary gets long, brittle and hard to debug. This repo splits trip planning into four narrow `LlmAgent` specialists and wires them together with four ADK orchestration patterns: LLM-driven delegation, agents-as-tools, a parallel pipeline, and a pipeline with a self-review step. Each pattern is a separate `root_agent`, so you can run the same request through all four in `adk web` and compare.

## What I built — step by step

1. **Specialist agents.** I defined `FlightAgent`, `HotelAgent`, `SightseeingAgent` and `TripSummaryAgent` once in `subagent.py`. Each has a narrow instruction and a JSON output contract, and fills in reasonable defaults when the user leaves details out. Sharing one module keeps the four orchestrators comparable.
2. **Simple coordinator** (`simple/`). A `TripPlanner` `LlmAgent` with `sub_agents=[flight, hotel, sightseeing]`. The model decides when to transfer control to a specialist.
3. **Dispatcher** (`dispatcher/`). The same specialists wrapped as `AgentTool`s. The planner calls them like functions, keeps control of the conversation, and composes the final answer itself.
4. **Parallel workflow** (`parallel/`). A `SequentialAgent` that runs sightseeing, then a `ParallelAgent` with flight and hotel, then the summary. Flight and hotel don't depend on each other, so running them concurrently cuts latency. `TripSummaryAgent` writes its result to session state via `output_key="trip_summary"`.
5. **Self-critic workflow** (`self_critic/`). The parallel pipeline plus a `TripSummaryReviewer` that grades `{trip_summary}` and writes `pass` or `fail` to `review_status`, followed by a custom `BaseAgent`, `ValidateTripSummary`, that emits the summary only when the review passes.
6. **Config.** Model and API key come from `.env` (template in `env.example`). `MODEL_NAME` defaults to `gemini-2.0-flash`.

## Architecture

| Agent | Folder | ADK construct | Flow |
|---|---|---|---|
| `TripPlanner` | `simple/` | `LlmAgent` + `sub_agents` | LLM transfers to Flight / Hotel / Sightseeing |
| `TripPlanner` | `dispatcher/` | `LlmAgent` + `AgentTool` | LLM calls specialists as tools, then answers |
| `ParallelWorkflow` | `parallel/` | `SequentialAgent` + `ParallelAgent` | Sightseeing → (Flight ∥ Hotel) → Summary |
| `PlanTripWorkflow` | `self_critic/` | `SequentialAgent` + `ParallelAgent` + `BaseAgent` | Sightseeing → (Flight ∥ Hotel) → Summary → Reviewer → Validator |

### Deployment on Google Cloud

Run locally today with `adk web`; this is the production target.

![Deployment on Google Cloud](docs/architecture/gcp_architecture.png)

- **Cloud Run** hosts the ADK app (`adk api_server` or the web UI). Each folder exposes a selectable `root_agent`. Vertex AI Agent Engine is an alternative managed runtime.
- **Vertex AI (Gemini 2.0 Flash)** serves every `LlmAgent` call, authenticated with Application Default Credentials instead of an API key.
- **Cloud SQL** (or Agent Engine Sessions) persists session state such as `trip_summary` and `review_status`.
- **Identity-Aware Proxy, IAM and Secret Manager** gate the endpoint, run the service as a least-privilege service account, and hold any remaining secrets.
- **Cloud Build → Artifact Registry** builds and deploys the container. **Cloud Logging, Trace and Monitoring** capture agent events, latency and errors.
- Diagram source: [`docs/architecture/gcp_architecture.py`](docs/architecture/gcp_architecture.py), rendered with the `diagrams` library.

### Self-critic sequence

```mermaid
sequenceDiagram
    participant User
    participant Seq as PlanTripWorkflow
    participant Par as ParallelTripPlanner
    participant State as Session State
    User->>Seq: Trip request
    Seq->>Seq: SightseeingAgent
    Seq->>Par: Run FlightAgent + HotelAgent concurrently
    Par-->>Seq: Flight JSON, Hotel JSON
    Seq->>State: TripSummaryAgent sets trip_summary
    Seq->>State: TripSummaryReviewer sets review_status
    Seq->>State: ValidateTripSummary reads both keys
    Seq-->>User: Validated summary (if pass)
```

## Key features

- **One set of specialists, four orchestrators.** All patterns import the same agents from `subagent.py`.
- **Concurrent fan-out.** `ParallelTripPlanner` runs flight and hotel lookups at the same time.
- **State passing.** Agents share results through session state (`trip_summary`, `review_status`) instead of prompt stuffing.
- **Review gate.** The self-critic pipeline only returns a summary that the reviewer marked `pass`.

## Getting started

Prerequisites: Python 3.9+ and a Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey).

```bash
git clone https://github.com/MagnIeeT/google-adk-workflows.git
cd google-adk-workflows
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp env.example .env
```

Set the two variables in `.env`:

```env
GOOGLE_API_KEY=your_google_api_key_here
MODEL_NAME=gemini-2.0-flash
```

## Usage

From the repo root:

```bash
adk web
```

Pick `simple`, `dispatcher`, `parallel` or `self_critic` from the agent dropdown and send a request. Some to try:

- "Find me a flight to Paris"
- "Book a flight to Paris and find a hotel near the Eiffel Tower"
- "Plan a 3-day trip to Tokyo with flights, accommodation, and sightseeing"
- "Suggest places to visit in Paris in July for a honeymoon, book a flight from Delhi and a hotel for 5 nights from 15 July"

### Project structure

```
google-adk-workflows/
├── subagent.py          # Flight, Hotel, Sightseeing, TripSummary agents
├── simple/agent.py      # LlmAgent with sub_agents
├── dispatcher/agent.py  # LlmAgent with AgentTools
├── parallel/agent.py    # Sequential + Parallel pipeline
├── self_critic/agent.py # Pipeline + reviewer + validator
├── docs/architecture/   # GCP diagram and source
├── env.example
└── requirements.txt
```

To add an orchestrator, create a folder with an `agent.py` that defines `root_agent` and imports the specialists from `subagent.py`. `adk web` picks it up automatically.

### Known limitations

- Flight and hotel "bookings" are JSON generated by the model. No real provider APIs are called.
- If the reviewer returns `fail`, `ValidateTripSummary` emits nothing. There is no retry loop.
- `ValidateTripSummary` logs with `print`, not structured logging.

## Security

- **Secrets.** Only `env.example` with empty values is committed; `.env` is git-ignored. In production, use Vertex AI with ADC and keep any remaining secrets in Secret Manager.
- **IAM.** Run under a dedicated service account with least privilege (`roles/aiplatform.user`, log writer). No user-managed key files.
- **Endpoint auth.** Put the ADK API behind Identity-Aware Proxy or Cloud Run IAM. Don't expose `adk web` publicly.
- **PII.** Trip requests contain names, dates and locations. Avoid logging raw prompts and set retention on logs and session storage.
- **Guardrails.** Before wiring real booking APIs, add input validation, schema-validated outputs, allow-listed tools and human confirmation for bookings, using ADK's `before_tool_callback` and `before_model_callback`.
- **Audit.** Enable Cloud Audit Logs and send agent events to Cloud Logging.

## Path to Production

- **Deploy.** `adk deploy cloud_run` or `adk deploy agent_engine`, with `GOOGLE_GENAI_USE_VERTEXAI=TRUE` to use Vertex AI Gemini.
- **CI/CD.** Cloud Build pipeline: lint, `pytest`, ADK evals, image to Artifact Registry, staged rollout.
- **Sessions.** Replace in-memory sessions with Cloud SQL or Agent Engine Sessions.
- **Observability.** Cloud Trace (OpenTelemetry) spans per agent and tool; Monitoring alerts on latency and error rate.
- **Evaluation.** An `adk eval` dataset of trip requests to compare the four patterns on quality, latency and token cost.
- **Cost.** Cloud Run autoscaling with concurrency limits, token caps, and budgets with labels. The parallel pattern is the default choice for latency.
- **Governance.** Real provider APIs, pinned model versions, Model Armor and safety settings, documented data retention.

## Acknowledgements

Original repository by [MagnIeeT](https://github.com/MagnIeeT/google-adk-workflows). Built on [Google ADK](https://google.github.io/adk-docs/) and Gemini.

## Author

**Ashwini Kumar** (co-author) — https://github.com/Ashwinikumar1
