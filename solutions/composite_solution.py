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
# 1. BUILD GRAPH & LOAD SCORES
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

# Normalize metrics
max_betweenness = max([scores['betweenness'] for scores in centrality.values()]) or 1
max_pagerank = max([scores['pagerank'] for scores in centrality.values()]) or 1

for node, scores in centrality.items():
    norm_bw = scores['betweenness'] / max_betweenness
    norm_pr = scores['pagerank'] / max_pagerank
    scores['composite'] = (norm_bw + norm_pr) / 2

# ==========================================
# 2. RUN GREEDY ALGORITHM
# ==========================================
portfolio = []
covered_nodes = set()
budget_limit = 20

print("\nStarting Greedy Optimization for the 20-Hub Problem...\n")

for i in range(budget_limit):
    best_airport = None
    max_impact_score = -1
    best_new_coverage = set()

    for node in G.nodes():
        if node in portfolio or node not in centrality:
            continue

        potential_coverage = get_coverage(G, node)
        new_coverage = potential_coverage - covered_nodes

        impact_score = centrality[node]['composite'] * len(new_coverage)

        if impact_score > max_impact_score:
            max_impact_score = impact_score
            best_airport = node
            best_new_coverage = new_coverage

    if best_airport is not None:
        portfolio.append(best_airport)
        covered_nodes.update(best_new_coverage)
        airport_name = G.nodes[best_airport].get('name', 'Unknown')

        print(f"Hub {i + 1}: {best_airport} ({airport_name})")
        print(f"  -> New Airports Covered: {len(best_new_coverage)}")
        print(f"  -> Total Global Coverage: {len(covered_nodes)}\n")

print("Optimization Complete.")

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
draw_hubs_map(G, portfolio, "outputs/composite_20_hubs_map.html", map_title="Greedy Composite Strategy")

# Save List
with open('outputs/composite_solution_hubs.pkl', 'wb') as file:
    pickle.dump(portfolio, file)
print("\nResults successfully saved to 'outputs/composite_solution_hubs.pkl'.")