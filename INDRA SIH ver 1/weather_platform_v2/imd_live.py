"""
Convert saved IMD API snapshots (imd_client.py fetch) into the IMD CSV format ingest.py already reads.

Two sources, used whenever their snapshot exists:
  * district warnings (/districtwarning): official colour-coded warnings  -> record_type 'warning'
  * station observations (/current_wx + /cityforecastloc, placed via /cityforecast_mapping) -> record_type 'observation'
    Hazards come from the WMO present-weather code, 24 h rainfall and temperature departures. Their severity is
    INDRA's estimate from IMD's published thresholds, not an IMD warning colour, and the description says so.

  python imd_live.py                  # data/raw/imd -> data/live/imd_live_records.csv

District warnings (/api/v1/districtwarning) give, per district, up to 5 days of warning codes and a colour per day.
Each non-green (day, code) becomes one 'warning' row. The state comes from state_district_rainfall_forecast
(same Obj_id) and coordinates from AWS stations in the same district, when those snapshots exist.

Field formats follow https://api.imd.gov.in/public/api_reference.html. They are matched case-insensitively and the
code accepts a bare list or a {"data": [...]} wrapper, because live responses have not been checked against the docs yet.
"""
import argparse, csv, os, re
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import imd_client

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "live", "imd_live_records.csv")

# District warning codes -> INDRA hazards (codes per the IMD API reference; 1 = no warning).
WARNING_CODES = {2: "Heavy Rainfall", 3: "Heavy Snowfall", 4: "Thunderstorm & Lightning", 5: "Hailstorm", 6: "Dust Storm",
                 7: "Dust-Raising Winds", 8: "Strong Surface Winds", 9: "Heatwave", 10: "Hot Day", 11: "Warm Night",
                 12: "Cold Wave", 13: "Cold Day", 14: "Ground Frost", 15: "Fog", 16: "Very Heavy Rainfall",
                 17: "Extremely Heavy Rainfall"}
# District warnings number colours 1 = Red ... 4 = Green (the nowcast endpoints use the reverse order).
DISTRICT_COLOURS = {1: "Red", 2: "Orange", 3: "Yellow", 4: "Green"}
# Other IMD endpoints send hex colours; accept those too in case district warnings do.
HEX_COLOURS = {"#ff0000": "Red", "#ffa500": "Orange", "#ffff00": "Yellow", "#7cfc00": "Green", "#008000": "Green"}


def colour_of(cell):
    """'1'..'4' (district numbering) or a hex colour -> Red/Orange/Yellow/Green, else None."""
    cell = (cell or "").strip().lower()
    if cell.isdigit():
        return DISTRICT_COLOURS.get(int(cell))
    return HEX_COLOURS.get(cell)
COLUMNS = ["record_id", "event_id", "source", "record_type", "bulletin_no", "issued_at", "valid_at", "state", "district",
           "latitude", "longitude", "hazard_type", "severity", "temp_max_c", "temp_min_c", "rainfall_mm_24h",
           "wind_speed_kmph", "humidity_pct", "pressure_hpa", "description", "issuing_centre"]

# WMO present-weather codes (current_wx 'Weather Code') -> (hazard, severity). Haze, mist, smoke and light rain are
# ordinary weather and are not turned into incidents.
WX_CODES = {}
for _c in (11, 12, 28, 40, 41, 42, 44, 46, 48): WX_CODES[_c] = ("Fog", "Yellow")
for _c in (43, 45, 47, 49): WX_CODES[_c] = ("Fog", "Orange")                       # fog with the sky invisible
for _c in (17, 29, 91, 92, 95): WX_CODES[_c] = ("Thunderstorm & Lightning", "Yellow")
WX_CODES[97] = ("Thunderstorm & Lightning", "Orange")                               # heavy thunderstorm
WX_CODES[13] = ("Lightning", "Yellow")
for _c in (27, 89, 90, 93, 94, 96): WX_CODES[_c] = ("Hailstorm", "Yellow")
WX_CODES[99] = ("Hailstorm", "Orange")                                              # heavy thunderstorm with hail
for _c in (9, 30, 31, 32, 98): WX_CODES[_c] = ("Dust Storm", "Yellow")
for _c in (33, 34, 35): WX_CODES[_c] = ("Dust Storm", "Orange")                    # severe duststorm
for _c in (7, 8): WX_CODES[_c] = ("Dust-Raising Winds", "Yellow")
WX_CODES[18] = ("Squall", "Yellow")
for _c in (74, 75, 86): WX_CODES[_c] = ("Heavy Snowfall", "Yellow")
for _c in (65, 82): WX_CODES[_c] = ("Heavy Rainfall", "Yellow")                    # heavy / violent rain at the time
# 24 h rainfall (mm) -> IMD categories
RAIN_CLASSES = [(204.5, "Extremely Heavy Rainfall", "Red"), (115.6, "Very Heavy Rainfall", "Orange"), (64.5, "Heavy Rainfall", "Yellow")]


