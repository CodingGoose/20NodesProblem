import pickle
import os
import sys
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

print("Calculating Betweenness Centrality...")
# betweeness_scores = nx.betweenness_centrality(G)
# 'AER': {'degree': 0.01022196261682243, 'pagerank': 0.000342717557273009, 'betweenness': 2.4374519920894512e-05}
portfolio = sorted(centrality.items(), key=lambda item: item[1]['betweenness'], reverse=True)[:20]
bobo=[bibi[0] for bibi in portfolio]

print("\n========================================")
print("TOP 20 HUBS (PURE BETWEENNESS CENTRALITY)")
print("========================================\n")

for rank, (airport_code, score) in enumerate(portfolio, start=1):
    # Retrieve the airport name from the graph attributes, defaulting to 'Unknown' if missing
    airport_name = G.nodes[airport_code].get('name', 'Unknown')

    # Retrieve the absolute number of connections (in + out) for context
    raw_degree = G.degree(airport_code)

    print(f"{rank}. {airport_code} ({airport_name})")
    print(f"   Centrality Score: {score['betweenness']:.6f}")
    print(f"   Total Connections: {raw_degree}\n")



portfolio=bobo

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
draw_hubs_map(G, portfolio, "outputs/betweenness_hubs_map.html", "Pure Beetweeness Centrality")

# Save List
with open('outputs/betweenness_hubs.pkl', 'wb') as file:
    pickle.dump(portfolio, file)
print("\nResults successfully saved to 'outputs/betweenness_hubs.pkl'.")