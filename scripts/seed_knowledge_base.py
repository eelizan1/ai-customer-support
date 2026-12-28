"""Load the knowledge_base/*.md files into the knowledge_base table.

Each file is a section and each "## " heading in it is one row. Running this again
updates existing rows, which also overwrites any edits made directly in the database.
"""

import re
from pathlib import Path

from app import db

KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parent.parent / "knowledge_base"


def load_entries(path: Path) -> list[tuple[str, str]]:
    """Return the (title, content) pairs of a section file."""
    # The capture group makes split() return [intro, title, content, title, content, ...].
    parts = re.split(r"^## (.+)$", path.read_text(encoding="utf-8"), flags=re.MULTILINE)
    return [(title.strip(), content.strip()) for title, content in zip(parts[1::2], parts[2::2])]


def main() -> None:
    paths = sorted(KNOWLEDGE_BASE_DIR.glob("*.md"))
    if not paths:
        raise SystemExit(f"No .md files found in {KNOWLEDGE_BASE_DIR}")

    # One transaction, so a failure part way through leaves the table unchanged.
    with db.connect() as conn, conn.transaction():
        for path in paths:
            entries = load_entries(path)
            for title, content in entries:
                conn.execute(
                    """
                    insert into knowledge_base (section, title, content)
                    values (%s, %s, %s)
                    on conflict (section, title) do update
                      set content = excluded.content, updated_at = now()
                    """,
                    (path.stem, title, content),
                )
            print(f"{path.stem}: {len(entries)} entries")


if __name__ == "__main__":
    main()