def rows_of(payload):
    """IMD returns a list, or an object wrapping it in 'data'."""
    if payload is None:
        return []
    if isinstance(payload, dict):
        payload = payload.get("data", payload.get("Data", []))
    return [r for r in payload if isinstance(r, dict)] if isinstance(payload, list) else []


def field(row, *names):
    """Case-insensitive lookup that also ignores spaces and underscores."""
    norm = {re.sub(r"[\s_]", "", k).lower(): v for k, v in row.items()}
    for n in names:
        v = norm.get(re.sub(r"[\s_]", "", n).lower())
        if v not in (None, ""):
            return str(v).strip()
    return ""


def place_name(s):
    """'UTTAR_PRADESH' / 'ANDAMAN AND NICOBAR' -> 'Uttar Pradesh' / 'Andaman and Nicobar'."""
    s = re.sub(r"[_\s]+", " ", s or "").strip().title()
    return re.sub(r"\b(And|Of)\b", lambda m: m.group(1).lower(), s)


def codes(cell):
    out = []
    for part in re.split(r"[,\s]+", cell or ""):
        if part.isdigit():
            out.append(int(part))
    return out


def issue_time(date, utc):
    """Date 'YYYY-mm-dd' + UTC 'HH:MM', 'HHMM' or 'HH:MM:SS' -> ISO string in UTC (or None)."""
    digits = re.sub(r"\D", "", utc or "")
    try:
        d = datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return None
    if len(digits) >= 4:
        d = d.replace(hour=int(digits[:2]) % 24, minute=int(digits[2:4]) % 60)
    return d.strftime("%Y-%m-%dT%H:%M:00+00:00")


def lookups(raw_dir):
    """Obj_id -> state (rainfall forecast) and (state, district) -> mean station lat/lon (AWS)."""
    state_of = {}
    for r in rows_of(imd_client.latest("state_district_rainfall_forecast", raw_dir)):
        oid, st = field(r, "Obj_id"), field(r, "State")
        if oid and st:
            state_of[oid] = place_name(st)
    pts = defaultdict(list)
    for r in rows_of(imd_client.latest("aws_data", raw_dir)):
        try:
            lat, lon = float(field(r, "Latitude")), float(field(r, "Longitude"))
        except ValueError:
            continue
        pts[(place_name(field(r, "STATE")), place_name(field(r, "DISTRICT")))].append((lat, lon))
    coords = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pts.items()}
    return state_of, coords


MAX_AGE_HOURS = 6         # IMD stations report every 3 h: older than two report times is no longer "current"


def reference_time(raw_dir, endpoint):
    """When the data was fetched (snapshot file name), else now - the clock stale records are judged against."""
    return imd_client.snapshot_time(endpoint, raw_dir) or datetime.now(timezone.utc).replace(tzinfo=None)


def utc(iso):
    """'2026-12-24T03:00:00+00:00' / '...+05:30' -> naive UTC datetime."""
    d = datetime.fromisoformat(iso)
    return (d - d.utcoffset()).replace(tzinfo=None) if d.utcoffset() is not None else d


