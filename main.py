import os

import matplotlib.pyplot as plt

from data import DEPOT, make_graph, make_parcels
from phase2_prioritize import knapsack_table, merge_sort, priority_key
from phase3_route import dijkstra, nearest_neighbour_tour, path_to

CAPACITY = 30
os.makedirs("outputs", exist_ok=True)
lines = []


def out(text=""):
    # screen pe bhi dikhao aur file ke liye bhi yaad rakho
    print(text)
    lines.append(text)


def name(x):
    return "Depot" if x == DEPOT else f"C{x}"


# ---------- Phase 1: data ----------
parcels = make_parcels(12, 8)
coords, adj = make_graph(8)
out("PHASE 1: DATA")
out(f"{'Parcel':<8}{'Weight':<8}{'Priority':<10}{'Deadline':<10}Dest")
for p in parcels:
    out(f"{p.pid:<8}{p.weight:<8}{p.value:<10}{p.deadline:<10}C{p.dest}")

# ---------- Phase 2: sort + knapsack ----------
ordered = merge_sort(parcels, priority_key)
out("\nPHASE 2: SORTED BY DEADLINE")
for r, p in enumerate(ordered, 1):
    out(f"{r:>2}. {p.pid}  deadline={p.deadline}  priority={p.value}  weight={p.weight}")

weights = [p.weight for p in ordered]
values = [p.value for p in ordered]
dp, best, chosen = knapsack_table(weights, values, CAPACITY)
selected = [ordered[i] for i in chosen]
out(f"\nKnapsack (capacity {CAPACITY} kg): best priority = {best}")
out("Loaded: " + ", ".join(p.pid for p in selected))
out(f"Total weight: {sum(p.weight for p in selected)} / {CAPACITY} kg")

# ---------- Phase 3: Dijkstra + route ----------
out("\nPHASE 3: ROUTE")
dist, prev = dijkstra(adj, DEPOT)
for v in range(1, len(adj)):
    path = " -> ".join(name(x) for x in path_to(prev, v))
    out(f"  {name(v)}: {dist[v]:.2f} km via {path}")

stops = sorted({p.dest for p in selected})
order, total = nearest_neighbour_tour(adj, stops)
out("\nRoute: " + " -> ".join(name(x) for x in order))
out(f"Total distance: {total:.2f} km")

# ---------- route map ----------
full_path = [DEPOT]
for a, b in zip(order, order[1:]):
    _, pv = dijkstra(adj, a)
    full_path += path_to(pv, b)[1:]

plt.figure(figsize=(7, 6))
for u in range(len(adj)):
    for v, _ in adj[u]:
        if u < v:
            plt.plot([coords[u][0], coords[v][0]], [coords[u][1], coords[v][1]],
                     color="lightgray", zorder=1)
for a, b in zip(full_path, full_path[1:]):
    plt.plot([coords[a][0], coords[b][0]], [coords[a][1], coords[b][1]],
             color="blue", linewidth=2.5, zorder=2)
for i, (x, y) in enumerate(coords):
    color = "red" if i == DEPOT else ("green" if i in stops else "gray")
    plt.scatter(x, y, color=color, s=100, zorder=3)
    plt.annotate(name(i), (x, y), xytext=(5, 5), textcoords="offset points")
plt.title("Delivery route (blue). Green = stops with parcels")
plt.xlabel("km")
plt.ylabel("km")
plt.savefig("outputs/route_map.png", dpi=150)
out("\nSaved outputs/route_map.png")

with open("outputs/output_trace.txt", "w") as f:
    f.write("\n".join(lines))
print("Saved outputs/output_trace.txt")