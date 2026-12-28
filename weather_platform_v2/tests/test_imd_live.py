"""IMD live integration, tested offline on responses shaped like the samples in the IMD API reference."""
import json, os, sqlite3, subprocess, sys, tempfile, time, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import export_dashboard as X
import imd_client, imd_live

DISTRICT_WARNINGS = {"data": [   # wrapped form; Obj_id 164 = Adilabad (Telangana), not in the project gazetteer
    {"Obj_id": "164", "Date": "2026-12-24", "UTC": "05:30", "District": "ADILABAD",
     "Day_1": "2,4", "Day_2": "1", "Day_3": "16", "Day_4": "1", "Day_5": "1",
     "Day1_Color": "2", "Day2_Color": "4", "Day3_Color": "1", "Day4_Color": "4", "Day5_Color": "4"},
    {"Obj_id": "1", "Date": "2026-12-24", "UTC": "0530", "District": "LUCKNOW",
     "Day_1": "15", "Day_2": "15,12", "Day_3": "1", "Day_4": "1", "Day_5": "1",
     "Day1_Color": "3", "Day2_Color": "2", "Day3_Color": "4", "Day4_Color": "4", "Day5_Color": "4"},
    {"Obj_id": "2", "Date": "2026-12-24", "UTC": "05:30", "District": "PUNE",
     "Day_1": "1", "Day_2": "1", "Day_3": "1", "Day_4": "1", "Day_5": "1",
     "Day1_Color": "4", "Day2_Color": "4", "Day3_Color": "4", "Day4_Color": "4", "Day5_Color": "4"}]}
RAINFALL_FORECAST = [{"date_obs": "2026-12-24", "Obj_id": "164", "District": "ADILABAD", "State": "TELANGANA"},
                     {"date_obs": "2026-12-24", "Obj_id": "1", "District": "LUCKNOW", "State": "UTTAR PRADESH"},
                     {"date_obs": "2026-12-24", "Obj_id": "2", "District": "PUNE", "State": "MAHARASHTRA"}]
AWS = [{"DISTRICT": "ADILABAD", "STATE": "TELANGANA", "Latitude": "19.66", "Longitude": "78.53"},
       {"DISTRICT": "ADILABAD", "STATE": "TELANGANA", "Latitude": "19.70", "Longitude": "78.57"}]


def snapshot(raw, endpoint, payload, stamp="20261224T060000Z"):
    """Save a fake snapshot; the file name is the fetch time stale records are judged against."""
    os.makedirs(os.path.join(raw, endpoint), exist_ok=True)
    with open(os.path.join(raw, endpoint, f"{stamp}.json"), "w") as f: json.dump(payload, f)


class Convert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); raw = cls.tmp.name
        snapshot(raw, "districtwarning", DISTRICT_WARNINGS)
        snapshot(raw, "state_district_rainfall_forecast", RAINFALL_FORECAST)
        snapshot(raw, "aws_data", AWS)
        cls.rows, cls.skipped = imd_live.convert(raw)

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def by(self, district, hazard): return [r for r in self.rows if r["district"] == district and r["hazard_type"] == hazard]

    def test_codes_and_reversed_colours(self):
        # District colours: 1 = Red ... 4 = Green (reverse of the nowcast endpoints)
        self.assertEqual(self.by("Adilabad", "Heavy Rainfall")[0]["severity"], "Orange")
        self.assertEqual(self.by("Adilabad", "Thunderstorm & Lightning")[0]["severity"], "Orange")
        self.assertEqual(self.by("Adilabad", "Very Heavy Rainfall")[0]["severity"], "Red")
        self.assertEqual({r["severity"] for r in self.by("Lucknow", "Fog")}, {"Yellow", "Orange"})
        self.assertEqual(self.by("Lucknow", "Cold Wave")[0]["severity"], "Orange")

    def test_green_and_no_warning_skipped(self):
        self.assertFalse([r for r in self.rows if r["district"] == "Pune"])
        self.assertEqual(len(self.rows), 6)

    def test_state_coords_and_dates(self):
        r = self.by("Adilabad", "Very Heavy Rainfall")[0]
        self.assertEqual((r["state"], r["latitude"], r["longitude"]), ("Telangana", "19.6800", "78.5500"))
        self.assertEqual(r["valid_at"], "2026-12-26T03:00:00+00:00")      # day 3 starts 08:30 IST on the 26th
        day1 = self.by("Adilabad", "Heavy Rainfall")[0]
        self.assertEqual(day1["valid_at"], day1["issued_at"])                # day 1 is not valid before it was issued
        self.assertEqual(r["issued_at"], "2026-12-24T05:30:00+00:00")
        self.assertEqual(self.by("Lucknow", "Fog")[0]["state"], "Uttar Pradesh")


