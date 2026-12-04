"""
File: app.py
Authors: Alison Dutton, Matthew Cho, Sandhya Gottimukkala
Date: 11/15/2026
Description: Streamlit GUI for Ducks Navigate! Shows an interactive campus
map, lets users select a route, and displays mapped entrances for the selected
buildings. Dijkstra routing combines manual campus routes with the OSM
pedestrian network and mapped entrance connections.

Run with: python -m streamlit run app.py
"""
#imports:
import folium
import streamlit as st
from streamlit_folium import st_folium

from routing.campus_map import CampusMap

STEVENS_CENTER = (40.7443, -74.0255)
MAP_ZOOM = 17
FEET_PER_METER = 3.28084

WALKING_SPEEDS = {
    "Slow": 3.0,
    "Normal": 4.4,
    "Fast": 5.9,
}


@st.cache_resource
def load_campus():
    """Create the campus map once and reuse it on Streamlit reruns."""
    return CampusMap()


def format_distance(distance_ft, unit):
    """Return the distance in the units selected by the user."""
    if unit == "Meters":
        return f"{distance_ft / FEET_PER_METER:,.0f} m"
    return f"{distance_ft:,.0f} ft"


def format_walk_time(distance_ft, speed_label):
    """Estimate walking time at the selected speed."""
    seconds = distance_ft / WALKING_SPEEDS[speed_label]
    minutes = round(seconds / 60)
    if minutes < 1:
        return "less than 1 min"
    return f"about {minutes} min"


def show_header():
    """Display the project title and usage instructions."""
    st.title("🦆 Ducks Navigate!")
    st.write("Find a walking route between locations on the Stevens campus.")
    with st.expander("How to use this app"):
        st.markdown(
            "1. Choose a **start** and **destination** in the sidebar, or click the "
            "map. Use **Clicking the map sets** to choose which one a click changes.\n"
            "2. Click **Find Route** to draw the shortest available walking route.\n"
            "3. Check **Avoid stairs** to skip routes tagged as containing stairs.\n"
            "4. Switch **units**, set your **walking speed**, or toggle "
            "**Show all campus points** anytime.\n"
            "5. Orange circles show mapped entrances at the selected buildings. "
            "Entrances on the calculated route are identified in their tooltips. "
            "Some connections are preliminary and not fully verified.\n"
            "6. Click **Clear** to reset and try another route."
        )


def show_sidebar(destinations):
    """Display the sidebar controls and return the user's choices."""
    st.sidebar.header("Plan your route")
    ids = sorted(destinations, key=lambda node_id: destinations[node_id])

    start = st.sidebar.selectbox("Start", ids, format_func=destinations.get, key="start")
    if "end" not in st.session_state:
        st.session_state["end"] = ids[min(1, len(ids) - 1)]
    end = st.sidebar.selectbox("Destination", ids, format_func=destinations.get, key="end")

    st.sidebar.radio(
        "Clicking the map sets", ["Start", "Destination"],
        horizontal=True, key="click_target"
    )

    unit = st.sidebar.radio("Distance units", ["Feet", "Meters"], horizontal=True)
    show_all = st.sidebar.toggle("Show all campus points", value=True)

    speed = st.sidebar.select_slider(
        "Walking speed", options=list(WALKING_SPEEDS), value="Normal"
    )

    st.sidebar.subheader("Accessibility")
    avoid_stairs = st.sidebar.checkbox(
        "Avoid stairs",
        help="Skip edges marked as stairs; campus route tags are not yet verified."
    )

    col1, col2 = st.sidebar.columns(2)
    find = col1.button("Find Route", type="primary", use_container_width=True)
    clear = col2.button("Clear", use_container_width=True)

    return start, end, unit, show_all, speed, avoid_stairs, find, clear

