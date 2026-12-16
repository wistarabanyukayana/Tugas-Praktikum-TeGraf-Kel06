"""
Knight's Tour (Open & Closed) - Hamiltonian path / cycle
Algoritma : Backtracking + Warnsdorff's Heuristic (+ Pohl tie-breaker)
"""
import random
import sys

from TKT_Utility import DEFAULT_N, sq

KNIGHT_MOVES = [(1, 2), (2, 1), (2, -1), (1, -2),
                (-1, -2), (-2, -1), (-2, 1), (-1, 2)]


def neighbors(pos, n=DEFAULT_N):
    r, c = pos
    result = []
    for dr, dc in KNIGHT_MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n:
            result.append((nr, nc))
    return result


def degree(pos, visited, n=DEFAULT_N):
    return sum(1 for t in neighbors(pos, n) if t not in visited)


def is_closed_impossible(n, closed):
    """Closed tour tidak mungkin pada papan berukuran ganjil x ganjil."""
    return closed and (n * n) % 2 == 1


def backtrack_steps(path, visited, closed, ctx, n=DEFAULT_N):
    if len(path) == n * n:
        if closed and path[0] not in neighbors(path[-1], n):
            ctx["reason"] = f"{sq(path[-1], n)} is not a knight move from start {sq(path[0], n)}"
            return False                            # harus bisa kembali ke awal
        return True

    if closed and len(path) < n * n - 1:
        if all(nb in visited for nb in ctx["start_neighbors"]):
            ctx["reason"] = f"no unvisited neighbor of start {sq(path[0], n)} left"
            return False

    if ctx["budget"] < 0:                            # terlalu lama, menyerah
        ctx["reason"] = "backtrack budget used up"
        return False

    candidates = [t for t in neighbors(path[-1], n) if t not in visited]
    if not candidates:
        ctx["reason"] = "dead end, no unvisited neighbors"
        return False
    half = (n - 1) / 2.0
    if ctx.get("attempt", 1) == 1:
        # Tie-breaker Pohl: prioritaskan tepi/sudut terlebih dahulu
        candidates.sort(key=lambda t: (degree(t, visited, n),
                                       -((t[0] - half) ** 2 + (t[1] - half) ** 2)))
    else:
        random.shuffle(candidates)                      # acak untuk memecah seri
        candidates.sort(key=lambda t: degree(t, visited, n))   # Warnsdorff

    for i, t in enumerate(candidates):
        prev = path[-1]
        alternatives_left = len(candidates) - i - 1
        deg = degree(t, visited, n)
        path.append(t)
        visited.add(t)
        yield "forward", (f"{sq(prev, n)} -> {sq(t, n)}  step {len(path)}/{n * n}  "
                          f"degree {deg}  alternatives left {alternatives_left}")
        if (yield from backtrack_steps(path, visited, closed, ctx, n)):
            return True
        if ctx["budget"] <= 0:                       # percobaan dibuang, tidak perlu mundur satu-satu
            return False
        path.pop()                                  # backtrack
        visited.remove(t)
        ctx["budget"] -= 1
        yield "back", (f"{sq(t, n)} -> {sq(prev, n)}  back to step {len(path)}/{n * n}  "
                       f"reason: {ctx['reason']}")
        if ctx["budget"] <= 0:
            ctx["reason"] = "backtrack budget used up"
            return False
    ctx["reason"] = f"all {len(candidates)} options tried, none worked"
    return False


def tour_steps(start, closed, max_attempts=2000, backtrack_budget=2000, n=DEFAULT_N):
    """
    Yield (path, event, attempt, pesan_log); event: "restart", "forward", "back", "done".
    """
    if is_closed_impossible(n, closed):
        return
    start_nbs = neighbors(start, n)
    previous_reason = ""
    for attempt in range(1, max_attempts + 1):
        path = [start]
        ctx = {"budget": backtrack_budget, "reason": "", "start_neighbors": start_nbs, "attempt": attempt}
        message = f"attempt {attempt} from {sq(start, n)}"
        if previous_reason:
            message += f"  (previous failed: {previous_reason})"
        yield path, "restart", attempt, message
        steps = backtrack_steps(path, {start}, closed, ctx, n)
        while True:
            try:
                event, message = next(steps)
            except StopIteration as stop:
                found = stop.value
                break
            yield path, event, attempt, message
        if found:
            message = f"tour complete in attempt {attempt}"
            if closed:
                message += f"  (closed: {sq(path[-1], n)} -> {sq(path[0], n)})"
            yield path, "done", attempt, message
            return
        previous_reason = ctx["reason"]


def find_tour(start, closed, n=DEFAULT_N):
    for path, event, _, _ in tour_steps(start, closed, max_attempts=500, backtrack_budget=30, n=n):
        if event == "done":
            return list(path)
    return None


if __name__ == "__main__":
    from TKT_Utility import main
    sys.exit(main())
