"""Reference implementations for cache isolation, event replay and scheduling. Python 3.10+, standard library only."""
from functools import lru_cache


def edition(cache, catalog, overrides, root):
    """Resolve a chain of editorial aliases in a workspace-specific cache."""
    identity = (tuple(sorted(catalog.items())), tuple(sorted(overrides.items())))
    key = identity, root
    if key in cache:
        return cache[key]
    rules = {**catalog, **overrides}
    seen = set()
    name = root
    while name in rules:
        if name in seen:
            raise ValueError("cycle")
        seen.add(name)
        name = rules[name]
    cache[key] = name
    return name


def dispatch(bays, allowed, events):
    """Replay warehouse moves. Reconcile all affected crates in stable order."""
    online = set(bays)
    positions = {crate: None for crate in allowed}
    history = []
    for action, target in events:
        if action == "close":
            online.discard(target)
        elif action == "open":
            online.add(target)
        else:
            raise ValueError(action)
        used = set()
        for crate in sorted(positions):
            bay = positions[crate]
            if bay not in online:
                positions[crate] = None
            else:
                used.add(bay)
        for crate in sorted(positions):
            if positions[crate] is None:
                choices = (online & set(allowed[crate])) - used
                if choices:
                    bay = min(choices)
                    positions[crate] = bay
                    used.add(bay)
        history.append(positions.copy())
    return history


def observe(prices, requests):
    """Minimize total cost, then count, then the tuple of slot indices."""
    windows = tuple(requests)

    @lru_cache(None)
    def best(previous):
        # Earlier windows have already been hit. The next required observation
        # must fall within the remaining window with the earliest deadline.
        pending = [(end, start) for start, end in windows if start > previous]
        if not pending:
            return 0, 0, ()
        end, start = min(pending)
        options = []
        for i in range(start, end + 1):
            if prices[i] is None:
                continue
            tail = best(i)
            if tail is not None:
                cost, count, slots = tail
                options.append((prices[i] + cost, count + 1, (i,) + slots))
        return min(options, default=None)

    result = best(-1)
    return None if result is None else result[2]
