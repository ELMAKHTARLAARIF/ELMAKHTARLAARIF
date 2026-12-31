import json, os, urllib.request
from datetime import datetime, timezone

token = os.environ["GH_TOKEN"]
username = os.environ["GH_USERNAME"]
year_now = datetime.now(timezone.utc).year
years = list(range(2018, year_now + 1))
query = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$from, to:$to) {
      totalCommitContributions
    }
  }
}
"""
values = []
for year in years:
    start = f"{year}-01-01T00:00:00Z"
    end = f"{year+1}-01-01T00:00:00Z"
    payload = json.dumps({"query": query, "variables": {"login": username, "from": start, "to": end}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError(result["errors"])
    values.append(result["data"]["user"]["contributionsCollection"]["totalCommitContributions"])

width, height = 1000, 390
left, right, top, bottom = 72, 28, 62, 72
plot_w, plot_h = width-left-right, height-top-bottom
maximum = max(values or [1])
maximum = max(1, ((maximum + 4) // 5) * 5)
bar_gap = 18
bar_w = max(12, (plot_w - bar_gap*(len(years)-1)) / len(years))
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
    '<defs><linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ff4545"/><stop offset="1" stop-color="#850000"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
    '<rect width="100%" height="100%" rx="18" fill="#0b0b0b"/>',
    '<text x="50" y="38" fill="#ff4545" font-family="monospace" font-size="22" font-weight="bold">YEARLY COMMIT HISTORY</text>',
    '<text x="950" y="38" fill="#888" font-family="monospace" font-size="12" text-anchor="end">LIVE · GITHUB CONTRIBUTIONS</text>'
]
for tick in range(5):
    yv = maximum * tick / 4
    y = top + plot_h - plot_h*tick/4
    parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#292020" stroke-width="1"/>')
    parts.append(f'<text x="{left-12}" y="{y+4:.1f}" fill="#999" font-family="monospace" font-size="12" text-anchor="end">{int(yv)}</text>')
for i, (year, count) in enumerate(zip(years, values)):
    x = left + i*(bar_w+bar_gap)
    bh = plot_h*count/maximum
    y = top + plot_h - bh
    parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{max(2,bh):.1f}" rx="5" fill="url(#bar)" filter="url(#glow)"/>')
    parts.append(f'<text x="{x+bar_w/2:.1f}" y="{max(top+14,y-9):.1f}" fill="#fff" font-family="monospace" font-size="12" text-anchor="middle">{count:,}</text>')
    parts.append(f'<text x="{x+bar_w/2:.1f}" y="{height-36}" fill="#ff7777" font-family="monospace" font-size="13" text-anchor="middle">{year}</text>')
parts.append('<text x="500" y="376" fill="#777" font-family="monospace" font-size="11" text-anchor="middle">COMMIT CONTRIBUTIONS BY CALENDAR YEAR</text></svg>')
os.makedirs("assets", exist_ok=True)
with open("assets/yearly-commits.svg", "w", encoding="utf-8") as file:
    file.write("\n".join(parts))
print("Updated yearly commit chart:", dict(zip(years, values)))
