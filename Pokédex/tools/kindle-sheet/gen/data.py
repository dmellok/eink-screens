"""Assemble one Pokédex sheet's data from cached PokéAPI responses.

Rules reconstructed from the Kanto (kindle-pw) sheets; generation-specific
choices live in GENS. See README-notes in the report for the reasoning.
"""
import re
from fetch import api

TYPE_ORDER = ["normal", "fire", "water", "electric", "grass", "ice", "fighting", "poison",
              "ground", "flying", "psychic", "bug", "rock", "ghost", "dragon", "dark", "steel", "fairy"]
GEN_NUM = {"generation-i": 1, "generation-ii": 2, "generation-iii": 3, "generation-iv": 4,
           "generation-v": 5, "generation-vi": 6, "generation-vii": 7, "generation-viii": 8,
           "generation-ix": 9}
# types that exist in each generation's chart
GEN_TYPES = {1: TYPE_ORDER[:15], 2: TYPE_ORDER[:17]}

GENS = {
    1: dict(roman="I", max_id=151, version_group="red-blue", learn_label="RED / BLUE",
            flavor_version="red", gen_name="generation-i",
            # The Kanto set used the current (modern) types for the badges and then
            # dropped any type the Gen I chart lacks for the matchup (Clefairy's header
            # is empty, Magnemite shows ELECTRIC only). Reproduced for validation.
            types_mode="modern",
            # Kanto kept the evolution condition of a species whose later-gen parent was
            # filtered out (Pikachu shows FRIENDSHIP from Pichu). Reproduced for validation.
            keep_orphan_condition=True),
    2: dict(roman="II", max_id=251, version_group="gold-silver", learn_label="GOLD / SILVER",
            flavor_version="gold", gen_name="generation-ii",
            types_mode="past",  # Gen II types from past_types (Togepi Normal, Marill Water)
            keep_orphan_condition=False),
}

STAT_KEYS = [("hp", "HP"), ("attack", "ATTACK"), ("defense", "DEFENSE"),
             ("special-attack", "SP.ATK"), ("special-defense", "SP.DEF"), ("speed", "SPEED")]
EV_LABEL = {"hp": "HP", "attack": "ATK", "defense": "DEF", "special-attack": "SP.ATK",
            "special-defense": "SP.DEF", "speed": "SPEED"}
GROWTH = {"medium": "MEDIUM", "medium-slow": "MED.SLOW", "slow": "SLOW", "fast": "FAST",
          "slow-then-very-fast": "ERRATIC", "fast-then-very-slow": "FLUCTUATING"}


def _id(url):
    return int(url.rstrip("/").split("/")[-1])


def en(names, key="name"):
    for n in names:
        if n["language"]["name"] == "en":
            return n[key]
    return None


def ident_label(s):
    """'rough-terrain' -> 'ROUGH TERRAIN' (how the Kanto sheets turn identifiers into labels)."""
    return s.replace("-", " ").upper()


def fmt_num(x):
    s = ("%.1f" % x).rstrip("0").rstrip(".")
    return s


# ---------------------------------------------------------------- type chart
_chart_cache = {}


def type_chart(gen):
    """chart[att][def] -> multiplier, built from PokeAPI damage relations as of `gen`."""
    if gen in _chart_cache:
        return _chart_cache[gen]
    names = GEN_TYPES[gen]
    chart = {a: {d: 1.0 for d in names} for a in names}
    for a in names:
        t = api("type/" + a)
        rel = t["damage_relations"]
        # past_damage_relations entries hold the relations used up to and including that generation
        best = None
        for p in t.get("past_damage_relations", []):
            g = GEN_NUM[p["generation"]["name"]]
            if g >= gen and (best is None or g < best[0]):
                best = (g, p["damage_relations"])
        if best:
            rel = best[1]
        for key, mult in (("double_damage_to", 2.0), ("half_damage_to", 0.5), ("no_damage_to", 0.0)):
            for d in rel[key]:
                if d["name"] in chart[a]:
                    chart[a][d["name"]] = mult
    _chart_cache[gen] = chart
    return chart


