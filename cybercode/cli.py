"""CyberCode command line.  python3 -m cybercode --help"""
import argparse, glob, os, random, sys

from . import gm as gmmod, atlas, campaign as cp, character, dice, export, rules, tables

FOLDER = "campaigns"


def pick_campaign(arg):
    if arg:
        return cp.path_for(arg, FOLDER)
    found = sorted(glob.glob(os.path.join(FOLDER, "*.json")))
    if len(found) == 1:
        return found[0]
    sys.exit("Pick one with -c NAME. Campaigns: " + (", ".join(found) or "none yet (run: new \"Name\")"))


def prompt_add(c, kind):
    vals = {}
    for key, label, t in cp.KINDS[kind][1]:
        vals[key] = cp.coerce(kind, key, input(f"{label}: "))
    return cp.add(c, kind, vals)


def cmd_new(a):
    path = cp.path_for(a.name, FOLDER)
    if os.path.exists(path):
        sys.exit(f"{path} already exists.")
    cp.save(cp.new(a.name, a.premise or "", a.tone or ""), path)
    print(f"Created {path}")


def cmd_add(a):
    path = pick_campaign(a.campaign)
    c = cp.load(path)
    item = prompt_add(c, a.kind)
    cp.save(c, path)
    print(f"Added {a.kind} #{item['id']}")


def cmd_remove(a):
    path = pick_campaign(a.campaign)
    c = cp.load(path)
    print("Removed." if cp.remove(c, a.kind, a.id) else "Nothing with that id.")
    cp.save(c, path)


def cmd_board(a):
    print(export.board(cp.load(pick_campaign(a.campaign))))


def cmd_list(a):
    c = cp.load(pick_campaign(a.campaign))
    for i in c[cp.KINDS[a.kind][0]]:
        print(f"#{i['id']:<3} {i.get('title') or i.get('name')}")


def cmd_set(a):
    path = pick_campaign(a.campaign)
    c = cp.load(path)
    item = next((i for i in c[cp.KINDS[a.kind][0]] if i["id"] == a.id), None)
    keys = [k for k, _, _ in cp.KINDS[a.kind][1]]
    if not item or a.field not in keys:
        sys.exit(f"No such item or field. Fields: {', '.join(keys)}")
    item[a.field] = cp.coerce(a.kind, a.field, a.value)
    cp.save(c, path)
    print("Updated.")


def cmd_export(a):
    c = cp.load(pick_campaign(a.campaign))
    text = export.page(c) if a.format == "html" else export.markdown(c, a.players)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Wrote {a.out}")
    else:
        print(text)


def cmd_roll(a):
    r = dice.check(a.stat, a.skill, a.mod, a.dv)
    print(dice.fmt(r))


def cmd_gen(a):
    for _ in range(a.n):
        print("-", tables.generate(a.kind))


def cmd_fight(a):
    print("Combat tracker. Blank name to start. Format: Name REF HP")
    crew = []
    while True:
        line = input("add> ").split()
        if not line:
            break
        try:
            n, ref, hp = line[0], int(line[1]), int(line[2])
        except (IndexError, ValueError):
            print("Use: Name REF HP")
            continue
        crew.append({"n": n, "init": dice.d10() + ref, "hp": hp})
    crew.sort(key=lambda x: -x["init"])
    rnd = 1
    while crew:
        print(f"\n-- Round {rnd} --")
        for x in crew:
            print(f"  {x['init']:>2}  {x['n']:<14} HP {x['hp']}")
        cmd = input("'Name -5' to damage, 'Name +5' to heal, Enter next round, q quit> ").split()
        if not cmd:
            rnd += 1
        elif cmd[0] == "q":
            break
        elif len(cmd) == 2:
            for x in crew:
                if x["n"].lower() == cmd[0].lower():
                    try:
                        x["hp"] += int(cmd[1])
                    except ValueError:
                        pass
            crew = [x for x in crew if x["hp"] > 0]


def cmd_char(a):
    path = pick_campaign(a.campaign)
    c = cp.load(path)
    if a.action == "new":
        if a.role not in rules.ROLES:
            sys.exit("Roles: " + ", ".join(rules.ROLES))
        ch = character.random_runner(a.name, a.role) if a.random else character.blank(a.name, a.role)
        ch["id"] = max([x["id"] for x in c["characters"]] + [0]) + 1
        c["characters"].append(ch)
        cp.save(c, path)
        print(f"Added #{ch['id']} {ch['name']} ({ch['role']})" + (" [random build]" if a.random else " [blank: edit stats/skills in the JSON]"))
    elif a.action == "list":
        for x in c["characters"]:
            print(f"#{x['id']:<3} {x['name']:<18} {x['role']:<10} HP {x['hp']}  Humanity {x['humanity']}")
    else:
        ch = next((x for x in c["characters"] if x["id"] == a.id), None)
        if not ch:
            sys.exit("No such character id.")
        if a.action == "check":
            for p in character.problems(ch):
                print("!", p)
            print("OK" if not character.problems(ch) else "")
            return
        text = character.page(ch) if a.html else character.markdown(ch)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(text)
            print(f"Wrote {a.out}")
        else:
            print(text)


