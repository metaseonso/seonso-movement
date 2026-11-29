"""Chart computation: Swiss Ephemeris positions in tropical, Lahiri and Fagan-Bradley frames, Placidus houses, aspects, dignities.
Used by build.py. Ephemeris files live in ../assets/ephe."""
import json, math, itertools, os, sys
import swisseph as swe

HERE = os.path.dirname(os.path.abspath(__file__))
swe.set_ephe_path(os.path.join(HERE, "..", "assets", "ephe"))
THETA = 227.06  # a fixed rotation kept only so the frame loop stays identical to the verified study code

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
ELEMENT = ["Fire","Earth","Air","Water"] * 3
MODALITY = ["Cardinal","Fixed","Mutable"] * 4
RULER = ["Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"]
EXALT = {"Sun":0,"Moon":1,"Mercury":5,"Venus":11,"Mars":9,"Jupiter":3,"Saturn":6}
NAKSHATRA = ["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha",
             "Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha",
             "Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada",
             "Uttara Bhadrapada","Revati"]

BODIES = [("Sun",swe.SUN),("Moon",swe.MOON),("Mercury",swe.MERCURY),("Venus",swe.VENUS),("Mars",swe.MARS),
          ("Jupiter",swe.JUPITER),("Saturn",swe.SATURN),("Uranus",swe.URANUS),("Neptune",swe.NEPTUNE),
          ("Pluto",swe.PLUTO),("North Node",swe.TRUE_NODE),("Chiron",swe.CHIRON),
          ("Lilith",swe.MEAN_APOG),("Ceres",swe.CERES),("Pallas",swe.PALLAS),("Juno",swe.JUNO),("Vesta",swe.VESTA)]
JUDGED = ["Sun","Moon","Mercury","Venus","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto","North Node","Chiron"]
PLANETS10 = JUDGED[:10]
PATTERN_POINTS = PLANETS10 + ["Asc","MC"]
ASPECTS = [("conjunction",0,8),("opposition",180,8),("trine",120,7),("square",90,7),("sextile",60,5),("quincunx",150,3)]

