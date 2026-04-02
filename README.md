# Pocket Agent Lab

Pocket Agent Lab is a mobile-first OpenAI agent project scaffold. It started as a learning template, and it is now organized as a real project you can run locally, deploy publicly, test, and keep extending.

## What It Includes

- A minimal `Responses API` example
- A tool-calling agent example
- A desktop learning UI
- A mobile-first web UI
- A FastAPI backend
- Docker and Render deployment files
- Basic automated tests

## Project Structure

```text
agent_learning_template/
├─ app_server.py
├─ run_basic_chat.py
├─ run_desktop.py
├─ run_tool_agent.py
├─ run_web.py
├─ pyproject.toml
├─ requirements.txt
├─ Dockerfile
├─ render.yaml
├─ docs/
├─ src/
├─ static/
└─ tests/
```

## Quick Start

### 1. Install dependencies

```powershell
cd agent_learning_template
python -m pip install -r requirements.txt
```

### 2. Create your environment file

```powershell
Copy-Item .env.example .env
```

Then set `OPENAI_API_KEY` in `.env`.

### 3. Start the web app

```powershell
python run_web.py
```

Open:

```text
http://127.0.0.1:8000
```

## Common Entry Points

### Web app

```powershell
python run_web.py
```

### Basic chat example

```powershell
python run_basic_chat.py
```

### Tool-calling example

```powershell
python run_tool_agent.py
```

### Desktop learning UI

```powershell
python run_desktop.py
```

## Run Tests

```powershell
python -m unittest discover -s tests -v
```

## Documentation

- [Chinese README](README_CN.md)
- [Project overview](docs/project_overview.md)
- [API reference](docs/api_reference.md)
- [30-day learning plan](docs/30_day_plan.md)
- [Chat UI guide](docs/chat_ui_guide.md)
- [Mobile web guide](docs/mobile_web_guide.md)
- [Render deployment guide](docs/public_render_deploy.md)
- [Roadmap](docs/roadmap.md)

## Public Deployment

This project already includes:

- `Dockerfile`
- `render.yaml`

Use the [Render deployment guide](docs/public_render_deploy.md) to publish it publicly.

## Access Protection

For a public deployment, set these environment variables:

```text
APP_ACCESS_PASSWORD=your_shared_password
APP_SESSION_SECRET=a_long_random_secret
APP_COOKIE_SECURE=1
```

This enables a shared-password login flow backed by a server-side session cookie, so anonymous visitors cannot use your OpenAI quota.

## Suggested Next Steps

- Persist conversations in a database
- Add authentication
- Add file upload and document Q&A
- Evolve it from a learning project into a product
