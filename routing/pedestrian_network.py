"""
File: pedestrian_network.py
Description:
Loads OpenStreetMap pedestrian edge data and converts it
into a graph that can be combined with the existing campus graph.
"""

import pandas as pd
from geopy.distance import geodesic



def osm_node_id(raw_id):
    """
    Prefix an OSM node ID so it cannot conflict with building or manually created waypoint IDs.

    :param raw_id: Original OpenStreetMap node ID
    :type raw_id: str
    :return: Unique pedestrian node ID with the OSM_PED_ prefix
    """
    
    return f"OSM_PED_{raw_id}"


def load_pedestrian_graph(file_path="data/network/osm_pedestrian_edges.csv"):
    """
    Load the generated OSM pedestrian edge CSV.
    
    :param file_path: File path to osm_pedestrian_edges.csv
    :type file_path: str
    :return: Tuple containing adjacency graph and location metadata

    Returns: (

        graph:
            {
                node_id: [
                    (neighbor_id, distance_ft, has_stairs),
                      ...
                ]
            }
        locations:
            {
                node_id: {
                    "name":   ,
                    "lat":   ,
                    "lon":   ,
                    "kind": "pedestrian"
                }
            }
        )
    """

    # Loads the osm_pedestrian edges.csv into a pandas dataframe
    edges = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    graph = {}
    locations = {}

    # Loops through every edge in the csv; each CSV row represents one pedestrian edge connecting two OSM nodes
    for _, row in edges.iterrows():
        start_id = osm_node_id(row["start_osm_node_id"])
        end_id = osm_node_id(row["end_osm_node_id"])

        distance = float(row["distance_ft"])

        # Converts the csv "steps" section into a boolean used by the route finder when the user chooses avoid stairs.
        has_stairs = (row["steps"].strip().lower() == "yes")

        # Create graph nodes if needed
        if start_id not in graph:
            graph[start_id] = []

        if end_id not in graph:
            graph[end_id] = []

        # Pedestrian paths can be walked both ways
        graph[start_id].append(
            (end_id, distance, has_stairs)
        )

        graph[end_id].append(
            (start_id, distance, has_stairs)
        )

        # Saves coordinates so folium can draw the routes later
        locations[start_id] = {
            "name": f"OSM pedestrian node {row['start_osm_node_id']}",
            "lat": float(row["start_latitude"]),
            "lon": float(row["start_longitude"]),
            "kind": "pedestrian"
        }

        locations[end_id] = {
            "name": f"OSM pedestrian node {row['end_osm_node_id']}",
            "lat": float(row["end_latitude"]),
            "lon": float(row["end_longitude"]),
            "kind": "pedestrian"
        }

    return graph, locations


def nearest_pedestrian_node(latitude, longitude, pedestrian_locations):
    """
    Finds the closest OSM pedestrian node to a set of coordinates.

    :param latitude: Latitude of reference location
    :type latitude: float
    :param longitude: Longitude of reference location
    :type longitude: float
    :param pedestrian_locations: Pedestrian node IDs and geographic coordinates
    :type pedestrian_locations: dict
    :return: Tuple containing the nearest node ID and its distance in feet
    """

    nearest_id = None
    nearest_distance = float("inf") # inf so there must be another closest
    
    # Compares every OSM node and remembers the closest one found so far
    for node_id, info in pedestrian_locations.items():
        distance = geodesic((latitude, longitude), (info["lat"], info["lon"])).feet
        
        if distance < nearest_distance:
            nearest_distance = distance
            nearest_id = node_id
    
    return nearest_id, round(nearest_distance, 2)


def nearest_node_from_set(latitude, longitude, pedestrian_locations, allowed_nodes):
    """
    Finds the closest pedestrian node that is contained in a specified set of allowed graph nodes.

    :param latitude: Latitude of reference location
    :type latitude: float
    :param longitude: Longitude of reference location
    :type longitude: float
    :param pedestrian_locations: Pedestrian node IDs and geographic coordinates
    :type pedestrian_locations: dict
    :param allowed_nodes: Pedestrian node IDs allowed in the search
    :type allowed_nodes: set
    :return: Tuple containing the nearest permitted pedestrian node ID and its distance in feet
    """
    
    nearest_id = None
    nearest_distance = float("inf")
    
    # Not buildings, other nodes.
    for node_id in allowed_nodes:
        if node_id not in pedestrian_locations:
            continue

        info = pedestrian_locations[node_id]
        distance = geodesic((latitude, longitude), (info["lat"], info["lon"])).feet

        if distance < nearest_distance:
            nearest_distance = distance
            nearest_id = node_id

    return nearest_id, round(nearest_distance, 2)


if __name__ == "__main__":
    """
    Runs a seperate check when this file is executed directly, without affecting normal imports from campus_map.py
    """

    # Verify graph creation
    graph, locations = load_pedestrian_graph()
    print("Pedestrian nodes:", len(graph))

    # Divid by 2 because each edge is bidirectional
    edge_count = sum(len(neighbors) for neighbors in graph.values()) // 2
    print("Pedestrian edges:", edge_count)
    print("Locations:", len(locations))