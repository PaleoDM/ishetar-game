"""Chapter 3's story: every line, every event (Chapter 3 piece 8).

    python3 -I tools/ch3_story.py

Writes content/ishetar/dialogue/c3-*.json and content/ishetar/events/c3-*.json, and gives the Chapter 1 and 2 events that
Chapter 3 replaces their `not chapterAtLeast 3` guard (the first matching event in path order runs, so a Chapter 3 line needs
the older ones to step aside). Every player-facing line is copied word for word from planning/story/chapter-3-build-spec.md
(the user's log, D-465 to D-490, D-479 to D-487 and D-472); a line is never written here. Flag names are this build's.

The phases on the Lily's maps (D-473): Sandbox 1 from the chapter's start until *fight 2 won*; Sandbox 2 from there until
*all hags defeated*; the epilogue after.
"""
import glob
import json
import os
import sys

sys.dont_write_bytecode = True
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
C = os.path.join(ROOT, "content", "ishetar")
DLG, EVT = {}, {}  # file stem -> list


def L(speaker, text):
    return {"speaker": speaker, "text": text}


def N(text):
    return {"text": text}


def LB(label, text):
    return {"label": label, "text": text}


S1 = {"all": [{"chapterAtLeast": 3}, {"notFlag": "fight2_won"}]}
S2 = {"all": [{"flag": "fight2_won"}, {"notFlag": "all_hags_defeated"}]}
EP = {"flag": "all_hags_defeated"}
ANY3 = {"chapterAtLeast": 3}
S12 = {"all": [{"chapterAtLeast": 3}, {"notFlag": "all_hags_defeated"}]}


def A(*conds):
    cs = [c for c in conds if c]
    return cs[0] if len(cs) == 1 else {"all": cs}


def dialogue(stem, did, lines):
    DLG.setdefault(stem, []).append({"id": did, "lines": lines})
    return did


def event(stem, eid, trigger, actions, when=None, once=False):
    ev = {"id": eid}
    ev["triggers" if isinstance(trigger, list) else "trigger"] = trigger
    if when:
        ev["when"] = when
    if once:
        ev["once"] = True
    ev["actions"] = actions
    EVT.setdefault(stem, []).append(ev)


def say(did):
    return {"do": "say", "dialogue": did}


def interact(mp, *ents):
    ts = [{"on": "interact", "map": mp, "entity": e} for e in ents]
    return ts if len(ts) > 1 else ts[0]


def menu(speaker, prompt, kinds, bye=None):
    labels = {"party": "Party", "inventory": "Inventory", "guide-general": "Guide", "guide-heroes": "Guide",
              "blacksmith": "Manage Equipment", "relearner": "Relearn"}
    ch = [{"label": labels[k], "then": [{"do": "service", "service": k}]} for k in kinds]
    ch.append({"label": "Close", "leave": True, "then": [say(bye)] if bye else []})
    return {"do": "ask", "line": prompt if isinstance(prompt, dict) else {"speaker": speaker, "text": prompt}, "loop": True, "choices": ch}


# =================================================================================================================================
# Scene 1: Ishetar, Chapter 3's opening (D-465 to D-470)
# =================================================================================================================================
T = "c3-02-ishetar"
HEROES = {
    "vicas": ("I gave my word. I guess now I've got to stick around for a while.", ["hero-vicas-0"]),
    "azrael": ("What's a couple of devils or monsters for us? I'm starting to think we're invincible!", ["hero-azrael-0", "hero-azrael-1"]),
    "lyra": ("Such senseless tragedy; all zeal and no faith. I hope they all find peace.", ["hero-lyra-1", "hero-lyra-2"]),
    "thump": ("Spirits at rest are spirits we need not fear. We did good work up North, and both communities will be stronger for it.", ["hero-thump-2", "hero-thump-3"]),
    "rooker": ("Sombra mentioned something about a lead on magical research. She better not beat me to it!", ["hero-rooker-3"]),
}
for h, (text, ents) in HEROES.items():
    d = dialogue("c3-ishetar", "c3-hero-" + h, [L(h, text)])
    event(T, "c3-talk-hero-" + h, interact("ishetar-town", *ents), [say(d)], when=ANY3)
