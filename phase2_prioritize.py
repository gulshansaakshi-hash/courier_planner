from data import make_parcels


def merge_sort(items, key):
    # 1 ya 0 item ho toh pehle se sorted hai
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)    # aadhe ko sort karo
    right = merge_sort(items[mid:], key)   # baaki aadhe ko sort karo
    merged = []
    i = j = 0
    # dono sorted list ko jodo (jo chhota ho wo pehle)
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def priority_key(p):
    # pehle deadline (kam wala pehle), barabar ho toh zyada priority pehle
    return (p.deadline, -p.value)


def knapsack_table(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wt, val = weights[i - 1], values[i - 1]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]                  # parcel chhodo
            if wt <= w and dp[i - 1][w - wt] + val > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wt] + val   # parcel lo
    # peeche chalke dekho kaunse parcels liye gaye
    chosen = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= weights[i - 1]
    chosen.reverse()
    return dp, dp[n][capacity], chosen


if __name__ == "__main__":
    parcels = make_parcels(12, 8)
    ordered = merge_sort(parcels, priority_key)
    print("Sorted parcels:")
    for p in ordered:
        print(p)

    weights = [p.weight for p in ordered]
    values = [p.value for p in ordered]
    dp, best, chosen = knapsack_table(weights, values, 30)
    print("\nBest priority value:", best)
    print("Selected parcels:", [ordered[i].pid for i in chosen])
    print("Total weight:", sum(ordered[i].weight for i in chosen), "/ 30 kg")