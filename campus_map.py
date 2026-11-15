
"""
File: campus_map.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
Description: Reads campus routes from a CSV file and creates a graph
that connects buildings and waypoints using their distances.
This graph will be used to find the shortest path between locations.
"""

import pandas as pd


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


# Test the graph
if __name__ == "__main__":
    graph = load_graph()

    print("Campus Graph")
    print("------------")

    for node in graph:
        print(node, ":", graph[node])
