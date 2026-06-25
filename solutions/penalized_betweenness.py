import pickle
import os
import sys
import math
from utils.evaluator import *

# Add parent directory to path so we can import from utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.graph_builder import build_airport_graph
from utils.calculator import calculate_centralities
from utils.visualizer import draw_hubs_map
from utils.evaluator import get_coverage, calculate_coverage

# ==========================================
# 0. BUILD GRAPH & LOAD SCORES
# ==========================================
print("Building graph...")
G = build_airport_graph('../data/routes.csv', '../data/airports.csv')

score_path = '../data/centrality_scores.pkl'
if os.path.exists(score_path):
    with open(score_path, 'rb') as f:
        centrality = pickle.load(f)
    print("Loaded cached centrality scores.")
else:
    centrality = calculate_centralities(G)
    with open(score_path, 'wb') as f:
        pickle.dump(centrality, f)

# ==========================================
# 1. ALGO
# ==========================================

# The "Haversine" formula calculates the real-world distance between two GPS coordinates
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in kilometers

    # Convert degrees to radians
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    # Haversine math
    a = math.sin(delta_phi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c  # Returns distance in km


scores = {}
for node,centralities in centrality.items():
    scores[node]=centralities['betweenness']


# ==========================================
# 3. THE GREEDY ALGORITHM WITH PENALTY
# ==========================================
PENALTY_RADIUS_KM = 2000  # If an airport is within 2000km of a chosen hub...
PENALTY_FACTOR = 0.1  # ...multiply its score by 0.1 (a 90% reduction)

portfolio = []
remaining_scores = scores.copy()

# Loop exactly 20 times
for i in range(20):
    # 1. Find the airport with the current highest score
    best_airport = max(remaining_scores, key=remaining_scores.get)
    best_score = remaining_scores[best_airport]

    # Add it to our final list
    portfolio.append(best_airport)

    # Get its coordinates to calculate distance to others
    best_lat = G.nodes[best_airport].get('lat')
    best_lon = G.nodes[best_airport].get('lon')

    # 2. Remove it from the remaining pool so we don't pick it again
    del remaining_scores[best_airport]

    # 3. Punish the neighbors!
    for airport in remaining_scores:
        lat = G.nodes[airport].get('lat')
        lon = G.nodes[airport].get('lon')

        # Only check if the airport has valid coordinates
        if lat is not None and lon is not None and best_lat is not None and best_lon is not None:
            distance = calculate_distance(best_lat, best_lon, lat, lon)

            # If it's too close, slash its score
            if distance < PENALTY_RADIUS_KM:
                remaining_scores[airport] = remaining_scores[airport] * PENALTY_FACTOR

# ==========================================
# 3. EVALUATE, VISUALIZE & SAVE
# ==========================================
one_cnt, one_pct, two_cnt, two_pct = calculate_coverage(G, portfolio)

print("========================================")
print("NETWORK COVERAGE EVALUATION")
print("========================================\n")
print(f"--- 1-Hop Reach (Direct Flights) ---")
print(f"Total Airports Reached: {one_cnt}")
print(f"Global Coverage: {one_pct:.2f}%\n")
print(f"--- 2-Hop Reach (One Layover) ---")
print(f"Total Airports Reached: {two_cnt}")
print(f"Global Coverage: {two_pct:.2f}%\n")
print("========================================")
avg_unconstrained, avg_constrained, avg_increase = calculate_routing_efficiency(G, portfolio)

print("========================================")
print("ROUTING EFFICIENCY (SHORTEST PATHS)")
print("========================================\n")
print(f"Average Unconstrained Path: {avg_unconstrained:.2f} flights")
print(f"Average Hub-Constrained Path: {avg_constrained:.2f} flights")
print(f"Efficiency Penalty (Delta): +{avg_increase:.2f} flights per trip\n")
print("========================================")

resilience_results = calculate_network_resilience(G, portfolio)

crit_hub_1 = resilience_results['critical_hub_1']
crit_name_1 = G.nodes[crit_hub_1].get('name', 'Unknown') if crit_hub_1 else "None"

crit_hub_2 = resilience_results['critical_hub_2']
crit_name_2 = G.nodes[crit_hub_2].get('name', 'Unknown') if crit_hub_2 else "None"

print("========================================")
print("NETWORK RESILIENCE (FAULT TOLERANCE)")
print("========================================\n")
print(f"Base 1-Hop Coverage: {resilience_results['base_1_pct']:.2f}%")
print(f"Worst-Case 1-Hop Drop: -{resilience_results['worst_drop_1_pct']:.2f}% (If {crit_hub_1} - {crit_name_1} fails)\n")

print(f"Base 2-Hop Coverage: {resilience_results['base_2_pct']:.2f}%")
print(f"Worst-Case 2-Hop Drop: -{resilience_results['worst_drop_2_pct']:.2f}% (If {crit_hub_2} - {crit_name_2} fails)\n")
print("========================================")


# Generate Map
os.makedirs('outputs', exist_ok=True)
draw_hubs_map(G, portfolio, "outputs/penalized_betweenness_hubs_map.html", "2Mm Penalized Beetweeness Centrality")

# Save List
with open('outputs/penalized_betweenness_hubs.pkl', 'wb') as file:
    pickle.dump(portfolio, file)
print("\nResults successfully saved to 'outputs/penalized_betweenness_hubs.pkl'.")