class EndToEnd(unittest.TestCase):
    def test_live_warnings_reach_the_dashboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = os.path.join(tmp, "raw")
            snapshot(raw, "districtwarning", DISTRICT_WARNINGS)
            snapshot(raw, "state_district_rainfall_forecast", RAINFALL_FORECAST)
            snapshot(raw, "aws_data", AWS)
            rows, _ = imd_live.convert(raw)
            imd_live.write(rows, os.path.join(tmp, "imd.csv"))
            with open(os.path.join(tmp, "pub.csv"), "w") as f: f.write("record_id,source,text,posted_at\n")
            db = os.path.join(tmp, "live.db")
            r = subprocess.run([sys.executable, os.path.join(ROOT, "ingest.py"), "--reset", "--imd", os.path.join(tmp, "imd.csv"),
                                "--public", os.path.join(tmp, "pub.csv"), "--db", f"sqlite:///{db}"], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr)
            c = sqlite3.connect(db)
            self.assertEqual(c.execute("select count(*) from imd_clean").fetchone()[0], 6)
            self.assertIn("Adilabad", {d for (d,) in c.execute("select district from imd_clean")})   # kept although not in gazetteer
            ds = X.build(c, use_model=False, imd_only=True)
            incs = {(i["place"], i["eventType"]): i for i in ds["incidents"]}
            self.assertEqual(len(incs), 5)                                   # Lucknow fog spans two days -> one incident
            self.assertEqual(incs[("Adilabad", "Very Heavy Rainfall")]["severity"], "critical")
            self.assertEqual(incs[("Lucknow", "Fog")]["severity"], "high")
            self.assertTrue(all(not i["isSynthetic"] and i["dataSource"] == "imd_api" for i in ds["incidents"]))
            self.assertEqual(len(ds["alerts"]), 5)
            self.assertTrue(all(a["incidentId"] in {i["incidentId"] for i in ds["incidents"]} for a in ds["alerts"]))


CURRENT_WX = [   # shaped like a real /current_wx response (24 Dec 2026)
    {"Station Id": "43003", "Station": "Amritsar", "Date of Observation": "2026-12-24", "Time": "3", "Weather Code": "45",
     "WEATHER_MESSAGE": "Fog (but sky invisible)", "Last 24 hrs Rainfall": "0", "Wind Speed KMPH": 0, "Humidity": "97"},
    {"Station Id": "42147", "Station": "Mukteshwar", "Date of Observation": "2026-12-24", "Time": "9", "Weather Code": "27",
     "WEATHER_MESSAGE": "Hail", "Last 24 hrs Rainfall": "NIL", "Wind Speed KMPH": 4, "Humidity": "80"},
    {"Station Id": "42724", "Station": "Agartala", "Date of Observation": "2026-12-24", "Time": "12", "Weather Code": "10",
     "WEATHER_MESSAGE": "Mist", "Last 24 hrs Rainfall": "130.2", "Wind Speed KMPH": 0, "Humidity": "82"},
    {"Station Id": "42346", "Station": "Banasthali Vidyapeeth", "Date of Observation": "2026-12-24", "Time": "3",
     "Weather Code": "45", "WEATHER_MESSAGE": "Fog", "Last 24 hrs Rainfall": "0"},
    {"Station Id": "42301", "Station": "Mandi", "Date of Observation": "2026-12-24", "Time": "3", "Weather Code": "5",
     "WEATHER_MESSAGE": "Haze", "Last 24 hrs Rainfall": "0"}]
