
"""
File: test_campus_map.py
Author: Sandhya Gottimukkala
Date: 11/15/2026
Description: Unit tests for campus graph loading,
Dijkstra's shortest path, CampusMap routing,
and avoiding stairs.
"""

from campus_map import load_graph, shortest_path, CampusMap


# Create a small graph for testing
def create_test_graph():
    graph = {
        "A": [("B", 1, False), ("C", 10, False)],
        "B": [("A", 1, False), ("C", 2, False)],
        "C": [("A", 10, False), ("B", 2, False)],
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

    assert ("B", 5.0, False) in graph["A"]
    assert ("A", 5.0, False) in graph["B"]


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


# Test 8: Find shortest route when stairs are allowed
def test_route_with_stairs():
    graph = {
        "A": [("B", 1, True), ("C", 5, False)],
        "B": [("A", 1, True), ("C", 1, False)],
        "C": [("B", 1, False), ("A", 5, False)]
    }

    path, distance = shortest_path(
        graph, "A", "C", avoid_stairs=False
    )

    assert path == ["A", "B", "C"]
    assert distance == 2


# Test 9: Find another route when avoiding stairs
def test_avoid_stairs():
    graph = {
        "A": [("B", 1, True), ("C", 5, False)],
        "B": [("A", 1, True), ("C", 1, False)],
        "C": [("B", 1, False), ("A", 5, False)]
    }

    path, distance = shortest_path(
        graph, "A", "C", avoid_stairs=True
    )

    assert path == ["A", "C"]
    assert distance == 5


# Test 10: Check if CSV correctly reads stairs information
def test_load_graph_with_stairs(tmp_path):

    # Create a temporary CSV file
    csv_file = tmp_path / "test_stairs.csv"

    csv_file.write_text(
        "start_node_id,end_node_id,distance_ft,has_stairs\n"
        "A,B,5,Yes\n"
        "B,C,3,No\n"
    )

    # Load the graph
    graph = load_graph(csv_file)

    # Check path with stairs
    assert ("B", 5.0, True) in graph["A"]

    # Check path without stairs
    assert ("C", 3.0, False) in graph["B"]



# Test 11: Find nearest location at Babbio
def test_nearest_location_babbio():
    campus = CampusMap()

    babbio = campus.get_locations()["BABBIO"]

    node_id, distance = campus.nearest_location(
        babbio["lat"], babbio["lon"]
    )

    assert node_id == "BABBIO"
    assert distance == 0


# Test 12: Skip locations without routes
def test_nearest_routable_location():
    campus = CampusMap()

    palmer = campus.get_locations()["PALMER_HALL"]

    node_id, distance = campus.nearest_location(
        palmer["lat"],
        palmer["lon"],
        only_routable=True
    )

    assert node_id != "PALMER_HALL"
    assert node_id in campus.graph
    assert distance >= 0


# Test 13: Check when no locations exist
def test_nearest_location_empty():
    campus = CampusMap()

    campus.locations = {}

    node_id, distance = campus.nearest_location(
        40.7443, -74.0255
    )

    assert node_id is None
    assert distance == 0
