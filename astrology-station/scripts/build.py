"""Build a natal crystal page: chart + NASA JPL check + IAU constellations + star figures at the birth date.

Usage (from any folder; outputs go to --dir, default ./charts/<slug>):
  python build.py --name Marco --date 1990-06-14 --time 08:15 --utc 1 --lat 38.7223 --lon -9.1393 \
                  --place "Lisbon, Portugal" --tz WEST --slug marco [--own] [--fit-dragon]
Writes data.json, summary.json, reading_input.json and page.html into the chart folder.
If <dir>/reading.json exists, it is baked into the page."""
import sys, json, math, os, urllib.request, urllib.parse, argparse
import numpy as np, swisseph as swe
from astropy.coordinates import SkyCoord, GeocentricTrueEcliptic, get_constellation
from astropy.time import Time
import astropy.units as u
HERE = os.path.dirname(os.path.abspath(__file__)); ASSETS = os.path.join(HERE, "..", "assets")
sys.path.insert(0, HERE)
import chart_core as C
ap = argparse.ArgumentParser()
for k in ["name", "date", "time", "utc", "lat", "lon", "place", "tz", "slug"]: ap.add_argument("--" + k, required=True)
ap.add_argument("--own", action="store_true"); ap.add_argument("--fit-dragon", action="store_true"); ap.add_argument("--out", default=None); ap.add_argument("--dir", default=None)
A = ap.parse_args()
D = A.dir or os.path.join("charts", A.slug)
y, mo, d = map(int, A.date.split("-")); hh, mm = map(int, A.time.split(":")); utc, lat, lon = float(A.utc), float(A.lat), float(A.lon)
r = C.compute(A.name, dict(date=(y, mo, d), time=(hh, mm), utc=utc, lat=lat, lon=lon, ref={}))
jd = r["jd_ut"]; L = r["layers"]
# full geometry: T-squares, grand trines, grand crosses, yods, kites, wedges, minor grand trines, mystic rectangles, stelliums
import itertools
PP = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto", "Asc", "MC"]
E = {}
for a_, t_, b_, o_ in r["aspects"]:
    if a_ in PP and b_ in PP: E.setdefault(t_, set()).add(frozenset((a_, b_)))
has = lambda t_, a_, b_: frozenset((a_, b_)) in E.get(t_, set())
pats = []
for a_, b_ in itertools.permutations(PP, 2):
    for c_ in PP:
        if c_ in (a_, b_): continue
        if a_ < b_ and has("opposition", a_, b_) and has("square", a_, c_) and has("square", b_, c_): pats.append(["T-square", f"{a_}–{b_} opposition, apex {c_}", [a_, b_, c_]])
        if a_ < b_ and has("sextile", a_, b_) and has("quincunx", a_, c_) and has("quincunx", b_, c_): pats.append(["Yod", f"{a_}–{b_} sextile, apex {c_}", [a_, b_, c_]])
        if has("opposition", a_, b_) and has("trine", a_, c_) and has("sextile", b_, c_): pats.append(["Wedge", f"{a_}–{b_} opposition, eased by {c_} (trine {a_}, sextile {b_})", [a_, b_, c_]])
        if a_ < b_ and has("trine", a_, b_) and has("sextile", a_, c_) and has("sextile", b_, c_): pats.append(["Minor Grand Trine", f"{a_}–{b_} trine, bridged by {c_}", [a_, b_, c_]])
for a_, b_, c_ in itertools.combinations(PP, 3):
    if has("trine", a_, b_) and has("trine", b_, c_) and has("trine", a_, c_):
        pats.append(["Grand Trine", f"{a_}, {b_}, {c_}", [a_, b_, c_]])
        for d_ in PP:
            if d_ in (a_, b_, c_): continue
            for x_, y_, z_ in [(a_, b_, c_), (b_, a_, c_), (c_, a_, b_)]:
                if has("opposition", x_, d_) and has("sextile", d_, y_) and has("sextile", d_, z_): pats.append(["Kite", f"Grand Trine {a_}, {b_}, {c_} with {d_} opposite {x_}", [a_, b_, c_, d_]])
