## Evaluation results

Embeddings `openai:gemini-embedding-2`; 12 sample files, 137 chunks (size 800, overlap 120); candidate_k=20, rrf_k=60, keyword_weight=1.0, min_similarity=0.0.

### All answerable questions (n=41)

| mode | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| vector | 0.854 | 0.976 | 0.976 | 0.902 |
| keyword | 0.512 | 0.683 | 0.756 | 0.601 |
| hybrid | 0.732 | 0.854 | 0.878 | 0.783 |

### paraphrase questions (n=19)

| mode | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| vector | 0.842 | 1.000 | 1.000 | 0.904 |
| keyword | 0.316 | 0.421 | 0.526 | 0.392 |
| hybrid | 0.579 | 0.737 | 0.789 | 0.645 |

### keyword questions (n=22)

| mode | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| vector | 0.864 | 0.955 | 0.955 | 0.902 |
| keyword | 0.682 | 0.909 | 0.955 | 0.782 |
| hybrid | 0.864 | 0.955 | 0.955 | 0.902 |

### Misses at 5

- vector: q07
- keyword: q04, q07, q08, q12, q17, q19, q29, q32, q36, q38
- hybrid: q07, q17, q32, q36, q38

### Hybrid sensitivity to KEYWORD_WEIGHT (same questions, not held out)

| weight | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| 0.25 | 0.780 | 0.854 | 0.902 | 0.820 |
| 0.5 | 0.756 | 0.854 | 0.878 | 0.803 |
| 1.0 | 0.732 | 0.854 | 0.878 | 0.783 |

### Best cosine similarity per question

| questions | min | median | max |
|---|---|---|---|
| answerable | 0.705 | 0.791 | 0.869 |
| unanswerable | 0.662 | 0.694 | 0.746 |
