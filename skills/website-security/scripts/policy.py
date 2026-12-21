"""Configuration checks with static messages. Never include matched input in a report."""

import re

from stack import CONFIG, SOURCE, is_env, server_path

LEVELS = ("critical", "high", "medium", "low", "review")
RULES = {
    "TRACKED-PRIVATE": ("high", "A clean checkout contains a private configuration or key filename.",
                        "Confirm it is safe to distribute. Remove private material and rotate exposed values."),
    "PUBLIC-FILE": ("critical", "A sensitive file sits in a possible web root.",
                    "Move it outside the served tree. Check the build output and rotate exposed credentials."),
    "PUBLIC-ENV": ("critical", "A browser variable has a private credential name.",
                   "Keep private values on the server. Rebuild and check the client bundle."),
    "CONFIG-SECRET": ("critical", "A credential setting contains a possible literal value.",
                      "Use runtime secret storage. If shared, arrange revocation and check consumers."),
    "DEBUG": ("high", "Debug output is enabled.",
              "Disable it in the production profile. Test that errors return a generic response."),
    "HOSTS": ("high", "The host list includes a wildcard.",
              "Allow intended hostnames or verify the upstream host filter."),
    "COOKIE-TLS": ("high", "Secure cookie transport is disabled.",
                   "Enable Secure on HTTPS and verify login behind the proxy."),
    "COOKIE-JS": ("high", "Session cookies are readable by browser scripts.",
                  "Enable HttpOnly on session cookies and test renewal and logout."),
    "CORS": ("medium", "The origin policy allows all origins.",
             "Confirm the resource is public. Restrict private responses to approved origins."),
    "DB-ROLE": ("high", "The application database user has an administrator name.",
                "Give the runtime a limited database role and test normal writes."),
    "DB-TLS": ("high", "The database connection disables TLS.",
               "For remote databases, enable TLS and verify the server identity."),
    "NODE-TLS": ("high", "Node certificate verification is disabled.",
                 "Trust the correct CA and restore verification for outbound requests."),
    "LISTING": ("medium", "Directory listing is enabled.",
                "Turn off indexing and test a directory without an index."),
    "BODY-LIMIT": ("medium", "The server request body limit is disabled.",
                   "Align finite proxy, application and storage limits."),
    "TLS-LEGACY": ("high", "The server explicitly enables a legacy TLS protocol.",
                   "Use supported TLS versions at the listener and check client compatibility."),
    "HSTS": ("medium", "The server resets the HSTS lifetime.",
             "Check for a planned rollback. Test HTTPS coverage before increasing the lifetime."),
    "BANNER": ("low", "The server advertises extra version details.",
               "Reduce the server banner and keep the underlying packages patched."),
    "RDS-PUBLIC": ("high", "The database requests public addressing.",
                   "Prefer private access. Check routes, security groups and application connectivity."),
    "S3-BLOCK": ("high", "An S3 public access block setting is off.",
                 "Check the effective policy. Enable all four blocks on private buckets."),
    "STORAGE": ("high", "Database storage encryption is explicitly off.",
                "Plan an encrypted migration with a tested restore and rollback path."),
    "CDN-HTTP": ("high", "The viewer policy permits plaintext HTTP.",
                 "Require HTTPS or redirect to it and check every cache behavior."),
}