def convert(raw_dir=imd_client.RAW_DIR, days=5):
    """District warnings -> list of IMD CSV rows (green / 'no warning' entries and days already over are skipped)."""
    ref = reference_time(raw_dir, "districtwarning")
    state_of, coords = lookups(raw_dir)
    out, skipped = [], defaultdict(int)
    for r in rows_of(imd_client.latest("districtwarning", raw_dir)):
        oid, date, district = field(r, "Obj_id", "ObjId"), field(r, "Date"), place_name(field(r, "District"))
        issued = issue_time(date, field(r, "UTC", "Time"))
        if not (date and district and issued):
            skipped["missing date/district"] += 1
            continue
        state = state_of.get(oid, "")
        lat, lon = coords.get((state, district), ("", ""))
        for day in range(1, days + 1):
            colour = colour_of(field(r, f"Day{day}_Color", f"Day{day}Colour"))
            for code in codes(field(r, f"Day_{day}", f"Day{day}")):
                hazard = WARNING_CODES.get(code)
                if code == 1 or colour == "Green":
                    skipped["no warning / green"] += 1
                    continue
                if hazard is None:
                    skipped[f"unknown warning code {code}"] += 1
                    continue
                if colour is None:
                    skipped[f"unreadable colour {field(r, f'Day{day}_Color')!r}"] += 1
                    continue
                # IMD days run from 08:30 IST; day 1 is valid from the issue time if that is later.
                start = datetime.strptime(date, "%Y-%m-%d") + timedelta(days=day - 1, hours=3)   # 08:30 IST = 03:00 UTC
                if start + timedelta(days=1) <= ref:
                    skipped["warning day already over"] += 1
                    continue
                valid = max(start, datetime.strptime(issued[:16], "%Y-%m-%dT%H:%M")).strftime("%Y-%m-%dT%H:%M:00+00:00")
                out.append(dict(
                    record_id=f"IMD-LIVE-{oid or district[:12]}-{date}-D{day}-{code}", event_id="", source="IMD",
                    record_type="warning", bulletin_no=f"districtwarning/{date}/{field(r, 'UTC', 'Time')}"[:40],
                    issued_at=issued, valid_at=valid, state=state, district=district,
                    latitude=f"{lat:.4f}" if lat != "" else "", longitude=f"{lon:.4f}" if lon != "" else "",
                    hazard_type=hazard, severity=colour,
                    description=f"IMD {colour.lower()} warning: {hazard} for {district}" + (f", {state}" if state else "")
                                + f" on day {day} of the bulletin issued {date}.",
                    issuing_centre="IMD"))
    return out, dict(skipped)


def num(v):
    """'21.6' -> 21.6; 'NIL' / 'Trace' -> 0.0 for rain; blanks, 'NA', '--' -> None."""
    v = str(v if v is not None else "").strip()
    if v.upper() in ("NIL", "TRACE", "TR"):
        return 0.0
    try:
        return float(v)
    except ValueError:
        return None


def temp(value, departure):
    """A (temperature, departure) pair, or (None, None) when IMD's '0.0 / 0.0' placeholder marks a missing reading."""
    t, d = num(value), num(departure)
    if t is None or (t == 0.0 and d in (0.0, None)):
        return None, None
    return t, d


def stations(raw_dir):
    """Station code -> (state, name, lat, lon) from the city-forecast master list and the city forecasts."""
    out = {}
    for r in rows_of(imd_client.latest("cityforecast_mapping", raw_dir)):
        code = field(r, "Station_Code")
        if code:
            out[code] = (place_name(field(r, "states", "State")), field(r, "Station_Name"), field(r, "Latitude"), field(r, "Longitude"))
    for r in rows_of(imd_client.latest("cityforecastloc", raw_dir)):
        code = field(r, "Station_Code")
        if code and code not in out:
            out[code] = ("", field(r, "Station_Name"), field(r, "Latitude"), field(r, "Longitude"))
    return out


