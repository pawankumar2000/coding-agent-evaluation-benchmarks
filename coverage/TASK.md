# Repair the outage meter

An incident may be reported by several monitors. Our invoice currently counts the same minute twice. Repair `covered(spans, start, stop)` in starter.py. Return the number of **distinct** minutes covered inside the reporting window.

All endpoints are integers. Both the window and each span are half-open, so a span ending at the window start contributes zero. Ignore empty or reversed spans. Empty or reversed windows return zero. Input may be an unsorted list or a one-shot iterable of pairs. Do not modify caller data. Endpoints can be trillions of minutes apart. Use O(n log n) time or better, independent of window width.

Example: `covered([(2, 9), (3, 5), (8, 15)], 4, 11)` returns 7.

Run from the repository root with `python3 grade.py coverage coverage/starter.py`.