BROWSER = re.compile(
    r"\b(?:NEXT_PUBLIC|REACT_APP|VITE)_(?:[A-Z0-9]+_)*"
    r"(?:SECRET(?:_KEY)?|PRIVATE_KEY|PASSWORD|ACCESS_TOKEN|AUTH_TOKEN|DATABASE_URL)\b"
)
LITERAL = re.compile(
    r"""^(?:export\s+)?(?:(?:const|let|var)\s+)?["']?\$?(?:[A-Z0-9]+_)*"""
    r"""(?:SECRET_KEY|API_KEY|PRIVATE_KEY|APP_KEY|APP_SECRET|ACCESS_TOKEN|DB_PASSWORD|CLIENT_SECRET|SECRET_ACCESS_KEY)"""
    r"""["']?\s*(?:=>|=|:)\s*(?:["']([^"'\n]{8,})["']|([a-z0-9_+/=.-]{12,}))\s*(?:[,;]\s*)?(?:#.*|//.*)?$""",
    re.I,
)
PLACEHOLDER = re.compile(
    r"""^(?:[{$<%]|(?:env|getenv|os\.|process\.|import\.|secrets\.)|x+$|\*+$)"""
    r"""|example|placeholder|change[_-]?me|replace[_-]?me|your[_-]|dummy""", re.I,
)
SERVER = {
    "LISTING": r"(?:autoindex\s+on\s*;|options\s+(?:\S+\s+)*\+?indexes(?:\s|$))",
    "BODY-LIMIT": r"(?:client_max_body_size\s+0\s*;|limitrequestbody\s+0(?:\s|$))",
    "BANNER": r"(?:server_tokens\s+on\s*;|servertokens\s+full\b)",
    "TLS-LEGACY": r"(?:ssl_protocols|sslprotocol)\s+(?:\S+\s+)*\+?(?:sslv[23]|tlsv1(?:\.0|\.1)?)(?:[\s;]|$)",
    "HSTS": r"""(?:add_header|header\s+(?:always\s+)?set)\s+strict-transport-security\s+['"]?max-age\s*=\s*0\b""",
    "CORS": r"""(?:add_header|header\s+(?:always\s+)?set)\s+access-control-allow-origin\s+['"]?\*['"]?(?:[\s;]|$)""",
}
SETTINGS = {
    "DEBUG": r"(?:debug|app_debug|display_errors|display_startup_errors)",
    "COOKIE-TLS": r"(?:session_cookie_secure|session_secure_cookie|session\.cookie_secure|csrf_cookie_secure|cookie_secure)",
    "COOKIE-JS": r"(?:session_cookie_httponly|session_http_only|session\.cookie_httponly|cookie_httponly)",
    "CORS": r"(?:cors_allow_all_origins|cors_origin_allow_all)",
    "DB-ROLE": r"(?:db_username|db_user|database_user)",
    "DB-TLS": r"(?:pgsslmode|sslmode|db_sslmode)",
    "NODE-TLS": r"node_tls_reject_unauthorized",
}
CLOUD = {
    "RDS-PUBLIC": r"publicly_?accessible",
    "S3-BLOCK": r"(?:block_?public_?acls|ignore_?public_?acls|block_?public_?policy|restrict_?public_?buckets)",
    "STORAGE": r"storage_?encrypted",
    "CDN-HTTP": r"viewer_?protocol_?policy",
}
VALUES = {
    "DEBUG": "true|on|1|yes", "CORS": "true|on|1|yes", "RDS-PUBLIC": "true",
    "DB-ROLE": "root|postgres|sa", "DB-TLS": "disable", "NODE-TLS": "0", "CDN-HTTP": "allow-all",
}


def assignment(key, pattern):
    value = VALUES.get(key, "false|off|0|no")
    return re.compile(
        rf"""^(?:export\s+)?['"]?{pattern}['"]?\s*(?:=>|=|:)\s*['"]?(?:{value})['"]?\s*(?:,\s*)?(?:[#;].*|//.*)?$""",
        re.I,
    )


FLAGS = {k: assignment(k, v) for k, v in SETTINGS.items()}
AWS_FLAGS = {k: assignment(k, v) for k, v in CLOUD.items()}
DIRECTIVES = {k: re.compile(v, re.I) for k, v in SERVER.items()}


def check(path, text, stacks):
    """Keep the first line for each rule per file."""
    matches = {}
    name = path.name.lower()
    config = (path.suffix in CONFIG or is_env(name) or name == "dockerfile"
              or name.startswith(("settings", "config.", "production.", "prod.", "next.config."))
              or "settings" in path.parts or "config" in path.parts)
    patterns = {}
    # Development templates often enable debug. Still check their secret assignments.
    if config and (not is_env(name) or name.startswith((".env.prod.", ".env.production."))):
        patterns.update(FLAGS)
    if server_path(path):
        patterns.update(DIRECTIVES)
    if "AWS" in stacks or path.suffix == ".tf":
        patterns.update(AWS_FLAGS)

    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", "//", ";", "/*", "*")):
            continue
        if BROWSER.search(line):
            matches.setdefault("PUBLIC-ENV", number)
        elif config or path.suffix in SOURCE:
            secret = LITERAL.match(line)
            if secret and not PLACEHOLDER.search(secret[1] or secret[2]):
                matches.setdefault("CONFIG-SECRET", number)
        if config and re.match(r"""^ALLOWED_HOSTS\s*=\s*[\[(][^\])]*['"]\*['"]""", line):
            matches.setdefault("HOSTS", number)
        for key, pattern in patterns.items():
            if pattern.match(line):
                matches.setdefault(key, number)
    return matches
