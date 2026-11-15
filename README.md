# 🦆 Ducks Navigate!

An accessible campus route planner for Stevens Institute of Technology. Pick a starting point and a destination, and Ducks Navigate! finds the shortest walking route, draws it on an interactive campus map, and gives step-by-step directions with the total distance and an estimated walking time.

**Team:** Alison Dutton, Matthew Cho, Sandhya Gottimukkala
**Course:** AAI 551

---

## Requirements

- Python **3.12 or later**
- The packages listed in `requirements.txt`:
  - `streamlit` (GUI)
  - `pandas` (loading and cleaning the CSV data)
  - `folium` and `streamlit-folium` (interactive campus map)
  - `pytest` (tests)

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/matthewjcho/ducks-navigate.git
   cd ducks-navigate
   ```

2. **(Optional) Create a virtual environment**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```

3. **Install the packages**
   ```bash
   python -m pip install -r requirements.txt
   ```

## Running the App

From the project folder, run:

```bash
python -m streamlit run app.py
```

The app opens in your browser at **http://localhost:8501**. If it doesn't open automatically, copy that link into your browser.

To stop the app, go back to the terminal and press **Ctrl + C**.

## How to Use

1. **Choose your start** from the **Start** dropdown in the left sidebar.
2. **Choose your destination** from the **Destination** dropdown.
3. Click **Find Route**.
4. The shortest route appears on the campus map:
   - 🟢 **Green marker:** your starting point
   - 🔵 **Blue markers:** stops along the way
   - 🔴 **Red marker:** your destination
   - The blue line shows the walking path.
5. The panel next to the map shows the route, the **total distance**, the **estimated walking time**, and a numbered list of each stop.
6. Use the extra controls anytime:
   - **Distance units:** switch between feet and meters.
   - **Walking speed:** choose Slow, Normal, or Fast to update the walking time estimate.
   - **Show all campus points:** show or hide the other buildings and waypoints on the map.
   - **Clear:** reset the route and start over.

If no route exists between two places, the app shows a message instead of a path. Try a different start or destination.

## How It Works

1. `CampusMap` reads `routes.csv` and builds a graph, where buildings and walkway waypoints are nodes and path segments are edges weighted by distance in feet.
2. It reads coordinates from `buildings.csv` and `intersections.csv` so every point can be placed on the map.
3. When you click **Find Route**, our own implementation of **Dijkstra's algorithm** finds the shortest path between the two points.
4. The GUI draws that path on a Folium map and shows the directions.

## Running the Tests

```bash
python -m pytest
```

## Project Structure

```
ducks-navigate/
├── app.py               # Streamlit GUI (map, controls, directions)
├── campus_map.py        # Builds the campus graph, Dijkstra's shortest path, CampusMap class
├── building.py          # Building class (building info and its entrances)
├── entrance.py          # Entrance class (entrance coordinates and accessibility)
├── osm_client.py        # Gets building entrances from OpenStreetMap
├── data/
│   ├── buildings.csv          # Stevens buildings, coordinates, and OpenStreetMap IDs
│   ├── intersections.csv      # Walkway waypoints used to connect buildings
│   ├── routes.csv             # Path segments between buildings/waypoints (distances in feet)
│   ├── entrances.csv          # Building entrances
│   ├── building_entrances.csv # Links buildings to their entrances
│   └── points_of_interest.csv # Places inside buildings (e.g., cafes)
├── tests/
│   └── test_campus_map.py     # pytest tests
├── docs/                # Diagrams
├── archive/             # Early research notebooks
├── requirements.txt
└── README.md
```

## Data Sources

- Building names and map numbers: official Stevens campus map
- Coordinates and building IDs: OpenStreetMap (via Overpass Turbo) and Google Maps, checked by the team
- Distances: measured between campus points (in feet)

Some coordinates and routes are still being verified, so campus coverage will grow as more data is added.
