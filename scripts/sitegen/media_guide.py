"""The season's media guide: a printable, page-by-page book (media-guide/<season>.html, which
scripts/media_guide_pdf.py prints to a PDF) and its landing page (media-guide/index.html).

Everything in it comes from the data, except what overrides/media_guide.json supplies by hand: quick facts
(gym, enrollment, contacts), the coaching staff and coach's bio, and player bios. A missing piece shows as a
dashed "To add" box, so the layout is complete before the words are in.

The book is laid out in fixed Letter-size pages here, in Python, so the contents page can give page numbers:
long lists (the schedule, year-by-year records, honors) are split into pages by an estimate of the lines each
row takes. Open the book in a browser to check: a small script at the end of the page outlines in red any
page whose content runs past its bottom edge."""
from sitegen.views import *  # noqa: F401,F403  (everything defined before this part of the build)

MG_FILE = os.path.join(OV, "media_guide.json")
MG_PDF_DIR = os.path.join(OV, "media_guide")
CLASS_NAME = {"SR": "Senior", "JR": "Junior", "SO": "Sophomore", "FR": "Freshman"}
GRADE_CLASS = {"12": "SR", "11": "JR", "10": "SO", "9": "FR"}


def mg_settings():
    if not os.path.exists(MG_FILE):
        return {}
    with open(MG_FILE) as f:
        return json.load(f)


def _rec(w, l, t=0):
    return f"{w}–{l}" + (f"–{t}" if t else "")


def _pct(w, l, t=0):
    g = w + l + t
    return f"{(w + 0.5 * t) / g:.3f}".lstrip("0") if g else ""


def _chunk(rows, budget, cost=lambda r: 1):
    """Split rows into pages: each page takes rows until their estimated lines pass the budget."""
    pages, cur, used = [], [], 0
    for r in rows:
        c = cost(r)
        if cur and used + c > budget:
            pages.append(cur)
            cur, used = [], 0
        cur.append(r)
        used += c
    if cur:
        pages.append(cur)
    return pages


def _lines(text, per_line):
    return max(1, math.ceil(len(text or "") / per_line))


# ---------------------------------------------------------------- roster and player profiles
def mg_roster(season):
    """This season's players: everyone in a box score so far, plus anyone on the preseason roster
    (rosters.csv), with the box score's number and class winning over the preseason list."""
    latest = {}
    for g in games_by_season.get(season, []):
        for r in pg_by_game.get(g["game_id"], []):
            latest[r["slug"]] = r
    pre = {r["slug"]: r for r in ROSTERS.get(season, [])}
    out = []
    for sl in set(latest) | set(pre):
        b, p = latest.get(sl, {}), pre.get(sl, {})
        cls = (b.get("class") or "").strip().upper() or GRADE_CLASS.get((p.get("grade") or "").strip(), "")
        num_ = (b.get("number") or "").strip() or (p.get("number") or "").strip()
        out.append({"slug": sl, "name": b.get("name") or canon(p.get("name", "")), "number": num_,
                    "cls": cls, "cls_name": CLASS_NAME.get(cls, ""), "pos": (p.get("position") or "").strip(),
                    "ht": re.sub(r"^(\d)'(\d+)$", r"\1′\2″", (p.get("height") or "").strip()),
                    "grad": season_end_year(season) + {"SR": 0, "JR": 1, "SO": 2, "FR": 3}.get(cls, 0) if cls else ""})
    out.sort(key=lambda r: (int(r["number"]) if r["number"].isdigit() else 999, r["name"]))
    return out


CAREER_HIGHS = [("pts", "point"), ("reb", "rebound"), ("ast", "assist"), ("stl", "steal"), ("tpm", "3-pointer")]


