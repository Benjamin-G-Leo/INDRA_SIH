"""
Turn the cleaned database into the JSON file the dashboard reads (schema 1.0.0, see dashboard_prototype_2/lib/types.ts).

  python ingest.py --reset            # once: fills weather_platform.db
  python train_classifier.py          # optional: lets the ML model label posts the rules miss
  python export_dashboard.py          # writes ../dashboard_prototype_2/public/data/indra-dataset.json

How an incident is built (the pipeline never looks at ground-truth columns like event_id or hazard_label):
  1. every clean public post gets a hazard: the rule tag if a rule fired, else the ML model's guess
  2. posts with the same state + hazard are chained into one incident while no gap between posts exceeds --gap-hours
  3. an IMD record for the same state + hazard whose valid time falls in the incident window "verifies" it:
     severity comes from the IMD colour, status becomes Verified, and the reading (temperature, rainfall ...) is shown
  4. incidents with 2+ posts or an IMD match are kept; the best --max-incidents are exported
  5. confidence = mean post credibility x 100 (same formula as the dashboard's prototype fixture)
Inputs are real data, so every record is marked isSynthetic = False.
"""
import argparse, json, os, sqlite3
from collections import Counter
from datetime import datetime, timedelta, timezone


SCHEMA_VERSION = "1.0.0"
SEV_MAP = {"Red": "critical", "Orange": "high", "Yellow": "moderate", "Green": "low"}
SEV_RANK = {"critical": 3, "high": 2, "moderate": 1, "low": 0, None: -1}
SOURCE_KIND = {"twitter_x": "social_media", "facebook": "social_media", "youtube_comment": "social_media",
               "news_portal": "news", "whatsapp_forward": "messaging", "citizen_app": "citizen_app"}
RAIN = {"Heavy Rainfall", "Very Heavy Rainfall", "Extremely Heavy Rainfall", "Flood"}
WIND = {"Cyclone", "Extreme Wind", "Strong Surface Winds", "Squall", "Dust Storm", "Dust-Raising Winds"}
HEAT = {"Heatwave", "Hot Day", "Hot & Humid", "Warm Night"}
COLD = {"Cold Wave", "Cold Day", "Ground Frost"}
DATA_SOURCE = "pipeline"


def parse_dt(s): return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
def iso(dt): return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
def season(m): return "Winter" if m in (12, 1, 2) else "Pre-monsoon" if m in (3, 4, 5) else "Monsoon" if m in (6, 7, 8, 9) else "Post-monsoon"


def load_posts(db, use_model):
    posts = [dict(r) for r in db.execute("SELECT * FROM public_clean WHERE state IS NOT NULL AND state<>'' AND latitude IS NOT NULL")]
    for p in posts: p["hazard"] = p["hazard_rule"] or None
    missing = [p for p in posts if not p["hazard"]]
    if missing and use_model:
        try:
            from train_classifier import load_model, predict
            for p, (h, _) in zip(missing, predict(load_model(), [p["text_original"] for p in missing])): p["hazard"] = h
        except Exception as e:  # no model trained / scikit-learn missing -> rules only
            print(f"note: ML model not used ({type(e).__name__}); posts without a rule tag are skipped")
    return [p for p in posts if p["hazard"]]


def cluster(posts, gap_hours):
    groups = {}
    for p in sorted(posts, key=lambda p: p["posted_at_utc"]): groups.setdefault((p["state"], p["hazard"]), []).append(p)
    out = []
    for (state, hazard), g in groups.items():
        cur = [g[0]]
        for p in g[1:]:
            if parse_dt(p["posted_at_utc"]) - parse_dt(cur[-1]["posted_at_utc"]) > timedelta(hours=gap_hours): out.append((state, hazard, cur)); cur = []
            cur.append(p)
        out.append((state, hazard, cur))
    return out


def reading(hazard, imd):
    f = lambda v, fmt: fmt.format(v) if v is not None else None
    if hazard in HEAT: return f(imd["temp_max_c"], "{:.1f}°C")
    if hazard in COLD: return f(imd["temp_min_c"], "{:.1f}°C")
    if hazard in RAIN: return f(imd["rainfall_mm_24h"], "{:.0f} mm")
    if hazard in WIND: return f(imd["wind_speed_kmph"], "{:.0f} km/h")
    if hazard == "Fog": return f(imd["visibility_m"], "{:.0f} m visibility")
    if hazard == "Heavy Snowfall": return f(imd["snowfall_cm"], "{:.0f} cm")
    return None


