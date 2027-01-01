"""Reads your public repos and commits from the GitHub API into data.json. Private repos are never requested."""
import json,os,urllib.request
from datetime import datetime,timedelta,timezone
API=os.environ.get("API","https://api.github.com"); cfg=json.load(open("config.json")); U=cfg["user"]
def get(path):
    h={"Accept":"application/vnd.github+json","User-Agent":U}
    if os.environ.get("GITHUB_TOKEN"): h["Authorization"]="Bearer "+os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(API+path,headers=h),timeout=30) as r: return json.load(r)
def pages(path,limit=10):
    out=[]
    for p in range(1,limit+1):
        d=get(f"{path}&per_page=100&page={p}"); out+=d
        if len(d)<100: break
    return out
now=datetime.now(timezone(timedelta(hours=5,minutes=30))); since=(now-timedelta(days=31)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); repos=[]
for r in pages(f"/users/{U}/repos?type=owner"):
    if r["private"] or r["fork"] or r["size"]==0 or r["name"]==U or r["name"] in cfg["hidden"]: continue
    base=f"/repos/{U}/{r['name']}/commits?sha={r['default_branch']}"
    raw=pages(base+f"&since={since}") or get(base+"&per_page=10")
    cs=[dict(date=c["commit"]["author"]["date"].replace("Z","+00:00"),author=c["commit"]["author"]["name"],msg=c["commit"]["message"].split("\n")[0]) for c in raw if len(c["parents"])<2]
    pushed=max([raw[0]["commit"]["committer"]["date"].replace("Z","+00:00")])
    repos.append(dict(name=r["name"],private=False,description=r["description"],topics=r["topics"]+(["done"] if r["archived"] else []),created=r["created_at"].replace("Z","+00:00"),pushed=pushed,commits=cs))
json.dump(dict(now=now.isoformat(timespec="seconds"),repos=repos),open("data.json","w"),indent=1)
print(len(repos),"public repos")
