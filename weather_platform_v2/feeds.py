"""
Free public feeds for INDRA, beside the IMD API. None of them needs an API key.

  * NDMA SACHET  - India's national alert system (Common Alerting Protocol). State disaster authorities (SDMAs), IMD
                   regional centres, CWC and INCOIS publish their public alerts there: fog, thunderstorm, avalanche,
                   flood, cyclone ... -> official 'warning' rows, same format as imd_live.py writes.
  * USGS         - earthquakes in and around India (magnitude 3+)              -> official 'observation' rows.
  * News         - disaster headlines from Google News searches and six newspapers' own feeds -> public report rows, which the
                   pipeline filters for spam / relevance like any other public post and links to official alerts.

  python feeds.py            # fetch all three, then convert the newest snapshots and print a summary
  python feeds.py --offline  # convert the newest saved snapshots only

Raw responses are kept under data/raw/<source>/ like the IMD snapshots. SACHET alert files never change, so each one
is downloaded once and reused.

Social media: Instagram and X forbid scraping and their APIs need paid or approved access, so they are not used.
"""
import argparse, csv, hashlib, html, json, math, os, re, time, urllib.error, urllib.parse, urllib.request
from xml.etree.ElementTree import ParseError

import defusedxml.ElementTree as ET          # these files come from outside: refuse entity tricks
from defusedxml import DefusedXmlException
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import processing as P
from imd_live import COLUMNS as OFFICIAL_COLUMNS

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "data", "raw")
SACHET_DIR, NEWS_DIR, USGS_DIR = (os.path.join(RAW, s) for s in ("sachet", "news", "usgs"))
OFFICIAL_OUT = os.path.join(HERE, "data", "live", "feed_official_records.csv")
NEWS_OUT = os.path.join(HERE, "data", "live", "news_posts.csv")
PUBLIC_COLUMNS = ["record_id", "source", "source_handle", "text", "posted_at"]

USER_AGENT = "INDRA-disaster-prototype/1.0 (+https://github.com/Benjamin-G-Leo/INDRA_SIH)"
SACHET_FEED = "https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml"
SACHET_ALERT = "https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier={}"
USGS_FEED = ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&minlatitude=6&maxlatitude=37.6"
             "&minlongitude=68&maxlongitude=97.5&minmagnitude=3&starttime={start}")
NEWS_QUERIES = [
    "flood OR landslide OR cloudburst OR cyclone OR avalanche OR earthquake OR tsunami",
    "heatwave OR \"cold wave\" OR \"dense fog\" OR lightning OR hailstorm OR \"heavy rain\" OR snowfall OR \"dust storm\"",
]
NEWS_FEED = "https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"
# Newspapers' own India-news feeds. They also work where Google News refuses requests (e.g. GitHub's shared servers);
# they carry all kinds of news, so only headlines that name a hazard are kept.
PUBLISHER_FEEDS = {
    "The Hindu": "https://www.thehindu.com/news/national/feeder/default.rss",
    "The Indian Express": "https://indianexpress.com/section/india/feed/",
    "Hindustan Times": "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml",
    "The Times of India": "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms",
    "NDTV": "https://feeds.feedburner.com/ndtvnews-india-news",
    "News18": "https://www.news18.com/commonfeeds/v1/eng/rss/india.xml",
}
CAP = {"c": "urn:oasis:names:tc:emergency:cap:1.2"}
MAX_NEW_ALERTS = 200          # per run; the feed lists the latest ~100
POLITE_DELAY = 0.3            # seconds between requests to the same site

