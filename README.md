# Agentic AI Engineering

This guide walks you through setting up a GCP account, the Google Cloud CLI, and the agentic AI application that we will extend throughout the lecture. Follow all steps in order. By the end you will have the application running locally — a greeting agent will be ready to answer your questions and help you prepare for the upcoming sessions.

## 1. Prerequisites

Install
- [Python 3.14](https://www.python.org/downloads/)
  - **Windows:** check "Add Python to PATH" during installation, or set manually:
    - `PATH` — add `C:\Users\<YOU>\AppData\Local\Programs\Python\Python314\` and `...\Scripts\`
    - `PYTHONPATH` — (optional) path to your project root so imports resolve correctly
  - **macOS / Linux:** Python is typically available on `PATH` automatically after install
- Create a [Google Cloud Platform](https://console.cloud.google.com) account if you don't already have one
- Install [Google Cloud CLI](https://docs.cloud.google.com/sdk/docs/install-sdk) following the instructions in the link.
- Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and make sure the Docker daemon is running before building or deploying container images
- Create a [Hugging Face](https://huggingface.co/join) account if you don't already have one

## 2.1. Create a GCP project

1. Go to [Google Cloud Console — New Project](https://console.cloud.google.com/projectcreate)
2. Enter a **Project name** (e.g. `agentic-ai-engineering`)
3. Select a **Billing account** (required for Vertex AI and Cloud Run)
4. Click **Create** and wait for the project to be provisioned
5. Note your **Project ID** (shown below the project name) — you will need it in later steps

> **Tip:** The project ID is immutable and globally unique. It may differ from the project name.

## 2.2 Set a GCP billing limit

1. Open the [Google Cloud Console - Billing](https://console.cloud.google.com/billing)
2. Select the **billing account** linked to your project
3. In the left menu, click **Budgets & Alerts**
4. Click **Create Budget**
5. Choose:
   - **Scope:** Billing account or project
   - **Budget amount:** e.g. $50/month
6. Set **alert thresholds:** 50%, 90%, 100%

This will notify you by email when spending reaches each threshold.


## 2.3 Google Login & Authentication

Initialize gcloud and log in:

```bash
gcloud init
```

List authenticated accounts:

```bash
gcloud auth list
```

If necessary, switch to the correct account:

```bash
gcloud config set account <YOUR_ACCOUNT_EMAIL>
```

Verify the active project:

```bash
gcloud config get-value project
```

Set the active project, if necessary:

```bash
gcloud config set project <PROJECT_ID>
```

Log in and create Application Default Credentials (ADC):

```bash
gcloud auth application-default login
```

Set the ADC quota project, if a corresponding error message appears:

```bash
gcloud auth application-default set-quota-project <PROJECT_ID>
```

> **Note:** The ADC credentials file is saved at:
> - **Windows:** `%APPDATA%\gcloud\application_default_credentials.json`
> - **macOS / Linux:** `~/.config/gcloud/application_default_credentials.json`
>
> Add this path to your `.env` as `GOOGLE_APPLICATION_CREDENTIALS`.

More help: [gcloud CLI cheat sheet](https://docs.cloud.google.com/sdk/docs/cheatsheet)

### Create a Cloud Storage bucket

Create a bucket to store agent artifacts:

```bash
gcloud storage buckets create gs://<BUCKET_NAME> \
  --project=<PROJECT_ID> \
  --location=europe-north1 \
  --uniform-bucket-level-access
```

Replace `<BUCKET_NAME>` with a globally unique name (e.g. `agentic-ai-eng-<PROJECT_ID>`), then set it in `.env`:

```env
GOOGLE_CLOUD_STORAGE_BUCKET=<BUCKET_NAME>
```

> **Note:** Bucket names are globally unique across all GCP projects. A common convention is to include your project ID in the name to avoid conflicts.

## Enable Vertex AI API

Enable the [Vertex AI API](https://console.cloud.google.com/apis/enableflow?apiid=aiplatform.googleapis.com) by following the instruction in the link.


## 3. IDE Setup — VS Code (Recommended)

Install [Visual Studio Code](https://code.visualstudio.com/) and open the project folder.

### Create the virtual environment and select the interpreter

VS Code can create the `.venv` and register the Python interpreter in one step — no terminal required:

1. Open the Command Palette: `Ctrl+Shift+P`
2. Type **Python: Create Environment** and press Enter
3. Select **Venv**
4. Select **Python 3.14.x** as the base interpreter
5. When asked which dependencies to install, tick **`pyproject.toml`** — VS Code will install all packages automatically

VS Code sets the new environment as the active interpreter immediately. You will see **('.venv': venv)** in the status bar at the bottom-left. New terminals opened inside VS Code will have the environment activated automatically.

> **Tip:** If you already created the `.venv` via the terminal, use **Python: Select Interpreter** instead and choose the **('.venv': venv)** entry.

Activate the virtual environment:

**Windows (PowerShell):**
```powershell
& .\.venv\Scripts\Activate.ps1
```

**macOS / Linux (bash / zsh):**
```bash
source .venv/bin/activate
```

## 4. Project Setup

Install [uv](https://docs.astral.sh/uv/):

```bash
pip install uv
```

Install dependencies and set up the project:

```bash
uv lock
uv sync
uv pip install -e .
```

## 5. Configure `.env`

Copy the example and fill in your values:

```bash
cp .env.example .env
```

Required variables:

- `GOOGLE_APPLICATION_CREDENTIALS` — path to your ADC credentials file
- `GOOGLE_CLOUD_PROJECT` — your GCP project ID
- `GOOGLE_CLOUD_STORAGE_BUCKET` — your Cloud Storage bucket name

## 6. Run the Application locally

```bash
uvicorn agentic_ai_main:app --reload --port 8000
```

The application will be available at **http://localhost:8000**. The chat interface is served at the root path `/`.

Your Welcome agent is waiting for you.
You can also ask it how to prepare
for the lecture :-)

## 7. Optional companion services

Some agents talk to external services that run as their own containers. Start them only if you want to use the corresponding agent in the chat UI.

### 7.1 MCP web-fetch server (for the Summarizer)

The Summarizer agent fetches URLs via an MCP web-fetch tool.

```bash
docker build -t mcp-webfetch ./mcp_servers/webfetch
docker run --rm -p 8765:8765 mcp-webfetch
```

Override the URL via `MCP_WEBFETCH_URL` in `.env` (default `http://localhost:8765/mcp`).

### 7.2 Summary-Critic A2A agent (for "Summarizer + Critic")

An external evaluation agent exposed via the **Agent-to-Agent (A2A)** protocol. Used by the `summarizer_with_critic` sequential agent after the summary is produced.

```bash
docker build -t summary-critic ./external_agents/summary_critic
docker run --rm -p 9001:7860 \
  -e A2A_PUBLIC_URL=http://localhost:9001 \
  -v ~/.config/gcloud:/root/.config/gcloud:ro \
  summary-critic
```

Override the agent-card URL via `SUMMARY_CRITIC_CARD_URL` in `.env` (default `http://localhost:9001/.well-known/agent-card.json`). The container's `README.md` documents Hugging Face Spaces deployment as an optional hosting target.

## 8. Available agents

The chat UI shows all agents registered in `app/agent_repo/agent_registry.py`:

| Icon | Agent                       | What it does                                                                 | Requires                |
|------|-----------------------------|------------------------------------------------------------------------------|-------------------------|
| 👋   | `greeting_agent`            | Welcomes students, points to README, suggests prep resources.                | —                       |
| 📝   | `summarizer_agent`          | Summarizes pasted text or fetched URLs (TL;DR + key points + takeaways).     | MCP web-fetch (§7.1)    |
| 🧐   | `summarizer_with_critic`    | Summarizer followed by an external A2A critic that scores the summary.       | MCP (§7.1) + Critic (§7.2) |
| 🔍   | `research_team`             | Coordinator routing to a Google-Search specialist and the Summarizer.        | MCP web-fetch (§7.1)    |

All agents follow a global **language rule**: they reply in the same natural language as the user's last message.

## 9. Investigate session state

ADK keeps a per-session `state` dict that survives across turns. This project demonstrates three ways to read/write it:

1. **Tools (`greeting_agent`)** — say *"remember my favorite topic is RAG"* and the agent calls `remember(key, value)`. Then *"what was my favorite topic?"* triggers `recall(key)`. Tools available: `remember`, `recall`, `forget`, `list_state` (see [app/agent_repo/greeting_agent/state_tools.py](app/agent_repo/greeting_agent/state_tools.py)).
2. **`output_key` (`summarizer_agent`)** — every final summary is auto-saved to `state["last_summary"]` (see [app/agent_repo/summarizer_agent/agent.py](app/agent_repo/summarizer_agent/agent.py)).
3. **Logs** — after each turn the handler logs `state_keys`, `event_count` and a truncated `state_preview` via `structlog` (see `_log_session_state` in [app/handlers/agent_team_handler.py](app/handlers/agent_team_handler.py)).

Inspect the state of any active agent's session via HTTP:

```bash
curl -s "http://localhost:8000/api/v1/sessions/state?agent_id=greeting_agent" | python -m json.tool
```

Response shape:

```json
{
  "agent_id": "greeting_agent",
  "session_id": "...",
  "event_count": 7,
  "state": { "favorite_topic": "RAG", "...": "..." }
}
```

## 9.1 Enable the RAG corpus (optional)

The `research_team` agent picks up a `rag_retrieval` tool automatically as soon as `RAG_CORPUS` is set. Bootstrap the corpus with the bundled sample document in one go:

```bash
.venv/bin/python scripts/bootstrap_rag_corpus.py
```

The script uploads `scripts/rag_samples/*.md` to GCS, creates the corpus if needed and imports the files. Copy the printed resource name into `.env`:

```env
RAG_CORPUS=projects/<project>/locations/<region>/ragCorpora/<id>
```

## 9.2 Run evaluations

Two flows, same eval set:

```bash
# Pytest (CI-friendly, reads tests/evals/*.test.json)
.venv/bin/python -m pytest tests/test_evals.py

# Web UI (reads tests/evals/*.evalset.json)
adk web --eval_set_path tests/evals
```

Edit / extend the cases by running `tests/evals/_generate_evalset.py`.

## 10. Deployment to Google Cloud Run

The repo ships a [Dockerfile](Dockerfile), a Knative [service.yaml](service.yaml), and a [cloudbuild.yaml](cloudbuild.yaml) pipeline. The application auto-detects Cloud Run (`K_SERVICE` env var) and switches to JSON logging, `VertexAiSessionService` and the `CloudTraceSpanExporter`.

### 10.1 One-time setup

```bash
# 1) Enable APIs
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  aiplatform.googleapis.com \
  storage.googleapis.com \
  cloudtrace.googleapis.com \
  logging.googleapis.com

# 2) Create an Artifact Registry repo for the image
gcloud artifacts repositories create app \
  --repository-format=docker \
  --location=europe-north1

# 3) Create a runtime service account
gcloud iam service-accounts create agentic-ai-runtime \
  --display-name="Agentic AI runtime"

SA="agentic-ai-runtime@${PROJECT_ID}.iam.gserviceaccount.com"

for ROLE in \
    roles/aiplatform.user \
    roles/storage.objectAdmin \
    roles/cloudtrace.agent \
    roles/logging.logWriter ; do
  gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SA}" --role="${ROLE}"
done

# 4) Allow Cloud Build to deploy to Cloud Run and act as the runtime SA
PROJECT_NUMBER=$(gcloud projects describe "${PROJECT_ID}" --format='value(projectNumber)')
CB_SA="${PROJECT_NUMBER}@cloudbuild.gserviceaccount.com"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${CB_SA}" --role="roles/run.admin"
gcloud iam service-accounts add-iam-policy-binding "${SA}" \
  --member="serviceAccount:${CB_SA}" --role="roles/iam.serviceAccountUser"
```

### 10.2 Deploy

```bash
gcloud builds submit \
  --config cloudbuild.yaml \
  --substitutions=_REGION=europe-north1,_STORAGE_BUCKET=${GOOGLE_CLOUD_STORAGE_BUCKET},_SERVICE_ACCOUNT=${SA}
```

The pipeline (see [cloudbuild.yaml](cloudbuild.yaml)) does three steps: `docker build` → push to Artifact Registry (`europe-north1-docker.pkg.dev/<project>/app/agentic-ai-engine:<sha>`) → `gcloud run deploy` with all required env vars.

After the build finishes, the service URL is printed:

```text
Service [agentic-ai-engine] revision [agentic-ai-engine-00001-xyz] has been deployed and is serving 100 percent of traffic.
Service URL: https://agentic-ai-engine-<hash>.a.run.app
```

### 10.3 Optional companion services

The MCP web-fetch server (`mcp_servers/webfetch/Dockerfile`) and the A2A summary critic (`external_agents/summary_critic/Dockerfile`) can be deployed the same way (each has its own Dockerfile). Once deployed, set `_MCP_WEBFETCH_URL` and `_SUMMARY_CRITIC_CARD_URL` substitutions on the next `gcloud builds submit` run so the main app discovers them.

### 10.4 Observability

- **Logs** → Cloud Logging (structlog auto-switches to JSON via `IS_CLOUD_RUN`).
- **Traces** → Cloud Trace; ADK emits OpenTelemetry spans with `gen_ai.*` attributes ([app/telemetry.py](app/telemetry.py)). View them in the Cloud Console → Trace explorer.
- **Metrics** → Cloud Monitoring; built-in request count / latency are available out of the box.

### 10.5 Scaling knobs

Defaults set in [cloudbuild.yaml](cloudbuild.yaml):
- `--min-instances=0` (scales to zero, accepts cold starts)
- `--max-instances=3` (cost cap)
- `--concurrency=80` (requests per instance)
- `--timeout=3600` (1 h — also caps WebSocket connections)

Bump `--min-instances=1` to eliminate cold starts at the cost of one always-on instance.