def aws_master(raw_dir):
    """AWS master list -> ({NAME: (state, lat, lon)} for district and station names, [(lat, lon, state)])."""
    by_name, points = {}, []
    for r in rows_of(imd_client.latest("aws_data_mapping", raw_dir)):
        st, lat, lon = place_name(field(r, "STATE")), num(field(r, "Latitude")), num(field(r, "Longitude"))
        if not st or lat is None or lon is None:
            continue
        points.append((lat, lon, st))
        for key in (field(r, "DISTRICT"), field(r, "STATION")):
            by_name.setdefault(place_name(key).lower(), (st, lat, lon))
    return by_name, points


def place_station(state, name, lat, lon, aws):
    """Fill a missing state from the AWS list: same district/station name first, else the nearest AWS station."""
    if state:
        return state, lat, lon
    by_name, points = aws
    hit = by_name.get(place_name(name).lower())
    if hit:
        return hit[0], (lat or hit[1]), (lon or hit[2])
    la, lo = num(lat), num(lon)
    if la is not None and lo is not None and points:
        return min(points, key=lambda p: (p[0] - la) ** 2 + (p[1] - lo) ** 2)[2], lat, lon
    return state, lat, lon


def obs_row(code, state, name, lat, lon, when, hazard, severity, basis, rid_suffix, **metrics):
    if name.isupper():
        name = place_name(name)                     # some IMD station names arrive in capitals ('DHUBRI')
    try:
        lat, lon = f"{float(lat):.4f}", f"{float(lon):.4f}"
    except (TypeError, ValueError):
        lat = lon = ""
    row = dict(record_id=f"IMD-LIVE-OBS-{code}-{when[:10]}-{rid_suffix}"[:40], event_id="", source="IMD", record_type="observation",
               bulletin_no=f"station {code}"[:40], issued_at=when, valid_at=when, state=state, district=name,  # station name
               latitude=lat, longitude=lon, hazard_type=hazard, severity=severity,
               description=f"{hazard} observed at IMD station {name}" + (f", {state}" if state else "") + f": {basis}. "
                           "Severity estimated by INDRA from IMD thresholds (not an IMD warning).",
               issuing_centre="IMD")
    row.update({k: ("" if v is None else v) for k, v in metrics.items()})
    return row


