"""Night City, 2077. Short original summaries for planning; the games and
official sourcebooks remain the canon. danger: 1 (safe-ish) to 5 (bring friends)."""

ATLAS = {
    "Watson": {"danger": 4, "vibe": "Dense, industrial, immigrant-built; the old Kabuki night market sits beside shuttered factories.",
               "areas": ["Kabuki", "Little China", "Northside", "Arasaka Waterfront"],
               "factions": ["Tyger Claws", "Maelstrom", "Arasaka", "Valentinos"],
               "hooks": ["A black-market stall sells a chip that remembers its previous owner.", "An Arasaka dock inspection is moved up a day, trapping a shipment."]},
    "Westbrook": {"danger": 2, "vibe": "Money and neon: entertainment, luxury shopping and a long shadow of old Japantown.",
                  "areas": ["Japantown", "North Oak", "Charter Hill"],
                  "factions": ["Tyger Claws", "Arasaka", "Militech"],
                  "hooks": ["A famous host's guest list is a list of people who will not survive the year.", "A rooftop shrine hides a dead-drop for a corp defector."]},
    "City Center": {"danger": 2, "vibe": "Glass towers, corporate HQs and the city's loudest security budget.",
                    "areas": ["Corpo Plaza", "Downtown"],
                    "factions": ["Arasaka", "Militech", "Kang Tao", "NCPD", "MaxTac"],
                    "hooks": ["A lobby that is perfectly clean has one camera that is always a second late.", "A fixer offers a job inside a tower that officially has no 61st floor."]},
    "Heywood": {"danger": 3, "vibe": "Sprawling residential: a bright, tidy side and a side held together by gangs and favours.",
                "areas": ["Wellsprings", "The Glen", "Vista del Rey"],
                "factions": ["Valentinos", "6th Street", "Voodoo Boys", "NCPD"],
                "hooks": ["A block party lasts three days, and the host never shows.", "A clinic's regulars have all been quietly moved out."]},
    "Santo Domingo": {"danger": 3, "vibe": "Industrial housing and power infrastructure, where service is cheap and gangs are watching.",
                      "areas": ["Arroyo", "Rancho Coronado"],
                      "factions": ["6th Street", "Animals", "Biotechnica"],
                      "hooks": ["A power outage on one block lasts exactly as long as a heist.", "A gym owner asks for a favour that is also a test."]},
    "Pacifica": {"danger": 5, "vibe": "An abandoned resort district turned fortress: gangs, ruins and a very expensive grudge.",
                 "areas": ["Coastview", "West Wind Estate"],
                 "factions": ["Voodoo Boys", "Animals", "Maelstrom"],
                 "hooks": ["An old hotel suite still receives mail addressed to a client who is dead.", "A relief convoy is hijacked by the people it was meant to feed."]},
    "Dogtown": {"danger": 5, "vibe": "Walled-off and lawless, ruled by the strongest and the loudest.",
                "areas": ["Black Market", "Stadium"],
                "factions": ["Militech", "Local warlords"],
                "hooks": ["A stadium bout is fixed, and one fighter does not know it."]},
    "Badlands": {"danger": 3, "vibe": "Desert roads, nomad camps and the long way around everything.",
                 "areas": ["Highways", "Nomad camps", "Old wells"],
                 "factions": ["Aldecaldos", "Wraiths", "Raffen Shiv"],
                 "hooks": ["A caravan's lead driver hasn't answered radio in six hours.", "A buried server farm is still warm."]},
}


def show(name):
    key = next((k for k in ATLAS if k.lower() == name.lower()), None)
    if not key:
        return f"Unknown district. Try: {', '.join(ATLAS)}"
    d = ATLAS[key]
    return "\n".join([f"{key}  (danger {'■' * d['danger']}{'□' * (5 - d['danger'])})", d["vibe"],
                      "Areas: " + ", ".join(d["areas"]), "Factions: " + ", ".join(d["factions"]), "Hooks:"]
                     + [f"  - {h}" for h in d["hooks"]])


def overview():
    return "\n".join(f"{k:<14} {'■' * v['danger']}{'□' * (5 - v['danger'])}  {', '.join(v['areas'])}" for k, v in ATLAS.items())
