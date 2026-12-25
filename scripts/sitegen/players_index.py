"""Which players get a page: everyone in the stat sheets, plus players known only from rosters,
the record book and newspaper clippings (the archive players)."""
from sitegen.data import *  # noqa: F401,F403  (everything defined before this part of the build)


# ---------------------------------------------------------------- players
PLAYER_PAGES = {}
for slug_, rows in pg_by_player.items():
    PLAYER_PAGES[slug_] = rows[0]["name"]
for r in pseasons:
    PLAYER_PAGES.setdefault(r["slug"], r["name"])

# Players from before the stat sheets: known only from rosters (rosters.csv), the record book
# (historical_records.csv) and newspaper clippings of results-only games (newspaper_stats.csv). Each gets a
# shorter player page. A name with no first name or initial ("Schroeder") gets none, since it can't be told
# apart from another player of the same name.
ARCHIVE = OrderedDict()


def _season_span(a, b):
    return [f"{y}-{str(y + 1)[2:]}" for y in range(int(a[:4]), int(b[:4]) + 1)]


def _archive(name, sl=None):
    name = canon(name)
    sl = sl or slug(name)  # a roster line can carry its own page (overrides/same_names.csv)
    if not sl or sl in PLAYER_PAGES and sl not in ARCHIVE or len(name.split()) < 2:
        return None
    return ARCHIVE.setdefault(sl, {"slug": sl, "name": name, "roster": [], "book": [], "clips": [], "seasons": set(),
                                   "grad": None, "grad_how": ""})


for _s, _rs in ROSTERS.items():
    if _s == CURRENT:  # a new player on this season's roster gets a stat-sheet page once he plays, not an archive page
        continue
    for _r in _rs:
        _a = _archive(_r["name"], _r["slug"])
        if _a:
            _a["roster"].append(_r)
            _a["seasons"].add(_s)
            if _r["class_year"] and not _a["grad"]:
                _a["grad"], _a["grad_how"] = _r["class_year"], "grade"
for _h in hist_records:
    _a = _archive(_h["name"]) if _h["name"] else None
    if not _a:
        continue
    _a["book"].append(_h)
    _txt = f"{_h['season']} {_h['note']}"
    _cls = re.search(r"Class of (\d{4})", _txt)
    _rng = re.search(r"(\d{4}-\d{2}) to (\d{4}-\d{2})", _h["season"])
    if _cls and _a["grad_how"] != "book":
        _a["grad"], _a["grad_how"] = int(_cls.group(1)), "book"  # the record book's class year wins over a grade
    if _rng:
        _a["seasons"].update(_season_span(*_rng.groups()))
        if not _a["grad"]:
            _a["grad"], _a["grad_how"] = season_end_year(_rng.group(2)), "book"
    elif re.fullmatch(r"\d{4}-\d{2}", _h["season"]):
        _a["seasons"].add(_h["season"])
_ro_by_date = {g["date"]: g for gs in RESULTS_ONLY.values() for g in gs if g.get("date")}
if os.path.exists(os.path.join(OV, "newspaper_stats.csv")):
    for _r in load(os.path.join(OV, "newspaper_stats.csv")):
        _g = _ro_by_date.get(_r["date"])
        _a = _archive(_r["name"]) if _g and _r["team"].strip().lower() == "bangor" else None
        if _a:
            _a["clips"].append({"g": _g, **{k: num(_r.get(k)) for k in ("pts", "fgm", "fga", "tpm", "tpa", "ftm", "fta",
                                                                          "reb", "ast", "blk")},
                                "number": _r.get("number", ""), "source": _r.get("source", "")})
            _a["seasons"].add(_g["season"])
for _sl, _a in ARCHIVE.items():
    PLAYER_PAGES[_sl] = _a["name"]

# Career totals from the typed 1963-64 to 1972-73 composite stat sheet (overrides/composite_careers.csv), for
# players with no season stats. Numbers are as typed; a stat named in `hold` contradicts the rest of its row and
# isn't shown. `coverage` is "full", or says which end of the career the sheet misses: those are never ranked.
def seasons_text(seasons):
    """'1970-71 to 1971-72', or the one season."""
    return seasons[0] + (f" to {seasons[-1]}" if len(seasons) > 1 else "")


