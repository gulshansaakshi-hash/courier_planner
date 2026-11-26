import csv
import os
import time

import matplotlib.pyplot as plt

from data import make_graph, make_parcels
from phase2_prioritize import knapsack_table, merge_sort, priority_key
from phase3_route import INF, dijkstra, nearest_neighbour_tour

SIZES = [10, 50, 100, 250, 500, 1000]
CAPACITY = 100


def dijkstra_array(adj, src):
    # purana tarika: har baar poori list scan karke minimum dhundho, O(V^2)
    n = len(adj)
    dist = [INF] * n
    done = [False] * n
    dist[src] = 0
    for _ in range(n):
        u, best = -1, INF
        for i in range(n):
            if not done[i] and dist[i] < best:
                u, best = i, dist[i]
        if u == -1:
            break
        done[u] = True
        for v, w in adj[u]:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


def timed(fn):
    # fn ko chalao aur kitne milliseconds lage wo wapas do
    start = time.perf_counter()
    result = fn()
    return (time.perf_counter() - start) * 1000, result


rows = []
for n in SIZES:
    customers = max(5, int(n * 0.6))
    parcels = make_parcels(n, customers)
    coords, adj = make_graph(customers)

    t_sort, ordered = timed(lambda: merge_sort(parcels, priority_key))
    weights = [p.weight for p in ordered]
    values = [p.value for p in ordered]
    t_knap, (_, best, chosen) = timed(lambda: knapsack_table(weights, values, CAPACITY))
    t_heap, (d1, _) = timed(lambda: dijkstra(adj, 0))
    t_arr, d2 = timed(lambda: dijkstra_array(adj, 0))
    stops = sorted({ordered[i].dest for i in chosen})
    t_tsp, (order, total) = timed(lambda: nearest_neighbour_tour(adj, stops))

    same = all(abs(a - b) < 1e-9 for a, b in zip(d1, d2))
    rows.append({"parcels": n, "merge_sort": t_sort, "knapsack": t_knap,
                 "dijkstra_heap": t_heap, "dijkstra_array": t_arr, "tsp_route": t_tsp})
    print(f"n={n}: loaded={len(chosen)} stops={len(stops)} route={total:.1f} km "
          f"| heap==array: {same}")

print()
cols = ["parcels", "merge_sort", "knapsack", "dijkstra_heap", "dijkstra_array", "tsp_route"]
print("".join(f"{c:<16}" for c in cols))
for r in rows:
    print("".join(f"{r[c]:<16.3f}" for c in cols))

os.makedirs("outputs", exist_ok=True)
with open("outputs/runtime_results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

xs = [r["parcels"] for r in rows]
for c in cols[1:]:
    plt.plot(xs, [max(r[c], 0.001) for r in rows], marker="o", label=c)
plt.xscale("log")
plt.yscale("log")
plt.xlabel("Number of parcels")
plt.ylabel("Time (ms)")
plt.title("Runtime of each step")
plt.legend()
plt.grid(alpha=0.3)
plt.savefig("outputs/runtime_chart.png", dpi=150)
print("\nSaved outputs/runtime_chart.png and outputs/runtime_results.csv")