def player_profile(p, season, bios):
    sl = p["slug"]
    seasons = sorted(ps_by_player.get(sl, []), key=lambda r: r["season"])
    rows = [{"season": r["season"].replace("-", "–"), "current": r["season"] == season, **season_stat_row(r)}
            for r in seasons]
    car = career_by_player.get(sl)
    highs = []
    games_ = [r for r in pg_by_player.get(sl, []) if r["game_id"] in games_by_id]
    for k, label in CAREER_HIGHS:
        vals = [r for r in games_ if r.get(k)]
        if not vals:
            continue
        best = max(vals, key=lambda r: (r[k], r["date"]))
        g = games_by_id[best["game_id"]]
        highs.append({"label": label + ("" if best[k] == 1 else "s"), "value": fmt_int(best[k]),
                      "vs": f"{'at' if g['site'] == 'away' else 'vs.'} {g['opponent']}, {fmt_date(g['date'])}"})
    bio = bios.get(p["name"], {})
    if isinstance(bio, str):
        bio = {"bio": bio}
    return {**p, "rows": rows, "career": season_stat_row(car) if car and len(seasons) > 1 else None,
            "highs": highs, "honors": HONORS_BY_PLAYER.get(sl, []), "bio": (bio.get("bio") or "").strip(),
            "photo": PLAYER_PHOTOS.get(sl), "notes": bio.get("notes", "")}


