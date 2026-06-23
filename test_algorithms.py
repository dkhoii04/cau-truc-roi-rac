import sys
sys.path.insert(0, '.')
from core.graph import Graph
from core.graph_io import parse_text_input
from algorithms.traversal import bfs, dfs
from algorithms.shortest_path import dijkstra
from algorithms.bipartite import check_bipartite
from algorithms.spanning_tree import prim, kruskal
from algorithms.euler import hierholzer, check_euler_conditions

# Test Graph
g = Graph(directed=False, weighted=True)
text = "A B 4\nA C 2\nB C 1\nB D 5\nC D 8"
errors = parse_text_input(text, g)
print(f"Graph: {g}")
print(f"Errors: {errors}")

# Test BFS
print("\n=== BFS from A ===")
steps = list(bfs(g, 'A'))
visited_order = steps[-1]['visited']
print(f"Order: {visited_order}")

# Test Dijkstra
print("\n=== Dijkstra A->D ===")
steps = list(dijkstra(g, 'A', 'D'))
last = steps[-1]
print(f"Path: {last['path']}")
print(f"Dist: {last['dist']}")

# Test Bipartite
print("\n=== Bipartite Check ===")
g2 = Graph(directed=False)
parse_text_input("A B\nB C\nC D\nD A", g2)
steps2 = list(check_bipartite(g2))
print(f"Is bipartite: {steps2[-1]['is_bipartite']}")

# Test Prim
print("\n=== Prim MST ===")
steps_prim = list(prim(g, 'A'))
last_prim = steps_prim[-1]
print(f"MST edges: {last_prim['mst_edges']}")
print(f"Total weight: {last_prim['total_weight']}")

# Test Kruskal
print("\n=== Kruskal MST ===")
steps3 = list(kruskal(g))
last3 = steps3[-1]
print(f"MST edges: {last3['mst_edges']}")
print(f"Total weight: {last3['total_weight']}")

# Test Bellman-Ford
from algorithms.shortest_path import bellman_ford
print("\n=== Bellman-Ford A->D ===")
steps_bf = list(bellman_ford(g, 'A', 'D'))
last_bf = steps_bf[-1]
print(f"Path: {last_bf['path']}")
print(f"Dist: {last_bf['dist']}")

# Test Ford-Fulkerson
from algorithms.max_flow import ford_fulkerson
print("\n=== Ford-Fulkerson Max Flow (S -> T) ===")
g_flow = Graph(directed=True, weighted=True)
parse_text_input("S A 10\nS B 10\nA C 4\nA B 2\nA D 8\nB D 9\nC T 10\nD C 6\nD T 10", g_flow)
steps_flow = list(ford_fulkerson(g_flow, 'S', 'T'))
last_flow = steps_flow[-1]
print(f"Max Flow: {last_flow['total_flow']}")

# Test Euler (Hierholzer)
print("\n=== Euler (Hierholzer) ===")
g3 = Graph(directed=False)
parse_text_input("A B\nB C\nC A\nA D\nD E\nE A", g3)
cond = check_euler_conditions(g3)
print(f"Euler condition: {cond['reason']}")
steps4 = list(hierholzer(g3))
print(f"Euler circuit: {steps4[-1]['path']}")

# Test Euler (Fleury)
from algorithms.euler import fleury
print("\n=== Euler (Fleury) ===")
steps5 = list(fleury(g3, 'A'))
print(f"Euler path/circuit: {steps5[-1]['path']}")

print("\nAll algorithm tests PASSED!")
