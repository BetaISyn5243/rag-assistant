from rag_assistant.retrieval import reciprocal_rank_fusion


def test_rrf_rewards_agreement_between_rankings():
    fused = reciprocal_rank_fusion([[1, 2, 3], [3, 2, 4]], k=60)
    assert [item for item, _ in fused] == [3, 2, 1, 4]
    assert dict(fused)[2] == 2 / 62


def test_rrf_weights_scale_a_ranking():
    fused = reciprocal_rank_fusion([[1], [2]], weights=[0.5, 1.0])
    assert [item for item, _ in fused] == [2, 1]


def test_rrf_with_one_empty_ranking_keeps_order():
    assert [i for i, _ in reciprocal_rank_fusion([[5, 6], []])] == [5, 6]
