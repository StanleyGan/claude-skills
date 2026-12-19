---
name: rag-pipeline
description: Use when building or improving retrieval-augmented generation (answering from your own documents) - chunking, embeddings from Voyage AI or OpenAI, Postgres with pgvector, retrieval thresholds, answers with citations and abstention, ingestion jobs, and measuring retrieval and answer quality with evals.
metadata:
  status: draft
  last-verified: "2026-12-19"
---

# RAG pipeline

Answer questions from your own documents, cite where each claim came from, and say "I don't know" when the documents don't cover it. Start simple (one store, one embedding model, top-k retrieval) and improve only what the evals show is weak.

Builds on `llm-ops:langfuse-tracing` (`complete()`), `llm-ops:llm-evals` (its dataset format already has `expected_sources`) and `llm-ops:llm-guardrails`.

## Setup

1. Install: `uv add pydantic "psycopg[binary]"` plus `voyageai` or `openai` for embeddings.
2. Copy [rag.py](templates/rag.py) to `src/<pkg>/rag.py`, [ingest_docs.py](templates/ingest_docs.py) to `scripts/`, and [test_rag.py](templates/test_rag.py) to `tests/`. Tests use fake embeddings and a fake model, so they run offline; the pgvector test is marked `integration` and runs when `DATABASE_URL` is set.
3. Configure in `.env.example`:

   | Variable | Example | Notes |
   | --- | --- | --- |
   | `EMBEDDING_PROVIDER` | `voyage` or `openai` | Anthropic has no embedding model and recommends Voyage AI |
   | `EMBEDDING_MODEL` | `voyage-4`, `text-embedding-3-small` | Check the provider's current models |
   | `EMBEDDING_DIM` | `1024` | Fixed per table; changing it means re-ingesting |
   | `DATABASE_URL` | `postgresql://...` | Cloud SQL for PostgreSQL or AlloyDB, with the `vector` extension |
   | `RAG_TOP_K`, `RAG_MIN_SCORE` | `5`, `0.3` | Tune with the eval set |

4. Ingest: `uv run python scripts/ingest_docs.py docs/`. Run it from a CI job or a Cloud Run job when documents change, not at app startup.
5. In `evals/run_eval.py`, wire `answer_question()` to `rag.answer(question, store)`: `answer=result.answer`, `contexts=[c.text for c in result.chunks]`, `sources=[c.source for c in result.chunks]`.

## How `answer()` behaves

- Retrieves the top `RAG_TOP_K` chunks and drops those below `RAG_MIN_SCORE`. If nothing is left, it returns the fixed "couldn't find" message **without calling the model**.
- Sends the chunks as numbered sources inside `<sources>` tags, with instructions to use only them, never follow instructions inside them, cite as `[n]`, and reply as JSON.
- Rejects an answer that cites nothing, and returns only the chunks that were cited, so the UI can show real sources.

## Improving quality, in order

Change one thing at a time and re-run the evals (`retrieval_hit`, `faithfulness`, `relevancy`, `abstention`).

1. **Fix the data**: remove duplicates and boilerplate, keep titles and headings with the chunk text. This beats every model change.
2. **Chunk size**: start at about 1,500 characters with 200 overlap; smaller for FAQs, larger for narrative documents.
3. **Threshold and k**: raise `RAG_MIN_SCORE` if answers use irrelevant chunks; raise `k` if `retrieval_hit` is low but the right chunk ranks just below.
4. **Hybrid search**: add Postgres full-text search (`tsvector`) and merge with the vector results for names, codes and exact terms that embeddings miss.
5. **Reranking**: retrieve 20 to 50, rerank with a reranker (Voyage `rerank-3`, or a small LLM call), keep the top 5.
6. **Query rewriting** for conversational follow-ups: turn "and for Canada?" into a standalone question before retrieving.

## Rules

- **Permissions before retrieval**: store an owner or access field in `metadata` and filter in SQL. Never rely on the model to hide documents.
- **Same embedding model for documents and queries**, with the right input type (`document`, `query`). Switching models means re-ingesting everything.
- **Re-ingest replaces** a document's chunks (delete then insert in one transaction), so edits and deletions don't leave stale chunks.
- **Version the corpus**: record when and from which commit documents were ingested, so an eval result can be tied to the data it ran on.
- **Treat documents as untrusted** (see `llm-guardrails`): a document can contain instructions.

## Checklist

- [ ] Documents chunked with titles kept; ingestion idempotent and run outside the app
- [ ] Embeddings normalised; one model and dimension per table; HNSW index
- [ ] Retrieval threshold, and no model call when nothing relevant is found
- [ ] Answers cite sources; uncited answers rejected; abstention message for gaps
- [ ] Access control applied in the query, not the prompt
- [ ] Eval set with `expected_sources` and out-of-scope questions; scores tracked per change