TOWN = [
    ("gertrude-start", "gertrude", "c3-gertrude", "It'll be a difficult winter this year I imagine. I feel a good bit better knowing our neighbors are in better shape."),
    ("hrothgar", "hrothgar", "c3-hrothgar", "The South road is generally safer than the North, at least until you hit the Myreshade."),
    ("rowena-start", "rowena", "c3-rowena", "I'm so grateful for all you've done. Rest now, you've earned it. When you're ready, I think Sombra had something she wanted to speak about."),
    ("young-girl", "young-girl", "c3-girl", "Is it true the people in Vegepygmy Village has children? Can we have a sleep over?"),
    ("baker", "baker", "c3-baker", "Back from the Vale in one piece! Sit, eat. The bread's fresh, and it's still free for heroes."),
    ("guard-north-2", "guard", "c3-guard-north", "Not one skeleton story out of the Red Vale since you got back. First quiet watch I've had all year."),
    ("guard-east", "guard", "c3-guard-east", "Word from the Vale says you're its protectors now. Has a nice ring to it."),
    ("young-boy", "young-boy", "c3-boy", "Did you bring me a skeleton bone? ...You FORGOT?! Next time. Promise!"),
    ("vespa", "vespa", "c3-vespa", "So many trapped souls, finally given rest. The lantern hasn't shone this bright in years. Thank you, heroes."),
    ("quetzi-bakery-healed", "quetzi", "c3-quetzi", "Azzana's oven has done wonders. I'm nearly myself again, and I haven't forgotten the boon I owe you."),
]
for ent, spk, did, text in TOWN:
    dialogue("c3-ishetar", did, [L(spk, text)])
    acts = [say(did)]
    if ent == "gertrude-start":
        acts.append({"do": "ask", "line": {"speaker": "gertrude", "text": "@town.gertrude.arena"},
                     "choices": [{"label": "Yes", "then": [{"do": "startBattle", "encounter": "training-arena"}]}, {"label": "No", "then": []}]})
    if ent == "hrothgar":
        acts.append(menu("hrothgar", "@town.hrothgar.2", ["party", "inventory", "guide-general", "blacksmith"], bye="c1-start-hrothgar-bye"))
    event(T, "c3-talk-" + ent, interact("ishetar-town", ent), acts, when=ANY3)

# Sombra's four lines, then Yes/No (D-467, D-468); before she joins her menu opens after them, as today
SOMBRA = [
    L("sombra", "I kept reading, as promised. Devils at the gate, Vessan, and corrupted celestial entities. It points to strange magics altering the land here."),
    L("sombra", "Local history says there used to be a joint temple, to the Dawnfather and the Moonweaver, run by two sister priestesses. Down near the Myreshade."),
    L("sombra", "What's odd though is that the merchants that work the coastal road have never mentioned it. Nor has anyone from the Turquoise Timber Trust."),
]
dialogue("c3-ishetar", "c3-sombra-ask", SOMBRA)
dialogue("c3-ishetar", "c3-sombra-joins", [N("*Sombra the Arcanist joins the Party*")])
SOMBRA_MENU = menu("sombra", "@town.sombra.2", ["party", "inventory", "guide-heroes", "relearner"])
event(T, "c3-sombra-ask", interact("ishetar-town", "sombra-library"), [
    say("c3-sombra-ask"),
    {"do": "ask", "line": L("sombra", "Maybe we could see if it's still there, and if we can learn anything that might help us. Will you go with me?"),
     "choices": [{"label": "Yes", "then": [{"do": "guestJoin", "hero": "sombra", "level": 5}, say("c3-sombra-joins")]},
                 {"label": "No", "then": []}]},
    {"do": "if", "cond": {"notFlag": "guest_sombra_joined"}, "then": [SOMBRA_MENU]},
], when=A(ANY3, {"notFlag": "guest_sombra_joined"}, {"notFlag": "sombra_gone"}))
# after her exit she is back in her library: her exit line again, then her menu (D-490)
dialogue("c3-ishetar", "c3-sombra-exit-line", [L("sombra", "Home again. I have a great deal of reading to do before spring. You know where to find me.")])
event(T, "c3-sombra-back", interact("ishetar-town", "sombra-library"), [say("c3-sombra-exit-line"), SOMBRA_MENU], when={"flag": "sombra_gone"})
# her exit: the party's first arrival in Ishetar after all hags defeated, whichever way (D-490)
dialogue("c3-ishetar", "c3-sombra-leaves", [N("*Sombra the Arcanist leaves the Party*")])
dialogue("c3-ishetar", "c3-sombra-gear", [N("*Sombra's gear returns to your inventory.*")])
event(T, "c3-sombra-exit", {"on": "enterMap", "map": "ishetar-town"}, [
    say("c3-sombra-exit-line"), say("c3-sombra-leaves"),
    {"do": "if", "cond": {"guestHasGear": True}, "then": [say("c3-sombra-gear")]},
    {"do": "guestLeave"}, {"do": "setFlag", "flag": "sombra_gone"},
], when=A(EP, {"flag": "guest_sombra_joined"}, {"notFlag": "sombra_gone"}))
# the south gate: out onto the coast road once Sombra has joined (D-397, D-467)
event(T, "c3-leave-south", {"on": "enter", "map": "ishetar-town", "location": "to-coast"},
      [{"do": "warp", "map": "coast-road", "spot": "from-ishetar-town", "facing": "down"}], when={"flag": "guest_sombra_joined"})

