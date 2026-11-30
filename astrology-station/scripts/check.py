"""Check a written reading before it is baked into a page.
  python check.py charts/<slug>
Verifies every planet, aspect, pattern and occupied sign has text, and flags the copy faults clients noticed before."""
import json, re, sys, os
D = sys.argv[1]
if not os.path.exists(os.path.join(D, "reading.json")): sys.exit(f"No reading yet: write {D}/reading.json from {D}/reading_input.json (see references/reading-brief.md).")
ri = json.load(open(os.path.join(D, "reading_input.json"))); rd = json.load(open(os.path.join(D, "reading.json")))
SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
problems = []
need_p = [p["name"] for p in ri["placements"]] + ["Asc", "MC"] + (["DC", "IC"] if len(ri["angles"]) > 2 else [])
for k in need_p:
    if not rd.get("planets", {}).get(k): problems.append(f"missing planet text: {k}")
for a in ri["aspects"]:
    if not rd.get("aspects", {}).get(a["key"]): problems.append(f"missing aspect text: {a['key']}")
for p in ri["patterns"]:
    if not rd.get("patterns", {}).get(str(p["index"])): problems.append(f"missing pattern text: {p['index']} {p['type']}")
occ = {p["tropical"].split(" ", 1)[1] for p in ri["placements"]} | {a["tropical"].split(" ", 1)[1] for a in ri["angles"]}
for sg in occ:
    if sg in SIGNS and not rd.get("signs", {}).get(sg): problems.append(f"missing sign text: {sg}")
if not rd.get("intro"): problems.append("missing intro")
tg = rd.get("together", {})
for k in need_p:
    if not tg.get("planets", {}).get(k): problems.append(f"missing together line: planet {k}")
for h in ri.get("houses", []):
    if not tg.get("houses", {}).get(str(h["house"])): problems.append(f"missing together line: house {h['house']}")
for a in ri["aspects"]:
    if not tg.get("aspects", {}).get(a["key"]): problems.append(f"missing together line: aspect {a['key']}")
for pt in ri["patterns"]:
    if not tg.get("patterns", {}).get(str(pt["index"])): problems.append(f"missing together line: pattern {pt['index']}")
for h in ri.get("houses", []):
    if not rd.get("houses", {}).get(str(h["house"])): problems.append(f"missing house text: {h['house']}")
BANS = [r"[—–]", r"\bhonest(ly)?\b", r"\bit'?s not .{1,40}, it'?s\b", r"\bnot just\b", r"\b(picture|imagine|think of it as)\b", r"\bin other words\b", r"\bultimately\b", r"\bat its core\b",
        r"\b(journey|tapestry|navigate|embrace|lean into|unlock|delve|resonate|profound|deeply|truly|beautifully)\b", r"\borb\b", r"\b(tropical|sidereal)\b", r"\b(drawer|toggle|layer|filter|button|click)\b"]
def walk(prefix, v):
    if isinstance(v, dict):
        for k, x in v.items(): walk(f"{prefix}.{k}", x)
    elif isinstance(v, str):
        for b in BANS:
            m = re.search(b, v, re.I)
            if m: problems.append(f"style: {prefix} has '{m.group(0)}'")
        if len(re.findall(r"\benergy\b", v, re.I)) > 1: problems.append(f"style: {prefix} uses 'energy' more than once")
walk("reading", rd)
print("\n".join(problems) if problems else f"Reading complete and clean: {len(rd['planets'])} planets, {len(rd['aspects'])} aspects, {len(rd['patterns'])} patterns, {len(rd['signs'])} signs, {len(rd.get('houses', {}))} houses.")
sys.exit(1 if problems else 0)
