import pandas as pd
import folium

# Load the generated pedestrian edges
edges = pd.read_csv("data/osm_pedestrian_edges.csv")

# Center map using the average start coordinate
center_lat = edges["start_latitude"].mean()
center_lon = edges["start_longitude"].mean()

print("Average latitude:", center_lat)
print("Average longitude:", center_lon)

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=17,
    tiles=None
)

folium.TileLayer(
    tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    attr="OpenStreetMap contributors, Tiles style by Humanitarian OpenStreetMap Team",
    name="OpenStreetMap HOT"
).add_to(m)
# Draw only the first 200 edges so the test stays fast
for _, row in edges.head(200).iterrows():

    folium.PolyLine(
        [
            [row["start_latitude"], row["start_longitude"]],
            [row["end_latitude"], row["end_longitude"]]
        ],
        weight=3
    ).add_to(m)

m.save("pedestrian_edges_test.html")

print("Created pedestrian_edges_test.html")