for q_ in itertools.combinations(PP, 4):
    for a_, b_, c_, d_ in [(q_[0], q_[1], q_[2], q_[3]), (q_[0], q_[2], q_[1], q_[3]), (q_[0], q_[3], q_[1], q_[2])]:
        if has("opposition", a_, b_) and has("opposition", c_, d_):
            if all(has("square", x_, y_) for x_ in (a_, b_) for y_ in (c_, d_)): pats.append(["Grand Cross", f"{a_}–{b_} and {c_}–{d_}", [a_, b_, c_, d_]])
            for cc_, dd_ in [(c_, d_), (d_, c_)]:
                if has("trine", a_, cc_) and has("trine", b_, dd_) and has("sextile", a_, dd_) and has("sextile", b_, cc_): pats.append(["Mystic Rectangle", f"{a_}–{b_} and {cc_}–{dd_}", [a_, b_, cc_, dd_]])
for a_, b_ in itertools.combinations(PP, 2):
    if not has("opposition", a_, b_): continue
    for c_, d_ in itertools.permutations([x_ for x_ in PP if x_ not in (a_, b_)], 2):
        for s_, e_ in [(a_, b_), (b_, a_)]:
            if has("sextile", s_, c_) and has("sextile", c_, d_) and has("sextile", d_, e_) and has("trine", s_, d_) and has("trine", c_, e_):
                pats.append(["Cradle", f"{s_}–{e_} opposition cradled by {c_} and {d_}", [s_, c_, d_, e_]])
for sg_, v_ in L["tropical"]["stellium_sign"].items(): pats.append(["Stellium", f"{', '.join(v_)} in {sg_}", list(v_)])
for hs_, v_ in r["stellium_house"].items():
    if not any(sorted(v_) == sorted(p_[2]) for p_ in pats if p_[0] == "Stellium"): pats.append(["Stellium", f"{', '.join(v_)} in house {hs_}", list(v_)])
order_ = ["Grand Cross", "Grand Trine", "Kite", "Mystic Rectangle", "Cradle", "T-square", "Yod", "Wedge", "Minor Grand Trine", "Stellium"]
seen_ = set(); uniq_ = []
for p_ in sorted(pats, key=lambda p_: order_.index(p_[0])):
    k_ = (p_[0], frozenset(p_[2])) if p_[0] == "Cradle" else (p_[0], p_[1])
    if k_ not in seen_: seen_.add(k_); uniq_.append(p_)
