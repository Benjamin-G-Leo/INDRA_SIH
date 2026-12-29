"""
One command for the live dashboard: IMD API + NDMA SACHET alerts + USGS earthquakes + news headlines -> pipeline ->
dashboard JSON.

  python imd_client.py login           # once an hour (the IMD token expires); asks for your portal password
  python update_live.py                # fetch, convert, ingest into weather_live.db, export the dashboard file
  python update_live.py --offline      # skip the fetch and reuse the newest saved snapshots
  python update_live.py --no-upload    # do not upload to S3 even if INDRA_S3_BUCKET is set
  python update_live.py --no-feeds     # IMD only (skip SACHET, USGS and news)
  python update_live.py --no-imd       # skip IMD (e.g. on GitHub Actions, which has no IMD-registered IP)

On a server (see .env.example): with IMD_EMAIL / IMD_PASSWORD set the token renews itself, and with INDRA_S3_BUCKET
set the dashboard file is also uploaded to S3 (point the dashboard's NEXT_PUBLIC_DATASET_URL at it). Upload uses the
server's AWS role or the standard AWS credential chain; no AWS keys are stored by INDRA.

Live mode uses only real data. Official records: IMD district warnings and hazardous IMD station observations,
SACHET alerts from state disaster authorities and IMD centres, and USGS earthquakes. Public reports: news headlines
(feeds.py), cleaned and filtered like any public post and linked to official records for the same state and hazard.
Each source is used only if its snapshot is fresh (--max-age-hours); a failing source is reported and skipped, so
the dashboard still updates when, for example, IMD rejects the key. Other databases are left untouched.
"""
import argparse, os, subprocess, sys
from datetime import datetime, timedelta, timezone

import feeds, imd_client, imd_live

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE_DB = os.path.join(HERE, "weather_live.db")
DASHBOARD_JSON = os.path.join(HERE, "..", "dashboard_prototype_2", "public", "data", "indra-dataset.json")


def run(*args):
    print("  $ python", " ".join(os.path.relpath(a, HERE) if os.path.isabs(a) else a for a in args))
    r = subprocess.run([sys.executable, *args], cwd=HERE)
    if r.returncode:
        raise SystemExit(f"step failed: {args[0]}")


