"""Push local prompt defaults to Langfuse as new versions.

Usage: uv run python scripts/sync_prompts.py [--label staging] [name ...]
New versions get the given label (default "staging"). Promote a version to
"production" in the Langfuse UI after it passes evals.
"""

from __future__ import annotations

import argparse

from dotenv import load_dotenv

load_dotenv()

from langfuse import get_client  # noqa: E402

from my_package.prompts import DEFAULTS  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", help="prompt names to push (default: all)")
    parser.add_argument("--label", default="staging")
    parser.add_argument("--message", default="Synced from repository defaults")
    args = parser.parse_args()

    lf = get_client()
    for name in args.names or sorted(DEFAULTS):
        try:
            current = lf.get_prompt(name, label=args.label, cache_ttl_seconds=0)
            if current.prompt == DEFAULTS[name]:
                print(f"{name}: unchanged (version {current.version})")
                continue
        except Exception:
            pass  # prompt or label doesn't exist yet
        created = lf.create_prompt(
            name=name, prompt=DEFAULTS[name], labels=[args.label], type="text", commit_message=args.message
        )
        print(f"{name}: created version {created.version} with label {args.label!r}")
    lf.flush()


if __name__ == "__main__":
    main()
