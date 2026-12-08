"""Separate implementation of grid wall building: greedy growing (Grimani) and the
shrinking, influence-map and dynamic-reference variants described in Chawan's 2008
DigiPen MS thesis (advisor D. Volper). Written from the thesis prose; no thesis code copied.

Cells: FREE (wall may be built), BARRIER and GOLD (impassable, never walled).
Movement is 4-connected. The wall is the set of FREE cells 4-adjacent to the interior,
so the interior is closed by construction.
"""
import math
import random
from collections import deque

FREE, BARRIER, GOLD = 0, 1, 2
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def make_map(seed, size=40, gold_clusters=3, barrier_blobs=5):
    rng = random.Random(seed)
    grid = [[FREE] * size for _ in range(size)]
    c = size // 2
    start = (c + rng.randint(-3, 3), c + rng.randint(-3, 3))

    def blob(kind, cx, cy, cells):
        x, y = cx, cy
        for _ in range(cells):
            if 0 <= x < size and 0 <= y < size and abs(x - start[0]) + abs(y - start[1]) > 2:
                grid[y][x] = kind
            dx, dy = rng.choice(N4)
            x, y = min(max(x + dx, 0), size - 1), min(max(y + dy, 0), size - 1)

    for _ in range(barrier_blobs):
        ang, r = rng.uniform(0, 2 * math.pi), rng.uniform(4, 14)
        blob(BARRIER, int(start[0] + r * math.cos(ang)), int(start[1] + r * math.sin(ang)), rng.randint(15, 40))
    for _ in range(gold_clusters):
        ang, r = rng.uniform(0, 2 * math.pi), rng.uniform(8, 16)
        blob(GOLD, int(start[0] + r * math.cos(ang)), int(start[1] + r * math.sin(ang)), rng.randint(4, 8))
    grid[start[1]][start[0]] = FREE
    return grid, start


def _nbrs(grid, cell):
    h, w = len(grid), len(grid[0])
    x, y = cell
    for dx, dy in N4:
        nx, ny = x + dx, y + dy
        if 0 <= nx < w and 0 <= ny < h:
            yield (nx, ny)


def influence(grid, cell, ref):
    """Thesis weights: ring 1 barrier +2, gold -4; ring 2 barrier +1, gold -2;
    normalised as raw/50 * dist/20 (thesis p. 54)."""
    h, w = len(grid), len(grid[0])
    x, y = cell
    raw = 0
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            nx, ny = x + dx, y + dy
            if (dx, dy) == (0, 0) or not (0 <= nx < w and 0 <= ny < h):
                continue
            ring = max(abs(dx), abs(dy))
            t = grid[ny][nx]
            if t == BARRIER:
                raw += 2 if ring == 1 else 1
            elif t == GOLD:
                raw += -4 if ring == 1 else -2
    return raw / 50.0 * math.dist(cell, ref) / 20.0


def wall_of(grid, interior):
    return {n for c in interior for n in _nbrs(grid, c) if n not in interior and grid[n[1]][n[0]] == FREE}


def is_closed(grid, interior, wall):
    """True when no 4-path leads from the interior to the map edge avoiding wall, barrier and gold."""
    h, w = len(grid), len(grid[0])
    seen, q = set(interior), deque(interior)
    while q:
        c = q.popleft()
        if c[0] in (0, w - 1) or c[1] in (0, h - 1):
            return False
        for n in _nbrs(grid, c):
            if n not in seen and n not in wall and grid[n[1]][n[0]] != BARRIER and grid[n[1]][n[0]] != GOLD:
                seen.add(n)
                q.append(n)
    return True


def grow(grid, start, budget=100, use_influence=False):
    """Greedy growing: move the wall node with lowest f = c*u + d into the interior
    until the wall reaches the segment budget."""
    c = math.hypot(len(grid), len(grid[0]))
    interior = {start}
    wall = wall_of(grid, interior)
    while len(wall) < budget and wall:
        def f(n):
            u = sum(1 for m in _nbrs(grid, n) if m not in interior and m not in wall and grid[m[1]][m[0]] == FREE) - 1
            i = influence(grid, n, start) if use_influence else 0.0
            return (c * (u + i) + math.dist(n, start), n)
        cand = [n for n in wall if 0 < n[0] < len(grid[0]) - 1 and 0 < n[1] < len(grid) - 1]
        if not cand:
            break
        best = min(cand, key=f)
        wall.discard(best)
        interior.add(best)
        for m in _nbrs(grid, best):
            if m not in interior and grid[m[1]][m[0]] == FREE:
                wall.add(m)
    return interior, wall