def matchup(types, gen):
    chart = type_chart(gen)
    names = GEN_TYPES[gen]
    dt = [t for t in types if t in names]
    weak, resist, immune = [], [], []
    for a in names:
        m = 1.0
        for d in dt:
            m *= chart[a][d]
        if m == 0:
            immune.append((a, m))
        elif m > 1:
            weak.append((a, m))
        elif m < 1:
            resist.append((a, m))
    order = {t: i for i, t in enumerate(TYPE_ORDER)}
    weak.sort(key=lambda x: (-x[1], order[x[0]]))
    resist.sort(key=lambda x: (x[1], order[x[0]]))
    immune.sort(key=lambda x: order[x[0]])
    return dt, weak, resist, immune


def mult_label(m):
    return {4.0: "x4", 2.0: "x2", 0.5: "x½", 0.25: "x¼", 0.0: "x0"}[m]


# ---------------------------------------------------------------- evolution
def _item_name(name):
    try:
        return en(api("item/" + name)["names"]).replace("\u2019", "'").upper()
    except Exception:
        return ident_label(name)


def _detail_for(details, cfg):
    """Pick the evolution detail that applies in this generation's games."""
    if not details:
        return None
    vg_pref = ["red-blue", "gold-silver"] if cfg["max_id"] > 151 else ["red-blue"]
    for d in details:
        if (d.get("version_group") or {}).get("name") in vg_pref:
            return d
    for d in details:
        if d.get("is_default"):
            return d
    return details[0]


def condition_text(d):
    if d is None:
        return ""
    trig = d["trigger"]["name"]
    item = d.get("item")
    held = d.get("held_item")
    tod = d.get("time_of_day") or ""
    parts = []
    if trig == "level-up":
        if d.get("min_level"):
            parts.append("LV.%d" % d["min_level"])
            rps = d.get("relative_physical_stats")
            if rps is not None:
                parts.append({1: "ATK>DEF", -1: "ATK<DEF", 0: "ATK=DEF"}[rps])
        if d.get("min_happiness"):
            parts.append("FRIENDSHIP")
        if d.get("min_level") is None and d.get("relative_physical_stats") is not None:
            parts.append({1: "ATK>DEF", -1: "ATK<DEF", 0: "ATK=DEF"}[d["relative_physical_stats"]])
        if held:
            parts.append("HOLD " + _item_name(held["name"]))
        if d.get("known_move"):
            parts.append("KNOWS " + ident_label(d["known_move"]["name"]))
        if d.get("party_species"):
            parts.append("WITH " + ident_label(d["party_species"]["name"]))
        if tod in ("day", "night"):
            parts.append(tod.upper())
        if not parts:
            parts.append("LEVEL UP")
        return " ".join(parts)
    if trig == "trade":
        return "TRADE" + (" + " + _item_name(held["name"]) if held else "")
    if trig == "use-item":
        return _item_name(item["name"])
    return ident_label(trig)


def evolution(species, cfg):
    """Path from the (filtered) root to this species, plus this species' direct children.
    Returns list of stages; each stage is a list of nodes {id,name,cond,current}."""
    chain = api(species["evolution_chain"]["url"])["chain"]
    me = species["id"]
    max_id = cfg["max_id"]

    def node_id(n):
        return _id(n["species"]["url"])

    # find path root->me in the unfiltered tree
    def find(n, path):
        path = path + [n]
        if node_id(n) == me:
            return path
        for c in n["evolves_to"]:
            r = find(c, path)
            if r:
                return r
        return None

    path = find(chain, [])
    kept = [n for n in path if node_id(n) <= max_id]
    me_node = path[-1]
    children = [c for c in me_node["evolves_to"] if node_id(c) <= max_id]

    def mk(n, current=False):
        sid = node_id(n)
        parent_kept = True
        # condition shown under a node = how it evolves from its parent
        idx = path.index(n) if n in path else None
        if idx is not None and idx > 0:
            parent_kept = node_id(path[idx - 1]) <= max_id
        elif idx == 0:
            parent_kept = False
        cond = condition_text(_detail_for(n["evolution_details"], cfg))
        if (idx is not None) and not parent_kept and not cfg["keep_orphan_condition"]:
            cond = ""
        return dict(id=sid, name=n["species"]["name"], cond=cond, current=current)

    stages = [[mk(n, current=(node_id(n) == me))] for n in kept]
    if children:
        stages.append([mk(c) for c in children])
    if len(stages) == 1:
        return []
    return stages


