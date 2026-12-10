"""Cached, polite fetches from PokeAPI and the PokeAPI/sprites repo."""
import hashlib, json, os, re, time
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
API = "https://pokeapi.co/api/v2/"
SPRITES = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/"
_session = requests.Session()
_session.headers["User-Agent"] = "pokedex-sheet-renderer/1.0 (personal, cached)"
_last = [0.0]


def _polite():
    dt = time.time() - _last[0]
    if dt < 0.25:
        time.sleep(0.25 - dt)
    _last[0] = time.time()


def _safe(name):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_")


def api(path):
    """GET a PokeAPI resource (path like 'pokemon/25' or a full URL); cached as JSON."""
    if path.startswith("http"):
        path = path[len(API):] if path.startswith(API) else path
    path = path.strip("/")
    fn = os.path.join(CACHE, "api", _safe(path) + ".json")
    if os.path.exists(fn):
        with open(fn) as f:
            return json.load(f)
    _polite()
    r = _session.get(API + path + "/", timeout=30)
    r.raise_for_status()
    data = r.json()
    tmp = fn + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f)
    os.replace(tmp, fn)
    return data


def sprite(rel):
    """Fetch a sprite file relative to sprites/ (e.g. 'pokemon/versions/generation-i/red-blue/25.png').
    Returns the local path, or None if it does not exist upstream."""
    fn = os.path.join(CACHE, "sprites", _safe(rel))
    miss = fn + ".missing"
    if os.path.exists(fn):
        return fn
    if os.path.exists(miss):
        return None
    _polite()
    r = _session.get(SPRITES + rel, timeout=30)
    if r.status_code == 404:
        open(miss, "w").close()
        return None
    r.raise_for_status()
    with open(fn + ".tmp", "wb") as f:
        f.write(r.content)
    os.replace(fn + ".tmp", fn)
    return fn
