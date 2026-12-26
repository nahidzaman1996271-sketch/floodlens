"""Build the four tile maps used by index.html.

Real: road lines, bridges and river shapes, from OpenStreetMap
(© OpenStreetMap contributors, ODbL). Simulated: land heights, river levels,
homes and shelters.

Each place is an 80 x 80 grid of 50 m tiles. Land height follows the same rule
as floodlens.data.synthetic (0.25 m per tile away from the river, up to 9 m,
plus small random variation and raised shelter ground), starting from a 1 m
river bank. The project's own forecast and flood-fill code then decide the hour
each tile floods, from hour 0 (the last gauge reading) to hour 72.

Usage:
  python scripts/build_sim_maps.py --raw DIR --fetch   # download, then build
  python scripts/build_sim_maps.py --raw DIR           # build from saved data
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from floodlens.data.synthetic import (  # noqa: E402
    DANGER_LEVEL_M, RIVER_BASELINE_M, SEVERE_LEVEL_M, generate_scenario)
from floodlens.models.flood_propagation import flood_extent_for_level  # noqa: E402
from floodlens.models.water_level_forecast import forecast_water_level  # noqa: E402

N = 80
CELL = 50.0
BANK_M = 1.0
START_EARLIER_H = 15      # hour 0 is 15 h before the main demo's "now", ahead of the surge
WALK_KMH = 3.0
HORIZON = 72
OVERPASS = ("https://overpass-api.de/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter")

ROAD_CLASS = {"trunk": 0, "primary": 0, "secondary": 0, "trunk_link": 0, "primary_link": 0,
              "secondary_link": 0, "tertiary": 1, "tertiary_link": 1, "unclassified": 1,
              "residential": 2, "living_street": 2, "track": 2, "path": 2, "footway": 2,
              "pedestrian": 2, "road": 2}

# rivers: OSM ids of the main river shapes that start the flood.
# shelters: (tile x, tile y, English name, Bangla name, capacity); names are invented.
PLACES = {
    "sunamganj": dict(
        center=(25.066, 91.405), rivers=[243876727, 243878281], danger=6.50, severe=8.00,
        name="Sunamganj (Surma River)", bn="সুনামগঞ্জ (সুরমা নদী)", seed=11,
        shelters=[(31, 41, "Town School Shelter", "শহর বিদ্যালয় আশ্রয়কেন্দ্র", 850),
                  (62, 65, "South Road High Ground Shelter", "দক্ষিণ সড়ক উঁচু আশ্রয়কেন্দ্র", 1200),
                  (34, 8, "North Bank Shelter", "উত্তর পাড় আশ্রয়কেন্দ্র", 600)]),
    "kurigram": dict(
        center=(25.8152, 89.7339), rivers=[1439569], danger=6.80, severe=8.20,
        name="Jatrapur, Kurigram (Brahmaputra River)", bn="যাত্রাপুর, কুড়িগ্রাম (ব্রহ্মপুত্র নদ)", seed=12,
        shelters=[(42, 34, "Jatrapur School Shelter", "যাত্রাপুর বিদ্যালয় আশ্রয়কেন্দ্র", 1100),
                  (12, 50, "West Village High Ground Shelter", "পশ্চিম গ্রাম উঁচু আশ্রয়কেন্দ্র", 900)]),
    "sirajganj": dict(
        center=(24.453, 89.715), rivers=[3231279], danger=13.35, severe=14.50,
        name="Sirajganj (Jamuna River)", bn="সিরাজগঞ্জ (যমুনা নদী)", seed=13,
        shelters=[(35, 43, "Embankment Road Shelter", "বাঁধ সড়ক আশ্রয়কেন্দ্র", 1500),
                  (10, 22, "West Town High Ground Shelter", "পশ্চিম শহর উঁচু আশ্রয়কেন্দ্র", 1000)]),
    "sylhet": dict(
        center=(24.893, 91.868), rivers=[749025316], danger=9.20, severe=10.50,
        name="Sylhet City (Surma River)", bn="সিলেট শহর (সুরমা নদী)", seed=14,
        shelters=[(41, 36, "City Centre Shelter", "শহর কেন্দ্র আশ্রয়কেন্দ্র", 1350),
                  (62, 12, "North-East High Ground Shelter", "উত্তর-পূর্ব উঁচু আশ্রয়কেন্দ্র", 1000),
                  (38, 72, "South Bank Shelter", "দক্ষিণ পাড় আশ্রয়কেন্দ্র", 900)]),
}

HOMES = {  # invented names, ids follow the main demo
    "sunamganj": [("B0002", "Abdul Karim Homestead", "আব্দুল করিমের পরিবার"),
                  ("B0003", "Rafiqul Islam Homestead", "রফিকুল ইসলামের বাড়ি"),
                  ("B0004", "Nurul Haque Homestead", "নুরুল হকের বাড়ি"),
                  ("B0005", "Fatema Begum Homestead", "ফাতেমা বেগমের পরিবার"),
                  ("B0014", "Bazaar Ghat Clinic", "বাজারঘাট ক্লিনিক"),
                  ("B0022", "Sobhan Mia Homestead", "সোবহান মিয়ার বাড়ি"),
                  ("B0035", "Delwar Hossain Homestead", "দেলোয়ার হোসেনের বাড়ি"),
                  ("B0041", "Amina Khatun Homestead", "আমিনা খাতুনের বাড়ি")],
    "kurigram": [("B0101", "Rahim Sheikh Homestead", "রহিম শেখের বাড়ি"),
                 ("B0102", "Halima Khatun Homestead", "হালিমা খাতুনের বাড়ি"),
                 ("B0103", "Jobbar Ali Homestead", "জব্বার আলীর বাড়ি"),
                 ("B0104", "Sufia Begum Homestead", "সুফিয়া বেগমের বাড়ি"),
                 ("B0105", "Village Clinic", "গ্রাম ক্লিনিক"),
                 ("B0106", "Kashem Mia Homestead", "কাশেম মিয়ার বাড়ি"),
                 ("B0107", "Rokeya Banu Homestead", "রোকেয়া বানুর বাড়ি"),
                 ("B0108", "Moslem Uddin Homestead", "মোসলেম উদ্দিনের বাড়ি")],
    "sirajganj": [("B0201", "Mokhlesur Rahman Homestead", "মোখলেসুর রহমানের বাড়ি"),
                  ("B0202", "Shirin Akter Homestead", "শিরিন আক্তারের বাড়ি"),
                  ("B0203", "Badsha Mia Homestead", "বাদশা মিয়ার বাড়ি"),
                  ("B0204", "Nasima Begum Homestead", "নাসিমা বেগমের বাড়ি"),
                  ("B0205", "Town Clinic", "শহর ক্লিনিক"),
                  ("B0206", "Hatem Ali Homestead", "হাতেম আলীর বাড়ি"),
                  ("B0207", "Kulsum Bibi Homestead", "কুলসুম বিবির বাড়ি"),
                  ("B0208", "Anwar Hossain Homestead", "আনোয়ার হোসেনের বাড়ি")],
    "sylhet": [("B0301", "Jalal Ahmed Homestead", "জালাল আহমদের বাড়ি"),
               ("B0302", "Rahela Begum Homestead", "রাহেলা বেগমের বাড়ি"),
               ("B0303", "Kamrul Hasan Homestead", "কামরুল হাসানের বাড়ি"),
               ("B0304", "Shahana Parvin Homestead", "শাহানা পারভীনের বাড়ি"),
               ("B0305", "Town Clinic", "শহর ক্লিনিক"),
               ("B0306", "Abdul Mannan Homestead", "আব্দুল মান্নানের বাড়ি"),
               ("B0307", "Nazma Khatun Homestead", "নাজমা খাতুনের বাড়ি"),
               ("B0308", "Tofazzal Ali Homestead", "তোফাজ্জল আলীর বাড়ি")],
}
HOME_TARGET_HOURS = [2, 4, 7, 10, 14, 20, 30, None]  # wanted spread of first-flood hours


def fetch(key: str, raw: Path) -> None:
    lat, lon = PLACES[key]["center"]
    dy = 2100 / 111320
    dx = dy / math.cos(math.radians(lat))
    b = f"{lat - dy},{lon - dx},{lat + dy},{lon + dx}"
    q = (f'[out:json][timeout:40];way["highway"]({b});out geom;'
         f'(way["natural"="water"]({b});relation["natural"="water"]({b}););out geom;')
    for attempt in range(6):
        try:
            req = urllib.request.Request(
                OVERPASS[attempt % 2], data=urllib.parse.urlencode({"data": q}).encode(),
                headers={"User-Agent": "osm-tile-builder/1.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
            json.loads(data)
            (raw / f"{key}.json").write_bytes(data)
            return
        except Exception as exc:  # network retry; the last failure is raised
            if attempt == 5:
                raise
            print(key, "retry", exc)
            time.sleep(3)


def fill(rings: list) -> np.ndarray:
    """Even-odd fill of closed rings on tile centres (holes handled naturally)."""
    ys, xs = np.mgrid[0:N, 0:N] + 0.5
    hits = np.zeros((N, N), int)
    for ring in rings:
        for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
            if y1 != y2 and max(y1, y2) >= 0 and min(y1, y2) <= N:
                hits += ((y1 > ys) != (y2 > ys)) & (xs < (x2 - x1) * (ys - y1) / (y2 - y1) + x1)
    return hits % 2 == 1


def river_distance(river: np.ndarray) -> np.ndarray:
    dist = np.where(river, 0.0, 1e6)
    while True:
        p = np.pad(dist, 1, constant_values=1e6)
        new = np.minimum(dist, np.minimum.reduce(
            [p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]) + 1)
        if (new == dist).all():
            return dist
        dist = new


def smooth_noise(rng: np.random.Generator) -> np.ndarray:
    """Gentle bumps about 8 tiles wide, so the flood edge is not a perfect copy of the river."""
    coarse = rng.normal(0, 1, (N // 8 + 2, N // 8 + 2))
    t = np.arange(N) / 8
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    rows = coarse[i] * (1 - f)[:, None] + coarse[i + 1] * f[:, None]
    return rows[:, i] * (1 - f) + rows[:, i + 1] * f


def river_levels() -> np.ndarray:
    """Hour 0 is a gauge reading; hours 1-72 are the project's forecast from it."""
    s = generate_scenario(seed=42)
    history = s.gauge_history.iloc[:-START_EARLIER_H]
    result = forecast_water_level(history, s.rainfall_forecast, DANGER_LEVEL_M, SEVERE_LEVEL_M)
    return np.round(np.concatenate([[history["level_m"].iloc[-1]],
                                    result.forecast["predicted_level_m"].to_numpy()])[:HORIZON + 1], 2)


