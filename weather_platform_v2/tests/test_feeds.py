"""NDMA SACHET, USGS and news feeds, tested offline on files shaped like the real responses (29 Dec 2026)."""
import json, os, sqlite3, subprocess, sys, tempfile, unittest
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import export_dashboard as X
import feeds

NOW = datetime(2026, 12, 29, 12, 40)          # UTC
STAMP = "20261229T123000Z"                   # snapshot time used for every fixture


def cap(ident, sender, event, severity, area, headline="", effective="2026-12-29T15:00:00+05:30",
        expires="2026-12-30T15:00:00+05:30", status="Actual", extra_info=""):
    return f"""<cap:alert xmlns:cap="urn:oasis:names:tc:emergency:cap:1.2">
<cap:identifier>IN-{ident}</cap:identifier><cap:sender>{sender}</cap:sender><cap:sent>{effective}</cap:sent>
<cap:status>{status}</cap:status><cap:msgType>Alert</cap:msgType><cap:scope>Public</cap:scope>
{extra_info}
<cap:info><cap:language>en-IN</cap:language><cap:category>Met</cap:category><cap:event>{event}</cap:event>
<cap:urgency>Expected</cap:urgency><cap:severity>{severity}</cap:severity><cap:certainty>Likely</cap:certainty>
<cap:effective>{effective}</cap:effective><cap:expires>{expires}</cap:expires><cap:headline>{headline}</cap:headline>
<cap:area><cap:areaDesc>{area}</cap:areaDesc></cap:area></cap:info></cap:alert>""".encode()


HINDI_FIRST = """<cap:info><cap:language>HI</cap:language><cap:event>घना कोहरा</cap:event><cap:severity>Minor</cap:severity>
<cap:effective>2026-12-29T15:00:00+05:30</cap:effective><cap:headline>कोहरा</cap:headline></cap:info>"""

ALERTS = {
    "1001": cap(1001, "Ladakh-SDMA", "Avalanche", "Severe", "Kargil district of Ladakh", "Avalanche likely over Kargil."),
    "1002": cap(1002, "Uttar-Pradesh-SDMA", "Dense Fog", "Severe", "21 districts of Uttar Pradesh",
                "Dense fog over Lucknow, Kanpur, Varanasi", extra_info=HINDI_FIRST),
    "1003": cap(1003, "Uttar-Pradesh-SDMA", "Very Dense Fog", "Extreme", "17 districts of Uttar Pradesh", "Very dense fog."),
    "1004": cap(1004, "Rajasthan-SDMA", "Dense Fog", "Moderate", "Jaipur", "Old alert",
                effective="2026-12-27T15:00:00+05:30", expires="2026-12-28T09:00:00+05:30"),            # expired
    "1005": cap(1005, "Jammu-and-Kashmir-SDMA", "Moderate Rain", "Moderate", "12 districts of Jammu and Kashmir"),
    "1006": cap(1006, "Jammu-and-Kashmir-SDMA", "Snow", "Extreme", "8 districts of Jammu and Kashmir"),
    "1007": cap(1007, "IMD-Chandigarh", "Dense Fog", "Severe", "Haryana and Punjab", "Dense fog over Haryana and Punjab"),
    "1008": cap(1008, "Kerala-SDMA", "Tide Report", "Minor", "Kochi"),                                  # not a hazard
    "1009": cap(1009, "Bihar-SDMA", "Lightning", "Severe", "Patna", status="Exercise"),                 # drill
}
FEED = "<html><body>" + "".join(
    f'<dd><a href="https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier={i}">x</a></dd>' for i in ALERTS) + \
    '<dd><a href="https://sachet.ndma.gov.in/cap_public_website/FetchXMLFile?identifier=1010">not downloaded</a></dd></body></html>'

