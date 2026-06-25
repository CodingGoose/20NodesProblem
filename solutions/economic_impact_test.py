import pandas as pd
import sys, os, pickle

# Add parent directory to path so we can import from utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.graph_builder import build_airport_graph
from utils.evaluator import calculate_weighted_coverage

# ==========================================
# 1. INPUT: YOUR PORTFOLIO
# ==========================================
# Replace this list with the exact 20 IATA codes outputted by your greedy algorithm



def prepare_economic_graph(G, busiest_csv, gdp_csv, airports_csv):
    print("Loading external economic datasets...")

    # --- A. BUSIEST AIRPORTS (Passenger Throughput) ---
    df_busiest = pd.read_csv(busiest_csv)
    # Extract the 3-letter IATA code from the 'code (iata/icao)' column
    df_busiest['iata'] = df_busiest['code\n(iata/icao)'].astype(str).str.split('/').str[0].str.strip()
    # If there are multiple years, take the maximum recorded passenger count
    passengers_dict = df_busiest.groupby('iata')['total\npassengers'].max().to_dict()

    # --- B. COUNTRY GDP ---
    df_gdp = pd.read_csv(gdp_csv)
    # Use backward fill to grab the most recent valid year (e.g., 2024 or 2023) if 2025 is NaN
    cols = [c for c in ['2025', '2024', '2023', '2022', '2021', '2020'] if c in df_gdp.columns]
    df_gdp['Latest_GDP'] = df_gdp[cols].bfill(axis=1).iloc[:, 0]
    gdp_dict = df_gdp.set_index('Country')['Latest_GDP'].to_dict()
    global_median_gdp = df_gdp['Latest_GDP'].median()

    # --- C. AIRPORT TO COUNTRY MAPPING ---
    df_airports = pd.read_csv(airports_csv)
    df_airports.columns = df_airports.columns.str.strip()
    iata_to_country = {}
    if 'Country' in df_airports.columns:
        iata_to_country = df_airports.set_index('IATA')['Country'].to_dict()

    # --- D. TOPOLOGY ESTIMATION (Missing Passenger Data) ---
    print("Calculating network topology proxies for missing data...")
    ratios = []
    for node in G.nodes():
        if node in passengers_dict and G.degree(node) > 0:
            ratios.append(passengers_dict[node] / G.degree(node))

    # Calculate the median passengers-per-degree ratio across the network
    median_pass_per_deg = pd.Series(ratios).median() if ratios else 100000

    # --- E. APPLY WEIGHTS TO GRAPH ---
    print("Assigning Economic Weights to nodes...")
    for node in G.nodes():
        # 1. Passengers (Real or Estimated)
        if node in passengers_dict:
            passengers = passengers_dict[node]
        else:
            # Topology Estimate: Node Connections * passengers-per-connection ratio
            passengers = G.degree(node) * median_pass_per_deg
            if passengers == 0:
                passengers = median_pass_per_deg / 10  # Base minimum to prevent absolute zero

        # 2. GDP Context
        country = iata_to_country.get(node, "Unknown")
        gdp = gdp_dict.get(country, global_median_gdp)  # Fallback to median if country mismatch

        # 3. Final Composite Weight
        G.nodes[node]['economic_weight'] = passengers * gdp

    return G


# ==========================================
# 2. EXECUTION
# ==========================================
if __name__ == "__main__":
    print("Building base graph...")
    G = build_airport_graph('../data/routes.csv', '../data/airports.csv')

    G = prepare_economic_graph(
        G,
        busiest_csv='../data/busiestAirports.csv',
        gdp_csv='../data/gdp.csv',
        airports_csv='../data/airports.csv'
    )

    with open("outputs/composite_solution_hubs.pkl", "rb") as file:
        portfolio = pickle.load(file)
    print("\nCalculating Weighted Economic Coverage...")
    one_wt, one_pct, two_wt, two_pct = calculate_weighted_coverage(G, portfolio)

    print("========================================")
    print("WEIGHTED ECONOMIC IMPACT TEST")
    print("========================================\n")
    # Using scientific notation (.2e) because multiplied GDP and Passenger metrics get extremely large
    print(f"Total Network Economic Value: {sum(G.nodes[n].get('economic_weight', 0) for n in G.nodes()):.2e}\n")

    print("--- 1-Hop Reach (Direct Flights) ---")
    print(f"Captured Economic Value: {one_wt:.2e}")
    print(f"Weighted Global Coverage: {one_pct:.2f}%\n")

    print("--- 2-Hop Reach (One Layover) ---")
    print(f"Captured Economic Value: {two_wt:.2e}")
    print(f"Weighted Global Coverage: {two_pct:.2f}%\n")
    print("========================================")