"""
File: building.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
Description: Defines Building class that stores reference coordinates and associated entrances for campus buildings.
Each Building object maintains a collection of Entrance objects.
"""

class Building:
    def __init__(self, buildingID, name, category, latitude, longitude):
        """
        Initializes a building with its information and coordinates.

        :param buildingID: Unique building ID
        :type buildingID: str
        :param name: Name of building
        :type name: str
        :param category: Category of building
        :type category: str
        :param latitude: Reference latitude of building
        :type latitude: str
        :param longitude: Reference longitude of building
        :type longitude: str
        """

        self.buildingID = buildingID
        self.name = name
        self.category = category

        # Convert coordinates to floats if provided, otherwise store None
        if latitude:
            self.latitude = float(latitude)
        else:
            self.latitude = None

        if longitude:
            self.longitude = float(longitude)
        else:
            self.longitude = None

        # Store Entrance objects associated with this specific building
        self.entrances = []


    def add_entrance(self, entrance):
        """
        Associates an entrance with the building if it does not already exist.

        :param entrance: Entrance object to associate with the building
        :type entrance: Entrance
        :return: None
        """

        # Prevent duplicate entrance objects from being added
        if entrance not in self.entrances:
            self.entrances.append(entrance)


    @property
    def coordinates(self):
        """
        Returns the building's reference coordinates if available.

        :return: Tuple containing latitude and longitude, or None if missing
        """

        # Both coordinates should exist to represent a valid location on the map
        if self.latitude is not None and self.longitude is not None:
            return (self.latitude, self.longitude)

        return None