def is_live(r): return str(r["record_id"]).startswith(("IMD-LIVE-", "LIVE-"))   # imd_live.py / feeds.py, from real feeds


# Official sources in live mode, by record-id prefix: (prefix, dataSource value, name used in texts)
OFFICIAL = (("LIVE-SACHET-", "sachet", "SACHET"), ("LIVE-USGS-", "usgs", "USGS"), ("IMD-LIVE-", "imd_api", "IMD"))


def official_source(r):
    rid = str(r["record_id"])
    return next((src for pre, src, _ in OFFICIAL if rid.startswith(pre)), DATA_SOURCE + "_imd")


def issuer(r):
    """Who issued an official record, for alert texts: 'Ladakh SDMA (SACHET)', 'USGS', 'IMD'."""
    rid, centre = str(r["record_id"]), (r.get("issuing_centre") or "").strip()
    if rid.startswith("LIVE-SACHET-"): return f"{centre} (SACHET)" if centre else "SACHET"
    if rid.startswith("LIVE-USGS-"): return "USGS"
    return "IMD"


def imd_source_record(r):
    v = parse_dt(r["valid_at_utc"]); ist = v + timedelta(hours=5, minutes=30)
    rec = dict(kind="imd", recordId=r["record_id"], observationDate=ist.strftime("%Y-%m-%d"), observationTimeIst=ist.strftime("%H:%M"),
               year=ist.year, month=ist.month, season=season(ist.month),
               stationId=next((name for pre, _, name in OFFICIAL if str(r["record_id"]).startswith(pre)), "IMD") + "-" + (r["district"] or r["state"]).upper().replace(" ", "-")[:12],
               stationName=r["district"] or r["state"], state=r["state"], district=r["district"] or "", latitude=r["latitude"], longitude=r["longitude"],
               disasterType=r["hazard_type"], allHazards=[r["hazard_type"]],
               dataSource=official_source(r), isSynthetic=False)
    for k, col in (("tempMaxC", "temp_max_c"), ("tempMinC", "temp_min_c"), ("rainfallMm", "rainfall_mm_24h")):
        if r[col] is not None: rec[k] = r[col]
    if SEV_MAP.get(r["severity"]): rec["imdAlertColor"] = (r["severity"] or "").lower()
    return rec


def imd_only_incidents(imd_rows, used, start, max_n):
    """Official IMD warnings and hazardous IMD station observations that no public post was matched to become incidents
    of their own (one per state, district/station and hazard). Without social-media feeds this is what a live dashboard shows."""
    groups = {}
    for r in imd_rows:
        if r["record_id"] in used or SEV_MAP.get(r["severity"]) in (None, "low"): continue
        groups.setdefault((r["state"], r["district"], r["hazard_type"]), []).append(r)
    ranked = sorted(groups.items(), key=lambda kv: (-max(SEV_RANK[SEV_MAP[r["severity"]]] for r in kv[1]),
                                                    min(r["valid_at_utc"] for r in kv[1]), kv[0][0], kv[0][1] or ""))[:max_n]
    incidents, alerts, records = [], [], []
    for n, ((state, district, hazard), rs) in enumerate(ranked, start):
        rs.sort(key=lambda r: r["valid_at_utc"])
        sev = max((SEV_MAP[r["severity"]] for r in rs), key=lambda x: SEV_RANK[x])
        srcs = {official_source(r) for r in rs}
        iid, place = f"INC-{n:04d}", district or state
        days = sorted({(parse_dt(r["valid_at_utc"]) + timedelta(hours=5, minutes=30)).strftime("%d %b") for r in rs})
        inc = dict(incidentId=iid, eventType=hazard, place=place, state=state, latitude=rs[0]["latitude"], longitude=rs[0]["longitude"],
                   observedAt=iso(parse_dt(rs[0]["valid_at_utc"])), updatedAt=iso(max(parse_dt(r["issued_at_utc"] or r["valid_at_utc"]) for r in rs)),
                   severity=sev, sourceCount=len(rs), supportingSourceIds=[r["record_id"] for r in rs], status="Verified",
                   dataSource=srcs.pop() if len(srcs) == 1 else "official", isSynthetic=False)
        if district: inc["district"] = district
        incidents.append(inc)
        top = max(rs, key=lambda r: SEV_RANK[SEV_MAP[r["severity"]]])
        where = place + (f", {state}" if district else "")
        if any(r["record_type"] == "warning" for r in rs):
            top = max((r for r in rs if r["record_type"] == "warning"), key=lambda r: SEV_RANK[SEV_MAP[r["severity"]]])
            text = f"{issuer(top)} {top['severity'].lower()} warning: {hazard} for {where} ({', '.join(days)}). No public reports linked yet."
        elif all(issuer(r) == "USGS" for r in rs):
            text = (f"{hazard} recorded by USGS near {where} ({', '.join(days)}). "
                    f"{top['severity']} level is INDRA's estimate from magnitude, not an official warning.")
        else:
            text = (f"{hazard} observed at IMD station {where} ({', '.join(days)}). "
                    f"{top['severity']} level is INDRA's estimate from IMD thresholds, not an IMD warning.")
        alerts.append(dict(alertId=f"ALERT-{iid}", incidentId=iid, severity=sev, eventType=hazard, place=place, time=inc["updatedAt"],
                           text=text,
                           confidence="Official alert", source=inc["dataSource"], status="Verified",
                           createdAt=inc["observedAt"], updatedAt=inc["updatedAt"], isSynthetic=False))
        records += [imd_source_record(r) for r in rs]
    return incidents, alerts, records


