def rank_candidates(candidate_results: list) -> list:
    """Sorts candidate results by total score in descending order."""
    ranked_candidates = sorted(
        candidate_results, 
        key=lambda x: x.get("scores", {}).get("total_score", 0), 
        reverse=True
    )
    return ranked_candidates
