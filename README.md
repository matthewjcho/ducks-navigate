 
# 🦆 Ducks Navigate!

Ducks Navigate! is a campus walking-route planner for Stevens Institute of Technology. Users can select a starting location and destination, view a route on an interactive campus map, and see the estimated walking distance and travel time.

**Team:** Alison Dutton, Matthew Cho, Sandhya Gottimukkala  
**Course:** AAI 551

---

## Current Status (December 2026)

Ducks Navigate! integrates the team-maintained campus routes with OpenStreetMap (OSM) pedestrian-network data exported through Overpass.

The application supports:

- An interactive campus map developed using Streamlit and Folium (AI used).
- Starting location and destination selection, including map-click selection.
- Shortest-path calculations using a custom implementation of Dijkstra's algorithm.
- Route visualization, estimated walking distance, and travel time.
- Building and entrance data stored using object-oriented Python classes.
- Routing through connected building entrances and pedestrian nodes, with manual and supplemental connections where available.
- Display of mapped entrances associated with selected buildings.
- Unit tests using pytest.

### Current Limitations

- Some entrance connections and supplemental paths are approximations and have not been verified on campus.
- Not all locations have mapped entrances or verified connections.
- The **Avoid stairs** option filters edges explicitly tagged as stairs; it does not guarantee a stair-free or wheelchair-accessible route.
- Directions identify named route locations rather than providing detailed turn-by-turn navigation.

---

## Requirements

- Python 3.12 or later
- Dependencies listed in `requirements.txt`

The project uses several Python libraries, including:

- **Streamlit:** Graphical user interface.
- **Folium and streamlit-folium:** Interactive campus map and route visualization.
- **pandas:** Reading and processing campus datasets.
- **geopy:** Calculating geographic distances between locations.
- **requests:** Retrieving data from the OpenStreetMap API.
- **pytest:** Unit testing.

## Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/matthewjcho/ducks-navigate.git
   cd ducks-navigate
   ```

2. **Create a virtual environment (recommended)**

   ```bash
   python -m venv .venv
   ```

   Activate the virtual environment.

   Windows:

   ```bash
   .venv\Scripts\activate
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

3. **Install the required packages**

   ```bash
   python -m pip install -r requirements.txt
   ```

## Running the Application

From the repository's root directory, execute:

```bash
python -m streamlit run app.py
```

The application should open automatically in your default web browser.

If it does not, navigate to:

http://localhost:8501

To stop the application, press `Ctrl + C` in the terminal.

---

## How to Use

1. Select a **Start** location from the dropdown menu in the sidebar.
2. Select a **Destination** from the available campus locations.
3. Click **Find Route** to calculate the shortest route.
4. Review the calculated route displayed on the interactive campus map.
5. View the total walking distance and estimated travel time.
6. Adjust the available controls to customize your experience.

### Map Markers

- **Green marker:** Starting location.
- **Red marker:** Destination.
- **Blue markers:** Intermediate route waypoints.
- **Orange circles:** Mapped entrances associated with selected buildings.
- **Blue line:** Calculated walking route.

### Additional Controls

- **Distance units:** Switch between feet and meters.
- **Walking speed:** Choose Slow, Normal, or Fast to adjust the estimated walking time.
- **Show all campus points:** Toggle the visibility of building and waypoint markers.
- **Avoid stairs:** Exclude routes marked as containing stairs, where such information is available.
- **Clicking the map sets:** Choose whether map clicks update the starting location or destination.
- **Clear:** Remove the displayed route.

If no route exists between the selected locations, the application displays a corresponding message.

---

## How It Works

### Routing System

1. `CampusMap` loads building information, entrance records, intersection coordinates, and route connections from CSV files.
2. Building information is stored in `Building` objects, while entrance information is stored in `Entrance` objects.
3. Each building maintains a collection of its associated entrances.
4. `pedestrian_network.py` loads the OSM pedestrian-edge CSV and provides pedestrian-node coordinates. `CampusMap` combines those edges with the manual routes and connects nearby building entrances.
5. When a user requests a route, our implementation of **Dijkstra's shortest-path algorithm** identifies the shortest path through the connected graph, optionally avoiding edges tagged as stairs and preventing unrelated buildings from serving as intermediate nodes.
6. The GUI displays the calculated route, its mapped entrances, and the estimated walking distance and travel time.

### Data Preparation

The runtime pedestrian dataset is `data/network/osm_pedestrian_edges.csv`. It is generated from the Overpass JSON export, `pedestrian_network.json`.

To regenerate the pedestrian-edge dataset from the existing raw export, run from the repository root:

```bash
python convert_osm_json_to_edges.py
```

To retrieve and update mapped building entrances from the OpenStreetMap API (requires network access), run:

```bash
python osm_client.py
```

Review changes to generated datasets before committing them. The manually drawn campus boundary at `data/network/stevens_boundary_polygon.geojson` is retained as reference data; the current runtime loader does not enforce that boundary.

The earlier OSMnx GraphML generation experiment has been retired in favor of the integrated Overpass/CSV routing pipeline.

### Testing

From the repository root:

```bash
python -m pytest -v
```

### Planned Improvements

- Validate entrance access restrictions and supplemental connections.
- Improve pedestrian-network coverage and verify campus-boundary compliance.
- Improve accessibility filtering where reliable route attributes are available.
