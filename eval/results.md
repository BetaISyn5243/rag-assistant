## Evaluation results

Embeddings `ollama:bge-m3`, LLM `ollama:gemma3:12b`; 12 sample files, 137 chunks (size 800, overlap 120); candidate_k=20, rrf_k=60, keyword_weight=1.0, min_similarity=0.0.

### All answerable questions (n=41)

| mode | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| vector | 0.878 | 0.951 | 0.976 | 0.917 |
| keyword | 0.512 | 0.683 | 0.756 | 0.601 |
| hybrid | 0.707 | 0.878 | 0.927 | 0.794 |

### paraphrase questions (n=19)

| mode | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| vector | 0.842 | 0.947 | 0.947 | 0.886 |
| keyword | 0.316 | 0.421 | 0.526 | 0.392 |
| hybrid | 0.526 | 0.737 | 0.842 | 0.635 |

### keyword questions (n=22)

| mode | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| vector | 0.909 | 0.955 | 1.000 | 0.943 |
| keyword | 0.682 | 0.909 | 0.955 | 0.782 |
| hybrid | 0.864 | 1.000 | 1.000 | 0.932 |

### Misses at 5

- vector: q36
- keyword: q04, q07, q08, q12, q17, q19, q29, q32, q36, q38
- hybrid: q32, q36, q38

### Hybrid sensitivity to KEYWORD_WEIGHT (same questions, not held out)

| weight | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| 0.25 | 0.756 | 0.854 | 0.927 | 0.819 |
| 0.5 | 0.732 | 0.878 | 0.927 | 0.811 |
| 1.0 | 0.707 | 0.878 | 0.927 | 0.794 |

### Best cosine similarity per question

| questions | min | median | max |
|---|---|---|---|
| answerable | 0.523 | 0.630 | 0.749 |
| unanswerable | 0.494 | 0.529 | 0.644 |

### End-to-end answers (vector)

Counts whether an answer was given and which file it cited, not text correctness.

- answerable questions that got an answer: 40/41
- of all answerable questions, answer cites the expected file: 40/41
- unanswerable questions correctly refused: 10/10

### End-to-end answers (hybrid)

Counts whether an answer was given and which file it cited, not text correctness.

- answerable questions that got an answer: 38/41
- of all answerable questions, answer cites the expected file: 38/41
- unanswerable questions correctly refused: 10/10
