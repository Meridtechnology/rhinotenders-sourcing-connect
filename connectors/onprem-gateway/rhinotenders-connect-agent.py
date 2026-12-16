#!/usr/bin/env python3
"""
RhinoTenders Connect ERP - Closed-firewall outbound HTTPS polling gateway (Python 3 stdlib, zero dependencies).
Polls GET /api/v1/connect/events?after_id=... over HTTPS only, atomically persists the cursor
(0o600 + fsync + os.replace), and writes each event as JSON into OUTPUT_DIR with strict
path-traversal checks and HTTP redirect blocking.
"""

import email.utils
import json
import os
import re
import signal
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = os.environ.get("RHINO_BASE_URL", "https://api.rhinotenders.com/api/v1/connect").rstrip("/")
API_KEY = os.environ.get("RHINO_CONNECT_KEY", "").strip()
STATE_FILE = Path(os.environ.get("RHINO_STATE_FILE", "./state/cursor.json"))
OUTPUT_DIR = Path(os.environ.get("RHINO_OUTPUT_DIR", "./outbox"))
POLL_INTERVAL = max(5, int(os.environ.get("RHINO_POLL_INTERVAL_SECONDS", "30")))
ALLOW_INSECURE_LOCAL = os.environ.get("RHINO_ALLOW_INSECURE_LOCAL", "0") == "1"
MAX_RESPONSE_BYTES = 10 * 1024 * 1024  # 10 MB
HTTP_TIMEOUT = 30

RUNNING = True


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Never follow HTTP 30x redirects that could leak the Bearer token."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, f"Redirect blocked ({code})", headers, fp)


def handle_stop(signum, _frame):
    global RUNNING
    RUNNING = False
    print(f"[agent] Signal {signum} received, shutting down cleanly...", flush=True)


def validate_config():
    parsed = urllib.parse.urlparse(BASE_URL)
    if parsed.scheme != "https":
        if not (ALLOW_INSECURE_LOCAL and parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1")):
            raise SystemExit("RHINO_BASE_URL must use HTTPS (https://...).")
    if not API_KEY or API_KEY.startswith("<"):
        raise SystemExit("Set RHINO_CONNECT_KEY in your environment before starting.")


def parse_retry_after(headers) -> int:
    if not headers:
        return 0
    raw = (headers.get("Retry-After") or "").strip()
    if not raw:
        return 0
    try:
        return max(0, min(300, int(raw)))
    except ValueError:
        pass
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        delta = int((dt - datetime.now(timezone.utc)).total_seconds())
        return max(0, min(300, delta))
    except Exception:
        return 0


def interruptible_sleep(seconds: int) -> None:
    remaining = max(0, int(seconds))
    for _ in range(remaining):
        if not RUNNING:
            break
        time.sleep(1)


def load_cursor() -> int:
    if not STATE_FILE.exists():
        return 0
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        return max(0, int(data.get("after_id", 0)))
    except Exception:
        return 0


def save_cursor(after_id: int) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = STATE_FILE.with_suffix(".tmp")
    payload = json.dumps({"after_id": after_id, "updated_at_epoch": int(time.time())}).encode("utf-8")
    fd = os.open(str(tmp_path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, payload)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(str(tmp_path), str(STATE_FILE))


def write_event_file(ev: dict) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    event_id = int(ev.get("id", 0))
    safe_uuid = re.sub(r"[^a-zA-Z0-9_-]", "", str(ev.get("event_uuid", "event")))[:64] or "event"
    target = (OUTPUT_DIR / f"{event_id:012d}_{safe_uuid}.json").resolve()
    if target.parent != OUTPUT_DIR.resolve():
        raise ValueError("Invalid event file path.")
    tmp_target = target.with_suffix(".tmp")
    encoded = json.dumps(ev, indent=2, ensure_ascii=False).encode("utf-8")
    fd = os.open(str(tmp_target), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, encoded)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(str(tmp_target), str(target))
    return target


def fetch_events(after_id: int) -> dict:
    url = f"{BASE_URL}/events?after_id={after_id}&limit=50"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Accept": "application/json",
            "User-Agent": "RhinoTenders-OnPrem-Agent/2.0",
        },
        method="GET",
    )
    ssl_ctx = ssl.create_default_context()
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ssl_ctx),
        NoRedirectHandler(),
    )
    with opener.open(req, timeout=HTTP_TIMEOUT) as resp:
        raw = resp.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise RuntimeError("API response exceeded maximum size of 10 MB.")
        return json.loads(raw.decode("utf-8"))


def main():
    validate_config()
    signal.signal(signal.SIGTERM, handle_stop)
    signal.signal(signal.SIGINT, handle_stop)

    after_id = load_cursor()
    backoff = POLL_INTERVAL
    print(f"[agent] Started against {BASE_URL} (initial cursor={after_id})", flush=True)

    while RUNNING:
        try:
            body = fetch_events(after_id)
            data = body.get("data", {})
            events = data.get("events", [])
            for ev in events:
                out_file = write_event_file(ev)
                after_id = max(after_id, int(ev.get("id", after_id)))
                save_cursor(after_id)
                print(f"[agent] Event #{ev.get('id')} ({ev.get('event_type')}) -> {out_file.name}", flush=True)

            next_after = int(data.get("next_after_id", after_id))
            if next_after > after_id:
                after_id = next_after
                save_cursor(after_id)

            backoff = POLL_INTERVAL
            if data.get("has_more"):
                continue
        except urllib.error.HTTPError as e:
            retry_after = parse_retry_after(e.headers)
            wait_s = min(300, max(retry_after, backoff))
            print(f"[agent] HTTP error {e.code}, retrying in {wait_s}s", file=sys.stderr, flush=True)
            backoff = min(300, backoff * 2)
            interruptible_sleep(wait_s)
            continue
        except Exception as e:
            print(f"[agent] Network/processing error ({type(e).__name__}), retrying in {backoff}s", file=sys.stderr, flush=True)
            interruptible_sleep(backoff)
            backoff = min(300, backoff * 2)
            continue

        interruptible_sleep(POLL_INTERVAL)

    print("[agent] Clean shutdown complete.", flush=True)


if __name__ == "__main__":
    main()
