from solutions.economic_impact_test import *


if __name__ == "__main__":
    print("Building base graph...")
    G = build_airport_graph('data/routes.csv', 'data/airports.csv')

    G = prepare_economic_graph(
        G,
        busiest_csv='data/busiestAirports.csv',
        gdp_csv='data/gdp.csv',
        airports_csv='data/airports.csv'
    )

    for i in range(1,26):
        with open(f"solutions/outputs/grasp/grasp_solution_hubs_run_{i}.pkl", "rb") as file:
            portfolio=pickle.load(file)

        print("\nCalculating Weighted Economic Coverage...")
        one_wt, one_pct, two_wt, two_pct = calculate_weighted_coverage(G, portfolio)

        print("========================================")
        print(f"WEIGHTED ECONOMIC IMPACT TEST (RUN {i})")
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