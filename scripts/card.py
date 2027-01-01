"""Builds profile.svg. Uses live GitHub data in Actions; --offline uses a snapshot."""
import json, os, re, sys, urllib.request
from collections import Counter
from html import escape

USER = "Sohammhatre10"

def get(url):
    h = {"User-Agent": USER, "Accept": "application/vnd.github+json"}
    if "api.github.com" in url and os.getenv("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read()

def live():
    api = "https://api.github.com"
    u = json.loads(get(f"{api}/users/{USER}"))
    repos, page = [], 1
    while batch := json.loads(get(f"{api}/users/{USER}/repos?per_page=100&page={page}")):
        repos += batch
        page += 1
    commits = json.loads(get(f"{api}/search/commits?q=author:{USER}&per_page=1"))["total_count"]
    langs = Counter(r["language"] for r in repos if r["language"] and not r["fork"])
    stats = {"Repos": u["public_repos"], "Stars": sum(r["stargazers_count"] for r in repos),
             "Commits": f"{commits:,}", "Followers": u["followers"]}
    return stats, langs

def snapshot():
    langs = Counter({"Jupyter Notebook": 13, "TypeScript": 6, "Python": 6, "JavaScript": 5,
                     "Rust": 2, "MATLAB": 1, "CSS": 1, "Java": 1, "HTML": 1, "Verilog": 1})
    return {"Repos": 51, "Stars": 14}, langs

COLORS = ["#39d353", "#58a6ff", "#e3b341", "#ff7b72", "#bc8cff"]

def panel(x, y, w, h, title=""):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#07090c" stroke="#21262d"/>'
    for cx, cy in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
        s += f'<path d="M{cx-4} {cy}h8M{cx} {cy-4}v8" stroke="#39d353"/>'
    if title:
        s += f'<text x="{x+18}" y="{y+28}" class="m">{title}</text>'
    return s

def build(stats, langs):
    art = open("portrait.txt").read().split("\n")
    icons = json.load(open("icons.json"))
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 774" width="900" height="774">',
         '<style>text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace;font-size:13px;fill:#e6edf3}'
         '.k{fill:#e3b341}.d{fill:#30363d}.v{fill:#a5d6ff}.m{fill:#7d8590}.h{fill:#58a6ff}.a{font-size:6.6px;font-weight:900}'
         '@media (prefers-reduced-motion:no-preference){.a{animation:in .3s both}}@keyframes in{from{opacity:0}}</style>',
         '<rect width="900" height="774" fill="#010203"/>',
         panel(12, 12, 876, 76),
         '<text x="32" y="53" style="font-size:28px;font-weight:700;letter-spacing:2px">Soham Mhatre</text>',
         '<text x="32" y="74" style="fill:#39d353">@Sohammhatre10</text>',
         '<text x="868" y="55" text-anchor="end" class="m">Data Engineer | AI Engineer</text>',
         panel(12, 100, 372, 420),
         '<rect x="18" y="106" width="360" height="408" fill="#dcf3e1"/>', panel(396, 100, 492, 420)]
    # darker areas get heavier, darker characters, so the face keeps its depth
    ramp = ".:-=+*#%@"
    shades = ["#7fae8c", "#6a9c78", "#548863", "#3f7450", "#2f623f", "#225232", "#174227", "#0e331d", "#072414"]
    for i, line in enumerate(art):
        runs = "".join(f'<tspan fill="{shades[ramp.index(m[0])] if m[0] in ramp else "none"}">{m.replace(" ", "&#160;")}</tspan>'
                       for m, _ in re.findall(r"((.)\2*)", line))
        o.append(f'<text class="a" x="24" y="{126 + i * 6.3:.1f}" textLength="348" lengthAdjust="spacingAndGlyphs" '
                 f'style="animation-delay:{i * .02:.2f}s">{runs}</text>')

    y = 130
    def section(name):
        nonlocal y
        o.append(f'<text x="416" y="{y}" class="h">{name}</text><path d="M{424 + len(name) * 8} {y-4}H868" stroke="#21262d"/>')
        y += 22
    def row(k, v):
        nonlocal y
        dots = "." * max(2, 56 - len(k) - len(v))
        o.append(f'<text x="416" y="{y}" textLength="452" xml:space="preserve"><tspan class="k">{k}:</tspan> <tspan class="d">{dots}</tspan> <tspan class="v">{escape(v)}</tspan></text>')
        y += 20
    section("soham@github")
    row("Role", "Data Engineer, Fidelity International")
    row("Before", "Lead AI Engineer, AI startup")
    row("Study", "B.Tech ECE, NIT Nagaland")
    row("Focus", "Agentic AI, LLMs, distributed systems")
    y += 12; section("Stack")
    row("Code", "Python, C++, C, JS, Go, Rust, SQL")
    row("AI", "PyTorch, TensorFlow, LangChain")
    row("Backend", "FastAPI, Flask, MongoDB, MySQL, Redis")
    row("Data", "Snowflake, Pandas, NumPy, Power BI")
    y += 12; section("Contact")
    row("Web", "sohammhatre.vercel.app")
    row("LinkedIn", "in/sohammhatre10929be")
    y += 12; section("GitHub stats")
    for k, v in stats.items():
        row(k, str(v))

    o += [panel(12, 532, 480, 230, "Top languages"), panel(504, 532, 384, 230, "Toolbox")]
    top = langs.most_common(5)
    total = sum(langs.values()) or 1
    for i, (name, n) in enumerate(top):
        ly = 590 + i * 34
        pct = n * 100 / total
        o.append(f'<text x="30" y="{ly}">{escape(name)}</text><rect x="180" y="{ly-9}" width="240" height="8" fill="#161b22"/>'
                 f'<rect x="180" y="{ly-9}" width="{pct * 2.4:.0f}" height="8" fill="{COLORS[i]}"/>'
                 f'<text x="474" y="{ly}" text-anchor="end" class="m">{pct:.0f}%</text>')
    for i, (name, (d, c)) in enumerate(icons.items()):
        x, iy = 522 + i % 4 * 90, 576 + i // 4 * 44
        o.append(f'<g transform="translate({x + 26} {iy})"><title>{name}</title><rect x="-8" y="-8" width="40" height="40" rx="8" fill="#161b22"/><path fill="{c}" d="{d}"/></g>')
    return "\n".join(o + ["</svg>"])

if __name__ == "__main__":
    data = snapshot() if "--offline" in sys.argv else live()
    open("profile.svg", "w").write(build(*data))
