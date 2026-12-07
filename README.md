# 🦆 Ducks Navigate!

Ducks Navigate! is an accessible campus walking-route planner for Stevens Institute of Technology. Pick a starting location and a destination, and the app finds the shortest walking route along real campus walkways, draws it on an interactive map, and shows the walking distance and estimated travel time. An **Avoid stairs** option finds routes without stairs where stair data is available.

**Team:** Alison Dutton, Matthew Cho, Sandhya Gottimukkala

**Course:** AAI 551

---

## Features

- Interactive Stevens campus map built with Streamlit and Folium (the GUI was built with the help of generative AI, as allowed for this project)
- Start and destination selection from dropdowns **or by clicking the map**
- Shortest-path routing with **our own implementation of Dijkstra's algorithm**
- Routes that follow real pedestrian walkways from **OpenStreetMap (OSM)**, connected to building entrances
- **Avoid stairs** accessibility option
- Total walking distance and estimated walking time, with adjustable walking speed
- Building and entrance data stored in object-oriented Python classes (`Building`, `Entrance`)
- Unit tests with pytest

---

## Requirements

- Python **3.12 or later**
- Dependencies listed in `requirements.txt`:

| Library | What we use it for |
|---|---|
| **Streamlit** | Graphical user interface |
| **Folium**, **streamlit-folium** | Interactive campus map and route drawing |
| **pandas** | Reading and processing the campus CSV datasets |
| **geopy** | Calculating real-world distances between coordinates |
| **requests** | Retrieving entrance data from the OpenStreetMap API (data scripts) |
| **pytest** | Unit testing |

---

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

   Activate it:

   - Windows: `.venv\Scripts\activate`
   - macOS/Linux: `source .venv/bin/activate`

3. **Install the required packages**

   ```bash
   python -m pip install -r requirements.txt
   ```

---

## Running the Application

From the repository's root folder, run:

```bash
python -m streamlit run app.py
```

The app opens in your browser. If it doesn't, go to **http://localhost:8501**.

To stop the app, press `Ctrl + C` in the terminal.

The campus datasets are included in the `data/` folder, so no additional data retrieval or preprocessing is required.

---

## How to Use

1. Choose a **Start** location from the sidebar dropdown.
2. Choose a **Destination**.
   - **Or click the map:** use **Clicking the map sets** (Start / Destination) to choose which one your click changes. Click a location on the map to select the nearest connected campus building or waypoint. 
3. Click **Find Route**.
4. The route appears on the map, with the total distance and estimated walking time next to it.

**Try it:** Babbio Center → McLean Hall, then check **Avoid stairs** to see the route change.

### Map Markers

- **Green marker:** Starting location
- **Red marker:** Destination
- **Blue line:** Walking route along campus walkways
- **Blue markers:** Intermediate named waypoints along the calculated route
- **Gray markers:** Other campus buildings and named waypoints (when *Show all campus points* is on)
- **Orange markers:** Mapped entrances of selected buildings
- **Purple marker:** Location clicked by the user

### Controls

| Control | What it does |
|---|---|
| **Start / Destination** | Pick where you're going from and to |
| **Clicking the map sets** | Choose whether a map click sets the start or the destination |
| **Distance units** | Switch between feet and meters |
| **Walking speed** | Slow, Normal, or Fast; updates the estimated walking time |
| **Show all campus points** | Show or hide other campus buildings and named waypoints on the map |
| **Avoid stairs** | Exclude edges marked as having stairs; click **Find Route** again after changing this setting. |
| **Find Route** | Calculate and draw the route |
| **Clear** | Remove the displayed route while retaining the start and destination |

If no route exists, or no stair-free route exists, the app shows a message.

---

## How It Works

1. **Walkway network:** We pulled Stevens' pedestrian walkways (footways, paths, stairs, and walkable service roads) from OpenStreetMap and converted them into node-to-node edges with coordinates, distances in feet, and a stairs flag. This data is stored in `data/network/osm_pedestrian_edges.csv`.
2. **Buildings and entrances:** Building information is stored in `Building` objects and entrance information in `Entrance` objects. Each building keeps a list of its entrances.
3. **Connecting buildings to walkways:** Mapped building entrances and named waypoints are connected to their nearest pedestrian nodes within a 100-foot threshold. Buildings without sufficient mapped entrance data are connected through manual fallback connections.
4. **Shortest route:** When you click **Find Route**, our own **Dijkstra's algorithm** finds the shortest path through this graph. Other buildings are never used as shortcuts in the middle of a route.
5. **Avoid stairs:** OpenStreetMap tags stairs as `steps`. When **Avoid stairs** is on, Dijkstra's algorithm skips every walkway segment marked as stairs. If no stair-free route exists, the app says so.
6. **Display:** The GUI draws the route on the Folium map and shows the distance and walking time.

### Current Limitations

- Stair information comes from OpenStreetMap and has not been verified in person, so **Avoid stairs** is only as accurate as the mapped data.
- Stair avoidance does not guarantee wheelchair accessibility.
- Entrance restrictions and wheelchair accessibility attributes are not currently enforced.
- Directions identify campus locations along the route rather than providing turn-by-turn instructions.
- Some building connections use manual fallback links where OpenStreetMap entrance data is insufficient.

---

## Running the Tests

```bash
python -m pytest -v
```

Tests cover Dijkstra's algorithm (shortest paths, unreachable locations, avoiding stairs, not routing through other buildings) and the OpenStreetMap entrance processing.

---

## Data Generation and Visualization (Optional)

All datasets required to run the application are already included in the repository. The following scripts are provided to reproduce and verify the data processing workflow.

Execute these commands from the repository's root directory.

### Generate Building Entrances

Retrieves building entrance information from the OpenStreetMap API and creates or updates the entrance dataset. An internet connection is required.

```bash
python scripts/generate_entrances.py
```

### Generate Pedestrian Edges

Converts the raw OpenStreetMap JSON dataset into weighted pedestrian edges.

```bash
python scripts/generate_edges.py
```

### Visualize the Pedestrian Network

Generates an interactive HTML map displaying the edges used by the application.

```bash
python scripts/visualize_edges.py
```

Open `tests/pedestrian_edges_test.html` in a web browser to inspect the network.

The generated HTML file is excluded from version control (included in .gitignore) and is not required to run the application or its unit tests.

---

## Project Structure

```
ducks-navigate/
├── app.py                      # Streamlit GUI (map, controls, route display)
├── models/
│   ├── building.py             # Building class
│   └── entrance.py             # Entrance class
├── routing/
│   ├── campus_map.py           # CampusMap: loads data, builds the campus graph, finds routes
│   ├── djkstra.py              # Our Dijkstra's shortest-path algorithm
│   └── pedestrian_network.py   # Loads the OSM walkway network
├── scripts/
│   ├── generate_edges.py       # Builds walkway edges from raw OSM data
│   ├── generate_entrances.py   # Retrieves entrances from the OSM API
│   └── visualize_edges.py      # Visual check of the walkway network
├── data/
│   ├── locations/              # Buildings, entrances, and named waypoints
│   ├── network/                # osm_pedestrian_edges.csv (routing edges)
│   └── raw/                    # Raw OSM walkway data (pedestrian_network.json)
├── tests/
│   ├── test_djkstra.py
│   └── test_generate_entrances.py
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Data Sources

- Building names and campus map numbers: official Stevens campus map
- Walkways, stairs, building outlines, and entrances: © OpenStreetMap contributors
- Building reference coordinates: OpenStreetMap and Google Maps, checked by the team
