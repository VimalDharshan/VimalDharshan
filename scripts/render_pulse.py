"""Render assets/pulse-light.svg and assets/pulse-dark.svg: merged pull requests per day.

Privacy: only merge dates and totals are fetched. PR titles, numbers and
repository names are never requested, so private work is not exposed.

Token: GITHUB_TOKEN or GH_TOKEN. A token that can read your private repos gives
the full picture; the default Actions token only sees public repositories.
"""

import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request

USER = os.environ.get("PROFILE_USER", "VimalDharshan")
ASSETS = os.path.join(os.path.dirname(__file__), "..", "assets")
DAYS = 84
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "light": {"text": "#1f2328", "muted": "#59636e", "faint": "#d1d9e0", "bar": "#c2410c"},
    "dark": {"text": "#f0f6fc", "muted": "#9198a1", "faint": "#3d444d", "bar": "#f0883e"},
}

QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    all: pullRequests { totalCount }
    merged: pullRequests(states: MERGED, first: 50, after: $after,
                         orderBy: {field: UPDATED_AT, direction: DESC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { mergedAt }
    }
    contributionsCollection { contributionCalendar { totalContributions } }
  }
}
"""


def gql(token, variables):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    for attempt in range(5):
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=body,
            headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read())
            if "errors" in data:
                raise RuntimeError(data["errors"])
            return data["data"]["user"]
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as err:
            if attempt == 4:
                raise
            print(f"retrying after error: {err}", file=sys.stderr)
            time.sleep(2 * (attempt + 1))


def fetch(token):
    after, merged, first = None, [], None
    while True:
        user = gql(token, {"login": USER, "after": after})
        first = first or user
        page = user["merged"]
        merged += [n["mergedAt"] for n in page["nodes"] if n["mergedAt"]]
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]
    return {
        "total_prs": first["all"]["totalCount"],
        "merged_total": first["merged"]["totalCount"],
        "contributions": first["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "merged": [dt.datetime.fromisoformat(m.replace("Z", "+00:00")) for m in merged],
    }


def render(stats, now, c):
    today = now.date()
    days = [today - dt.timedelta(days=DAYS - 1 - i) for i in range(DAYS)]
    counts = {d: 0 for d in days}
    for m in stats["merged"]:
        if m.date() in counts:
            counts[m.date()] += 1
    series = [counts[d] for d in days]
    last30 = sum(1 for m in stats["merged"] if m >= now - dt.timedelta(days=30))
    rate = round(100 * stats["merged_total"] / stats["total_prs"]) if stats["total_prs"] else 0

    W, H = 880, 230
    x0, x1, base, top = 0, 880, 192, 112
    step = (x1 - x0) / DAYS
    bw = step * 0.62
    peak = max(series) or 1

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Merged pull requests per day over the last {DAYS} days: '
         f'{stats["merged_total"]} merged in total, {rate}% merge rate, {last30} in the last 30 days.">']
    o.append(f'<text x="0" y="16" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{c["muted"]}">'
             f'MERGED PULL REQUESTS · LAST 12 WEEKS</text>')
    o.append(f'<text x="{W}" y="16" text-anchor="end" font-family="{MONO}" font-size="12" fill="{c["muted"]}">'
             f'updated {now:%d %b %Y}</text>')

    reads = [(f'{stats["merged_total"]:,}', "merged in total"), (f"{rate}%", "of PRs merged"),
             (str(last30), "merged in 30 days"), (f'{stats["contributions"]:,}', "contributions this year")]
    colw = W / len(reads)
    for i, (v, label) in enumerate(reads):
        x = i * colw
        o.append(f'<text x="{x:.0f}" y="62" font-family="{SANS}" font-size="30" font-weight="600" fill="{c["text"]}">{v}</text>'
                 f'<text x="{x:.0f}" y="84" font-family="{SANS}" font-size="13" fill="{c["muted"]}">{label}</text>')

    o.append(f'<line x1="{x0}" y1="{base + .5}" x2="{x1}" y2="{base + .5}" stroke="{c["faint"]}"/>')
    for i, n in enumerate(series):
        x = x0 + i * step + (step - bw) / 2
        if n:
            h = 6 + (base - top - 6) * n / peak
            o.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="1.5" fill="{c["bar"]}"/>')
        else:
            o.append(f'<rect x="{x:.1f}" y="{base - 2}" width="{bw:.1f}" height="2" fill="{c["faint"]}"/>')

    seen = set()
    for i, day in enumerate(days):
        if day.day <= 7 and day.weekday() == 0 and day.month not in seen:
            seen.add(day.month)
            x = x0 + i * step + step / 2
            o.append(f'<text x="{x:.1f}" y="{base + 22}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{c["muted"]}">{day:%b}</text>')
    o.append("</svg>")
    return "\n".join(o)


def main():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("set GITHUB_TOKEN or GH_TOKEN")
    now = dt.datetime.now(dt.timezone.utc)
    stats = fetch(token)
    os.makedirs(ASSETS, exist_ok=True)
    for name, colors in THEMES.items():
        path = os.path.join(ASSETS, f"pulse-{name}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(stats, now, colors))
        print(f"wrote {path}")
    print(f"{stats['merged_total']} merged of {stats['total_prs']}, {len(stats['merged'])} fetched")


if __name__ == "__main__":
    main()
