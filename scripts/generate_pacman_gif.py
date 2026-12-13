import os, datetime as dt, urllib.request, json, pathlib, math
from html.parser import HTMLParser
from PIL import Image, ImageDraw

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days={}
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get("data-date") and a.get("data-level") in ("0","1","2","3","4"):
            self.days[dt.date.fromisoformat(a["data-date"])]=int(a["data-level"])

user=os.environ["PROFILE_USER"]
days={}
try:
    q="query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionLevel}}}}}}"
    req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps({"query":q,"variables":{"login":user}}).encode(),headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Content-Type":"application/json","User-Agent":"Profile-animation"})
    with urllib.request.urlopen(req,timeout=20) as f: result=json.load(f)
    cal=result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    levels={"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
    days={dt.date.fromisoformat(d["date"]):levels[d["contributionLevel"]] for w in cal["weeks"] for d in w["contributionDays"]}
    print("GraphQL contribution total:",cal["totalContributions"])
except Exception as e:
    print("GraphQL unavailable:",type(e).__name__)
try:
    req=urllib.request.Request("https://github.com/users/"+user+"/contributions",headers={"User-Agent":"Mozilla/5.0","Accept":"text/html"})
    p=Calendar()
    with urllib.request.urlopen(req,timeout=20) as f: p.feed(f.read().decode())
    if len(p.days)>=300 and (len(days)<300 or sum(p.days.values())>sum(days.values())): days=p.days
except Exception as e:
    print("Public calendar unavailable:",type(e).__name__)
if len(days)<300: raise RuntimeError("No complete calendar; keep previous animation")
start=min(days)-dt.timedelta(days=(min(days).weekday()+1)%7)
cells={((d-start).days//7,(d-start).days%7):level for d,level in days.items()}
cols=max(x for x,y in cells)+1
W,H=cols*13+12,106
# Sweep every row, turning at its end. All coordinates are calendar positions.
route=[(x,y) for y in range(7) for x in (range(cols) if y%2==0 else range(cols-1,-1,-1))]
def point(p):
    return (12+p[0]*13, 13+p[1]*13)
out=pathlib.Path("dist");out.mkdir(exist_ok=True)
for dark in (False,True):
    bg="#0d1117" if dark else "#ffffff"
    pal=["#21262d","#0e4429","#006d32","#26a641","#39d353"] if dark else ["#ebedf0","#9be9a8","#40c463","#30a14e","#216e39"]
    base=Image.new("RGB",(W,H),bg)
    frames=[]
    visited=set()
    for i in range(0,len(route),2):
        visited.update(route[max(0,i-1):i+1])
        im=base.copy();d=ImageDraw.Draw(im)
        for (x,y),level in cells.items():
            a,b=point((x,y))
            d.rounded_rectangle((a-5,b-5,a+5,b+5),radius=2,fill=pal[0 if (x,y) in visited else level])
        for j,color in ((14,"#ff5470"),(28,"#4dc9ff")):
            a,b=point(route[(i+j)%len(route)])
            d.ellipse((a-6,b-7,a+6,b+5),fill=color)
            d.rectangle((a-6,b-1,a+6,b+5),fill=color)
            for k in (-3,3):
                d.ellipse((a+k-2,b-3,a+k+2,b+1),fill="white")
                d.point((a+k,b-1),fill="#17212d")
        a,b=point(route[i]);nx,ny=point(route[min(i+1,len(route)-1)])
        angle=math.degrees(math.atan2(ny-b,nx-a))
        mouth=38 if (i//2)%2==0 else 8
        d.pieslice((a-8,b-8,a+8,b+8),angle+mouth,angle+360-mouth,fill="#ffd43b")
        frames.append(im)
    name="pacman-live-dark.gif" if dark else "pacman-live.gif"
    path=out/name
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=90,loop=0,optimize=True,disposal=2)
    with Image.open(path) as img:
        assert img.is_animated and img.n_frames>100
        img.seek(0); first=img.convert("RGB").tobytes()
        img.seek(15); assert img.convert("RGB").tobytes()!=first
        print(name,img.n_frames,"distinct motion verified",path.stat().st_size,"bytes")
print("Active calendar days:",sum(level>0 for level in days.values()))
