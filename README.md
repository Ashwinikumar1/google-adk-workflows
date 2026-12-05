# Multi-Agent Trip Planning System

> [!NOTE]
> **Fork of [MagnIeeT/google-adk-workflows](https://github.com/MagnIeeT/google-adk-workflows)**, co-authored by **Ashwini Kumar**.
> This project is featured in the Google Cloud blog: [Build multi-agentic systems using Google ADK](https://cloud.google.com/blog/products/ai-machine-learning/build-multi-agentic-systems-using-google-adk).

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4?logo=google&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-2.0%20Flash-8E75B2?logo=googlegemini&logoColor=white)

A sophisticated multi-agent workflow built with Google's Agent Development Kit (ADK) that demonstrates the power of specialized AI agents working together to solve complex travel planning tasks.

## 🏗️ Architecture

Instead of building one monolithic "super agent," this system employs a team of specialized AI agents, each expert in their domain:

### Core Agents

All basic agents are consolidated in `subagent.py`:

1. **FlightAgent** - Flight booking specialist
   - Handles flight searches and bookings
   - Returns structured JSON with flight details
   - Makes reasonable assumptions when details are missing

2. **HotelAgent** - Hotel booking specialist  
   - Manages hotel searches and reservations
   - Provides accommodation details in JSON format
   - Handles various room types and booking preferences

3. **SightseeingAgent** - Tourism specialist
   - Recommends top 2 attractions per destination
   - Provides timing and relevant details
   - Focuses on must-see locations

4. **TripSummaryAgent** - Summary compilation specialist
   - Compiles trip details into comprehensive itinerary
   - Creates structured travel summaries
   - Formats information for easy reading

### Orchestration Agents

Each orchestration agent has its own folder with a dedicated `agent.py`:

5. **SimpleAgent** (`simple/`) - Basic trip coordinator
   - Simple sub-agent coordination pattern
   - Direct management of flight, hotel, and sightseeing agents
   - Perfect for straightforward trip planning

6. **DispatcherAgent** (`dispatcher/`) - Intelligent request router
   - Analyzes requests and routes to appropriate specialists
   - Uses agent tools for flexible coordination
   - Handles simple to complex multi-step requests

7. **ParallelAgent** (`parallel/`) - Efficiency optimizer  
   - Runs flight and hotel agents in parallel for speed
   - Sequential execution: sightseeing → parallel(flight+hotel) → summary
   - Maximizes efficiency for independent flight and hotel tasks

8. **SelfCriticAgent** (`self_critic/`) - Quality assurance specialist
   - Same parallel execution as ParallelAgent (flight+hotel in parallel)
   - Adds quality control: trip summary reviewer and validator
   - Ensures output meets quality standards before delivery

### Google Cloud Architecture (reference deployment)

> [!NOTE]
> The repo runs locally with `adk web` and a Gemini API key. The diagram below is a **reference deployment on Google Cloud**, not a description of an existing deployment.

![Google Cloud Architecture](docs/architecture/gcp_architecture.png)

- **Cloud Run** hosts the ADK app (`adk api_server` / web UI) packaged from this repo; each folder (`simple/`, `dispatcher/`, `parallel/`, `self_critic/`) exposes a selectable `root_agent`. Vertex AI Agent Engine is an alternative managed runtime.
- **Vertex AI (Gemini 2.0 Flash)** serves every `LlmAgent` call (`MODEL_NAME`), authenticated through Application Default Credentials instead of an API key.
- **Cloud SQL** (or Agent Engine Sessions) persists ADK session state such as `trip_summary` and `review_status` across requests.
- **Identity-Aware Proxy, IAM & Secret Manager** gate access to the endpoint, run the service as a least-privilege service account, and keep any remaining secrets out of code.
- **Cloud Build → Artifact Registry** builds and deploys the container; **Cloud Logging, Trace & Monitoring** capture agent events, latency and errors.
- Diagram source: [`docs/architecture/gcp_architecture.py`](docs/architecture/gcp_architecture.py) (rendered with the `diagrams` library).
### Workflow Patterns

- **Parallel Execution**: Flight and hotel bookings run concurrently for efficiency
- **Sequential Orchestration**: Dependent tasks execute in logical order  
- **Feedback Loops**: Built-in quality assurance and validation
- **State Management**: Agents communicate through shared session state

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Google API Key for Gemini models

### Installation

1. **Clone and navigate to the project**:
   ```bash
   git clone <repository-url>
   cd adk_workflows
   ```

2. **Create and activate virtual environment**:
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   # venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment**:
   ```bash
   # Copy environment template
   cp env.example .env
   
   # Edit .env and add your Google API key
   # Get your key from: https://aistudio.google.com/app/apikey
   ```

5. **Launch the web interface**:
   ```bash
   adk web
   ```
   This will open a web interface where you can choose and test any of the available agents.

## 📋 Configuration

### Environment Variables (.env)

```env
# Required
GOOGLE_API_KEY=your_google_api_key_here
MODEL_NAME=gemini-2.0-flash

# Optional
ENVIRONMENT=development
LOG_LEVEL=INFO
```

## 🏃‍♂️ Usage

Once you've completed the installation steps, simply run:

```bash
adk web
```

This opens a web interface where you can:
- Select any of the 4 orchestration agents (Simple, Dispatcher, Parallel, Self-Critic)
- Test different types of trip planning requests
- See how each agent handles various scenarios

### Example Requests You Can Test

- **Simple**: "Find me a flight to Paris"
- **Complex**: "Book a flight to Paris and find a hotel near the Eiffel Tower"  
- **Comprehensive**: "Plan a 3-day trip to Tokyo with flights, accommodation, and sightseeing"

## 🎯 Agent Details

### FlightAgent
- **Purpose**: Specialized flight booking and information
- **Input**: Flight preferences, dates, destinations
- **Output**: JSON with flight details, prices, booking status
- **Features**: Intelligent assumptions for missing details

### HotelAgent  
- **Purpose**: Hotel booking and accommodation management
- **Input**: Location, dates, room preferences
- **Output**: JSON with hotel details, pricing, availability
- **Features**: Room type optimization, location-based suggestions

### SightseeingAgent
- **Purpose**: Tourism recommendations and itinerary planning
- **Input**: Destination, interests, duration
- **Output**: JSON with top 2 attractions, timings, details
- **Features**: Curated recommendations, practical timing info

### TripSummaryAgent
- **Purpose**: Quality assurance and trip compilation
- **Components**:
  - **TripSummaryAgent**: Compiles comprehensive itinerary
  - **TripSummaryReviewer**: Quality check and validation
  - **ValidateTripSummary**: Final approval and feedback
- **Output**: Validated, complete travel itinerary

## 🔄 Workflow Options

### Simple Workflow
```
TripPlanner (root_agent) → Coordinates FlightAgent + HotelAgent + SightseeingAgent
```

`LlmAgent` coordinator with `sub_agents` — the LLM transfers control to the relevant specialist.

### Dispatcher Workflow  
```
DispatcherAgent → Analyzes request → Routes to appropriate tools → Compiles response
```

Specialists are wrapped as `AgentTool`s; the `TripPlanner` LLM calls them like functions and composes the final answer itself.

### Parallel Workflow
```
SightseeingAgent → FlightAgent + HotelAgent (parallel) → TripSummaryAgent
```

### Self-Critic Workflow
```
SightseeingAgent → FlightAgent + HotelAgent (parallel) → TripSummaryAgent → Reviewer → Validator
```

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

## 🧪 Development

### Project Structure

```
adk_workflows/
├── subagent.py            # All core agents (flight, hotel, sightseeing, trip_summary)
├── simple/
│   └── agent.py           # Basic trip coordinator
├── dispatcher/
│   └── agent.py           # Intelligent request router
├── parallel/
│   └── agent.py           # Parallel execution optimizer
├── self_critic/
│   └── agent.py           # Quality assurance workflow
├── requirements.txt       # Dependencies
├── env.example           # Environment template
└── README.md             # Documentation
```

### Adding New Agents

**Core Agents:**
1. Add your new core agent to `subagent.py`
2. Import and use in orchestration agents as needed

**Orchestration Agents:**
1. Create a new folder: `new_orchestrator/`
2. Add `agent.py` with your orchestration logic
3. Import core agents from `subagent.py`


## 🎯 Benefits of Multi-Agent Architecture

1. **Specialization**: Each agent excels in its specific domain
2. **Scalability**: Easy to add new agents or modify existing ones
3. **Maintainability**: Clear separation of concerns
4. **Efficiency**: Parallel execution for independent tasks
5. **Quality**: Built-in review and validation processes
6. **Flexibility**: Modular design allows easy customization

## 🧭 What I built — step by step

1. **Specialist agents** — defined `FlightAgent`, `HotelAgent`, `SightseeingAgent` and `TripSummaryAgent` as ADK `LlmAgent`s in `subagent.py`, each with a narrow instruction and JSON output contract.
2. **Simple coordinator** (`simple/`) — a `TripPlanner` LlmAgent that delegates via `sub_agents` (LLM-driven transfer).
3. **Dispatcher** (`dispatcher/`) — wrapped specialists as `AgentTool`s so the planner calls them like functions and composes the final answer.
4. **Parallel workflow** (`parallel/`) — `SequentialAgent` of sightseeing → `ParallelAgent`(flight + hotel) → summary, with `output_key` writing to session state.
5. **Self-critic workflow** (`self_critic/`) — added a `TripSummaryReviewer` LlmAgent and a custom `BaseAgent` (`ValidateTripSummary`) that only emits the summary when `review_status == 'pass'`.
6. **Config & run** — model and key loaded from `.env` (template: `env.example`), all four patterns testable side by side in `adk web`.

## 🔐 Security

- **Secrets**: only `env.example` (placeholder values) is committed; `.env` is git-ignored. In production use Vertex AI with ADC and keep any remaining secrets in **Secret Manager**.
- **IAM**: run the service under a dedicated service account with least privilege (e.g. `roles/aiplatform.user`, log writer); no user-managed key files.
- **Endpoint auth**: put the ADK API behind **Identity-Aware Proxy** or Cloud Run IAM auth; do not expose `adk web` publicly.
- **PII / data handling**: trip requests may contain names, dates and locations — avoid logging raw prompts in production, set retention on logs and session storage.
- **Prompt injection & tool guardrails**: agents currently only generate (mock) JSON and have no real booking tools; before wiring real APIs, add input validation, schema-validated outputs, allow-listed tools and human confirmation for bookings (ADK `before_tool_callback` / `before_model_callback`).
- **Audit logging**: enable Cloud Audit Logs and structured Cloud Logging of agent events (`ValidateTripSummary` currently uses `print`).

## 🚀 Path to Production

- **Deploy target**: containerize and deploy to **Cloud Run** (`adk deploy cloud_run`) or **Vertex AI Agent Engine** (`adk deploy agent_engine`); switch to Vertex AI Gemini via `GOOGLE_GENAI_USE_VERTEXAI=TRUE`.
- **CI/CD**: **Cloud Build** pipeline — lint, `pytest`, ADK evals, build image to Artifact Registry, deploy with staged rollout.
- **Sessions**: replace in-memory sessions with a persistent session service (Cloud SQL / Agent Engine Sessions).
- **Observability**: Cloud Logging + **Cloud Trace** (OpenTelemetry) per agent/tool span; Monitoring dashboards and alerts on latency and error rate.
- **Evaluation**: build an `adk eval` dataset of trip requests to compare the four orchestration patterns on quality, latency and token cost.
- **Scaling & cost**: Cloud Run autoscaling with concurrency limits; prefer the parallel pattern for latency, cap tokens, and track spend with budgets/labels.
- **Governance**: replace mock JSON with real, approved provider APIs; model version pinning, Model Armor / safety settings, and documented data retention.

## 👤 Author

**Ashwini Kumar** — https://github.com/Ashwinikumar1 (co-author; original repository: [MagnIeeT/google-adk-workflows](https://github.com/MagnIeeT/google-adk-workflows))

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your specialized agent or enhancement
4. Update documentation
5. Submit a pull request

## 📜 License

[Add your license information here]

## 🆘 Support

For issues and questions:
- Open an issue in the repository
- Check the [Google ADK documentation](https://ai.google.dev/adk)
- Review the agent implementation examples

---

**Built with Google Agent Development Kit (ADK)** - Empowering intelligent multi-agent workflows with Gemini. 