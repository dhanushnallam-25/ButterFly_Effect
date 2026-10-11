"""
A* Pathfinding Algorithm — manually implemented.

f(n) = g(n) + h(n)
h(n) = Manhattan distance for 4-directional movement.
"""
from __future__ import annotations
import heapq
from typing import List, Optional, Tuple, Set, Dict, Callable


class Node:
    """Represents a node in the A* search graph."""

    __slots__ = ("x", "y", "g", "h", "f", "parent")

    def __init__(self, x: int, y: int, g: float = 0.0, h: float = 0.0, parent=None):
        self.x = x
        self.y = y
        self.g = g          # cost from start
        self.h = h          # heuristic estimate to goal
        self.f = g + h      # total estimated cost
        self.parent = parent

    # ------------------------------------------------------------------ #
    # Priority queue ordering — lowest f first                            #
    # ------------------------------------------------------------------ #
    def __lt__(self, other: "Node") -> bool:
        return self.f < other.f

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __repr__(self) -> str:
        return f"Node({self.x},{self.y} g={self.g:.1f} h={self.h:.1f} f={self.f:.1f})"


# --------------------------------------------------------------------------- #
# Heuristic                                                                   #
# --------------------------------------------------------------------------- #

def manhattan_heuristic(x1: int, y1: int, x2: int, y2: int) -> float:
    """Manhattan distance — admissible for 4-directional grid movement."""
    return float(abs(x1 - x2) + abs(y1 - y2))


# --------------------------------------------------------------------------- #
# A* core                                                                     #
# --------------------------------------------------------------------------- #

def astar(
    start: Tuple[int, int],
    goal: Tuple[int, int],
    width: int,
    height: int,
    is_walkable: Callable[[int, int], bool],
    move_cost: Callable[[int, int, int, int], float] = None,
) -> Optional[List[Tuple[int, int]]]:
    """
    Find the shortest path from *start* to *goal* on a grid.

    Parameters
    ----------
    start       : (x, y) start position.
    goal        : (x, y) goal position.
    width       : grid width (number of columns).
    height      : grid height (number of rows).
    is_walkable : callable(x, y) → bool.  Returns True if the cell can be
                  entered.  The start and goal are assumed walkable by the
                  caller.
    move_cost   : optional callable(from_x, from_y, to_x, to_y) → float.
                  Defaults to uniform cost 1.0.

    Returns
    -------
    List of (x, y) tuples from start (exclusive) to goal (inclusive), or
    None if no path exists.
    """
    if move_cost is None:
        move_cost = lambda fx, fy, tx, ty: 1.0

    sx, sy = start
    gx, gy = goal

    if not (0 <= sx < width and 0 <= sy < height):
        return None
    if not (0 <= gx < width and 0 <= gy < height):
        return None

    # trivial case
    if start == goal:
        return []

    start_node = Node(sx, sy, g=0.0, h=manhattan_heuristic(sx, sy, gx, gy))

    # OPEN: min-heap of (f, node)
    open_heap: List[Tuple[float, Node]] = []
    heapq.heappush(open_heap, (start_node.f, start_node))

    # CLOSED: set of (x, y) already fully evaluated
    closed_set: Set[Tuple[int, int]] = set()

    # Best known g-score for each visited cell
    g_score: Dict[Tuple[int, int], float] = {start: 0.0}

    # 4-directional neighbours: right, left, up, down
    DIRECTIONS = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    while open_heap:
        _, current = heapq.heappop(open_heap)
        pos = (current.x, current.y)

        # ----- goal test -----
        if pos == goal:
            return _reconstruct_path(current)

        if pos in closed_set:
            continue
        closed_set.add(pos)

        # ----- expand neighbours -----
        for dx, dy in DIRECTIONS:
            nx, ny = current.x + dx, current.y + dy
            npos = (nx, ny)

            # boundary check
            if not (0 <= nx < width and 0 <= ny < height):
                continue

            # obstacle check
            if not is_walkable(nx, ny):
                continue

            if npos in closed_set:
                continue

            tentative_g = current.g + move_cost(current.x, current.y, nx, ny)

            if tentative_g < g_score.get(npos, float("inf")):
                g_score[npos] = tentative_g
                h = manhattan_heuristic(nx, ny, gx, gy)
                neighbour = Node(nx, ny, g=tentative_g, h=h, parent=current)
                heapq.heappush(open_heap, (neighbour.f, neighbour))

    # no path found
    return None


def _reconstruct_path(goal_node: Node) -> List[Tuple[int, int]]:
    """Walk parent pointers back to the start and return the path."""
    path: List[Tuple[int, int]] = []
    node = goal_node
    while node is not None:
        path.append((node.x, node.y))
        node = node.parent
    path.reverse()
    # exclude start node (index 0); include goal
    return path[1:]


# --------------------------------------------------------------------------- #
# Utility helpers                                                              #
# --------------------------------------------------------------------------- #

def path_cost(path: List[Tuple[int, int]]) -> int:
    """Return the number of steps in a path (uniform cost = 1 per step)."""
    return len(path)


def is_path_valid(
    path: List[Tuple[int, int]],
    width: int,
    height: int,
    is_walkable: Callable[[int, int], bool],
) -> bool:
    """
    Validate that every cell in *path* is within bounds and walkable, and
    that consecutive cells differ by exactly one step (no diagonals).
    """
    for i, (x, y) in enumerate(path):
        if not (0 <= x < width and 0 <= y < height):
            return False
        if not is_walkable(x, y):
            return False
        if i > 0:
            px, py = path[i - 1]
            if abs(x - px) + abs(y - py) != 1:
                return False
    return True
