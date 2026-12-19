"""Load a folder of Markdown and text files into the vector store.

Usage: uv run python scripts/ingest_docs.py docs/
Re-running replaces each file's chunks and removes files that were deleted, so the store always
matches the folder. Run it from CI or a Cloud Run job when the documents change, not at app
startup, with a database user that may create the extension and table on the first run.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from my_package.rag import PgVectorStore, ingest, remove_missing


def main(folder: str) -> None:
    store = PgVectorStore(os.environ["DATABASE_URL"])
    store.ensure_schema()
    root = Path(folder)
    total = 0
    present: set[str] = set()
    for path in sorted(p for p in root.rglob("*") if p.suffix in {".md", ".txt"}):
        source = str(path.relative_to(root))
        present.add(source)
        count = ingest(source, path.read_text(encoding="utf-8"), store)
        total += count
        print(f"{path}: {count} chunks")
    for source in sorted(remove_missing(present, store)):
        print(f"{source}: removed")
    store.close()
    print(f"Done: {total} chunks")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs")
