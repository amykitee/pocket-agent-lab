# Contributing

## Development Setup

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `OPENAI_API_KEY` in `.env` before running the app locally.

## Local Commands

Run the web app:

```powershell
python run_web.py
```

Run tests:

```powershell
python -m unittest discover -s tests -v
```

## Contribution Notes

- Keep API keys and secrets out of the repository.
- Add or update tests when changing backend behavior.
- Prefer small, reviewable changes over large mixed commits.
- Keep docs in sync when adding or changing entry points.