# CAP event names seen on SACHET -> INDRA hazards (anything else goes through normalize_hazard, then is skipped).
CAP_EVENTS = {
    "thunderstorm with lightning": "Thunderstorm & Lightning", "lightning, thunderstorm": "Thunderstorm & Lightning",
    "thunderstorm and lightning": "Thunderstorm & Lightning", "light thunderstorms": "Thunderstorm & Lightning",
    "thunderstorms": "Thunderstorm", "thunderstorm with hail": "Hailstorm", "thunderstorms with hail": "Hailstorm",
    "dense fog": "Fog", "very dense fog": "Fog", "cold day conditions": "Cold Day", "heavy snow": "Heavy Snowfall",
    "heavy rain": "Heavy Rainfall", "very heavy rain": "Very Heavy Rainfall", "extremely heavy rain": "Extremely Heavy Rainfall",
    "cloudburst": "Extremely Heavy Rainfall", "flash flood": "Flood", "riverine flood": "Flood", "urban flood": "Flood",
    "cyclonic storm": "Cyclone", "landslide": "Landslide", "avalanche": "Avalanche", "earthquake": "Earthquake",
    "tsunami": "Tsunami", "heat wave": "Heatwave", "cold wave": "Cold Wave", "dust storm": "Dust Storm",
}
# Plain rain / snow alerts count as a hazard only when the issuer rated them Severe or Extreme.
CAP_IF_SEVERE = {"rain": "Heavy Rainfall", "moderate rain": "Heavy Rainfall", "snow": "Heavy Snowfall"}
# CAP severity -> the colour scale the rest of INDRA uses (Minor = Green, which the dashboard does not show on its own)
CAP_COLOURS = {"extreme": "Red", "severe": "Orange", "moderate": "Yellow", "minor": "Green"}
COLOUR_RANK = {"Red": 3, "Orange": 2, "Yellow": 1, "Green": 0}

BAD_XML = (ParseError, DefusedXmlException)   # malformed, or refused as unsafe
utcnow = lambda: datetime.now(timezone.utc).replace(tzinfo=None)
stamp = lambda: utcnow().strftime("%Y%m%dT%H%M%SZ")
iso = lambda d: d.strftime("%Y-%m-%dT%H:%M:00+00:00")


# ============================================================ fetching
def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def save(folder, ext, data):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{stamp()}.{ext}")
    with open(path, "wb") as f:
        f.write(data)
    return path


def newest(folder, ext):
    """(path, UTC time) of the newest snapshot in folder, from its file name; (None, None) if there is none."""
    names = sorted(n for n in os.listdir(folder) if n.endswith("." + ext)) if os.path.isdir(folder) else []
    for n in reversed(names):
        try:
            return os.path.join(folder, n), datetime.strptime(n[: -len(ext) - 1], "%Y%m%dT%H%M%SZ")
        except ValueError:
            continue
    return None, None


def alert_ids(feed_html):
    """SACHET serves its 'RSS' as an HTML page; every alert links to its CAP file by identifier."""
    return list(dict.fromkeys(re.findall(r"FetchXMLFile\?identifier=(\d+)", feed_html)))


def fetch_sachet(folder=SACHET_DIR, get=http_get, delay=POLITE_DELAY):
    page = get(SACHET_FEED)
    ids = alert_ids(page.decode("utf-8", "replace"))
    if not ids:
        raise ValueError("SACHET feed had no alerts in it (page layout changed?)")
    path = save(os.path.join(folder, "feed"), "html", page)
    cap_dir = os.path.join(folder, "cap")
    os.makedirs(cap_dir, exist_ok=True)
    new = failed = 0
    for i in ids:
        target = os.path.join(cap_dir, f"{i}.xml")
        if os.path.exists(target) or new >= MAX_NEW_ALERTS:
            continue
        try:
            data = get(SACHET_ALERT.format(i))
            ET.fromstring(data)                                  # keep only well-formed alert files
            with open(target, "wb") as f:
                f.write(data)
            new += 1
        except (urllib.error.URLError, OSError, *BAD_XML):
            failed += 1
        time.sleep(delay)
    return f"{os.path.relpath(path, HERE)} ({len(ids)} alerts, {new} new{f', {failed} failed' if failed else ''})"


