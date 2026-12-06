"""GM-side mechanics engine.

Everything tunable lives in DEFAULT_PARAMS and can be overridden per campaign
(campaign["gm"]["params"]). These are house simplifications of RED-style rules,
meant to be driven by a GM or a GM agent behind the scenes; check numbers
against your own copy of the book."""
import copy, random, re
from . import dice, rules as R

DEFAULT_PARAMS = {
    "dv_default": 13,                   # a standard-difficulty check
    "dv_table": {"everyday": 9, "average": 13, "hard": 15, "dangerous": 17, "impossible": 29},
    "head_multiplier": 2,               # damage multiplier on a head hit, applied after armor
    "critical_sixes": 2,                # this many 6s on damage dice = critical injury
    "critical_bonus_damage": 5,
    "armor_ablation": 1,                # SP lost each time armor is penetrated
    "min_damage_through_armor": 1,      # when armor is beaten, at least this much gets through
    "humanity_max_loss_per_install": 2, # also lowers max Humanity (verify against your rulebook)
    "cyberpsychosis_at_humanity": 0,    # at or below this, flag cyberpsychosis
    "net_fail_damage": "2d6",           # brain-feedback damage when a net action fails hard
    "net_fail_margin": 5,
    "role_ability_bonus": "rank",       # "rank" = add role rank, "half" = half rank, "off"
}

ROLE_ABILITY_CONTEXT = {  # role: what contexts its ability bonus applies to
    "Rockerboy": "perform_inspire", "Solo": "initiative", "Netrunner": "net", "Tech": "make_repair",
    "Medtech": "heal", "Media": "credibility", "Exec": "teamwork", "Lawman": "backup",
    "Fixer": "deal", "Nomad": "vehicle",
}

CYBERWARE = {  # name: (slot, humanity dice, note); numbers are tunable house values
    "Neural Link": ("head", "7", "Required for most chrome and the Net."),
    "Cybereye": ("head", "2", "Replaces an eye. Option slots for upgrades."),
    "Cyberaudio Suite": ("head", "3", "Enhanced hearing, recording."),
    "Cyberarm": ("arm", "0", "Replacement for a lost limb: no Humanity cost."),
    "Skinweave": ("body", "2", "Light subdermal armor."),
    "Reflex Booster": ("body", "4", "Faster reactions."),
    "Pain Editor": ("body", "4", "Ignore wound penalties until it fails."),
    "Interface Plugs": ("body", "2", "Hardwire to a deck."),
}


def params(c):
    p = copy.deepcopy(DEFAULT_PARAMS)
    p.update((c.get("gm") or {}).get("params", {}))
    return p


def roll_dice(spec, rng=random):
    m = re.fullmatch(r"(\d*)d(\d+)([+-]\d+)?", spec.strip())
    if not m:
        return [int(spec)], int(spec)
    n, die, mod = int(m.group(1) or 1), int(m.group(2)), int(m.group(3) or 0)
    rolls = [rng.randint(1, die) for _ in range(n)]
    return rolls, sum(rolls) + mod


def ability_bonus(char, context, P):
    if P["role_ability_bonus"] == "off" or ROLE_ABILITY_CONTEXT.get(char["role"]) != context:
        return 0
    return char["role_rank"] if P["role_ability_bonus"] == "rank" else char["role_rank"] // 2


def stat_for(char, skill):
    return char["stats"][R.SKILLS[skill]] if skill in R.SKILLS else 0


def check(char, skill, dv=None, mod=0, context=None, P=None, rng=random):
    P = P or DEFAULT_PARAMS
    dv = dv if dv is not None else P["dv_default"]
    bonus = ability_bonus(char, context, P) if context else 0
    r = dice.check(stat_for(char, skill), char["skills"].get(skill, 0), mod + bonus, dv, rng)
    r.update(who=char["name"], skill=skill, role_ability_bonus=bonus)
    return r


def initiative(char, P=None, rng=random):
    P = P or DEFAULT_PARAMS
    roll = rng.randint(1, 10)
    return {"who": char["name"], "roll": roll, "total": roll + char["stats"]["REF"] + ability_bonus(char, "initiative", P)}


