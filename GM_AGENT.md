# GM agent guide

CyberCode keeps the rules engine **behind the screen**. A GM, or a GM agent such as Claude Cowork, drives it with `gm` commands. Everything prints JSON. Players see only sheets, the board and `export --players`.

## Rules for the agent
- Run `gm` commands to resolve things, then **narrate** the result. Don't show raw JSON, DVs, params, NPC secrets or beats to players.
- Commands change the campaign file immediately. Add `--dry` to preview on a copy that is never saved.
- Use `gm state` before a scene to see HP, wound state, Humanity and cyberware for every character.
- All numbers are tunable params. `gm params` lists them (with overrides); `gm set-param --key K --value V` changes one for this campaign only. Examples: `dv_table`, `head_multiplier`, `humanity_max_loss_per_install`, `role_ability_bonus` (`rank`, `half`, `off`).
- Defaults are house simplifications of RED-style rules. If the table disagrees with the book, change the param, not the code.

## Commands (`python3 -m cybercode -c CAMPAIGN gm ...`)
| Action | Flags | Does |
|---|---|---|
| `params` | | Effective params, overrides and the cyberware catalogue |
| `set-param` | `--key --value` | Override one param (JSON value) |
| `state` | | HP, wound state, Humanity, cyberware of all characters |
| `check` | `--who ID --skill S [--dv N] [--mod N] [--context net/heal/deal/...]` | d10 + STAT + skill + role-ability bonus vs DV |
| `init` | `[--who ID ID ...]` | Initiative order (d10 + REF, Solo bonus) |
| `attack` | `--who ID --target ID --skill S --weapon 3d6 [--dv N] [--location head]` | Attack vs DV (or the target's Evasion if no DV), damage, armor SP, criticals, applies HP loss |
| `install` | `--who ID --item "Neural Link"` | Adds cyberware, rolls Humanity loss, lowers max Humanity, flags cyberpsychosis |
| `shock` | `--who ID --amount N` | Humanity loss from trauma |
| `net` | `--who ID [--dv N] [--mod N]` | Net action; a bad failure deals feedback damage |
| `heal` | `--who ID --amount N` | Restore HP |

## Role ability contexts
Rockerboy `perform_inspire`, Solo `initiative`, Netrunner `net`, Tech `make_repair`, Medtech `heal`, Media `credibility`, Exec `teamwork`, Lawman `backup`, Fixer `deal`, Nomad `vehicle`. Pass `--context` on `check` to apply the bonus.

## Typical loop
1. `gm state`, then read the scene (GM export: `export md`).
2. Narrate. When something is uncertain, `gm check ...` and narrate the outcome.
3. Combat: `gm init`, then `gm attack ...` per attack; narrate hits and wounds.
4. Between scenes: `gm heal`, `gm install`, `gm shock`; update scene status with `set scene N status played`.
5. Share with players: `export md --players` or `export html`.