def fetch_news(folder=NEWS_DIR, get=http_get, delay=POLITE_DELAY):
    """Google News searches plus the newspapers' own feeds, in one snapshot: a JSON list of
    {"name", "kind": "search" | "publisher", "xml"}. A feed that fails is skipped; at least one must work."""
    sources = [(f"Google News {i + 1}", "search", NEWS_FEED.format(q=urllib.parse.quote_plus(f"({q}) india when:1d")))
               for i, q in enumerate(NEWS_QUERIES)]
    sources += [(name, "publisher", url) for name, url in PUBLISHER_FEEDS.items()]
    docs, failed = [], []
    for name, kind, url in sources:
        try:
            docs.append({"name": name, "kind": kind, "xml": get(url).decode("utf-8", "replace")})
        except (urllib.error.URLError, OSError) as e:
            failed.append(f"{name} ({getattr(e, 'code', type(e).__name__)})")
        time.sleep(delay)
    if not docs:
        raise OSError("no news feed answered: " + ", ".join(failed))
    path = save(folder, "json", json.dumps(docs, ensure_ascii=False).encode("utf-8"))
    note = f"; failed: {', '.join(failed)}" if failed else ""
    return f"{os.path.relpath(path, HERE)} ({len(docs)} of {len(sources)} feeds{note})"


def fetch_usgs(folder=USGS_DIR, get=http_get):
    data = get(USGS_FEED.format(start=(utcnow() - timedelta(days=2)).strftime("%Y-%m-%d")))
    n = len(json.loads(data).get("features", []))
    return f"{os.path.relpath(save(folder, 'json', data), HERE)} ({n} earthquakes)"


def fetch_all():
    """{source: summary or 'ERROR ...'} - one failing feed never stops the others."""
    out = {}
    for name, fn in (("sachet", fetch_sachet), ("news", fetch_news), ("usgs", fetch_usgs)):
        try:
            out[name] = fn()
        except Exception as e:                                   # network, HTTP error, changed format ...
            out[name] = f"ERROR {type(e).__name__}: {e}"[:200]
    return out


def snapshot_times():
    return {"sachet": newest(os.path.join(SACHET_DIR, "feed"), "html")[1], "news": newest(NEWS_DIR, "json")[1],
            "usgs": newest(USGS_DIR, "json")[1]}


# ============================================================ converting
def cap_time(s):
    """CAP time '2026-12-29T17:43:11+05:30' -> naive UTC."""
    try:
        d = datetime.fromisoformat((s or "").strip())
    except ValueError:
        return None
    return (d - d.utcoffset()).replace(tzinfo=None) if d.utcoffset() is not None else d


def ist(d):
    return (d + timedelta(hours=5, minutes=30)).strftime("%d %b %H:%M IST")


def issuer_name(sender):
    """'Uttar-Pradesh-SDMA' -> 'Uttar Pradesh SDMA', 'IMD-Chennai' -> 'IMD Chennai'."""
    return re.sub(r"[-_]+", " ", (sender or "").strip()).strip() or "SACHET"


def hazard_of(event, colour):
    key = re.sub(r"\s+", " ", (event or "").strip().lower())
    if key in CAP_EVENTS:
        return CAP_EVENTS[key]
    if key in CAP_IF_SEVERE:
        return CAP_IF_SEVERE[key] if colour in ("Red", "Orange") else None
    return P.normalize_hazard(key)


def districts_named(text):
    """Every gazetteer district named in the text -> {(state, district)}."""
    out = set()
    for m in P._GAZ.finditer(text):
        hit = P.DIST_LOOKUP.get(P._k(m.group(1)))
        if hit:
            out.add(hit)
    return out


