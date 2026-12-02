```markdown
# Gym Trainer Agent (FastAPI + Structured Outputs)

An AI-powered gym trainer agent built with **FastAPI**, **Pydantic**, and the **OpenAI Python SDK** (compatible with local **Ollama** endpoints and cloud OpenAI-compatible providers). It uses a tool-calling loop to generate per-body-part workout plans and formats the response cleanly for API clients.

## Features

- **Tool-Calling Agent Loop:** Invokes `get_workout_plan` for requested body parts and executes isolated follow-up calls per tool result.
- **Structured Output Enforcement:** Uses a Pydantic `BodyPartPlan` schema (`body_part`, `duration`, `excercise`) with `client.chat.completions.parse(...)`.
- **Readable Text Formatting:** Combines per-body-part plans into a formatted string returned via `POST /ask`.
- **Local & Cloud Ready:** Runs locally against Ollama and can be switched to a cloud provider via environment variables.

## Project Structure

```text
.
├── main.py          # FastAPI app, tool definition, and trainer agent logic
├── .env             # Local environment variables (not committed to Git)
├── .gitignore       # Ignores .env, .venv, and cache files
└── requirements.txt # Python dependencies for deployment

```

## Setup & Installation with `uv`

1. **Install `uv**` (if you don't already have it):
```bash
# macOS / Linux
curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm [https://astral.sh/uv/install.ps1](https://astral.sh/uv/install.ps1) | iex"

```


2. **Initialize or sync the project environment and install dependencies using `uv`:**
```bash
uv init
uv add fastapi uvicorn openai pydantic python-dotenv

```


*(Or if you already have `pyproject.toml` / `requirements.txt`, run `uv sync` or `uv pip install -r requirements.txt`.)*
3. **Export `requirements.txt` for cloud deployment:**
```bash
uv export --no-hashes --format requirements-txt > requirements.txt

```



## Adding the `.env` File & `.gitignore`

1. **Create a `.env` file** in the project root (same folder as `main.py`):
```env
MODEL_NAME=your_model_name
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=ollama

```


2. **Create a `.gitignore` file** so local secrets, virtual environments, and cache files are never pushed to GitHub:
```gitignore
.env
.venv/
__pycache__/
*.pyc

```



> When deploying to the cloud, update `OPENAI_BASE_URL` and `OPENAI_API_KEY` in your cloud host's environment variables to point to your cloud OpenAI-compatible API provider rather than `http://localhost:11434/v1`.

## Run Locally

1. Ensure your local Ollama server is running (if using local models), then start the FastAPI server with `uv`:
```bash
uv run uvicorn main:app --reload --host 127.0.0.1 --port 8000

```


2. Open Swagger UI at **`http://127.0.0.1:8000/docs`** or send a `POST` request to **`http://127.0.0.1:8000/ask`**.

## API Usage

### `POST /ask`

**Request Body:**

```json
{
  "query": "I want to workout for legs, bisceps and shoulder give me a plan"
}

```

**Example Response:**

```json
{
  "query": "I want to workout for legs, bisceps and shoulder give me a plan",
  "plans": "Legs (30 mins): Squats (30 seconds, 3 sets), Deadlifts (30 seconds, 3 sets), Leg Raises (30 seconds, 3 sets).\n\nBiceps (20 mins): Bicep Curls (12 reps, 3 sets), Hammer Curls (10 reps, 3 sets), Elbow Raises (15 reps, 3 sets).\n\nShoulders (10 mins): Push Press: 1 minute (1 set of 3 reps), Lateral Raise: 2 minutes (1 set of 12 reps), Overhead Press: 2 minutes (1 set of 8 reps), Flyes: 2 minutes (1 set of 12 reps)."
}

```

## Cloud Deployment (e.g., Render)

1. Push your code (excluding `.env` and `.venv`) to GitHub.
2. Create a new **Web Service** on your hosting platform and connect your repository.
3. Set the **Build Command**:
```bash
pip install -r requirements.txt

```


4. Set the **Start Command**:
```bash
uvicorn main:app --host 0.0.0.0 --port $PORT

```


5. Add `MODEL_NAME`, `OPENAI_BASE_URL`, and `OPENAI_API_KEY` in the platform's environment variables and deploy.

```

```
