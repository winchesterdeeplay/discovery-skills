"""Bounded search over binary design decisions. Both objectives are maximized."""
import math
import random


def pareto(points):
    best = -1
    for x, y in sorted(set(points), reverse=True):
        if y > best:
            yield x, y
            best = y


def area(points):
    last = 0
    total = 0
    for x, y in pareto(points):
        total += x * (y - last)
        last = y
    return total


def share(pair):
    return min(9, int(10 * pair[0] / (sum(pair) or 1)))


def search(evaluate, bits, budget, seed=0, method="archive", cell=share):
    """evaluate(mask) returns a nonnegative pair or None. Zero must be feasible.
    Return every (mask, result) in order, including invalid and repeated trials.
    """
    if method not in ("random", "hill", "archive", "hill_unseen", "archive_repeat"):
        raise ValueError(method)
    if bits < 1 or budget < 1:
        raise ValueError("Positive bits and budget required")
    rng = random.Random(seed)
    trace, cells, seen = [], {}, set()
    for i in range(budget):
        if not i:
            mask = 0
        elif method == "random":
            mask = rng.randrange(1 << bits)
        else:
            parent = rng.choice(list(cells.values()))[0]
            options = [parent ^ (1 << j) for j in range(bits)]
            if method in ("archive", "hill_unseen"):
                options = [m for m in options if m not in seen] or options
            mask = rng.choice(options)
        seen.add(mask)
        result = evaluate(mask)
        if result is None:
            if not i:
                raise ValueError("Infeasible start")
        else:
            result = tuple(result)
            if len(result) != 2 or not all(math.isfinite(x) and x >= 0 for x in result):
                raise ValueError("Expected two finite nonnegative scores")
            key = cell(result) if method.startswith("archive") else 0
            if key not in cells or sum(result) > sum(cells[key][1]):
                cells[key] = (mask, result)
        trace.append((mask, result))
    return trace