def place_of(sender, area, headline):
    """State from the issuing authority's name (e.g. 'Rajasthan-SDMA'), else from the area text. A district only when
    the alert names exactly one district of that state (alerts listing many districts stay state-wide)."""
    name = issuer_name(sender)
    state = P.norm_state(re.sub(r"\s*SDMA$", "", name, flags=re.I)) if name.upper().endswith("SDMA") else None
    text = f"{area} {headline}"
    if state is None:                                    # e.g. 'IMD-Chandigarh' issuing for Haryana and Punjab
        states = [P.STATE_LOOKUP[P._k(m.group(1))] for m in P._GAZ.finditer(text) if P._k(m.group(1)) in P.STATE_LOOKUP]
        state = states[0] if states else P.find_place(text)[0]
    named = {d for st, d in districts_named(area) if st == state}
    listed = re.search(r",|\band\b|&|\bdistricts\b", area, re.I)
    return state, (next(iter(named)) if len(named) == 1 and not listed else None)


def parse_alert(xml_bytes, now):
    """One CAP file -> dict, or (None, reason). Uses the English block when there is one."""
    root = ET.fromstring(xml_bytes)
    g = lambda e, t: (e.findtext(f"c:{t}", "", CAP) or "").strip()
    if g(root, "status").lower() != "actual" or g(root, "msgType").lower() == "cancel":
        return None, "not_an_actual_alert"
    infos = root.findall("c:info", CAP)
    if not infos:
        return None, "no_info"
    info = next((i for i in infos if g(i, "language").lower().startswith("en")), infos[0])
    effective = cap_time(g(info, "effective")) or cap_time(g(info, "onset")) or cap_time(g(root, "sent"))
    expires = cap_time(g(info, "expires"))
    if effective is None:
        return None, "no_time"
    if expires is not None and expires < now:
        return None, "expired"
    colour = CAP_COLOURS.get(g(info, "severity").lower(), "Green")
    hazard = hazard_of(g(info, "event"), colour)
    if not hazard:
        return None, f"event_not_used:{g(info, 'event')[:30]}"
    area = " ".join(a.findtext("c:areaDesc", "", CAP) for a in info.findall("c:area", CAP)).strip()
    state, district = place_of(g(root, "sender"), area, g(info, "headline"))
    if not state:
        return None, "unknown_state"
    return dict(identifier=g(root, "identifier"), sender=issuer_name(g(root, "sender")), sent=cap_time(g(root, "sent")) or effective,
                effective=effective, expires=expires, colour=colour, hazard=hazard, event=g(info, "event"),
                headline=g(info, "headline"), area=area, state=state, district=district), None


def convert_sachet(now=None, folder=SACHET_DIR, max_age_hours=6.0):
    """Active SACHET alerts in the newest feed snapshot -> official warning rows (one per state, district and hazard:
    the most severe alert, then the latest). valid_at is the moment the data was fetched, clamped to the alert's
    validity, so the alert counts as 'in force' for linking with news posted while it is active."""
    now = now or utcnow()
    feed, when = newest(os.path.join(folder, "feed"), "html")
    skipped = {}
    if feed is None:
        return [], {"sachet_no_snapshot": 1}
    if now - when > timedelta(hours=max_age_hours):
        return [], {"sachet_snapshot_too_old": 1}
    with open(feed, encoding="utf-8", errors="replace") as f:
        ids = alert_ids(f.read())
    best = {}
    for i in ids:
        path = os.path.join(folder, "cap", f"{i}.xml")
        if not os.path.exists(path):
            skipped["sachet_alert_not_downloaded"] = skipped.get("sachet_alert_not_downloaded", 0) + 1
            continue
        try:
            with open(path, "rb") as f:
                a, why = parse_alert(f.read(), when)
        except BAD_XML:
            a, why = None, "bad_xml"
        if a is None:
            skipped[f"sachet_{why}"] = skipped.get(f"sachet_{why}", 0) + 1
            continue
        key = (a["state"], a["district"], a["hazard"])
        a["count"] = best.get(key, {}).get("count", 0) + 1
        if key not in best or (COLOUR_RANK[a["colour"]], a["sent"]) > (COLOUR_RANK[best[key]["colour"]], best[key]["sent"]):
            best[key] = a
        else:
            best[key]["count"] = a["count"]
    rows = []
    for a in best.values():
        valid = min(max(when, a["effective"]), a["expires"] or when)
        until = f" until {ist(a['expires'])}" if a["expires"] else ""
        more = f" ({a['count']} alerts for this area and hazard)" if a["count"] > 1 else ""
        rows.append(dict(
            record_id=f"LIVE-SACHET-{a['identifier']}"[:40], event_id="", source="SACHET", record_type="warning",
            bulletin_no=f"sachet/{a['identifier']}"[:40], issued_at=iso(a["sent"]), valid_at=iso(valid),
            state=a["state"], district=a["district"] or "", latitude="", longitude="", hazard_type=a["hazard"],
            severity=a["colour"],
            description=(f"{a['sender']} alert via NDMA SACHET: {a['event']} - {(a['headline'] or a['area']).rstrip(' .')}. "
                         f"CAP severity shown as {a['colour']}. In force from {ist(a['effective'])}{until}{more}.")[:500],
            issuing_centre=a["sender"][:30]))
    return rows, skipped