CITY_MAPPING = {"status": True, "data": [
    {"Station_Code": "43003", "states": "Punjab", "Station_Name": "Amritsar", "Latitude": "31.63", "Longitude": "74.87"},
    {"Station_Code": "42147", "states": "Uttrakhand", "Station_Name": "Mukteshwar", "Latitude": "29.47", "Longitude": "79.65"},
    {"Station_Code": "42724", "states": "Tripura", "Station_Name": "Agartala", "Latitude": "23.88", "Longitude": "91.25"},
    {"Station_Code": "53", "states": "Uttar Pradesh", "Station_Name": "Kanpur", "Latitude": "26.42", "Longitude": "80.38"},
    {"Station_Code": "54", "states": "Uttar Pradesh", "Station_Name": "Hamirpur", "Latitude": "25.95", "Longitude": "80.15"}]}
CITY_FORECAST = [
    {"Date": "2026-12-24", "Station_Code": "53", "Station_Name": "Kanpur", "Today_Min_temp": "4.2", "Today_Min_Departure_from_Normal": "-5.1",
     "Today_Max_temp": None, "Previous_Day_Max_temp": "14.0", "Previous_Day_Max_Departure_from_Normal": "-7.0", "Latitude": "26.42", "Longitude": "80.38"},
    {"Date": "2026-12-24", "Station_Code": "54", "Station_Name": "Hamirpur", "Today_Min_temp": "0.0", "Today_Min_Departure_from_Normal": "0.0",
     "Previous_Day_Max_temp": "0.0", "Previous_Day_Max_Departure_from_Normal": "0.0", "Latitude": "25.95", "Longitude": "80.15"}]
AWS_MASTER = {"status": True, "data": [{"STATE": "HIMACHAL_PRADESH", "DISTRICT": "MANDI", "STATION": "MANDI", "Latitude": "31.43", "Longitude": "76.85"}]}


class Observations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); raw = cls.tmp.name
        T = "20261224T130000Z"          # fetched at 13:00 UTC: all sample readings (03-12 UTC) are current
        snapshot(raw, "current_wx", CURRENT_WX, T); snapshot(raw, "cityforecast_mapping", CITY_MAPPING, T)
        snapshot(raw, "cityforecastloc", CITY_FORECAST, T); snapshot(raw, "aws_data_mapping", AWS_MASTER, T)
        cls.rows, cls.skipped = imd_live.convert_observations(raw, max_age_hours=12)   # keep the 03 UTC readings

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def get(self, station): return {r["hazard_type"]: r for r in self.rows if r["district"] == station}

    def test_weather_codes(self):
        self.assertEqual(self.get("Amritsar")["Fog"]["severity"], "Orange")            # sky-invisible fog
        self.assertEqual(self.get("Mukteshwar")["Hailstorm"]["state"], "Uttrakhand")      # normalised later by ingest
        self.assertFalse(self.get("Mandi"))                                               # haze is not a hazard
        self.assertEqual(self.get("Amritsar")["Fog"]["valid_at"], "2026-12-24T03:00:00+00:00")

    def test_rainfall_threshold_and_mist_ignored(self):
        self.assertEqual(set(self.get("Agartala")), {"Very Heavy Rainfall"})
        self.assertEqual(self.get("Agartala")["Very Heavy Rainfall"]["severity"], "Orange")

    def test_temperature_rules_and_placeholders(self):
        self.assertEqual({k: v["severity"] for k, v in self.get("Kanpur").items()}, {"Cold Wave": "Yellow", "Cold Day": "Orange"})
        self.assertFalse(self.get("Hamirpur"))                                            # '0.0 / 0.0' means no reading

    def test_unplaceable_station_is_reported(self):
        self.assertEqual(self.get("Banasthali Vidyapeeth")["Fog"]["state"], "")
        self.assertEqual(self.skipped, {"hazard at a station IMD gives no location for": 1})

    def test_state_from_aws_name(self):
        self.assertEqual(imd_live.place_station("", "Mandi", "", "", imd_live.aws_master(self.tmp.name))[0], "Himachal Pradesh")

    def test_observation_alerts_say_they_are_estimates(self):
        with tempfile.TemporaryDirectory() as tmp:
            imd_live.write(self.rows, os.path.join(tmp, "imd.csv"))
            with open(os.path.join(tmp, "pub.csv"), "w") as f: f.write("record_id,source,text,posted_at\n")
            db = os.path.join(tmp, "l.db")
            r = subprocess.run([sys.executable, os.path.join(ROOT, "ingest.py"), "--reset", "--imd", os.path.join(tmp, "imd.csv"),
                                "--public", os.path.join(tmp, "pub.csv"), "--db", f"sqlite:///{db}"], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr)
            ds = X.build(sqlite3.connect(db), use_model=False, imd_only=True)
        states = {i["place"]: i["state"] for i in ds["incidents"]}
        self.assertEqual(states["Mukteshwar"], "Uttarakhand")
        self.assertNotIn("Banasthali Vidyapeeth", states)                                 # no location -> rejected, logged
        self.assertTrue(all("not an IMD warning" in a["text"] for a in ds["alerts"]))


