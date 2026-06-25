import folium
import pandas as pd

def draw_hubs_map(G, hubs_list, output_filename="map.html", map_title=None):
    print("Generating the interactive map...")
    final_map = folium.Map(location=[20, 0], zoom_start=2, tiles="cartodbpositron")
    connected_nodes = set()
    undirected_G = G.to_undirected()

    for hub in hubs_list:
        if undirected_G.has_node(hub):
            for neighbor in undirected_G.neighbors(hub):
                connected_nodes.add(neighbor)

    for hub in hubs_list:
        if hub in connected_nodes:
            connected_nodes.remove(hub)

    for hub in hubs_list:
        hub_lat = G.nodes[hub].get('lat')
        hub_lon = G.nodes[hub].get('lon')

        if pd.isna(hub_lat) or pd.isna(hub_lon):
            continue

        for neighbor in undirected_G.neighbors(hub):
            n_lat = G.nodes[neighbor].get('lat')
            n_lon = G.nodes[neighbor].get('lon')

            if pd.notna(n_lat) and pd.notna(n_lon):
                folium.PolyLine(
                    locations=[(hub_lat, hub_lon), (n_lat, n_lon)],
                    weight=0.5,
                    color='gray',
                    opacity=0.1
                ).add_to(final_map)

    for node in connected_nodes:
        lat = G.nodes[node].get('lat')
        lon = G.nodes[node].get('lon')
        name = G.nodes[node].get('name', 'Unknown')

        if pd.notna(lat) and pd.notna(lon):
            folium.CircleMarker(
                location=(lat, lon),
                radius=2,
                popup=f"Connected: {name} ({node})",
                color='green',
                fill=True,
                fill_color='green',
                fill_opacity=0.6,
                weight=1
            ).add_to(final_map)

    for rank, hub in enumerate(hubs_list, start=1):
        lat = G.nodes[hub].get('lat')
        lon = G.nodes[hub].get('lon')
        name = G.nodes[hub].get('name', 'Unknown')

        if pd.notna(lat) and pd.notna(lon):
            folium.CircleMarker(
                location=(lat, lon),
                radius=7,
                popup=f"#{rank} HUB: {name} ({hub})",
                color='red',
                fill=True,
                fill_color='red',
                fill_opacity=0.9,
                weight=2
            ).add_to(final_map)

    # --- HTML TITLE INJECTION ---
    if map_title:
        title_html = f'''
             <h3 align="center" style="font-size:20px; margin-top:10px;"><b>{map_title}</b></h3>
             '''
        final_map.get_root().html.add_child(folium.Element(title_html))
    # ----------------------------

    final_map.save(output_filename)
    print(f"Success! Map saved as '{output_filename}'.")