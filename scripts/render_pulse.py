"""Render assets/pulse.svg: a heartbeat trace of merged pull requests per day.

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
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "pulse.svg")
DAYS = 84
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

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


def fmt(n):
    return f"{n:,}"


def render(stats, now):
    today = now.date()
    days = [today - dt.timedelta(days=DAYS - 1 - i) for i in range(DAYS)]
    counts = {d: 0 for d in days}
    for m in stats["merged"]:
        if m.date() in counts:
            counts[m.date()] += 1
    series = [counts[d] for d in days]
    last30 = sum(1 for m in stats["merged"] if m >= now - dt.timedelta(days=30))
    rate = round(100 * stats["merged_total"] / stats["total_prs"]) if stats["total_prs"] else 0
    per_week = sum(series) / (DAYS / 7)

    W, H = 880, 330
    x0, x1, base, amp_max = 40, 840, 250, 120
    step = (x1 - x0) / DAYS
    peak = max(series) or 1

    pts = [(x0, base)]
    for i, n in enumerate(series):
        sx = x0 + i * step
        if n:
            a = 18 + (amp_max - 18) * n / peak
            pts += [(sx + step * .2, base), (sx + step * .32, base + 7), (sx + step * .5, base - a),
                    (sx + step * .66, base + 12), (sx + step * .8, base), (sx + step, base)]
        else:
            pts.append((sx + step, base))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    pi = series.index(max(series))
    px = x0 + pi * step + step * .5
    py = base - amp_max

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Merge heartbeat: merged pull requests per day over the last {DAYS} days. '
         f'{stats["merged_total"]} merged in total, {rate}% merge rate, {last30} in the last 30 days.">']
    o.append("""<style>
.m{font-family:%s}
.trace{stroke-dasharray:1000;stroke-dashoffset:1000;animation:draw 3.2s cubic-bezier(.4,0,.2,1) forwards}
@keyframes draw{to{stroke-dashoffset:0}}
.beat{transform-box:fill-box;transform-origin:center;animation:beat 1.1s ease-in-out infinite}
@keyframes beat{0%%,100%%{transform:scale(1)}15%%{transform:scale(1.25)}30%%{transform:scale(1)}45%%{transform:scale(1.15)}}
.fade{opacity:0;animation:fade .6s ease-out forwards}@keyframes fade{to{opacity:1}}
</style>""" % MONO)
    o.append(f"""<defs>
