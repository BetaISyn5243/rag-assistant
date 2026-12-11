"""Vector, keyword and hybrid retrieval; hybrid merges ranks with Reciprocal Rank Fusion."""

from dataclasses import dataclass, replace
from typing import Literal

from langchain_core.embeddings import Embeddings

from .store import Hit, Store

Mode = Literal["vector", "keyword", "hybrid"]


@dataclass(frozen=True)
class Retrieval:
    hits: list[Hit]
    # Best cosine similarity of any chunk, whatever the mode ranked first.
    best_similarity: float


def reciprocal_rank_fusion(
    rankings: list[list[int]], k: int = 60, weights: list[float] | None = None
) -> list[tuple[int, float]]:
    """score(item) = sum over rankings of weight / (k + rank), rank starting at 1.

    Only ranks are used, so cosine similarity and ts_rank never need a common scale.
    """
    scores: dict[int, float] = {}
    for ranking, weight in zip(rankings, weights or [1.0] * len(rankings), strict=True):
        for rank, item in enumerate(ranking, 1):
            scores[item] = scores.get(item, 0.0) + weight / (k + rank)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


def retrieve(
    store: Store,
    embeddings: Embeddings,
    query: str,
    mode: Mode = "hybrid",
    top_k: int = 5,
    candidate_k: int = 20,
    rrf_k: int = 60,
    keyword_weight: float = 1.0,
) -> Retrieval:
    candidate_k = max(candidate_k, top_k)
    vector_hits = store.vector_search(embeddings.embed_query(query), candidate_k)
    best = vector_hits[0].score if vector_hits else 0.0

    if mode == "vector":
        return Retrieval(vector_hits[:top_k], best)

    keyword_hits = store.keyword_search(query, candidate_k)
    if mode == "keyword":
        return Retrieval(keyword_hits[:top_k], best)

    by_id = {hit.chunk_id: hit for hit in [*vector_hits, *keyword_hits]}
    fused = reciprocal_rank_fusion(
        [[h.chunk_id for h in vector_hits], [h.chunk_id for h in keyword_hits]],
        rrf_k,
        [1.0, keyword_weight],
    )
    return Retrieval([replace(by_id[i], score=s) for i, s in fused[:top_k]], best)
