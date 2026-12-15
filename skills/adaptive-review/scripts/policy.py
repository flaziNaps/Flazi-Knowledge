"""Pure helpers for already classified answers and authorized candidate nodes."""

DAYS = (1, 3, 7, 14, 30, 60)


def interval(result, prior):
    if prior is not None and (type(prior) is not int or prior < 1):
        raise ValueError("invalid previous interval")
    if result == "recalled":
        return "stable", next((d for d in DAYS if d > (prior or 0)), DAYS[-1])
    if result == "partial":
        return "fragile", max((d for d in DAYS if d < (prior or 0)), default=1)
    if result == "missed":
        return "forgotten", 1
    raise ValueError("requires a completed recall result")


def select(nodes, now, minutes=18):
    """Use aware datetimes. Inputs are transient planning signals, not file fields."""
    candidates = []
    for n in nodes:
        if n.get("paused"):
            continue
        when = n.get("due")
        due = when is not None and when <= now
        if not (due or n.get("requested") or n.get("blocking") or n.get("weak")):
            continue
        if n["minutes"] <= 0:
            raise ValueError("invalid estimate")
        key = (not n.get("requested"), not (due or n.get("blocking")),
               -n.get("risk", 0), not n.get("goal"), not n.get("blocking"),
               not n.get("important"), not due, when is None, when, n["id"])
        candidates.append((key, n))
    chosen = []
    for _, n in sorted(candidates, key=lambda pair: pair[0]):
        if n["minutes"] <= minutes:
            chosen.append(n["id"])
            minutes -= n["minutes"]
    return chosen
