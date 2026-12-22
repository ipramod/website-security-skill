"""Render the same observations as the CLI in one printable, offline file."""

from collections import Counter
from html import escape

from policy import LEVELS
from report import identity


STYLE = """
* {box-sizing:border-box}
body {margin:0;background:#f3f5f6;color:#172d35;font:16px/1.55 system-ui,sans-serif}
main {width:min(940px,94%);margin:2rem auto;padding:0 0 2rem}
header {background:#122e37;color:white;border-radius:16px;padding:clamp(20px,5vw,44px)}
header p {margin:.5rem 0 0;color:#c4dce1}
small {letter-spacing:.09em;text-transform:uppercase;font-size:.75rem;font-weight:700}
header small {color:#87e4cb}
h1,h2,p {margin:0}
h1 {font-size:clamp(1.7rem,5vw,2.65rem);line-height:1.2;margin-top:.45rem}
h2 {margin:1.65rem 0 .65rem;font-size:1.25rem}
section,article {background:white;border:1px solid #d1dcde;border-radius:12px;padding:1.1rem;margin-top:.75rem}
article {border-left:5px solid #507583;break-inside:avoid}
article.high,article.critical {border-left-color:#bc4c29}
article small {color:#37545f}
article.high small,article.critical small {color:#943821}
p,code,li {overflow-wrap:anywhere}
code {font-size:.93em;color:#1a5363}
article p {margin-top:.45rem}
.scroll {overflow-x:auto;margin-bottom:.75rem}
table {width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td {text-align:right;padding:.55rem;border-bottom:1px solid #dce4e7}
th:first-child {text-align:left}
thead {color:#47616a;font-size:.9rem}
aside {background:#fff2d2;color:#613709;padding:1rem;border-radius:12px;margin-top:1rem}
ul {padding-left:1.4rem;margin:.5rem 0}
footer {font-size:.9rem;margin-top:1.5rem;color:#425963}
@media print {
  body {background:white;color:black;font-size:10pt}
  main {width:100%;margin:0}
  header,header p,header small,aside {background:white;color:black;padding:0}
  .scroll {overflow:visible}
  h2 {break-after:avoid}
}
"""


def plain(value):
    # A path or package name can contain markup, control or direction override characters.
    visible = "".join(c if c.isprintable() else ascii(c)[1:-1] for c in str(value))
    return escape(visible)


def summary(items, diff):
    current = Counter(i["severity"] for i in items)
    columns = []
    if diff is not None:
        columns = [
            ("Before", diff["before"]),
            ("New", Counter(i["severity"] for i in diff["new"])),
            ("No longer flagged", Counter(i["severity"] for i in diff["no_longer_flagged"])),
        ]
    columns.append(("Current", current))
    headings = "".join(f'<th scope="col">{name}</th>' for name, _ in columns)
    rows = []
    for level in LEVELS:
        cells = "".join(f"<td>{counts.get(level, 0)}</td>" for _, counts in columns)
        rows.append(f'<tr><th scope="row">{level.title()}</th>{cells}</tr>')
    return (
        '<div class="scroll"><table aria-label="Policy flag counts">'
        f'<thead><tr><th scope="col">Priority</th>{headings}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def listing(values):
    return "<ul>" + "".join(f"<li><code>{plain(v)}</code></li>" for v in values) + "</ul>"


def render(data):
    items = data["findings"]
    diff = data.get("comparison")
    new = {identity(i) for i in diff["new"]} if diff else set()
    scope = "Fresh checkout" if data["tracked_tree"] else "Local project"
    status = "Incomplete review" if data["gaps"] else "Local configuration checks"
    detected = plain(", ".join(data["stacks"]) or "Unknown")
    audits = plain(", ".join(data["audits"]) or "Unknown. No audit supplied.")
    parts = [
        '<!doctype html><html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        """<meta http-equiv="Content-Security-Policy" content="default-src 'none'; """
        """style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">""",
        f"<title>Website security review</title><style>{STYLE}</style></head>",
        f"<body><main><header><small>Website security  /  {scope}</small>",
        f"<h1>{status}</h1><p>{detected}</p>",
        f'<p>Files read <b>{data["files_read"]}</b> &middot; '
        f'Private files skipped <b>{data["private_files_skipped"]}</b> &middot; '
        f'Links skipped <b>{data["links_skipped"]}</b></p></header>',
    ]
    if data["gaps"]:
        parts.extend([
            "<aside><strong>Coverage gaps</strong><p>Resolve these before relying on the counts.</p>",
            listing(data["gaps"]), "</aside>",
        ])
    parts.extend([
        "<h2>Policy flags</h2><section>", summary(items, diff),
        f"<p><strong>Dependency evidence</strong> {audits}</p>",
        "<p>Each rule shows its first match per file. Check the effective settings and run the "
        "relevant tests before making a release decision.</p></section>",
    ])
    if diff is not None:
        parts.extend([
            "<h2>Verify these changes</h2><section>",
            "<p>A flag can disappear when a file moves or a setting changes. "
            "Confirm the behavior with a regression test before marking a fix complete.</p>",
        ])
        gone = diff["no_longer_flagged"]
        if gone:
            parts.append(listing(f'{i["rule"]} / {i["path"]}' for i in gone))
        else:
            parts.append("<p>No flags disappeared.</p>")
        parts.append("</section>")

    parts.append(f"<h2>Current flags ({len(items)})</h2>")
    if not items:
        parts.append("<section>No matching policy flags in the files read.</section>")
    for item in items:
        level = plain(item["severity"])
        label = "New / " if identity(item) in new else ""
        where = plain(item["path"])
        if item["line"]:
            where += ":" + plain(item["line"])
        parts.extend([
            f'<article class="{level}"><small>{label}{level.title()} / {plain(item["rule"])}</small>',
            f'<p><code>{where}</code></p><p><strong>{plain(item["message"])}</strong></p>',
            f'<p>{plain(item["fix"])}</p></article>',
        ])
    parts.append(
        "<footer>Keep this report private. Paths and package names can reveal project details. "
        "The checker cannot confirm account permissions, deployed settings or runtime behavior."
        "</footer></main></body></html>"
    )
    # Keep stdout portable on machines with a non-UTF-8 console.
    return ("\n".join(parts) + "\n").encode("ascii", "xmlcharrefreplace").decode("ascii")
