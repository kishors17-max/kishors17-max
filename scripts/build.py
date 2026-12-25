"""Draws the profile SVGs. `python scripts/build.py leetcode` refreshes LeetCode data."""
import json, sys, time, datetime as dt, urllib.request
from pathlib import Path
A = Path(__file__).resolve().parent.parent / "assets"
BG, EM, AM, VI, TX = "#0D1526", "#38BDF8", "#FBBF24", "#818CF8", "#F1F5F9"
F = "font-family=\"'Segoe UI',Ubuntu,sans-serif\""
BIG = "font-family=\"Impact,'Arial Black',sans-serif\""

def svg(name, h, body, css=""):
    (A / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" width="900" height="{h}">
<style>{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1}}}}</style>
<rect width="900" height="{h}" rx="18" fill="{BG}"/>{body}</svg>''', encoding="utf-8")

def solid(cx, cy, r):
    """A truly projected, rotating 3D icosahedron, drawn as animated edges."""
    import math
    g = (1+5**.5)/2
    V = [p for a in (-1,1) for b in (-g,g) for p in ((0,a,b),(a,b,0),(b,0,a))]
    E = [(i,j) for i in range(12) for j in range(i+1,12) if abs(math.dist(V[i],V[j])-2) < .01]
    def pt(v, t):
        x,y,z = v
        x,z = x*math.cos(t)+z*math.sin(t), z*math.cos(t)-x*math.sin(t)
        y,z = y*math.cos(.45)-z*math.sin(.45), y*math.sin(.45)+z*math.cos(.45)
        k = r/1.9*5/(5-z)
        return f"{cx+x*k:.0f} {cy+y*k:.0f}"
    out = ""
    for n,(i,j) in enumerate(E):
        f = [f"M{pt(V[i],k*math.pi/18)}L{pt(V[j],k*math.pi/18)}" for k in range(37)]
        out += f'<path d="{f[0]}" stroke="{[EM,VI][n%2]}" stroke-width="2" fill="none"><animate attributeName="d" dur="14s" repeatCount="indefinite" values="{";".join(f)}"/></path>'
    return out

def hero():
    import math
    css = """.sp{animation:d 6s ease-in-out infinite}@keyframes d{0%,100%{transform:translateY(-55px)}45%,65%{transform:translateY(0)}}
.web{stroke-dasharray:400;animation:w 6s ease-out infinite}@keyframes w{0%{stroke-dashoffset:400}30%,100%{stroke-dashoffset:0}}"""
    b = ""
    for ox, sx in ((0,1),(900,-1)):
        ang = [0,22,45,68,90]
        P = lambda a,r: f"{ox+sx*r*math.cos(math.radians(a)):.0f} {r*math.sin(math.radians(a)):.0f}"
        d = "".join(f"M{ox} 0L{P(a,150)}" for a in ang)
        for r in (40,75,110,145):
            d += f"M{P(0,r)}" + "".join(f"Q{P(a-11,r*.86)} {P(a,r)}" for a in ang[1:])
        b += f'<path class="web" d="{d}" fill="none" stroke="{TX}" stroke-opacity=".35"/>'
    b += solid(735, 180, 105)
    for i in range(7, 0, -1):
        b += f'<text x="{60+i}" y="{185+i}" {BIG} font-size="80" letter-spacing="3" fill="#1E3A8A">KISHOR S</text>'
    b += f'<text x="60" y="185" {BIG} font-size="80" letter-spacing="3" fill="{TX}">KISHOR S</text>'
    b += f'<text x="62" y="232" {F} font-size="22" fill="{EM}">AI and machine learning developer</text>'
    b += f'<text x="62" y="264" {F} font-size="16" fill="{TX}">Computer vision, NLP, mobile apps and IoT</text>'
    legs = "".join(f"M450 88q{s*22} {dy-14} {s*30} {dy+8}" for s in (-1,1) for dy in (-10,0,10,18))
    b += f'<g class="sp"><path d="M450 -60V76" stroke="{TX}"/><path d="{legs}" fill="none" stroke="{EM}" stroke-width="3" stroke-linecap="round"/><circle cx="450" cy="92" r="16" fill="{EM}"/><circle cx="450" cy="78" r="9" fill="{VI}"/><circle cx="446" cy="96" r="4" fill="{BG}"/><circle cx="456" cy="96" r="4" fill="{BG}"/></g>'
    svg("hero.svg", 320, b, css)

def skills():
    rows = [("Languages",["Python","Java","C","JavaScript","TypeScript"]),
      ("Core CS",["DSA","OOP","DBMS","Networks","Operating Systems"]),
      ("Backend and apps",["Flask","REST APIs","React Native"]),
      ("AI",["Machine Learning","Deep Learning","NLP","Vision","GenAI","LLMs"]),
      ("Libraries",["NumPy","Pandas","Scikit-learn","OpenCV","face-api.js"]),
      ("Data and tools",["MySQL","MongoDB","Git","GitHub","VS Code","Jupyter","Power BI","Arduino"])]
    b, y, n = "", 24, 0
    for head, items in rows:
        col = [EM, AM, VI][rows.index((head, items)) % 3]
        b += f'<text x="30" y="{y+23}" {F} font-size="17" font-weight="800" fill="{col}">{head}</text>'
        x = 215
        for s in items:
            w = int(len(s)*7.6)+24
            if x+w > 875: x, y = 215, y+44
            b += f'<g class="k" style="animation-delay:{n*.12:.2f}s"><rect x="{x}" y="{y}" width="{w}" height="34" rx="6" fill="none" stroke="{col}" stroke-width="1.5"/><text x="{x+w/2}" y="{y+22}" text-anchor="middle" {F} font-size="14" fill="{TX}">{s}</text></g>'
            x += w+9; n += 1
        y += 54
    svg("skills.svg", y+10, b, ".k{animation:k 5s ease-in-out infinite}@keyframes k{8%{opacity:.3}16%{opacity:1}}")

def streaks(cal, today):
    days = sorted({dt.datetime.fromtimestamp(int(t), dt.timezone.utc).date() for t, c in cal.items() if c})
    best = run = 0; prev = None
    for d in days:
        run = run+1 if prev and (d-prev).days == 1 else 1
        best, prev = max(best, run), d
    return (run if prev and (today-prev).days <= 1 else 0), best

def card(stats, note):
    b = f'<text x="30" y="40" {F} font-size="20" font-weight="800" fill="{AM}">LeetCode</text><text x="870" y="40" text-anchor="end" {F} font-size="13" fill="{TX}">{note}</text>'
    for i, (label, val) in enumerate(stats):
        x = 112 + i*169
        b += f'<circle class="r" style="transform-origin:{x}px 112px" cx="{x}" cy="112" r="48" fill="none" stroke="{[EM,AM,VI][i%3]}" stroke-width="4" stroke-dasharray="70 14"/>'
        b += f'<text x="{x}" y="123" text-anchor="middle" {BIG} font-size="32" fill="{TX}">{val}</text><text x="{x}" y="188" text-anchor="middle" {F} font-size="14" fill="{TX}">{label}</text>'
    svg("leetcode.svg", 210, b, ".r{animation:s 12s linear infinite}@keyframes s{to{transform:rotate(360deg)}}")

LABELS = ["Current streak","Longest (past year)","Active days","Solved","Medium + hard"]

def leetcode():
    q = """query($u:String!){matchedUser(username:$u){userCalendar{totalActiveDays submissionCalendar}
submitStatsGlobal{acSubmissionNum{difficulty count}}}}"""
    req = urllib.request.Request("https://leetcode.com/graphql",
        json.dumps({"query": q, "variables": {"u": "S_KISHOR"}}).encode(),
        {"Content-Type":"application/json","Referer":"https://leetcode.com/u/S_KISHOR/","User-Agent":"Mozilla/5.0"})
    u = json.load(urllib.request.urlopen(req, timeout=30))["data"]["matchedUser"]
    cal = json.loads(u["userCalendar"]["submissionCalendar"])
    n = {x["difficulty"]: x["count"] for x in u["submitStatsGlobal"]["acSubmissionNum"]}
    today = dt.datetime.now(dt.timezone.utc).date()
    cur, best = streaks(cal, today)
    card(list(zip(LABELS, [cur, best, u["userCalendar"]["totalActiveDays"], n["All"], n["Medium"]+n["Hard"]])), f"Updated {today:%d %b %Y}")

if sys.argv[1:] == ["leetcode"]:
    leetcode()
else:
    hero(); skills(); card([(l, "–") for l in LABELS], "Run the workflow once to load your numbers")