# =================================================================================================================================
# Scene 2: the coast road, and arriving at the Lily (D-471, D-472)
# =================================================================================================================================
T = "c3-03-lily-gates"
dialogue("c3-lily", "c3-lily-arrive", [N("Pointed arches, tall spires and glittering windows. A Gothic manor stands proudly at the edge of the wood.")])
event(T, "c3-coast-to-ishetar", {"on": "enter", "map": "coast-road", "location": "to-ishetar-town"},
      [{"do": "warp", "map": "ishetar-town", "spot": "south-road", "facing": "up"}])
event(T, "c3-coast-to-lily", {"on": "enter", "map": "coast-road", "location": "to-lily-inside-manor"},
      [{"do": "setFlag", "flag": "lily_reached"}, say("c3-lily-arrive"), {"do": "warp", "map": "lily-inside-manor", "spot": "from-coast-road", "facing": "up"}])
MAPS = {}
for f in glob.glob(os.path.join(C, "maps", "*.json")):
    m = json.load(open(f))
    if m["id"] in ("coast-road", "dungeon-room-1", "dungeon-room-2", "lily-courtyard", "lily-inside-manor", "lily-left-outside", "lily-right-outside"):
        MAPS[m["id"]] = m
SPECIAL = {("coast-road", "to-ishetar-town"), ("coast-road", "to-lily-inside-manor")}
for mid, m in sorted(MAPS.items()):
    for loc in m["locations"]:
        if (mid, loc["id"]) in SPECIAL:
            continue
        to = loc["id"][3:]
        spot = "from-" + mid
        facing = MAPS[to]["spots"][spot]["facing"]
        event(T, "c3-%s-%s" % (mid, loc["id"]), {"on": "enter", "map": mid, "location": loc["id"]},
              [{"do": "warp", "map": to, "spot": spot, "facing": facing}])

# =================================================================================================================================
# Scenes 3, 4, 6, 8: the people and objects, by phase (D-476, D-487, D-490)
# =================================================================================================================================
T = "c3-04-lily-people"
LILY_NPC = []


def phased(mp, ent, phases, extra_after=None, eid=None):
    """phases: list of (name, when, lines, kind) with lines a list of line dicts; one event per phase."""
    eid = eid or ent
    for name, when, lines, after in phases:
        did = dialogue("c3-lily", "c3-%s-%s" % (eid, name), lines)
        acts = [say(did)] + (after or [])
        event(T, "c3-talk-%s-%s" % (eid, name), interact(mp, ent), acts, when=when)


def smith(speaker, line):  # his line is the menu's prompt: the line, then the smith menu (D-411)
    return [menu(speaker, L(speaker, line["text"]), ["blacksmith"])]


# --- Inside Manor ---
phased("lily-inside-manor", "morgana", [
    ("s1", S1, [L("morgana", "Welcome to the Restful Lily, darlings. Stay as long as you like. Everyone does. And you simply must sit for a portrait when you get the chance.")], None),
    ("s2", S2, [L("morgana", "I've already started your portraits, darlings. All I need now is for you to hold very, very still.")], None)])
for name, when, text in (("s1", S1, "Oh I've been here a month. Or is it two? Funny, I've never been so rested and so tired at once."),
                         ("s2", S2, "Morgana's painting me tomorrow. She says once it's finished, I'll never have to leave.")):
    event(T, "c3-talk-gorba-" + name, interact("lily-inside-manor", "gorba"), [menu("gorba", L("gorba", text), ["blacksmith"])], when=when)
phased("lily-inside-manor", "spa-attendant", [
    ("s1", S1, [L("spa-attendant", "Welcome, welcome! Stay as long as you like. No one ever wants to leave the Lily. Oh, and mind your jewelry. There's a squirrel about who adores everything shiny.")], None),
    ("s2", S2, [L("spa-attendant", "Oh, you're still here! Wonderful! Rooms open up all the time. Guests just... stop needing them.")], None)])
phased("lily-inside-manor", "lily-ledger", [("all", ANY3, [N("Names fill page after page, going back years. Almost none are marked as checked out.")], None)])
phased("lily-inside-manor", "lily-luggage", [("all", ANY3, [N("Trunks and bags, piled beside the settee. Still packed, and still tagged with their owners' names. I wonder when they're checking out.")], None)])

# --- Courtyard ---
phased("lily-courtyard", "cyrena", [
    ("s1", S1, [L("cyrena", "Oh my waters have seen so much. I remember a pair of sisters who first blessed the spring here! But no one has prayed at my waters in a very long time.")], None),
    ("s2", S2, [L("cyrena", "Oh, my waters have felt their magic. Morgana's is winter: she freezes you where you stand. And Azirssa burns you, then mends her own wounds.")], None),
    ("ep", EP, [L("cyrena", "Oh, my waters feel so light again! The sisters are home, and someone prayed at my spring this morning. Thank you, heroes.")], None)])