# ---------------------------------------------------------------- learnset
def learnset(pokemon, cfg):
    vg = cfg["version_group"]
    rows = []
    for m in pokemon["moves"]:
        for d in m["version_group_details"]:
            if d["version_group"]["name"] == vg and d["move_learn_method"]["name"] == "level-up":
                rows.append((d["level_learned_at"], m["move"]))
    rows.sort(key=lambda r: r[0])  # stable: ties keep PokeAPI's move order
    out = []
    for lvl, mv in rows[:10]:
        name = en(api(mv["url"])["names"]) or mv["name"]
        out.append(("—" if lvl <= 1 else "L%d" % lvl, name.upper()))
    return out


# ---------------------------------------------------------------- flavour
def flavor(species, version):
    for f in species["flavor_text_entries"]:
        if f["language"]["name"] == "en" and f["version"]["name"] == version:
            t = f["flavor_text"]
            t = t.replace("­\n", "").replace("­\x0c", "").replace("­", "")
            t = re.sub(r"(?<=\w)-[\n\x0c\r]+(?=\w)", "-", t)  # hyphenated word split over two lines: eye-patterned
            t = re.sub(r"[\n\x0c\r]+", " ", t)
            t = re.sub(r" +", " ", t).strip()
            return t
    return ""


def display_name(pokemon_name):
    if pokemon_name == "ho-oh":
        return "HO-OH"
    return ident_label(pokemon_name)


def types_for(p, cfg):
    cur = [t["type"]["name"] for t in sorted(p["types"], key=lambda t: t["slot"])]
    if cfg["types_mode"] == "modern":
        return cur
    gen = GEN_NUM[cfg["gen_name"]]
    best = None
    for pt in p.get("past_types", []):
        g = GEN_NUM[pt["generation"]["name"]]
        if g >= gen and (best is None or g < best[0]):
            best = (g, [t["type"]["name"] for t in sorted(pt["types"], key=lambda t: t["slot"])])
    return best[1] if best else cur


def build(pid, gen):
    cfg = GENS[gen]
    p = api("pokemon/%d" % pid)
    s = api("pokemon-species/%d" % pid)
    types = types_for(p, cfg)
    gnum = GEN_NUM[cfg["gen_name"]]
    mt_types, weak, resist, immune = matchup(types, gnum)
    stats = {x["stat"]["name"]: x["base_stat"] for x in p["stats"]}
    evs = [(x["stat"]["name"], x["effort"]) for x in p["stats"] if x["effort"]]
    gr = s["gender_rate"]
    gender = "NONE" if gr < 0 else fmt_num((8 - gr) / 8 * 100) + "% M"
    abilities = [a for a in sorted(p["abilities"], key=lambda a: a["slot"]) if not a["is_hidden"]]
    ab_names = []
    for a in abilities:
        nm = en(api(a["ability"]["url"])["names"]) or a["ability"]["name"]
        ab_names.append(nm.upper())
    return dict(
        id=pid, slug=s["name"], name=display_name(p["name"]),
        genus=en(s["genera"], "genus") or "",
        gen_roman=cfg["roman"],
        sprite="pokemon/%d.png" % pid,
        types=types, legendary=bool(s["is_legendary"] or s["is_mythical"]),
        stats=[(lbl, stats[k]) for k, lbl in STAT_KEYS],
        total=sum(stats[k] for k, _ in STAT_KEYS),
        ev=" ".join("%s +%d" % (EV_LABEL[k], v) for k, v in evs),
        egg=" / ".join(ident_label(e["name"]) for e in s["egg_groups"]),
        hatch="%d cyc" % s["hatch_counter"],
        gender=gender,
        ht=fmt_num(p["height"] / 10) + " m",
        wt=fmt_num(p["weight"] / 10) + " kg",
        exp=str(p["base_experience"]),
        catch=str(s["capture_rate"]),
        habitat=ident_label(s["habitat"]["name"]) if s["habitat"] else "-",
        growth=GROWTH.get(s["growth_rate"]["name"], ident_label(s["growth_rate"]["name"])),
        friendship=str(s["base_happiness"]),
        evolution=evolution(s, cfg),
        learn=learnset(p, cfg), learn_label=cfg["learn_label"],
        dex=flavor(s, cfg["flavor_version"]),
        mt_types=mt_types, weak=weak, resist=resist, immune=immune,
        ability=" / ".join(ab_names),
    )
