
"""
File: test_campus_map.py
Author: Sandhya Gottimukkala
Date: 11/15/2026
Description: Unit tests for campus graph loading,
Dijkstra's shortest path, and CampusMap routing.
"""

from campus_map import load_graph, shortest_path, CampusMap


# Create a small graph for testing
def create_test_graph():
    graph = {
        "A": [("B", 1), ("C", 10)],
        "B": [("A", 1), ("C", 2)],
        "C": [("A", 10), ("B", 2)],
        "D": []
    }

    return graph


# Test 1: Find the shortest path
def test_shortest_path():
    graph = create_test_graph()

    path, distance = shortest_path(graph, "A", "C")

    assert path == ["A", "B", "C"]
    assert distance == 3


# Test 2: Same starting point and destination
def test_same_location():
    graph = create_test_graph()

    path, distance = shortest_path(graph, "A", "A")

    assert path == ["A"]
    assert distance == 0


# Test 3: Starting node does not exist
def test_unknown_node():
    graph = create_test_graph()

    path, distance = shortest_path(graph, "X", "C")

    assert path == []
    assert distance == 0


# Test 4: Destination cannot be reached
def test_unreachable_node():
    graph = create_test_graph()

    path, distance = shortest_path(graph, "A", "D")

    assert path == []
    assert distance == 0


# Test 5: Find a route in reverse
def test_reverse_path():
    graph = create_test_graph()

    path, distance = shortest_path(graph, "C", "A")

    assert path == ["C", "B", "A"]
    assert distance == 3


# Test 6: Check graph connections in both directions
def test_load_graph(tmp_path):

    # Create a temporary CSV file
    csv_file = tmp_path / "test_routes.csv"

    csv_file.write_text(
        "start_node_id,end_node_id,distance_ft\n"
        "A,B,5\n"
    )

    # Load the graph from the temporary file
    graph = load_graph(csv_file)

    assert ("B", 5.0) in graph["A"]
    assert ("A", 5.0) in graph["B"]


# Test 7: Check real campus route
def test_campus_map_route():
    campus = CampusMap()

    path, distance = campus.find_route(
        "BABBIO", "WP_PEIRCE_MORTON"
    )

    assert path == [
        "BABBIO",
        "WP_RIVER_6TH",
        "WP_PEIRCE_MORTON"
    ]

    assert distance == 202.85
