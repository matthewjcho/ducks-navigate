"""
File: test_djkstra.py
Description: Unit tests for Dijkstra's shortest-path algorithm, including
weighted routes, unreachable locations, stair filtering, and forbidden intermediate
buildings.
"""

from routing.djkstra import shortest_path


def create_test_graph():
    """Creates a small graph with weighted edges"""
    
    return {
        "A": [("B", 1.0, False), ("C", 5.0, False)],
        "B": [("A", 1.0, False), ("C", 2.0, False)],
        "C": [("A", 5.0, False), ("B", 2.0, False)],
        "D": []
    }


def create_stair_graph():
    """Creates a graph with a shorter stair route and a longer alternative (stair-free)"""
    
    return {
        "A": [("B", 2.0, True), ("C", 5.0, False)],
        "B": [("A", 2.0, True), ("D", 2.0, False)],
        "C": [("A", 5.0, False), ("D", 5.0, False)],
        "D": [("B", 2.0, False), ("C", 5.0, False)]
    }


def test_shortest_path():
    """Route with the lowest cumulative weight is selected"""

    path, distance = shortest_path(create_test_graph(), "A", "C")
    assert path == ["A", "B", "C"]
    assert distance == 3.0


def test_reverse_path():
    """Bidirectional routes can be traversed in reverse"""

    path, distance = shortest_path(create_test_graph(), "C", "A")
    assert path == ["C", "B", "A"]
    assert distance == 3.0


def test_same_location():
    """Same start and destination nodes return zero distance"""

    assert shortest_path(create_test_graph(), "A", "A") == (["A"], 0)


def test_unreachable_node():
    """Disconnected destinations return empty path and zero distance"""

    assert shortest_path(create_test_graph(), "A", "D") == ([], 0)


def test_empty_graph():
    """Routing on an empty graph returns no valid path"""

    assert shortest_path({}, "A", "B") == ([], 0)


def test_avoid_stairs():
    """Avoiding stairs selects the longer, stair-free alt"""

    graph = create_stair_graph()

    # When stairs are allowed, the shorter route is selected
    path, distance = shortest_path(graph, "A", "D")
    assert path == ["A", "B", "D"]
    assert distance == 4.0

    # Longer alternative when avoid_stairs is True
    path, distance = shortest_path(graph, "A", "D", avoid_stairs=True)
    assert path == ["A", "C", "D"]
    assert distance == 10.0


def test_no_route_without_stairs():
    """No route is returned if stairs cannot be avoided"""

    graph = {
        "A": [("B", 2.0, True)],
        "B": [("A", 2.0, True)]
    }
    assert shortest_path(graph, "A", "B", avoid_stairs=True) == ([], 0)


def test_forbidden_intermediate():
    """Forbidden nodes are excluded from routing"""

    # Prevent unrelated buildings (B) from acting as a shortcut between A and C
    path, distance = shortest_path(create_test_graph(), "A", "C", forbidden_intermediate={"B"})
    assert path == ["A", "C"]
    assert distance == 5.0


def test_forbidden_destination_is_allowed():
    """Forbidden node remains accessable if it is the destination"""

    path, distance = shortest_path(create_test_graph(), "A", "C", forbidden_intermediate={"C"})
    assert path == ["A", "B", "C"]
    assert distance == 3.0


def test_no_route_with_combined_restrictions():
    """No route is returned when restrictions forbid all paths"""

    # Avoiding stairs blocks B; forbidding C blocks the alternative
    assert shortest_path(create_stair_graph(), "A", "D", avoid_stairs=True, forbidden_intermediate={"C"}) == ([], 0)


def test_distance_rounding():
    """Returned distance is rounded to two decimal places"""

    graph = {
        "A": [("B", 1.234, False)],
        "B": [("A", 1.234, False), ("C", 2.345, False)],
        "C": [("B", 2.345, False)]
    }
    path, distance = shortest_path(graph, "A", "C")
    assert path == ["A", "B", "C"]
    assert distance == 3.58


def test_equal_cost():
    """Any shortest path, regardless of number of paths, is acceptable if routes have equal costs"""

    # Either route is acceptable
    graph = {
        "A": [("B", 5.0, False), ("C", 3.0, False)],
        "B": [("A", 5.0, False), ("D", 3.0, False)],
        "C": [("A", 3.0, False), ("D", 5.0, False)],
        "D": [("B", 3.0, False), ("C", 5.0, False)]
    }

    path, distance = shortest_path(graph, "A", "D")
    assert path in [["A", "B", "D"], ["A", "C", "D"]]
    assert distance == 8.00