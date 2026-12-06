# CyberCode

**Unofficial fan project.** A tabletop campaign workbench for a Cyberpunk-style game, plus the original **Cyber Trail** travel game.

Zero dependencies. Python 3.8+.

## Storyboard your campaign

Campaigns are plain JSON files in `campaigns/` (hand-editable, git-friendly). An example, `campaigns/example-neon-debt.json`, ships with the repo.

```bash
python3 -m cybercode new "My Campaign" --premise "..." --tone "..."
python3 -m cybercode -c my-campaign add act        # prompts for fields
python3 -m cybercode -c my-campaign add scene      # title, act, location, goal, beats, NPCs, tension...
python3 -m cybercode -c my-campaign add npc        # also: faction, location, thread
python3 -m cybercode -c my-campaign board          # act-by-act storyboard in the terminal
python3 -m cybercode -c my-campaign set scene 2 status played
python3 -m cybercode -c my-campaign export html -o board.html   # shareable board page
python3 -m cybercode -c my-campaign export md   -o bible.md     # full campaign bible
```

`-c` can be omitted when `campaigns/` holds a single file.

## Characters and Night City (2077)

Rules follow the Cyberpunk RED structure: ten roles, ten STATs, d10 + STAT + skill, HP, Humanity. All creation numbers live in `cybercode/rules.py` so you can check them against your copy of the book.

```bash
python3 -m cybercode char new "Dez Okoro" Solo --random   # point-buy random build (or omit --random for a blank sheet)
python3 -m cybercode char list
python3 -m cybercode char check --id 1                    # validate stat/skill points
python3 -m cybercode char sheet --id 1 --html -o dez.html # printable sheet (or leave off --html for Markdown)
python3 -m cybercode atlas                                # all districts, danger rating
python3 -m cybercode atlas Watson                         # areas, factions, adventure hooks
```

The atlas covers Watson, Westbrook, City Center, Heywood, Santo Domingo, Pacifica, Dogtown and the Badlands, with short original summaries. Treat the games and official books as canon.

## GM engine (behind the screen)

Combat, checks, cyberware and Humanity, and net actions run through `python3 -m cybercode gm ...`, which prints JSON for a GM or a GM agent. The tunable numbers are hidden campaign params. See `GM_AGENT.md`. Use `export md --players` for a spoiler-free player handout.

## At the table

```bash
python3 -m cybercode roll 6 4 --dv 15      # d10 + STAT 6 + SKILL 4 vs DV 15 (10 explodes up, 1 fumbles down)
python3 -m cybercode gen npc -n 3          # also: location, complication, hook, gig
python3 -m cybercode fight                 # initiative + HP tracker
```

Run `python3 -m cybercode` with no arguments for a small menu.

## Cyber Trail (travel game)

The Oregon Trail-style terminal game that started this repo is now a module:

```bash
python3 -m cybercode trail            # or: python3 cyber_trail.py
python3 -m cybercode trail --ai-dm
```

## Disclaimer

This is an independent fan work. I do not own, and claim no ownership of:

- The Cyberpunk setting, world, characters, likenesses, or lore
- The Cyberpunk Red tabletop RPG mechanics, roles, or systems
- Any trademarks or copyrights held by **CD Projekt Red S.A.** or **R. Talsorian Games**

Cyberpunk is a trademark of CD Projekt Red. The Cyberpunk Red tabletop RPG is published by R. Talsorian Games and created by Mike Pondsmith.

This project is not affiliated with, endorsed by, or sponsored by CD Projekt Red, R. Talsorian Games, or any related entities. It is a personal, non-commercial fan creation for entertainment only. See `DISCLAIMER.md`.
