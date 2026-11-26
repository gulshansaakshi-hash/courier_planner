import heapq

from data import DEPOT, make_graph, make_parcels
from phase2_prioritize import knapsack_table, merge_sort, priority_key

INF = float("inf")


def dijkstra(adj, src):
    # dist[v] = src se v tak ki sabse chhoti doori
    # prev[v] = us raste mein v se pehle kaun sa node tha
    dist = [INF] * len(adj)
    prev = [None] * len(adj)
    dist[src] = 0
    heap = [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)       # sabse paas wala node nikalo
        if d > dist[u]:
            continue                      # purani entry, skip karo
        for v, w in adj[u]:
            if d + w < dist[v]:           # kya u se hoke jaana chhota hai?
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, prev


def path_to(prev, target):
    # prev chain ko peeche se padho, phir ulta kar do
    path = []
    while target is not None:
        path.append(target)
        target = prev[target]
    return path[::-1]


def nearest_neighbour_tour(adj, stops):
    # depot aur har stop se Dijkstra ek baar chalao
    sp = {u: dijkstra(adj, u) for u in [DEPOT] + stops}
    unvisited = set(stops)
    order = [DEPOT]
    total = 0
    cur = DEPOT
    while unvisited:
        # sabse paas wala bacha hua stop chuno
        nxt = min(unvisited, key=lambda v: sp[cur][0][v])
        total += sp[cur][0][nxt]
        order.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    total += sp[cur][0][DEPOT]            # wapas depot
    order.append(DEPOT)
    return order, total


def name(x):
    return "Depot" if x == DEPOT else f"C{x}"


if __name__ == "__main__":
    parcels = make_parcels(12, 8)
    coords, adj = make_graph(8)

    # Phase 2 se selected parcels
    ordered = merge_sort(parcels, priority_key)
    weights = [p.weight for p in ordered]
    values = [p.value for p in ordered]
    _, best, chosen = knapsack_table(weights, values, 30)
    selected = [ordered[i] for i in chosen]
    print("Loaded parcels:", [p.pid for p in selected])

    stops = sorted({p.dest for p in selected})
    print("Stops:", [name(s) for s in stops])

    dist, prev = dijkstra(adj, DEPOT)
    print("\nShortest paths from depot:")
    for v in range(1, len(adj)):
        route = " -> ".join(name(x) for x in path_to(prev, v))
        print(f"  {name(v)}: {dist[v]:.2f} km via {route}")

    order, total = nearest_neighbour_tour(adj, stops)
    print("\nRoute:", " -> ".join(name(x) for x in order))
    print(f"Total distance: {total:.2f} km")