def nearest_place(lat, lon):
    """Nearest gazetteer district to a point, if within about 150 km -> (state, district) else (None, None)."""
    best, where = 1e9, (None, None)
    for st, ds in P.GEO.items():
        for d, (la, lo) in ds.items():
            dist = math.hypot(la - lat, (lo - lon) * math.cos(math.radians(lat)))
            if dist < best:
                best, where = dist, (st, d)
    return where if best <= 1.35 else (None, None)


def quake_colour(mag):
    return "Red" if mag >= 6 else "Orange" if mag >= 5 else "Yellow" if mag >= 4 else "Green"


def convert_usgs(now=None, folder=USGS_DIR, max_age_hours=6.0, window_hours=24):
    """Earthquakes of the last window_hours whose epicentre is in India (USGS place name ends 'India' and the
    point is near a gazetteer district). Magnitude < 4 is kept as Green: it can confirm news, not raise an alert."""
    now = now or utcnow()
    path, when = newest(folder, "json")
    if path is None:
        return [], {"usgs_no_snapshot": 1}
    if now - when > timedelta(hours=max_age_hours):
        return [], {"usgs_snapshot_too_old": 1}
    with open(path, encoding="utf-8") as f:
        feats = json.load(f).get("features", [])
    rows, skipped = [], {}
    for ft in feats:
        p, geo = ft.get("properties") or {}, (ft.get("geometry") or {}).get("coordinates") or []
        if len(geo) < 2 or p.get("mag") is None or p.get("time") is None:
            continue
        t = datetime.fromtimestamp(p["time"] / 1000, timezone.utc).replace(tzinfo=None)
        lon, lat, mag = float(geo[0]), float(geo[1]), float(p["mag"])
        state, district = nearest_place(lat, lon)
        if not str(p.get("place", "")).strip().endswith("India") or state is None:
            skipped["usgs_outside_india"] = skipped.get("usgs_outside_india", 0) + 1
            continue
        if when - t > timedelta(hours=window_hours):
            skipped["usgs_older_than_window"] = skipped.get("usgs_older_than_window", 0) + 1
            continue
        rows.append(dict(
            record_id=f"LIVE-USGS-{ft.get('id', '')}"[:40], event_id="", source="USGS", record_type="observation",
            bulletin_no=f"usgs/{ft.get('id', '')}"[:40], issued_at=iso(t), valid_at=iso(t), state=state, district=district or "",
            latitude=round(lat, 4), longitude=round(lon, 4), hazard_type="Earthquake", severity=quake_colour(mag),
            description=(f"Magnitude {mag:.1f} earthquake recorded by USGS, {p.get('place')}, at {ist(t)}. "
                         f"Level is INDRA's estimate from magnitude, not an official warning.")[:500],
            issuing_centre="USGS"))
    return rows, skipped


