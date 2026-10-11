"""
Tests for A* pathfinding.
"""
import pytest
from ai.astar import astar, manhattan_heuristic, is_path_valid, path_cost


# ─────────────────────────────────────────────────────────────────────────────
# Heuristic
# ─────────────────────────────────────────────────────────────────────────────

def test_manhattan_same_point():
    assert manhattan_heuristic(3, 3, 3, 3) == 0.0

def test_manhattan_horizontal():
    assert manhattan_heuristic(0, 0, 5, 0) == 5.0

def test_manhattan_diagonal():
    assert manhattan_heuristic(0, 0, 3, 4) == 7.0


# ─────────────────────────────────────────────────────────────────────────────
# Simple open-grid paths
# ─────────────────────────────────────────────────────────────────────────────

def test_path_exists_open_grid():
    path = astar((0, 0), (4, 4), 10, 10, lambda x, y: True)
    assert path is not None
    assert len(path) == 8   # Manhattan: 4+4 steps

def test_path_ends_at_goal():
    path = astar((0, 0), (3, 2), 10, 10, lambda x, y: True)
    assert path is not None
    assert path[-1] == (3, 2)

def test_trivial_path_same_start_goal():
    path = astar((5, 5), (5, 5), 10, 10, lambda x, y: True)
    assert path == []

def test_path_cost_matches_manhattan():
    path = astar((0, 0), (5, 0), 10, 10, lambda x, y: True)
    assert path is not None
    assert path_cost(path) == 5


# ─────────────────────────────────────────────────────────────────────────────
# Obstacle avoidance
# ─────────────────────────────────────────────────────────────────────────────

def test_path_avoids_wall():
    # Vertical wall at x=2, y=0..9 except y=5
    def walkable(x, y):
        if x == 2 and y != 5:
            return False
        return True

    path = astar((0, 0), (4, 0), 10, 10, walkable)
    assert path is not None
    # Must not pass through x=2, y != 5
    for (x, y) in path:
        if x == 2:
            assert y == 5

def test_unreachable_returns_none():
    # Completely blocked column
    def walkable(x, y):
        return x != 2   # wall at column 2
    path = astar((0, 0), (5, 0), 6, 6, walkable)
    assert path is None

def test_boundary_out_of_bounds():
    path = astar((0, 0), (20, 20), 10, 10, lambda x, y: True)
    assert path is None   # goal out of bounds


# ─────────────────────────────────────────────────────────────────────────────
# Path validity
# ─────────────────────────────────────────────────────────────────────────────

def test_path_valid():
    path = astar((0, 0), (3, 3), 10, 10, lambda x, y: True)
    assert is_path_valid(path, 10, 10, lambda x, y: True)

def test_path_no_diagonals():
    path = astar((0, 0), (5, 5), 10, 10, lambda x, y: True)
    for i in range(1, len(path)):
        px, py = path[i - 1]
        cx, cy = path[i]
        # Must be exactly 1 step in one direction
        assert abs(cx - px) + abs(cy - py) == 1

def test_path_within_bounds():
    path = astar((0, 0), (9, 9), 10, 10, lambda x, y: True)
    for (x, y) in path:
        assert 0 <= x < 10
        assert 0 <= y < 10


# ─────────────────────────────────────────────────────────────────────────────
# Edge cases
# ─────────────────────────────────────────────────────────────────────────────

def test_start_out_of_bounds():
    path = astar((-1, 0), (3, 3), 10, 10, lambda x, y: True)
    assert path is None

def test_1x1_grid_same_pos():
    path = astar((0, 0), (0, 0), 1, 1, lambda x, y: True)
    assert path == []

def test_narrow_corridor():
    # Grid is 5 wide, 1 tall
    def walkable(x, y):
        return 0 <= x < 5 and y == 0
    path = astar((0, 0), (4, 0), 5, 1, walkable)
    assert path is not None
    assert path[-1] == (4, 0)
    assert len(path) == 4
