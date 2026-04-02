# Pocket Agent Lab

[![CI](https://github.com/amykitee/pocket-agent-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/amykitee/pocket-agent-lab/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-black)

Pocket Agent Lab is a mobile-first OpenAI agent starter project. It combines a lightweight FastAPI backend, a browser-based chat UI, tool-calling examples, and deployment-ready files so you can learn agent development and still end up with something that feels like a real product.

## Why This Repo Exists

Many agent demos stop at a single script. This project goes one step further:

- It teaches the fundamentals of the `Responses API` and tool calling.
- It gives you a browser UI that works well on mobile.
- It includes deployment files for public hosting.
- It is structured so you can grow it into your own product.

## What You Can Do With It

- Run a minimal OpenAI chat example.
- Explore tool-calling workflows with local Python tools.
- Use a mobile-first web interface for testing conversations.
- Protect a public deployment with a shared password.
- Deploy with Docker and Render.
- Extend the project toward file Q&A, memory, auth, or multi-tool orchestration.

## Architecture

```mermaid
flowchart LR
    U[Browser or Mobile Web] --> W[FastAPI Web Service]
    W --> A[Study Coach Agent Runtime]
    A --> T[Local Python Tools]
    A --> O[OpenAI Responses API]
```

## Who This Is For

- Developers learning how tool-calling agents work
- Builders who want a clean starter for an AI side project
- Students who want a project they can both study and deploy
- Makers who prefer starting simple and iterating in public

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

Required:

```text
OPENAI_API_KEY=your_api_key_here
```

Optional defaults:

```text
OPENAI_MODEL=gpt-5.4-mini
APP_ACCESS_PASSWORD=
APP_SESSION_SECRET=
APP_COOKIE_SECURE=0
```

### 3. Start the web app

```powershell
python run_web.py
```

Then open:

```text
http://127.0.0.1:8000
```

## Main Entry Points

### Mobile-first web app

```powershell
python run_web.py
```

### Minimal chat example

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

## Repository Map

```text
agent_learning_template/
├─ app_server.py          # FastAPI app entry
├─ run_web.py             # Local web launch script
├─ run_basic_chat.py      # Minimal chat example
├─ run_tool_agent.py      # Tool-calling example
├─ run_desktop.py         # Desktop learning UI
├─ src/                   # Agent runtime, config, and tools
├─ static/                # Mobile-first frontend assets
├─ tests/                 # Basic backend and tool tests
└─ docs/                  # Product, API, deployment, and roadmap docs
```

## Testing

```powershell
python -m unittest discover -s tests -v
```

## Deployment

This repository already includes:

- `Dockerfile`
- `render.yaml`

If you deploy it publicly, set these environment variables:

```text
APP_ACCESS_PASSWORD=your_shared_password
APP_SESSION_SECRET=a_long_random_secret
APP_COOKIE_SECURE=1
```

That enables a shared-password gate backed by a server-side session cookie, which helps prevent anonymous use of your OpenAI quota.

## Documentation

- [Chinese README](README_CN.md)
- [Project overview](docs/project_overview.md)
- [API reference](docs/api_reference.md)
- [30-day learning plan](docs/30_day_plan.md)
- [Chat UI guide](docs/chat_ui_guide.md)
- [Mobile web guide](docs/mobile_web_guide.md)
- [Render deployment guide](docs/public_render_deploy.md)
- [Roadmap](docs/roadmap.md)

## Roadmap

Short-term directions:

- Persist conversations in a database
- Add real user authentication
- Support file upload and document Q&A
- Improve the tool trace UI

Longer-term directions:

- Multi-agent workflows
- Voice input and output
- Team or shared workspaces
- Native mobile packaging

## Project Positioning

Pocket Agent Lab sits between a tutorial and a product starter:

- simpler than a full production platform
- more complete than a one-file demo
- structured enough to grow with your ideas
