"""Deterministic behavioral checks and negative controls for systems.py."""
import argparse
from collections import ChainMap
from itertools import combinations
import random
from types import SimpleNamespace
import systems


def expected_edition(base, custom, key):
    rules = ChainMap(custom, base)
    for _ in range(len(rules) + 1):
        if key not in rules:
            return key
        key = rules[key]
    return None


def replay_oracle(bays, allowed, events):
    # Invert the representation: track the crate occupying each open bay.
    owner = dict.fromkeys(bays)
    frames = []
    for action, bay in events:
        if action == "open":
            owner.setdefault(bay, None)
        else:
            owner.pop(bay, None)
        frame = {}
        for item in sorted(allowed):
            if item not in owner.values():
                for place in sorted(allowed[item]):
                    if place in owner and owner[place] is None:
                        owner[place] = item
                        break
            frame[item] = next((k for k, v in owner.items() if v == item), None)
        frames.append(frame)
    return frames


def exhaustive(prices, requests):
    free = [i for i, price in enumerate(prices) if price is not None]
    candidates = (sub for size in range(len(free)+1) for sub in combinations(free, size))
    valid = (sub for sub in candidates if all(
        any(a <= i <= b for i in sub) for a, b in requests))
    return min(valid, key=lambda sub: (sum(prices[i] for i in sub),
                                      len(sub), sub), default=None)


def cases():
    rng = random.Random(20261218)
    base = {"cover": "type", "type": "ink"}
    yield "edition", [(base, {}, "cover"), (base, {"type": "gold"}, "cover")]
    yield "edition", [(base, {}, "cover"), (base, {"type": "cover"}, "cover")]
    yield "edition", [(base, {"cover": "blue"}, "cover"), (base, {}, "cover")]
    yield "edition", [({}, {}, "leaf"), ({"leaf": "tree"}, {}, "leaf")]
    yield "dispatch", (["a", "b"], {"x": "ab", "y": "b"},
                       [("open","a"), ("close","a"), ("open","a")])
    yield "dispatch", (["b"], {"x": "ab"}, [("open","b"), ("open","a")])
    yield "dispatch", ([], {"z": "c", "a": "c"}, [("open","c"), ("close","c")])
    yield "dispatch", (["a"], {"z": "b"}, [])
    yield "observe", ([2, 9, 2], [(0,1), (1,2)])
    yield "observe", ([2, 4, 2], [(0,1), (1,2)])
    yield "observe", ([None, 1], [(0,0)])
    yield "observe", ([1, 1], [(0,1)])
    for _ in range(96):
        def rules():
            return {key: rng.choice("abcdef") for key in "abcd" if rng.random() < .6}
        catalog = rules()
        yield "edition", [(catalog, rules(), "a") for _ in range(4)]
        allowed = {c: rng.sample("abcd", rng.randrange(1,5)) for c in "xyz"}
        events = [(rng.choice(["open","close"]), rng.choice("abcd")) for _ in range(12)]
        yield "dispatch", (["a","c"], allowed, events)
        n = rng.randint(2, 9)
        prices = [rng.choice([None, 1, 2, 3, 6]) for _ in range(n)]
        windows = [tuple(sorted(rng.choices(range(n), k=2))) for _ in range(rng.randrange(7))]
        yield "observe", (prices, windows)


def check(module, name, data):
    if name == "edition":
        cache = {}
        for base, custom, root in data:
            expected = expected_edition(base, custom, root)
            try:
                got = module.edition(cache, base.copy(), custom.copy(), root)
            except ValueError:
                if expected is None:
                    continue
                return False
            if expected is None or got != expected:
                return False
        return True
    if name == "dispatch":
        expected = replay_oracle(*data)
        return module.dispatch(*data) == expected
    expected = exhaustive(*data)
    return module.observe(*data) == expected


def stale(cache, base, custom, root):
    if root not in cache:
        cache[root] = systems.edition({}, base, custom, root)
    return cache[root]


def forget(bays, allowed, events):
    online, frames = set(bays), []
    for event in events:
        action, bay = event
        frames.extend(systems.dispatch(online, allowed, [event]))
        if action == "open":
            online.add(bay)
        else:
            online.discard(bay)
    return frames


def cheapest(prices, windows):
    chosen = set()
    for a, b in sorted(windows, key=lambda w: w[1]):
        if not any(a <= i <= b for i in chosen):
            possible = [i for i in range(a,b+1) if prices[i] is not None]
            if not possible:
                return None
            chosen.add(min(possible, key=lambda i: (prices[i], i)))
    return tuple(sorted(chosen))


def report(module, label):
    failures = {name: [] for name in ("edition", "dispatch", "observe")}
    for i, (name, data) in enumerate(cases()):
        try:
            ok = check(module, name, data)
        except Exception as exc:
            print(f"{label} case {i} raised {exc!r}")
            ok = False
        if not ok:
            failures[name].append(i)
    for name, bad in failures.items():
        print(f"{label:10} {name:10} {100-len(bad)}/100 passed, first failure: {next(iter(bad), '-')}")
    return failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", action="store_true", help="also grade trusted candidate.py")
    args = parser.parse_args()
    if any(report(systems, "reference").values()):
        raise SystemExit("Reference failed")
    controls = SimpleNamespace(edition=stale, dispatch=forget, observe=cheapest)
    if not all(report(controls, "flawed").values()):
        raise SystemExit("A flawed control escaped detection")
    if args.candidate:
        import candidate
        raise SystemExit(int(any(report(candidate, "candidate").values())))
