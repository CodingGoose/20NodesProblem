import networkx as nx

def calculate_centralities(G):
    print("Calculating Degree Centrality...")
    degree_scores = nx.degree_centrality(G)

    print("Calculating PageRank Centrality...")
    pagerank_scores = nx.pagerank(G)

    print("Calculating Betweenness Centrality... (This might take 1 to 3 minutes!)")
    betweenness_scores = nx.betweenness_centrality(G)

    centrality_scores = {
        node : {
            'degree': degree_scores.get(node, 0),
            'pagerank': pagerank_scores.get(node, 0),
            'betweenness': betweenness_scores.get(node, 0)
        }
        for node in G.nodes()
    }
    return centrality_scores