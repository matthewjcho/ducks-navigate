
"""
File: campus_map.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
Description: Reads campus routes, buildings, and intersections
from CSV files. Creates a campus graph and finds the
shortest path between locations using Dijkstra's algorithm.
"""

import heapq
import pandas as pd


# Step 1: Load the campus graph
def load_graph(file_path="data/routes.csv"):
    """
    Reads route information from a CSV file.

    file_path: Location of the routes CSV file.

    Returns: A dictionary containing each node and its
    connected neighbors with distances in feet.
    """

    # Read routes from CSV
    routes = pd.read_csv(file_path)

    # Empty dictionary for campus connections
    graph = {}

    for _, row in routes.iterrows():
        start = row["start_node_id"]
        end = row["end_node_id"]
        distance = float(row["distance_ft"])

        # Create nodes if they don't exist
        if start not in graph:
            graph[start] = []

        if end not in graph:
            graph[end] = []

        # Add connections in both directions
        graph[start].append((end, distance))
        graph[end].append((start, distance))

    return graph


# Step 2: Find the shortest path using Dijkstra's algorithm
def shortest_path(graph, start, end):
    """
    Finds the shortest path between two campus locations.

    graph: Dictionary containing campus routes.
    start: Starting location ID.
    end: Destination location ID.

    Returns: A list of nodes in the shortest path
    and the total distance in feet.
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
        for neighbor, edge_distance in graph[current_node]:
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

    return path, round(distances[end], 2)


# Step 3: CampusMap class
class CampusMap:
    """
    Loads campus routes, buildings, and intersections
    from CSV files and finds shortest routes between
    campus locations.
    """

    def __init__(self, routes_file="data/routes.csv",
                 buildings_file="data/buildings.csv",
                 intersections_file="data/intersections.csv"):

        # Load campus graph
        self.graph = load_graph(routes_file)

        # Dictionary to store campus locations
        self.locations = {}

        # Read buildings CSV
        buildings = pd.read_csv(buildings_file)

        for _, row in buildings.iterrows():

            # Skip buildings without coordinates
            if pd.isna(row["reference_latitude"]) or pd.isna(row["reference_longitude"]):
                continue

            self.locations[row["building_id"]] = {
                "name": row["name"],
                "lat": float(row["reference_latitude"]),
                "lon": float(row["reference_longitude"]),
                "kind": "building"
            }

        # Read intersections CSV
        intersections = pd.read_csv(intersections_file)

        for _, row in intersections.iterrows():

            # Skip intersections without coordinates
            if pd.isna(row["latitude"]) or pd.isna(row["longitude"]):
                continue

            self.locations[row["intersection_id"]] = {
                "name": row["name"],
                "lat": float(row["latitude"]),
                "lon": float(row["longitude"]),
                "kind": "waypoint"
            }

    def get_locations(self):
        """
        Returns all campus locations and their coordinates.
        """
        return self.locations

    def get_destinations(self):
        """
        Returns a dictionary of location IDs and names.
        """
        destinations = {}

        for node_id, info in self.locations.items():
            destinations[node_id] = info["name"]

        return destinations

    def find_route(self, start, end):
        """
        Finds the shortest route between two campus locations.
        """
        return shortest_path(self.graph, start, end)


# Step 4: Test the campus map
if __name__ == "__main__":
    graph = load_graph()

    # Test 1: Babbio to Peirce + Morton
    path, distance = shortest_path(
        graph, "BABBIO", "WP_PEIRCE_MORTON"
    )

    print("Test 1: Babbio to Peirce + Morton")
    print("Shortest Path:", path)
    print("Total Distance:", distance, "ft")

    # Test 2: Howe to Gateway
    path, distance = shortest_path(
        graph, "HOWE", "GATEWAY"
    )

    print()
    print("Test 2: Howe to Gateway")
    print("Shortest Path:", path)
    print("Total Distance:", distance, "ft")

    # Test 3: CampusMap class
    campus = CampusMap()

    print()
    print("Test 3: CampusMap")
    print(len(campus.get_locations()), "locations")
    print(campus.get_destinations())
    print(campus.find_route("BABBIO", "WP_PEIRCE_MORTON"))
