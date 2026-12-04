"""
File: visualize_edges.py
Description:
Take the generated pedestrian-edge csv and draw some of those edges
on an html map so we can visually check whether our conversion worked.
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026

"""
#imports, pandas reads the csv and folium creates the interactable map
import pandas as pd
import folium

<<<<<<< HEAD
#loading the generated pedestrian edges
edges = pd.read_csv("data/osm_pedestrian_edges.csv")
=======
# Load the generated pedestrian edges
edges = pd.read_csv("data/network/osm_pedestrian_edges.csv")
>>>>>>> bf52b39 (fix(scripts): update file access and DataFrame iteration)

#center map using the average of the start coordinates
center_lat = edges["start_latitude"].mean()
center_lon = edges["start_longitude"].mean()
print("Average latitude:", center_lat)
print("Average longitude:", center_lon)

#creates the map and stores it in m
m = folium.Map(location=[center_lat, center_lon], zoom_start=17, tiles=None)

#this adds the background map
folium.TileLayer(
    tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
    attr="OpenStreetMap contributors, Tiles style by Humanitarian OpenStreetMap Team",
    name="OpenStreetMap HOT"
).add_to(m)
<<<<<<< HEAD
#draws only the first 200 edges so the test stays fast
for _, row in edges.head(200).iterrows():
#this draws one line
=======

# Draw only the first 200 edges so the test stays fast
for _, row in edges.iterrows():

>>>>>>> bf52b39 (fix(scripts): update file access and DataFrame iteration)
    folium.PolyLine(
        [
            [row["start_latitude"], row["start_longitude"]],
            [row["end_latitude"], row["end_longitude"]]
        ],
        weight=3
    ).add_to(m)
<<<<<<< HEAD
#saves the completed visualization as an HTML file
# that can be opened in a web browser.
m.save("pedestrian_edges_test.html")
=======

m.save("tests/pedestrian_edges_test.html")

>>>>>>> bf52b39 (fix(scripts): update file access and DataFrame iteration)
print("Created pedestrian_edges_test.html")