def convert_observations(raw_dir=imd_client.RAW_DIR, max_age_hours=MAX_AGE_HOURS):
    """Station observations -> 'observation' rows for hazardous weather only. Readings older than max_age_hours before
    the snapshot (or dated in the future) are dropped as stale: the dashboard must show what is happening now."""
    meta, out, skipped, aws = stations(raw_dir), [], defaultdict(int), aws_master(raw_dir)
    ref = reference_time(raw_dir, "current_wx")
    for r in rows_of(imd_client.latest("current_wx", raw_dir)):
        code, date = field(r, "Station Id", "Station_Id"), field(r, "Date of Observation", "Date")
        if not (code and date):
            continue
        state, name, lat, lon = meta.get(code, ("", field(r, "Station"), "", ""))
        state, lat, lon = place_station(state, name or field(r, "Station"), lat, lon, aws)
        hour = re.sub(r"\D", "", field(r, "Time", "Time of Observation"))[:2] or "00"
        when = f"{date}T{int(hour) % 24:02d}:00:00+00:00"
        try:
            age = ref - utc(when)
        except ValueError:
            skipped["unreadable observation time"] += 1
            continue
        if age > timedelta(hours=max_age_hours) or age < timedelta(hours=-1):
            wx_, rain_ = field(r, "Weather Code"), num(field(r, "Last 24 hrs Rainfall"))
            if (wx_.isdigit() and int(wx_) in WX_CODES) or (rain_ is not None and rain_ >= RAIN_CLASSES[-1][0]):
                skipped[f"stale hazard reading (not within {max_age_hours:g} h of the snapshot)"] += 1   # only hazards matter
            continue
        metrics = dict(rainfall_mm_24h=num(field(r, "Last 24 hrs Rainfall")), wind_speed_kmph=num(field(r, "Wind Speed KMPH", "Wind Speed")),
                       humidity_pct=num(field(r, "Humidity")), pressure_hpa=num(field(r, "Mean Sea Level Pressure", "M.S.L.P")))
        before = len(out)
        wx = field(r, "Weather Code")
        if wx.isdigit() and int(wx) in WX_CODES:
            hz, sev = WX_CODES[int(wx)]
            out.append(obs_row(code, state, name or field(r, "Station"), lat, lon, when, hz, sev,
                               f"present weather '{field(r, 'WEATHER_MESSAGE') or wx}' (code {int(wx)})", f"WX{int(wx)}", **metrics))
        rain = metrics["rainfall_mm_24h"]
        for limit, hz, sev in RAIN_CLASSES:
            if rain is not None and rain >= limit:
                out.append(obs_row(code, state, name or field(r, "Station"), lat, lon, when, hz, sev, f"{rain:g} mm in 24 h", "RAIN", **metrics))
                break
        if not state and len(out) > before:          # only matters when the station reported something hazardous
            skipped["hazard at a station IMD gives no location for"] += len(out) - before
    # Temperatures: IMD heat/cold wave criteria on departures from normal (absolute-only rules are skipped because
    # they need plains/hills/coastal classes this data does not give).
    for r in rows_of(imd_client.latest("cityforecastloc", raw_dir)):
        code, date = field(r, "Station_Code"), field(r, "Date")
        if not (code and date):
            continue
        state, name, lat, lon = meta.get(code, ("", field(r, "Station_Name"), field(r, "Latitude"), field(r, "Longitude")))
        state, lat, lon = place_station(state, name, lat, lon, aws)
        when = f"{date}T03:00:00+00:00"                                           # minimum is read at 08:30 IST
        ref_t = reference_time(raw_dir, "cityforecastloc")
        try:
            if not (utc(when) - timedelta(hours=1) <= ref_t < utc(when) + timedelta(days=1)):   # valid for that IMD day only
                skipped["stale temperature report (not today's IMD day)"] += 1
                continue
        except ValueError:
            continue
        tmin, dmin = temp(field(r, "Today_Min_temp"), field(r, "Today_Min_Departure_from_Normal"))
        tmax, dmax = temp(field(r, "Today_Max_temp"), field(r, "Today_Max_Departure_from_Normal"))
        if tmax is None:
            tmax, dmax = temp(field(r, "Previous_Day_Max_temp"), field(r, "Previous_Day_Max_Departure_from_Normal"))
        checks = []
        if tmin is not None and dmin is not None and tmin <= 10 and dmin <= -4.5:
            checks.append(("Cold Wave", "Orange" if dmin <= -6.5 else "Yellow", f"minimum {tmin:g} C, {dmin:+g} C from normal", "CW"))
        if tmax is not None and dmax is not None and tmax >= 40 and dmax >= 4.5:
            checks.append(("Heatwave", "Orange" if dmax >= 6.5 else "Yellow", f"maximum {tmax:g} C, {dmax:+g} C from normal", "HW"))
        if tmax is not None and dmax is not None and tmax <= 16 and dmax <= -4.5:
            checks.append(("Cold Day", "Orange" if dmax <= -6.5 else "Yellow", f"maximum {tmax:g} C, {dmax:+g} C from normal", "CD"))
        for hz, sev, basis, tag in checks:
            out.append(obs_row(code, state, name, lat, lon, when, hz, sev, basis, tag, temp_max_c=tmax, temp_min_c=tmin))
    return out, dict(skipped)


def convert_all(raw_dir=imd_client.RAW_DIR, max_age_hours=MAX_AGE_HOURS):
    warnings, s1 = convert(raw_dir)
    observations, s2 = convert_observations(raw_dir, max_age_hours)
    return warnings + observations, {**s1, **s2}


def write(rows, path=OUT):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description="IMD snapshots -> IMD CSV for ingest.py")
    ap.add_argument("--raw", default=imd_client.RAW_DIR)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    rows, skipped = convert_all(a.raw)
    write(rows, a.out)
    print(f"wrote {len(rows)} warning rows -> {a.out}" + (f"  (skipped: {skipped})" if skipped else ""))
    if not rows:
        print("  no districtwarning snapshot with active warnings - run: python imd_client.py fetch")


if __name__ == "__main__":
    main()