def upload_s3(path):
    """Upload the dashboard file to s3://INDRA_S3_BUCKET/INDRA_S3_KEY. Returns the object's https URL, or None when
    INDRA_S3_BUCKET is not set. Needs boto3 (pip install boto3) and s3:PutObject on that key."""
    imd_client.load_env()
    bucket = os.environ.get("INDRA_S3_BUCKET", "").strip()
    if not bucket:
        return None
    key = os.environ.get("INDRA_S3_KEY", "data/indra-dataset.json").strip().lstrip("/")
    region = os.environ.get("AWS_REGION", "ap-south-1").strip()
    try:
        import boto3
    except ImportError:
        raise SystemExit("INDRA_S3_BUCKET is set but boto3 is not installed - run: pip install boto3")
    boto3.client("s3", region_name=region).upload_file(
        path, bucket, key, ExtraArgs={"ContentType": "application/json", "CacheControl": "no-cache, max-age=0"})
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Refresh the dashboard from IMD, NDMA SACHET, USGS and news")
    ap.add_argument("--offline", action="store_true", help="reuse the newest saved snapshots instead of fetching")
    ap.add_argument("--out", default=DASHBOARD_JSON)
    ap.add_argument("--no-upload", action="store_true", help="skip the S3 upload even if INDRA_S3_BUCKET is set")
    ap.add_argument("--no-feeds", action="store_true", help="IMD only: skip NDMA SACHET, USGS and news")
    ap.add_argument("--no-imd", action="store_true", help="skip IMD: no fetch, and saved IMD snapshots are not used")
    ap.add_argument("--max-age-hours", type=float, default=imd_live.MAX_AGE_HOURS,
                    help="drop observations older than this, and refuse to publish a snapshot older than this")
    a = ap.parse_args(argv)

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    max_age = timedelta(hours=a.max_age_hours)
    if a.no_imd and a.no_feeds:
        raise SystemExit("--no-imd and --no-feeds together leave no source to use")
    if not a.offline:
        if a.no_imd:
            print("1. IMD skipped (--no-imd)")
        else:
            print("1. fetching IMD endpoints")
            results = imd_client.fetch(imd_client.INDRA_ENDPOINTS)
            for ep, res in results.items():
                print(f"  {ep:34} {os.path.relpath(res, HERE) if not res.startswith('ERROR') else res}")
        if not a.no_feeds:
            print("   fetching NDMA SACHET, USGS and news")
            for name, res in feeds.fetch_all().items():
                print(f"  {name:34} {res}")

    # Which sources have a fresh snapshot? Stale ones are left out, never published.
    times = {ep: imd_client.snapshot_time(ep) for ep in ("current_wx", "districtwarning")}
    imd_time = None if a.no_imd else max((t for t in times.values() if t), default=None)
    fresh = {"IMD": imd_time} if imd_time and now - imd_time <= max_age else {}
    if not a.no_feeds:
        fresh.update({k.upper() if k != "news" else "news": t for k, t in feeds.snapshot_times().items()
                      if t and now - t <= max_age})
    if not fresh:
        newest = max([t for t in [imd_time, *(feeds.snapshot_times().values() if not a.no_feeds else [])] if t], default=None)
        raise SystemExit("no source has data newer than " f"{a.max_age_hours:g} h" +
                         (f" (newest is from {newest:%d %b %H:%M} UTC)" if newest else " (nothing fetched yet)") +
                         " - not publishing stale data; fix the errors above, or run without --offline")
    as_of = max(fresh.values())
    print(f"2. converting (data as of {as_of:%d %b %Y %H:%M} UTC; fresh sources: {', '.join(sorted(fresh))})")
    if "IMD" in fresh:
        rows, skipped = imd_live.convert_all(max_age_hours=a.max_age_hours)
        print(f"  IMD: {len(rows)} rows" + (f" (skipped {skipped})" if skipped else ""))
    else:
        rows = []
        print("  IMD: skipped" if a.no_imd else
              "  IMD: no fresh snapshot" + (f" (newest {imd_time:%d %b %H:%M} UTC)" if imd_time else "") + " - not used")
    news = []
    if not a.no_feeds:
        official, news, skipped = feeds.convert_all(max_age_hours=a.max_age_hours)
        rows += official
        print(f"  SACHET + USGS: {len(official)} rows; news: {len(news)} headlines" + (f" (skipped {skipped})" if skipped else ""))
    imd_live.write(rows)
    if not rows and not news:
        print("  no active alerts, hazardous observations or news - publishing an empty (all-clear) dataset")
    feeds.write(news, feeds.NEWS_OUT, feeds.PUBLIC_COLUMNS)

    print("3. cleaning and loading (live database)")
    run("ingest.py", "--reset", "--imd", imd_live.OUT, "--public", feeds.NEWS_OUT, "--db", f"sqlite:///{LIVE_DB}")
    print("4. exporting the dashboard file")
    run("export_dashboard.py", "--db", LIVE_DB, "--out", a.out, "--imd-only", "--no-model",
        "--data-as-of", as_of.strftime("%Y-%m-%dT%H:%M:%SZ"))
    if not a.no_upload:
        try:
            url = upload_s3(a.out)
        except SystemExit:
            raise
        except Exception as e:                        # network, permissions, missing bucket ...
            raise SystemExit(f"5. S3 upload failed ({type(e).__name__}: {e}) - the local file was written, the site was not updated")
        if url:
            print(f"5. uploaded to {url}")
    print("done - reload the dashboard")


if __name__ == "__main__":
    main()
