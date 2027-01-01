"""Validate URLs which will be published; never treat data as HTML."""
import json
import re
from urllib.parse import urlsplit

def safe_public_url(value, kind):
    if not isinstance(value, str) or re.search(r'[\x00-\x20\x7f<>"\\]', value):
        return ""
    try:
        u = urlsplit(value)
        if u.scheme != "https" or u.username or u.password or u.port not in (None, 443):
            return ""
        rules = {
            "wiki": u.hostname == "tr.wikipedia.org" and u.path.startswith("/wiki/"),
            "image": u.hostname in {"commons.wikimedia.org", "upload.wikimedia.org"} and u.path.startswith(("/wiki/", "/wikipedia/")),
            "portal": u.hostname == "www.kulturportali.gov.tr" and u.path.startswith("/turkiye/"),
            "maps": u.hostname == "www.google.com" and (u.path == "/maps" or u.path.startswith("/maps/")),
        }
        return value if rules.get(kind) else ""
    except (TypeError, ValueError):
        return ""

def script_json(value, **kwargs):
    """JSON valid for inline script or JSON script-data state, including </script>."""
    return (json.dumps(value, **kwargs).replace("<", r"\u003c")
            .replace(">", r"\u003e").replace("&", r"\u0026")
            .replace("\u2028", r"\u2028").replace("\u2029", r"\u2029"))