class Freshness(unittest.TestCase):
    """The dashboard must show what is happening now, never old IMD records."""
    def test_old_observations_are_dropped(self):
        with tempfile.TemporaryDirectory() as raw:
            snapshot(raw, "current_wx", CURRENT_WX, "20261224T220000Z")        # fetched 22:00 UTC the same day
            snapshot(raw, "cityforecast_mapping", CITY_MAPPING, "20261224T220000Z")
            rows, skipped = imd_live.convert_observations(raw, max_age_hours=12)
        self.assertEqual({r["district"] for r in rows}, {"Agartala"})          # only the 12:00 reading is < 12 h old
        self.assertEqual(sum(v for k, v in skipped.items() if k.startswith("stale")), 3)   # Mandi's haze is not a hazard

    def test_future_dated_and_yesterdays_temperatures_dropped(self):
        with tempfile.TemporaryDirectory() as raw:
            snapshot(raw, "current_wx", CURRENT_WX, "20261224T050000Z")         # 09 and 12 UTC readings are "future"
            snapshot(raw, "cityforecastloc", CITY_FORECAST, "20261225T040000Z")  # 24 Dec temperatures are a day old
            snapshot(raw, "cityforecast_mapping", CITY_MAPPING, "20261224T050000Z")
            rows, skipped = imd_live.convert_observations(raw)        # default window (6 h)
        self.assertEqual({r["district"] for r in rows}, {"Amritsar", "Banasthali Vidyapeeth"})
        self.assertEqual(skipped.get("stale temperature report (not today's IMD day)"), 2)

    def test_default_window_is_six_hours(self):
        with tempfile.TemporaryDirectory() as raw:
            snapshot(raw, "current_wx", CURRENT_WX, "20261224T123000Z")         # 12:30 UTC: 03 UTC fog is 9.5 h old
            snapshot(raw, "cityforecast_mapping", CITY_MAPPING, "20261224T123000Z")
            rows, _ = imd_live.convert_observations(raw)
        self.assertEqual({r["district"] for r in rows}, {"Mukteshwar", "Agartala"})   # 09 and 12 UTC readings only

    def test_capitalised_station_names_are_tidied(self):
        row = imd_live.obs_row("1", "Assam", "DHUBRI", "26.0", "89.9", "2026-12-24T12:00:00+00:00", "Fog", "Yellow", "fog", "WX45")
        self.assertEqual(row["district"], "Dhubri")

    def test_warning_days_already_over_are_dropped(self):
        with tempfile.TemporaryDirectory() as raw:
            snapshot(raw, "districtwarning", DISTRICT_WARNINGS, "20261226T040000Z")   # two days after issue
            snapshot(raw, "state_district_rainfall_forecast", RAINFALL_FORECAST, "20261226T040000Z")
            rows, skipped = imd_live.convert(raw)
        self.assertEqual([(r["district"], r["hazard_type"]) for r in rows], [("Adilabad", "Very Heavy Rainfall")])  # day 3 only
        self.assertEqual(skipped["warning day already over"], 5)

    def test_dataset_carries_data_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "i.csv"), "w") as f: f.write("record_id,source,text\n")
            with open(os.path.join(tmp, "p.csv"), "w") as f: f.write("record_id,source,text,posted_at\n")
            db = os.path.join(tmp, "e.db")
            subprocess.run([sys.executable, os.path.join(ROOT, "ingest.py"), "--reset", "--imd", os.path.join(tmp, "i.csv"),
                            "--public", os.path.join(tmp, "p.csv"), "--db", f"sqlite:///{db}"], capture_output=True, check=True, cwd=ROOT)
            ds = X.build(sqlite3.connect(db), use_model=False, imd_only=True, data_as_of="2026-12-24T12:27:44Z")
        self.assertEqual((ds["dataAsOf"], ds["incidents"], ds["alerts"]), ("2026-12-24T12:27:44Z", [], []))   # an all-clear


