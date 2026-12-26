#!/usr/bin/env python3
"""Builds every page of the site from destinations.py and itineraries.py.
Run:  python3 tools/build.py
Pictures: drop <name>.jpg in assets/photos and it is used on the next build.
  <destination>.jpg       cover, e.g. kerala.jpg
  <trip>.jpg              cover for one package, e.g. meghalaya.jpg
  <destination>-2.jpg ... extra gallery pictures
Videos: assets/video/hero.mp4 and assets/video/wild.mp4. credits.json holds photo credits."""
import sys, json,math,os,re,html,glob
from urllib.parse import quote
from destinations import I,D,WL
from itineraries import P,XY
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
e=html.escape
M='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
MF='January February March April May June July August September October November December'.split()
WA='https://wa.me/917843091499'
wa=lambda t:WA+'?text='+quote(t)
GROUPS=[('international','International',I),('domestic','India',D),('wildlife','Wildlife',WL)]
MOOD=dict(beach='Beach',family='Family',couple='Couples',culture='Culture',adventure='Adventure',nature='Nature',pilgrim='Pilgrimage',city='City')
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower().replace('’','')).strip('-')
def span(ms):
    if len(ms)==12: return 'All year'
    ms=sorted(ms); runs=[]
    for m in ms:
        if runs and runs[-1][-1]==m-1: runs[-1].append(m)
        else: runs.append([m])
    if len(runs)>1 and runs[0][0]==1 and runs[-1][-1]==12: runs=[runs[-1]+runs[0]]+runs[1:-1]
    return ', '.join(M[r[0]-1] if len(r)==1 else f'{M[r[0]-1]} to {M[r[-1]-1]}' for r in runs)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from photos import caption
from pages import PAGE
film=lambda k:os.path.exists(ROOT+f'assets/video/{k}.mp4')
have=lambda k:os.path.exists(ROOT+f'assets/photos/{k}.jpg')
def img(*keys):
    for k in keys:
        if have(k): return f'assets/photos/{k}.jpg'
    return f'assets/img/{keys[-1]}.svg'
def sm(p):
    q=p.replace('assets/photos/','assets/photos/small/')
    return q if os.path.exists(ROOT+q) else p
T=[]
for g,gn,l in GROUPS:
    for d in l:
        for i,p in enumerate(d[4]):
            mood,days=P[d[0]][i]; n=sum(x[1] for x in p[1]); s=slug(p[0])
            T.append(dict(s=s,name=p[0],g=g,gn=gn,d=d[0],dn=d[1],intro=d[2],months=d[3],stops=[(a.strip(),b) for a,b in p[1]],see=p[2],n=n,mood=mood.split(),days=[x.split('|') for x in days],img=img(s,f'{d[0]}-{i+1}' if i else d[0],d[0])))
assert len({t['s'] for t in T})==len(T)
BY={t['s']:t for t in T}
ND=lambda t:f"{t['n']} nights, {t['n']+1} days"
route=lambda t:' – '.join(a for a,_ in t['stops']) if len(t['stops'])>1 else t['stops'][0][0]
IC={
'wa':'<path d="M12 2a10 10 0 0 0-8.6 15.100L2 22l5-1.300A10 10 0 1 0 12 2Zm0 1.800a8.200 8.200 0 1 1-4.300 15.200l-.3-.2-2.900.8.8-2.800-.2-.3A8.200 8.200 0 0 1 12 3.800ZM8.500 7.300c-.2 0-.5.1-.7.300-.3.300-.9.900-.9 2.100s.9 2.500 1 2.600c.1.200 1.800 2.800 4.400 3.800 2.200.9 2.600.7 3.100.6.500 0 1.500-.6 1.700-1.200.2-.6.2-1.100.2-1.200-.1-.1-.3-.2-.5-.300l-1.700-.8c-.2-.1-.4-.1-.6.1l-.8 1c-.1.200-.3.200-.5.1-.3-.1-1.100-.4-2-1.200-.8-.7-1.300-1.500-1.400-1.800-.2-.2 0-.4.1-.5l.4-.5.300-.4v-.5l-.8-1.900c-.2-.4-.4-.4-.6-.4Z"/>',
'heart':'<path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M12 20s-7.500-4.600-7.500-10.200A4.300 4.300 0 0 1 12 7.200a4.300 4.300 0 0 1 7.500 2.600C19.500 15.400 12 20 12 20Z"/>',
'call':'<path d="M6.600 3.500 9 3l1.700 4.200-2 1.500a12 12 0 0 0 5.600 5.600l1.500-2L20 14l-.5 2.400a2.600 2.600 0 0 1-2.600 2.100A13 13 0 0 1 4.500 6.100a2.600 2.600 0 0 1 2.100-2.600Z"/>',
'mail':'<path fill="none" stroke="currentColor" stroke-width="1.8" d="M3.500 5.500h17v13h-17zM4 6l8 7 8-7"/>'}
ic=lambda k:f'<svg viewBox="0 0 24 24" aria-hidden="true">{IC[k]}</svg>'

