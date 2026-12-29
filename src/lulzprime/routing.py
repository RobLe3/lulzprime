"""Explicit experiment for caller-owned, already verified PrimeIndex handles."""

from collections.abc import Iterable

from . import batch
from .index import CoverageError, PrimeIndex
from .utils import validate_index


def route_many(
    indices: Iterable[int],
    primary: PrimeIndex,
    secondary: PrimeIndex | None = None,
    *,
    on_miss: str = "raise",
) -> list[int]:
    """Use strict handles in order. Only uncovered ranks can use an explicit exact fallback."""
    maps = (primary,) if secondary is None else (primary, secondary)
    if on_miss not in ("raise", "classic", "steered") or any(m.on_miss != "raise" for m in maps):
        raise ValueError("Use strict maps and choose 'raise', 'classic' or 'steered' on the router")
    ranks = []
    for pos, index in enumerate(indices):
        try:
            validate_index(index)
        except (TypeError, ValueError) as exc:
            raise type(exc)(f"Invalid index at position {pos}: {exc}") from None
        ranks.append(index)
    pending = list(dict.fromkeys(ranks))
    answers: dict[int, int] = {}
    for reader in maps:
        # Even an empty batch checks identity and closure; never swallow data errors.
        covered = [n for n in pending if n <= reader.max_rank]
        answers.update(zip(covered, reader.resolve_many(covered), strict=True))
        pending = [n for n in pending if n > reader.max_rank]
    if pending:
        if on_miss == "raise":
            raise CoverageError("Rank outside selected map coverage")
        if on_miss == "steered":
            from .navigation import resolve_steered

            for rank in pending:
                answers[rank] = resolve_steered(rank)
        else:
            answers.update(zip(pending, batch.resolve_many(pending), strict=True))
    return [answers[n] for n in ranks]
