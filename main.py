# 0/1 Knapsack Blitz -- exact solver, Python 3.13 stdlib only.
# Reads the batch from /input/<id>.in, writes answers to /output/<id>.out.
# Per case picks the cheapest exact method the case's bound allows:
#   * every usable item fits  -> sum of values
#   * DP over capacities       (n*W small)
#   * DP over values           (n*total_value small)
#   * meet in the middle       (n <= 30)
# Note: no dominance pruning -- in 0/1 knapsack a "dominated" item can
# still belong to the optimum together with its dominator.
import os
from bisect import bisect_right

INF = 1 << 62


def dp_cap(items, W):
    dp = [0] * (W + 1)
    if W > 2000:
        for w, v in items:
            old = dp[:W + 1 - w]
            dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], old)]
    else:
        for w, v in items:
            for c in range(W, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
    return dp[W]


def dp_val(items, V, W):
    dp = [INF] * (V + 1)
    dp[0] = 0
    if V > 2000:
        for w, v in items:
            old = dp[:V + 1 - v]
            dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], old)]
    else:
        for w, v in items:
            for vv in range(V, v - 1, -1):
                nw = dp[vv - v] + w
                if nw < dp[vv]:
                    dp[vv] = nw
    for vv in range(V, -1, -1):
        if dp[vv] <= W:
            return vv
    return 0


def mitm(items, W):
    n = len(items)
    h = n // 2
    left = [(0, 0)]
    for w, v in items[:h]:
        left += [(pw + w, pv + v) for pw, pv in left if pw + w <= W]
    right = [(0, 0)]
    for w, v in items[h:]:
        right += [(pw + w, pv + v) for pw, pv in right if pw + w <= W]
    right.sort()
    rw = []
    rv = []
    mv = -1
    for w, v in right:
        if v > mv:
            mv = v
            rw.append(w)
            rv.append(v)
    best = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def frontier(items, W):
    # Universal exact fallback: keep the Pareto frontier of (weight, value)
    # pairs no other achievable pair beats. Always correct; used only if a
    # case met none of the three costed bounds (the brief says that cannot
    # happen, but never allocate a W-sized array on that assumption).
    pairs = [(0, 0)]
    for w, v in items:
        new = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
        merged = sorted(pairs + new)
        pruned = []
        mv = -1
        for pw, pv in merged:
            if pv > mv:
                mv = pv
                pruned.append((pw, pv))
        pairs = pruned
    return pairs[-1][1] if pairs else 0


def solve_case(nums, idx, n0, W):
    # Parse n0 items starting at nums[idx]; return (answer, new idx).
    usable = []
    tw = 0
    tv = 0
    for _ in range(n0):
        w = nums[idx]
        v = nums[idx + 1]
        idx += 2
        if w <= W and v > 0:
            usable.append((w, v))
            tw += w
            tv += v
    n = len(usable)
    if n == 0:
        return 0, idx
    if tw <= W:
        return tv, idx
    if n == 1:
        return usable[0][1], idx
    # Cheapest exact method for this case.
    cap_cost = n * W if W <= 2000000 else INF
    val_cost = n * tv if tv <= 2000000 else INF
    mitm_cost = (1 << (n // 2 + 2)) + (1 << (n - n // 2 + 2)) if n <= 32 else INF
    best = cap_cost
    if val_cost < best:
        best = val_cost
    if mitm_cost < best:
        best = mitm_cost
    if best >= INF:
        return frontier(usable, W), idx
    if mitm_cost == best:
        return mitm(usable, W), idx
    if cap_cost <= val_cost:
        return dp_cap(usable, W), idx
    return dp_val(usable, tv, W), idx


def main():
    names = os.listdir('/input')
    name = None
    for x in names:
        if x.endswith('.in'):
            name = x
            break
    if name is None:
        name = names[0]
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n0 = nums[idx]
        W = nums[idx + 1]
        idx += 2
        ans, idx = solve_case(nums, idx, n0, W)
        out.append(str(ans))
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + name[:-3] + '.out', 'w') as f:
        f.write('\n'.join(out))
        f.write('\n')


main()