COMPOSITE = OrderedDict()
COMPOSITE_SPAN = "1963–64 to 1972–73"
if os.path.exists(os.path.join(OV, "composite_careers.csv")):
    for _r in load(os.path.join(OV, "composite_careers.csv")):
        _sl = _r["page"].strip() or slug(_r["name"])
        if _sl not in ARCHIVE:
            print(f"composite_careers.csv: {_r['name']} has no archive page ({_sl}), skipped")
            continue
        _hold = set(filter(None, _r["hold"].split("|")))
        _c = {k: num(_r[k]) for k in ("pts", "fgm", "fga", "ftm", "fta", "oreb", "dreb", "ast", "pf")}
        _c["reb"] = _c["oreb"] + _c["dreb"]
        for _k in _hold:
            _c[_k] = None
        for _k, _m, _t in (("fg_pct", "fgm", "fga"), ("ft_pct", "ftm", "fta")):
            _c[_k] = _c[_m] / _c[_t] if _c[_m] is not None and _c[_t] else None
        _n, _cov = int(_r["seasons"]), _r["coverage"].strip()
        # years played, only when the varsity rosters name him in as many seasons as the sheet counts
        _yrs = sorted(r["season"] for r in ARCHIVE[_sl]["roster"] if "second team" not in (r.get("position") or "").lower()
                      and "1963-64" <= r["season"] <= "1972-73")
        for _h in ARCHIVE[_sl]["book"]:  # or the record book gives his years
            _rng = re.search(r"(\d{4}-\d{2}) to (\d{4}-\d{2})", _h["season"])
            if _rng and len(_season_span(*_rng.groups())) == _n:
                _yrs = _season_span(*_rng.groups())
        _count = f"{_n} season" + ("s" if _n != 1 else "")
        COMPOSITE[_sl] = {**_c, "name": ARCHIVE[_sl]["name"], "slug": _sl, "n": _n, "held": bool(_hold),
                          "full": _cov == "full", "coverage": _cov.replace("-", "–"),
                          "years": f"{_yrs[0][:4]}–{season_end_year(_yrs[-1])}" if len(_yrs) == _n else _count,
                          "seasons": _yrs if len(_yrs) == _n else [],
                          "season": seasons_text(_yrs) if len(_yrs) == _n else _count}


def book_seasons(h):
    """The seasons of a record-book career mark. Where the book gives only a class year ("Class of 1996") and the
    player's page accounts for his whole varsity career, that career ("1993-94 to 1995-96"); else the book's words."""
    m = re.fullmatch(r"Class of (\d{4})", h["season"].strip())
    if not m:
        return h["season"]
    sl = slug(h["name"])
    count = re.search(r"(\d) varsity season", h["note"])
    if sl in COMPOSITE and COMPOSITE[sl]["full"]:
        yrs, whole = COMPOSITE[sl]["seasons"], True
    elif sl in ARCHIVE:  # the varsity photos, without any year on the second team
        yrs = sorted({r["season"] for r in ARCHIVE[sl]["roster"] if "second team" not in (r.get("position") or "").lower()})
        whole = bool(count) and len(yrs) == int(count.group(1))
    else:
        yrs = sorted({r["season"] for r in ps_by_player.get(sl, [])})
        whole = any(c["slug"] == sl and c.get("partial") != "Y" for c in pcareers) \
            or bool(count) and len(yrs) == int(count.group(1))
    if not whole or not yrs or season_end_year(yrs[-1]) != int(m.group(1)) or yrs != _season_span(yrs[0], yrs[-1]):
        return h["season"]
    return seasons_text(yrs)

# Honors (overrides/honors.csv: season, name, honor, note): All-Conference picks, area and state honors, team
# awards and captains, from the coach's season summaries. Each links to the player's page for that season:
# the roster or stat-sheet player of that name, else a roster line with his initial ("L. Friell" for Lee Friell).
HONOR_GROUPS = [
    ("conf", ["All-Conference 1st team", "All-Conference 2nd team", "All-Conference", "All-Conference honorable mention"]),
    ("area", ["All-State honorable mention", "All-Coulee Region", "All-Coulee Region honorable mention", "All-tournament team"]),
    ("award", ["Most Valuable Player", "Offensive MVP", "Defensive MVP", "Best rebounder", "Best free-throw shooter",
               "Most improved", "Spirit award", "Sportsmanship award"]),
    ("captain", ["Captain"]),
]
HONOR_ORDER = {h: i for i, h in enumerate(h for _, hs in HONOR_GROUPS for h in hs)}
HONOR_GROUP = {h: g for g, hs in HONOR_GROUPS for h in hs}


def _honor_slug(season, name):
    for r in ROSTERS.get(season, []):
        if r["name"].strip() == name:
            return r["slug"]
    for r in pseasons:
        if r["season"] == season and r["name"] == name:
            return r["slug"]
    first, last = name.split()[0], name.split()[-1]
    initial = {r["slug"] for r in ROSTERS.get(season, []) if r["name"].strip() == f"{first[0]}. {last}"}
    if len(initial) == 1:  # two "T. Oliver"s that season: can't tell which, so his own page
        return initial.pop()
    sl = slug(name)
    return sl if sl in PLAYER_PAGES else None


HONORS = []
if os.path.exists(os.path.join(OV, "honors.csv")):
    for _r in load(os.path.join(OV, "honors.csv")):
        HONORS.append({**_r, "slug": _honor_slug(_r["season"], _r["name"].strip()),
                       "group": HONOR_GROUP.get(_r["honor"], "award"), "order": HONOR_ORDER.get(_r["honor"], 99)})
HONORS.sort(key=lambda h: (h["season"], h["order"]))
HONORS_BY_PLAYER, HONORS_BY_SEASON = defaultdict(list), defaultdict(list)
for _h in HONORS:
    HONORS_BY_SEASON[_h["season"]].append(_h)
    if _h["slug"]:
        HONORS_BY_PLAYER[_h["slug"]].append(_h)
