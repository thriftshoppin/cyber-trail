"""Board (terminal), Markdown, and self-contained HTML views of a campaign."""
import html, textwrap

STATUS_MARK = {"planned": "○", "ready": "◐", "played": "●"}


def scenes_by_act(c):
    acts = {a["id"]: a for a in c["acts"]}
    for s in c["scenes"]:
        acts.setdefault(s["act"], {"id": s["act"], "title": f"Act {s['act']}", "summary": ""})
    return [(acts[k], [s for s in c["scenes"] if s["act"] == k]) for k in sorted(acts)]


def bar(n):
    return "█" * n + "░" * (10 - n)


def board(c, width=34):
    cols = scenes_by_act(c)
    if not cols:
        return "(no scenes yet: add an act and some scenes)"
    cells = []
    for act, scenes in cols:
        lines = [f"ACT {act['id']}: {act['title']}".upper()[:width], "═" * width]
        for s in scenes:
            lines += ["┌" + "─" * (width - 2) + "┐"]
            head = f"{STATUS_MARK.get(s['status'], '○')} #{s['id']} {s['title']}"
            for t in textwrap.wrap(head, width - 4) or [""]:
                lines.append(f"│ {t:<{width - 4}} │")
            lines.append(f"│ {('@ ' + s['location'])[:width - 4]:<{width - 4}} │")
            lines.append(f"│ {bar(s['tension'])} {s['tension']:>2}/10{'':<{width - 4 - 16}} │")
            lines.append("└" + "─" * (width - 2) + "┘")
        cells.append(lines)
    h = max(len(x) for x in cells)
    return "\n".join("  ".join((col[i] if i < len(col) else "").ljust(width) for col in cells) for i in range(h)).rstrip()


def markdown(c, players=False):
    o = [f"# {c['name']}", ""]
    if c["premise"]:
        o += [f"**Premise:** {c['premise']}", ""]
    if c["tone"]:
        o += [f"**Tone:** {c['tone']}", ""]
    for act, scenes in scenes_by_act(c):
        o += [f"## Act {act['id']}: {act['title']}", "", act.get("summary", ""), ""]
        for s in scenes:
            o += [f"### Scene {s['id']}: {s['title']}  `{s['status']}`  tension {s['tension']}/10", ""]
            o += [f"- **Location:** {s['location']}", f"- **Goal:** {s['goal']}"]
            if s["npcs"]: o.append("- **NPCs:** " + ", ".join(s["npcs"]))
            if s["threads"]: o.append("- **Threads:** " + ", ".join(s["threads"]))
            if s["beats"] and not players:
                o += ["- **Beats:**"] + [f"  {i}. {b}" for i, b in enumerate(s["beats"], 1)]
            if s["notes"] and not players: o.append(f"- **GM notes:** {s['notes']}")
            o.append("")
    for title, key, fields in [("NPCs", "npcs", ["role", "faction", "want", "secret", "notes"]),
                               ("Factions", "factions", ["goal", "heat", "notes"]),
                               ("Locations", "locations", ["vibe", "notes"]),
                               ("Threads", "threads", ["status", "clue"])]:
        if c[key]:
            o += [f"## {title}", ""]
            for i in c[key]:
                name = i.get("name", "")
                hide = ("secret", "notes", "heat", "clue") if players else ()
                o.append(f"- **{name}**" + "".join(f" · {f}: {i[f]}" for f in fields if f not in hide and i.get(f) not in ("", 0, None)))
            o.append("")
    return "\n".join(o)


def page(c):
    e = html.escape
    cols = []
    for act, scenes in scenes_by_act(c):
        cards = ""
        for s in scenes:
            beats = "".join(f"<li>{e(b)}</li>" for b in s["beats"])
            tags = "".join(f"<span>{e(t)}</span>" for t in s["npcs"] + s["threads"])
            cards += (f"<article class='{e(s['status'])}'><h3>#{s['id']} {e(s['title'])}</h3>"
                      f"<p class='loc'>{e(s['location'])}</p><p>{e(s['goal'])}</p>"
                      f"<ol>{beats}</ol><div class='tags'>{tags}</div>"
                      f"<div class='t'><i style='width:{s['tension'] * 10}%'></i></div></article>")
        cols.append(f"<section><h2>Act {act['id']}: {e(act['title'])}</h2><p class='sum'>{e(act.get('summary', ''))}</p>{cards}</section>")
    side = ""
    for title, key in [("NPCs", "npcs"), ("Factions", "factions"), ("Threads", "threads")]:
        if c[key]:
            side += f"<h4>{title}</h4>" + "".join(f"<p>{e(i['name'])}</p>" for i in c[key])
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(c['name'])}</title><style>
body{{margin:0;background:#0b0b12;color:#e8e8f0;font:15px/1.4 system-ui,sans-serif}}
header{{padding:16px 20px;border-bottom:2px solid #f0e03a}}h1{{margin:0;color:#f0e03a}}header p{{margin:4px 0 0;color:#9aa}}
main{{display:flex;gap:16px;padding:16px;overflow-x:auto;align-items:flex-start}}
section{{min-width:290px;max-width:340px;flex:1}}h2{{font-size:16px;color:#3ad6f0;margin:0 0 4px}}.sum{{color:#889;margin:0 0 10px}}
article{{background:#161625;border:1px solid #2a2a44;border-left:4px solid #666;border-radius:6px;padding:10px 12px;margin-bottom:12px}}
article.ready{{border-left-color:#f0e03a}}article.played{{border-left-color:#4ad66d;opacity:.7}}
h3{{margin:0 0 2px;font-size:15px}}.loc{{color:#f03a8c;margin:0 0 6px;font-size:13px}}ol{{margin:6px 0;padding-left:20px}}
.tags span{{display:inline-block;background:#24243c;border-radius:10px;padding:1px 8px;margin:2px 4px 2px 0;font-size:12px}}
.t{{height:5px;background:#24243c;border-radius:3px;margin-top:8px}}.t i{{display:block;height:100%;background:linear-gradient(90deg,#3ad6f0,#f03a8c);border-radius:3px}}
aside{{min-width:200px;color:#bbc}}aside h4{{color:#f0e03a;margin:0 0 4px}}aside p{{margin:0 0 3px}}
</style></head><body><header><h1>{e(c['name'])}</h1><p>{e(c['premise'])}</p></header>
<main>{''.join(cols)}<aside>{side}</aside></main></body></html>"""
