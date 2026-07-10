import pickle
import os
import random
import sys
import copy  # <-- Import deepcopy

from utils.evaluator import *

# Add parent directory to path so we can import from utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.graph_builder import build_airport_graph
from utils.calculator import calculate_centralities
from utils.visualizer import draw_hubs_map
from utils.evaluator import get_coverage, calculate_coverage

# ==========================================
# 1. BUILD GRAPH & LOAD SCORES (Run Once)
# ==========================================
print("Building graph...")
# Rename to G_master to preserve the pristine state
G_master = build_airport_graph('../data/routes.csv', '../data/airports.csv')

score_path = '../data/centrality_scores.pkl'
if os.path.exists(score_path):
    with open(score_path, 'rb') as f:
        centrality = pickle.load(f)
    print("Loaded cached centrality scores.")
else:
    centrality = calculate_centralities(G_master)
    with open(score_path, 'wb') as f:
        pickle.dump(centrality, f)

# Normalize metrics
max_betweenness = max([scores['betweenness'] for scores in centrality.values()]) or 1
max_pagerank = max([scores['pagerank'] for scores in centrality.values()]) or 1

for node, scores in centrality.items():
    norm_bw = scores['betweenness'] / max_betweenness
    norm_pr = scores['pagerank'] / max_pagerank
    scores['composite'] = (norm_bw + norm_pr) / 2

# Create the nested output directory
output_dir = 'outputs/grasp'
os.makedirs(output_dir, exist_ok=True)

# Define how many solutions you want to generate
num_iterations = 25
budget_limit = 20
rcl_size = 3

# ==========================================
# 2. RUN GRASP IN A LOOP
# ==========================================
for run in range(1, num_iterations + 1):
    print(f"\n{'=' * 50}")
    print(f"STARTING GRASP OPTIMIZATION: RUN {run}/{num_iterations}")
    print(f"{'=' * 50}\n")

    # BREAK THE RANDOM SEED CURSE:
    # Resets the seed using system time, overriding any locked seeds from utils
    random.seed()

    # BREAK THE MUTATION CURSE:
    # Create a completely detached clone of the master graph for this specific run
    G = copy.deepcopy(G_master)

    portfolio = []
    covered_nodes = set()

    for i in range(budget_limit):
        candidates = []

        for node in G.nodes():
            if node in portfolio or node not in centrality:
                continue

            potential_coverage = get_coverage(G, node)
            new_coverage = potential_coverage - covered_nodes

            impact_score = centrality[node]['composite'] * len(new_coverage)

            # Only consider nodes that actually add value
            if impact_score > 0:
                candidates.append({
                    'node': node,
                    'score': impact_score,
                    'coverage': new_coverage
                })

        # Sort candidates by impact score in descending order
        candidates.sort(key=lambda x: x['score'], reverse=True)

        # Restrict the candidate list to the top 'rcl_size' airports
        restricted_candidate_list = candidates[:rcl_size]

        if restricted_candidate_list:
            best_choice = random.choice(restricted_candidate_list)

            best_airport = best_choice['node']
            portfolio.append(best_airport)
            covered_nodes.update(best_choice['coverage'])
            airport_name = G.nodes[best_airport].get('name', 'Unknown')

            print(f"Hub {i + 1}: {best_airport} ({airport_name})")
            print(f"  -> New Airports Covered: {len(best_choice['coverage'])}")
            print(f"  -> Total Global Coverage: {len(covered_nodes)}\n")

    print(f"Optimization Complete for Run {run}.")

    # ==========================================
    # 3. EVALUATE, VISUALIZE & SAVE (Per Run)
    # ==========================================
    # Pass deepcopies to evaluators so they cannot poison the mapping functions later
    one_cnt, one_pct, two_cnt, two_pct = calculate_coverage(copy.deepcopy(G), portfolio)

    print("----------------------------------------")
    print(f"NETWORK COVERAGE EVALUATION (RUN {run})")
    print("----------------------------------------")
    print(f"--- 1-Hop Reach (Direct Flights) ---")
    print(f"Total Airports Reached: {one_cnt}")
    print(f"Global Coverage: {one_pct:.2f}%\n")
    print(f"--- 2-Hop Reach (One Layover) ---")
    print(f"Total Airports Reached: {two_cnt}")
    print(f"Global Coverage: {two_pct:.2f}%\n")

    # Routing Efficiency
    avg_unconstrained, avg_constrained, avg_increase = calculate_routing_efficiency(copy.deepcopy(G), portfolio)
    print("----------------------------------------")
    print(f"ROUTING EFFICIENCY (RUN {run})")
    print("----------------------------------------")
    print(f"Average Unconstrained Path: {avg_unconstrained:.2f} flights")
    print(f"Average Hub-Constrained Path: {avg_constrained:.2f} flights")
    print(f"Efficiency Penalty (Delta): +{avg_increase:.2f} flights per trip\n")

    # Resilience Results
    resilience_results = calculate_network_resilience(copy.deepcopy(G), portfolio)
    crit_hub_1 = resilience_results['critical_hub_1']
    crit_name_1 = G.nodes[crit_hub_1].get('name', 'Unknown') if crit_hub_1 else "None"
    crit_hub_2 = resilience_results['critical_hub_2']
    crit_name_2 = G.nodes[crit_hub_2].get('name', 'Unknown') if crit_hub_2 else "None"

    print("----------------------------------------")
    print(f"NETWORK RESILIENCE (RUN {run})")
    print("----------------------------------------")
    print(f"Base 1-Hop Coverage: {resilience_results['base_1_pct']:.2f}%")
    print(
        f"Worst-Case 1-Hop Drop: -{resilience_results['worst_drop_1_pct']:.2f}% (If {crit_hub_1} - {crit_name_1} fails)\n")
    print(f"Base 2-Hop Coverage: {resilience_results['base_2_pct']:.2f}%")
    print(
        f"Worst-Case 2-Hop Drop: -{resilience_results['worst_drop_2_pct']:.2f}% (If {crit_hub_2} - {crit_name_2} fails)\n")

    # Generate Map with run number (Using the untouched run graph G)
    map_filename = os.path.join(output_dir, f"grasp_20_hubs_map_run_{run}.html")
    draw_hubs_map(G, portfolio, map_filename, map_title=f"GRASP Strategy (Run {run})")

    # Save List with run number
    pkl_filename = os.path.join(output_dir, f"grasp_solution_hubs_run_{run}.pkl")
    with open(pkl_filename, 'wb') as file:
        pickle.dump(portfolio, file)

    print(f"Run {run} results successfully saved to {output_dir}.")