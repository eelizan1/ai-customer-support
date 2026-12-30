"""Try a customer question on the full AI pipeline without sending an email.

This calls the same decide() the poller uses. Nothing touches Gmail and nothing is written
to the database. It does call the Anthropic API and read the knowledge base from Postgres.

Run the cells one by one in the Jupyter Interactive window, or run the whole file:
    uv run python playground/try_pipeline.py
"""

# %% Setup: run this cell first
import asyncio
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

import nest_asyncio
from dotenv import load_dotenv

# Find the project root, also when Jupyter does not define __file__.
START = Path(globals().get("__file__", Path.cwd() / "cell")).resolve()
ROOT = next(folder for folder in START.parents if (folder / "pyproject.toml").exists())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

# Jupyter already runs an event loop. This lets the agents' run_sync() work inside it.
# Skipped in a terminal, where it would keep the script from exiting.
try:
    asyncio.get_running_loop()
    nest_asyncio.apply()
except RuntimeError:
    pass

# These imports need the path and .env from above.
import app.ai.decide as pipeline  # noqa: E402
from app.ai.schemas import AgentReply, Classification, Decision  # noqa: E402

# Show which knowledge base sections the agent reads.
logging.basicConfig(level=logging.WARNING, format="%(message)s")
logging.getLogger("app").setLevel(logging.INFO)


@dataclass
class PipelineResult:
    classification: Classification
    agent_reply: AgentReply | None  # None when the pipeline escalated before the agent ran
    decision: Decision


def run_pipeline(
    question: str, subject: str = "Question", has_attachments: bool = False
) -> PipelineResult:
    """Run decide() and also keep the models it creates along the way."""
    seen = {}

    def keep(name, step):
        def wrapper(*args):
            seen[name] = step(*args)
            return seen[name]

        return wrapper

    # The same layout format_thread() in app/gmail.py gives a real email.
    thread = f"Subject: {subject}\n\nCustomer (customer@example.com):\n{question.strip()}"
    with (
        patch.object(pipeline, "classify", keep("classification", pipeline.classify)),
        patch.object(pipeline, "write_reply", keep("agent_reply", pipeline.write_reply)),
    ):
        decision = pipeline.decide(thread, has_attachments)
    return PipelineResult(seen["classification"], seen.get("agent_reply"), decision)


def show(result: PipelineResult) -> None:
    for step, model in (
        ("1. Classifier", result.classification),
        ("2. Support agent", result.agent_reply),
        ("3. Final result", result.decision),
    ):
        if model is None:
            print(f"\n=== {step}: did not run, the pipeline escalated first ===")
        else:
            print(f"\n=== {step}: {type(model).__name__} ===")
            print(model.model_dump_json(indent=2))


# %% Type your question here
SUBJECT = "Paddle board losing air"
QUESTION = """
Hi, my paddle board slowly loses air overnight. What can I do?
"""
HAS_ATTACHMENTS = False

# %% Run the pipeline
result = run_pipeline(QUESTION, SUBJECT, HAS_ATTACHMENTS)
show(result)

# %% Look at one model, for example result.classification or result.agent_reply
result.decision