def wound_state(char):
    d = char.get("derived") or R.derived(char["stats"])
    if char["hp"] <= 0:
        return "mortally wounded"
    return "seriously wounded" if char["hp"] < d["seriously_wounded"] else "stable" if char["hp"] >= char["max_hp"] else "hurt"


def attack(att, tgt, skill, weapon, dv=None, location="body", P=None, rng=random, apply=True):
    P = P or DEFAULT_PARAMS
    a = dice.check(stat_for(att, skill), att["skills"].get(skill, 0), 0, None, rng)
    if dv is None:
        d = dice.check(tgt["stats"]["DEX"], tgt["skills"].get("Evasion", 0), 0, None, rng)
        dv = d["total"]
    hit = a["total"] > dv
    out = {"attacker": att["name"], "target": tgt["name"], "attack_total": a["total"], "dv": dv, "hit": hit, "location": location}
    if not hit:
        out["damage"] = 0
        return out
    rolls, dmg = roll_dice(weapon, rng)
    crit = sum(1 for x in rolls if x == 6) >= P["critical_sixes"]
    sp = tgt.get("armor", {}).get("head_sp" if location == "head" else "body_sp", 0)
    through = dmg - sp
    if through > 0:
        through = max(through, P["min_damage_through_armor"])
        if location == "head":
            through *= P["head_multiplier"]
        if crit:
            through += P["critical_bonus_damage"]
    else:
        through = 0
    out.update(damage_rolls=rolls, damage_raw=dmg, armor_sp=sp, damage=max(0, through), critical_injury=crit and through > 0)
    if apply and through > 0:
        tgt["hp"] = max(-99, tgt["hp"] - through)
        key = "head_sp" if location == "head" else "body_sp"
        if sp and "armor" in tgt:
            tgt["armor"][key] = max(0, sp - P["armor_ablation"])
    out.update(target_hp=tgt["hp"], target_state=wound_state(tgt))
    return out


def install(char, name, P=None, rng=random, apply=True):
    P = P or DEFAULT_PARAMS
    if name not in CYBERWARE:
        return {"error": f"Unknown cyberware. Known: {', '.join(CYBERWARE)}"}
    slot, cost, note = CYBERWARE[name]
    rolls, loss = roll_dice(cost, rng)
    out = {"who": char["name"], "item": name, "humanity_loss": loss}
    if apply:
        char["cyberware"].append(name)
        char["humanity"] -= loss
        if loss:
            char["max_humanity"] = max(0, char["max_humanity"] - P["humanity_max_loss_per_install"])
            char["humanity"] = min(char["humanity"], char["max_humanity"])
    out.update(humanity=char["humanity"], max_humanity=char["max_humanity"],
               effective_emp=max(0, -(-char["humanity"] // 10)),
               cyberpsychosis=char["humanity"] <= P["cyberpsychosis_at_humanity"])
    return out


def shock(char, loss, P=None, apply=True):
    P = P or DEFAULT_PARAMS
    if apply:
        char["humanity"] = max(-99, char["humanity"] - loss)
    return {"who": char["name"], "humanity_loss": loss, "humanity": char["humanity"],
            "cyberpsychosis": char["humanity"] <= P["cyberpsychosis_at_humanity"]}


def net_action(char, dv=None, mod=0, P=None, rng=random, apply=True):
    P = P or DEFAULT_PARAMS
    dv = dv if dv is not None else P["dv_default"]
    r = dice.check(char["stats"]["INT"], 0, mod + (char["role_rank"] if char["role"] == "Netrunner" else 0), dv, rng)
    out = {"who": char["name"], "total": r["total"], "dv": dv, "success": r["success"], "tag": r["tag"]}
    if not r["success"] and -r["margin"] >= P["net_fail_margin"]:
        _, dmg = roll_dice(P["net_fail_damage"], rng)
        out["feedback_damage"] = dmg
        if apply:
            char["hp"] -= dmg
    return out


def heal(char, amount, apply=True):
    if apply:
        char["hp"] = min(char["max_hp"], char["hp"] + amount)
    return {"who": char["name"], "hp": char["hp"], "state": wound_state(char)}
