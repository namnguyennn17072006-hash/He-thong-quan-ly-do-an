"""R17–R18. Round the council mean before using it in the final mark."""
from collections.abc import Sequence
from decimal import Decimal, ROUND_HALF_UP

Score = Decimal | float | int


def _mean(scores: Sequence[Score | None], quantum: Decimal) -> Decimal | None:
    if not scores:
        return None
    total = Decimal(0)
    for score in scores:
        if score is None:
            return None
        # MySQL returns DECIMAL, SQLite may return a float.
        total += score if isinstance(score, Decimal) else Decimal(str(score))
    return (total / len(scores)).quantize(quantum, rounding=ROUND_HALF_UP)


def calculate_council_score(scores: Sequence[Score | None]) -> Decimal | None:
    """Include one entry per eligible grader, even for missing sheets."""
    return _mean(scores, Decimal("0.01"))


def calculate_final_score(
    advisor: Score | None, reviewer: Score | None, council: Decimal | None,
) -> Decimal | None:
    """Each role counts once. The council mark has already been rounded."""
    return _mean((advisor, reviewer, council), Decimal("0.1"))


def calculate_group_score(final_scores: Sequence[Decimal | None]) -> Decimal | None:
    """Archive the mean only when all students have a published mark."""
    return _mean(final_scores, Decimal("0.01"))