<radialGradient id="pbg" cx=".5" cy=".7" r=".8"><stop offset="0" stop-color="#1a0b2e"/><stop offset=".6" stop-color="#0b0718"/><stop offset="1" stop-color="#04040b"/></radialGradient>
<pattern id="minor" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M10 0H0V10" fill="none" stroke="#ff2e88" stroke-opacity=".07"/></pattern>
<pattern id="major" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M50 0H0V50" fill="none" stroke="#ff2e88" stroke-opacity=".16"/></pattern>
<linearGradient id="tr" x1="{x0}" y1="0" x2="{x1}" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#a78bfa"/><stop offset=".6" stop-color="#ff2e88"/><stop offset="1" stop-color="#ff7a3d"/></linearGradient>
<filter id="pglow" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
<clipPath id="pcard"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>""")
    o.append('<g clip-path="url(#pcard)">')
    o.append(f'<rect width="{W}" height="{H}" fill="url(#pbg)"/>')
    o.append(f'<rect x="{x0}" y="{base - amp_max - 20}" width="{x1 - x0}" height="{amp_max + 50}" fill="url(#minor)"/>')
    o.append(f'<rect x="{x0}" y="{base - amp_max - 20}" width="{x1 - x0}" height="{amp_max + 50}" fill="url(#major)"/>')

    # header
    o.append('<path class="beat" d="M36 30c-3-6-12-5-12 2 0 6 12 12 12 12s12-6 12-12c0-7-9-8-12-2z" fill="#ff2e88"/>')
    o.append('<text class="m" x="58" y="40" font-size="13" font-weight="700" fill="#ff7a3d" letter-spacing="1">~/merge-heartbeat</text>')
    o.append(f'<text class="m" x="{W - 28}" y="40" text-anchor="end" font-size="11" fill="#9aa6c1" letter-spacing="1">'
             f'updated {now:%Y-%m-%d} · private repos: counts only</text>')

    # readouts
    reads = [(fmt(stats["merged_total"]), "MERGED PRS", "#ff7a3d"), (f"{rate}%", "MERGE RATE", "#22d3ee"),
             (str(last30), "MERGED · 30D", "#4ade80"), (f"{per_week:.1f}", "MERGES / WEEK", "#ff2e88"),
             (fmt(stats["contributions"]), "CONTRIBUTIONS · 1Y", "#f1f5f9")]
    colw = (W - 56) / len(reads)
    for i, (v, label, c) in enumerate(reads):
        x = 28 + i * colw
        o.append(f'<g class="fade" style="animation-delay:{.15 * i:.2f}s">'
                 f'<text class="m" x="{x:.0f}" y="88" font-size="30" font-weight="800" fill="{c}">{v}</text>'
                 f'<text class="m" x="{x:.0f}" y="106" font-size="10" fill="#9aa6c1" letter-spacing="2">{label}</text></g>')

    # trace
    o.append(f'<path d="{d}" pathLength="1000" class="trace" fill="none" stroke="#ff2e88" stroke-width="5" stroke-opacity=".55" filter="url(#pglow)"/>')
    o.append(f'<path id="hb" d="{d}" pathLength="1000" class="trace" fill="none" stroke="url(#tr)" stroke-width="2" stroke-linejoin="round"/>')
    o.append('<circle r="4.5" fill="#fff" filter="url(#pglow)"><animateMotion dur="5s" begin="3.2s" repeatCount="indefinite"><mpath href="#hb"/></animateMotion></circle>')
    o.append('<circle r="2.5" fill="#fff"><animateMotion dur="5s" begin="3.2s" repeatCount="indefinite"><mpath href="#hb"/></animateMotion></circle>')

    # peak marker
    anchor = "end" if px > W - 160 else "start"
    lx = px - 8 if anchor == "end" else px + 8
    o.append(f'<g class="fade" style="animation-delay:3s"><circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="#ffd166"/>'
             f'<text class="m" x="{lx:.1f}" y="{py + 4:.1f}" text-anchor="{anchor}" font-size="11" fill="#ffd166">'
             f'peak · {max(series)} merges in a day</text></g>')

    # axis
    o.append(f'<line x1="{x0}" y1="{base + 30}" x2="{x1}" y2="{base + 30}" stroke="#2a2347"/>')
    seen = set()
    for i, day in enumerate(days):
        if day.day <= 7 and day.weekday() == 0 and day.month not in seen:
            seen.add(day.month)
            x = x0 + i * step
            o.append(f'<line x1="{x:.1f}" y1="{base + 26}" x2="{x:.1f}" y2="{base + 34}" stroke="#4b3f75"/>'
                     f'<text class="m" x="{x:.1f}" y="{base + 50}" text-anchor="middle" font-size="11" fill="#6b5f95">{day:%b}</text>')
    o.append(f'<text class="m" x="{x1}" y="{base + 50}" text-anchor="end" font-size="11" fill="#22d3ee">today</text>')
    o.append("</g>")
    o.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="16" fill="none" stroke="#ff2e88" stroke-opacity=".45" stroke-width="1.5"/>')
    o.append("</svg>")
    return "\n".join(o)


def main():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("set GITHUB_TOKEN or GH_TOKEN")
    now = dt.datetime.now(dt.timezone.utc)
    stats = fetch(token)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(render(stats, now))
    print(f"wrote {OUT}: {stats['merged_total']} merged of {stats['total_prs']}, {len(stats['merged'])} fetched")


if __name__ == "__main__":
    main()