def road_graph(elements: list, to_tile) -> tuple[list, list]:
    """Split every road into pieces of at most one tile. Shared OSM points join up."""
    nodes, index, edges, seen = [], {}, [], set()

    def node(p):
        k = (round(p[0], 2), round(p[1], 2))
        if k not in index:
            index[k] = len(nodes)
            nodes.append(k)
        return index[k]

    for e in elements:
        tags = e.get("tags", {})
        cls = ROAD_CLASS.get(tags.get("highway"))
        if cls is None or e["type"] != "way":
            continue
        bridge = int(tags.get("bridge", "no") != "no")
        pts = [to_tile(p) for p in e["geometry"]]
        for a, b in zip(pts, pts[1:]):
            k = max(1, math.ceil(math.dist(a, b)))
            steps = [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)]
            for p, q in zip(steps, steps[1:]):
                if not all(0 <= v < N - 0.01 for v in (*p, *q)):
                    continue
                u, v = node(p), node(q)
                if u == v or (min(u, v), max(u, v)) in seen:
                    continue
                seen.add((min(u, v), max(u, v)))
                edges.append([u, v, max(1, round(math.dist(nodes[u], nodes[v]) * CELL)), cls, bridge])
    return nodes, edges


def keep_large_parts(nodes, edges, minimum=40):
    adj = defaultdict(list)
    for u, v, *_ in edges:
        adj[u].append(v)
        adj[v].append(u)
    part, sizes = {}, []
    for s in range(len(nodes)):
        if s in part:
            continue
        part[s] = len(sizes)
        stack, count = [s], 0
        while stack:
            x = stack.pop()
            count += 1
            for y in adj[x]:
                if y not in part:
                    part[y] = len(sizes)
                    stack.append(y)
        sizes.append(count)
    keep = [i for i in range(len(nodes)) if sizes[part[i]] >= minimum]
    remap = {old: new for new, old in enumerate(keep)}
    return ([nodes[i] for i in keep],
            [[remap[e[0]], remap[e[1]], *e[2:]] for e in edges if e[0] in remap])


