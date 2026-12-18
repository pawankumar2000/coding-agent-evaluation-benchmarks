def covered(spans, start, stop):
    return sum(max(0, min(b, stop) - max(a, start)) for a, b in spans)