def news_items(rss_text):
    root = ET.fromstring(rss_text)
    for it in root.findall("./channel/item"):
        yield (it.findtext("title") or "", it.findtext("link") or "", it.findtext("pubDate") or "", it.findtext("source") or "")


def convert_news(now=None, folder=NEWS_DIR, max_age_hours=6.0, window_hours=24):
    """Headlines of the last window_hours -> public report rows. The publisher's name is cut from the title and kept
    as the handle; the place and hazard are found later by the pipeline, from the headline text."""
    now = now or utcnow()
    path, when = newest(folder, "json")
    if path is None:
        return [], {"news_no_snapshot": 1}
    if now - when > timedelta(hours=max_age_hours):
        return [], {"news_snapshot_too_old": 1}
    with open(path, encoding="utf-8") as f:
        docs = json.load(f)
    rows, seen, skipped = [], set(), {}
    for doc in docs:
        if isinstance(doc, str):                                   # snapshots saved before publisher feeds existed
            doc = {"name": "Google News", "kind": "search", "xml": doc}
        try:
            items = list(news_items(doc["xml"]))
        except BAD_XML:
            skipped["news_bad_xml"] = skipped.get("news_bad_xml", 0) + 1
            continue
        for title, link, pub, source in items:
            title = html.unescape(html.unescape(title)).strip()   # some feeds escape twice ("J&amp;amp;K")
            source = source or (doc["name"] if doc["kind"] == "publisher" else "")
            if source and title.endswith(" - " + source):
                title = title[: -len(source) - 3].strip()
            if doc["kind"] == "publisher" and not P.classify_hazard(P.clean_text(title)["text_clean"])[0]:
                skipped["news_not_about_a_hazard"] = skipped.get("news_not_about_a_hazard", 0) + 1
                continue
            try:
                posted = parsedate_to_datetime(pub).astimezone(timezone.utc).replace(tzinfo=None)
            except (TypeError, ValueError):
                skipped["news_bad_date"] = skipped.get("news_bad_date", 0) + 1
                continue
            if when - posted > timedelta(hours=window_hours) or not title:
                skipped["news_older_than_window"] = skipped.get("news_older_than_window", 0) + 1
                continue
            key = re.sub(r"\W+", " ", title.lower()).strip()
            if key in seen:                                       # same headline from two feeds
                continue
            seen.add(key)
            rows.append(dict(record_id="NEWS-" + hashlib.sha1((link or title).encode()).hexdigest()[:14], source="news",
                             source_handle=(source or "news")[:60], text=title, posted_at=iso(posted)))
    return rows, skipped


def convert_all(now=None, max_age_hours=6.0):
    """-> (official rows, news rows, skipped counts)."""
    s_rows, s1 = convert_sachet(now, max_age_hours=max_age_hours)
    u_rows, s2 = convert_usgs(now, max_age_hours=max_age_hours)
    n_rows, s3 = convert_news(now, max_age_hours=max_age_hours)
    return s_rows + u_rows, n_rows, {**s1, **s2, **s3}


def write(rows, path, columns):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Fetch and convert NDMA SACHET alerts, USGS earthquakes and news headlines")
    ap.add_argument("--offline", action="store_true", help="convert the newest saved snapshots without fetching")
    a = ap.parse_args(argv)
    if not a.offline:
        for name, res in fetch_all().items():
            print(f"  {name:7} {res}")
    official, news, skipped = convert_all()
    write(official, OFFICIAL_OUT, OFFICIAL_COLUMNS)
    write(news, NEWS_OUT, PUBLIC_COLUMNS)
    print(f"official rows {len(official)} -> {os.path.relpath(OFFICIAL_OUT, HERE)}; news rows {len(news)} -> {os.path.relpath(NEWS_OUT, HERE)}")
    if skipped:
        print("  skipped:", dict(sorted(skipped.items())))


if __name__ == "__main__":
    main()
