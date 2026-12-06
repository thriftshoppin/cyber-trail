"""Campaign data: a plain JSON file you can edit by hand or through the CLI."""
import json, os, re

KINDS = {
    "act": ("acts", [("title", "Title", "s"), ("summary", "What happens in this act", "s")]),
    "scene": ("scenes", [("title", "Title", "s"), ("act", "Act id (number)", "s"), ("location", "Location", "s"),
                         ("goal", "What the crew is trying to do", "s"), ("beats", "Beats (separate with ;)", "l"),
                         ("npcs", "NPCs present (separate with ;)", "l"), ("threads", "Threads touched (separate with ;)", "l"),
                         ("tension", "Tension 1-10", "i"), ("status", "planned / ready / played", "s"), ("notes", "GM notes", "s")]),
    "npc": ("npcs", [("name", "Name", "s"), ("role", "Role", "s"), ("faction", "Faction", "s"),
                     ("want", "Wants", "s"), ("secret", "Secret", "s"), ("notes", "Notes", "s")]),
    "faction": ("factions", [("name", "Name", "s"), ("goal", "Goal", "s"), ("heat", "Heat on the crew 0-10", "i"), ("notes", "Notes", "s")]),
    "location": ("locations", [("name", "Name", "s"), ("vibe", "Vibe", "s"), ("notes", "Notes", "s")]),
    "thread": ("threads", [("name", "Thread / mystery", "s"), ("status", "open / hinted / resolved", "s"), ("clue", "Clue the crew can find", "s")]),
}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "campaign"


def path_for(name, folder="campaigns"):
    return name if name.endswith(".json") else os.path.join(folder, slug(name) + ".json")


def new(name, premise="", tone=""):
    return {"name": name, "era": "2077", "premise": premise, "tone": tone, "characters": [], "acts": [], "scenes": [], "npcs": [],
            "factions": [], "locations": [], "threads": []}


def load(path):
    with open(path, encoding="utf-8") as f:
        c = json.load(f)
    for coll, _ in KINDS.values():
        c.setdefault(coll, [])
    c.setdefault("characters", [])
    c.setdefault("era", "2077")
    return c


def save(c, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=2, ensure_ascii=False)
        f.write("\n")


def coerce(kind, key, raw):
    spec = {k: t for k, _, t in KINDS[kind][1]}[key]
    if spec == "l":
        return [x.strip() for x in raw.split(";") if x.strip()]
    if spec == "i":
        try:
            return max(0, min(10, int(raw)))
        except ValueError:
            return 0
    return raw.strip()


def add(c, kind, values):
    coll = c[KINDS[kind][0]]
    item = {"id": max([i.get("id", 0) for i in coll] + [0]) + 1}
    for key, _, t in KINDS[kind][1]:
        v = values.get(key, [] if t == "l" else 0 if t == "i" else "")
        item[key] = v
    if kind == "scene":
        item["status"] = item["status"] or "planned"
        item["tension"] = item["tension"] or 3
        item["act"] = int(item["act"]) if str(item["act"]).isdigit() else 1
    coll.append(item)
    return item


def remove(c, kind, item_id):
    coll = c[KINDS[kind][0]]
    before = len(coll)
    coll[:] = [i for i in coll if i.get("id") != item_id]
    return len(coll) != before
