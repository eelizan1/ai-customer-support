# AI Customer Support

A Python backend for an AI agent that will answer customer support emails: read new messages from Gmail, work out what each one is about, and either reply using a knowledge base or pass it to a person.

> **Status: early development.** Only the project foundation exists today: a FastAPI app with a health check, and typed settings. The email and AI features under [Planned](#planned) are not built yet.

I'm building this by following Datalumina's [Customer Support Automation](https://learn.datalumina.com/docs/customer-support-automation) course.

## What works now

- `app/main.py`: a FastAPI app with one endpoint, `GET /health`, which returns `{"status": "ok"}`.
- `app/config.py`: a settings class that loads and validates configuration from environment variables or a `.env` file. The app does not import it yet, so the server starts without any credentials.

## Planned

1. Poll a Gmail inbox on a fixed interval.
2. Store emails and events in Postgres (Supabase).
3. Skip messages the agent should not answer, such as its own replies, using plain Python checks.
4. Classify each email with a small, fast Claude model.
5. Draft a reply with a larger Claude model that can search a knowledge base.
6. Let application code, not the model, decide whether to send the reply or hand the email to a person.
7. Add evals, an admin dashboard, and a Docker deployment.

## Tech stack

| Purpose | Tool | In use yet? |
| --- | --- | --- |
| Language and packages | Python 3.13+, [uv](https://docs.astral.sh/uv/) | Yes |
| Web API | FastAPI | Yes |
| Configuration | pydantic-settings, python-dotenv | Defined, not wired in |
| AI | Pydantic AI with Anthropic models | Installed only |
| Email | Gmail API | Installed only |
| Database | Postgres through psycopg | Installed only |
| Evals | pydantic-evals | Installed only |

## Getting started

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which can also install Python 3.13 for you.

```bash
git clone https://github.com/eelizan1/ai-customer-support.git
cd ai-customer-support
uv sync
uv run fastapi dev app/main.py
```

Then open <http://localhost:8000/health>. FastAPI also serves interactive API docs at <http://localhost:8000/docs>.

## Configuration

You don't need this to run the health check. To use the settings class, copy the example file and fill it in:

```bash
cp .env.example .env
```

| Variable | Required | Description |
| --- | --- | --- |
| `GOOGLE_CLIENT_ID` | Yes | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Yes | Google OAuth client secret |
| `GOOGLE_REFRESH_TOKEN` | Yes | Refresh token for the support inbox |
| `DATABASE_URL` | Yes | Postgres connection string |
| `ANTHROPIC_API_KEY` | For AI features | Read from the environment by Pydantic AI |
| `CLASSIFIER_MODEL` | No | Model for classifying emails (default `anthropic:claude-haiku-5-5`) |
| `AGENT_MODEL` | No | Model for resolving support issues (default `anthropic:claude-sonnet-5-5`) |
| `POLL_INTERVAL_SECONDS` | No | Seconds between inbox checks (default `60`; the example file sets `30`) |
| `DASHBOARD_USERNAME` | No | Dashboard login name (default `admin`) |
| `DASHBOARD_PASSWORD` | No | Dashboard password (empty by default) |
| `PYDANTIC_AI_NO_BANNER` | No | Set to `1` in the example file for Pydantic AI |

`.env` and `credentials.json` are ignored by git. Keep real credentials out of the repository.

## Project structure

```text
ai-customer-support/
├── app/
│   ├── __init__.py
│   ├── config.py        # Settings loaded from the environment
│   └── main.py          # FastAPI app and health check
├── .env.example         # Template for local configuration
├── .python-version
├── pyproject.toml       # Project metadata and dependencies
└── uv.lock              # Locked dependency versions
```