# ---------------------------------------------------------------- the book
def media_guide(sections, opps):
    season = CURRENT
    if not games_by_season.get(season) and not ROSTERS.get(season):
        return
    cfg = mg_settings()
    label = season.replace("-", "–")
    h = hist_by_season.get(season, {})
    coach_name = (cfg.get("head_coach") or h.get("coach") or "").strip()
    coach = next((c for c in coach_list if c["name"] == coach_name), None)
    sched = games_by_season.get(season, [])
    done = [g for g in sched if g["result"] in ("W", "L")]
    through = done[-1]["date"] if done else ""
    prev = next((s for s in reversed(DATA_SEASONS) if s < season), None)
    pre = preseason(season)

    pages = []

    def page(kind, section=None, **data):
        pages.append({"kind": kind, "section": section, **data})

    # ---- quick facts: from the data, with media_guide.json filling in (or overriding) the rest
    facts_cfg = cfg.get("facts", {})
    state_trips = sum(1 for x in history if TITLE_RES["state"].search(x["notes"]))
    cw, cl = (int(h.get("w") or 0), int(h.get("l") or 0))
    quick = [
        ("School", facts_cfg.get("school") or "Bangor High School"),
        ("Location", facts_cfg.get("location") or "Bangor, Wisconsin"),
        ("Nickname", "Cardinals"), ("Colors", "Red, black and white"),
        ("Enrollment", facts_cfg.get("enrollment", "")),
        ("Conference", facts_cfg.get("conference", "")),
        ("WIAA division", facts_cfg.get("division", "")),
        ("Home court", facts_cfg.get("gym", "")),
        ("Capacity", facts_cfg.get("capacity", "")),
        ("Head coach", coach_name),
        ("Record at Bangor", f"{_rec(coach['w'], coach['l'], coach['t'])} ({len(coach['seasons'])} seasons)" if coach else ""),
        (f"{prev.replace('-', '–')} record" if prev else "", _rec(int(hist_by_season[prev]['w']), int(hist_by_season[prev]['l']))
         if prev and hist_by_season.get(prev, {}).get("w") else ""),
        (f"{label} record", _rec(cw, cl) + (f" (through {fmt_date(through)})" if done else "") if done else "Season opens " + fmt_date(sched[0]["date"]) if sched else ""),
        ("Players returning", str(pre.get("returning_n", "")) if pre.get("returning_n") is not None else ""),
    ]
    quick = [(k, v) for k, v in quick if k]
    contacts = cfg.get("contacts", [])
    program = [(f"{FACTS['w']:,}–{FACTS['l']:,}", "All-time record"), (FACTS["pct"], "Winning percentage"),
               (FACTS["seasons"], f"Seasons since {FACTS['first']}"), (FACTS["conf_titles"], "Conference titles"),
               (FACTS["regional_titles"], "Regional titles"), (state_trips, "State tournament trips"),
               (FACTS["state_titles"], "State championship" + ("s" if FACTS["state_titles"] != 1 else "")),
               (len(coach_list), "Head coaches")]

    # ---- schedule
    o_by = {o["slug"]: o for o in opps.values()}
    sched_rows = []
    for g in sched:
        o = o_by.get(g["opp_slug"])
        prior = [x for x in (o["games"] if o else []) if x["date"] < g["date"]]
        sched_rows.append({"g": g, "series": _rec(*[sum(x["result"] == r for x in prior) for r in "WL"]) if prior else "First meeting"})

    # ---- roster and profiles
    roster = mg_roster(season)
    bios = cfg.get("players", {})
    profiles = [player_profile(p, season, bios) for p in roster]
    cur_stats = sorted((r for r in ps_by_season.get(season, [])), key=lambda r: -(r.get("pts") or 0))
    cur_rows = [{"name": r["name"], "number": r.get("number", ""), **season_stat_row(r)} for r in cur_stats]

    # ---- the opponents: Bangor's all-time series with each team on this year's schedule
    series = []
    for sl in OrderedDict((g["opp_slug"], 1) for g in sched):
        o = o_by.get(sl)
        if not o:
            continue
        gs = o["games"]
        cur, _ = streaks(gs)
        last = gs[-1] if gs else None
        series.append({"name": o["name"], "w": o["w"], "l": o["l"], "pct": _pct(o["w"], o["l"]),
                       "first": gs[0]["season"].replace("-", "–") if gs else "", "streak": cur,
                       "last": last, "conf": any(g["conference"] == "Y" for g in sched if g["opp_slug"] == sl)})
    series.sort(key=lambda s: (not s["conf"], s["name"]))

    # ---- last season in review
    review = None
    if prev:
        pgames = [g for g in games_by_season.get(prev, []) if g["result"] in ("W", "L")]
        w = l = 0
        for g in pgames:
            w += g["result"] == "W"
            l += g["result"] == "L"
            g["mg_record"] = f"{w}–{l}"
        ps = sorted(ps_by_season.get(prev, []), key=lambda r: -(r.get("pts") or 0))
        ss = season_summary(prev)
        cw_ = sum(g["result"] == "W" for g in pgames if g["conference"] == "Y")
        cl_ = sum(g["result"] == "L" for g in pgames if g["conference"] == "Y")
        tot = {k: sum(r[k] for r in ps if r.get(k) is not None) if any(r.get(k) is not None for r in ps) else None
               for k in STATS}
        tot["gp"] = len(pgames)
        review = {"season": prev, "label": prev.replace("-", "–"), "s": ss, "games": pgames,
                  "conf": _rec(cw_, cl_) if cw_ + cl_ else "", "home": wl([g for g in pgames if g["site"] == "home"]),
                  "away": wl([g for g in pgames if g["site"] != "home"]), "leaders": leaders(prev),
                  "players": [{"name": r["name"], "number": r.get("number", ""), "slug": r["slug"], **season_stat_row(r)} for r in ps],
                  "team": season_stat_row(tot), "honors": HONORS_BY_SEASON.get(prev, []),
                  "photo": (TEAM_PHOTOS.get(prev) or [None])[0]}

    # ---- records: the top five in the main categories
    def top(sec, stats):
        cats = {c["stat"]: c for c in sections.get(sec, {}).get("cats", [])}
        out = []
        for st in stats:
            c = cats.get(st)
            if c:
                out.append({**c, "entries": [e for e in c["entries"] if e["rank"] <= 5][:5]})
        return out
    record_pages = [
        ("Individual game records", top("individual-game", ["pts", "reb", "ast", "stl", "blk", "tpm", "ftm", "fgm"])),
        ("Individual season records", top("individual-season", ["pts", "ppg", "reb", "ast", "stl", "blk", "tpm", "ft_pct"])),
        ("Individual career records", top("individual-career", ["pts", "reb", "ast", "stl", "blk", "tpm", "gp", "ft_pct"])),
        ("Team records", top("team-game", ["pts", "margin", "fewest_opp_pts", "tpm"]) +
         top("team-season", ["wins", "win_pct", "ppg", "opp_ppg"])),
    ]

    # ---- history: year by year, coaches, championships, honors
    yby = [{"season": x["season"], "label": x["season"].replace("-", "–"), "rec": _rec(int(x["w"]), int(x["l"]), int(x["t"] or 0))
            if x["w"] != "" else "", "pct": _pct(int(x["w"]), int(x["l"]), int(x["t"] or 0)) if x["w"] != "" else "",
            "coach": x["coach"], "notes": x["notes"], "current": x["season"] == season} for x in history]
    chrono = sorted(coach_list, key=lambda c: c["seasons"][0])
    coaches_all = [{**c, "span": c["seasons"][0].replace("-", "–") + (f" to {c['seasons'][-1].replace('-', '–')}"
                                                                         if len(c["seasons"]) > 1 else ""),
                    "rec": _rec(c["w"], c["l"], c["t"])} for c in chrono]
    titles = OrderedDict((k, [x["season"].replace("-", "–") for x in history if TITLE_RES[k].search(x["notes"])])
                         for k in ("conf", "regional", "sectional", "state"))
    post = [x for x in yby if re.search(r"regional|sectional|state", x["notes"], re.I)]
    conf_honors = []
    for s in sorted({x["season"] for x in HONORS if x["group"] in ("conf", "area")}, reverse=True):
        hs = [x for x in HONORS_BY_SEASON[s] if x["group"] in ("conf", "area")]
        conf_honors.append({"label": s.replace("-", "–"), "list": hs})

    # ---- lay out the pages
    page("cover")
    page("contents")  # filled in once every page is placed
    page("facts", "Quick facts", quick=quick, program=program, contacts=contacts, returning=pre.get("returning_all", []),
         prev_label=prev.replace("-", "–") if prev else "")
    for i, rows in enumerate(_chunk(sched_rows, 30)):
        page("schedule", f"{label} schedule", rows=rows, cont=i > 0, through=through)
    page("roster", f"{label} roster", roster=roster, stats=cur_rows, cols=cols_for(cur_stats), through=through)
    ptxt = lambda p: 9 + len(p["rows"]) + (1 if p["career"] else 0) + _lines(p["bio"], 95) + (2 if p["honors"] else 0)
    for i, ps in enumerate(_chunk(profiles, 44, ptxt)):
        page("profiles", "Player profiles", players=ps, cont=i > 0)
    staff = cfg.get("staff", [])
    page("coach", "Coaching staff", coach=coach, coach_bio=(cfg.get("coach_bio") or "").strip(), staff=staff,
         d=coach_page_data(coach) if coach else None, nth=ordinal(len(coach["seasons"])) if coach else "")
    if review:
        page("review", f"{review['label']} in review", r=review)
        page("review_stats", f"{review['label']} in review", r=review, cols=cols_for(ps_by_season.get(prev, [])), cont=True)
    page("series", "Series history", series=series)
    for i, (title, cats) in enumerate(record_pages):
        page("records", "Record book", title=title, cats=cats, cont=i > 0)
    pcost = lambda r: _lines(r["notes"], 92)
    first = _chunk(list(reversed(post)), 24, pcost)[0] if post else []
    page("titles", "Championships", titles=titles, post=first)
    for rows in _chunk(list(reversed(post))[len(first):], 44, pcost):
        page("titles", "Championships", titles=None, post=rows, cont=True)
    yrows = list(reversed(yby))
    for i, rows in enumerate(_chunk(yrows, 44, lambda r: _lines(r["notes"], 72))):
        page("yby", "Year by year", rows=rows, cont=i > 0)
    page("coaches", "Head coaches", coaches=coaches_all)
    for i, rows in enumerate(_chunk(conf_honors, 125, lambda s: 2 + len(s["list"]))):
        page("honors", "All-Conference honors", seasons=rows, cont=i > 0)
    page("back")

    # page numbers and the contents
    toc = OrderedDict()
    for n, p in enumerate(pages, 1):
        p["n"] = n
        if p["section"] and p["section"] not in toc:
            toc[p["section"]] = n
    pages[1]["toc"] = list(toc.items())

    sh = page_share("media-guide", f"Bangor Cardinals boys basketball {label} media guide", "Media guide", f"{label} Media Guide",
                    f"Roster, schedule, player profiles, records and history · {len(pages)} pages",
                    [(_rec(cw, cl) if done else None, f"{label} record"), (len(roster), "Players"),
                     (f"{FACTS['w']:,}–{FACTS['l']:,}", "All-time record")])
    ctx = dict(pages=pages, season=season, label=label, coach_name=coach_name, through=through,
               logo="static/img/cardinal.png", team_photo=(GUIDE_PHOTOS.get(season) or TEAM_PHOTOS.get(season) or [None])[0],
               school=quick[0][1], pdf_name=pdf_filename(season), **sh)
    render("media_guide_book.html", f"media-guide/{season}.html", **ctx)
    PAGES.remove(f"media-guide/{season}.html")  # the landing page is the one search engines should find

    # the PDF, if one has been printed (scripts/media_guide_pdf.py)
    pdf_src = os.path.join(MG_PDF_DIR, pdf_filename(season))
    meta = {}
    if os.path.exists(pdf_src):
        shutil.copyfile(pdf_src, os.path.join(OUT, "media-guide", pdf_filename(season)))
        mpath = os.path.join(MG_PDF_DIR, "pdf.json")
        if os.path.exists(mpath):
            with open(mpath) as f:
                meta = json.load(f).get(season, {})
        meta["size"] = f"{os.path.getsize(pdf_src) / 1e6:.1f} MB"
    todo = mg_todo(cfg, roster, coach_bio=(cfg.get("coach_bio") or "").strip(), quick=quick)
    render("media_guide.html", "media-guide/index.html", section="media-guide", label=label, season=season,
           toc=pages[1]["toc"], n_pages=len(pages), pdf=meta if os.path.exists(pdf_src) else None,
           pdf_name=pdf_filename(season), through=through, todo=todo, **sh)


def pdf_filename(season):
    return f"Bangor-Cardinals-{season}-Media-Guide.pdf"


def mg_todo(cfg, roster, coach_bio, quick):
    """What the guide still shows a 'To add' box for (listed in the build log)."""
    missing = [k for k, v in quick if not v]
    if not coach_bio:
        missing.append("head coach's bio")
    if not cfg.get("staff"):
        missing.append("coaching staff")
    bios = cfg.get("players", {})
    nob = [p["name"] for p in roster if not (bios.get(p["name"], {}) if not isinstance(bios.get(p["name"]), str)
                                              else {"bio": bios[p["name"]]}).get("bio")]
    if nob:
        missing.append(f"{len(nob)} player bio{'s' if len(nob) != 1 else ''}")
    nop = [p["name"] for p in roster if p["slug"] not in PLAYER_PHOTOS]
    if nop:
        missing.append(f"{len(nop)} headshot{'s' if len(nop) != 1 else ''}")
    if not (GUIDE_PHOTOS.get(CURRENT) or TEAM_PHOTOS.get(CURRENT)):
        missing.append("team photo")
    if missing:
        print("media guide: still to add (overrides/media_guide.json, overrides/photos.csv): " + ", ".join(missing))
    return missing