def _component(grid, start, interior):
    seen, q = {start}, deque([start])
    while q:
        cell = q.popleft()
        for n in _nbrs(grid, cell):
            if n in interior and n not in seen:
                seen.add(n)
                q.append(n)
    return seen


def shrink(grid, start, budget=100, use_influence=False, dynamic_ref=False, half=15, scale=1.0, stats=None):
    """Shrinking: start from a large box, remove the wall node with highest
    f = c*(-u + i) + d until the wall is within the segment budget."""
    h, w = len(grid), len(grid[0])
    c = math.hypot(h, w)
    x0, x1 = max(1, start[0] - half), min(w - 2, start[0] + half)
    y0, y1 = max(1, start[1] - half), min(h - 2, start[1] + half)
    box = {(x, y) for x in range(x0 + 1, x1) for y in range(y0 + 1, y1) if grid[y][x] == FREE}
    interior = _component(grid, start, box)
    wall = wall_of(grid, interior)
    ref = start
    while len(wall) > budget:
        if dynamic_ref:
            xs, ys = [p[0] for p in wall], [p[1] for p in wall]
            ref = ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)

        def f(n):
            u = sum(1 for m in _nbrs(grid, n) if m in interior and m != start) - 1
            i = scale * influence(grid, n, ref) if use_influence else 0.0
            return (c * (-u + i) + math.dist(n, ref), n)
        cand = [n for n in wall if start not in _nbrs(grid, n)]
        if not cand:
            break
        best = max(cand, key=f)
        if stats is not None:
            stats["steps"] = stats.get("steps", 0) + 1
            plain = max(cand, key=lambda n: (c * -(sum(1 for m in _nbrs(grid, n) if m in interior and m != start) - 1) + math.dist(n, ref), n))
            stats["flips"] = stats.get("flips", 0) + (plain != best)
        wall.discard(best)
        for m in _nbrs(grid, best):
            if m in interior and m != start:
                interior.discard(m)
                wall.add(m)
        interior = _component(grid, start, interior)
        wall = wall_of(grid, interior)
    return interior, wall


def metrics(grid, start, interior, wall, gold_radius=18):
    nearby = [(x, y) for y, row in enumerate(grid) for x, t in enumerate(row)
              if t == GOLD and math.dist((x, y), start) <= gold_radius]
    reach = {n for c in interior for n in _nbrs(grid, c)}
    enclosed = sum(1 for g in nearby if g in reach)
    return {
        "wall_segments": len(wall),
        "interior_area": len(interior),
        "area_per_segment": len(interior) / len(wall) if wall else 0.0,
        "nearby_gold": len(nearby),
        "gold_enclosed": enclosed,
        "gold_fraction": enclosed / len(nearby) if nearby else None,
        "closed": is_closed(grid, interior, wall),
    }


VARIANTS = {
    "G": lambda g, s, b: grow(g, s, b),
    "GI": lambda g, s, b: grow(g, s, b, use_influence=True),
    "S": lambda g, s, b: shrink(g, s, b),
    "SD": lambda g, s, b: shrink(g, s, b, dynamic_ref=True),
    "SI": lambda g, s, b: shrink(g, s, b, use_influence=True),
    "SID": lambda g, s, b: shrink(g, s, b, use_influence=True, dynamic_ref=True),
    "SID5": lambda g, s, b: shrink(g, s, b, use_influence=True, dynamic_ref=True, scale=5.0),
}


def run_map(seed, budget=60):
    grid, start = make_map(seed)
    out = {"seed": seed}
    for name, fn in VARIANTS.items():
        interior, wall = fn(grid, start, budget)
        out[name] = metrics(grid, start, interior, wall)
    for name, scale in (("SID", 1.0), ("SID5", 5.0)):
        stats = {}
        shrink(grid, start, budget, use_influence=True, dynamic_ref=True, scale=scale, stats=stats)
        out[name]["influence_flips"] = stats.get("flips", 0)
        out[name]["steps"] = stats.get("steps", 0)
    return out
