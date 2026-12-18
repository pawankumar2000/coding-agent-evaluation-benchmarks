# Three ways a plausible implementation fails

A cache remembers too much. A warehouse scheduler remembers too little. An observatory chooses the cheapest slot and misses a cheaper plan. Each exercise has a runnable reference, a deliberately flawed control and a separate calculation of the expected answer.

These are original, AI-assisted simulations with fictional scenarios and generated data. The results measure software behavior on public fixtures. No model was tested, and no client code, private tests or production measurements are included.

## Reproduce the comparison

Run from the repository root with Python 3.10 or 3.12. Only the standard library is required.

```sh
python3 -B evaluate_systems.py
```

| Exercise | Reference | Flawed control | Errors caught |
|---|---:|---:|---:|
| [Publishing cache](#1-publishing-cache) | 100/100 | 12/100 | 88 |
| [Warehouse replay](#2-warehouse-replay) | 100/100 | 40/100 | 60 |
| [Observatory planning](#3-observatory-planning) | 100/100 | 90/100 | 10 |

Each row uses four fixed scenarios and 96 seeded scenarios. One failed assertion fails the whole scenario. A cache scenario may contain several lookups and a warehouse scenario checks the entire history. The error counts describe these particular controls and input distributions. They do not rank general task difficulty.

**Try a repair.** Give the solver this brief and [candidate.py](candidate.py). Keep [systems.py](systems.py) and [evaluate_systems.py](evaluate_systems.py) aside. Replace the three starter functions and run the command below. Exit code 0 requires all candidate scenarios to pass. Only run code you trust. Use a sandbox for unfamiliar submissions.

```sh
python3 -B evaluate_systems.py --candidate
```

## 1. Publishing cache

**Task.** Implement `edition(cache, catalog, overrides, root)`. A publisher maps page elements to design tokens. Both input maps have string keys and values. Follow aliases until reaching a name absent from both maps. Workspace overrides take precedence at every hop. Raise ValueError on a reachable cycle. The caller may reuse the same cache dictionary across requests. Any cached result must be valid for the current rules.

**Counterexample.** The catalog maps cover → type → ink. A second workspace changes type → gold. Looking up cover twice should return ink and then gold. A cache keyed only by cover returns ink twice. An override pointing type back to cover must instead raise an error.

**Repair and grading.** The reference keys each successful result by both sorted maps and the starting name. This favors clarity over memory efficiency. A production cache would also need bounds. The independent check uses layered lookup and a hop limit based on the number of defined keys. This checks observable behavior without requiring a specific cache layout. It cannot establish whether a correct candidate actually uses caching.

## 2. Warehouse replay

**Task.** Implement `dispatch(bays, allowed, events)`. Initially the listed bays are open and all crates are waiting. The mapping gives each crate its allowed single-letter bays. Each event opens or closes one bay, idempotently. Preserve every legal placement. Release crates from closed bays, then process waiting crates in lexicographic order. Assign the first free allowed bay in lexicographic order or None. Return a separate dictionary of all crate positions after each event. Empty input produces no frames.

**Counterexample.** Bay b is open and crate x fits a or b. The events open b again and then open a. The correct history keeps x at b both times. Recomputing from scratch moves x to a even though both frames individually look legal.

**Repair and grading.** The reference carries crate positions across events. The checker independently tracks the occupant of each open bay. Comparing every frame catches unnecessary moves, lost reservations and histories accidentally overwritten by later updates. This is a deterministic replay exercise with no real equipment or concurrent threads.

## 3. Observatory planning

**Task.** Implement `observe(prices, requests)`. Slot indices start at zero. Each slot has a positive integer price or None for a closure. Each request is a valid inclusive interval of indices. A single observation satisfies every request containing that slot. Return the increasing tuple of distinct slots minimizing total cost, then count, then lexicographic order. Return None if infeasible and () when no requests exist.

**Counterexample.** With prices [2, 4, 2] and requests [0, 1] and [1, 2], choosing the cheapest slot per request produces (0, 2). Slot (1,) costs the same and uses one fewer observation. With prices [3, 4, 3], the same mistake costs 6 instead of 4.

**Repair and grading.** The reference branches on the earliest-ending uncovered interval. The first necessary selection can be restricted to that interval because earlier slots cover no request that its selected slot would miss. After choosing a slot, remaining windows start strictly later. Memoization avoids repeatedly solving the same suffix. The checker enumerates every subset of open slots for instances of at most nine slots. This deliberately expensive check is practical at that scale and independent of the optimization logic.

## How to interpret the results

The greedy planner passed 90 cases despite violating the objective. Keep the explicit tie case even if more random cases are added. To evaluate an agent, generate new held-out cases, restrict access to solutions and record the budget, model and tool settings separately. These public examples are intended for review and practice.