#take the locations and calculated route and turn them into something folium can display
def build_map(locations, path, show_all, clicked_point=None, selected_entrances=None):
    """Draw pedestrian route geometry, named locations and selected Entrance objects."""
    campus_map = folium.Map(location=STEVENS_CENTER, zoom_start=MAP_ZOOM)

    if clicked_point:
        folium.CircleMarker(
            clicked_point, radius=7, color="purple", fill=True,
            fill_opacity=0.9, tooltip="You clicked here"
        ).add_to(campus_map)

    # Show buildings and waypoint markers when requested.
    if show_all:
        for node_id, info in locations.items():
            # Do not show locations already included in the route
            if node_id in path:
                continue

            #hide internal osm pedestrian routing nodes and entrances(don't draw a marker for it)
            if info["kind"] in ("pedestrian", "entrance"):
                continue

            #buildings get regular map markers
            if info["kind"] == "building":
                folium.Marker(
                    (info["lat"], info["lon"]),
                    tooltip=info["name"],
                    icon=folium.Icon(
                        color="gray",
                        icon="building",
                        prefix="fa"
                    )
                ).add_to(campus_map)

            # manual campus waypoints get small dots instead of markers
            elif info["kind"] == "waypoint":
                folium.CircleMarker(
                    (info["lat"], info["lon"]),
                    radius=4,
                    tooltip=info["name"],
                    color="gray",
                    fill=True
                ).add_to(campus_map)

#draw route
    points = []

    #building-to-entrance edges are zero-distance connections.
    #Omit these building reference points from the line only.
    #keep real building markers and fallback route segments.
    geometry_path = list(path)
    if (len(geometry_path) >= 2
            and locations[geometry_path[0]]["kind"] == "building"
            and locations[geometry_path[1]]["kind"] == "entrance"):
        geometry_path = geometry_path[1:]
    if (len(geometry_path) >= 2
            and locations[geometry_path[-1]]["kind"] == "building"
            and locations[geometry_path[-2]]["kind"] == "entrance"):
        geometry_path = geometry_path[:-1]

    for node_id in geometry_path:
        info = locations[node_id]
        points.append((info["lat"], info["lon"]))

    for index, node_id in enumerate(path):
        info = locations[node_id]

        # turn every routing node into a latitude & longitude point
        # so folium can draw the detailed path chosen by dijkstra
        point = (
            info["lat"],
            info["lon"]
        )

        #but do not create visible markers for every internal
        # pedestrian or entrance node.
        if info["kind"] in ("pedestrian", "entrance"):
            continue

        # Start marker
        if index == 0:
            color = "green"

        # Destination marker
        elif index == len(path) - 1:
            color = "red"

        # Human-readable intermediate campus waypoint
        else:
            color = "blue"

        folium.Marker(
            point,
            tooltip=info["name"],
            popup=info["name"],
            icon=folium.Icon(color=color)
        ).add_to(campus_map)

    # Draw the route using the pedestrian and entrance coordinates
    if len(points) >= 2:
        folium.PolyLine(
            points,
            weight=6,
            opacity=0.85
        ).add_to(campus_map)

        campus_map.fit_bounds(
            points,
            padding=(40, 40)
        )

    #display Entrance objects associated with the selected buildings.
    #identify entrances actually used by the calculated route.
    for entrance in selected_entrances or []:
        entrance_type = entrance.entranceType
        if not entrance_type or entrance_type.lower() == "yes":
            entrance_type = "Mapped entrance"
        else:
            entrance_type = f"{entrance_type.capitalize()} entrance"

        if entrance.entranceID in path:
            entrance_type += " (used by route)"

        folium.CircleMarker(
            location=entrance.coordinates,
            radius=5,
            color="orange",
            fill=True,
            fill_opacity=0.9,
            tooltip=entrance_type,
            popup=f"{entrance_type} ({entrance.entranceID})"
        ).add_to(campus_map)

    return campus_map

def nearest_destination(campus, lat, lon):
    """Find the nearest connected location that appears in the dropdowns."""
    #map clicks should snap to real selectable campus locations
    return campus.nearest_location(
        lat, lon, only_routable=True, selectable_only=True
    )

#snapping clicks to selectable locations
def handle_map_click(campus, map_data):
    """Snap a map click to a campus route location and update the dropdown."""
    clicked = (map_data or {}).get("last_clicked")
    if not clicked:
        return
    point = (round(clicked["lat"], 6), round(clicked["lng"], 6))
    if st.session_state.get("last_click") == point:
        return
    st.session_state["last_click"] = point
    st.session_state["show_click"] = True

    # Snap only to routable locations that can be selected in the sidebar
    node_id, distance_ft = nearest_destination(
        campus,
        point[0],
        point[1]
    )
    if node_id is None:
        return

    target = "end" if st.session_state.get("click_target") == "Destination" else "start"
    st.session_state["pending_choice"] = (target, node_id)
    st.session_state["snap_message"] = (target, node_id, distance_ft)
    st.session_state.pop("route", None)
    st.rerun()