def norm(x): return x % 360.0
def sign_of(lon): return int(norm(lon) // 30)
def fmt(lon):
    d = norm(lon) % 30; deg = int(d); mn = int(round((d - deg) * 60))
    if mn == 60: deg, mn = deg + 1, 0
    return f"{deg}°{mn:02d}′ {SIGNS[sign_of(lon)]}"
def sep(a, b):
    d = abs(norm(a) - norm(b)); return min(d, 360 - d)
def circ(a, b):
    d = norm(a) - norm(b)
    return d - 360 if d > 180 else d + 360 if d < -180 else d

def house_by_cusps(lon, cusps):
    for i in range(12):
        a, b = cusps[i], cusps[(i + 1) % 12]
        if norm(lon - a) < norm(b - a): return i + 1
    raise ValueError

def compute(name, s):
    y, m, d = s["date"]; hh, mm = s["time"]
    jd = swe.julday(y, m, d, hh + mm / 60 - s["utc"])
    out = dict(name=name, jd_ut=jd)
    # ayanamsas
    swe.set_sid_mode(swe.SIDM_LAHIRI); out["ayanamsa_lahiri"] = swe.get_ayanamsa_ut(jd)
    swe.set_sid_mode(swe.SIDM_FAGAN_BRADLEY); out["ayanamsa_fagan"] = swe.get_ayanamsa_ut(jd)
    frames = {}
    for frame in ["tropical", "lahiri", "fagan"]:
        flags = swe.FLG_SWIEPH | swe.FLG_SPEED
        if frame != "tropical":
            swe.set_sid_mode(swe.SIDM_LAHIRI if frame == "lahiri" else swe.SIDM_FAGAN_BRADLEY)
            flags |= swe.FLG_SIDEREAL
        pos = {}
        for bn, bid in BODIES:
            r = swe.calc_ut(jd, bid, flags)[0]
            pos[bn] = dict(lon=r[0], lat=r[1], speed=r[3], retro=r[3] < 0)
        hflags = swe.FLG_SIDEREAL if frame != "tropical" else 0
        cusps, ascmc = swe.houses_ex(jd, s["lat"], s["lon"], b"P", hflags)
        pos["Asc"] = dict(lon=ascmc[0], lat=0, speed=0, retro=False)
        pos["MC"] = dict(lon=ascmc[1], lat=0, speed=0, retro=False)
        frames[frame] = dict(pos=pos, cusps=list(cusps)[:12])
    # placebo = tropical rotated by THETA
    t = frames["tropical"]
    frames["placebo"] = dict(pos={k: dict(v, lon=norm(v["lon"] + THETA)) for k, v in t["pos"].items()},
                             cusps=[norm(c + THETA) for c in t["cusps"]])
    # validation against independent reference
    out["validation"] = {k: round(circ(t["pos"][k]["lon"], v), 3) for k, v in s.get("ref", {}).items()}
    # per-frame derived layers
    layers = {}
    for frame, F in frames.items():
        P, C = F["pos"], F["cusps"]
        asc_sign = sign_of(P["Asc"]["lon"])
        L = dict(bodies={}, asc=fmt(P["Asc"]["lon"]), mc=fmt(P["MC"]["lon"]),
                 asc_sign=SIGNS[asc_sign], mc_sign=SIGNS[sign_of(P["MC"]["lon"])],
                 chart_ruler=RULER[asc_sign], cusps=[fmt(c) for c in C])
        for bn in [b for b, _ in BODIES]:
            lon = P[bn]["lon"]; sg = sign_of(lon)
            dig = []
            if bn in EXALT:
                if RULER[sg] == bn: dig.append("domicile")
                if RULER[(sg + 6) % 12] == bn: dig.append("detriment")
                if EXALT[bn] == sg: dig.append("exaltation")
                if (EXALT[bn] + 6) % 12 == sg: dig.append("fall")
            L["bodies"][bn] = dict(lon=round(lon, 4), text=fmt(lon), sign=SIGNS[sg], retro=P[bn]["retro"],
                                   placidus=house_by_cusps(lon, C), whole_sign=(sg - asc_sign) % 12 + 1,
                                   dignity=dig)
        el = {e: 0 for e in ["Fire","Earth","Air","Water"]}; mo = {x: 0 for x in ["Cardinal","Fixed","Mutable"]}
        for bn in PLANETS10:
            sg = sign_of(P[bn]["lon"]); el[ELEMENT[sg]] += 1; mo[MODALITY[sg]] += 1
        L["elements"], L["modalities"] = el, mo
        sign_count = {}
        for bn in PLANETS10: sign_count.setdefault(L["bodies"][bn]["sign"], []).append(bn)
        L["stellium_sign"] = {k: v for k, v in sign_count.items() if len(v) >= 3}
        layers[frame] = L
    # aspects and patterns from each frame's longitudes (checked for invariance)
    def aspects_for(P):
        pts = JUDGED + ["Asc", "MC"]; res = []
        for a, b in itertools.combinations(pts, 2):
            if {a, b} == {"Asc", "MC"}: continue
            s_ = sep(P[a]["lon"], P[b]["lon"])
            for an, ang, orb in ASPECTS:
                if abs(s_ - ang) <= orb:
                    res.append((a, an, b, round(abs(s_ - ang), 2)))
        return res
    asp = {f: aspects_for(F["pos"]) for f, F in frames.items()}
    out["aspects"] = asp["tropical"]
    out["aspects_invariant"] = all([(x[0], x[1], x[2]) for x in asp[f]] == [(x[0], x[1], x[2]) for x in asp["tropical"]] for f in asp)
    out["placidus_invariant"] = all(layers[f]["bodies"][b]["placidus"] == layers["tropical"]["bodies"][b]["placidus"]
                                    for f in layers for b in JUDGED)
    out["patterns"] = patterns(asp["tropical"])
    hc = {}
    for bn in PLANETS10: hc.setdefault(layers["tropical"]["bodies"][bn]["placidus"], []).append(bn)
    out["stellium_house"] = {k: v for k, v in hc.items() if len(v) >= 3}
    # frame-specific extras (descriptive only)
    sun = frames["tropical"]["pos"]["Sun"]["lon"]
    out["season_phase"] = dict(deg_since_march_equinox=round(sun, 2), approx_days=round(sun / 0.98565, 1),
                               quarter=["spring","summer","autumn","winter"][int(sun // 90)] + " (N. hemisphere)")
    moon_sid = frames["lahiri"]["pos"]["Moon"]["lon"]
    out["moon_nakshatra"] = NAKSHATRA[int(moon_sid // (360 / 27))]
    out["layers"] = layers
    return out

def patterns(asp):
    pts = set(PATTERN_POINTS); E = {}
    for a, an, b, o in asp:
        if a in pts and b in pts: E.setdefault(an, set()).add(frozenset((a, b)))
    has = lambda an, a, b: frozenset((a, b)) in E.get(an, set())
    res = []
    for a, b, c in itertools.permutations(sorted(pts), 3):
        if a < b and has("opposition", a, b) and has("square", a, c) and has("square", b, c):
            res.append(("T-square", f"{a}–{b} opposition, apex {c}"))
        if a < b and has("sextile", a, b) and has("quincunx", a, c) and has("quincunx", b, c):
            res.append(("Yod", f"{a}–{b} sextile, apex {c}"))
    for a, b, c in itertools.combinations(sorted(pts), 3):
        if has("trine", a, b) and has("trine", b, c) and has("trine", a, c):
            res.append(("Grand Trine", f"{a}, {b}, {c}"))
            for d in pts - {a, b, c}:
                for x, y, z in [(a, b, c), (b, a, c), (c, a, b)]:
                    if has("opposition", x, d) and has("sextile", d, y) and has("sextile", d, z):
                        res.append(("Kite", f"Grand Trine {a}, {b}, {c} with {d} opposite {x}"))
    for q in itertools.combinations(sorted(pts), 4):
        for a, b, c, d in [(q[0], q[1], q[2], q[3]), (q[0], q[2], q[1], q[3]), (q[0], q[3], q[1], q[2])]:
            if has("opposition", a, b) and has("opposition", c, d) and all(has("square", x, y) for x in (a, b) for y in (c, d)):
                res.append(("Grand Cross", f"{a}–{b} and {c}–{d}"))
    return sorted(set(res))
