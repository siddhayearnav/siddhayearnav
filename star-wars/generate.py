import os
import json,math,random,base64,io
from datetime import datetime,timedelta
from html import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools import subset
cfg=json.load(open("config.json")); data=json.load(open("data.json"))
D=datetime.fromisoformat; now=D(data["now"])
R=[r for r in data["repos"] if not r["private"] and r["name"] not in cfg["hidden"]]
for r in R:
    p=cfg["projects"].get(r["name"],{})
    r["title"]=p.get("title",r["name"]); r["blurb"]=p.get("blurb") or r.get("description") or ""; r["note"]=p.get("note")
    r["done"]="done" in r.get("topics",[]) or r["name"] in cfg["done"]; r["days"]=(now.date()-D(r["pushed"]).astimezone(now.tzinfo).date()).days
    r["commits"]=[c for c in r["commits"] if c["author"] in cfg["authors"]]
active=sorted([r for r in R if not r["done"]],key=lambda r:r["pushed"] and D(r["pushed"]),reverse=True)
done=sorted([r for r in R if r["done"]],key=lambda r:D(r["pushed"]),reverse=True)
month=sum(D(c["date"])>now-timedelta(days=30) for r in R for c in r["commits"])
def ago(d): return "today" if d<=0 else "yesterday" if d==1 else f"{d} days ago" if d<60 else f"{d//30} months ago"
def roman(n):
    o=""
    for v,s in((100,"C"),(90,"XC"),(50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")):
        while n>=v:o+=s;n-=v
    return o
W=900; YEL="#FFD54A"; ICE="#86D3EE"; INK="#ECEAE0"; DIM="#8E98A3"; BG="#05070B"
class F:
    def __init__(s,f): s.path=f; s.t=TTFont(f); s.c=s.t.getBestCmap(); s.g=s.t.getGlyphSet(); s.u=s.t["head"].unitsPerEm
    def adv(s,ch,z): return s.g[s.c.get(ord(ch),".notdef")].width*z/s.u
    def w(s,t,z): return sum(s.adv(c,z) for c in t)
    def d(s,ch): p=SVGPathPen(s.g,lambda v:str(round(v))); s.g[s.c.get(ord(ch),".notdef")].draw(p); return p.getCommands()
    def face(s,name,wt,text):
        o=subset.Options(); o.flavor="woff2"; f=subset.load_font(s.path,o); q=subset.Subsetter(o); q.populate(text=text); q.subset(f)
        b=io.BytesIO(); f.flavor="woff2"; f.save(b)
        return f"@font-face{{font-family:{name};font-weight:{wt};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}"
LF=F("fonts/news-cycle-latin-700-normal.woff2"); S5=F("fonts/b612-latin-400-normal.woff2"); S7=F("fonts/b612-latin-700-normal.woff2"); MI=F("fonts/michroma-latin-400-normal.woff2")
from letters import lockup
def stars(n,h,seed):
    q=random.Random(seed)
    return "".join(f'<circle cx="{q.uniform(0,W):.0f}" cy="{q.uniform(0,h):.0f}" r="{q.choice([.6,.8,.8,1.1,1.5])}" fill="#fff" opacity="{q.uniform(.25,.9):.2f}"/>' for _ in range(n))

# ---------- crawl ----------
newest=max(R,key=lambda r:D(r["created"])); others=[r for r in active if r is not newest]
def desc(r): return r["title"].upper()+(", "+r["blurb"] if r["blurb"] else "")
paras=[f"The repositories are busy. {cfg['name'].upper()} has sent {month} commits into the void in 30 days, most of them on purpose.",
       f"The newest mission is {desc(newest)}."]
if others: paras.append("Meanwhile, work continues on "+desc(others[0])+(f", and {desc(others[1])}" if len(others)>1 else "")+".")
paras.append((f"{len(done)} missions are complete. " if len(done)>1 else "One mission is complete. " if done else "")+"Somewhere, a terminal is open, and the next push is coming....")
H=500; FS=56; COL=760; LH=66; HOR=28; HH=440; K=.95; q=K/HH; PACE=.95
lines=[("EPISODE "+roman(len(R)),52,"c"),(newest["title"].upper(),104,"c"),None]
for p in paras:
    cur=[]
    for w in p.split():
        if LF.w(" ".join(cur+[w]),FS)>COL: lines.append((cur,FS,"j")); cur=[w]
        else: cur.append(w)
    lines+= [(cur,FS,"l"),None]
lines=lines[:-1]
pos=0; placed=[]
for i,l in enumerate(lines):
    if l is None: pos+=.62; continue
    pos+= 1.75 if l[1]>90 else 1
    placed.append((pos,l))
Z0,Z1=.70,4.3; v=LH*q/PACE; travel=(Z1-Z0)/v; START=6.6
T=round(START+placed[-1][0]*PACE+travel*.8,1)
kf=[]; N=56
for i in range(N+1):
    # sample evenly in 1/z so the fast foreground motion stays smooth
    s=1/Z0+(1/Z1-1/Z0)*i/N; z=1/s; t=(z-Z0)/v
    op=min(1,max(0,(Z1-z)/1.5))
    kf.append(f"{t/T*100:.3f}%{{opacity:{op:.2f};transform:matrix({s:.4f},0,calc(var(--x)*{s*s*q*1:.7f}),{K*s*s:.4f},calc({W/2}px*0 + {W/2} + var(--x)*{s:.4f}),{HOR+HH*s:.2f})}}".replace(f"calc({W/2}px*0 + {W/2} + ",f"calc({W/2} + "))
kf.append(f"{travel/T*100+.01:.3f}%,100%{{opacity:0;transform:matrix(.2,0,0,.05,{W/2},{HOR+100})}}")
glyphs={}; body=""
for p,(txt,z,mode) in placed:
    if mode=="c": words=[txt]; 
    else: words=txt
    sp=LF.adv(" ",z)
    if mode=="j" and len(words)>1 and (COL-sum(LF.w(w,z) for w in words))/(len(words)-1)<sp*3.2: sp=(COL-sum(LF.w(w,z) for w in words))/(len(words)-1)
    x=-LF.w(txt,z)/2 if mode=="c" else -COL/2
    b=""
    for w in words:
        for ch in w:
            a=LF.adv(ch,z)
            if ch!=" ":
                k=glyphs.setdefault(ch,f"g{len(glyphs)}"); sc=z/LF.u
                b+=f'<g style="--x:{x+a/2:.1f}"><use href="#{k}" transform="matrix({sc:.4f} 0 0 {-sc:.4f} {-a/2:.1f} 0)"/></g>'
            x+=a
        x+=sp
    body+=f'<g class="l" style="--d:{START+p*PACE:.2f}s">{b}</g>'
logo=lockup(cfg["name"].upper().split())
defs="".join(f'<path id="{k}" d="{LF.d(c)}"/>' for c,k in glyphs.items())
RED="#FF4438"; STEEL="#A9B4BF"
QUARRY=f"""<path d="M-34-4L-130 0L-34 4Z" fill="url(#ta)"/><path d="M-34-4L-50 0L-34 4Z" fill="#FFB347"/><path d="M-26-6L8-31L20-31L0-6ZM-26 6L8 31L20 31L0 6Z" fill="#CFC8B4"/><path d="M2-26.500L8-31L20-31L16.800-26.500ZM2 26.500L8 31L20 31L16.800 26.500Z" fill="#E8912D"/><path d="M50 0L22-6L-30-8L-36 0L-30 8L22 6Z" fill="#F1EDE0"/><path d="M50 0L22 6L-30 8L-36 0Z" fill="#B9B29E"/><path d="M26-3L10-4L6 0L10 4L26 3Z" fill="#26323D"/><path d="M-8-7.200V7.200M-14-7.400V7.400" stroke="#E8912D" stroke-width="3"/>"""
HUNTER=f"""<path d="M-22-4L-110 0L-22 4Z" fill="url(#tr)"/><path d="M-20-3L-36 0L-20 3Z" fill="{RED}"/><path d="M-18 0C-18-20 4-31 38-27C18-21 10-11 11 0C10 11 18 21 38 27C4 31-18 20-18 0Z" fill="#8D98A4" stroke="#D5DCE3" stroke-width="1.200"/><path d="M-18 0C-18 20 4 31 38 27C18 21 10 11 11 0Z" fill="#4E5863"/><path d="M-24-5L6-4L14 0L6 4L-24 5Z" fill="#2B333C" stroke="#8D98A4"/><path d="M0 0H10" stroke="{RED}" stroke-width="3"/>"""
chase_css=[]; chase=""; cid=0
def actor(art,frames,t0,t1):
    """frames: list of (time, x, y, angle, scale, opacity) in seconds on the shared loop"""
    global cid,chase
    un=[]
    for f in frames:
        a=f[3]
        if un:
            while a-un[-1][3]>180: a-=360
            while a-un[-1][3]<-180: a+=360
        un.append((*f[:3],a,*f[4:]))
    frames=un; cid+=1; f0,f1=frames[0],frames[-1]
    m=lambda f,o: f"opacity:{o};transform:translate({f[1]:.0f}px,{f[2]:.0f}px) rotate({f[3]:.1f}deg) scale({f[4] if isinstance(f[4],str) else round(f[4],2)})"
    k=f"0%,{f0[0]/T*100-.01:.3f}%{{{m(f0,0)}}}"+"".join(f"{f[0]/T*100:.3f}%{{{m(f,f[5])}}}" for f in frames)+f"{f1[0]/T*100+.01:.3f}%,100%{{{m(f1,0)}}}"
    chase_css.append(f"@keyframes a{cid}{{{k}}}"); chase+=f'<g class="a" style="animation-name:a{cid}">{art}</g>'
def run(t0,dur,path,size,lag,jump):
    """path(u)->(x,y), u in 0..1. Hunters follow the same line, late and slightly off it."""
    def at(u,off=0):
        x,y=path(u); x2,y2=path(u+.01); a=math.degrees(math.atan2(y2-y,x2-x)); r=math.radians(a)
        return x-math.sin(r)*off, y+math.cos(r)*off, a
    N=26; end=jump or 1
    hunters=[(lag,-34*size),(lag*1.55,40*size)]
    for n,(lg,off) in enumerate(hunters):
        fr=[]
        for i in range(N+1):
            u=i/N*(1+lg); o=off
            if jump and u-lg>jump-.08: o=off*(1+((u-lg-jump+.08)*9)**2)      # break off after the jump
            x,y,a=at(u-lg,o); fr.append((t0+u*dur,x,y,a,size*.95,1))
        actor(HUNTER,fr,0,0)
        # bolts: fired from the hunter toward where the courier was, so they miss
        for j in range(9):
            u=lg+.1+j*.075+n*.04
            if u>end-.04: break
            x,y,a=at(u-lg,off); tx_,ty_,_=at(u+.03,(-1)**(j+n)*26*size); ang=math.degrees(math.atan2(ty_-y,tx_-x)); r=math.radians(ang); L=760
            sx,sy=x+math.cos(r)*40*size,y+math.sin(r)*40*size
            actor(f'<path d="M0 0H38" stroke="{RED}" stroke-width="6" stroke-linecap="round" opacity=".45"/><path d="M2 0H36" stroke="#FFD9D2" stroke-width="2" stroke-linecap="round"/>',[(t0+u*dur,sx,sy,ang,size,1),(t0+u*dur+.62,sx+math.cos(r)*L,sy+math.sin(r)*L,ang,size,1)],0,0)
    fr=[]
    for i in range(N+1):
        u=i/N*end; x,y,a=at(u); fr.append((t0+u*dur,x,y,a,size,1))
    if jump:
        x,y,a=at(end); r=math.radians(a); tt=t0+end*dur
        actor('<path d="M0 0H1" stroke="#DDF1FF" stroke-width="3"/>',[(tt,x,y,a,"1,1",1),(tt+.16,x,y,a,"1100,1",1),(tt+.5,x+math.cos(r)*1000,y+math.sin(r)*1000,a,"200,.3",0)],0,0)
    actor(QUARRY,fr,0,0)
run(9.4,4.6,lambda u:(-80+u*1060,150+math.sin(u*7.5)*46-u*40),.95,.2,None)
run(29,5.2,lambda u:(1000-u*1100,120+u*190+math.sin(u*9)*34),1.25,.19,.74)
# a slab-sided capital ship drifting across the top of the sky
import random as _r; q_=_r.Random(3)
HL=1500
hull=f"M0-10H{HL}L{HL-60} 22H1290V34H1010L985 62H640L615 48H360V60H210V40H60L0 14Z"
pl="".join(f'M{x}-10V{y}' for x,y in((130,40),(290,60),(450,48),(560,48),(700,62),(830,62),(940,62),(1100,34),(1210,34),(1360,22)))
def row(x0,x1,y,n): return "".join(f'<path d="M{q_.randrange(x0,x1)} {y}h{q_.choice([2,2,3,7])}" stroke="{q_.choice(["#F3F6F8"]*7+[RED])}" stroke-width="1.6" opacity="{q_.uniform(.45,1):.1f}"/>' for _ in range(n))
blocks="".join(f'<path d="M{x} {y}h{w}v{h}h-{w}z" fill="#0B0F13" stroke="#3C464F" stroke-width=".8"/>' for x,y,w,h in((230,60,60,7),(310,60,26,4),(690,62,110,9),(830,62,40,5),(1040,34,90,8),(90,40,70,6)))
capital=f'<g class="cap"><path d="{hull}" fill="url(#hl)" stroke="#59656F"/><path d="{pl}M0 6H{HL-25}" fill="none" stroke="#0B0F13" stroke-width="1.5"/>{blocks}{row(40,1440,12,60)}{row(70,980,28,46)}{row(640,980,52,24)}{row(220,350,50,9)}</g>'
chase_css.append(f".a{{opacity:0;animation:{T}s linear infinite}}.cap{{animation:cap {T}s linear infinite}}@keyframes cap{{0%,{13/T*100:.1f}%{{transform:translate(-1520px,0)}}100%{{transform:translate(920px,0)}}}}")
pc=lambda s:f"{s/T*100:.2f}%"
i1="Not that long ago, on a laptop"; i2="not so far away...."
crawl=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(' '.join(paras))}">
<linearGradient id="ta"><stop stop-color="#FFB347" stop-opacity="0"/><stop offset="1" stop-color="#FFB347"/></linearGradient><linearGradient id="tr"><stop stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".9"/></linearGradient><linearGradient id="hl" x2="0" y2="1"><stop stop-color="#39424B"/><stop offset="1" stop-color="#12171C"/></linearGradient><style>{LF.face("S",500,i1+i2)}
.l>g{{opacity:0;animation:c {T}s linear var(--d) infinite both}}
@keyframes c{{{"".join(kf)}}}
.i{{font:500 42px S,sans-serif;fill:{ICE};opacity:0;animation:i {T}s linear infinite}}
@keyframes i{{0%{{opacity:0}}{pc(.5)},{pc(3)}{{opacity:1}}{pc(3.8)},100%{{opacity:0}}}}
.n{{opacity:0;animation:n {T}s cubic-bezier(.45,.05,.75,.6) infinite}}
@keyframes n{{0%,{pc(3.99)}{{opacity:0;transform:translate({W/2}px,250px) scale(1.35)}}{pc(4)}{{opacity:1;transform:translate({W/2}px,250px) scale(1.35)}}{pc(8)}{{opacity:1}}{pc(9.6)},100%{{opacity:0;transform:translate({W/2}px,215px) scale(.06)}}}}
{''.join(chase_css)}
@media(prefers-reduced-motion:reduce){{.l>g,.i,.a,.cap{{animation:none}}.cap{{transform:translate(-300px,0)}}.n{{animation:none;opacity:1;transform:translate({W/2}px,250px)}}}}
</style><defs>{defs}</defs><rect width="{W}" height="{H}" fill="{BG}"/>{stars(150,H,4)}{capital}
<g class="i"><text x="215" y="235">{i1}</text><text x="215" y="284">{i2}</text></g>
<g class="n" fill="{YEL}">{logo}</g>
<g fill="{YEL}">{body}</g>{chase}</svg>'''
open("crawl.svg","w").write(crawl)

# ---------- mission board: a wall console ----------
WALL="#A6ADAB"; LIT="#C6CCCA"; SEAM="#767E7C"; INK2="#0C1012"; SOFT="#1F2728"; SCR="#07090B"; PALE="#E9EEEE"; MUTE="#96A1A2"; RD="#B3160E"
out=[]; used={}; FN={"b":S5,"B":S7,"m":MI}
def tx(x,y,t,z,col,f="b",an="start"):
    used.setdefault(f,set()).update(t); out.append(f'<text class="{f}" x="{x:.0f}" y="{y:.0f}" font-size="{z}" fill="{col}"{"" if an=="start" else f" text-anchor={chr(34)}{an}{chr(34)}"}{f" stroke={chr(34)}{col}{chr(34)} stroke-width={chr(34)}.5{chr(34)}" if f=="m" else ""}>{escape(t)}</text>')
def fit(t,z,w,f="b"):
    if FN[f].w(t,z)<=w: return t
    while FN[f].w(t+"…",z)>w: t=t[:-1]
    return t.rstrip(" ,:;")+"…"
def cut(x,y,w,h,c): return f"M{x+c} {y}H{x+w-c}L{x+w} {y+c}V{y+h-c}L{x+w-c} {y+h}H{x+c}L{x} {y+h-c}V{y+c}Z"
def screen(x,y,w,h):
    """a screen sunk into the plate: milled lip, dark well, shadow falling in from the top edge, glass"""
    out.append(f'<path d="{cut(x-9,y-9,w+18,h+18,9)}" fill="url(#lip)"/><path d="{cut(x-9,y-9,w+18,h+18,9)}" fill="none" stroke="#5B6361"/><path d="{cut(x-2,y-2,w+4,h+4,5)}" fill="#020304"/>'
      f'<path d="{cut(x,y,w,h,4)}" fill="{SCR}"/><rect x="{x}" y="{y}" width="{w}" height="16" fill="url(#well)"/><path d="M{x+w*.56:.0f} {y}H{x+w*.8:.0f}L{x+w*.8-h*.7:.0f} {y+h}H{x+w*.56-h*.7:.0f}Z" fill="#fff" opacity=".028"/><path d="M{x+4} {y+h+1}H{x+w-4}" stroke="#E9EEEC" stroke-opacity=".55"/>')
def plate(x,y,w,h,c=16):
    """a raised metal plate: cast shadow, lit top edge, shaded bottom edge, brushed face"""
    p=cut(x,y,w,h,c); q=cut(x+3,y+3,w-6,h-6,c-1)
    return (f'<path d="{p}" transform="translate(0 7)" fill="#000" opacity=".75" filter="url(#sh)"/><path d="{p}" fill="url(#edge)"/><path d="{q}" fill="url(#face)"/><path d="{q}" fill="url(#brush)"/><path d="{q}" fill="url(#lamp)"/>'
      f'<path d="M{x+3} {y+h-c-2}V{y+c+2}L{x+c+2} {y+3}H{x+w-c-2}" fill="none" stroke="#F3F7F5" stroke-opacity=".8" stroke-width="1.3"/><path d="M{x+c+2} {y+h-3}H{x+w-c-2}L{x+w-3} {y+h-c-2}V{y+c+2}" fill="none" stroke="#3A4240" stroke-opacity=".75" stroke-width="1.3"/>')
M=40; SW=6; cx,cy,RR=204,202,156; os.makedirs("console",exist_ok=True)
for f in os.listdir("console"): os.remove("console/"+f)
g=lambda id,stops,x=0,y=1,extra="": f'<linearGradient id="{id}" x2="{x}" y2="{y}"{extra}>'+"".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in stops)+"</linearGradient>"
metal=(g("face",[(0,"#A7B0AD",1),(.4,"#949D9A",1),(1,"#7B8481",1)])+g("edge",[(0,"#CBD2D0",1),(.5,"#7B8381",1),(1,"#3B4341",1)])+g("lip",[(0,"#59615F",1),(.5,"#828A88",1),(1,"#CDD4D2",1)])
 +g("well",[(0,"#000",.95),(1,"#000",0)])+g("ring",[(0,"#DCE2E0",1),(.5,"#8A9290",1),(1,"#4E5654",1)],.6,1)+g("ring2",[(0,"#3F4745",1),(.5,"#7B8381",1),(1,"#C9D0CE",1)],.6,1)
 +f'<radialGradient id="dish" cx=".5" cy=".58" r=".55"><stop stop-color="#111A1E"/><stop offset=".8" stop-color="{SCR}"/><stop offset="1" stop-color="#000"/></radialGradient>'
 +f'<radialGradient id="lamp" gradientUnits="userSpaceOnUse" cx="{W*.36:.0f}" cy="-60" r="900"><stop stop-color="#fff" stop-opacity=".34"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#101615" stop-opacity=".2"/></radialGradient>'
 +f'<pattern id="brush" width="{W}" height="37" patternUnits="userSpaceOnUse">'+"".join(f'<path d="M0 {y+.5}H{W}" stroke="{_r.Random(y).choice(["#fff","#000"])}" stroke-opacity="{_r.Random(y+99).uniform(.01,.06):.3f}"/>' for y in range(37))+'</pattern>'
 +'<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feGaussianBlur stdDeviation="6"/></filter><filter id="gl" x="-100%" y="-50%" width="300%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>')
CSS=f"""
.b{{font-family:b,sans-serif}}.B{{font-family:B,sans-serif;font-weight:700}}.m{{font-family:m,sans-serif}}
.sw{{animation:s {SW}s linear infinite}}@keyframes s{{from{{transform:translate({cx}px,{cy}px) rotate(0)}}to{{transform:translate({cx}px,{cy}px) rotate(360deg)}}}}
.now{{animation:w 1.5s ease-in-out infinite alternate}}@keyframes w{{from{{opacity:.5}}to{{opacity:1}}}}
.p{{transform-box:fill-box;transform-origin:center;opacity:0;animation:p {SW}s ease-out infinite}}@keyframes p{{0%{{opacity:1;transform:scale(1)}}40%,100%{{opacity:0;transform:scale(3.4)}}}}
@media(prefers-reduced-motion:reduce){{.sw,.p,.now{{animation:none}}.sw{{transform:translate({cx}px,{cy}px) rotate(-60deg)}}}}"""
md=[]
def save(name,w,h_,plates,alt,href=None,pct=100):
    """write one piece of the console and add it to the README, linked if it has somewhere to go"""
    fonts="".join(FN[f].face(f,{"b":400,"B":700,"m":400}[f],"".join(sorted(t))) for f,t in used.items())
    open(f"console/{name}.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h_}" width="{w}" height="{h_}" role="img" aria-label="{escape(alt)}"><style>{fonts}{CSS}</style><defs>{metal}<linearGradient id="sg" gradientUnits="userSpaceOnUse" x1="{RR*.77:.0f}" y1="{-RR*.64:.0f}" x2="{RR}" y2="0"><stop stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".45"/></linearGradient></defs><rect width="{w}" height="{h_}" fill="#171C1F"/>{plates}{"".join(out)}</svg>')
    md.append(f'<a href="{href or "https://github.com/"+cfg["user"]}"><img src="console/{name}.svg" width="{pct}%" align="top" alt="{escape(alt)}"></a>'); out.clear(); used.clear()
# 1. header and light slits
tx(M,50,"Imperial surveillance",25,INK2,"m"); tx(W-M,50,"Subject: "+cfg["name"],18,INK2,"b","end")
# light slits: one per day, lit by that day's commits
days=[(now-timedelta(days=29-i)).date() for i in range(30)]
per={d:0 for d in days}
for r in R:
    for c_ in r["commits"]:
        d=D(c_["date"]).astimezone(now.tzinfo).date()
        if d in per: per[d]+=1
SY=78; SH=158; screen(M,SY,W-2*M,SH); mx=max(1,*per.values()); step=(W-2*M-48)/30
for i,d in enumerate(days):
    x=M+24+step*(i+.5)-5; n=per[d]; full=92; hh=0 if not n else max(12,full*math.sqrt(n/mx)); base=SY+20+full
    out.append(f'<rect x="{x:.1f}" y="{SY+20}" width="10" height="{full}" rx="5" fill="#1B2124"/>')
    if n: out.append(f'<rect x="{x-7:.1f}" y="{base-hh-7:.1f}" width="24" height="{hh+14:.1f}" rx="12" fill="{RED if i==29 else "#CFE6EC"}" opacity=".3" filter="url(#gl)"/>')
    if n: out.append(f'<rect class="{"now" if i==29 else ""}" x="{x:.1f}" y="{base-hh:.1f}" width="10" height="{hh:.1f}" rx="5" fill="{RED if i==29 else "#F4F8F8"}"/>')
fd=lambda d:f"{d.day} {d:%b}"
tx(M+24,SY+SH-16,fd(days[0]),15,MUTE); tx(W/2,SY+SH-16,f"{sum(per.values())} commits in 30 days, {max(per.values())} on {fd(max(per,key=per.get))}",16,PALE,"b","middle"); tx(W-M-24,SY+SH-16,"Today",15,RED,"b","end")
save("header",W,258,plate(10,10,W-20,244),f"Imperial surveillance: {sum(per.values())} commits in 30 days")
# radar
cx,cy,RR=204,202,156
out.append(f'<circle cx="{cx}" cy="{cy+6}" r="{RR+15}" fill="#000" opacity=".5" filter="url(#sh)"/><circle cx="{cx}" cy="{cy}" r="{RR+15}" fill="url(#ring)" stroke="#4B5351"/><circle cx="{cx}" cy="{cy}" r="{RR+8}" fill="url(#ring2)"/><circle cx="{cx}" cy="{cy}" r="{RR+4}" fill="#020304"/><circle cx="{cx}" cy="{cy}" r="{RR+2}" fill="url(#dish)"/>')
rad=lambda d: 34+(RR-34)*min(1,math.log1p(d)/math.log1p(365))
for d in(1,7,30,365): out.append(f'<circle cx="{cx}" cy="{cy}" r="{rad(d):.0f}" fill="none" stroke="#46525A"/>')
out.append(f'<g class="sw"><path d="M0 0L{RR} 0A{RR} {RR} 0 0 0 {RR*math.cos(-.7):.1f} {RR*math.sin(-.7):.1f}Z" fill="url(#sg)"/><path d="M0 0H{RR}" stroke="{RED}" stroke-width="2"/></g>')
for d,lab in((1,"1 day"),(7,"1 week"),(30,"1 month"),(365,"1 year")):
    y=cy+rad(d); w=S5.w(lab,13)+8
    if d==365: y-=8
    out.append(f'<rect x="{cx-w/2:.0f}" y="{y-8:.0f}" width="{w:.0f}" height="15" fill="{SCR}"/>'); tx(cx,y+4,lab,13,MUTE,"b","middle")
out.append(f'<path transform="translate({cx} {cy})" d="M0-13L4-2L13 7L4 5L0 10L-4 5L-13 7L-4-2Z" fill="{PALE}"/>')
SW=6
def blip(r,ang):
    a=math.radians(ang); rr=rad(r["days"]); x=cx+rr*math.cos(a); y=cy+rr*math.sin(a)
    if r["done"]: out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4" fill="{SCR}" stroke="{MUTE}" stroke-width="2"/>'); return
    out.append(f'<circle class="p" style="animation-delay:{(ang%360)/360*SW:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="6" fill="none" stroke="{YEL}" stroke-width="2"/><circle cx="{x:.0f}" cy="{y:.0f}" r="5.5" fill="{YEL}"/>')
    if rr>RR*.75: tx(x,y+(22 if math.sin(a)<0 else -13),r["title"],14,YEL,"b","middle")
    else: left=math.cos(a)<0; tx(x+(-11 if left else 11),y+5,r["title"],14,YEL,"b","end" if left else "start")
for i,r in enumerate(active[:5]): blip(r,[-32,158,38,-97,112][i])
for i,r in enumerate(done[:8]): blip(r,[8,62,122,200,318,335,140,222][i])
def clean(c):
    m=c["msg"]; t=c["repo"]["title"]; m=m[len(t):].strip() if m.startswith(t+" ") else m
    return m.split(": ",1)[1].capitalize() if ": " in m[:16] else m
allc=sorted([dict(c,repo=r) for r in R for c in r["commits"]],key=lambda c:D(c["date"]),reverse=True); cnt={}; feed=[]
for c in allc:
    n=c["repo"]["name"]
    if cnt.get(n,0)<2: cnt[n]=cnt.get(n,0)+1; feed.append(c)
    if len(feed)==5: break
FX=404; tx(FX,52,"Intercepted transmissions",20,INK2,"m"); FH=270; screen(FX,76,W-M-FX,FH)
for i,c in enumerate(feed):
    yy=108+i*50; d=(now.date()-D(c["date"]).astimezone(now.tzinfo).date()).days
    tx(FX+16,yy,fit(clean(c),15.5,W-M-FX-28),15.5,PALE); tx(FX+16,yy+20,c["repo"]["title"]+", "+ago(d),14,YEL if i==0 else MUTE)
tx(W-M,378,f"Last scan {now.day} {now:%b %Y}",14,SOFT,"b","end")
save("radar",W,404,plate(10,4,W-20,392),"Radar of recent work, with the latest commits")
def heading(t,name): tx(M-16,37,t,21,PALE,"m"); save(name,W,54,"",t)
def key(r,n,line,lit):
    """one repo, one plate, one link"""
    x0=10 if n%2==0 else 5; kw=435; kh=98
    tx(x0+26,46,fit(r["title"],23,300,"B"),23,INK2,"B"); tx(x0+26,73,fit(line,16,318),16,SOFT)
    screen(x0+kw-72,30,46,46); kx=x0+kw-49
    out.append(f'<path d="M{kx-6} 42L{kx+6} 53L{kx-6} 64" fill="none" stroke="{lit}" stroke-width="4" stroke-linecap="square"/>')
    save("repo-"+r["name"].lower(),450,110,plate(x0,4,kw,kh),f"{r['title']}: {line}",f"https://github.com/{cfg['user']}/{r['name']}",50)
def filler(n,name):
    if n%2:
        out.extend(f'<path d="M32 {y}H414" stroke="#161B1C" stroke-width="6" stroke-linecap="round"/><path d="M32 {y+4}H414" stroke="#D5DCDA" stroke-opacity=".55"/>' for y in(30,46,62,78))
        save(name,450,110,plate(5,4,435,98),"",None,50)
if active:
    heading("Active missions","active")
    for n,r in enumerate(active): key(r,n,"Last signal "+ago(r["days"])+(f", {r['note']}" if r["note"] else ""),YEL)
    filler(len(active),"vent-active")
if done:
    heading("Accomplished","accomplished")
    for n,r in enumerate(done): key(r,n,f"Finished, last commit {D(r['pushed']):%b %Y}",PALE)
    filler(len(done),"vent-done")
open("README.md","w").write(f'<a href="https://github.com/{cfg["user"]}"><img src="crawl.svg" width="100%" align="top" alt="{escape(" ".join(paras))}"></a>'+"".join(md)+"\n")
print("episode",len(R),"active",[r["title"] for r in active],"done",[r["title"] for r in done])
