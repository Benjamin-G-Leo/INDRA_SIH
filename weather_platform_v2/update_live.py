"""
One command for the live dashboard: IMD API -> pipeline -> dashboard JSON.

  python imd_client.py login           # once an hour (the IMD token expires); asks for your portal password
  python update_live.py                # fetch, convert, ingest into weather_live.db, export the dashboard file
  python update_live.py --offline      # skip the fetch and reuse the newest saved snapshots
  python update_live.py --no-upload    # do not upload to S3 even if INDRA_S3_BUCKET is set

On a server (see .env.example): with IMD_EMAIL / IMD_PASSWORD set the token renews itself, and with INDRA_S3_BUCKET
set the dashboard file is also uploaded to S3 (point the dashboard's NEXT_PUBLIC_DATASET_URL at it). Upload uses the
server's AWS role or the standard AWS credential chain; no AWS keys are stored by INDRA.

Live mode uses only real IMD data: there are no social-media feeds yet, so every dashboard incident is an official
IMD district warning or a hazardous IMD station observation (fog, hail, thunderstorm, heavy rain, heat/cold wave ...).
Other databases (weather_platform.db) are left untouched.
"""
import argparse, os, subprocess, sys
from datetime import datetime, timedelta, timezone

import imd_client, imd_live

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE_DB = os.path.join(HERE, "weather_live.db")
NO_POSTS = os.path.join(HERE, "data", "live", "no_public_posts.csv")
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
    ap = argparse.ArgumentParser(description="Refresh the dashboard from the live IMD API")
    ap.add_argument("--offline", action="store_true", help="reuse the newest saved snapshots instead of calling IMD")
    ap.add_argument("--out", default=DASHBOARD_JSON)
    ap.add_argument("--no-upload", action="store_true", help="skip the S3 upload even if INDRA_S3_BUCKET is set")
    ap.add_argument("--max-age-hours", type=float, default=imd_live.MAX_AGE_HOURS,
                    help="drop observations older than this, and refuse to publish a snapshot older than this")
    a = ap.parse_args(argv)

    if not a.offline:
        print("1. fetching IMD endpoints")
        results = imd_client.fetch(imd_client.INDRA_ENDPOINTS)
        for ep, res in results.items():
            print(f"  {ep:34} {os.path.relpath(res, HERE) if not res.startswith('ERROR') else res}")
        if all(res.startswith("ERROR") for ep, res in results.items() if ep in ("current_wx", "districtwarning")):
            raise SystemExit("neither observations nor warnings could be fetched - nothing to update (fix the error above, or use --offline)")

    as_of = max(t for t in (imd_client.snapshot_time(ep) for ep in ("current_wx", "districtwarning")) if t) \
        if any(imd_client.snapshot_time(ep) for ep in ("current_wx", "districtwarning")) else None
    if as_of is None:
        raise SystemExit("no IMD snapshot saved yet - run without --offline")
    if datetime.now(timezone.utc).replace(tzinfo=None) - as_of > timedelta(hours=a.max_age_hours):
        raise SystemExit(f"newest IMD snapshot is from {as_of:%d %b %H:%M} UTC, older than {a.max_age_hours:g} h - "
                         "not publishing stale data; fetch again (needs a valid token)")

    print(f"2. converting warnings and hazardous station observations (data as of {as_of:%d %b %Y %H:%M} UTC)")
    rows, skipped = imd_live.convert_all(max_age_hours=a.max_age_hours)
    imd_live.write(rows)
    print(f"  {len(rows)} rows" + (f" (skipped {skipped})" if skipped else ""))
    if not rows:
        print("  no active warnings or hazardous observations - publishing an empty (all-clear) dataset")

    os.makedirs(os.path.dirname(NO_POSTS), exist_ok=True)
    with open(NO_POSTS, "w", encoding="utf-8") as f:
        f.write("record_id,source,text,posted_at\n")      # no social-media feed yet

    print("3. cleaning and loading (live database)")
    run("ingest.py", "--reset", "--imd", imd_live.OUT, "--public", NO_POSTS, "--db", f"sqlite:///{LIVE_DB}")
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