class Robustness(unittest.TestCase):
    def test_hex_colours_and_honest_skip_reasons(self):
        with tempfile.TemporaryDirectory() as raw:
            snapshot(raw, "districtwarning", [{"Obj_id": "9", "Date": "2026-12-24", "UTC": "05:30", "District": "X",
                                               "Day_1": "2", "Day1_Color": "#FF0000", "Day_2": "9", "Day2_Color": "",
                                               "Day_3": "42", "Day3_Color": "2"}])
            rows, skipped = imd_live.convert(raw)
        self.assertEqual([(r["hazard_type"], r["severity"]) for r in rows], [("Heavy Rainfall", "Red")])
        self.assertEqual(skipped, {"unreadable colour ''": 1, "unknown warning code 42": 1})

    def test_imd_state_spellings_are_known(self):
        import processing as P
        for raw, canon in [("MANIPUR", "Manipur"), ("ANDAMAN AND NICOBAR", "Andaman and Nicobar Islands"),
                           ("DADAR & NAGAR HAVELI (UT)", "Dadra and Nagar Haveli and Daman and Diu"),
                           ("DAMAN_AND_DIU", "Dadra and Nagar Haveli and Daman and Diu"), ("PUDUCHERRY", "Puducherry")]:
            self.assertEqual(P.norm_state(imd_live.place_name(raw)), canon)


