"""0/1 Knapsack Blitz: exact solver, Python 3.13, standard library only.

Reads one batch from <input>/<id>.in (the only file in <input>) and writes
one answer line per case to <output>/<id>.out, where <input> and <output>
are MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when the harness sets them
(the process driver's stand-ins for the mounts) and /input / /output
otherwise.  Standard input is closed and standard output is not read, so
this program does file I/O only.

Method, picked per case (every case meets at least one of the four bounds
in the competition rules, so one of these is always fast):

  * every usable item fits  -> their total value (bound 4);
  * n * W small             -> SWAR DP over capacities: the whole dp row
                               is one big integer, B bits per lane, so one
                               item costs a handful of C-speed bigint ops
                               instead of a W-long Python loop;
  * n * total-value small   -> SWAR DP over values (min weight per value,
                               packed the same way, with a per-lane offset
                               guard so unreachable lanes never borrow);
  * n <= 34, both DPs big   -> meet in the middle;
  * anything else           -> Pareto frontier of (weight, value) pairs
                               (always exact; unreachable under the bounds).

Two extra trims: zero-value items and items heavier than W never help and
are dropped, and when very many items share a small capacity, items of one
weight keep only the best floor(W / w) of them (at most that many can ever
be taken together).

The output file is written mode 0644; /output itself is never chmod'ed.
"""

import os
import sys
from bisect import bisect_right

DP_LIMIT = 2000000          # n * W or n * total-value bound from the rules
SWAR_LANES_MAX = 32768      # biggest packed row we build (lanes)


# ---------------------------------------------------------------- SWAR DP

def _swar_cap(items, W, total_v):
    """Max value with capacity W; items are (weight, value), value > 0.

    dp[w] packed lane-wise into one int, B bits per lane, values < 2**(B-2)
    so the top bit of every lane is a free guard bit for lane-wise max.
    """
    B = total_v.bit_length() + 2
    lanes = W + 1
    full = (1 << (B * lanes)) - 1
    rep = full // ((1 << B) - 1)            # 1 in every lane
    guard = (1 << (B - 1)) * rep            # guard bit of every lane
    expand = (1 << B) - 1
    x = 0
    for w, v in items:
        shifted = (x << (w * B)) & full
        # lanes below w cannot take this item: keep them at 0 in `added`
        # (v * rep alone would put v there).
        added = (shifted + v * rep) & (full ^ ((1 << (w * B)) - 1))
        # lane-wise max(x, added): guard bit of (x|guard)-added is 1
        # exactly where x >= added; spread it to the whole lane.
        m = (((x | guard) - added) & guard) >> (B - 1)
        x = added ^ ((x ^ added) & (m * expand))
    return (x >> (W * B)) & expand


def _swar_val(items, W, total_w):
    """Max value with capacity W via min-weight-per-value SWAR DP.

    P[v] = K - (min weight reaching value v), K = total_w + 1; unreachable
    lanes hold 0.  The per-lane offset guard (1 << HB) keeps the
    subtraction P[v-vi] - w from ever borrowing out of a lane.
    """
    total_v = 0
    for _, v in items:
        total_v += v
    K = total_w + 1
    hb = K.bit_length()
    B = hb + 2
    lanes = total_v + 1
    full = (1 << (B * lanes)) - 1
    rep = full // ((1 << B) - 1)
    off = (1 << hb) * rep                   # offset guard per lane
    guard = (1 << (B - 1)) * rep            # comparison guard per lane
    expand = (1 << B) - 1
    p = K                                   # lane 0 = K, rest 0
    for w, v in items:
        shifted = (p << (v * B)) & full
        t = shifted + off - w * rep
        a = p + off
        m = (((a | guard) - t) & guard) >> (B - 1)
        p = (t ^ ((a ^ t) & (m * expand))) - off
    need = K - W                            # P[v] >= need  <=>  dp[v] <= W
    for v in range(total_v, -1, -1):
        if ((p >> (v * B)) & expand) >= need:
            return v
    return 0


# ------------------------------------------------------- meet in the middle

def _gen_half(part, W):
    sums = [(0, 0)]
    for w, v in part:
        sums += [(sw + w, sv + v) for sw, sv in sums if sw + w <= W]
    sums.sort()
    pruned = []
    best = -1
    for w, v in sums:
        if v > best:
            pruned.append((w, v))
            best = v
    return pruned


def _mitm(items, W):
    half = len(items) // 2
    left = _gen_half(items[:half], W)
    right = _gen_half(items[half:], W)
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


# ---------------------------------------------------------- Pareto fallback

def _pareto(items, W):
    front = [(0, 0)]
    for w, v in items:
        new = [(sw + w, sv + v) for sw, sv in front if sw + w <= W]
        merged = sorted(front + new)
        pruned = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                pruned.append((sw, sv))
                best = sv
        front = pruned
    return front[-1][1] if front else 0


# ---------------------------------------------------------------- per case

def solve_case(items, W):
    usable = []
    tw = 0
    tv = 0
    for w, v in items:
        if w <= W and v > 0:
            usable.append((w, v))
            tw += w
            tv += v
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    if tw <= W:
        return tv
    # Many items, small capacity: per weight, only the best floor(W/w)
    # can ever be taken together.
    if n > 2000 and W < n:
        byw = {}
        for w, v in usable:
            byw.setdefault(w, []).append(v)
        grouped = []
        for w, vs in byw.items():
            vs.sort(reverse=True)
            grouped.extend((w, v) for v in vs[:W // w])
        usable = grouped
        n = len(usable)
        tw = 0
        tv = 0
        for w, v in usable:
            tw += w
            tv += v
        if tw <= W:
            return tv
    cap_ok = n * W <= DP_LIMIT and W <= SWAR_LANES_MAX
    val_ok = n * tv <= DP_LIMIT and tv <= SWAR_LANES_MAX
    if cap_ok and (W <= 8192 or not val_ok):
        return _swar_cap(usable, W, tv)
    if val_ok and (tv <= 8192 or not cap_ok):
        return _swar_val(usable, W, tw)
    if n <= 34:
        return _mitm(usable, W)
    if cap_ok:
        return _swar_cap(usable, W, tv)
    if val_ok:
        return _swar_val(usable, W, tw)
    return _pareto(usable, W)


# --------------------------------------------------------------------- main

def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_path = None
    out_path = None
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if not names:
        # No batch file mounted: fail loudly instead of guessing.  (The
        # grader always mounts exactly one <input>/<id>.in; standard input
        # is closed there, so reading it would block or yield nothing.)
        try:
            names = sorted(os.listdir(in_dir))
        except OSError:
            names = []
    if names:
        in_path = os.path.join(in_dir, names[0])
        with open(in_path, "rb") as fh:
            data = fh.read()
        stem = names[0][:-3] if names[0].endswith(".in") else names[0]
        out_path = os.path.join(out_dir, stem + ".out")
    else:
        sys.stderr.write("main.py: no input file in %s\n" % in_dir)
        raise SystemExit(2)
    nums = list(map(int, data.split()))
    out = []
    if nums:
        t = nums[0]
        i = 1
        for _ in range(t):
            n = nums[i]
            w_cap = nums[i + 1]
            i += 2
            items = []
            for _ in range(n):
                items.append((nums[i], nums[i + 1]))
                i += 2
            out.append(str(solve_case(items, w_cap)))
    blob = ("\n".join(out) + "\n").encode() if out else b""
    with open(out_path, "wb") as fh:
        fh.write(blob)
    try:
        os.chmod(out_path, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