def build(db, max_incidents=60, gap_hours=6, window_hours=6, use_model=True, imd_only=False, max_imd_incidents=150, data_as_of=None):
    db.row_factory = sqlite3.Row
    imd_rows = [dict(r) for r in db.execute("SELECT * FROM imd_clean")]
    imd_by = {}
    for r in imd_rows: imd_by.setdefault((r["state"], r["hazard_type"]), []).append(r)

    cands = []
    for state, hazard, g in cluster(load_posts(db, use_model), gap_hours):
        t0, t1 = parse_dt(g[0]["posted_at_utc"]), parse_dt(g[-1]["posted_at_utc"])
        near = [r for r in imd_by.get((state, hazard), []) if t0 - timedelta(hours=window_hours) <= parse_dt(r["valid_at_utc"]) <= t1 + timedelta(hours=window_hours)]
        if len(g) < 2 and not near: continue
        conf = round(sum(p["credibility"] or .5 for p in g) / len(g) * 100)
        sev = max((SEV_MAP.get(r["severity"]) for r in near), key=lambda s: SEV_RANK[s], default=None)
        cands.append(dict(state=state, hazard=hazard, posts=g, imd=near, t0=t0, t1=t1, conf=conf, sev=sev,
                          score=(len(g) + (3 if near else 0), conf)))
    cands = sorted(cands, key=lambda c: c["score"], reverse=True)[:max_incidents]
    cands.sort(key=lambda c: (c["t0"], c["state"], c["hazard"]))

    incidents, alerts, source_records, seen_imd = [], [], [], set()
    for n, c in enumerate(cands, 1):
        iid, eid = f"INC-{n:04d}", f"EVT-{n:04d}"
        g = c["posts"]
        district = Counter(p["district"] for p in g if p["district"]).most_common(1)
        district = district[0][0] if district and district[0][1] * 2 >= len(g) else None   # only if most reports agree
        verified = bool(c["imd"]) and c["conf"] >= 50
        inc = dict(incidentId=iid, linkedEventId=eid, eventType=c["hazard"], place=district or c["state"], state=c["state"],
                   latitude=round(sum(p["latitude"] for p in g) / len(g), 4), longitude=round(sum(p["longitude"] for p in g) / len(g), 4),
                   observedAt=iso(c["t0"]), updatedAt=iso(max([c["t1"]] + [parse_dt(r["valid_at_utc"]) for r in c["imd"]])),
                   confidence=c["conf"], sourceCount=len(g), supportingSourceIds=[p["record_id"] for p in g],
                   status="Verified" if verified else "Detected",
                   dataSource=DATA_SOURCE + ("+official" if c["imd"] else ""), isSynthetic=False)
        if district: inc["district"] = district
        if c["sev"]: inc["severity"] = c["sev"]
        ranked = sorted(c["imd"], key=lambda r: SEV_RANK[SEV_MAP.get(r["severity"])], reverse=True)
        val = next((v for v in (reading(c["hazard"], r) for r in ranked) if v), None)   # first matched bulletin that has the reading
        if val: inc["value"] = val
        incidents.append(inc)

        if c["sev"] in ("critical", "high", "moderate"):   # operational alerts only where an official (IMD) severity backs them
            where = f"{inc['place']}, {c['state']}" if district else c["state"]
            alerts.append(dict(alertId=f"ALERT-{iid}", incidentId=iid, severity=c["sev"], eventType=c["hazard"], place=inc["place"], time=inc["updatedAt"],
                               text=f"{c['hazard']} reported in {where}. {len(g)} public report{'s' if len(g) != 1 else ''}"
                                    f"{' verified against ' if verified else ' matched with '}"
                                    f"{' and '.join(sorted({issuer(r) for r in c['imd']}))} official records"
                                    f"{' (' + val + ')' if val else ''}.",
                               confidence=f"{c['conf']}%", source=inc["dataSource"], status=inc["status"],
                               createdAt=inc["observedAt"], updatedAt=inc["updatedAt"], isSynthetic=False))

        for p in g:
            low = "low_signal" in (p["qc_flags"] or "")
            source_records.append(dict(
                kind="public", sourceRecordId=p["record_id"], source=p["source_platform"], sourceKind=SOURCE_KIND.get(p["source_platform"], "other"),
                authorHandle=p["source_handle"], authorVerified=False, authorFollowers=p["followers"], language=p["language"],
                text=p["text_clean"], hashtags=["#" + h for h in (p["hashtags"] or "").split(",") if h],
                postedAt=iso(parse_dt(p["posted_at_utc"])), state=p["state"], locality=p["district"], latitude=p["latitude"], longitude=p["longitude"],
                likes=p["likes"], reposts=p["shares"], disasterTypeClaimed=p["hazard"], isRealCrisis=not low, label="rumour" if low else "real",
                linkedEventId=eid, credibilityScore=p["credibility"], urgency="high" if p["corroboration_count"] >= 3 else "medium" if p["corroboration_count"] >= 1 else "low",
                dataSource=DATA_SOURCE, isSynthetic=False))
        for r in c["imd"]:
            if r["record_id"] in seen_imd: continue
            seen_imd.add(r["record_id"]); source_records.append(imd_source_record(r))

    if imd_only:
        inc2, al2, rec2 = imd_only_incidents(imd_rows, seen_imd, len(incidents) + 1, max_imd_incidents)
        incidents += inc2; alerts += al2; source_records += rec2

    # dataAsOf: when the underlying data was observed/fetched (not when this file was written). The dashboard uses it
    # to say how old the picture is; otherwise it is the newest incident time.
    as_of = data_as_of or (max(i["updatedAt"] for i in incidents) if incidents else None)
    return dict(schemaVersion=SCHEMA_VERSION, generatedAt=iso(datetime.now(timezone.utc).replace(tzinfo=None)),
                dataAsOf=as_of, incidents=incidents, sourceRecords=source_records, alerts=alerts)


