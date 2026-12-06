"""
File: generate_entrances.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/14/2026
Description: Retrieves building entrance information from the OSM API, extracts entrance coordinates
and details, and updates entrances.csv. Associates each entrance with its building using unique IDs.
Further provides the framework for future campus routing.
"""

import pandas as pd
import requests
import xml.etree.ElementTree as ET


BUILDINGS_PATH = "./data/locations/buildings.csv"
ENTRANCES_PATH = "./data/locations/entrances.csv"
OSM_API_URL = "https://api.openstreetmap.org/api/0.6"


def extract_buildings(path=BUILDINGS_PATH):
    """
    Reads building information from building.csv and checks for duplicate building IDs.

    :param path: File path of buildings.csv
    :type path: str
    :return: pandas DataFrame containing the building records
    """
    
    buildings = pd.read_csv(path, dtype=str, keep_default_na=False)

    # Ensure each building has a unique ID
    if buildings["building_id"].duplicated().any():
        raise ValueError("There are duplicate building_id values in buildings.csv.")

    return buildings


def query_building(osmType, osmID):
    """
    Retrieves a building and its associated nodes from OpenStreetMap API.

    :param osmType: Type of OSM element representing the building
    :type osmType: str
    :param osmID: Unique OSM ID of the building
    :type osmID: str
    :return: Parsed XML data containing the building and its nodes
    """

    # After manual research, Stevens buildings are only represented as OSM ways. This simply double checks our manual review.
    if osmType != "way":
        raise ValueError("Stevens buildings all represent an osm_element_type of 'way'. Check spreadsheet.")

    # Build API URL using the building's OSM type and ID
    url = f"{OSM_API_URL}/{osmType}/{osmID}/full"

    # Request the building's data in XML format
    response = requests.get(url, headers={
        "User-Agent": "DucksNavigate/0.1 (student project; github.com/matthewjcho/ducks-navigate)",
        "Accept": "application/xml"
    }, timeout=35)

    # Raise an exception if the request was unsuccessful
    response.raise_for_status()

    try:
        # Convert the XML response into an ElementTree for processing
        return ET.fromstring(response.content)
    
    except ET.ParseError:
        raise ValueError("OpenStreetMap did not return a valid XML. Check osm_url.")


def parse_entrances(returned, buildingID, osmID):
    """
    Identifies entrance nodes of queried building and extracts their information.

    :param returned: Parsed XML response from the OpenStreetMap API
    :type returned: xml.etree.ElementTree.Element
    :param buildingID: Unique ID of the building in the CSV file
    :type buildingID: str
    :param osmID: Unique OSM ID used to locate the building within the XML
    :type osmID: str
    :return: List of dictionaries containing entrance information
    """

    # Store the building's node IDs and the entrance records found
    nodeIDs = set()
    parsedEntrances = []

    # Locate the requested building within response
    building = returned.find(f"./way[@id='{osmID}']")

    if building is None:
        raise ValueError("Building was not found in OSM response.")

    # Collect the IDs of all nodes forming the building's outline
    for nd in building.findall("nd"):
        nodeIDs.add(nd.get("ref"))

    # Review each node returned
    for node in returned.findall("node"):
        osmNodeID = node.get("id")

        # Ignore nodes that do not belong to the selected building
        if osmNodeID not in nodeIDs:
            continue

        # Store the node's OSM tags in a dictionary
        tags = {}

        for tag in node.findall("tag"):
            tags[tag.get("k")] = tag.get("v", "")

        # Only process nodes identified as building entrances
        if "entrance" not in tags:
            continue

        # Retrieve entrance coordinates
        latitude = node.get("lat")
        longitude = node.get("lon")

        if latitude == None or longitude == None:
            continue

        # Create a direct link to the entrance's OSM node for greater traceability
        osmURL = f"https://www.openstreetmap.org/node/{osmNodeID}"

        # Store the entrance information using the CSV column names
        parsedEntrances.append({
            "entrance_id": f"OSM_NODE_{osmNodeID}",
            "name": tags.get("name", ""),
            "latitude": latitude,
            "longitude": longitude,
            "entrance_type": tags.get("entrance", ""),
            "access": tags.get("access", ""),
            "wheelchair_accessible": tags.get("wheelchair", ""),
            "level": tags.get("level", ""),
            "connected_graph_node_id": "",
            "osm_element_type": "node",
            "osm_element_id": osmNodeID,
            "osm_url": osmURL,
            "source_type": "openstreetmap_api",
            "source_url": osmURL,
            "notes": f"Entrance of {buildingID}"
        })

    return parsedEntrances