NEWS_RSS = """<?xml version="1.0"?><rss><channel>
<item><title>J&amp;K avalanche death toll rises to 17 - The Economic Times</title><link>https://n/1</link>
 <pubDate>Tue, 29 Dec 2026 10:18:11 GMT</pubDate><source url="https://e">The Economic Times</source></item>
<item><title>Avalanche hits Army post in J&amp;K's Kupwara, 4 soldiers killed - NDTV</title><link>https://n/2</link>
 <pubDate>Tue, 29 Dec 2026 09:37:32 GMT</pubDate><source url="https://n">NDTV</source></item>
<item><title>Monsoon review from last August - Old Paper</title><link>https://n/3</link>
 <pubDate>Fri, 25 Dec 2026 09:00:00 GMT</pubDate><source url="https://o">Old Paper</source></item>
</channel></rss>"""
NEWS_RSS_2 = """<?xml version="1.0"?><rss><channel>
<item><title>J&amp;K avalanche death toll rises to 17 - The Economic Times</title><link>https://n/1b</link>
 <pubDate>Tue, 29 Dec 2026 10:20:00 GMT</pubDate><source url="https://e">The Economic Times</source></item>
</channel></rss>"""

USGS = {"features": [
    {"id": "us1", "properties": {"mag": 5.3, "place": "40 km N of Bageshwar, India", "time": 1798536000000},
     "geometry": {"coordinates": [79.77, 30.20, 10]}},                                   # 29 Dec 09:20 UTC
    {"id": "us2", "properties": {"mag": 4.6, "place": "29 km SE of Jurm, Afghanistan", "time": 1798536000000},
     "geometry": {"coordinates": [70.9, 36.6, 100]}},
    {"id": "us3", "properties": {"mag": 4.1, "place": "10 km E of Shillong, India", "time": 1798300000000},
     "geometry": {"coordinates": [91.98, 25.57, 10]}}]}                                   # 26 Dec: older than a day


