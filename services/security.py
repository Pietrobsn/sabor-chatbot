import hashlib
import hmac


def is_valid_meta_signature(raw_body: bytes, signature: str | None, app_secret: str) -> bool:
    if not app_secret:
        return True

    if not signature:
        return False

    expected = "sha256=" + hmac.new(
        app_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(expected, signature)
