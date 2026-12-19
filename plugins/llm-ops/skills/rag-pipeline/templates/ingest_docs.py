"""Load a folder of Markdown and text files into the vector store.

Usage: uv run python scripts/ingest_docs.py docs/
Re-running replaces each file's chunks, so it is safe after edits. Run it from CI or a
Cloud Run job when the documents change, not at app startup.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from my_package.rag import PgVectorStore, ingest


def main(folder: str) -> None:
    store = PgVectorStore(os.environ["DATABASE_URL"])
    root = Path(folder)
    total = 0
    for path in sorted(p for p in root.rglob("*") if p.suffix in {".md", ".txt"}):
        count = ingest(str(path.relative_to(root)), path.read_text(encoding="utf-8"), store)
        total += count
        print(f"{path}: {count} chunks")
    print(f"Done: {total} chunks")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs")
