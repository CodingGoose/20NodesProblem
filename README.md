# Global Aviation Network Optimization: The 20-Hub Problem

This repository contains a network science and operations research pipeline designed to solve a variation of the Maximum Coverage (Set Cover) problem on a scale-free global aviation network. The objective is to identify a portfolio of exactly 20 airport hubs that maximizes global connectivity and economic reach.

## Project Architecture

The project is structured to compare baseline mathematical theories against advanced heuristic and meta-heuristic optimization algorithms.

### Directory Structure

```text
├── data/
│   ├── routes.csv                 # Open flight routes (edges)
│   ├── airports.csv               # Airport coordinates and IATA codes (nodes)
│   ├── busiestAirports.csv        # Annual passenger throughput data
│   └── gdp.csv                    # National GDP data
├── utils/
│   ├── graph_builder.py           # NetworkX DiGraph initialization
│   ├── calculator.py              # Centrality calculations (Degree, PageRank, Betweenness)
│   ├── visualizer.py              # Folium map generation for hub visualization
│   └── evaluator.py               # Metric calculations (Coverage, Resilience, Efficiency)
├── solutions/
│   ├── degree_solution.py         # Naive Baseline 1
│   ├── page_rank_solution.py      # Naive Baseline 2
│   ├── betweenness_solution.py    # Naive Baseline 3
│   ├── penalized_betweenness.py   # Spatial Heuristic (Haversine distance penalty)
│   ├── composite_solution.py      # Topological Heuristic (Dynamic coverage + Set Cover)
│   ├── grasp_solution.py          # Meta-Heuristic (GRASP to escape local minima)
│   └── economic_impact_test.py    # Business validation using external GDP/Traffic data
└── outputs/                       # Generated maps (.html) and portfolio lists (.pkl)
```

Methodology
1. The Control Group (Naive Baselines)
The scripts degree_solution.py, page_rank_solution.py, and betweenness_solution.py rank nodes purely by their static centrality scores. These serve as the mathematical baseline, demonstrating the "echo chamber" effect where pure centralities fail due to extreme geographic redundancy and overlapping coverage sets.


2. Heuristic Optimization
To solve the redundancy issue inherent in pure centrality routing, two heuristic approaches are implemented:

    Penalized Betweenness: Applies a spatial constraint. Nodes within a specific geographic radius of an already selected hub have their scores mathematically slashed.

    Composite Greedy Algorithm: Applies a topological constraint. Evaluates a composite score (Betweenness + PageRank) multiplied by the dynamic volume of new, unreached nodes an airport adds to the existing coverage map.


3. Meta-Heuristic Search (Randomized Greedy)
Because deterministic greedy algorithms are prone to getting trapped in local minima, randomized_greedy_solution.py implements a Greedy Randomized Adaptive Search Procedure. By selecting randomly from a Restricted Candidate List (RCL) of the top available hubs during each iteration, the algorithm explores alternative topological paths to find a mathematically superior portfolio.

Evaluation Metrics
The optimization algorithms are validated against four distinct metrics via utils/evaluator.py:

Global Coverage (1-Hop vs 2-Hop): Measures the absolute percentage of the global network reachable via direct flights or exactly one layover.

Routing Efficiency: Compares the unconstrained shortest path between 1,000 random global airport pairs against a constrained path forced through the 20-hub portfolio.

Network Resilience (Fault Tolerance): Systematically removes each hub from the final portfolio to identify the single point of failure that causes the most catastrophic drop in global coverage.

Weighted Economic Impact: Maps external socio-economic data (National GDP × Passenger Throughput) to the graph vertices, shifting the objective function from maximizing pure node count to maximizing the capture of global economic gravity. Missing passenger data is imputed using network topology (passengers-per-degree ratios).

Installation & Usage
Requirements:

Python 3.8+

networkx, pandas, folium, numpy

Execution:

Place the required .csv datasets into the /data directory.

Run any baseline or heuristic solution from the root directory to generate the 20-hub portfolio and view the topological evaluation:
```text
Bash

python solutions/degree_solution.py
```
To run the advanced meta-heuristic or economic validation:
```text
Bash

python solutions/randomized_greedy_solution.py
```
python solutions/economic_impact_test.py