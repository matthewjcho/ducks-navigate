"""
File: campus_map.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
Description: Reads campus routes, buildings, and intersections
from CSV files. Creates a campus graph and finds the
shortest path using Dijkstra's algorithm.
Also supports avoiding paths with stairs and finding
the nearest campus location using geopy.
"""

import heapq
import pandas as pd
from geopy.distance import geodesic

from building import Building
from entrance import Entrance


# Step 1: Load the campus graph
def load_graph(file_path="data/network/routes.csv"):
    """
    Reads route information from a CSV file.

    file_path: Location of the routes CSV file.

    Each neighbor is stored as:
    (neighbor_id, distance_ft, has_stairs)

    If the CSV does not have a has_stairs column,
    the value defaults to False for compatibility.

    :param file_path: Path to CSV containing campus routes
    :type file_path: str or pathlib.Path
    :return: Mapping of location IDs to neighboring nodes, distances, and stair flags
    """

    # Read routes from CSV
    routes = pd.read_csv(file_path, dtype=str, keep_default_na=False)

    # Empty dictionary for campus connections
    graph = {}

    for _, row in routes.iterrows():
        start = row["start_node_id"]
        end = row["end_node_id"]
        distance = float(row["distance_ft"])

        # Check whether this path contains stairs
        has_stairs = False

        if "has_stairs" in routes.columns:
            if str(row["has_stairs"]).strip().lower() == "yes":
                has_stairs = True

        # Create nodes if they don't exist
        if start not in graph:
            graph[start] = []

        if end not in graph:
            graph[end] = []

        # Add connections in both directions
        graph[start].append((end, distance, has_stairs))
        graph[end].append((start, distance, has_stairs))

    return graph


# Step 2: Find the shortest path using Dijkstra's algorithm
def shortest_path(graph, start, end, avoid_stairs=False):
    """
    Finds the shortest path between two campus locations using Dijkstra's algorithm.

    :param graph: Dictionary containing campus routes
    :type graph: dict
    :param start: Starting location ID
    :type start: str
    :param end: Destination location ID
    :type end: str
    :param avoid_stairs: If True, skip edges marked as containing stairs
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

            # Skip paths with stairs if requested
            if avoid_stairs and has_stairs:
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

    return path, round(distances[end], 2)


# Step 3: CampusMap class
class CampusMap:
    """
    Loads campus routes, buildings, and intersections
    from CSV files and finds shortest routes between
    campus locations. Building and Entrance objects hold the location data
    while the CSV graph is used for the current Dijkstra routing implementation.
    """

    def __init__(self, routes_file="data/network/routes.csv", buildings_file="data/locations/buildings.csv", intersections_file="data/locations/intersections.csv", entrances_file="data/locations/entrances.csv"):
        # Load campus graph
        """
        Loads routing graph and creates building and entrance objects.

        :param routes_file: CSV path containing milestone route connections
        :type routes_file: str or pathlib.Path
        :param buildings_file: CSV path containing building details and coordinates
        :type buildings_file: str or pathlib.Path
        :param intersections_file: CSV path containing named campus waypoints
        :type intersections_file: str or pathlib.Path
        :param entrances_file: CSV path containing entrances associated with buildings
        :type entrances_file: str or pathlib.Path
        """
        
        # Load campus graph
        self.graph = load_graph(routes_file)

        # Dictionary to store campus locations
        self.locations = {}
        self.buildings = {}
        self.entrances = {}

        # Read buildings CSV
        buildings = pd.read_csv(buildings_file, dtype=str, keep_default_na=False)

        for _, row in buildings.iterrows():
            building = Building(buildingID=row["building_id"], name=row["name"], category=row["category"], latitude=row["reference_latitude"], longitude=row["reference_longitude"])

            self.buildings[building.buildingID] = building

            # Add buildings with coordinates
            if building.coordinates is not None:
                self.locations[building.buildingID] = {
                    "name": building.name,
                    "lat": building.latitude,
                    "lon": building.longitude,
                    "kind": "building"
                }

        # Read entrances CSV
        entrances = pd.read_csv(entrances_file, dtype=str, keep_default_na=False)

        for _, row in entrances.iterrows():
            buildingID = row["building_id"]

            # Skip entrances without coordinates
            if row["latitude"] == "" or row["longitude"] == "":
                continue
            
            entrance = Entrance(entranceID=row["entrance_id"], latitude=row["latitude"], longitude=row["longitude"], entranceType=row["entrance_type"], access=row["access"], wheelchair=row["wheelchair_accessible"])

            # Associate entrance with building
            self.buildings[buildingID].add_entrance(entrance)
            self.entrances[entrance.entranceID] = entrance

        # Read intersections CSV
        intersections = pd.read_csv(intersections_file, dtype=str, keep_default_na=False)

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


    def get_building_entrances(self, buildingID):
        """
        Returns the entrances associated with a building.

        :param buildingID: Unique building identifier
        :type buildingID: str
        :return: List of Entrance objects
        """

        building = self.buildings.get(buildingID)

        if building is None:
            return []

        return building.entrances


    def get_locations(self):
        """
        Get all campus locations and their coordinates.

        :return: Dictionary of location IDs to names, coordinates, and location types
        """

        return self.locations


    def get_destinations(self):
        """
        Get names of all campus locations.

        :return: Dictionary of location IDs to their display names
        """

        destinations = {}

        for node_id, info in self.locations.items():
            destinations[node_id] = info["name"]

        return destinations


    # Find nearest campus location using geopy
    def nearest_location(self, lat, lon, only_routable=False):
        """
        Finds the nearest campus location using geopy.

        :param lat: Latitude of the given point
        :type lat: float
        :param lon: Longitude of the given point.
        :type lon: float
        :param only_routable: If True, skip locations that are not in the campus graph.
        :type only_routable: bool
        :return: Nearest ode ID and distance in feet, or (None, 0) if none exists.
        """

        nearest_id = None
        shortest_distance = float("inf")

        # Check all campus locations
        for node_id, info in self.locations.items():

            # Skip locations without routes when requested
            if only_routable and node_id not in self.graph:
                continue

            # Calculate geographical distance
            distance = geodesic(
                (lat, lon),
                (info["lat"], info["lon"])
            ).feet

            # Check if this location is closer
            if distance < shortest_distance:
                shortest_distance = distance
                nearest_id = node_id

        # Return empty result if no locations exist
        if nearest_id is None:
            return None, 0

        return nearest_id, round(shortest_distance, 2)


    def find_route(self, start, end, avoid_stairs=False):
        """
        Finds the shortest route between two campus locations.

        :param start: Start location ID
        :type start: str
        :param end: Destination location ID
        :type end: str
        :param avoid_stairs: If True, skip paths marked as stairs
        :type avoid_stairs: bool
        :return: Tuple of route node IDs and the total walking distance in feet
        """
        
        return shortest_path(
            self.graph, start, end, avoid_stairs
        )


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

    # Test 4: Find nearest campus location using geopy
    babbio = campus.get_locations()["BABBIO"]

    nearest_id, distance = campus.nearest_location(
        babbio["lat"], babbio["lon"]
    )

    print()
    print("Test 4: Nearest Campus Location")
    print("Nearest Location:", nearest_id)
    print("Distance:", distance, "ft")