event(T, "c3-talk-ambrosia-s1", interact("lily-courtyard", "ambrosia"), [say(dialogue("c3-lily", "c3-ambrosia-s1", [LB("Ambrosia", "Mmm... I'm as old as this land, young ones. I remember when the twins watched over the temple. My roots run so deep that sometimes, far below, I can still feel them stirring.")]))], when=S1)
event(T, "c3-talk-ambrosia-s2", interact("lily-courtyard", "ambrosia"), [say(dialogue("c3-lily", "c3-ambrosia-s2", [LB("Ambrosia", "Mmm... Greensong's magic is rot and thorns, young ones. Her spores will sicken you, and her vines will hold you fast. Even my roots shrink from her.")]))], when=S2)
# the epilogue: his line, the question, Yes warps the party home as Sprigg's farewell did (D-350, D-490)
dialogue("c3-lily", "c3-ambrosia-ep", [LB("Ambrosia", "Mmm... the land breathes easy again, young ones. I can feel the sisters' magic in my roots, warm and whole.")])
dialogue("c3-lily", "c3-ambrosia-yes", [LB("Ambrosia", "Then close your eyes, young ones. The roots will carry you.")])
dialogue("c3-lily", "c3-ambrosia-no", [LB("Ambrosia", "Take your time. The garden will wait.")])
event(T, "c3-talk-ambrosia-ep", interact("lily-courtyard", "ambrosia"), [
    say("c3-ambrosia-ep"),
    {"do": "ask", "line": LB("Ambrosia", "Ishetar is far, but my roots reach farther. Shall I send you home?"),
     "choices": [{"label": "Yes", "then": [say("c3-ambrosia-yes"), {"do": "warp", "map": "ishetar-town", "spot": "gate-inside", "facing": "up"}]},
                 {"label": "No", "then": [say("c3-ambrosia-no")]}]}], when=EP)
# Cheeks (D-476, D-487, D-490)
dialogue("c3-lily", "c3-cheeks-first", [L("cheeks", "Shiny? You have shiny? Cheeks likes shiny. Best stash in whole garden. Not telling where!")])
dialogue("c3-lily", "c3-cheeks-key", [L("cheeks", "Big shiny key? Sun and moon on it? ...Fine. Cheeks found it. Tried to crack it. Not a nut. Take it."), N("*Cheeks hands over the Temple Key*")])
dialogue("c3-lily", "c3-cheeks-s2", [L("cheeks", "Cheeks sees everything. Gardener lady buries things in her shed. Not nuts. Cheeks checked.")])
dialogue("c3-lily", "c3-cheeks-ep", [L("cheeks", "Bad ladies gone. Cheeks gets whole garden now. All the shiny too.")])
event(T, "c3-talk-cheeks-key", interact("lily-courtyard", "cheeks"), [say("c3-cheeks-key"), {"do": "setFlag", "flag": "temple_key"}],
      when=A(S1, {"flag": "temple_doors_seen"}, {"notFlag": "temple_key"}))
event(T, "c3-talk-cheeks-first", interact("lily-courtyard", "cheeks"), [say("c3-cheeks-first")], when=S1)
event(T, "c3-talk-cheeks-s2", interact("lily-courtyard", "cheeks"), [say("c3-cheeks-s2")], when=S2)
event(T, "c3-talk-cheeks-ep", interact("lily-courtyard", "cheeks"), [say("c3-cheeks-ep")], when=EP)
phased("lily-courtyard", "lily-plaque", [("all", ANY3, [N("A dedication carved into the colonnade: 'The Temple of the Restful Lily.' Someone has painted over the word 'Temple'.")], None)])
phased("lily-courtyard", "lily-offering-bowl", [("all", ANY3, [N("A stone offering bowl beside the spring. Coins and trinkets once filled it. Now it holds a few coppers... and a scattering of nut shells.")], None)])
phased("lily-courtyard", "lily-dial", [("all", ANY3, [N("A sundial carved with a sun and a crescent moon. Odd... its shadow points the same way, no matter where the sun is.")], None)])
# Sehanine's shrine: the Lily's save shrine (D-411, D-445). The spec gives it no lines: the engine's own shrine text.
event(T, "c3-sehanine-shrine", interact("lily-courtyard", "sehanine-shrine"), [
    {"do": "rest"}, {"do": "say", "lines": [LB("Shrine", "@town.shrine.rest")]},
    {"do": "ask", "line": LB("Shrine", "@town.shrine.ask"), "choices": [{"label": "Yes", "then": [{"do": "service", "service": "save"}]}, {"label": "No", "then": []}]}])