r["patterns"] = uniq_
ids = {"Sun": swe.SUN, "Moon": swe.MOON, "Mercury": swe.MERCURY, "Venus": swe.VENUS, "Mars": swe.MARS, "Jupiter": swe.JUPITER, "Saturn": swe.SATURN, "Uranus": swe.URANUS, "Neptune": swe.NEPTUNE, "Pluto": swe.PLUTO, "Chiron": swe.CHIRON, "North Node": swe.TRUE_NODE, "Lilith": swe.MEAN_APOG, "Ceres": swe.CERES, "Pallas": swe.PALLAS, "Juno": swe.JUNO, "Vesta": swe.VESTA}
ASTEROIDS = ["Ceres", "Pallas", "Juno", "Vesta", "Eros"]
# NASA JPL Horizons check: geocentric apparent ecliptic longitude, latitude and distance (only the anonymous timestamp is sent)
HZ = {"Sun": "10", "Moon": "301", "Mercury": "199", "Venus": "299", "Mars": "499", "Jupiter": "599", "Saturn": "699", "Uranus": "799", "Neptune": "899", "Pluto": "999", "Chiron": "2060;", "Ceres": "1;", "Pallas": "2;", "Juno": "3;", "Vesta": "4;"}
diffs = {}
for b, cmd in HZ.items():
    q = urllib.parse.urlencode({"format": "json", "COMMAND": f"'{cmd}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'OBSERVER'", "CENTER": "'500@399'", "TLIST": f"'{jd:.9f}'", "TIME_TYPE": "'UT'", "QUANTITIES": "'20,31'", "CSV_FORMAT": "'YES'"})
    try:
        txt = json.loads(urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?" + q, timeout=60).read())["result"]
        row = [x.strip() for x in txt.split("$$SOE")[1].split("$$EOE")[0].strip().split(",") if x.strip()]
        x = swe.calc_ut(jd, ids[b], swe.FLG_SWIEPH)[0]
        jlon, jlat, jdist = float(row[-2]), float(row[-1]), float(row[-4])
        diffs[b] = dict(lon=round(C.circ(x[0], jlon) * 3600, 2), lat=round((x[1] - jlat) * 3600, 2), dist_km=round((x[2] - jdist) * 149597870.7, 1))
    except Exception as e:
        diffs[b] = None
# constellations and star figures at the birth date
t = Time(jd, format="jd", scale="ut1"); fr = GeocentricTrueEcliptic(equinox=t, obstime=t)
fix = lambda n: "Ophiuchus" if str(n) == "Ophiucus" else str(n)
lons = np.arange(0, 360, 0.02); names = get_constellation(SkyCoord(lon=lons * u.deg, lat=np.zeros_like(lons) * u.deg, frame=fr), short_name=False)
segs = []; start = 0; cur = names[0]
for i in range(1, len(lons)):
    if names[i] != cur: segs.append([fix(cur), float(lons[start]), float(lons[i])]); start = i; cur = names[i]
segs.append([fix(cur), float(lons[start]), 360.0])
if segs[0][0] == segs[-1][0] and len(segs) > 1: segs[0] = [segs[0][0], segs[-1][1] - 360, segs[0][2]]; segs.pop()
con = lambda lo, la: fix(get_constellation(SkyCoord(lon=lo * u.deg, lat=la * u.deg, frame=fr), short_name=False))
cusps, ascmc = swe.houses_ex(jd, lat, lon, b"P")
CUSPS = list(cusps)[:12]
AY = r["ayanamsa_lahiri"]
bodies = []
for b, bid in ids.items():
    x = swe.calc_ut(jd, bid, swe.FLG_SWIEPH | swe.FLG_SPEED)[0]
    T, S = L["tropical"]["bodies"][b], L["lahiri"]["bodies"][b]
    bodies.append(dict(name=b, lon=round(x[0], 4), lat=round(x[1], 4), dist=round(x[2], 6) if b not in ("North Node", "Lilith") else None, retro=x[3] < 0,
                       trop=T["text"], sid=S["text"], house=T["placidus"], constellation=con(x[0], x[1]), dignity=T["dignity"], kind="asteroid" if b in ASTEROIDS else "body"))
# Eros: the Swiss Ephemeris needs a separate file for it, so its position is taken straight from NASA JPL Horizons
def horizons_lld(cmd, t_jd):
    q = urllib.parse.urlencode({"format": "json", "COMMAND": f"'{cmd}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'OBSERVER'", "CENTER": "'500@399'", "TLIST": f"'{t_jd:.9f}'", "TIME_TYPE": "'UT'", "QUANTITIES": "'20,31'", "CSV_FORMAT": "'YES'"})
    txt = json.loads(urllib.request.urlopen("https://ssd.jpl.nasa.gov/api/horizons.api?" + q, timeout=60).read())["result"]
    row = [x.strip() for x in txt.split("$$SOE")[1].split("$$EOE")[0].strip().split(",") if x.strip()]
    return float(row[-2]), float(row[-1]), float(row[-4])
try:
    elon, elat, edist = horizons_lld("433;", jd); elon2 = horizons_lld("433;", jd + 0.05)[0]
    bodies.append(dict(name="Eros", lon=round(elon, 4), lat=round(elat, 4), dist=round(edist, 6), retro=C.circ(elon2, elon) < 0, trop=C.fmt(elon), sid=C.fmt(elon - AY),
                       house=C.house_by_cusps(elon, CUSPS), constellation=con(elon, elat), dignity=[], kind="asteroid", source="jpl"))
except Exception as e:
    print("Eros: NASA JPL Horizons did not answer, so Eros is left out of this build.")
angles = [dict(name="Ascendant", lon=round(ascmc[0], 4), trop=L["tropical"]["asc"], sid=L["lahiri"]["asc"], constellation=con(ascmc[0], 0)),
          dict(name="Midheaven", lon=round(ascmc[1], 4), trop=L["tropical"]["mc"], sid=L["lahiri"]["mc"], constellation=con(ascmc[1], 0))]
dsc, ic = (ascmc[0] + 180) % 360, (ascmc[1] + 180) % 360
angles += [dict(name="Descendant", lon=round(dsc, 4), trop=C.fmt(dsc), sid=C.fmt(dsc - AY), constellation=con(dsc, 0)),
           dict(name="Imum Coeli", lon=round(ic, 4), trop=C.fmt(ic), sid=C.fmt(ic - AY), constellation=con(ic, 0))]
nn = next(b for b in bodies if b["name"] == "North Node"); snl = (nn["lon"] + 180) % 360
bodies.insert([b["name"] for b in bodies].index("Lilith"), dict(name="South Node", lon=round(snl, 4), lat=round(-nn["lat"], 4), dist=None, retro=nn["retro"], trop=C.fmt(snl), sid=C.fmt(snl - AY),
                house=C.house_by_cusps(snl, CUSPS), constellation=con(snl, -nn["lat"]), dignity=[], kind="body"))
figs = {}
NAMES = {"Ari": "Aries", "Tau": "Taurus", "Gem": "Gemini", "Cnc": "Cancer", "Leo": "Leo", "Vir": "Virgo", "Lib": "Libra", "Sco": "Scorpius", "Oph": "Ophiuchus", "Sgr": "Sagittarius", "Cap": "Capricornus", "Aqr": "Aquarius", "Psc": "Pisces"}
for f in json.load(open(os.path.join(ASSETS, "constellations.lines.json")))["features"]:
    if f["id"] not in NAMES: continue
    polys = []
    for line in f["geometry"]["coordinates"]:
        e = SkyCoord(ra=[(p[0] + 360) % 360 for p in line] * u.deg, dec=[p[1] for p in line] * u.deg, frame="icrs").transform_to(fr)
        polys.append([[round(float(a), 2), round(float(b), 2)] for a, b in zip(e.lon.deg, e.lat.deg)])
    figs[NAMES[f["id"]]] = polys
hour12 = f"{(hh % 12) or 12}:{mm:02d} {'AM' if hh < 12 else 'PM'}"
data = dict(birth=f"{d} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][mo-1]} {y} · {hour12} {A.tz} · {A.place}", ayanamsa=round(r["ayanamsa_lahiri"], 3),
            bodies=bodies, angles=angles, cusps=[round(c, 4) for c in cusps[:12]], aspects=r["aspects"], patterns=r["patterns"],
            constellations=[[n, round(a, 2), round(b, 2)] for n, a, b in segs], south_node=dict(lon=round(snl, 4), constellation=con(snl, 0)), signs=C.SIGNS, figures=figs, jpl=diffs, place=A.place, geo=[lat, lon])
os.makedirs(D, exist_ok=True)
json.dump(data, open(f"{D}/data.json", "w"), separators=(",", ":"), ensure_ascii=False)
# page
tpl = open(os.path.join(ASSETS, "crystal_template.html")).read()
dr = json.load(open(os.path.join(ASSETS, "dragon_outline.json")))
tok = {"{{Your}}": "Your", "{{your}}": "your", "{{you}}": "you"} if A.own else {"{{Your}}": f"{A.name}'s", "{{your}}": f"{A.name}'s", "{{you}}": A.name}
for k_, v_ in tok.items(): tpl = tpl.replace(k_, v_)
ttl = "Natal Crystal" if A.own else f"{A.name}'s Natal Crystal"
page = (tpl.replace("<title>Natal Crystal</title>", f"<title>{ttl}</title>")
           .replace("<h1>Natal Crystal</h1>", f"<h1>{ttl}</h1>")
           .replace("__BIRTH_SENTENCE__", f"The chart is drawn from {A.place} at {hour12} {A.tz} on {d} {['January','February','March','April','May','June','July','August','September','October','November','December'][mo-1]} {y}.")
           .replace("const DATA = __DATA__;", "const DATA = " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";")
           .replace("const READING = __READING__;", "const READING = " + (json.dumps(json.load(open(f"{D}/reading.json")), ensure_ascii=False).replace("</", "<\\/") if os.path.exists(f"{D}/reading.json") else "null") + ";")
           .replace("__EDAY__", open(os.path.join(ASSETS, "earth_day.b64")).read()).replace("__ENIGHT__", open(os.path.join(ASSETS, "earth_night.b64")).read())
           .replace("let DRAGON_FIT = __DFIT__;", "let DRAGON_FIT = " + ("true" if A.fit_dragon else "false") + ";")
           .replace("__DOUT__", dr["outline"]).replace("__DSTAR__", dr["stars"]).replace("__DDUST__", dr["dust"]).replace("__DHX__", str(round(dr["headx"], 2))).replace("__DTX__", str(round(dr["tailx"], 2))))
open(A.out or f"{D}/page.html", "w").write(page)
summary = dict(jd=jd, jpl_arcsec=diffs, sun=L["tropical"]["bodies"]["Sun"]["text"], moon=L["tropical"]["bodies"]["Moon"]["text"], asc=L["tropical"]["asc"], mc=L["tropical"]["mc"],
               nn=nn["trop"], nn_con=nn["constellation"], sn=C.fmt(snl), sid_sun=L["lahiri"]["bodies"]["Sun"]["text"], sid_moon=L["lahiri"]["bodies"]["Moon"]["text"], sid_asc=L["lahiri"]["asc"],
               bodies={b["name"]: (b["trop"], b["house"], b["constellation"], round(b["lat"], 2), b["retro"]) for b in bodies}, patterns=r["patterns"],
               tight=[a for a in r["aspects"] if a[3] <= 1.5], stellium_sign=L["tropical"]["stellium_sign"], stellium_house=r["stellium_house"],
               elements=L["tropical"]["elements"], modalities=L["tropical"]["modalities"], ruler=L["tropical"]["chart_ruler"])
json.dump(summary, open(f"{D}/summary.json", "w"), indent=1, default=str, ensure_ascii=False)

# what the reading writer works from (see references/reading-brief.md)
S_ = C.SIGNS
ri = {"who": A.name if not A.own else "the reader (the page owner; write in second person 'you')", "birth": data["birth"], "placements": [], "angles": [], "house_cusps": [], "aspects": [], "patterns": []}
for b in data["bodies"]:
    ri["placements"].append(dict(name=b["name"], tropical=b["trop"], house=b["house"], retrograde=b["retro"] and b["name"] not in ("North Node", "South Node"), dignity=b["dignity"], kind=b.get("kind", "body")))
ri["angles"] = [dict(name=a["name"], tropical=a["trop"]) for a in data["angles"]]
ri["house_cusps"] = [f"House {i + 1}: {int(c % 30)}° {S_[int(c // 30)]}" for i, c in enumerate(data["cusps"])]
ri["aspects"] = [dict(key=f"{a}|{t}|{b}", a=a, type=t, b=b, orb=o) for a, t, b, o in data["aspects"]]
ri["patterns"] = [dict(index=i, type=p[0], description=p[1], members=p[2]) for i, p in enumerate(data["patterns"])]
TR_ = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]; MOD_ = {7: "Pluto", 10: "Uranus", 11: "Neptune"}
at_ = {b["name"]: (b["trop"], b["house"]) for b in data["bodies"]}
for i, c in enumerate(data["cusps"]):
    sg = int(c // 30); h = dict(house=i + 1, cusp=f"{int(c % 30)}° {S_[sg]}", sign=S_[sg], ruler=TR_[sg], ruler_in=f"{at_[TR_[sg]][0]}, house {at_[TR_[sg]][1]}")
    if sg in MOD_: h["modern_ruler"] = MOD_[sg]; h["modern_ruler_in"] = f"{at_[MOD_[sg]][0]}, house {at_[MOD_[sg]][1]}"
    h["planets_inside"] = [b["name"] for b in data["bodies"] if b["house"] == i + 1]
    ri.setdefault("houses", []).append(h)
json.dump(ri, open(f"{D}/reading_input.json", "w"), indent=1, ensure_ascii=False)
ok = {k: v for k, v in diffs.items() if v}
print(f"Built {D}/page.html  (reading baked in: {os.path.exists(f'{D}/reading.json')})")
print(f"Sun {summary['sun']} · Moon {summary['moon']} · Asc {summary['asc']} · MC {summary['mc']} · North Node {summary['nn']}")
print("NASA JPL check: " + (f"{len(ok)}/{len(diffs)} bodies answered; largest position difference {max(abs(v['lon']) for v in ok.values()):.2f} arcsec, latitude {max(abs(v['lat']) for v in ok.values()):.2f} arcsec" if ok else "NASA did not answer; rerun when ssd.jpl.nasa.gov is reachable"))
