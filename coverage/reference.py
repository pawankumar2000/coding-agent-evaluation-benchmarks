def covered(spans, start, stop):
    """Count only the suffix extending past the furthest covered point."""
    if stop <= start:
        return 0
    edge, total = start, 0
    for left, right in sorted(spans):
        if left >= stop:
            break
        left = max(left, edge)
        right = min(right, stop)
        if right > left:
            total += right - left
            edge = right
    return total
