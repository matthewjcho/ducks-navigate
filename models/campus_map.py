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

from models.building import Building
from models.entrance import Entrance
from scripts.pedestrian_network import (
    load_pedestrian_graph,
    nearest_pedestrian_node
)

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

    return path, round(distances[end], 2)


# Step 3: CampusMap class
class CampusMap:
    """
    Loads campus routes, buildings, and intersections
    from CSV files and finds shortest routes between
    campus locations. Building and Entrance objects hold the location data
    while manual and OSM pedestrian edges support Dijkstra routing.
    """

    def __init__(self, routes_file="data/network/routes.csv", buildings_file="data/locations/buildings.csv", intersections_file="data/locations/intersections.csv", entrances_file="data/locations/entrances.csv", pedestrian_file="data/network/osm_pedestrian_edges.csv"):
        """Load location objects, manual routes, and the OSM pedestrian network.

        :param routes_file: CSV path containing manual route connections
        :param buildings_file: CSV path containing building details and coordinates
        :param intersections_file: CSV path containing named campus waypoints
        :param entrances_file: CSV path containing entrances associated with buildings
        :param pedestrian_file: CSV path containing OSM pedestrian edges
        """

        # Load the existing manual campus graph.
        self.graph = load_graph(routes_file)

        # Merge OSM pedestrian edges into the existing graph.
        pedestrian_graph, pedestrian_locations = load_pedestrian_graph(pedestrian_file)
        for node_id, neighbors in pedestrian_graph.items():
            self.graph.setdefault(node_id, []).extend(neighbors)

        # Keep the domain objects and the GUI location dictionary separate.
        self.locations = {}
        self.buildings = {}
        self.entrances = {}
        self.locations.update(pedestrian_locations)

        # Create Building objects, including buildings without reference coordinates.
        buildings = pd.read_csv(buildings_file, dtype=str, keep_default_na=False)
        
        for _, row in buildings.iterrows():
            building = Building(buildingID=row["building_id"], name=row["name"], category=row["category"], latitude=row["reference_latitude"], longitude=row["reference_longitude"])
            self.buildings[building.buildingID] = building

            if building.coordinates is not None:
                self.locations[building.buildingID] = {
                    "name": building.name,
                    "lat": building.latitude,
                    "lon": building.longitude,
                    "kind": "building"
                }

        # Create Entrance objects and connect them to their buildings and the graph.
        entrances = pd.read_csv(entrances_file, dtype=str, keep_default_na=False)
        MAX_CONNECTION_DISTANCE_FT = 100

        for _, row in entrances.iterrows():
            building_id = row["building_id"]
            building = self.buildings.get(building_id)

            if building is None or row["latitude"] == "" or row["longitude"] == "":
                continue

            entrance = Entrance(entranceID=row["entrance_id"], latitude=row["latitude"], longitude=row["longitude"], entranceType=row["entrance_type"], access=row["access"], wheelchair=row["wheelchair_accessible"])
            entrance_id = entrance.entranceID
            building.add_entrance(entrance)
            self.entrances[entrance_id] = entrance

            # Expose entrance coordinates in the format consumed by app.py.
            self.locations[entrance_id] = {
                "name": f"{building.name} entrance",
                "lat": entrance.latitude,
                "lon": entrance.longitude,
                "kind": "entrance"
            }

            # Preserve the PR's requirement for a mappable building endpoint.
            if building_id not in self.locations:
                continue

            nearest_osm_id, connection_distance = nearest_pedestrian_node(
                entrance.latitude, entrance.longitude, pedestrian_locations
            )

            # Preserve the PR's 100-foot entrance connection threshold.
            if (nearest_osm_id is not None and connection_distance <= MAX_CONNECTION_DISTANCE_FT):
                self.graph.setdefault(entrance_id, [])
                self.graph.setdefault(building_id, [])

                # Add bidirectional entrance-to-pedestrian connections.
                self.graph[entrance_id].append((nearest_osm_id, connection_distance, False))
                self.graph[nearest_osm_id].append((entrance_id, connection_distance, False))

                # Logical building-to-entrance edges select routing endpoints.
                self.graph[building_id].append((entrance_id, 0.0, False))
                self.graph[entrance_id].append((building_id, 0.0, False))

        # Load named manual campus intersections and waypoints.
        intersections = pd.read_csv(intersections_file, dtype=str, keep_default_na=False)
        for _, row in intersections.iterrows():
            if row["latitude"] == "" or row["longitude"] == "":
                continue

            self.locations[row["intersection_id"]] = {
                "name": row["name"],
                "lat": float(row["latitude"]),
                "lon": float(row["longitude"]),
                "kind": "waypoint"
            }

        # ---------------------------------------------------------
        # 7. Fallback routing connections
        # ---------------------------------------------------------
        # Some buildings do not have usable OSM entrances.
        # These connect those buildings to nearby known pedestrian nodes.

        fallback_connections = {
            "GRIFFITH_BUILDING": (
                "OSM_PED_293830881",
                108.44
            ),

            "RUESTERHOLZ_ADMISSIONS_CENTER": (
                "OSM_PED_6969662562",
                119.38
            ),

            "STUDENT_WELLNESS_CENTER": (
                "OSM_PED_6969662638",
                21.06
            ),

            "LORE_EL_CENTER": (
                "OSM_PED_6751703887",
                101.13
            ),

            "TENNIS_OFFICE": (
                "OSM_PED_6764270033",
                113.50
            )
        }

        for building_id, connection in fallback_connections.items():

            pedestrian_node, distance = connection

            # Only create the connection if both locations exist
            if (building_id in self.locations and pedestrian_node in self.graph):

                # Create building graph node if necessary
                if building_id not in self.graph:
                    self.graph[building_id] = []

                # Building -> pedestrian network
                self.graph[building_id].append(
                    (
                        pedestrian_node,
                        distance,
                        False
                    )
                )

                # Pedestrian network -> building
                self.graph[pedestrian_node].append(
                    (
                        building_id,
                        distance,
                        False
                    )
                )

        # ---------------------------------------------------------
        # 8. Hoxie House disconnected-network bridge
        # ---------------------------------------------------------
        # Hoxie already has a real OSM entrance,
        # but its local OSM path is disconnected from the
        # main campus pedestrian network.

        hoxie_entrance = "OSM_NODE_5726893877"
        hoxie_main_node = "OSM_PED_6969662551"
        hoxie_bridge_distance = 107.58

        if (
                hoxie_entrance in self.graph
                and hoxie_main_node in self.graph
        ):
            # Hoxie entrance -> main pedestrian network
            self.graph[hoxie_entrance].append(
                (
                    hoxie_main_node,
                    hoxie_bridge_distance,
                    False
                )
            )

            # Main pedestrian network -> Hoxie entrance
            self.graph[hoxie_main_node].append(
                (
                    hoxie_entrance,
                    hoxie_bridge_distance,
                    False
                )
            )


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
        """Return selectable buildings and named waypoints, not internal nodes."""
        destinations = {}
        for node_id, info in self.locations.items():
            if info["kind"] in ("building", "waypoint"):
                destinations[node_id] = info["name"]
        return destinations


    def nearest_location(self, lat, lon, only_routable=False, selectable_only=False):
        """Return the nearest location ID and distance in feet.

        :param only_routable: Skip locations not in the graph
        :param selectable_only: Restrict results to GUI dropdown options
        """

        nearest_id = None
        shortest_distance = float("inf")
        selectable = self.get_destinations() if selectable_only else None

        for node_id, info in self.locations.items():
            if only_routable and not self.graph.get(node_id):
                continue
            if selectable is not None and node_id not in selectable:
                continue

            distance = geodesic((lat, lon), (info["lat"], info["lon"])).feet
            if distance < shortest_distance:
                shortest_distance = distance
                nearest_id = node_id

        if nearest_id is None:
            return None, 0
        return nearest_id, round(shortest_distance, 2)


    def find_route(self, start, end, avoid_stairs=False):
        """Find the shortest route without using unrelated buildings as shortcuts."""
        forbidden_buildings = set(self.buildings) - {start, end}
        return shortest_path(
            self.graph, start, end, avoid_stairs, forbidden_intermediate=forbidden_buildings
        )