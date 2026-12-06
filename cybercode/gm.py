"""JSON-in/JSON-out GM commands. Players never see this output."""
import json, sys
from . import campaign as cp, mechanics as M


def run(a, path, c):
    import copy
    if a.dry:
        c = copy.deepcopy(c)   # preview on a copy; never saved
    P = M.params(c)
    if a.who is not None and a.action != "init":
        a.who = a.who[0]
    ch = {x["id"]: x for x in c["characters"]}
    pick = lambda i: ch.get(i) or sys.exit(f"No character with id {i}")
    apply = True
    act = a.action
    changed = True
    if act == "params":
        out, changed = {"params": P, "overrides": (c.get("gm") or {}).get("params", {}), "cyberware": M.CYBERWARE}, False
    elif act == "set-param":
        if a.key not in M.DEFAULT_PARAMS:
            sys.exit("Unknown param. Known: " + ", ".join(M.DEFAULT_PARAMS))
        old = M.DEFAULT_PARAMS[a.key]
        try:
            val = json.loads(a.value)
        except ValueError:
            val = a.value
        if type(val) is not type(old):
            sys.exit(f"{a.key} expects {type(old).__name__}")
        c.setdefault("gm", {}).setdefault("params", {})[a.key] = val
        out = {a.key: val}
    elif act == "state":
        out = [{"id": x["id"], "name": x["name"], "hp": x["hp"], "max_hp": x["max_hp"], "state": M.wound_state(x),
                "humanity": x["humanity"], "cyberware": x["cyberware"]} for x in c["characters"]]
        changed = False
    elif act == "check":
        out = M.check(pick(a.who), a.skill, a.dv, a.mod, a.context, P)
        changed = False
    elif act == "init":
        out = sorted((M.initiative(x, P) for x in c["characters"] if not a.who or x["id"] in a.who), key=lambda r: -r["total"])
        changed = False
    elif act == "attack":
        out = M.attack(pick(a.who), pick(a.target), a.skill, a.weapon, a.dv, a.location, P, apply=apply)
    elif act == "install":
        out = M.install(pick(a.who), a.item, P, apply=apply)
    elif act == "shock":
        out = M.shock(pick(a.who), a.amount, P, apply=apply)
    elif act == "net":
        out = M.net_action(pick(a.who), a.dv, a.mod, P, apply=apply)
    elif act == "heal":
        out = M.heal(pick(a.who), a.amount, apply=apply)
    if changed and not a.dry:
        cp.save(c, path)
    print(json.dumps(out, indent=2))
