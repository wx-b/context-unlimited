import hashlib

def sha256_text(text: str) -> str:
    """Compute SHA256 hash of utf-8 bytes of text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