# --- Temple yard ---
phased("lily-left-outside", "greensong", [
    ("s1", S1, [L("greensong", "Mind the lawns, dears, they're freshly trimmed. And do stay clear of that old ruin. It's crumbling, and simply not safe for guests.")], None),
    ("s2", S2, [L("greensong", "Such healthy guests, dears. You'd do wonders for my garden.")], None)])
phased("lily-left-outside", "th0l", [
    ("s1", S1, [L("th0l", "I came here for a reason. I was investigating something. But I just can't remember... I try not to take the treatments, though. Something about them feels off.")], None),
    ("s2", S2, [L("th0l", "It's coming back to me. I was sent by the Peregrine Society. Because something evil is happening here.")], None)])
phased("lily-left-outside", "saeth", [
    ("s1", S1, [L("saeth", "I came all this way to pray at the twins' temple, and the doors are sealed shut. Greensong says it isn't safe.")], None),
    ("s2", S2, [L("saeth", "Greensong won't let anyone near her potting shed. She says the soil is... special.")], None)])
phased("lily-left-outside", "lily-statue", [("all", ANY3, [N("A weathered statue of two women, one crowned with the sun, the other with the moon. Their faces have been smashed away.")], None)])
DOORS = ["lily-temple-doors-%d" % i for i in range(1, 5)]
dialogue("c3-lily", "c3-doors-sealed", [N("Heavy wooden doors, sealed with a lock shaped like a sun and moon. The keyhole is empty. Tiny claw marks scratch the wood all around it, and an acorn lies on the step.")])
dialogue("c3-lily", "c3-doors-open", [N("*The Temple Key fits the sun-and-moon lock. With a deep groan, the doors swing open.*")])
event(T, "c3-doors-sealed", interact("lily-left-outside", *DOORS), [say("c3-doors-sealed"), {"do": "setFlag", "flag": "temple_doors_seen"}],
      when=A(ANY3, {"notFlag": "temple_key"}))
event(T, "c3-doors-open", interact("lily-left-outside", *DOORS), [
    say("c3-doors-open"), {"do": "setFlag", "flag": "temple_door_ajar"}, {"do": "wait", "ms": 500},
    {"do": "setFlag", "flag": "temple_door_half"}, {"do": "wait", "ms": 500}, {"do": "setFlag", "flag": "temple_open"}],
    when=A(ANY3, {"flag": "temple_key"}, {"notFlag": "temple_open"}))

# --- Tower ---
phased("lily-right-outside", "azirssa", [
    ("s1", S1, [L("azirssa", "You look weary from the road, darlings. Come up to the tower for one of my restorative treatments. You'll feel... lighter.")], None),
    ("s2", S2, [L("azirssa", "Still haven't tried a treatment, darlings? Pity. I've already labelled your vials.")], None)])
phased("lily-right-outside", "morty", [
    ("s1", S1, [L("morty", "Grrr... The mistress says guests are to relax. So relax."), N("*For a moment, his eyes flash like embers.*")], None),
    ("s2", S2, [L("morty", "Grrr... The mistress says not to bite the guests. Yet."), N("*Smoke curls from between his teeth.*")], None)])
phased("lily-right-outside", "manservant", [
    ("s1", S1, [L("manservant", "Forgive me, I'm a bit slow today. I've served the mistresses for... years? Some mornings I can't recall my own name.")], None),
    ("s2", S2, [L("manservant", "The mistress gave me another treatment today. She says my vial is nearly full. I'm so... tired.")], None)])
phased("lily-right-outside", "lily-brazier", [("all", ANY3, [N("A brass brazier, burning bright. Strange... hold your hands to it, and you feel no warmth at all.")], None)])
phased("lily-right-outside", "lily-crates", [("all", ANY3, [N("Crates stacked against the tower wall, packed with fresh canvas and pots of paint. Enough for a hundred portraits.")], None)])

# --- the epilogue's people, in the Courtyard (D-490) ---
dialogue("c3-epilogue", "c3-sylvarie-ep", [L("sylvarie", "Thank you, heroes. And you're right about strange, devilish magic. A powerful force has awoken in the east, and it grows stronger by the day.")])
dialogue("c3-epilogue", "c3-solara-ep", [L("solara", "We've felt something terrible on the horizon. Ishetar will need to be ready to face a new threat in the Spring. You'll need as many allies as you can get. And you can count us among them.")])
dialogue("c3-epilogue", "c3-th0l-ep", [L("th0l", "My memory's back, all of it. The Peregrine Society will hear what you did here, and they won't forget Ishetar's help."), L("th0l", "Also...Azrael. Are you single?")])
dialogue("c3-epilogue", "c3-saeth-ep", [L("saeth", "The temple's open, and the sisters are back. I finally got to pray here. It was worth the wait.")])
dialogue("c3-epilogue", "c3-attendant-ep", [L("spa-attendant", "I've worked here for years, and I just realized I've never been paid. Not once. I'm going home.")])
for ent, did in (("sylvarie-epilogue", "c3-sylvarie-ep"), ("solara-epilogue", "c3-solara-ep"), ("th0l-epilogue", "c3-th0l-ep"),
                 ("saeth-epilogue", "c3-saeth-ep"), ("spa-attendant-epilogue", "c3-attendant-ep")):
    event(T, "c3-talk-" + ent, interact("lily-courtyard", ent), [say(did)], when=EP)
