"""d10 checks in the usual 'stat + skill + d10 vs difficulty' style."""
import random


def d10(rng=random):
    return rng.randint(1, 10)


def check(stat, skill, mod=0, dv=None, rng=random):
    """Roll d10 + stat + skill + mod. A natural 10 explodes upward (adds another
    d10); a natural 1 fumbles downward (subtracts another d10)."""
    first = d10(rng)
    extra = 0
    tag = ""
    if first == 10:
        extra, tag = d10(rng), "CRIT"
    elif first == 1:
        extra, tag = -d10(rng), "FUMBLE"
    total = first + extra + stat + skill + mod
    out = {"die": first, "extra": extra, "tag": tag, "total": total, "dv": dv}
    if dv is not None:
        out["success"] = total > dv
        out["margin"] = total - dv
    return out


def fmt(r):
    s = f"d10={r['die']}"
    if r["tag"]:
        s += f" ({r['tag']} {r['extra']:+d})"
    s += f" -> total {r['total']}"
    if r["dv"] is not None:
        s += f" vs DV {r['dv']}: " + ("SUCCESS" if r["success"] else "FAIL") + f" by {abs(r['margin'])}"
    return s
