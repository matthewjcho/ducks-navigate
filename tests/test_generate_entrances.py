"""
File: test_generate_entrances.py
Description: Unit tests for generate_entrances.py. Verifies that building records are correctly
loaded from CSV files, entrance information is extracted from OSM XML responses, and appropriate
exceptions are raised when a requested building is missing.
"""

import xml.etree.ElementTree as ET
import pandas as pd
import pytest

from scripts.generate_entrances import (
    extract_buildings, parse_entrances
)


def test_extract_buildings(tmp_path):
    """Building records are loaded correctly and missing osm IDs remain empty"""

    path = tmp_path / "test_buildings.csv"

    pd.DataFrame([
        {"building_id": "NORTH_BUILDING", "name": "North Building", "osm_element_id": "12345"}, 
        {"building_id": "BABBIO", "name": "Babbio Center", "osm_element_id": ""},
    ]).to_csv(path, index=False)

    buildings = extract_buildings(path)

    assert len(buildings) == 2
    assert buildings.iloc[0]["building_id"] == "NORTH_BUILDING"
    assert buildings.iloc[1]["osm_element_id"] == ""


def test_parse_entrances():
    """Entrance information is extracted only from nodes associated with the selected building"""

    xml = """
        <osm>
            <node id="100" lat="40.7427" lon="-74.0264">
                <tag k="entrance" v="main" />
                <tag k="wheelchair" v="yes" />
            </node>
            <node id="101" lat="40.7428" lon="-74.0265" />
            <node id="200" lat="40.7430" lon="-74.0270">
                <tag k="entrance" v="yes" />
            </node>
            <way id="12345">
                <nd ref="100" />
                <nd ref="101" />
            </way>
        </osm>
        """
    
    returned = ET.fromstring(xml)
    entrances = parse_entrances(returned, "NORTH_BUILDING", "12345")

    assert len(entrances) == 1
    assert entrances[0]["entrance_id"] == "OSM_NODE_100"
    assert entrances[0]["latitude"] == "40.7427"
    assert entrances[0]["entrance_type"] == "main"
    assert entrances[0]["wheelchair_accessible"] == "yes"
    assert entrances[0]["notes"] == "Entrance of NORTH_BUILDING"


def test_parse_entrances_missing_building():
    """ValueError raised when requested building is missing from the osm response"""

    xml = """
            <osm>
                <node id="100" lat="40.7427" lon="-74.0264">
                    <tag k="entrance" v="main" />
                    <tag k="wheelchair" v="yes" />
                </node>
                <node id="101" lat="40.7428" lon="-74.0265" />
                <node id="200" lat="40.7430" lon="-74.0270">
                    <tag k="entrance" v="yes" />
                </node>
                <way id="12345">
                    <nd ref="100" />
                    <nd ref="101" />
                </way>
            </osm>
            """
        
    returned = ET.fromstring(xml)

    with pytest.raises(ValueError, match="Building was not found"):
        parse_entrances(returned, "NORTH_BUILDING", "99999")