event(T, "c3-talk-gorba-ep", interact("lily-courtyard", "gorba-epilogue"), [menu("gorba", L("gorba", "Two months, and I'd have sworn it was a week. Thank you, friends. I'll stay a while to recover properly, and keep the sisters safe. Now, what can I forge for you?"), ["blacksmith"])], when=EP)

# =================================================================================================================================
# Scene 5: the dungeon below the temple (D-479 to D-483)
# =================================================================================================================================
T = "c3-05-dungeon"
INIT = N("Roll for Initiative!")
dialogue("c3-dungeon", "c3-fight1-scene", [
    L("sylvarie", "Guests? Down here? Oh no, no, no. You should be upstairs, resting. Everyone rests at the Lily."),
    L("lyra", "Those are the Moonweaver's vestments. She's one of the sisters from the statue!"),
    L("sylvarie", "There is no temple. There is only the Lily. Go back up and rest, darlings."),
    L("sombra", "Look at her eyes. Someone has put a powerful enchantment on her. This is the strange magic I was reading about."),
    L("sylvarie", "Please... I am Sylvarie, priestess of the Moonweaver. They took our temple. My sister... help her... help me..."),
    L("thump", "She's still in there, fighting it. Whatever holds her is wrapped around her spirit, not part of it."),
    L("sylvarie", "Shh. Hush now. Lie down, close your eyes, and stay. Stay forever."),
    L("rooker", "Whoever's pulling her strings is good. Really good. I hate that I'm impressed."),
    L("sylvarie", "You won't rest? Then the Lily will put you to rest."),
    L("vicas", "Listen up. Nobody kills her. We knock her down and break whatever's got hold of her."),
    L("sylvarie", "Yes... break it. Hurry, before it pulls me under again."),
    L("azrael", "Go easy on the priestess, got it. Her friends, though? Fair game."),
    INIT])
dialogue("c3-dungeon", "c3-fight1-retry", [INIT])
dialogue("c3-dungeon", "c3-fight1-win", [L("sylvarie", "Oh...I'm myself again. Oh what a terrible ordeal. And Solara. Oh please heroes, you MUST help Solara"), N("*Sylvarie collapses to the floor, unconscious.*")])
event(T, "c3-fight1-enter", {"on": "enterMap", "map": "dungeon-room-1"}, [
    {"do": "if", "cond": {"flag": "fight1_scene_seen"}, "then": [say("c3-fight1-retry")], "else": [say("c3-fight1-scene"), {"do": "setFlag", "flag": "fight1_scene_seen"}]},
    {"do": "startBattle", "encounter": "sylvarie-hall"}], when=A(ANY3, {"notFlag": "fight1_won"}))
event(T, "c3-fight1-scene-win", {"on": "victoryScene", "encounter": "sylvarie-hall"}, [say("c3-fight1-win")])
event(T, "c3-fight1-victory", {"on": "victory", "encounter": "sylvarie-hall"},
      [{"do": "setFlag", "flag": "fight1_won"}, {"do": "warp", "map": "dungeon-room-1", "spot": "from-lily-left-outside", "facing": "up"}])
dialogue("c3-dungeon", "c3-fight2-scene", [
    L("solara", "Turn back. The mistresses don't allow guests down here."),
    L("rooker", "The mistresses? You mean our hostesses upstairs?"),
    L("solara", "Hags! The lot of them. And they stole our temple."),
    L("sombra", "Hags. That would explain a great deal."),
    L("solara", "No... no. The mistresses are kind. They let everyone rest. Rest forever."),
    L("thump", "The portraits. The vials. The fire with no warmth. It all comes back to them."),
    L("solara", "They feed on this place. On us. On every guest who stays."),
    L("lyra", "Then every guest upstairs is in danger."),
    L("solara", "Why fight it? Stay and rest. It doesn't hurt for long."),
    L("vicas", "We're not staying, and neither are you."),
    L("solara", "Then free me. Help us. We can still make this right."),
    L("azrael", "You heard the lady. Weapons out."),
    INIT])
event(T, "c3-fight2-enter", {"on": "enterMap", "map": "dungeon-room-2"}, [
    {"do": "if", "cond": {"flag": "fight2_scene_seen"}, "then": [say("c3-fight1-retry")], "else": [say("c3-fight2-scene"), {"do": "setFlag", "flag": "fight2_scene_seen"}]},
    {"do": "startBattle", "encounter": "solara-sanctum"}], when=A(ANY3, {"notFlag": "fight2_won"}))
