"""
File: test_djkstra.py
Description: Unit tests for Dijkstra's shortest-path algorithm, including
weighted routes, unreachable locations, stair filtering, and forbidden intermediate
buildings.
"""

from routing.djkstra import shortest_path


def create_test_graph():
    """Create a small graph with weighted edges"""
    return {
        "A": [("B", 1.0, False), ("C", 5.0, False)],
        "B": [("A", 1.0, False), ("C", 2.0, False)],
        "C": [("A", 5.0, False), ("B", 2.0, False)],
        "D": []
    }


def create_stair_graph():
    """Create a graph with a shorter stair route and a longer alternative"""
    return {
        "A": [("B", 2.0, True), ("C", 5.0, False)],
        "B": [("A", 2.0, True), ("D", 2.0, False)],
        "C": [("A", 5.0, False), ("D", 5.0, False)],
        "D": [("B", 2.0, False), ("C", 5.0, False)]
    }


def test_shortest_path():
    # Indirect route costs less than direct edge
    path, distance = shortest_path(create_test_graph(), "A", "C")
    assert path == ["A", "B", "C"]
    assert distance == 3.0


def test_reverse_path():
    # Bidirectional edges allow same routes in reverse
    path, distance = shortest_path(create_test_graph(), "C", "A")
    assert path == ["C", "B", "A"]
    assert distance == 3.0


def test_same_location():
    assert shortest_path(create_test_graph(), "A", "A") == (["A"], 0)


def test_unknown_start():
    assert shortest_path(create_test_graph(), "X", "C") == ([], 0)


def test_unknown_destination():
    assert shortest_path(create_test_graph(), "A", "X") == ([], 0)


def test_unreachable_node():
    assert shortest_path(create_test_graph(), "A", "D") == ([], 0)


def test_empty_graph():
    assert shortest_path({}, "A", "B") == ([], 0)


def test_route_with_stairs():
    # When stairs are allowed, the shorter route is selected
    path, distance = shortest_path(create_stair_graph(), "A", "D")
    assert path == ["A", "B", "D"]
    assert distance == 4.0


def test_avoid_stairs():
    # Stair edge is excluded despite having a lower weight
    path, distance = shortest_path(create_stair_graph(), "A", "D", avoid_stairs=True)
    assert path == ["A", "C", "D"]
    assert distance == 10.0


def test_no_route_without_stairs():
    graph = {
        "A": [("B", 2.0, True)],
        "B": [("A", 2.0, True)]
    }
    assert shortest_path(graph, "A", "B", avoid_stairs=True) == ([], 0)


def test_forbidden_intermediate():
    # Prevent unrelated buildings (B) from acting as a shortcut
    path, distance = shortest_path(create_test_graph(), "A", "C", forbidden_intermediate={"B"})
    assert path == ["A", "C"]
    assert distance == 5.0


def test_forbidden_destination_is_allowed():
    # A forbidden node is still permitted when it is the destination
    path, distance = shortest_path(create_test_graph(), "A", "C", forbidden_intermediate={"C"})
    assert path == ["A", "B", "C"]
    assert distance == 3.0


def test_no_route_with_combined_restrictions():
    # Avoiding stairs blocks B; forbidding C blocks the alternative
    assert shortest_path(create_stair_graph(), "A", "D", avoid_stairs=True, forbidden_intermediate={"C"}) == ([], 0)


def test_distance_rounding():
    # Accumulated path distance is rounded to two decimal places
    graph = {
        "A": [("B", 1.234, False)],
        "B": [("A", 1.234, False), ("C", 2.345, False)],
        "C": [("B", 2.345, False)]
    }
    path, distance = shortest_path(graph, "A", "C")
    assert path == ["A", "B", "C"]
    assert distance == 3.58