from urllib.parse import urlsplit


def extract_domain(value: str | None) -> str:
    """Extract the lookup hostname from a domain, email address, or URL."""
    value = (value or "").strip()
    if not value:
        return ""

    # Without a scheme or //, urlsplit treats a bare hostname as a path.
    if not value.startswith("//") and "://" not in value:
        value = "//" + value

    try:
        hostname = urlsplit(value).hostname or ""
    except ValueError:
        return ""

    if any(char.isspace() for char in hostname):
        return ""
    return hostname.removeprefix("www.")
