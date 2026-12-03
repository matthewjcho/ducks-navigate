"""
File: djkstra.py
Description: Implements Dijkstra's shortest-path algorithm to determine
the shortest walking route between two campus locations using a weighted
adjacency-list graph. Supports avoiding edges containing stairs and
restricting intermediate nodes to prevent routing through unrelated
buildings. Returns the optimal sequence of nodes and the total walking
distance in feet, rounded to two decimal places.
"""

import heapq


def shortest_path(graph, start, end, avoid_stairs=False, forbidden_intermediate=None):
    """
    Finds the shortest path between two campus locations using Dijkstra's algorithm.

    :param graph: Dictionary containing campus routes
    :type graph: dict
    :param start: Starting location ID
    :type start: str
    :param end: Destination location ID
    :type end: str
    :param avoid_stairs: If True, skip edges marked as containing stairs
    :param forbidden_intermediate: Node IDs that cannot be intermediate stops
    :return: A list of route node IDs and the total distance in feet; ([], 0) if unreachable
    """

    # Check if start or end does not exist
    if start not in graph or end not in graph:
        return [], 0

    # Check if both locations are the same
    if start == end:
        return [start], 0

    # Set all distances to infinity
    distances = {}

    for node in graph:
        distances[node] = float("inf")

    distances[start] = 0

    previous = {}
    visited = set()

    # Start with distance 0
    queue = [(0, start)]

    while queue:
        current_distance, current_node = heapq.heappop(queue)

        # Skip already visited nodes
        if current_node in visited:
            continue

        visited.add(current_node)

        # Stop when destination is reached
        if current_node == end:
            break

        # Check connected neighbors
        for neighbor, edge_distance, has_stairs in graph[current_node]:

            # Skip stairs if requested
            if avoid_stairs and has_stairs:
                continue

            # Do not route THROUGH other buildings.
            # The start and destination buildings are still allowed.
            if (forbidden_intermediate and neighbor in forbidden_intermediate and neighbor != end):
                continue

            new_distance = current_distance + edge_distance

            # Update if a shorter distance is found
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current_node

                heapq.heappush(queue, (new_distance, neighbor))

    # Return empty path if no route exists
    if distances[end] == float("inf"):
        return [], 0

    # Build the shortest path
    path = []
    node = end

    while node in previous:
        path.append(node)
        node = previous[node]

    path.append(start)
    path.reverse()

    return path, float(f"{distances[end]:.2f}")