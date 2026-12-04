"""
File: pedestrian_network.py
Description:
Loads OpenStreetMap pedestrian edge data and converts it
into a graph that can be combined with the existing campus graph.
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
"""

import pandas as pd
from geopy.distance import geodesic



#takes osm node id and adds OSM_PED_ to the front
def osm_node_id(raw_id):
    """
    Prefix an OSM node ID so it cannot conflict with building
    or manually created waypoint IDs.
    """
    return f"OSM_PED_{raw_id}"




# reads the osm csv file and creates 2 dictionaries: graph, location
# graph stores routing connections for dijkstra,
# while locations stores coords for map display.
def load_pedestrian_graph(file_path="data/network/osm_pedestrian_edges.csv"):
    """
    Load the generated OSM pedestrian edge CSV.
    Returns:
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
    """
    # loads the osm_pedestrian edges.csv into a pandas dataframe
    edges = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    graph = {}
    locations = {}
#loops through every edge in the csv, each CSV row represents one pedestrian edge connecting two OSM nodes.
    for _, row in edges.iterrows():
        start_id = osm_node_id(row["start_osm_node_id"])
        end_id = osm_node_id(row["end_osm_node_id"])
        #converting distance to a number
        distance = float(row["distance_ft"])
        #converts the csv "steps" section into a boolean used by
        # the route finder when the user chooses avoid stairs.
        has_stairs = (row["steps"].strip().lower() == "yes")

        #create graph nodes if needed
        if start_id not in graph:
            graph[start_id] = []

        if end_id not in graph:
            graph[end_id] = []

        #  pedestrian paths can be walked both ways
        graph[start_id].append(
            (end_id, distance, has_stairs)
        )
        graph[end_id].append(
            (start_id, distance, has_stairs)
        )
        # saving coordinates so folium can draw the routes later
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




#finds the closest OSM pedestrian node to some coordinates.
def nearest_pedestrian_node(latitude, longitude, pedestrian_locations):
    """
    Finds the closest OSM pedestrian node to a set of coordinates.
    Returns:
        nearest node ID
        distance to that node in feet
    """

    nearest_id = None
    nearest_distance = float("inf") #inf so there must be another closest
    #compares every OSM node and remember the closest one found so far.
    for node_id, info in pedestrian_locations.items():
        distance = geodesic((latitude, longitude), (info["lat"], info["lon"])).feet
        if distance < nearest_distance:
            nearest_distance = distance
            nearest_id = node_id
    return nearest_id, round(nearest_distance, 2)




#the same nearest-node search, but limited to a provided subset
# of graph nodes instead of the entire pedestrian network.
def nearest_node_from_set(latitude, longitude, pedestrian_locations, allowed_nodes):
    """
    Finds the closest pedestrian node that is contained
    in a specified set of allowed graph nodes.
    """
    nearest_id = None
    nearest_distance = float("inf")
#not buildings, other nodes.
    for node_id in allowed_nodes:
        if node_id not in pedestrian_locations:
            continue
        info = pedestrian_locations[node_id]
        distance = geodesic((latitude, longitude), (info["lat"], info["lon"])).feet
        if distance < nearest_distance:
            nearest_distance = distance
            nearest_id = node_id
    return nearest_id, round(nearest_distance, 2)



#runs a seperate check when this file is executed directly,
# without affecting normal imports from campus_map.py.
if __name__ == "__main__":

    graph, locations = load_pedestrian_graph()
    print("Pedestrian nodes:", len(graph))
    edge_count = sum(len(neighbors) for neighbors in graph.values()) // 2
    print("Pedestrian edges:", edge_count)
    print("Locations:", len(locations))