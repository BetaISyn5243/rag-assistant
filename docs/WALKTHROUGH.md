# Walkthrough

## Reading order

| File (`src/rag_assistant/`) | What it does |
|---|---|
| `config.py` | all settings, from environment or `.env` |
| `providers.py` | builds embedding and chat models; fake ones for tests |
| `documents.py` | file → sections (page or heading) → chunks |
| `store.py` | all SQL: schema, save, vector search, full-text search |
| `retrieval.py` | modes and Reciprocal Rank Fusion |
| `answering.py` | prompt, LangChain chain, citation checking |
| `service.py` | `Assistant`: ingest, search, ask |
| `api.py`, `cli.py`, `static/index.html` | thin front ends over `Assistant` |

`eval/run_eval.py` measures it; `tests/` covers it.

## Ingest, step by step

1. `Assistant.setup()` embeds a probe string to learn the vector size, then `Store.init`
   creates the tables with `vector(N)`. The model name and size are saved in `meta`;
   a different model later is refused, because vectors from two models cannot be compared.
2. `load_sections` reads PDF pages (pypdf) or Markdown heading blocks. The Markdown split
   is hand-written because LangChain's header splitter strips indentation.
3. `chunk_sections` runs `RecursiveCharacterTextSplitter` inside each section
   (800 characters, 120 overlap). It tries paragraph, line, then word boundaries.
4. A fingerprint (file hash plus chunk settings) skips unchanged files.
5. Each chunk is embedded with its heading in front.
6. `save_document` upserts the document row and replaces its chunks in one transaction,
   so a failure cannot leave half a document. Files are identified by name: uploading a
   different file with the same name replaces the old one.

## Ask, step by step

1. `retrieve` embeds the question and gets 20 nearest chunks by cosine distance
   (`<=>`, HNSW index).
2. `keyword_search` builds a `tsquery` with `plainto_tsquery`, rewrites AND to OR, matches
   against a generated `tsvector` column (GIN index) and ranks with `ts_rank_cd`.
3. `reciprocal_rank_fusion` adds `weight / (60 + rank)` over both lists; top 5 win.
4. If the best cosine similarity is under `MIN_SIMILARITY`, stop: "not found".
5. `PROMPT | llm | StrOutputParser()` is the LangChain chain (LCEL). Sources are numbered
   inside `<source>` tags.
6. `parse_reply` returns "not found" if the model said `NOT_FOUND` or cited nothing valid.
   Valid numbers become file, page and heading. The answer text is not edited, because
   brackets can be real content (`data[0]`), so an invented number such as `[9]` can
   remain visible, with no source listed for it.

## Testing

Fake embeddings hash words into 256 buckets; the fake chat model quotes source 1. They
make the pipeline deterministic and offline, but they are **not semantic**, so tests prove
wiring and rules, never answer quality. Quality is measured by the evaluation with real
models. Database behaviour is tested against real Postgres in a separate `rag_test` schema.

