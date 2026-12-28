"""
Live client for the IMD API (https://api.imd.gov.in/public/api_reference.html).

Every IMD call needs two headers:
  X-API-KEY            your key, bound to the server's static public IP (see the portal's API Keys page)
  Authorization        Bearer <JWT>, from POST /api/oauth/token.php with your portal email + password; expires after ~1 h

  python imd_client.py login          # asks for email + password (never stored), saves only the token to .imd_token.json
  python imd_client.py check          # one test call: says exactly what is wrong (key, token, IP) or that it works
  python imd_client.py fetch          # saves the INDRA endpoints to data/raw/imd/<endpoint>/<UTC time>.json
  python imd_client.py fetch --all    # every documented endpoint

Settings (see .env.example) come from the environment or weather_platform_v2/.env (git-ignored):
  IMD_API_KEY                  required
  IMD_JWT                      optional: a token pasted in by hand (e.g. from the portal's API Test Console)
  IMD_EMAIL + IMD_PASSWORD     optional, for unattended servers: when no valid token is left, the client logs in by
                               itself and saves only the new token. Set them in the server's secret settings, never in git.
The token file is git-ignored too. Raw responses are stored untouched so imd_live.py can be re-run offline.
"""
import argparse, base64, getpass, json, os, socket, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://api.imd.gov.in"
TOKEN_URL = BASE + "/api/oauth/token.php"
IP_URL = BASE + "/public/ip.php"
TOKEN_FILE = os.path.join(HERE, ".imd_token.json")
ENV_FILE = os.path.join(HERE, ".env")
RAW_DIR = os.path.join(HERE, "data", "raw", "imd")

# What INDRA uses. Observations + station lists worked when tested (24 Dec 2026); the warning endpoints returned
# HTTP 500 from IMD then, but are still fetched so they are used as soon as IMD serves them.
INDRA_ENDPOINTS = ["current_wx", "cityforecastloc", "cityforecast_mapping", "aws_data_mapping",
                   "districtwarning", "state_district_rainfall_forecast", "aws_data"]
ALL_ENDPOINTS = INDRA_ENDPOINTS + ["cityforecast", "districtnowcast", "districtrainfall", "stationnowcast", "staterainfall",
                                   "basinqpf", "portwarning", "seabulletin", "coastalbulletin", "subdivisionwarning",
                                   "subdivision_rainfall_forecast", "cyclonetrack", "cyclonewind", "cyclonecou"]


class IMDError(Exception):
    pass


def load_env(path=None):
    """Minimal .env reader (KEY=value lines); real environment variables win."""
    path = path or ENV_FILE
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        for line in lines:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def api_key():
    load_env()
    key = os.environ.get("IMD_API_KEY", "").strip()
    if not key:
        raise IMDError("IMD_API_KEY is not set. Put IMD_API_KEY=... in weather_platform_v2/.env")
    return key


def _request(url, headers=None, data=None, timeout=30):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "INDRA-prototype/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except (urllib.error.URLError, socket.timeout, ConnectionError) as e:   # no network, DNS, timeout, reset
        raise IMDError(f"could not reach {urllib.parse.urlsplit(url).netloc}: {getattr(e, 'reason', e)}")


def public_ip():
    try:
        status, body = _request(IP_URL)
        return json.loads(body).get("public_ip")
    except (IMDError, ValueError, AttributeError):
        return None


# ---------------------------------------------------------------- token
def save_token(tok):
    expires_in = int(tok.get("expires_in") or 3600)
    record = {"access_token": tok["access_token"], "expires_at": time.time() + expires_in - 60}
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(record, f)
    return record


def login(email, password):
    """Exchange portal credentials for a JWT. The password is sent once and never written anywhere."""
    status, body = _request(TOKEN_URL, {"Content-Type": "application/json"},
                            json.dumps({"email": email, "password": password}).encode())
    try:
        tok = json.loads(body)
    except ValueError:
        raise IMDError(f"token endpoint returned HTTP {status}, not JSON")
    if status != 200 or not tok.get("access_token"):
        raise IMDError(f"login failed (HTTP {status}): {tok.get('error') or tok.get('message') or tok}")
    return save_token(tok)


def jwt_expiry(jwt):
    """The 'exp' claim of a JWT (seconds since epoch), or None if it cannot be read. Not a signature check."""
    for part in jwt.split(".")[:2]:          # standard JWTs carry claims in part 2; IMD's portal tokens in part 1
        try:
            return float(json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))["exp"])
        except (ValueError, KeyError, TypeError):
            continue
    return None


def credentials():
    """(email, password) from IMD_EMAIL / IMD_PASSWORD, or None when either is missing."""
    load_env()
    email, password = os.environ.get("IMD_EMAIL", "").strip(), os.environ.get("IMD_PASSWORD", "")
    return (email, password) if email and password else None


def auto_login():
    """Log in with IMD_EMAIL / IMD_PASSWORD (unattended servers). Returns the new token, or None without credentials."""
    creds = credentials()
    return login(*creds)["access_token"] if creds else None


