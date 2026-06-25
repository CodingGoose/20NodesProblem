import pandas as pd
import networkx as nx

def build_airport_graph(routes_path, airports_path):
    routes_df = pd.read_csv(routes_path)
    routes_df.columns = routes_df.columns.str.strip()
    routes_clean = routes_df.replace('\\N', pd.NA).dropna(subset=['source airport', 'destination airport'])
    edges_df = routes_clean[['source airport', 'destination airport']]

    G = nx.from_pandas_edgelist(
        edges_df,
        source='source airport',
        target='destination airport',
        create_using=nx.DiGraph()
    )

    airports_df = pd.read_csv(airports_path)
    airports_df.columns = airports_df.columns.str.strip()
    airports_clean = airports_df.replace('\\N', pd.NA).dropna(subset=['IATA'])
    node_attributes = airports_clean[['IATA', 'Name', 'Latitude', 'Longitude']]

    for index, row in node_attributes.iterrows():
        airport_code = row['IATA']
        if G.has_node(airport_code):
            G.nodes[airport_code]['name'] = row['Name']
            G.nodes[airport_code]['lat'] = row['Latitude']
            G.nodes[airport_code]['lon'] = row['Longitude']

    return G