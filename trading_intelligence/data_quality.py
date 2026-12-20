"""Explicit quality gates for deciding whether market feeds may be merged."""
import math


def assess_feed_consistency(median_absolute_difference_pct, threshold_pct=0.1):
    """Classify price-feed agreement; never silently merge a mismatched pair."""
    value = float(median_absolute_difference_pct)
    threshold = float(threshold_pct)
    if not math.isfinite(value) or value < 0:
        raise ValueError("median absolute difference must be finite and non-negative")
    if not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold must be finite and positive")
    passed = value <= threshold
    return {
        "status": "PASS" if passed else "MISMATCH_DO_NOT_MERGE",
        "median_absolute_difference_pct": value,
        "threshold_pct": threshold,
        "may_merge_feeds": passed,
        "research_scope": "cross_feed_research_allowed" if passed else "single_feed_only",
    }
