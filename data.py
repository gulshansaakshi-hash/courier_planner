import math
import random
from dataclasses import dataclass

DEPOT = 0
MAP_SIZE = 30.0


@dataclass
class Parcel:
    pid: str
    weight: int
    value: int
    deadline: float
    dest: int


def make_parcels(n, num_customers, seed=42, max_weight=15):
    rng = random.Random(seed)
    return [
        Parcel(
            pid=f"P{str(i + 1).zfill(2)}",
            weight=rng.randint(2, max_weight),
            value=rng.randint(1, 10),
            deadline=round(rng.uniform(1.0, 8.0), 1),
            dest=rng.randint(1, num_customers),
        )
        for i in range(n)
    ]


def make_graph(num_customers, seed=7, k=3):
    rng = random.Random(seed)
    n = num_customers + 1
    coords = [(MAP_SIZE / 2, MAP_SIZE / 2)] + [
        (rng.uniform(0, MAP_SIZE), rng.uniform(0, MAP_SIZE))
        for _ in range(num_customers)
    ]

    def dist(a, b):
        return math.hypot(coords[a][0] - coords[b][0], coords[a][1] - coords[b][1])

    edges = {}

    def add(a, b):
        key = (min(a, b), max(a, b))
        if a != b and key not in edges:
            edges[key] = round(dist(a, b) * rng.uniform(1.0, 1.3), 2)

    # har node ko apne k nearest neighbours se jodo
    for u in range(n):
        near = sorted((v for v in range(n) if v != u), key=lambda v: dist(u, v))[:k]
        for v in near:
            add(u, v)

    # chain: graph hamesha connected rahe
    order = sorted(range(n), key=lambda i: (round(coords[i][0] / 10), coords[i][1]))
    for a, b in zip(order, order[1:]):
        add(a, b)

    adj = [[] for _ in range(n)]
    for (a, b), w in edges.items():
        adj[a].append((b, w))
        adj[b].append((a, w))
    return coords, adj