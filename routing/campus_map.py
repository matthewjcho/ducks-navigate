"""
File: campus_map.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
Description: Reads campus routes, buildings, and intersections
from the csv files. Then it makes a campus graph and finds the
shortest path using the Dijkstra algorithm.
It also supports avoiding paths with stairs and finding
the nearest campus location using geopy.
"""
#imports
import pandas as pd
from geopy.distance import geodesic
from models.building import Building
from models.entrance import Entrance
#importing these 2 functions
from routing.pedestrian_network import (
    load_pedestrian_graph,
    nearest_pedestrian_node
)
from routing.djkstra import shortest_path


class CampusMap:
    """
    This class adds the OSM pedestrian network, buildings, entrances, and intersections
    from the csv files and finds shortest routes between locations.
    Building and Entrance objects hold the location data, while OSM pedestrian
    edges and connections support the Dijkstra's routing.
    """

    def __init__(self, buildings_file="data/locations/buildings.csv", intersections_file="data/locations/intersections.csv", entrances_file="data/locations/entrances.csv", pedestrian_file="data/network/osm_pedestrian_edges.csv"):
        """Load location objects and the OSM pedestrian network.
        :param buildings_file: CSV path to buildings coordinates
        :param intersections_file: CSV path to campus waypoints
        :param entrances_file: CSV path to entrances associated with buildings
        :param pedestrian_file: CSV path to OSM pedestrian edges
        """

        # loading the pedestrian graph, self.graoh gets the connections while
        # pedestrian_locations gets the coords from those osm nodes.
        # Dijkstra needs connections & folium needs the coords.
        self.graph, pedestrian_locations = load_pedestrian_graph(pedestrian_file)

        # keeping the objects and the GUI location dictionary separate. for the GUI
        self.locations = {}
        self.buildings = {}
        self.entrances = {}
        self.locations.update(pedestrian_locations)

        #creates Building objects, including buildings without reference coordinates
        buildings = pd.read_csv(buildings_file, dtype=str, keep_default_na=False)

        #this loop takes one row of buildings.csv and turns it into a python object. for any row
        for _, row in buildings.iterrows():
            building = Building(buildingID=row["building_id"], name=row["name"], category=row["category"], latitude=row["reference_latitude"], longitude=row["reference_longitude"])
            self.buildings[building.buildingID] = building
        #only add it to the map if we know the coords.
            if building.coordinates is not None:
                self.locations[building.buildingID] = {
                    "name": building.name,
                    "lat": building.latitude,
                    "lon": building.longitude,
                    "kind": "building"
                }


        #creates Entrance objects and connect them to their buildings and the graph
        entrances = pd.read_csv(entrances_file, dtype=str, keep_default_na=False)
        MAX_CONNECTION_DISTANCE_FT = 100
        #for any row, we are finding which building the entrace is at
        for _, row in entrances.iterrows():
            building_id = row["building_id"]
            building = self.buildings.get(building_id)
        #the building has to be a building with coords
            if building is None or row["latitude"] == "" or row["longitude"] == "":
                continue
        #creates entrance and associates it with its building.
            entrance = Entrance(entranceID=row["entrance_id"], latitude=row["latitude"], longitude=row["longitude"], entranceType=row["entrance_type"], access=row["access"], wheelchair=row["wheelchair_accessible"])
            entrance_id = entrance.entranceID
            building.add_entrance(entrance)
            self.entrances[entrance_id] = entrance

            # entrance coordinates must match the app.py format
            self.locations[entrance_id] = {
                "name": f"{building.name} entrance",
                "lat": entrance.latitude,
                "lon": entrance.longitude,
                "kind": "entrance"
            }

            if building_id not in self.locations:
                continue

            #connecting the entrances/exits with the closest paths outside
            nearest_osm_id, connection_distance = nearest_pedestrian_node(entrance.latitude, entrance.longitude, pedestrian_locations)

            # if  within 100-foot entrance connection threshold
            if (nearest_osm_id is not None and connection_distance <= MAX_CONNECTION_DISTANCE_FT):
                self.graph.setdefault(entrance_id, [])
                self.graph.setdefault(building_id, [])

                # Add entrance-to-pedestrian connections
                self.graph[entrance_id].append((nearest_osm_id, connection_distance, False))
                self.graph[nearest_osm_id].append((entrance_id, connection_distance, False))

                #  building-to-entrance edges select routing endpoints
                self.graph[building_id].append((entrance_id, 0.0, False))
                self.graph[entrance_id].append((building_id, 0.0, False))

        # finding named campus intersections and connect them to the pedestrian graph
        intersections = pd.read_csv(intersections_file, dtype=str, keep_default_na=False)

        #  now addressing intersections.csv, the intersections must have coords
        for _, row in intersections.iterrows():
            if row["latitude"] == "" or row["longitude"] == "":
                continue
        #formatting for app.py like we did for entrances and buildings
            waypoint_id = row["intersection_id"]
            self.locations[waypoint_id] = {
                "name": row["name"],
                "lat": float(row["latitude"]),
                "lon": float(row["longitude"]),
                "kind": "waypoint"
            }
            # attaching the named waypoint to its nearest pedestrian node
            # This connection is an estimate and is assuming it's not stair free by default
            nearest_osm_id, connection_distance = nearest_pedestrian_node(float(row["latitude"]), float(row["longitude"]), pedestrian_locations)

            if (nearest_osm_id is not None and connection_distance <= MAX_CONNECTION_DISTANCE_FT):
                self.graph.setdefault(waypoint_id, [])
                self.graph[waypoint_id].append((nearest_osm_id, connection_distance, False))
                self.graph[nearest_osm_id].append((waypoint_id, connection_distance, False))




        # Fallback routing connections
        # Some buildings did not have OSM entrance data.
        # these manually connect those buildings to a nearby known pedestrian nodes.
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

                # creates building graph node if necessary
                if building_id not in self.graph:
                    self.graph[building_id] = []

                # Building --> pedestrian network
                self.graph[building_id].append(
                    (
                        pedestrian_node,
                        distance,
                        False
                    )
                )

                # Pedestrian network --> building
                self.graph[pedestrian_node].append(
                    (
                        building_id,
                        distance,
                        False
                    )
                )


        # Hoxie House had an entrance but it was disconnected
        # from the other routes, like an island. Here, we are manually
        # bridging the gap.

        hoxie_entrance = "OSM_NODE_5726893877"
        hoxie_main_node = "OSM_PED_6969662551"
        hoxie_bridge_distance = 107.58

        if (hoxie_entrance in self.graph and hoxie_main_node in self.graph):
            # Hoxie entrance --> main pedestrian network
            self.graph[hoxie_entrance].append(
                (
                    hoxie_main_node,
                    hoxie_bridge_distance,
                    False
                )
            )

            # Main pedestrian network --> Hoxie entrance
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




#this function is so that the ui shows the real name of the buildings
    def get_destinations(self):
        """Return selectable buildings and named waypoints, not internal nodes."""
        destinations = {}
        for node_id, info in self.locations.items():
            if info["kind"] in ["building", "waypoint"]:
                destinations[node_id] = info["name"]
        return destinations




    # uses geodesic to measure distances between lat and long points.
    # only_routable=True ignores locations that aren't connected to the graph
    # selectable_only = False
    def nearest_location(self, lat, lon, only_routable=False, selectable_only= False):
        """Return the nearest location ID and distance in feet.
        :param only_routable: Skip locations not in the graph
        :param selectable_only: Restrict results to GUI dropdown options
        """
        nearest_id = None
        shortest_distance = float( "inf")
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



    # Taking every building except the starting building and destination building,
    # and mark them as forbidden intermediate nodes. We can't go through buildings.
    def find_route(self, start, end, avoid_stairs=False):
        """Find the shortest route without using unrelated buildings as shortcuts."""
        forbidden_buildings = set(self.buildings) - {start, end}
        return shortest_path(self.graph, start, end, avoid_stairs, forbidden_intermediate=forbidden_buildings)