def write(path, data, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f:
        f.write(data)


def sachet_dir(tmp, alerts=ALERTS, feed=FEED):
    d = os.path.join(tmp, "sachet")
    write(os.path.join(d, "feed", f"{STAMP}.html"), feed)
    for i, x in alerts.items():
        write(os.path.join(d, "cap", f"{i}.xml"), x, "wb")
    return d


class Sachet(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        rows, self.skipped = feeds.convert_sachet(NOW, sachet_dir(self.tmp.name))
        self.rows = {(r["state"], r["district"], r["hazard_type"]): r for r in rows}

    def tearDown(self):
        self.tmp.cleanup()

    def test_active_alerts_become_official_warnings(self):
        r = self.rows[("Ladakh", "Kargil", "Avalanche")]
        self.assertEqual((r["record_type"], r["severity"], r["issuing_centre"]), ("warning", "Orange", "Ladakh SDMA"))
        self.assertTrue(r["record_id"].startswith("LIVE-SACHET-"))
        self.assertIn("via NDMA SACHET", r["description"])

    def test_one_row_per_area_and_hazard_keeping_the_most_severe(self):
        fog = self.rows[("Uttar Pradesh", "", "Fog")]               # 21 + 17 districts: state-wide, not 'Lucknow'
        self.assertEqual(fog["severity"], "Red")
        self.assertIn("2 alerts", fog["description"])

    def test_skips_expired_drills_unknown_and_ordinary_rain(self):
        self.assertEqual(self.skipped.get("sachet_expired"), 1)
        self.assertEqual(self.skipped.get("sachet_not_an_actual_alert"), 1)
        self.assertEqual(self.skipped.get("sachet_event_not_used:Tide Report"), 1)
        self.assertEqual(self.skipped.get("sachet_event_not_used:Moderate Rain"), 1)   # only Moderate severity
        self.assertEqual(self.skipped.get("sachet_alert_not_downloaded"), 1)
        self.assertEqual(self.rows[("Jammu and Kashmir", "", "Heavy Snowfall")]["severity"], "Red")   # Extreme snow kept

    def test_imd_centre_alert_is_placed_by_the_state_it_names(self):
        self.assertIn(("Haryana", "", "Fog"), self.rows)

    def test_valid_time_is_when_fetched_while_in_force(self):
        self.assertEqual(self.rows[("Ladakh", "Kargil", "Avalanche")]["valid_at"], "2026-12-29T12:30:00+00:00")

    def test_old_snapshot_is_not_used(self):
        rows, skipped = feeds.convert_sachet(datetime(2026, 12, 29, 20, 0), sachet_dir(self.tmp.name))
        self.assertEqual((rows, skipped), ([], {"sachet_snapshot_too_old": 1}))

    def test_unsafe_or_broken_xml_is_skipped(self):
        bomb = b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;">]><x>&b;</x>'
        with tempfile.TemporaryDirectory() as tmp:
            d = sachet_dir(tmp, {"1": bomb, "2": b"<not xml"}, '<a href="FetchXMLFile?identifier=1">'
                                                               '<a href="FetchXMLFile?identifier=2">')
            rows, skipped = feeds.convert_sachet(NOW, d)
        self.assertEqual((rows, skipped), ([], {"sachet_bad_xml": 2}))


class Fetch(unittest.TestCase):
    def test_alert_files_are_downloaded_once_and_bad_ones_dropped(self):
        calls = []
        def get(url):
            calls.append(url)
            if url == feeds.SACHET_FEED:
                return FEED.encode()
            ident = url.rsplit("=", 1)[1]
            return b"<broken" if ident == "1010" else ALERTS[ident]
        with tempfile.TemporaryDirectory() as tmp:
            first = feeds.fetch_sachet(tmp, get, delay=0)
            n = len(calls)
            feeds.fetch_sachet(tmp, get, delay=0)
            self.assertIn("10 alerts, 9 new, 1 failed", first)
            self.assertEqual(len(calls) - n, 2)                 # second run: the feed + the one that failed before
            self.assertEqual(len(os.listdir(os.path.join(tmp, "cap"))), 9)

    def test_one_failing_feed_does_not_stop_the_others(self):
        old = feeds.fetch_sachet, feeds.fetch_news, feeds.fetch_usgs
        try:
            feeds.fetch_sachet = lambda: (_ for _ in ()).throw(OSError("down"))
            feeds.fetch_news = lambda: "ok news"
            feeds.fetch_usgs = lambda: "ok usgs"
            out = feeds.fetch_all()
        finally:
            feeds.fetch_sachet, feeds.fetch_news, feeds.fetch_usgs = old
        self.assertTrue(out["sachet"].startswith("ERROR OSError"))
        self.assertEqual((out["news"], out["usgs"]), ("ok news", "ok usgs"))


class NewsAndQuakes(unittest.TestCase):
    def test_headlines_from_the_last_day_without_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(os.path.join(tmp, f"{STAMP}.json"), json.dumps([NEWS_RSS, NEWS_RSS_2]))
            rows, skipped = feeds.convert_news(NOW, tmp)
        self.assertEqual([r["text"] for r in rows], ["J&K avalanche death toll rises to 17",
                                                    "Avalanche hits Army post in J&K's Kupwara, 4 soldiers killed"])
        self.assertEqual((rows[0]["source"], rows[0]["source_handle"]), ("news", "The Economic Times"))
        self.assertEqual(skipped, {"news_older_than_window": 1})

    def test_newspaper_feeds_keep_only_hazard_headlines(self):
        paper = """<?xml version="1.0"?><rss><channel>
<item><title>J&amp;amp;K avalanche toll rises to 23</title><link>https://p/1</link><pubDate>Tue, 29 Dec 2026 11:00:00 GMT</pubDate></item>
<item><title>Parliament session to begin next week</title><link>https://p/2</link><pubDate>Tue, 29 Dec 2026 11:00:00 GMT</pubDate></item>
</channel></rss>"""
        with tempfile.TemporaryDirectory() as tmp:
            write(os.path.join(tmp, f"{STAMP}.json"), json.dumps([{"name": "Hindustan Times", "kind": "publisher", "xml": paper},
                                                                  {"name": "Google News 1", "kind": "search", "xml": NEWS_RSS}]))
            rows, skipped = feeds.convert_news(NOW, tmp)
        by_text = {r["text"]: r for r in rows}
        self.assertEqual(by_text["J&K avalanche toll rises to 23"]["source_handle"], "Hindustan Times")   # double escaping undone
        self.assertNotIn("Parliament session to begin next week", by_text)
        self.assertEqual(skipped.get("news_not_about_a_hazard"), 1)
        self.assertIn("J&K avalanche death toll rises to 17", by_text)                                  # search results unfiltered

    def test_news_fetch_survives_google_refusing(self):
        import urllib.error
        def get(url):
            if "news.google.com" in url:
                raise urllib.error.HTTPError(url, 429, "Too Many Requests", None, None)
            return NEWS_RSS_2.encode()
        with tempfile.TemporaryDirectory() as tmp:
            summary = feeds.fetch_news(tmp, get, delay=0)
            with open(feeds.newest(tmp, "json")[0], encoding="utf-8") as f:
                docs = json.load(f)
        self.assertIn(f"{len(feeds.PUBLISHER_FEEDS)} of {len(feeds.PUBLISHER_FEEDS) + 2} feeds", summary)
        self.assertIn("Google News 1 (429)", summary)
        self.assertTrue(all(d["kind"] == "publisher" for d in docs))

    def test_earthquakes_in_india_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(os.path.join(tmp, f"{STAMP}.json"), json.dumps(USGS))
            rows, skipped = feeds.convert_usgs(NOW, tmp)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual((r["state"], r["hazard_type"], r["severity"], r["record_type"]), ("Uttarakhand", "Earthquake", "Orange", "observation"))
        self.assertEqual(skipped, {"usgs_outside_india": 1, "usgs_older_than_window": 1})


class UpdateOptions(unittest.TestCase):
    def test_skipping_every_source_is_refused(self):
        import update_live
        with self.assertRaises(SystemExit) as e:
            update_live.main(["--no-imd", "--no-feeds", "--offline", "--no-upload"])
        self.assertIn("no source", str(e.exception))


class EndToEnd(unittest.TestCase):
    def test_news_is_verified_against_a_sachet_alert(self):
        with tempfile.TemporaryDirectory() as tmp:
            official, _ = feeds.convert_sachet(NOW, sachet_dir(tmp, {
                "2001": cap(2001, "Jammu-and-Kashmir-SDMA", "Avalanche", "Severe", "5 districts of Jammu and Kashmir")},
                '<a href="FetchXMLFile?identifier=2001">'))
            write(os.path.join(tmp, "news", f"{STAMP}.json"), json.dumps([NEWS_RSS]))
            news, _ = feeds.convert_news(NOW, os.path.join(tmp, "news"))
            feeds.write(official, os.path.join(tmp, "off.csv"), feeds.OFFICIAL_COLUMNS)
            feeds.write(news, os.path.join(tmp, "news.csv"), feeds.PUBLIC_COLUMNS)
            db = os.path.join(tmp, "live.db")
            r = subprocess.run([sys.executable, os.path.join(ROOT, "ingest.py"), "--reset", "--imd", os.path.join(tmp, "off.csv"),
                                "--public", os.path.join(tmp, "news.csv"), "--db", f"sqlite:///{db}"], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr)
            c = sqlite3.connect(db)
            ds = X.build(c, use_model=False, imd_only=True)
            c.close()
        self.assertEqual(len(ds["incidents"]), 1)
        inc = ds["incidents"][0]
        self.assertEqual((inc["eventType"], inc["state"], inc["status"], inc["dataSource"], inc["sourceCount"]),
                         ("Avalanche", "Jammu and Kashmir", "Verified", "pipeline+official", 2))
        self.assertIn("Jammu and Kashmir SDMA (SACHET)", ds["alerts"][0]["text"])
        official_recs = [s for s in ds["sourceRecords"] if s["kind"] == "imd"]
        self.assertEqual([s["dataSource"] for s in official_recs], ["sachet"])

    def test_sachet_only_incident_names_its_issuer(self):
        with tempfile.TemporaryDirectory() as tmp:
            official, _ = feeds.convert_sachet(NOW, sachet_dir(tmp))
            feeds.write(official, os.path.join(tmp, "off.csv"), feeds.OFFICIAL_COLUMNS)
            write(os.path.join(tmp, "news.csv"), "record_id,source,text,posted_at\n")
            db = os.path.join(tmp, "live.db")
            subprocess.run([sys.executable, os.path.join(ROOT, "ingest.py"), "--reset", "--imd", os.path.join(tmp, "off.csv"),
                            "--public", os.path.join(tmp, "news.csv"), "--db", f"sqlite:///{db}"], capture_output=True, cwd=ROOT, check=True)
            c = sqlite3.connect(db)
            ds = X.build(c, use_model=False, imd_only=True)
            c.close()
        self.assertTrue(all(i["dataSource"] == "sachet" and i["status"] == "Verified" for i in ds["incidents"]))
        texts = " ".join(a["text"] for a in ds["alerts"])
        self.assertIn("Ladakh SDMA (SACHET) orange warning: Avalanche for Kargil, Ladakh", texts)
        self.assertNotIn("IMD ", texts.replace("IMD Chandigarh", ""))


if __name__ == "__main__":
    unittest.main()