def main(a):
    if not os.path.exists(a.db):
        raise SystemExit(f"{a.db} not found - for live IMD data run  python update_live.py  (it ingests and exports); "
                         "for your own files run  python ingest.py --imd FILE --public FILE --reset  first")
    ds = build(sqlite3.connect(a.db), a.max_incidents, a.gap_hours, a.window_hours, not a.no_model, a.imd_only, a.max_imd_incidents,
               a.data_as_of)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f: json.dump(ds, f, ensure_ascii=False, indent=1)
    sev = Counter(i.get("severity", "none") for i in ds["incidents"])
    print(f"wrote {a.out}\n  incidents {len(ds['incidents'])} (severity {dict(sev)}), alerts {len(ds['alerts'])}, source records {len(ds['sourceRecords'])}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="weather_platform.db")
    ap.add_argument("--out", default=os.path.join("..", "dashboard_prototype_2", "public", "data", "indra-dataset.json"))
    ap.add_argument("--max-incidents", type=int, default=60)
    ap.add_argument("--gap-hours", type=float, default=6, help="max silence between posts of one incident")
    ap.add_argument("--window-hours", type=float, default=6, help="IMD record may fall this far outside the post window")
    ap.add_argument("--no-model", action="store_true", help="rule tags only")
    ap.add_argument("--imd-only", action="store_true", help="also show IMD warnings that no public post matched (live mode)")
    ap.add_argument("--max-imd-incidents", type=int, default=150)
    ap.add_argument("--data-as-of", help="ISO time the source data was fetched (live mode); default: newest incident")
    main(ap.parse_args())