def cmd_gm(a):
    path = pick_campaign(a.campaign)
    gmmod.run(a, path, cp.load(path))


def cmd_atlas(a):
    print(atlas.show(a.district) if a.district else atlas.overview())


def cmd_trail(a):
    from .trail import main as trail_main
    trail_main(a.ai_dm)


def menu():
    print("CYBERCODE\n 1 Storyboard board   2 Generators   3 Combat tracker   4 Cyber Trail (travel game)\n")
    ch = input("> ").strip()
    if ch == "1":
        cmd_board(argparse.Namespace(campaign=None))
    elif ch == "2":
        k = input(f"kind ({'/'.join(tables.GENERATORS)}): ").strip()
        cmd_gen(argparse.Namespace(kind=k, n=3))
    elif ch == "3":
        cmd_fight(None)
    elif ch == "4":
        cmd_trail(argparse.Namespace(ai_dm=False))


def build():
    p = argparse.ArgumentParser(prog="cybercode", description="Tabletop campaign workbench for a Cyberpunk-style game.")
    p.add_argument("-c", "--campaign", help="campaign name or path (default: the only one in campaigns/)")
    sub = p.add_subparsers(dest="cmd")
    kinds = list(cp.KINDS)
    s = sub.add_parser("new", help="start a campaign"); s.add_argument("name"); s.add_argument("--premise"); s.add_argument("--tone"); s.set_defaults(f=cmd_new)
    s = sub.add_parser("add", help="add an act/scene/npc/faction/location/thread (prompts)"); s.add_argument("kind", choices=kinds); s.set_defaults(f=cmd_add)
    s = sub.add_parser("rm", help="remove an item by id"); s.add_argument("kind", choices=kinds); s.add_argument("id", type=int); s.set_defaults(f=cmd_remove)
    s = sub.add_parser("set", help="change one field of an item"); s.add_argument("kind", choices=kinds); s.add_argument("id", type=int); s.add_argument("field"); s.add_argument("value"); s.set_defaults(f=cmd_set)
    s = sub.add_parser("list", help="list items"); s.add_argument("kind", choices=kinds); s.set_defaults(f=cmd_list)
    s = sub.add_parser("board", help="storyboard in the terminal"); s.set_defaults(f=cmd_board)
    s = sub.add_parser("export", help="markdown or html storyboard"); s.add_argument("format", choices=["md", "html"]); s.add_argument("-o", "--out"); s.add_argument("--players", action="store_true", help="md only: hide secrets, beats and GM notes"); s.set_defaults(f=cmd_export)
    s = sub.add_parser("roll", help="d10 + STAT + SKILL (+MOD) [vs DV]"); s.add_argument("stat", type=int); s.add_argument("skill", type=int); s.add_argument("mod", type=int, nargs="?", default=0); s.add_argument("--dv", type=int); s.set_defaults(f=cmd_roll)
    s = sub.add_parser("gen", help="random npc/location/complication/hook/gig"); s.add_argument("kind", choices=list(tables.GENERATORS)); s.add_argument("-n", type=int, default=3); s.set_defaults(f=cmd_gen)
    s = sub.add_parser("fight", help="initiative and HP tracker"); s.set_defaults(f=cmd_fight)
    s = sub.add_parser("char", help="character sheets"); s.add_argument("action", choices=["new", "list", "sheet", "check"])
    s.add_argument("name", nargs="?"); s.add_argument("role", nargs="?"); s.add_argument("--random", action="store_true")
    s.add_argument("--id", type=int); s.add_argument("--html", action="store_true"); s.add_argument("-o", "--out"); s.set_defaults(f=cmd_char)
    s = sub.add_parser("gm", help="GM-only mechanics engine (JSON out; for a GM or GM agent)")
    s.add_argument("action", choices=["params", "set-param", "state", "check", "init", "attack", "install", "shock", "net", "heal"])
    s.add_argument("--who", type=int, nargs="*"); s.add_argument("--target", type=int); s.add_argument("--skill", default="Handgun")
    s.add_argument("--weapon", default="3d6"); s.add_argument("--dv", type=int); s.add_argument("--mod", type=int, default=0)
    s.add_argument("--location", choices=["body", "head"], default="body"); s.add_argument("--context")
    s.add_argument("--item"); s.add_argument("--amount", type=int, default=0); s.add_argument("--key"); s.add_argument("--value")
    s.add_argument("--dry", action="store_true", help="preview without changing the campaign file"); s.set_defaults(f=cmd_gm)
    s = sub.add_parser("atlas", help="Night City districts"); s.add_argument("district", nargs="?"); s.set_defaults(f=cmd_atlas)
    s = sub.add_parser("trail", help="play the Cyber Trail travel game"); s.add_argument("--ai-dm", action="store_true"); s.set_defaults(f=cmd_trail)
    return p


def main(argv=None):
    p = build()
    a = p.parse_args(argv)
    if not getattr(a, "f", None):
        return menu()
    a.f(a)
