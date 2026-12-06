"""Characters: point-buy validation, random runners, and printable sheets."""
import html, random
from . import rules as R


def blank(name, role, handle=""):
    stats = {s: R.STAT_MIN for s in R.STATS}
    sk = {s: R.BASIC_SKILL_LEVEL for s in R.BASIC}
    return build({"name": name, "handle": handle, "role": role, "stats": stats, "skills": sk,
                  "role_rank": R.ROLE_RANK_START, "cyberware": [], "gear": [], "notes": ""})


def build(c):
    d = R.derived(c["stats"])
    c.update(hp=d["hp"], max_hp=d["hp"], humanity=d["humanity"], max_humanity=d["humanity"], derived=d)
    return c


def problems(c):
    out = []
    pts = sum(c["stats"].values())
    if pts > R.STAT_POINTS:
        out.append(f"STATs use {pts} points; limit is {R.STAT_POINTS}")
    for s, v in c["stats"].items():
        if not R.STAT_MIN <= v <= R.STAT_MAX:
            out.append(f"{s} {v} outside {R.STAT_MIN}-{R.STAT_MAX}")
    spent = sum(max(0, v - (R.BASIC_SKILL_LEVEL if k in R.BASIC else 0)) for k, v in c["skills"].items())
    if spent > R.SKILL_POINTS:
        out.append(f"Skills spend {spent} points beyond basics; limit is {R.SKILL_POINTS}")
    for k, v in c["skills"].items():
        if v > R.SKILL_MAX_AT_CREATION:
            out.append(f"{k} {v} above creation max {R.SKILL_MAX_AT_CREATION}")
    return out


def random_runner(name, role, rng=random):
    _, fav, fav_skills = R.ROLES[role]
    stats = {s: R.STAT_MIN for s in R.STATS}
    left = R.STAT_POINTS - sum(stats.values())
    order = fav * 3 + R.STATS
    while left > 0:
        s = rng.choice(order)
        if stats[s] < R.STAT_MAX:
            stats[s] += 1
            left -= 1
    sk = {s: R.BASIC_SKILL_LEVEL for s in R.BASIC}
    left = R.SKILL_POINTS
    pool = fav_skills * 3 + list(R.SKILLS)
    guard = 0
    while left > 0 and guard < 5000:
        guard += 1
        s = rng.choice(pool)
        if sk.get(s, 0) < R.SKILL_MAX_AT_CREATION:
            sk[s] = sk.get(s, 0) + 1
            left -= 1
    c = {"name": name, "handle": "", "role": role, "stats": stats, "skills": sk,
         "role_rank": R.ROLE_RANK_START, "cyberware": [], "gear": [], "notes": ""}
    return build(c)


def skill_total(c, skill):
    return c["stats"][R.SKILLS[skill]] + c["skills"].get(skill, 0) if skill in R.SKILLS else c["skills"].get(skill, 0)


def markdown(c):
    ability = R.ROLES[c["role"]][0]
    d = c["derived"]
    o = [f"# {c['name']}" + (f' "{c["handle"]}"' if c["handle"] else ""), "",
         f"**Role:** {c['role']} (rank {c['role_rank']}, {ability})", "",
         "| " + " | ".join(R.STATS) + " |", "|" + "---|" * len(R.STATS),
         "| " + " | ".join(str(c["stats"][s]) for s in R.STATS) + " |", "",
         f"**HP** {c['hp']}/{c['max_hp']} · **Seriously wounded at** {d['seriously_wounded']} · **Death save** {d['death_save']} · "
         f"**Humanity** {c['humanity']}/{c['max_humanity']} · **Run** {d['run']} m · **Leap** {d['leap']} m", "",
         "## Skills", "", "| Skill | STAT | Lvl | Roll bonus |", "|---|---|---|---|"]
    for k, v in sorted(c["skills"].items(), key=lambda kv: (-kv[1], kv[0])):
        if v:
            o.append(f"| {k} | {R.SKILLS.get(k, '-')} | {v} | +{skill_total(c, k)} |")
    for title, key in (("Cyberware", "cyberware"), ("Gear", "gear")):
        o += ["", f"## {title}", ""] + ([f"- {x}" for x in c[key]] or ["- (none)"])
    if c["notes"]:
        o += ["", "## Notes", "", c["notes"]]
    return "\n".join(o) + "\n"


def page(c):
    e = html.escape
    rows = "".join(f"<tr><td>{e(k)}</td><td>{R.SKILLS.get(k, '-')}</td><td>{v}</td><td>+{skill_total(c, k)}</td></tr>"
                   for k, v in sorted(c["skills"].items(), key=lambda kv: (-kv[1], kv[0])) if v)
    stats = "".join(f"<div><b>{s}</b><span>{c['stats'][s]}</span></div>" for s in R.STATS)
    d = c["derived"]
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs) or "<li>(none)</li>"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(c['name'])}</title>
<style>body{{font:15px system-ui,sans-serif;background:#0b0b12;color:#e8e8f0;max-width:760px;margin:0 auto;padding:16px}}
h1{{color:#f0e03a;margin:0}}.sub{{color:#3ad6f0}}.stats{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:14px 0}}
.stats div{{background:#161625;border:1px solid #2a2a44;border-radius:6px;text-align:center;padding:6px}}.stats b{{display:block;color:#f03a8c;font-size:12px}}.stats span{{font-size:22px}}
table{{width:100%;border-collapse:collapse}}td,th{{border-bottom:1px solid #2a2a44;padding:4px 8px;text-align:left}}.vit{{background:#161625;padding:8px 12px;border-radius:6px}}
@media print{{body{{background:#fff;color:#000}}.stats div,.vit{{background:#fff;border-color:#999}}}}</style></head><body>
<h1>{e(c['name'])}</h1><div class="sub">{e(c['role'])} · rank {c['role_rank']} · {e(R.ROLES[c['role']][0])}{' · "' + e(c['handle']) + '"' if c['handle'] else ''}</div>
<div class="stats">{stats}</div>
<p class="vit">HP {c['hp']}/{c['max_hp']} · Seriously wounded at {d['seriously_wounded']} · Death save {d['death_save']} · Humanity {c['humanity']}/{c['max_humanity']} · Run {d['run']} m · Leap {d['leap']} m</p>
<h2>Skills</h2><table><tr><th>Skill</th><th>STAT</th><th>Lvl</th><th>Bonus</th></tr>{rows}</table>
<h2>Cyberware</h2><ul>{li(c['cyberware'])}</ul><h2>Gear</h2><ul>{li(c['gear'])}</ul><p>{e(c['notes'])}</p></body></html>"""
