"""Core numbers for the RED-style rules this project follows.

Everything the creation code depends on is a constant here so you can check it
against your own copy of the book and change it in one place."""

STATS = ["INT", "REF", "DEX", "TECH", "COOL", "WILL", "LUCK", "MOVE", "BODY", "EMP"]
STAT_MIN, STAT_MAX, STAT_POINTS = 2, 8, 62        # point-buy ("Complete Package" style)
SKILL_MAX_AT_CREATION, SKILL_POINTS = 6, 86
ROLE_RANK_START = 4
BASIC_SKILL_LEVEL = 2

ROLES = {   # role: (role ability, stats to favour, skills to favour)
    "Rockerboy": ("Charismatic Impact", ["COOL", "EMP", "DEX"], ["Performance", "Play Instrument", "Composition", "Persuasion", "Streetwise", "Wardrobe & Style"]),
    "Solo": ("Combat Awareness", ["REF", "BODY", "WILL"], ["Handgun", "Shoulder Arms", "Melee Weapon", "Evasion", "Perception", "Athletics"]),
    "Netrunner": ("Interface", ["INT", "TECH", "WILL"], ["Electronics/Security Tech", "Cybertech", "Basic Tech", "Stealth", "Perception", "Education"]),
    "Tech": ("Maker", ["TECH", "INT", "DEX"], ["Basic Tech", "Weaponstech", "Cybertech", "Land Vehicle Tech", "Electronics/Security Tech", "Science"]),
    "Medtech": ("Medicine", ["TECH", "INT", "EMP"], ["Paramedic", "First Aid", "Cybertech", "Science", "Human Perception", "Library Search"]),
    "Media": ("Credibility", ["COOL", "INT", "EMP"], ["Composition", "Persuasion", "Human Perception", "Streetwise", "Library Search", "Photography/Film"]),
    "Exec": ("Teamwork", ["COOL", "INT", "EMP"], ["Business", "Bureaucracy", "Persuasion", "Human Perception", "Bribery", "Tactics"]),
    "Lawman": ("Backup", ["REF", "COOL", "WILL"], ["Handgun", "Interrogation", "Criminology", "Deduction", "Perception", "Drive Land Vehicle"]),
    "Fixer": ("Operator", ["COOL", "EMP", "INT"], ["Streetwise", "Trading", "Persuasion", "Bribery", "Local Expert", "Human Perception"]),
    "Nomad": ("Moto", ["REF", "BODY", "TECH"], ["Drive Land Vehicle", "Land Vehicle Tech", "Wilderness Survival", "Handgun", "Shoulder Arms", "Athletics"]),
}

SKILLS = {  # skill: governing STAT
    "Concentration": "WILL", "Perception": "INT", "Tracking": "INT", "Lip Reading": "INT", "Conceal/Reveal Object": "INT",
    "Athletics": "DEX", "Contortionist": "DEX", "Dance": "DEX", "Stealth": "DEX", "Brawling": "DEX", "Evasion": "DEX",
    "Melee Weapon": "DEX", "Martial Arts": "DEX", "Endurance": "WILL", "Resist Torture/Drugs": "WILL",
    "Acting": "COOL", "Bribery": "COOL", "Interrogation": "COOL", "Persuasion": "COOL", "Personal Grooming": "COOL",
    "Streetwise": "COOL", "Trading": "COOL", "Wardrobe & Style": "COOL", "Performance": "COOL",
    "Conversation": "EMP", "Human Perception": "EMP", "Business": "INT", "Bureaucracy": "INT", "Composition": "INT",
    "Criminology": "INT", "Cryptography": "INT", "Deduction": "INT", "Education": "INT", "Gamble": "INT",
    "Library Search": "INT", "Local Expert": "INT", "Science": "INT", "Tactics": "INT", "Language": "INT",
    "Wilderness Survival": "INT", "Animal Handling": "INT",
    "Basic Tech": "TECH", "Cybertech": "TECH", "Demolitions": "TECH", "Electronics/Security Tech": "TECH",
    "First Aid": "TECH", "Forgery": "TECH", "Land Vehicle Tech": "TECH", "Paramedic": "TECH", "Photography/Film": "TECH",
    "Pick Lock": "TECH", "Pick Pocket": "TECH", "Play Instrument": "TECH", "Weaponstech": "TECH",
    "Archery": "REF", "Autofire": "REF", "Handgun": "REF", "Heavy Weapons": "REF", "Shoulder Arms": "REF",
    "Drive Land Vehicle": "REF", "Pilot Air Vehicle": "REF", "Pilot Sea Vehicle": "REF", "Riding": "REF",
}
BASIC = ["Athletics", "Brawling", "Concentration", "Conversation", "Education", "Evasion", "First Aid",
         "Human Perception", "Local Expert", "Perception", "Persuasion", "Stealth"]


def derived(stats):
    hp = 10 + 5 * -(-(stats["BODY"] + stats["WILL"]) // 2)
    return {"hp": hp, "humanity": stats["EMP"] * 10, "seriously_wounded": -(-hp // 2),
            "death_save": stats["BODY"], "run": stats["MOVE"] * 3, "leap": stats["MOVE"] * 3 // 4}
