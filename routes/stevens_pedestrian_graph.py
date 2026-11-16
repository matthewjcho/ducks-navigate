"""
File: stevens_pedestrian_graph.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/14/2026
Description: Generates a pedestrian network graph of Stevens campus using OSM data and OSMnx.
Reads a manually drawn campus boundary from a GeoJSON file, retrieves walkable paths within drawn boundary,
and saves to stevens_pedestrian_graph.graphml. Serves the framework for future routing improvements (connecting
building entrances and calculating shortest paths along the pedestrian network).
"""


import json
import osmnx as ox
from pathlib import Path
from shapely.geometry import shape


OUTPUT_PATH = "data/stevens_pedestrian_graph.graphml"


def generate_stevens_graph():
    """
    Generates a pedestrian network within approximate Stevens campus boundary.

    :return: Path to GraphML file
    """

    # Reuse the graph if it has already been generated
    if Path(OUTPUT_PATH).exists():
        print("Pedestrian graph already exists.")
        return OUTPUT_PATH

    # Load the campus boundary from GeoJSON
    with open("data/stevens_boundary_polygon.geojson", "r") as file:
        geojson = json.load(file)

    boundary = shape(geojson["features"][0]["geometry"])

    # Retrieve walking paths within the campus boundary
    graph = ox.graph.graph_from_polygon(boundary, network_type="walk", retain_all=True, truncate_by_edge=True)

    # Save the generated pedestrian network
    ox.io.save_graphml(graph, OUTPUT_PATH)



if __name__ == "__main__":
    generate_stevens_graph()
