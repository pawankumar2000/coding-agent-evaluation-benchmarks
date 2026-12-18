def covered(spans, start, stop):
    # Common mistake: a nested report moves the frontier backwards.
    edge, total = start, 0
    for a, b in sorted(spans):
        total += max(0, min(b, stop) - max(edge, a, start))
        edge = b
    return total
