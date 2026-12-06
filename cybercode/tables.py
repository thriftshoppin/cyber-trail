"""Original random tables for generating campaign material on the fly."""
import random

ROLES = ["Solo", "Netrunner", "Tech", "Medtech", "Nomad", "Fixer", "Media", "Rockerboy", "Cop", "Exec", "Lawman", "Ripperdoc"]
WANTS = ["a way out of the city", "revenge on a former partner", "to pay off a debt that keeps growing",
         "to protect a sibling nobody knows about", "a name for themselves", "to bury a buried scandal",
         "to get their old crew back together", "a clean copy of their own memories", "to take over a block"]
SECRETS = ["is informing for a corp", "is already dead on paper", "owes the wrong people", "is not who the ID says",
           "is running a second, hidden crew", "set up the last job that went bad", "has a failing implant",
           "knows where something valuable is hidden", "is protecting someone the party is hunting"]
QUIRKS = ["never sits with their back to a door", "hums the same four bars constantly", "tips absurdly well",
          "refuses any call after midnight", "sketches faces on napkins", "speaks only in past tense about the future",
          "keeps one chrome hand bare", "collects dead phones"]
NAMES = ["Marlo", "Ines", "Tobias", "Kaya", "Dez", "Odalys", "Renzo", "Priya", "Vik", "Sable", "Juno", "Cato", "Mireille", "Bodhi"]
SURNAMES = ["Okafor", "Reyes", "Lindqvist", "Tanabe", "Voss", "Mbeki", "Castellan", "Ibarra", "Doyle", "Park", "Novak", "Ashby"]
PLACES = ["a half-lit night market under an overpass", "a flooded parking structure turned clinic", "a corp plaza that closes at dusk",
          "a dead mall with one working escalator", "a rooftop noodle bar above the smog line", "a drive-in that now shows only static",
          "a data-haven bar with no windows", "a shipping-container arcade", "a derelict transit hub squatted by nomads"]
COMPLICATIONS = ["a rival crew arrives at the same moment", "the contact is already hurt and being followed",
                 "the job pays double but the client lied about the target", "a corp patrol is rerouted onto your street",
                 "the power cuts and every screen shows the same face", "someone in the party is recognised",
                 "the extraction vehicle is not where it was left", "a friendly voice on comms is not the friend",
                 "the thing you came for is already gone, and the door is warm"]
HOOKS = ["A dead man's number calls the fixer at 3 a.m.", "A courier drops a sealed case and vanishes.",
         "A broadcast names the crew in a story they have not lived yet.", "An old debt is sold to someone worse.",
         "A free clinic offers upgrades that are too good.", "A rockerboy goes missing mid-set; the crowd keeps cheering.",
         "A convoy of nomads asks for escort and will not say what is in the trailers."]
GIGS = ["Recover a lost shipment before the owner finds out it was lost.", "Escort a witness across two gang territories.",
        "Wipe a clinic's logs before an audit.", "Plant a device in a corp lobby, then act normal.",
        "Find who is selling fake ripperdoc credentials.", "Retrieve a singer's stolen master tapes.",
        "Move a person, not a package, through a checkpoint."]


def npc(rng=random):
    return {"name": f"{rng.choice(NAMES)} {rng.choice(SURNAMES)}", "role": rng.choice(ROLES),
            "want": rng.choice(WANTS), "secret": rng.choice(SECRETS), "quirk": rng.choice(QUIRKS)}


def _fmt_npc(n):
    return f"{n['name']} ({n['role']}) wants {n['want']}. Secret: {n['secret']}. Quirk: {n['quirk']}."


GENERATORS = {
    "npc": lambda r: _fmt_npc(npc(r)),
    "location": lambda r: r.choice(PLACES),
    "complication": lambda r: r.choice(COMPLICATIONS),
    "hook": lambda r: r.choice(HOOKS),
    "gig": lambda r: r.choice(GIGS),
}


def generate(kind, rng=random):
    return GENERATORS[kind](rng)