def save_entrances(buildingID, parsedEntrances, path=ENTRANCES_PATH):
    """
    Updates existing records and adds new ones to entrance.csv

    :param parsedEntrances: List of dictionaries containing retrieved entrance information
    :type parsedEntrances: list
    :param path: File path of entrances.csv
    :type path: str
    :return: Tuple containing the number of entrances added and refreshed
    """

    # entrances.csv already exists and overwriting is unnecessary, so load to preserve records from previously processed buildings
    entrances = pd.read_csv(path, dtype=str, keep_default_na=False)
    
    addedCount = 0
    refreshedCount = 0

    for parsedEntrance in parsedEntrances:
        # Search for an existing entrance with the same OSM type and ID
        matchingIndices = entrances.index[(entrances["osm_element_type"] == parsedEntrance["osm_element_type"]) & (entrances["osm_element_id"] == parsedEntrance["osm_element_id"])]

        if len(matchingIndices) > 0:
            # Update the existing entrance instead of creating a duplicate
            rowIdx = matchingIndices[0]
            
            for field in ("latitude", "longitude", "entrance_type", "access", "wheelchair_accessible", "level", "osm_url", "source_type","source_url", "notes"):
                
                value = parsedEntrance.get(field, "")

                # Only replace fields when new information is available
                if value != "":
                    entrances.at[rowIdx, field] = value
            
            refreshedCount += 1
        
        else:
            # Create a new entrance using the existing CSV columns
            newEntrance = {col: parsedEntrance.get(col, "") for col in entrances.columns}

            # Associate the new entrance with the current building
            newEntrance["building_id"] = buildingID

            entrances.loc[len(entrances)] = newEntrance
            addedCount += 1

    # Save both existing and newly retrieved entrances
    entrances.to_csv(path, index=False)

    return addedCount, refreshedCount


def generate_entrances():
    """
    Retrieves and saves mapped entrances for campus buildings.

    :return: None
    """

    # Load campus buildings from buildings.csv
    buildings = extract_buildings()

    # Summary Tracker
    totalProcessed = 0
    totalAdded = 0
    totalRefreshed = 0
    failedCount = 0

    # Process each building in the spreadsheet
    for idx, building in buildings.iterrows():
        buildingID = building["building_id"]
        osmType = building["osm_element_type"].strip()
        osmID = building["osm_element_id"].strip()

        print(f"\nProcessing: {building['name']}")

        # Skip buildings without OSM information
        if osmType == "" or osmID == "":
            continue

        totalProcessed += 1

        try:
            # Retrieve the building's XML data from OpenStreetMap
            returned = query_building(osmType, osmID)

            # Identify entrances associated with the building
            parsedEntrances = parse_entrances(returned, buildingID, osmID)

            # Save new entrances and refresh existing records
            addedCount, refreshedCount = save_entrances(buildingID, parsedEntrances)
            totalAdded += addedCount
            totalRefreshed += refreshedCount

            print(f"Mapped entrances: {len(parsedEntrances)}")
            print(f"Added: {addedCount}")
            print(f"Refreshed: {refreshedCount}")

        except (OSError, ValueError, requests.RequestException) as error:
            print(f"Error processing {buildingID}: {error}")
            failedCount += 1

    # Display the results of the generation process
    print(f"\nBuildings Processed: {totalProcessed}")
    print(f"Entrances Added: {totalAdded}")
    print(f"Entrances Refreshed: {totalRefreshed}")
    print(f"Failed Processes: {failedCount}")


if __name__ == "__main__":
    generate_entrances()