class Client(unittest.TestCase):
    """Never read the developer's real .env / token: point both at an empty temp folder."""
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._names = ("IMD_JWT", "IMD_API_KEY", "IMD_EMAIL", "IMD_PASSWORD", "INDRA_S3_BUCKET", "INDRA_S3_KEY", "AWS_REGION")
        self._saved = (imd_client.ENV_FILE, imd_client.TOKEN_FILE, {n: os.environ.pop(n, None) for n in self._names})
        imd_client.ENV_FILE = os.path.join(self._tmp.name, ".env")
        imd_client.TOKEN_FILE = os.path.join(self._tmp.name, "token.json")

    def tearDown(self):
        imd_client.ENV_FILE, imd_client.TOKEN_FILE, env = self._saved
        for n in self._names:
            os.environ.pop(n, None)
            if env[n] is not None: os.environ[n] = env[n]
        self._tmp.cleanup()

    def test_automatic_login_when_credentials_are_set(self):
        from unittest import mock
        os.environ.update(IMD_EMAIL="ops@example.org", IMD_PASSWORD="test-only")
        calls = []
        def fake(url, headers=None, data=None, timeout=30):
            calls.append((url, json.loads(data) if data else None))
            return 200, json.dumps({"access_token": "fresh-jwt", "expires_in": 3600}).encode()
        with mock.patch.object(imd_client, "_request", side_effect=fake):
            self.assertEqual(imd_client.token(), "fresh-jwt")
        self.assertEqual(calls, [(imd_client.TOKEN_URL, {"email": "ops@example.org", "password": "test-only"})])
        with open(imd_client.TOKEN_FILE) as f: saved = json.load(f)
        self.assertEqual(saved["access_token"], "fresh-jwt"); self.assertNotIn("password", json.dumps(saved))

    def test_no_credentials_means_no_login_attempt(self):
        from unittest import mock
        with mock.patch.object(imd_client, "_request", side_effect=AssertionError("must not call IMD")):
            self.assertIsNone(imd_client.token())

    def test_rejected_token_is_renewed_once(self):
        from unittest import mock
        os.environ.update(IMD_API_KEY="k", IMD_EMAIL="ops@example.org", IMD_PASSWORD="test-only")
        answers = [(401, b'{"error":"Invalid or expired JWT token"}'),
                   (200, json.dumps({"access_token": "new-jwt", "expires_in": 3600}).encode()),
                   (200, b'[{"Station": "X"}]')]
        with mock.patch.object(imd_client, "_request", side_effect=lambda *a, **k: answers.pop(0)):
            self.assertEqual(imd_client.get("current_wx", jwt="old-jwt"), [{"Station": "X"}])
        self.assertEqual(answers, [])

    def test_s3_upload_uses_settings_and_skips_without_bucket(self):
        import types, update_live
        from unittest import mock
        self.assertIsNone(update_live.upload_s3("/tmp/x.json"))                  # no INDRA_S3_BUCKET -> no upload
        client = mock.MagicMock()
        fake_boto3 = types.SimpleNamespace(client=mock.MagicMock(return_value=client))
        os.environ.update(INDRA_S3_BUCKET="indra-live", AWS_REGION="ap-south-1")
        with mock.patch.dict(sys.modules, {"boto3": fake_boto3}):
            url = update_live.upload_s3("/tmp/x.json")
        self.assertEqual(url, "https://indra-live.s3.ap-south-1.amazonaws.com/data/indra-dataset.json")
        client.upload_file.assert_called_once()
        args, kwargs = client.upload_file.call_args
        self.assertEqual(args[:3], ("/tmp/x.json", "indra-live", "data/indra-dataset.json"))
        self.assertEqual(kwargs["ExtraArgs"]["ContentType"], "application/json")

    def test_network_failure_is_a_clean_error(self):
        import urllib.error
        from unittest import mock
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("no route")):
            with self.assertRaises(imd_client.IMDError):
                imd_client.get("districtwarning", jwt="t")
            self.assertIsNone(imd_client.public_ip())

    def test_stale_env_token_does_not_hide_fresh_login(self):
        import base64
        stale = "a." + base64.urlsafe_b64encode(json.dumps({"exp": time.time() - 60}).encode()).decode().rstrip("=") + ".b"
        old, prev = imd_client.TOKEN_FILE, os.environ.get("IMD_JWT")
        with tempfile.TemporaryDirectory() as tmp:
            imd_client.TOKEN_FILE = os.path.join(tmp, "t.json")
            os.environ["IMD_JWT"] = stale
            try:
                self.assertIsNone(imd_client.token())                       # expired env token is not used
                with open(imd_client.TOKEN_FILE, "w") as f: json.dump({"access_token": "fresh", "expires_at": time.time() + 600}, f)
                self.assertEqual(imd_client.token(), "fresh")
            finally:
                imd_client.TOKEN_FILE = old
                if prev is None: os.environ.pop("IMD_JWT", None)
                else: os.environ["IMD_JWT"] = prev

    def test_error_hints(self):
        self.assertIn("imd_client.py login", imd_client.explain(401, b'{"error":"Invalid or expired JWT token"}'))
        self.assertIn("IMD_API_KEY", imd_client.explain(401, b'{"error":"API key missing"}'))

    def test_expired_token_is_ignored(self):
        old = imd_client.TOKEN_FILE
        with tempfile.TemporaryDirectory() as tmp:
            imd_client.TOKEN_FILE = os.path.join(tmp, "t.json")
            try:
                env_jwt = os.environ.pop("IMD_JWT", None)
                with open(imd_client.TOKEN_FILE, "w") as f: json.dump({"access_token": "x", "expires_at": time.time() - 5}, f)
                self.assertIsNone(imd_client.token())
                with open(imd_client.TOKEN_FILE, "w") as f: json.dump({"access_token": "y", "expires_at": time.time() + 600}, f)
                self.assertEqual(imd_client.token(), "y")
            finally:
                imd_client.TOKEN_FILE = old
                if env_jwt is not None: os.environ["IMD_JWT"] = env_jwt


if __name__ == "__main__":
    unittest.main()
