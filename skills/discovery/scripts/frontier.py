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
    if method not in ("random", "hill", "archive", "hill_unseen", "archive_repeat", "swap"):
        raise ValueError(method)
    if bits < 1 or budget < 1:
        raise ValueError("Positive bits and budget required")
    rng = random.Random(seed)
    trace, cells, seen = [], {}, set()
    blocked = set()
    for i in range(budget):
        source = None
        if not i:
            mask = 0
        elif method == "swap":
            parent = cells[rng.choice(list(pareto(cells)))][0]
            additions = [parent | (1 << j) for j in range(bits) if not parent & (1 << j)]
            moves = additions[:]
            if parent in blocked:
                moves.extend(a ^ (1 << j) for a in additions
                             for j in range(bits) if parent & (1 << j))
            options = [m for m in moves if m not in seen]
            if options:
                mask = rng.choice(options)
                if mask in additions:
                    source = parent
            else:
                mask = rng.randrange(1 << bits)
                if len(seen) < 1 << bits:
                    while mask in seen:
                        mask = rng.randrange(1 << bits)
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
            if source is not None:
                blocked.add(source)
            if not i:
                raise ValueError("Infeasible start")
        else:
            result = tuple(result)
            if len(result) != 2 or not all(math.isfinite(x) and x >= 0 for x in result):
                raise ValueError("Expected two finite nonnegative scores")
            key = cell(result) if method.startswith("archive") else 0
            if method == "swap":
                key = result
            if key not in cells or sum(result) > sum(cells[key][1]):
                cells[key] = (mask, result)
        trace.append((mask, result))
    return trace


def solve(spec, budget=64, seed=0, method="swap"):
    """Select a portfolio from a trusted local JSON-compatible project list."""
    limit = spec["budget"]
    items = spec["items"]
    if type(limit) is not int or limit < 0 or not isinstance(items, list) or not items:
        raise ValueError("Expected integer budget and a nonempty list")
    if any(not isinstance(row, list) or len(row) != 3 or
           any(type(v) is not int or v < 0 for v in row) for row in items):
        raise ValueError("Expected [cost, benefit, resilience] nonnegative integers")

    def evaluate(mask):
        cost = a = b = 0
        for i, (w, x, y) in enumerate(items):
            if mask & (1 << i):
                cost += w
                a += x
                b += y
        return (a, b) if cost <= limit else None

    trace = search(evaluate, len(items), budget, seed, method)
    representatives = {p: m for m, p in trace if p is not None}
    return {"evaluations": len(trace), "unique": len(set(m for m, _ in trace)),
            "frontier": [{"objectives": point, "indices": [
                i for i in range(len(items)) if representatives[point] & (1 << i)]}
                for point in pareto(representatives)]}


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    cli = argparse.ArgumentParser(description="Explore a two-objective portfolio")
    cli.add_argument("input", type=Path)
    cli.add_argument("--trials", type=int, default=64)
    cli.add_argument("--seed", type=int, default=0)
    cli.add_argument("--method", choices=["random", "hill", "archive", "swap"], default="swap")
    args = cli.parse_args()
    print(json.dumps(solve(json.loads(args.input.read_text()), args.trials,
                           args.seed, args.method), indent=2))