dialogue("c3-dungeon", "c3-sisters-1", [L("solara", "It's gone... I'm myself again. Sylvarie? Where's my sister?")])
dialogue("c3-dungeon", "c3-sisters-2", [
    L("sylvarie", "Here, Solara. They freed me too."),
    L("lyra", "Dawnfather be praised. You're both safe."),
    L("solara", "Thanks to you. But the hags still hold the Lily."),
    L("azrael", "Not for long. Let's go up there and finish them."),
    L("sylvarie", "You can't. Each hag keeps a talisman that fuels her glamour. While she has it, no blade or spell can touch her."),
    L("sombra", "So the talismans are the real source of their power."),
    L("rooker", "So where are these talismans?"),
    L("solara", "Each keeps hers close, hidden in her own corner of the Lily."),
    L("thump", "Then we hunt them down, one by one."),
    L("sylvarie", "Find it and confront her with it. Her glamour will break, and she can be beaten."),
    L("solara", "We'll wait for you here. Go, and end this."),
    L("vicas", "You have our word.")])
event(T, "c3-fight2-victory", {"on": "victory", "encounter": "solara-sanctum"}, [
    {"do": "giveRune", "rune": "damage-rune"}, {"do": "say", "lines": [{"text": "@rune.found-damage"}]},
    {"do": "warp", "map": "dungeon-room-2", "spot": "from-dungeon-room-1", "facing": "up"},
    say("c3-sisters-1"), {"do": "setFlag", "flag": "sylvarie_in_room_2"},
    {"do": "moveEntity", "entity": "sylvarie-room-2", "path": [{"x": 10, "y": 17}, {"x": 10, "y": 16}, {"x": 10, "y": 15}]},
    say("c3-sisters-2"), {"do": "setFlag", "flag": "fight2_won"}])
dialogue("c3-dungeon", "c3-sylvarie-again", [L("sylvarie", "Find it and confront her with it. Her glamour will break, and she can be beaten.")])
dialogue("c3-dungeon", "c3-solara-again", [L("solara", "We'll wait for you here. Go, and end this.")])
event(T, "c3-sylvarie-again", interact("dungeon-room-2", "sylvarie-room-2"), [say("c3-sylvarie-again")], when={"flag": "fight2_won"})
event(T, "c3-solara-again", interact("dungeon-room-2", "solara"), [say("c3-solara-again")], when={"flag": "fight2_won"})
for enc in ("sylvarie-hall", "solara-sanctum", "greensong-yard", "azirssa-tower", "morgana-manor"):
    event(T, "c3-defeat-" + enc, {"on": "defeat", "encounter": enc},
          [{"do": "rest"}, {"do": "warp", "map": "lily-courtyard", "spot": "shrine-front", "facing": "left"}])