def token():
    """A usable JWT: the saved login token first, then IMD_JWT from the environment / .env, then a fresh automatic
    login when IMD_EMAIL / IMD_PASSWORD are set. Expired tokens are skipped, so a stale IMD_JWT never hides a fresh one."""
    load_env()
    if os.path.exists(TOKEN_FILE):
        try:
            with open(TOKEN_FILE, encoding="utf-8") as f:
                rec = json.load(f)
            if rec.get("expires_at", 0) > time.time():
                return rec["access_token"]
        except (ValueError, KeyError):
            pass
    env = os.environ.get("IMD_JWT", "").strip()
    exp = jwt_expiry(env) if env else None
    if env and (exp is None or exp > time.time() + 30):
        return env
    return auto_login()


# ---------------------------------------------------------------- calls
def explain(status, body):
    """Turn IMD's terse 401/403 bodies into the fix the user needs."""
    try:
        msg = json.loads(body).get("error") or ""
    except (ValueError, AttributeError):
        msg = body[:200].decode("utf-8", "replace")
    low = msg.lower()
    if "jwt" in low or "authorization" in low:
        hint = "the login token is missing, wrong or expired - run: python imd_client.py login"
    elif "api key" in low and "missing" in low:
        hint = "no API key was sent - set IMD_API_KEY in weather_platform_v2/.env"
    elif "ip" in low or status == 403:
        hint = (f"the key is bound to another IP; this machine is {public_ip()} - "
                "generate a key for this IP on the portal's API Keys page")
    else:
        hint = "see the IMD portal"
    return f"HTTP {status}: {msg or 'no message'} -> {hint}"


def get(endpoint, params=None, jwt=None):
    jwt = jwt or token()
    if not jwt:
        raise IMDError("no valid login token (missing or expired) - run: python imd_client.py login, "
                       "put a fresh token in .env as IMD_JWT=..., or set IMD_EMAIL and IMD_PASSWORD for automatic login")
    url = f"{BASE}/api/v1/{endpoint}" + (("?" + urllib.parse.urlencode(params)) if params else "")
    status, body = _request(url, {"X-API-KEY": api_key(), "Authorization": f"Bearer {jwt}"})
    if status == 401 and b"jwt" in body.lower() and credentials():
        # Token rejected (expired or revoked early): log in once more and retry this call once.
        jwt = auto_login()
        status, body = _request(url, {"X-API-KEY": api_key(), "Authorization": f"Bearer {jwt}"})
    if status != 200:
        raise IMDError(f"{endpoint}: {explain(status, body)}")
    try:
        return json.loads(body)
    except ValueError:
        raise IMDError(f"{endpoint}: HTTP 200 but the body is not JSON ({body[:120]!r})")


def fetch(endpoints, out_dir=RAW_DIR):
    """Save each endpoint's raw JSON as <out_dir>/<endpoint>/<UTC stamp>.json. Returns {endpoint: path or error}."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    results = {}
    for ep in endpoints:
        try:
            data = get(ep)
        except IMDError as e:
            results[ep] = f"ERROR {e}"
            continue
        os.makedirs(os.path.join(out_dir, ep), exist_ok=True)
        path = os.path.join(out_dir, ep, f"{stamp}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        results[ep] = path
    return results


def snapshot_time(endpoint, raw_dir=RAW_DIR):
    """UTC time (naive) the newest snapshot of an endpoint was fetched, from its file name; None if there is none."""
    d = os.path.join(raw_dir, endpoint)
    files = sorted(f for f in os.listdir(d) if f.endswith(".json")) if os.path.isdir(d) else []
    for name in reversed(files):
        try:
            return datetime.strptime(name[:-5], "%Y%m%dT%H%M%SZ")
        except ValueError:
            continue
    return None


def latest(endpoint, raw_dir=RAW_DIR):
    """Parsed JSON of the newest saved snapshot of an endpoint, or None."""
    d = os.path.join(raw_dir, endpoint)
    files = sorted(f for f in os.listdir(d) if f.endswith(".json")) if os.path.isdir(d) else []
    if not files:
        return None
    with open(os.path.join(d, files[-1]), encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser(description="IMD API client")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login", help="get a login token (asks for email and password)")
    sub.add_parser("check", help="test the key, token and IP with one call")
    f = sub.add_parser("fetch", help="save raw endpoint data")
    f.add_argument("--all", action="store_true", help="every documented endpoint, not just the INDRA ones")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "login":
            email = input("IMD portal email: ").strip()
            rec = login(email, getpass.getpass("IMD portal password (not shown, not saved): "))
            print(f"Logged in. Token saved to {os.path.relpath(TOKEN_FILE)}, valid until "
                  f"{datetime.fromtimestamp(rec['expires_at']).strftime('%H:%M')}.")
        elif a.cmd == "check":
            api_key()
            print(f"This machine's public IP (as IMD sees it): {public_ip()}")
            data = get("current_wx")
            rows = data.get("data", data) if isinstance(data, dict) else data
            print(f"OK - key, token and IP accepted; current_wx returned {len(rows) if hasattr(rows, '__len__') else '?'} stations.")
        else:
            for ep, res in fetch(ALL_ENDPOINTS if a.all else INDRA_ENDPOINTS).items():
                print(f"  {ep:34} {res}")
    except IMDError as e:
        print(f"IMD: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
