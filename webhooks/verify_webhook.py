"""Zero-dependency HMAC-SHA256 webhook verifier for RhinoTenders Sourcing Connect."""

import hashlib
import hmac
import time
from typing import Optional, Tuple, Union


def sign_rhino_webhook(raw_body: Union[bytes, str], secret: str) -> str:
    body_bytes = raw_body.encode("utf-8") if isinstance(raw_body, str) else raw_body
    digest = hmac.new(secret.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def verify_rhino_webhook(
    raw_body: Union[bytes, str],
    signature_header: Optional[str],
    timestamp_header: Optional[str],
    secret: str,
    max_skew_seconds: int = 300,
    now_epoch_seconds: Optional[int] = None,
) -> Tuple[bool, Optional[str]]:
    if not secret:
        return False, "missing_secret"
    if not signature_header or not signature_header.startswith("sha256="):
        return False, "invalid_signature_format"

    try:
        ts = int(str(timestamp_header or "").strip())
    except ValueError:
        return False, "timestamp_out_of_window"

    now = int(time.time()) if now_epoch_seconds is None else int(now_epoch_seconds)
    if abs(now - ts) > max_skew_seconds:
        return False, "timestamp_out_of_window"

    expected = sign_rhino_webhook(raw_body, secret)
    if not hmac.compare_digest(expected, signature_header.strip()):
        return False, "signature_mismatch"

    return True, None