# ---------- route map: coastline only, no political borders ----------
topo=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/land-50m.json'))
sc,tr=topo['transform']['scale'],topo['transform']['translate']
arcs=[]
for a in topo['arcs']:
    x=y=0;o=[]
    for dx,dy in a: x+=dx;y+=dy;o.append((x*sc[0]+tr[0],y*sc[1]+tr[1]))
    arcs.append(o)
rings=[]
for g in topo['objects']['land']['geometries']:
    for poly in ([g['arcs']] if g['type']=='Polygon' else g['arcs']):
        for r in poly:
            pts=[]
            for i in r: pts+=(arcs[i] if i>=0 else arcs[~i][::-1])
            rings.append((pts,min(p[0] for p in pts),max(p[0] for p in pts),min(p[1] for p in pts),max(p[1] for p in pts)))
def clip(pts,x0,x1,y0,y1):
    for ax,lim,keep in((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
        out=[]
        for i,b in enumerate(pts):
            a=pts[i-1]; ia=(a[ax]-lim)*keep>=0; ib=(b[ax]-lim)*keep>=0
            if ia!=ib:
                t=(lim-a[ax])/(b[ax]-a[ax]); out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            if ib: out.append(b)
        pts=out
        if not pts: return []
    return pts
def rmap(t):
    st=[(a,n,*XY[a]) for a,n in t['stops']]; W,H=720,460
    la=[s[2] for s in st]; lo=[s[3] for s in st]; cy=(min(la)+max(la))/2; cx=(min(lo)+max(lo))/2; k=math.cos(math.radians(cy))
    sp=max((max(lo)-min(lo))*k/(W*.56),(max(la)-min(la))/(H*.56),1.100/H if len(st)>1 else 5/H)
    X=lambda v:(v-cx)*k/sp+W/2; Y=lambda v:H/2-(v-cy)/sp
    b=(cx-W*.55*sp/k,cx+W*.55*sp/k,cy-H*.55*sp,cy+H*.55*sp)
    land=''
    for pts,a0,a1,b0,b1 in rings:
        if a1<b[0] or a0>b[1] or b1<b[2] or b0>b[3]: continue
        q=clip(pts,*b); last=None; o=[]
        for p in q:
            z=(round(X(p[0]),1),round(Y(p[1]),1))
            if last is None or abs(z[0]-last[0])+abs(z[1]-last[1])>1.2: o.append(z); last=z
        if len(o)>2: land+='M'+'L'.join(f'{x:g} {y:g}' for x,y in o)+'Z'
    pt=[(X(s[3]),Y(s[2])) for s in st]
    path=f'M{pt[0][0]:.0f} {pt[0][1]:.0f}'
    for (ax,ay),(bx,by) in zip(pt,pt[1:]):
        mx,my=(ax+bx)/2-(by-ay)*.16,(ay+by)/2+(bx-ax)*.16; path+=f'Q{mx:.0f} {my:.0f} {bx:.0f} {by:.0f}'
    seen={};lab='';boxes=[]
    for i,((a,n,_,_),(x,y)) in enumerate(zip(st,pt)): seen.setdefault(a,[x,y,0])[2]+=n
    for a,(x,y,n) in seen.items():
        w=len(a)*9.6+8; best=None
        for dx,dy,an in((14,5,'start'),(-14,5,'end'),(0,-17,'middle'),(0,29,'middle'),(14,-14,'start'),(-14,-14,'end'),(14,24,'start'),(-14,24,'end')):
            x0=x+dx-(0 if an=='start' else w if an=='end' else w/2); bx=(x0,y+dy-15,x0+w,y+dy+5)
            c=sum(max(0,min(bx[2],o[2])-max(bx[0],o[0]))*max(0,min(bx[3],o[3])-max(bx[1],o[1])) for o in boxes)+(1e4 if bx[0]<4 or bx[2]>W-4 or bx[1]<4 or bx[3]>H-30 else 0)
            c+=sum(60 for q in pt if bx[0]-8<q[0]<bx[2]+8 and bx[1]-8<q[1]<bx[3]+8 and (q[0],q[1])!=(x,y))
            if best is None or c<best[0]-1: best=(c,dx,dy,an,bx)
        _,dx,dy,an,bx=best; boxes.append(bx)
        lab+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7"/><text x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{an}">{e(a)}</text>'
    km=sp*111.2*110; nice=min((v for v in(5,10,20,50,100,200,500,1000,2000)),key=lambda v:abs(v-km)); L=nice/(sp*111.2)
    return f'<svg class="map" viewBox="0 0 {W} {H}" role="img" aria-label="Map of the route: {e(route(t))}"><rect class="sea" width="{W}" height="{H}"/><path class="land" d="{land}"/><path class="way" pathLength="1" d="{path}"/>{lab}<path class="bar" d="M24 {H-20}v-6M24 {H-20}h{L:.0f}v-6"/><text class="km" x="{24+L+8:.0f}" y="{H-17}">{nice} km</text></svg>'

# ---------- shared pieces ----------
def head(title,desc,b='',page='',cls=''):
    menu=''
    for g,gn,l in GROUPS:
        feat=dict(international='azerbaijan-georgia',domestic='kashmir',wildlife='bandhavgarh')[g]; f=next(t for t in T if t['d']==feat)
        menu+=f'''<li><a href="{b}{g}.html"{' aria-current="page"' if page==g else ''}>{gn}</a>
      <div class="mega"><div class="wrap"><ul>{''.join(f'<li><a href="{b}{g}.html#{d[0]}">{e(d[1])}</a></li>' for d in l)}</ul><a class="shot" href="{b}trips/{f['s']}.html"><img src="{b}{sm(f['img'])}" alt="" loading="lazy"><b>{e(f['name'])}</b><span>{ND(f)}</span></a></div></div></li>'''
    return f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta name="theme-color" content="#06382f">
<link rel="icon" href="{b}assets/img/pin.svg" type="image/svg+xml">
<link rel="stylesheet" href="{b}assets/style.css">
</head>
<body class="{cls}" data-base="{b}">
<a class="skip" href="#main">Skip to content</a>
<div class="bar"><div class="wrap"><p>Planning holidays since 2006</p><p><a href="tel:+917843091499">{ic('call')}78430 91499</a><a href="tel:+919309728074">93097 28074</a><a href="mailto:info@otoursandtravels.com">{ic('mail')}info@otoursandtravels.com</a></p></div></div>
<header class="top"><div class="wrap">
  <a class="logo" href="{b}index.html"><img src="{b}assets/img/logo.svg" width="417" height="168" alt="O’Tours &amp; Travels, since 2006"></a>
  <button class="burger" type="button" aria-expanded="false" aria-controls="nav"><i></i><span class="vh">Menu</span></button>
  <nav id="nav" aria-label="Main"><ul>{menu}<li><a href="{b}packages.html"{' aria-current="page"' if page=='packages' else ''}>All trips</a></li><li><a href="{b}index.html#match">Trip matcher</a></li><li><a href="#contact">Contact</a></li></ul></nav>
  <button class="listbtn" type="button" data-open-list>{ic('heart')}<span class="vh">Shortlist</span><b data-count hidden></b></button>
  <a class="btn" href="{b}index.html#plan">Plan my trip</a>
</div></header>
<main id="main">
'''
def foot(b=''):
    cols=''.join(f'<nav aria-label="{gn}"><h2><a href="{b}{g}.html">{gn}</a></h2><ul>'+''.join(f'<li><a href="{b}{g}.html#{d[0]}">{e(d[1])}</a></li>' for d in l)+'</ul></nav>' for g,gn,l in GROUPS)
    cr=f'<a href="{b}credits.html">Photo credits</a>' if os.path.exists(ROOT+'assets/photos/credits.json') else ''
    return f'''</main>
<footer id="contact">
  <div class="wrap callout"><h2>Talk to the people who’ll plan it.</h2><p><a class="btn mint" href="{wa("Hello O'Tours & Travels, I would like to plan a trip.")}">{ic('wa')}WhatsApp 78430 91499</a><a class="btn line" href="tel:+917843091499">{ic('call')}Call us</a></p></div>
  <div class="wrap cols">
    <div class="who"><img src="{b}assets/img/logo-light.svg" width="417" height="168" alt="O’Tours &amp; Travels, since 2006" loading="lazy">
      <dl><dt>Phone</dt><dd><a href="tel:+917843091499">+91 78430 91499</a><a href="tel:+919309728074">+91 93097 28074</a></dd><dt>Email</dt><dd><a href="mailto:info@otoursandtravels.com">info@otoursandtravels.com</a><a href="mailto:otoursandtravels@gmail.com">otoursandtravels@gmail.com</a></dd></dl></div>
    {cols}
  </div>
  <div class="wrap fine"><p>© 2006–2026 O’Tours &amp; Travels</p><p>Routes are suggestions. Price, hotels and inclusions are confirmed in your written quote. {cr}</p></div>
</footer>
<a class="float" href="{wa("Hello O'Tours & Travels, I have a question about a trip.")}">{ic('wa')}<span class="vh">Chat on WhatsApp</span></a>
<dialog id="list" aria-labelledby="list-h"><header><h2 id="list-h">Your shortlist</h2><button type="button" data-close>Close</button></header><div id="list-body"></div></dialog>
<script src="{b}assets/trips.js"></script>
<script src="{b}assets/site.js"></script>
</body>
</html>
'''
save=lambda t:f'<button class="heart" type="button" data-save="{t["s"]}" aria-pressed="false">{ic("heart")}<span class="vh">Shortlist {e(t["name"])}</span></button>'
def tile(t,b='',cls=''):
    return f'''<article class="tile {cls}" data-g="{t['g']}" data-d="{t['d']}" data-n="{t['n']}" data-m="{' '.join(map(str,t['months']))}" data-mood="{' '.join(t['mood'])}"><a href="{b}trips/{t['s']}.html"><img src="{b}{sm(t['img'])}" alt="{e(t['dn'])}" loading="lazy"><div><h3>{e(t['name'])}</h3><p>{ND(t)}</p><p class="via">{e(route(t))}</p></div></a>{save(t)}</article>'''
def video(name,poster,b=''):
    f=ROOT+f'assets/video/{name}.mp4'
    small=f'<source src="{b}assets/video/{name}-small.mp4" type="video/mp4" media="(max-width:700px)">' if film(name+'-small') else ''
    return (f'<video autoplay muted loop playsinline poster="{b}{poster}" data-film>{small}<source src="{b}assets/video/{name}.mp4" type="video/mp4"></video><button class="pause" type="button" data-pause>Pause film</button>' if os.path.exists(f) else f'<img src="{b}{poster}" alt="">')
def write(f,s):
    os.makedirs(os.path.dirname(ROOT+f) or '.',exist_ok=True); open(ROOT+f,'w',encoding='utf8').write(s)
# rhythm of tile widths out of 12 columns
RH=['w7 tall','w5 tall','w4','w4','w4','w5 tall','w7 tall','w4','w4','w4']
def mosaic(ts):
    c=[]
    n=len(ts); 
    for i in range(n): c.append(RH[i%10])
    k=n%10
    if k in(1,6): c[-1]='w12 tall'
    if k in(3,8): c[-1]='w12 tall'
    if k in(4,9): c[-2]=c[-1]='w6'
    return ''.join(tile(t,'',x) for t,x in zip(ts,c))
def filters():
    return f'''<form class="filters" id="filters"><div class="wrap">
  <div class="chips" role="group" aria-label="Kind of trip">{''.join(f'<label><input type="checkbox" name="mood" value="{k}"><span>{v}</span></label>' for k,v in MOOD.items())}</div>
  <label class="sel">Month<select id="q-m"><option value="">Any</option>{''.join(f'<option value="{i+1}">{m}</option>' for i,m in enumerate(MF))}</select></label>
  <label class="sel">Length<select id="q-n"><option value="">Any</option><option value="2-3">2 to 3 nights</option><option value="4-5">4 to 5 nights</option><option value="6-9">6 nights or more</option></select></label>
  <p id="q-c" role="status"></p><button type="reset">Clear</button></div></form>'''
FILM={'international':'maldives','domestic':'leh-ladakh','wildlife':'wild'}
HERO={'international':('maldives-2','The world, one good route at a time','Islands, old cities and two pairs of countries joined into single trips.'),
'domestic':('leh-ladakh','India, from the high lakes to land’s end','Mountains, deserts, backwaters and temple roads.'),
'wildlife':('ranthambore','Into the forest, before sunrise','Six reserves, planned around the right zone and the right season.'),
'packages':('thailand-2','Find the trip that fits','Filter by mood, month and how long you can get away.')}
for g,(d,h,sub) in HERO.items():
    ts=[t for t in T if g in('packages',t['g'])]
    o=head(dict(international='International tours',domestic='India tours',wildlife='Wildlife tours',packages='All trips')[g]+' | O’Tours & Travels',sub,'',g,'over')
    o+=f'<section class="cover short{" high" if g=="wildlife" else ""}">'+video(FILM.get(g,'-'),img(d))+f'<div class="wrap"><h1>{h}</h1><p>{sub}</p></div></section>\n{filters()}\n<section class="wrap mosaic" id="grid">'
    # one anchor per destination so menus can jump straight to it
    first=set(); m=mosaic(ts)
    def anc(x):
        k=x[1]
        if k in first: return x[0]
        first.add(k); return x[0].replace('<article ',f'<article id="{k}" ',1)
    o+=re.sub(r'<article class="tile [^"]*" data-g="\w+" data-d="([\w-]+)"',anc,m)
    o+='</section>\n<p class="wrap none" id="none" hidden>Nothing matches all of that. Clear a filter, or <a href="index.html#plan">tell us what you have in mind</a>.</p>\n'
    if g=='wildlife': o+='<section class="wrap note"><h2>Before you pick dates</h2><p>Core zones in most tiger reserves close for the monsoon, roughly July to September. Safari permits are limited, so weekends and holidays need early booking. Rafting at Dandeli depends on water released from the dam. Wildlife photographs show the animals you hope to see, and were not all taken in the reserve they sit beside.</p></section>\n'
    write(g+'.html',o+foot())

# ---------- trip pages ----------
assert not set(PAGE)-{t['s'] for t in T}
INC=['Hotels or resorts for every night','Breakfast each day','Airport or station transfers','Sightseeing as described']
OUT=['Flights and train fares','Visa fees, where needed','Travel insurance','Personal expenses and tips']
for t in T:
    b='../'; dest=t['d']
    line,pics=PAGE.get(t['s'],(t['intro'],None)); t['intro']=line
    gal=[k for k in ([dest if n==1 else f'{dest}-{n}' for n in pics] if pics is not None else [f'{dest}-{i}' for i in range(2,9)]) if have(k)][:6]
    rel=[x for x in T if x['d']==dest and x is not t]; rel+=sorted((x for x in T if x['d']!=dest and x not in rel),key=lambda x:-(len(set(x['mood'])&set(t['mood']))*2+(x['g']==t['g'])*2-abs(x['n']-t['n'])*.5))
    rel=rel[:3]
    o=head(f"{t['name']}, {t['n']}N/{t['n']+1}D | O’Tours & Travels",f"{t['name']}: {ND(t)} in {t['dn']}. {', '.join(t['see'])}.",b,t['g'],'over')
    o+=f'''<section class="cover trip">{video(next((k for k in (t['s'],dest) if film(k)),'-'),t['img'],b)}<div class="wrap"><p class="crumb"><a href="{b}{t['g']}.html">{t['gn']}</a> / <a href="{b}{t['g']}.html#{dest}">{e(t['dn'])}</a></p><h1>{e(t['name'])}</h1><p>{e(t['intro'])}</p></div></section>
<div class="wrap facts"><dl><div><dt>Length</dt><dd>{ND(t)}</dd></div><div><dt>Best time</dt><dd>{span(t['months'])}</dd></div><div><dt>Good for</dt><dd>{', '.join(MOOD[m] for m in t['mood'])}</dd></div><div><dt>Price</dt><dd>On request, for your dates</dd></div></dl></div>
<div class="wrap body">
  <div>
    <section><h2>What you’ll do</h2><ul class="see">{''.join(f'<li>{e(s)}</li>' for s in t['see'])}</ul></section>
    <section><h2>The route</h2>{rmap(t) if dest!='maldives' else ''}<ol class="route">{''.join(f'<li style="--n:{n}"><b>{e(a)}</b> <span>{n} night{"s" if n>1 else ""}</span></li>' for a,n in t['stops'])}</ol></section>
    <section><h2>Day by day</h2><ol class="days">{''.join(f'<li><b>Day {i+1}</b><div><h3>{e(a)}</h3><p>{e(c)}</p></div></li>' for i,(a,c) in enumerate(t['days']))}</ol></section>
    {'<section><h2>In pictures</h2><div class="gal n'+str(len(gal))+'">'+''.join(f'<button type="button" data-zoom="{b}assets/photos/{k}.jpg"><img src="{b}{sm(f'assets/photos/{k}.jpg')}" alt="{e(caption(k))}" loading="lazy"><span>{e(caption(k))}</span></button>' for k in gal)+'</div></section>' if gal else ''}
    <section class="inc"><div><h2>Usually included</h2><ul>{''.join(f'<li>{x}</li>' for x in INC)}</ul></div><div><h2>Quoted separately</h2><ul>{''.join(f'<li>{x}</li>' for x in OUT)}</ul></div></section>
  </div>
  <aside><form class="ask" data-trip="{t['s']}"><h2>Get a price</h2>
    <label for="a-m">Travel month<select id="a-m"><option>Not sure yet</option>{''.join(f'<option value="{m}">{m}{" (good time)" if i+1 in t["months"] else ""}</option>' for i,m in enumerate(MF))}</select></label>
    <div><label for="a-a">Adults<input id="a-a" type="number" min="1" max="60" value="2" inputmode="numeric"></label><label for="a-k">Children<input id="a-k" type="number" min="0" max="40" value="0" inputmode="numeric"></label></div>
    <label for="a-h">Hotels<select id="a-h"><option>Comfortable (3 star)</option><option>Premium (4 star)</option><option>Luxury (5 star)</option></select></label>
    <a class="btn" data-go href="{wa(f"Hello O'Tours & Travels, please send me a price for {t['name']} ({t['n']}N/{t['n']+1}D).")}">{ic('wa')}Ask on WhatsApp</a>
    <button type="button" class="btn ghost" data-save="{t['s']}" data-text aria-pressed="false">Add to shortlist</button>
    <p>Or call <a href="tel:+917843091499">78430 91499</a></p></form></aside>
</div>
<section class="wrap more"><h2>You might also like</h2><div class="mosaic">{''.join(tile(x,b,'w4') for x in rel)}</div></section>
'''
    write(f"trips/{t['s']}.html",o+foot(b))

# ---------- home ----------
SIG=['azerbaijan-and-georgia-together','kashmir-valley','maldives-island-stay','bhutan-valleys','hills-and-backwaters','mauritius-and-madagascar-together','madurai-to-trivandrum']
order='maldives rajasthan vietnam bali leh-ladakh dubai kerala kashmir thailand mauritius-madagascar temple-tour sikkim philippines uttarakhand azerbaijan-georgia bhutan singapore sri-lanka north-east karnataka kanha sikkim-darjeeling bandhavgarh ranthambore kali-dandeli bastar pench'.split()
AD={d[0]:(g,d) for g,_,l in GROUPS for d in l}
rail=''.join(f'<li class="{" ".join("m"+str(m) for m in AD[k][1][3])}"><a href="{AD[k][0]}.html#{k}"><img src="{sm(img(k))}" alt="" loading="lazy"><b>{e(AD[k][1][1])}</b></a></li>' for k in order)
opt=''.join(f'<optgroup label="{gn}">'+''.join(f'<option value="{d[0]}">{e(d[1])}</option>' for d in l)+'</optgroup>' for g,gn,l in GROUPS)
mo=''.join(f'<option value="{i+1}">{m}</option>' for i,m in enumerate(MF))
q=lambda n,o:''.join(f'<label><input type="radio" name="{n}" value="{v}"><span>{t}</span></label>' for v,t in o)
ld=json.dumps({"@context":"https://schema.org","@type":"TravelAgency","name":"O'Tours & Travels","foundingDate":"2006","telephone":["+917843091499","+919309728074"],"email":"info@otoursandtravels.com"})
o=head('O’Tours & Travels | Holidays planned since 2006','International, India and wildlife tours planned by O’Tours & Travels since 2006. Day-by-day routes, and a price on WhatsApp.','','index','over').replace('</head>',f'<script type="application/ld+json">{ld}</script>\n</head>')
o+=f'''<section class="cover hero">{video('hero',img('hero','kashmir'))}
  <div class="wrap"><h1>Go somewhere you’ll keep talking about.</h1><p>Holidays across India and abroad, planned by O’Tours &amp; Travels since 2006.</p>
  <form class="find" id="find" action="packages.html"><label for="s-d">Where<select id="s-d"><option value="">Anywhere</option>{opt}</select></label><label for="s-m">When<select id="s-m"><option value="">Any month</option>{mo}</select></label><label for="s-n">How long<select id="s-n"><option value="">Any length</option><option value="2-3">2 to 3 nights</option><option value="4-5">4 to 5 nights</option><option value="6-9">6 nights or more</option></select></label><button class="btn mint">Find trips</button></form></div>
</section>

<section class="sig"><div class="wrap split"><h2>Trips we’d book for ourselves</h2><p>Each one is a full plan with a map and a day-by-day route. Open one and make it yours.</p></div>
<div class="wrap bento">{''.join(tile(BY[s],'','b'+str(i+1)) for i,s in enumerate(SIG))}</div></section>

<section class="when"><div class="wrap split"><h2>Where to go in <span id="when-m">January</span></h2><p>Pick a month to see where the weather is on your side.</p></div>
  <fieldset class="wrap months"><legend class="vh">Month of travel</legend>{''.join(f'<label><input type="radio" name="month" id="m{i+1}" value="{MF[i]}"{" checked" if i==0 else ""}><span>{m}</span></label>' for i,m in enumerate(M))}</fieldset>
  <ul class="rail" id="rail" tabindex="0" aria-label="Destinations in season">{rail}</ul>
  <div class="wrap arrows"><button type="button" data-rail="-1" aria-label="Previous destinations">←</button><button type="button" data-rail="1" aria-label="More destinations">→</button></div></section>

<section class="cover wild">{video('wild',img('bandhavgarh'))}<div class="wrap"><h2>Nobody can promise you a tiger.</h2><p>The right zone, the right season and enough safaris improve your chances. That part we can plan.</p><a class="btn mint" href="wildlife.html">See the six reserves</a></div></section>

<section class="match" id="match"><div class="wrap"><div><h2>Three taps to a shortlist</h2><p>Tell the matcher who’s going, what you want from the days and how long you have.</p></div>
  <form id="matcher"><fieldset><legend>Who’s going?</legend>{q('who',[('couple','Two of us'),('family','Family with children'),('any','Friends or solo')])}</fieldset><fieldset><legend>What do you want most?</legend>{q('want',[('beach','Sea and sand'),('nature','Mountains and forest'),('culture','History and food'),('adventure','Something active'),('pilgrim','A pilgrimage')])}</fieldset><fieldset><legend>How long?</legend>{q('len',[('3','A long weekend'),('5','Under a week'),('7','A week or more')])}</fieldset></form>
  <div id="matches" aria-live="polite"><p>Your three trips will appear here.</p></div></div></section>

<section class="wrap how"><h2>How a trip comes together</h2><ol><li><h3>You tell us the basics</h3><p>Place, month, who’s coming. “Somewhere cool in May” is enough.</p></li><li><h3>We send a route and a price</h3><p>Day by day, in writing, with hotels and inclusions listed. Change it until it fits.</p></li><li><h3>You travel, we stay reachable</h3><p>The numbers you booked with are the numbers you call from the road.</p></li></ol></section>

<section class="plan" id="plan"><img src="{img('plan','kerala')}" alt="" loading="lazy"><div class="wrap"><div class="card"><h2>Plan it in one message</h2><p>Fill in what you know. We write the WhatsApp message, you press send.</p>
  <form id="planner"><label class="full" for="f-place">Where<select id="f-place"><option value="">Not sure yet</option>{opt}</select></label><label for="f-month">When<select id="f-month"><option value="">Any month</option>{mo}</select></label><label for="f-nights">Nights<input id="f-nights" type="number" min="1" max="30" value="5" inputmode="numeric"></label><label for="f-adults">Adults<input id="f-adults" type="number" min="1" max="60" value="2" inputmode="numeric"></label><label for="f-kids">Children<input id="f-kids" type="number" min="0" max="40" value="0" inputmode="numeric"></label><label class="full" for="f-note">Anything else<input id="f-note" maxlength="200" placeholder="Honeymoon, vegetarian food, slow pace"></label></form>
  <p id="msg"></p><a class="btn" id="send" href="{wa("Hello O'Tours & Travels, I'd like to plan a trip.")}">{ic('wa')}Open in WhatsApp</a></div></div></section>

<section class="wrap faq"><h2>Good to know</h2><div>
<details open><summary>Why are there no prices on the site?</summary><p>Fares and hotel rates move with your dates and group size, so we quote for your actual trip.</p></details>
<details><summary>Can I change a trip?</summary><p>Yes. Add a night, drop a stop or swap a city. The routes here are starting points.</p></details>
<details><summary>Can I join two destinations?</summary><p>Often, yes. Ranthambore fits with Jaipur, and Pench with Kanha. Shortlist both and send them together.</p></details>
<details><summary>What does “best time” mean?</summary><p>The months with the most dependable weather or, for wildlife, when parks are open. You can usually travel outside them, and we’ll tell you what to expect.</p></details></div></section>
'''
write('index.html',o+foot())
if os.path.exists(ROOT+'assets/photos/credits.json'):
    c=json.load(open(ROOT+'assets/photos/credits.json'))
    write('credits.html',head('Photo credits | O’Tours & Travels','Photographers and licences.')+'<section class="wrap credits"><h1>Photo credits</h1><p>Thank you to the photographers. Pictures have been cropped and resized.</p><ul>'+''.join(f'<li><a href="{e(x["url"])}">{e(x["title"])}</a>, {e(x["by"])}, {e(x["licence"])}</li>' for x in c)+'</ul></section>'+foot())
write('assets/trips.js','const TRIPS='+json.dumps([dict(s=t['s'],name=t['name'],d=t['dn'],g=t['g'],n=t['n'],m=t['months'],best=span(t['months']),mood=t['mood'],moods=', '.join(MOOD[m] for m in t['mood']),route=route(t),see=t['see'],img=sm(t['img'])) for t in T],ensure_ascii=False,indent=0)+';\n')
print(len(T),'trips;',sum(t['img'].endswith('jpg') for t in T),'with photos')