# =================================================================================================================================
# Scene 6 and 7: the three hiding places and the three hags' fights (D-487, D-490, D-494 to D-496)
# =================================================================================================================================
T = "c3-06-hags"
HAGS = {
    "greensong": dict(mp="lily-left-outside", spot="lily-shed", enc="greensong-yard", front="shed-front", name="Greensong",
                      s1="A tidy potting shed. The soil in its sacks is impossibly rich and dark, and something in it glimmers faintly.",
                      s2="The soil is full of bone meal and ash. Buried in it is a human heart, still faintly beating, with pale roots grown all through it. This must be Greensong's talisman.",
                      line="So you've been digging in my garden, dears. Good. It needs fresh compost.",
                      defeat=[("vicas", "That's for every guest she put in the ground."), ("azrael", "Fresh compost, she said. Gatekeeper take her."),
                              ("lyra", "We'll give them proper graves. Every last one."), ("thump", "The ground is quiet now. The spirits beneath it can finally rest."),
                              ("rooker", "I'm never trusting a well-kept lawn again."), ("sombra", "Fueling a glamour with a stolen heart. Fascinating, and utterly vile.")]),
    "azirssa": dict(mp="lily-right-outside", spot="lily-cabinet", enc="azirssa-tower", front="cabinet-front", name="Azirssa",
                    s1="A cabinet of small glass vials, each labelled with a guest's name. Most glow faintly. A few have gone dark. One drawer sits slightly ajar.",
                    s2="In the drawer sits one large vial, swirling with a sickly glow. Tiny faces press against the glass from inside, their mouths open in silent screams. This must be Azirssa's talisman.",
                    line="Clever darlings. No matter. I'll bottle what's left of you myself.",
                    defeat=[("vicas", "No more treatments. Not for anyone."), ("azrael", "Restorative treatment, huh? I feel great."),
                            ("lyra", "She called that healing. That's the part I can't forgive."), ("thump", "The voices in the vial have gone quiet. They're free."),
                            ("rooker", "Fire and healing in one witch. The Red Mantle will never believe this."),
                            ("sombra", "A brazier with no warmth, and a healer who only took. It all fits now.")]),
    "morgana": dict(mp="lily-inside-manor", spot="lily-easel", enc="morgana-manor", front="easel-front", name="Morgana",
                    s1="An unfinished portrait on an easel. The face is still blank, but the paint is fresh. Odd... the canvas is faintly warm to the touch.",
                    s2="Up close, the canvas isn't canvas at all. It's human skin, stretched tight and stitched at the edges. This must be Morgana's talisman.",
                    line="You found my canvas? Then hold still, darlings. I'll finish your portraits in ice.",
                    defeat=[("vicas", "Nobody else sits for her. Ever."), ("azrael", "Hold still, she said. Look who's not moving now."),
                            ("lyra", "So many faces. By the Sunrise, we'll learn every one of their names."),
                            ("thump", "The portraits... the spirits trapped in them are slipping free."),
                            ("rooker", "For the record, I was never sitting for that portrait."),
                            ("sombra", "Each hag fed on the guests in her own way. Morgana just made it look beautiful.")]),
}
ALL3 = {"all": [{"flag": "greensong_defeated"}, {"flag": "azirssa_defeated"}, {"flag": "morgana_defeated"}]}
dialogue("c3-hags", "c3-all-hags", [N("*With all three hags defeated, everyone reconvenes in the courtyard.*")])
for hid, h in HAGS.items():
    did1 = dialogue("c3-hags", "c3-%s-s1" % h["spot"], [N(h["s1"])])
    did2 = dialogue("c3-hags", "c3-%s-s2" % h["spot"], [N(h["s2"])])
    dfight = dialogue("c3-hags", "c3-%s-fight" % hid, [N(h["s2"]), L(hid, h["line"]), INIT])
    dwin = dialogue("c3-hags", "c3-%s-defeat" % hid, [L(s, t) for s, t in h["defeat"]])
    ents = [h["spot"]]
    event(T, "c3-%s-s1" % h["spot"], interact(h["mp"], *ents), [say(did1)], when=S1)
    event(T, "c3-%s-fight" % hid, interact(h["mp"], *ents), [say(dfight), {"do": "startBattle", "encounter": h["enc"]}],
          when=A(S2, {"notFlag": hid + "_defeated"}))
    event(T, "c3-%s-s2" % h["spot"], interact(h["mp"], *ents), [say(did2)], when=S12)
    event(T, "c3-%s-appear" % hid, {"on": "battleStart", "encounter": h["enc"]}, [{"do": "appear", "tag": "creatures", "frame": True}])
    event(T, "c3-%s-victory" % hid, {"on": "victory", "encounter": h["enc"]}, [
        {"do": "setFlag", "flag": hid + "_defeated"}, {"do": "warp", "map": h["mp"], "spot": h["front"], "facing": "up"}, say(dwin),
        {"do": "if", "cond": ALL3, "then": [say("c3-all-hags"), {"do": "setFlag", "flag": "all_hags_defeated"},
                                            {"do": "warp", "map": "lily-courtyard", "at": {"x": 11, "y": 10}, "facing": "up"}]}])


def dump(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


# =================================================================================================================================
# The older chapters' lines step aside for Chapter 3's (the first matching event in path order runs)
# =================================================================================================================================
OVERRIDDEN = {e for _, ents in HEROES.values() for e in ents} | {t[0] for t in TOWN} | {"sombra-library"}
NOT3 = {"not": {"chapterAtLeast": 3}}


def guard_older():
    n = 0
    for f in sorted(glob.glob(os.path.join(C, "events", "c[12]-*.json"))):
        raw = open(f).read()
        evs = json.loads(raw)
        touched = False
        for ev in evs:
            ts = [ev["trigger"]] if "trigger" in ev else ev.get("triggers", [])
            if not any(t.get("on") == "interact" and t.get("map") == "ishetar-town" and t.get("entity") in OVERRIDDEN for t in ts):
                continue
            if json.dumps(ev.get("when")).find('"chapterAtLeast": 3') >= 0:
                continue
            w = ev.get("when")
            ev["when"] = NOT3 if not w else {"all": [w, NOT3]}
            touched = True
            n += 1
        if touched:
            if json.dumps(json.loads(raw), indent=2, ensure_ascii=False) + "\n" != raw:
                # keep the file's own layout: edit the text, not the structure
                raise SystemExit("%s does not round-trip; edit it by hand" % f)
            dump(f, evs)
    return n


def main():
    for stem, items in DLG.items():
        dump(os.path.join(C, "dialogue", stem + ".json"), items)
    for stem, items in EVT.items():
        dump(os.path.join(C, "events", stem + ".json"), items)
    print("dialogue files %d, event files %d, older events guarded %d" % (len(DLG), len(EVT), guard_older()))


if __name__ == "__main__":
    main()
