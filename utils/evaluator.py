import networkx as nx
import random

def get_coverage(graph, node) -> set:
    coverage = {node}
    for neighbor in graph.successors(node):
        coverage.add(neighbor)
        for sec_neighbor in graph.successors(neighbor):
            coverage.add(sec_neighbor)
    return coverage

def calculate_coverage(G, hubs_list):
    valid_hubs = [hub for hub in hubs_list if G.has_node(hub)]
    total_airports_in_network = G.number_of_nodes()

    one_hop_coverage = set(valid_hubs)
    for hub in valid_hubs:
        for destination in G.successors(hub):
            one_hop_coverage.add(destination)

    one_hop_count = len(one_hop_coverage)
    one_hop_percentage = (one_hop_count / total_airports_in_network) * 100

    two_hop_coverage = set(one_hop_coverage)
    for node in one_hop_coverage:
        for destination in G.successors(node):
            two_hop_coverage.add(destination)

    two_hop_count = len(two_hop_coverage)
    two_hop_percentage = (two_hop_count / total_airports_in_network) * 100

    return one_hop_count, one_hop_percentage, two_hop_count, two_hop_percentage


def calculate_routing_efficiency(G, hubs_list, sample_size=1000, seed=42):
    """
    Calculates the average unconstrained shortest path vs constrained shortest path
    (must pass through at least one hub) for a random sample of airport pairs.
    """
    random.seed(seed)
    valid_hubs = [hub for hub in hubs_list if G.has_node(hub)]
    nodes = list(G.nodes())

    paths_from_hubs = {}
    paths_to_hubs = {}

    # Precompute paths from and to hubs to optimize performance
    for hub in valid_hubs:
        paths_from_hubs[hub] = nx.single_source_shortest_path_length(G, hub)

    # Reverse the graph to easily find shortest paths TO the hubs
    G_rev = G.reverse(copy=False)
    for hub in valid_hubs:
        paths_to_hubs[hub] = nx.single_source_shortest_path_length(G_rev, hub)

    unconstrained_lengths = []
    constrained_lengths = []
    valid_pairs = 0
    attempts = 0

    # Sample random pairs until we have 1000 valid pairs (pairs that actually have a route)
    while valid_pairs < sample_size and attempts < sample_size * 10:
        attempts += 1
        source, target = random.sample(nodes, 2)

        # 1. Unconstrained Path Length
        try:
            unconstrained_len = nx.shortest_path_length(G, source, target)
        except nx.NetworkXNoPath:
            continue  # If there's no path at all, skip this pair

        # 2. Constrained Path Length (Must go through a hub)
        best_constrained_len = float('inf')
        for hub in valid_hubs:
            if source in paths_to_hubs[hub] and target in paths_from_hubs[hub]:
                dist = paths_to_hubs[hub][source] + paths_from_hubs[hub][target]
                if dist < best_constrained_len:
                    best_constrained_len = dist

        # Only count pairs where a constrained path is actually possible
        if best_constrained_len != float('inf'):
            unconstrained_lengths.append(unconstrained_len)
            constrained_lengths.append(best_constrained_len)
            valid_pairs += 1

    if valid_pairs == 0:
        return 0.0, 0.0, 0.0

    avg_unconstrained = sum(unconstrained_lengths) / valid_pairs
    avg_constrained = sum(constrained_lengths) / valid_pairs
    avg_increase = avg_constrained - avg_unconstrained

    return avg_unconstrained, avg_constrained, avg_increase


def calculate_network_resilience(G, hubs_list):
    """
    Evaluates fault tolerance by systematically removing each hub one by one,
    recalculating coverage, and finding the single point of failure that
    causes the maximum drop in global reach.
    """
    # 1. Get the baseline coverage with all 20 hubs
    base_1_cnt, base_1_pct, base_2_cnt, base_2_pct = calculate_coverage(G, hubs_list)

    worst_drop_1_pct = 0.0
    worst_drop_2_pct = 0.0
    critical_hub_1 = None
    critical_hub_2 = None

    # 2. Systematically test the removal of each hub
    for hub in hubs_list:
        # Create a temporary portfolio of 19 hubs
        reduced_portfolio = [h for h in hubs_list if h != hub]

        # Recalculate coverage for the remaining 19 hubs
        r_1_cnt, r_1_pct, r_2_cnt, r_2_pct = calculate_coverage(G, reduced_portfolio)

        # Calculate the absolute percentage drop
        drop_1 = base_1_pct - r_1_pct
        drop_2 = base_2_pct - r_2_pct

        # Track the worst-case scenario for 1-hop reach
        if drop_1 > worst_drop_1_pct:
            worst_drop_1_pct = drop_1
            critical_hub_1 = hub

        # Track the worst-case scenario for 2-hop reach
        if drop_2 > worst_drop_2_pct:
            worst_drop_2_pct = drop_2
            critical_hub_2 = hub

    return {
        'base_1_pct': base_1_pct,
        'base_2_pct': base_2_pct,
        'worst_drop_1_pct': worst_drop_1_pct,
        'worst_drop_2_pct': worst_drop_2_pct,
        'critical_hub_1': critical_hub_1,
        'critical_hub_2': critical_hub_2
    }


def calculate_weighted_coverage(G, hubs_list, weight_attribute='economic_weight'):
    valid_hubs = [hub for hub in hubs_list if G.has_node(hub)]

    # 1-Hop Coverage
    one_hop_coverage = set(valid_hubs)
    for hub in valid_hubs:
        for destination in G.successors(hub):
            one_hop_coverage.add(destination)

    # 2-Hop Coverage
    two_hop_coverage = set(one_hop_coverage)
    for node in one_hop_coverage:
        for destination in G.successors(node):
            two_hop_coverage.add(destination)

    # Calculate Total Network Economic Value
    total_network_weight = sum(G.nodes[n].get(weight_attribute, 0) for n in G.nodes())

    if total_network_weight == 0:
        return 0, 0.0, 0, 0.0

    # Calculate captured value
    one_hop_weight = sum(G.nodes[n].get(weight_attribute, 0) for n in one_hop_coverage)
    one_hop_pct = (one_hop_weight / total_network_weight) * 100

    two_hop_weight = sum(G.nodes[n].get(weight_attribute, 0) for n in two_hop_coverage)
    two_hop_pct = (two_hop_weight / total_network_weight) * 100

    return one_hop_weight, one_hop_pct, two_hop_weight, two_hop_pct