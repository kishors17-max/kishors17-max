"""Draws the profile SVGs. `python scripts/build.py leetcode` refreshes LeetCode data."""
import json, sys, time, datetime as dt, urllib.request
from pathlib import Path
A = Path(__file__).resolve().parent.parent / "assets"
BG, EM, AM, VI, TX = "#120B1C", "#2BFFA3", "#FF9F1C", "#8B5CF6", "#F3EEFF"
F = "font-family=\"'Segoe UI',Ubuntu,sans-serif\""
BIG = "font-family=\"Impact,'Arial Black',sans-serif\""

def svg(name, h, body, css=""):
    (A / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" width="900" height="{h}">
<style>{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1}}}}</style>
<rect width="900" height="{h}" rx="18" fill="{BG}"/>{body}</svg>''', encoding="utf-8")

def hero():
    css = """.r{transform-origin:730px 160px;animation:s 24s linear infinite}.b{animation-direction:reverse;animation-duration:14s}
@keyframes s{to{transform:rotate(360deg)}}.c{animation:p 2.4s ease-in-out infinite}@keyframes p{50%{opacity:.35}}
.e{animation:u 6s linear infinite;opacity:0}@keyframes u{15%{opacity:1}to{transform:translateY(-240px);opacity:0}}
.w{opacity:0;animation:w 12s infinite}@keyframes w{3%,22%{opacity:1}25%,100%{opacity:0}}"""
    b = f'''<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" x2="450" spreadMethod="repeat">
<stop stop-color="{EM}"/><stop offset=".5" stop-color="{AM}"/><stop offset="1" stop-color="{EM}"/>
<animate attributeName="x1" values="0;450" dur="4s" repeatCount="indefinite"/>
<animate attributeName="x2" values="450;900" dur="4s" repeatCount="indefinite"/></linearGradient></defs>'''
    for i in range(18):
        b += f'<circle class="e" style="animation-delay:{i*.7%6:.1f}s" cx="{30+i*97%840}" cy="{300-i%3*20}" r="{1.5+i%3}" fill="{AM if i%2 else EM}"/>'
    for r, col, dash, cls in [(125,VI,"2 10","r"),(105,EM,"60 18 8 18","r b"),(82,AM,"28 12","r"),(58,EM,"4 6","r b")]:
        b += f'<circle class="{cls}" cx="730" cy="160" r="{r}" fill="none" stroke="{col}" stroke-width="3" stroke-dasharray="{dash}"/>'
    b += f'<path class="c" d="M730 118 766 160 730 202 694 160Z" fill="{EM}"/>'
    b += f'<text x="50" y="150" {BIG} font-size="86" letter-spacing="4" fill="url(#g)">KISHOR S</text>'
    b += f'<text x="53" y="198" {F} font-size="23" fill="{TX}">AI and machine learning developer</text>'
    for i, t in enumerate(["Building AI assistants with NLP","Teaching cameras to see","Wiring ESP32 wearables","Shipping mobile and web apps"]):
        b += f'<text class="w" style="animation-delay:{i*3}s" x="53" y="240" {F} font-size="20" font-weight="700" fill="{AM}">{t}</text>'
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
