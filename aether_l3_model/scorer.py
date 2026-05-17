from __future__ import annotations

from .utils import clamp


def raw_dependency_importance(f: dict) -> float:
    """Return an unnormalized importance score for a dependency-repo pair."""
    score = 1.0

    # Domain-specific dependencies matter more for Ethereum/Web3 repos.
    score += 0.42 * f["core_eth_hits"]
    score += 0.38 * f["crypto_hits"]

    # If dependency and repo share naming/domain tokens, it may be closer to core logic.
    score += 0.18 * min(f["shared_token_count"], 3)

    # Dependencies used everywhere are often generic infrastructure, so reduce slightly.
    # But do not crush them, because shared foundational libs can still matter.
    score -= 0.28 * f["dep_frequency_ratio"]

    # Obvious utility/dev/test deps are normally less central to project credit.
    score -= 0.16 * min(f["generic_hits"], 3)
    score -= 0.20 * min(f["devtool_hits"], 2)

    # Client/sdk/wrapper can be important, but often represents integration layer.
    score -= 0.05 * min(f["wrapper_hits"], 2)

    return max(0.05, score)


def score_group(features_for_repo: list[dict]) -> list[dict]:
    """Score all dependencies of a single dependent repo.

    We use soft normalization so each repo's weights are comparable but still bounded.
    Higher raw importance gets a larger share of the dependency-credit budget.
    """
    n = len(features_for_repo)
    if n == 0:
        return []

    raw_scores = [raw_dependency_importance(f) for f in features_for_repo]
    total_raw = sum(raw_scores) or 1.0

    # More dependencies usually means each dependency gets smaller individual weight.
    # This budget range imitates human-style dependency contribution judgments.
    if n <= 5:
        budget = 0.34
    elif n <= 15:
        budget = 0.48
    elif n <= 40:
        budget = 0.62
    else:
        budget = 0.72

    scored = []
    for f, raw in zip(features_for_repo, raw_scores):
        share = raw / total_raw
        weight = budget * share

        # Keep per-edge predictions sane. Most dependency edges are small.
        if f["core_eth_hits"] or f["crypto_hits"]:
            max_edge = 0.18
        else:
            max_edge = 0.08

        # Very generic/dev deps should not dominate.
        if f["generic_hits"] or f["devtool_hits"]:
            max_edge = min(max_edge, 0.045)

        weight = clamp(weight, 0.0005, max_edge)
        scored.append({
            "dependency": f["dependency"],
            "repo": f["repo"],
            "weight": round(weight, 10),
            "raw_importance": round(raw, 6),
        })
    return scored