def routes_from(sources, nodes, edges, hour):
    """Distance in metres from each node to its nearest source over pieces still dry at `hour`."""
    adj = defaultdict(list)
    for u, v, length, _c, _b, flood in edges:
        if flood < 0 or flood > hour:
            adj[u].append((v, length))
            adj[v].append((u, length))
    dist = {s: 0 for s in sources}
    heap = [(0, s) for s in sources]
    while heap:
        d, x = heapq.heappop(heap)
        if d > dist[x]:
            continue
        for y, w in adj[x]:
            if d + w < dist.get(y, 1e12):
                dist[y] = d + w
                heapq.heappush(heap, (d + w, y))
    return dist


def build(key: str, raw: Path, out: Path, base_levels: np.ndarray) -> None:
    cfg = PLACES[key]
    lat0, lon0 = cfg["center"]
    kx = 111320 * math.cos(math.radians(lat0))
    elements = json.loads((raw / f"{key}.json").read_text(encoding="utf8"))["elements"]

    def to_tile(p):
        return ((p["lon"] - lon0) * kx / CELL + N / 2, N / 2 - (p["lat"] - lat0) * 111320 / CELL)

    river, pond = np.zeros((N, N), bool), np.zeros((N, N), bool)
    found = set()
    for e in elements:
        if e.get("tags", {}).get("natural") != "water":
            continue
        rings = ([m["geometry"] for m in e["members"] if m.get("geometry")]
                 if e["type"] == "relation" else [e["geometry"]])
        mask = fill([[to_tile(p) for p in r] for r in rings])
        if e["id"] in cfg["rivers"]:
            river |= mask
            found.add(e["id"])
        else:
            pond |= mask
    assert found == set(cfg["rivers"]), f"{key}: river shape missing from map data"
    pond &= ~river

    # Land heights
    rng = np.random.default_rng(cfg["seed"])
    dem = np.minimum(BANK_M + 0.25 * river_distance(river), 9.0)
    dem += 0.35 * smooth_noise(rng) + rng.normal(0, 0.08, (N, N))
    yy, xx = np.mgrid[0:N, 0:N]
    peak_rise = base_levels.max() - RIVER_BASELINE_M

    nodes, edges = road_graph(elements, to_tile)
    nodes, edges = keep_large_parts(nodes, edges)
    pts = np.array(nodes)

    shelters = []
    for i, (sx, sy, en, bn, cap) in enumerate(cfg["shelters"]):
        ok = [j for j in range(len(nodes)) if not river[int(pts[j][1]), int(pts[j][0])]]
        j = min(ok, key=lambda j: math.dist(pts[j], (sx, sy)))
        c, r = int(pts[j][0]), int(pts[j][1])
        assert 3 <= c < N - 3 and 3 <= r < N - 3, f"{key}: shelter {i} too close to the edge"
        need = max(0.0, peak_rise + 0.8 - dem[r, c])  # raised shelter ground, as in the main model
        dem += need * np.exp(-((yy - r) ** 2 + (xx - c) ** 2) / (2 * 2.5 ** 2))
        assert math.dist(pts[j], (sx, sy)) < 6, f"{key}: no road near shelter {i}"
        shelters.append(dict(id=f"S{i + 1}", en=en, bn=bn, cap=cap, node=j, x=nodes[j][0], y=nodes[j][1]))
    dem = np.maximum(dem, BANK_M - 0.05)
    dem[river] = -0.5
    dem = np.round(dem, 2)  # flood the same whole-centimetre heights that the page receives

    # First hour each tile floods, using the project's flood fill at every hour
    flood = np.full((N, N), -1)
    for hour, level in enumerate(base_levels):
        wet = flood_extent_for_level(dem, river, float(level) + 1e-6, RIVER_BASELINE_M)
        flood[wet & (flood < 0)] = hour

    # A road or home on the edge of a river tile stands on the bank, not in the channel,
    # so it goes under when the river tops its bank rather than at hour 0.
    bank_hour = int(np.argmax(base_levels - RIVER_BASELINE_M >= BANK_M))
    ground_flood = np.where(river, bank_hour, flood)

    def tile_hour(x, y):
        return int(ground_flood[int(y), int(x)])

    for e in edges:
        a, b = nodes[e[0]], nodes[e[1]]
        if e[4]:
            e.append(-1)  # bridge deck stays above water; its low approaches still flood
            continue
        hours = [h for h in (tile_hour(*a), tile_hour(*b), tile_hour((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) if h >= 0]
        e.append(min(hours) if hours else -1)

    for s in shelters:
        s["elev"] = round(float(dem[int(s["y"]), int(s["x"])]), 1)
        assert tile_hour(s["x"], s["y"]) < 0, f"{key}: {s['id']} floods"

    # Homes beside small roads, spread over flood times, all reachable at hour 0
    reach = routes_from([s["node"] for s in shelters], nodes, edges, 0)
    degree = defaultdict(int)
    for e in edges:
        degree[e[0]] += e[3] >= 1
        degree[e[1]] += e[3] >= 1
    cands = []
    for j in rng.permutation(len(nodes)):
        x, y = nodes[j]
        if j in reach and degree[j] and 400 <= reach[j] and 4 <= x < N - 4 and 4 <= y < N - 4:
            ang = rng.uniform(0, 2 * math.pi)
            hx, hy = x + 0.5 * math.cos(ang), y + 0.5 * math.sin(ang)
            if not river[int(hy), int(hx)] and not pond[int(hy), int(hx)]:
                cands.append((int(j), round(hx, 2), round(hy, 2), tile_hour(hx, hy)))
    homes = []
    for (hid, en, bn), want in zip(HOMES[key], HOME_TARGET_HOURS):
        def cost(c):
            gap = (0 if c[3] < 0 else 100) if want is None else (abs(c[3] - want) if c[3] >= 0 else 100)
            near = min([math.dist(c[1:3], (o["x"], o["y"])) for o in homes + shelters], default=99)
            return gap + (50 if near < 6 else 0)
        j, x, y, h = min(cands, key=cost)
        flood_link = [v for v in (h, tile_hour(*nodes[j])) if v >= 0]
        homes.append(dict(id=hid, en=en, bn=bn, node=j, x=x, y=y, flood=h,
                          link=max(1, round(math.dist((x, y), nodes[j]) * CELL)),
                          linkFlood=min(flood_link) if flood_link else -1,
                          elev=round(float(dem[int(y), int(x)]), 1)))

    offset = cfg["danger"] - DANGER_LEVEL_M  # same rise, shown on this gauge's scale
    data = dict(
        key=key, en=cfg["name"], bn=cfg["bn"], n=N, cell=CELL, walkKmh=WALK_KMH,
        baseline=round(RIVER_BASELINE_M + offset, 2), danger=cfg["danger"], severe=cfg["severe"],
        levels=[round(float(v) + offset, 2) for v in base_levels],
        elev=[int(round(v * 100)) for v in dem.ravel()],
        water="".join("R" if r else "P" if p else "." for r, p in zip(river.ravel(), pond.ravel())),
        flood=flood.ravel().tolist(),
        nodes=[round(v * 100) for p in nodes for v in p],
        edges=[v for e in edges for v in e],  # u, v, metres, class, bridge, flood hour
        shelters=shelters, homes=homes)
    out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (out / f"{key}.js").write_text(
        "/* Roads and rivers © OpenStreetMap contributors (ODbL). Heights, levels, homes and shelters are simulated. */\n"
        f"(window.FLOODLENS_MAPS ??= {{}}).{key}={text};\n", encoding="utf8")
    print(f"{key}: {len(nodes)} nodes, {len(edges)} pieces, {sum(e[4] for e in edges)} bridge pieces, "
          f"{len(text) // 1024} KB; land flooded h0/h24/h72: "
          + "/".join(f"{100 * ((flood[~river] >= 0) & (flood[~river] <= h)).mean():.0f}%" for h in (0, 24, 72))
          + f"; pieces cut h0: {sum(e[5] == 0 for e in edges)}")
    print("   homes", [(h["id"], h["flood"], reach[h["node"]]) for h in homes])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True, help="folder for downloaded map data")
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--place", choices=list(PLACES))
    args = ap.parse_args()
    args.raw.mkdir(parents=True, exist_ok=True)
    levels = river_levels()
    print("river level", {h: round(float(levels[h]), 2) for h in (0, 1, 12, 24, 72)})
    for key in ([args.place] if args.place else PLACES):
        if args.fetch:
            fetch(key, args.raw)
        build(key, args.raw, ROOT / "assets" / "sim-maps", levels)


if __name__ == "__main__":
    main()
