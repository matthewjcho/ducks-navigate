"""
File: generate_edges.py
Description: Converts a raw Overpass Turbo JSON export of Stevens-area pedestrian ways
into data/osm_pedestrian_edges.csv. OSM ways are decomposed into individual edges between
nodes. Their distances are calculated using the Haversine formula, and all relevant
attributes are noted. Exports to osm_pedestrian_edges.csv for campus routing.

Expected input file:
    pedestrian_network.json

Expected Overpass query output:
    [out:json] ... out geom;
"""


import json
import math
import pandas as pd


INPUT_JSON = "data/raw/pedestrian_network.json"
OUTPUT_CSV = "data/network/osm_pedestrian_edges.csv"



def haversine_distance_feet(lat1, lon1, lat2, lon2):
    """
    Calclates surface distance between two coordinates using the Haversine formula and an approximate spherical Earth model.

    :param lat1: Latitude of starting node
    :type lat1: float
    :param lon1: Longitude of starting node
    :type lon1: float
    :param lat2: Latitude of ending node
    :type lat2: float
    :param lon2: Longitude of ending node
    :type lon2: float
    :return: Surface distance between two nodes in feet
    """

    earth_radius_m = 6371000.0

    # Convert coord values from degrees to radians before using trig functions
    lat1 = math.radians(float(lat1))
    lon1 = math.radians(float(lon1))
    lat2 = math.radians(float(lat2))
    lon2 = math.radians(float(lon2))

    # Calculate the difference in latitude and longitude between the 2 nodes
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    # Convert the calculated surface distance from meters to feet
    meters = earth_radius_m * c

    return meters * 3.28084


def main():
    """
     Loads pedestrian way data and converts consecutive OSM nodes into individual pedestrian edges.
    Calculates edge distances, extracts relevant OSM attributes, and exports to osm_pedestrian_edges.csv.
    """

    # Open the json file and load it into a Python dictionary
    with open(INPUT_JSON, "r", encoding="utf-8") as file:
        osm_data = json.load(file)

    # Rows will store one dictionary for every pedestrian edge
    # edge_number creates unique IDs like OSM_EDGE_00001

    rows = []
    edge_number = 1

    for element in osm_data.get("elements", []):
        if element.get("type") != "way":
            continue

        # Obtain the way's id, its ordered node IDs, the coordinates of those nodes, and OSM tags
        way_id = str(element.get("id", ""))
        node_ids = element.get("nodes", [])
        geometry = element.get("geometry", [])
        tags = element.get("tags", {})

        # Edge needs at least two nodes, and every node must have a matching coordinate entry
        if len(node_ids) < 2 or len(node_ids) != len(geometry):
            continue

        highway_type = tags.get("highway", "")
        surface = tags.get("surface", "")
        covered = tags.get("covered", "")
        foot_access = tags.get("foot", "")
        wheelchair = tags.get("wheelchair", "")
        steps = "yes" if highway_type == "steps" else "no"

        # The osm ways get broken into individual edges between consecutive nodes, for example A-B-C-D becomes A-B, B-C, C-D
        for i in range(len(node_ids) - 1):
            start_id = str(node_ids[i])
            end_id = str(node_ids[i + 1])

            start = geometry[i]
            end = geometry[i + 1]

            # Extract latitude and longitude for both ends of this edge
            start_lat = start.get("lat")
            start_lon = start.get("lon")
            end_lat = end.get("lat")
            end_lon = end.get("lon")

            if None in (start_lat, start_lon, end_lat, end_lon):
                continue

            # Distance between the two connected OSM nodes
            distance_ft = haversine_distance_feet(start_lat, start_lon, end_lat, end_lon)

            # Store edge as one CSV row: IDs, coords, distance, osm attributes, and source info
            rows.append({
                "edge_id": f"OSM_EDGE_{edge_number:05d}",
                "osm_way_id": way_id,
                "start_osm_node_id": start_id,
                "end_osm_node_id": end_id,
                "start_latitude": start_lat,
                "start_longitude": start_lon,
                "end_latitude": end_lat,
                "end_longitude": end_lon,
                "distance_ft": round(distance_ft, 2),
                "highway_type": highway_type,
                "surface": surface,
                "covered": covered,
                "steps": steps,
                "foot_access": foot_access,
                "wheelchair": wheelchair,
                "verification_status": "osm_imported_unverified",
                "source_url": f"https://www.openstreetmap.org/way/{way_id}",
                "notes": ""
            })

            edge_number += 1


    columns = [
        "edge_id",
        "osm_way_id",
        "start_osm_node_id",
        "end_osm_node_id",
        "start_latitude",
        "start_longitude",
        "end_latitude",
        "end_longitude",
        "distance_ft",
        "highway_type",
        "surface",
        "covered",
        "steps",
        "foot_access",
        "wheelchair",
        "verification_status",
        "source_url",
        "notes"
    ]

    # Convert edge dictionaries into a pandas DataFrame and export to osm_pedestrian_edges.csv
    dataframe = pd.DataFrame(rows, columns=columns)
    dataframe.to_csv(OUTPUT_CSV, index=False)

    print(f"Done! Wrote {len(dataframe)} pedestrian edges to:")
    print(OUTPUT_CSV)


if __name__ == "__main__":
    main()