#hiding the osm node names
def show_directions(
        locations,
        path,
        distance_ft,
        unit,
        speed,
        avoided_stairs
):
    """
    Show a readable route summary.

    Internal OSM pedestrian nodes and entrance nodes are
    hidden from the written directions.
    """

    names = []

    for node_id in path:

        info = locations[node_id]

        # Do not show internal routing nodes
        if info["kind"] in ("pedestrian", "entrance"):
            continue

        names.append(info["name"])

    stairs_note = (
        "  \n*Stair filter enabled (path data not fully verified).*"
        if avoided_stairs
        else ""
    )

    st.success(
        f"**Route:** {' → '.join(names)}  \n"
        f"**Total distance:** "
        f"{format_distance(distance_ft, unit)}  \n"
        f"**Walking time:** "
        f"{format_walk_time(distance_ft, speed)} "
        f"({speed.lower()} pace)"
        f"{stairs_note}"
    )

    st.markdown(
        "\n".join(
            f"{step}. {name}"
            for step, name in enumerate(
                names,
                start=1
            )
        )
    )


def main():
    """Run the Ducks Navigate! Streamlit app."""
    st.set_page_config(page_title="Ducks Navigate!", page_icon="🦆", layout="wide")
    show_header()

    campus = load_campus()
    locations = campus.get_locations()
    destinations = campus.get_destinations()

    if not destinations:
        st.error("No selectable campus locations are available.")
        return

    if "pending_choice" in st.session_state:
        target, node_id = st.session_state.pop("pending_choice")
        if node_id in destinations:
            st.session_state[target] = node_id

    if "snap_message" in st.session_state:
        target, node_id, snap_ft = st.session_state.pop("snap_message")
        label = "Destination" if target == "end" else "Start"
        st.info(
            f"📍 {label} set to **{locations[node_id]['name']}**, the nearest connected "
            f"point ({format_distance(snap_ft, 'Feet')} from where you clicked). "
            "Click **Find Route** when you're ready."
        )

    (start, end, unit, show_all, speed, avoid_stairs,
     find, clear) = show_sidebar(destinations)

    # Fetch the Entrance objects for each selected building (if applicable).
    selected_entrances = list(campus.get_building_entrances(start))
    if end != start:
        selected_entrances += campus.get_building_entrances(end)

    # Clear a stale route when the selected endpoints or stair filter change.
    route_request = (start, end, avoid_stairs)
    if st.session_state.get("route_request") != route_request:
        st.session_state.pop("route", None)
    st.session_state["route_request"] = route_request

    if clear:
        st.session_state.pop("route", None)
        st.session_state["show_click"] = False

    if find:
        if start == end:
            st.info("You're already there! Pick a different destination.")
            st.session_state.pop("route", None)
        else:
            path, distance_ft = campus.find_route(
                start, end, avoid_stairs=avoid_stairs
            )
            st.session_state["route"] = (path, distance_ft, avoid_stairs)

    path, distance_ft, avoided_stairs = st.session_state.get(
        "route", ([], 0, False)
    )

    if find and not path and start != end:
        any_route, _ = campus.find_route(start, end) if avoid_stairs else ([], 0)
        if any_route:
            st.warning(
                "No route found after filtering tagged stairs. "
                "Try unchecking **Avoid stairs**."
            )
        else:
            st.warning(
                "No route found between those two places yet. "
                "Our campus path data doesn't connect them."
            )

    map_col, info_col = st.columns([3, 2])
    with map_col:
        target_label = st.session_state.get("click_target", "Start").lower()
        st.caption(
            f"Tip: click an empty spot on the map to set your {target_label} "
            "to the nearest connected, selectable location."
        )
        clicked_point = (
            st.session_state.get("last_click")
            if st.session_state.get("show_click") else None
        )
        map_data = st_folium(
            build_map(
                locations, path, show_all, clicked_point, selected_entrances
            ),
            height=520,
            use_container_width=True,
            returned_objects=["last_clicked"],
            key="campus_map"
        )

    handle_map_click(campus, map_data)

    with info_col:
        if path:
            show_directions(
                locations, path, distance_ft, unit, speed, avoided_stairs
            )
        else:
            st.info("Pick a start and destination, then click **Find Route**.")


if __name__ == "__main__":
    main()