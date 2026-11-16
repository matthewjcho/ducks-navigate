 
# 🦆 Ducks Navigate!

Ducks Navigate! is a campus walking-route planner for Stevens Institute of Technology. Users can select a starting location and destination, view a route on an interactive campus map, and see the estimated walking distance and travel time.

**Team:** Alison Dutton, Matthew Cho, Sandhya Gottimukkala  
**Course:** AAI 551

---

## Milestone Status (November 2026)

For the milestone submission, our application features a functional prototype routing system based on a smaller, team-maintained network of campus buildings and walkway intersections.

It currently supports:

- An interactive campus map developed using Streamlit and Folium (AI used).
- Starting location and destination selection.
- Shortest-path calculations using a custom implementation of Dijkstra's algorithm.
- Route visualization, estimated walking distance, and travel time.
- Building and entrance data stored using object-oriented Python classes.
- Display of mapped entrances associated with selected buildings.
- Unit tests using pytest.

We have also begun developing an improved routing system using **OpenStreetMap (OSM)** and **OSMnx**. This system uses a pedestrian network generated within a manually drawn Stevens campus boundary. Building entrances have been identified and associated with their respective buildings to support future navigation to specific entrance locations.

**The updated pedestrian-network routing algorithm has not yet been integrated into the milestone application.** We have retained the existing CSV-based Dijkstra implementation to provide a functional routing prototype.

### Current Limitations

- Route coverage is limited to the buildings and waypoints connected in the existing routing dataset.
- Current routes are preliminary and may not precisely follow real campus walkways.
- Mapped entrances are displayed for reference but are not yet used as routing endpoints.
- The **Avoid stairs** option is available, but the existing route dataset does not contain verified stair information.
- Directions currently identify route waypoints rather than providing detailed turn-by-turn navigation.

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
- **OSMnx:** Generating pedestrian-network graphs from OpenStreetMap data.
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

### Current Milestone Routing System

The current application uses a manually defined network of buildings and pedestrian waypoints.

1. `CampusMap` loads building information, entrance records, intersection coordinates, and route connections from CSV files.
2. Building information is stored in `Building` objects, while entrance information is stored in `Entrance` objects.
3. Each building maintains a collection of its associated entrances.
4. Campus route connections are stored in a graph, with distances in feet assigned to the edges.
5. When a user requests a route, our implementation of **Dijkstra's shortest-path algorithm** identifies the shortest path through the connected graph.
6. The GUI displays the calculated route and provides the estimated walking distance and travel time.

The current routing algorithm operates on building reference points and manually defined waypoints. The entrance objects are used to organize and display building entrance information but are not yet connected to the routing graph.

### Pedestrian-Network Development

To improve route accuracy, we have begun developing a new routing system based on actual pedestrian paths obtained from OpenStreetMap.

This work includes:

- Creating a manually defined Stevens campus boundary using GeoJSON.
- Retrieving pedestrian walkways within the specified boundary using OSMnx.
- Generating and storing a pedestrian network as a GraphML file.
- Retrieving mapped building entrances using the OpenStreetMap API.
- Associating entrances with their corresponding buildings using unique identifiers.
- Preparing the pedestrian graph for entrance-based shortest-path routing.

The generated graph is stored in:

`data/network/stevens_pedestrian_graph.graphml`

The improved routing system will eventually replace the current manually defined waypoint graph.

### Planned Improvements

For the final submission, we plan to:

- Complete the connection of building entrance nodes to the pedestrian network.
- Modify Dijkstra's algorithm to calculate routes between entrances using the new graph.
- Identify the shortest walking route across available building entrances.
- Display routes that more closely follow actual mapped pedestrian walkways.
- Improve accessibility filtering where reliable route attributes are available.
