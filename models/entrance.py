"""
File: entrance.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
Description: Defines Entrance class that stores entrance coordinates, types, and accessibility information. Each
Entrance object is associated with a Building object; Building objects have multiple entrances. Supports future routing
improvements; enables navigation to specific entrances rather than building reference coordinates.
"""

class Entrance:
    def __init__(self, entranceID, latitude, longitude, entranceType="", access="", wheelchair=""):
        """
        Initializes an entrance.

        :param entranceID: Unique entrance ID
        :type entranceID: str
        :param latitude: Latitude of the entrance
        :type latitude: str
        :param longitude: Longitude of the entrance
        :type longitude: str
        :param entranceType: Type of entrance
        :type entranceType: str
        :param access: Access restrictions
        :type access: str
        :param wheelchair: Wheelchair accessibility
        :type wheelchair: str
        """
        
        self.entranceID = entranceID
        self.latitude = float(latitude)
        self.longitude = float(longitude)
        self.entranceType = entranceType
        self.access = access
        self.wheelchair = wheelchair

    @property
    def coordinates(self):
        """
        Returns the geographic coordinates of the entrance.

        :return: Tuple containing the entrance's latitude and longitude
        """

        # Assume that every entrance has valid coordinates
        return (self.latitude, self.longitude)