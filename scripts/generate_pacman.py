import os, re, urllib.request, datetime, pathlib, html
from html.parser import HTMLParser

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("data-date") and a.get("data-level") in ("0","1","2","3","4"):
            self.days[datetime.date.fromisoformat(a["data-date"])] = int(a["data-level"])

user = os.environ["PROFILE_USER"]
req = urllib.request.Request("https://github.com/users/"+user+"/contributions", headers={"User-Agent":"Mozilla/5.0","Accept":"text/html"})
parser = Calendar()
with urllib.request.urlopen(req, timeout=30) as response:
    parser.feed(response.read().decode())
if len(parser.days) < 300:
    raise RuntimeError("Incomplete public contribution calendar")
# A valid empty calendar must still animate, without inventing activity.
start = min(parser.days)
start -= datetime.timedelta(days=(start.weekday()+1)%7)
cells = []
for date, level in sorted(parser.days.items()):
    i = (date-start).days
    cells.append((i//7,i%7,level))
cols = max(x for x,y,l in cells)+1
active = [(x,y) for x,y,l in cells if l]
route = [(x,y) for x in range(cols) for y in (range(7) if x%2==0 else range(6,-1,-1))]
# Visit the real calendar in a continuous arcade-style sweep.
dur = max(12,len(route)*.065)
positions = {p:i for i,p in enumerate(route)}
points = ";".join(f"{x*16+12},{y*16+12}" for x,y in route)
out = pathlib.Path("dist")
out.mkdir(exist_ok=True)
for dark in (False,True):
    bg = "#0d1117" if dark else "#ffffff"
    palette = ["#161b22","#0e4429","#006d32","#26a641","#39d353"] if dark else ["#ebedf0","#9be9a8","#40c463","#30a14e","#216e39"]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols*16+8}" height="128" viewBox="0 0 {cols*16+8} 128"><title>Animated Pac-Man public GitHub contributions</title><rect width="100%" height="100%" rx="8" fill="{bg}"/>']
    for x,y,l in cells:
        s.append(f'<rect x="{x*16+5}" y="{y*16+5}" width="14" height="14" rx="3" fill="{palette[l]}">')
        if l:
            t=positions[(x,y)]/(len(route)-1)
            s.append(f'<animate attributeName="fill" values="{palette[l]};{palette[l]};{palette[0]};{palette[0]}" keyTimes="0;{max(0.00001,t):.5f};{min(0.99999,max(0.00002,t+.0001)):.5f};1" dur="{dur}s" repeatCount="indefinite" calcMode="discrete"/>')
        s.append('</rect>')
    s.append(f'<g><animateTransform attributeName="transform" type="translate" values="{points}" dur="{dur}s" repeatCount="indefinite"/><path fill="#ffcf32" d="M0 0 L7 -4 A8 8 0 1 0 7 4 Z"><animate attributeName="d" values="M0 0 L7 -4 A8 8 0 1 0 7 4 Z;M0 0 L8 -.5 A8 8 0 1 0 8 .5 Z;M0 0 L7 -4 A8 8 0 1 0 7 4 Z" dur=".22s" repeatCount="indefinite"/></path><circle cx="1" cy="-4" r="1" fill="#24292f"/></g>')
    for k,color in enumerate(("#ff5874","#56d4ff")):
        trail=route[max(0,5+k*5):]+route[:max(0,5+k*5)]
        pts=";".join(f"{x*16+12},{y*16+12}" for x,y in trail)
        s.append(f'<g><animateTransform attributeName="transform" type="translate" values="{pts}" dur="{dur+3+k*2}s" repeatCount="indefinite"/><path d="M-6 6 V0 A6 6 0 0 1 6 0 V6 L3 3 0 6 -3 3 Z" fill="{color}"/><circle cx="-2" cy="-1" r="1.8" fill="white"/><circle cx="3" cy="-1" r="1.8" fill="white"/></g>')
    s.append("</svg>")
    (out/("pacman-contribution-graph-dark.svg" if dark else "pacman-contribution-graph.svg")).write_text("".join(s))
print(f"Generated moving Pac-Man with {len(active)} active public contribution days")
