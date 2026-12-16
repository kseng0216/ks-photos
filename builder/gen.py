#!/usr/bin/env python3
"""Build the static KS Lelong site (kslelong.pages.dev) from builder/data/*.json.
Usage: python3 builder/gen.py [output dir, default ../site]   env KS_TODAY=YYYY-MM-DD to override today."""
import json, os, re, shutil, sys, html, datetime, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'site')
BASE = 'https://kslelong.pages.dev'
MYT = datetime.timezone(datetime.timedelta(hours=8))
TODAY = os.environ.get('KS_TODAY') or datetime.datetime.now(MYT).date().isoformat()
NOINDEX = os.environ.get('KS_NOINDEX') == '1'
PHONE = '60129035253'
STATES = {'swk': ('Sarawak', '砂拉越'), 'sbh': ('Sabah', '沙巴')}
CAT = {'landed': ('House', '有地房屋'), 'apt': ('Apartment / Condo', '公寓'), 'com': ('Commercial', '商业'), 'land': ('Land', '地段')}
TYPE_ZH = [('semi', '半独立式'), ('detached', '独立式'), ('bungalow', '独立洋房'), ('terrace', '排屋'), ('link', '排屋'),
           ('town', '城市屋'), ('condo', '公寓'), ('apartment', '公寓'), ('flat', '组屋'), ('soho', 'SOHO'), ('shop', '店屋'),
           ('retail', '商场单位'), ('office', '办公室'), ('land', '地段'), ('commercial', '商业产业'), ('factory', '工厂')]
WD = '一二三四五六日'

e = lambda s: html.escape(str(s if s is not None else ''), quote=True)

def zh_type(t):
    tl = (t or '').lower()
    return next((v for k, v in TYPE_ZH if k in tl), '产业')

def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', (s or '').lower()).strip('-')[:60].strip('-')

SKIPP = re.compile(r'^(unit|lot|level|tingkat|block|blok|blk|floor|ground|first|second|third|\d+(st|nd|rd|th)\b|phase|fasa|type|parcel|sublot|no\.?|nt\.?|mdld|developer|house|precinct|mile|off\b|\d)', re.I)
P1 = re.compile(r'(residen|apartment|condo|heights?|city|walk|garden|park|villa|court|square|plaza|centre|center|suites?|avenue|place|mall|commercial|point|hub|metro|vista|indah|utama|prime|taipan|riverson|sutera|ujana|maya)', re.I)
P2 = re.compile(r'(taman|desa|bandar|kampung|kg\.|rpr|estate)', re.I)
P3 = re.compile(r'(jalan|jln)', re.I)
P4 = re.compile(r'(lorong|lrg)', re.I)

def name_of(r):
    a = re.sub(r'\([^)]*\)?', '', r.get('a') or '')
    parts = [re.sub(r'^off\s+', '', p.strip(' .'), flags=re.I) for p in a.split(',') if p.strip(' .')]
    town = (r.get('t') or '').lower()
    cand = [p for p in parts if not SKIPP.match(p) and not re.search(r'\b\d{5}\b|sarawak|sabah', p, re.I) and p.lower() != town]
    for pat in (P1, P2, P3, P4):
        for p in cand:
            if pat.search(p):
                return re.sub(r'^off\s+', '', re.sub(r'\s+', ' ', p), flags=re.I)[:60]
    if cand:
        return cand[0][:60]
    return (f"{r.get('ty') or 'Property'} @ {r['gl']}" if r.get('gl') else (r.get('ty') or 'Property'))[:60]

def rm(v):
    try:
        return 'RM{:,.0f}'.format(float(v))
    except (TypeError, ValueError):
        return '—'

def rm_short(v):
    v = float(v or 0)
    return f'RM{v/1e6:.2f}M'.replace('.00M', 'M') if v >= 1e6 else f'RM{v/1e3:.0f}K'

def dinfo(d):
    if not d:
        return 'Date TBC', '日期待定', None
    dt = datetime.date.fromisoformat(d)
    return dt.strftime('%a, %d %b %Y'), f'{dt.month}月{dt.day}日（星期{WD[dt.weekday()]}）', (dt - datetime.date.fromisoformat(TODAY)).days

def left_badge(days):
    if days is None:
        return ''
    if days == 0:
        return '<span class="due hot">Today · 今天</span>'
    if days <= 7:
        return f'<span class="due hot">{days} day{"s" if days > 1 else ""} left · 剩{days}天</span>'
    return f'<span class="due">{days} days · {days}天后</span>'

def wa(text):
    return f'https://wa.me/{PHONE}?text=' + urllib.parse.quote(text)

WA_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.9s.7-2.1 1-2.4c.3-.3.6-.3.8-.3h.6c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1c.2-.3.4-.2.6-.1l2 1c.3.1.5.2.5.3.1.2.1.7-.1 1.3Z"/></svg>'

CSS = """
:root{--navy:#1b2552;--navy2:#26336e;--gold:#f5c518;--red:#d0202a;--ink:#1b2033;--mute:#646a82;--bg:#f3f4f8;--line:#e4e6ef}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Inter,system-ui,-apple-system,'Segoe UI',Roboto,'PingFang SC','Noto Sans SC',sans-serif;background:var(--bg);color:var(--ink);line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:inherit}img{max-width:100%;display:block}.w{max-width:1120px;margin:auto;padding:0 16px}
.top{background:var(--navy);color:#fff;position:sticky;top:0;z-index:20;box-shadow:0 2px 10px rgba(0,0,0,.18)}
.top .w{display:flex;align-items:center;gap:12px;height:62px}.top img{height:44px;width:auto}.brand{text-decoration:none;display:flex;align-items:center;gap:10px}
.brand b{font-size:17px;letter-spacing:.2px}.brand b span{color:var(--gold)}.nav{margin-left:auto;display:flex;gap:6px}
.nav a{font-size:13px;text-decoration:none;padding:6px 10px;border-radius:8px;color:#d9ddf0}.nav a.on,.nav a:hover{background:var(--navy2);color:#fff}
@media(max-width:560px){.brand b{display:none}}
.hero{background:linear-gradient(135deg,var(--navy) 0%,#2c3c85 100%);color:#fff;padding:34px 0 30px}
.hero h1{font-size:clamp(24px,4.4vw,38px);line-height:1.2;margin:0 0 8px}.hero h1 em{font-style:normal;color:var(--gold)}
.hero p{margin:0 0 18px;color:#d5daf0;max-width:720px}.stats{display:flex;gap:22px;flex-wrap:wrap;margin:18px 0 0}
.stats div{font-size:13px;color:#c3c9e6}.stats b{display:block;font-size:24px;color:#fff}
.btn{display:inline-flex;align-items:center;gap:8px;background:#25d366;color:#fff;font-weight:700;border-radius:12px;padding:12px 18px;text-decoration:none;border:0;cursor:pointer;font-size:15px}
.btn.ghost{background:transparent;border:1.5px solid rgba(255,255,255,.5)}.btn.gold{background:var(--gold);color:var(--navy)}
.sec{padding:26px 0}.sec h2{font-size:21px;margin:0 0 4px}.sub{color:var(--mute);margin:0 0 16px;font-size:14px}
.towns{display:flex;gap:8px;flex-wrap:wrap}.towns a{background:#fff;border:1px solid var(--line);border-radius:999px;padding:7px 13px;text-decoration:none;font-size:14px}
.towns a b{color:var(--red);margin-left:4px}.towns a:hover{border-color:var(--navy)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(255px,1fr));gap:16px}
.card{background:#fff;border-radius:14px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column;box-shadow:0 1px 2px rgba(20,25,60,.06),0 4px 14px rgba(20,25,60,.05);transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-3px);box-shadow:0 8px 24px rgba(20,25,60,.13)}
.ph{position:relative;aspect-ratio:16/11;background:linear-gradient(135deg,#dfe3f0,#c9cfe3);overflow:hidden}.ph img{width:100%;height:100%;object-fit:cover}
.ph .none{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#7a819e;font-size:13px;gap:4px}.ph .none i{font-style:normal;font-size:30px}
.price{position:absolute;left:10px;bottom:10px;background:var(--red);color:#fff;font-weight:800;font-size:17px;padding:4px 10px;border-radius:8px;box-shadow:0 2px 6px rgba(0,0,0,.25)}
.due{position:absolute;right:10px;top:10px;background:rgba(27,37,82,.88);color:#fff;font-size:12px;font-weight:600;padding:3px 8px;border-radius:999px}.due.hot{background:var(--gold);color:var(--navy)}
.cb{padding:12px 14px 14px;display:flex;flex-direction:column;gap:4px}.cb h3{margin:0;font-size:16px;line-height:1.3}
.loc{color:var(--mute);font-size:13px}.tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:4px}.tags span{background:#eef0f7;color:#3a4266;font-size:12px;padding:2px 8px;border-radius:6px}
.filter{background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:16px;position:sticky;top:70px;z-index:10}
.filter select{font:inherit;font-size:14px;padding:8px 10px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}.filter .n{margin-left:auto;font-size:13px;color:var(--mute)}
.crumb{font-size:13px;color:var(--mute);margin:18px 0 10px}.crumb a{text-decoration:none;color:var(--navy)}
.pp{display:grid;grid-template-columns:1.35fr 1fr;gap:22px;align-items:start}@media(max-width:820px){.pp{grid-template-columns:1fr}}
.pimg{border-radius:16px;overflow:hidden;background:#dfe3f0;aspect-ratio:4/3}.pimg img{width:100%;height:100%;object-fit:cover}
.box{background:#fff;border-radius:16px;padding:18px;box-shadow:0 1px 2px rgba(20,25,60,.06),0 4px 14px rgba(20,25,60,.05)}
.box h1{font-size:23px;margin:0 0 2px;line-height:1.25}.big{font-size:32px;font-weight:800;color:var(--red);margin:10px 0 2px}.lbl{font-size:12px;color:var(--mute);text-transform:uppercase;letter-spacing:.4px}
.kv{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}.kv div{background:#f5f6fa;border-radius:10px;padding:9px 11px;font-size:14px}.kv div b{display:block;font-size:15px}
.box .btn{width:100%;justify-content:center;margin-top:6px}.fine{font-size:12px;color:var(--mute);margin-top:10px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}.steps div{background:#fff;border-radius:14px;padding:14px;border-left:4px solid var(--gold)}.steps b{display:block}
.res{width:100%;border-collapse:collapse;background:#fff;border-radius:14px;overflow:hidden;font-size:13.5px}.res th,.res td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left}.res th{background:#f5f6fa;color:var(--mute);font-weight:600}
.ok{color:#137a3a;font-weight:700}.scroll{overflow-x:auto}
footer{background:var(--navy);color:#c9cee6;font-size:13.5px;padding:26px 0 80px;margin-top:20px}footer a{color:var(--gold)}footer .fine{color:#9aa1c4}
@media(max-width:600px){.grid{grid-template-columns:1fr 1fr;gap:10px}.cb{padding:9px 10px 11px;gap:2px}.cb h3{font-size:14px}.price{font-size:13.5px;left:6px;bottom:6px;padding:3px 7px}
.due{font-size:10.5px;right:6px;top:6px;padding:2px 6px}.loc{font-size:12px}.tags span{font-size:11px;padding:1px 6px}.ph .none{font-size:11px;text-align:center}.ph .none i{font-size:22px}.cty{display:none}
.filter{position:static}.filter select{flex:1 1 45%;font-size:13px}.filter .n{width:100%;margin:0}.sec{padding:20px 0}.hero{padding:24px 0}.fab{right:10px;bottom:10px;padding:10px 14px;font-size:14px}}
.fab{position:fixed;right:16px;bottom:16px;z-index:30;box-shadow:0 6px 18px rgba(0,0,0,.25);border-radius:999px}
"""

FILTER_JS = """<script>
(function(){var f=document.getElementById('flt');if(!f)return;var cs=[].slice.call(document.querySelectorAll('.grid .card'));
function run(){var t=f.t.value,c=f.c.value,p=+f.p.value||1e12,n=0;cs.forEach(function(x){var ok=(!t||x.dataset.t===t)&&(!c||x.dataset.c===c)&&(+x.dataset.p<=p);x.style.display=ok?'':'none';if(ok)n++});document.getElementById('cnt').textContent=n+' properties · '+n+' 间';}
f.addEventListener('change',run);run();})();</script>"""

def page(title, desc, path, body, depth=0, head='', nav=''):
    up = '../' * depth
    robots = '<meta name="robots" content="noindex">' if NOINDEX else ''
    navs = ''.join(f'<a class="{"on" if nav == k else ""}" href="{up}{k}.html">{v[0]}</a>' for k, v in STATES.items())
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}<link rel="canonical" href="{BASE}/{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}/{path}">
<meta name="theme-color" content="#1b2552"><link rel="icon" href="{up}img/logo.png">{head}<style>{CSS}</style></head><body>
<header class="top"><div class="w"><a class="brand" href="{up}index.html"><img src="{up}img/logo.png" alt="拍卖KING KS Sia" width="76" height="44"><b>KS <span>Lelong</span></b></a>
<nav class="nav"><a class="{"on" if nav == 'home' else ""}" href="{up}index.html">Home</a>{navs}</nav></div></header>
{body}
<footer><div class="w"><b style="color:#fff">KS Sia (Sia Kah Seng)</b> · Property consultant, BP Group Sarawak<br>
WhatsApp <a href="{wa('Hi KS, I want to know more about auction properties')}">012-903 5253</a> · Weekly Sarawak picks on Telegram <a href="https://t.me/KSSarawakLelong">t.me/KSSarawakLelong</a>
<p class="fine">For reference only. Please verify title, condition and auction terms with the bank/lawyer. 资料仅供参考，请向银行/律师核实。 Updated {TODAY}.</p></div></footer>
<a class="btn fab" href="{wa('Hi KS, I am interested in auction properties')}">{WA_SVG} WhatsApp KS</a>
</body></html>"""

def card(r, up=''):
    de, dz, days = dinfo(r.get('d'))
    ph = (f'<img src="{up}{r["_img"]}" alt="{e(r["_name"])} {e(r.get("t"))} auction" loading="lazy">' if r['_img']
          else '<div class="none"><i>🏠</i>Photo on request · 照片可询问</div>')
    tags = [f'<span>{e(CAT.get(r.get("c"), ("Property",))[0])}</span>']
    if r.get('bu'):
        tags.append(f'<span>{int(r["bu"]):,} sq.ft</span>')
    if r.get('au'):
        tags.append(f'<span>Round {r["au"]}</span>')
    loc = ', '.join(x for x in (r.get('gl'), r.get('t')) if x)
    return f"""<a class="card" href="{up}lelong/{r['_slug']}.html" data-t="{e(r.get('t'))}" data-c="{e(r.get('c'))}" data-p="{int(float(r.get('p') or 0))}">
<div class="ph">{ph}<span class="price">{rm(r.get('p'))}</span>{left_badge(days)}</div>
<div class="cb"><h3>{e(r['_name'])}</h3><div class="loc">📍 {e(loc)}</div><div class="loc">📅 {e(de.rsplit(' ',1)[0])}</div><div class="loc cty">{e(r.get('ty'))}</div><div class="tags">{''.join(tags)}</div></div></a>"""

JUNK = re.compile(r'(pinned|approximate|大概位置|位置按|no rental|没找到|not found|no data|未找到)', re.I)
def clean(r):
    for k in ('ame','amz','rte','rtz'):
        if r.get(k) and JUNK.search(r[k]): r.pop(k)
    if (r.get('gl') or '').lower() == (r.get('t') or '').lower(): r.pop('gl', None)
    return r

def load():
    props, results = [], []
    for s in STATES:
        f = os.path.join(HERE, 'data', f'{s}.json')
        if not os.path.exists(f):
            continue
        d = json.load(open(f))
        for r in d['rows']:
            if (r.get('d') or '9') < TODAY:
                continue
            r = clean(dict(r, _s=s))
            r['_img'] = f'img/{s}/{r["img"]}' if r.get('img') and os.path.exists(os.path.join(HERE, 'img', s, r['img'])) else None
            r['_name'] = name_of(r)
            r['_slug'] = slugify(f"{r['_name']}-{r.get('t', '')}-{int(float(r.get('p') or 0))}") or 'property'
            props.append(r)
        results += [dict(x, _s=s) for x in d.get('ex', [])]
    seen = {}
    for r in props:
        k = r['_slug']; seen[k] = seen.get(k, 0) + 1
        if seen[k] > 1:
            r['_slug'] = f'{k}-{seen[k]}'
    props.sort(key=lambda r: (r.get('d') or '9', 0 if r['_img'] else 1, float(r.get('p') or 0)))
    results.sort(key=lambda x: x.get('d') or '', reverse=True)
    return props, results

def help_block():
    return """<section class="sec"><div class="w"><h2>How KS helps you buy · KS 怎样帮你</h2><p class="sub">First time at an auction? You only need to tell KS your budget. 第一次买拍卖屋？告诉 KS 你的预算就可以。</p>
<div class="steps"><div><b>1. Shortlist · 选屋</b>KS checks every auction in Sarawak &amp; Sabah and picks the ones that fit you. 帮你从全部拍卖屋里挑适合的。</div>
<div><b>2. Check · 查清楚</b>Title, outstanding fees and loan, before you bid. 竞拍前查地契、欠款和贷款。</div>
<div><b>3. Bid · 竞拍</b>KS goes with you on auction day. 拍卖当天陪你去。</div>
<div><b>4. Keys · 拿钥匙</b>KS follows through until you get the keys. 一路跟进到你拿钥匙。</div></div></div></section>"""

def prop_page(r, props):
    s_en, s_zh = STATES[r['_s']]
    de, dz, days = dinfo(r.get('d'))
    name, town = r['_name'], r.get('t', '')
    tz = zh_type(r.get('ty'))
    short = de.split(', ')[-1]
    title = f"Lelong {name}, {town} – {rm(r.get('p'))} ({short}) | {town}拍卖{tz}"
    desc = (f"Bank auction {r.get('ty', 'property')} at {name}, {town}, {s_en}. Reserve price {rm(r.get('p'))}, auction {de}. "
            f"Rumah lelong {town}. {town}银行拍卖{tz}，底价{rm(r.get('p'))}。WhatsApp KS 012-903 5253.")
    kv = [('Auction date · 拍卖日期', f'{e(de)}<br>{e(dz)}'), ('Type · 类型', f'{e(r.get("ty"))}<br>{tz}')]
    if r.get('bu'):
        kv.append(('Size · 面积', f'{int(r["bu"]):,} sq.ft'))
    if r.get('au'):
        kv.append(('Auction round · 拍卖次数', f'Round {r["au"]} · 第{r["au"]}次'))
    kv.append(('Area · 地区', e(', '.join(x for x in (r.get('gl'), town) if x))))
    addr = f'<div class="box" style="margin-top:12px;padding:12px 14px"><span class="lbl">Address · 地址</span><div style="font-size:14.5px;margin-top:2px">{e(r.get("a"))}</div></div>' if r.get('a') else ''
    img = f'<img src="../{r["_img"]}" alt="{e(name)} {e(town)} bank auction property">' if r['_img'] else '<div class="ph" style="height:100%"><div class="none"><i>🏠</i>Photo on request · 照片可询问</div></div>'
    msg = f"Hi KS, I'm interested in the auction property {name}, {town} ({rm(r.get('p'))}, {short})"
    extra = ''
    if r.get('ame') or r.get('amz'):
        extra += f'<div class="box" style="margin-top:16px"><div class="lbl">Nearby · 周边</div><p>{e(r.get("ame", ""))}</p><p style="margin:0">{e(r.get("amz", ""))}</p></div>'
    if r.get('rte') or r.get('rtz'):
        extra += f'<div class="box" style="margin-top:16px"><div class="lbl">Rental reference · 租金参考</div><p>{e(r.get("rte", ""))}</p><p style="margin:0">{e(r.get("rtz", ""))}</p></div>'
    rel = [x for x in props if x is not r and x.get('t') == town][:4]
    relh = f'<section class="sec"><div class="w"><h2>More auctions in {e(town)} · {e(town)}其他拍卖屋</h2><p class="sub"><a href="../{slugify(town)}.html">See all →</a></p><div class="grid">{"".join(card(x, "../") for x in rel)}</div></div></section>' if rel else ''
    ld = {"@context": "https://schema.org", "@type": "Offer", "name": f"Bank auction: {name}, {town}", "price": float(r.get('p') or 0),
          "priceCurrency": "MYR", "availabilityStarts": r.get('d'), "url": f"{BASE}/lelong/{r['_slug']}.html",
          "itemOffered": {"@type": "Place", "name": name, "address": {"@type": "PostalAddress", "streetAddress": r.get("a"), "addressLocality": town, "addressRegion": s_en, "addressCountry": "MY"}}}
    if r['_img']:
        ld['image'] = f"{BASE}/{r['_img']}"
    body = f"""<div class="w"><div class="crumb"><a href="../index.html">Home</a> › <a href="../{r['_s']}.html">{s_en}</a> › <a href="../{slugify(town)}.html">{e(town)}</a></div>
<div class="pp"><div class="pimg">{img}</div>
<div class="box"><div class="lbl">Bank auction · 银行拍卖{tz}</div><h1>{e(name)}</h1><div class="loc">📍 {e(', '.join(x for x in (r.get('gl'), town, s_en) if x))}</div>
<div class="big">{rm(r.get('p'))}</div><div class="lbl">Reserve price · 底价 {'· ' + str(days) + ' days to auction · 还有' + str(days) + '天' if days else ''}</div>
{addr}<div class="kv">{''.join(f'<div><span class="lbl">{k}</span><b>{v}</b></div>' for k, v in kv)}</div>
<a class="btn" href="{wa(msg)}">{WA_SVG} WhatsApp KS about this property</a>
<p class="fine">First time buying at auction? KS guides you from checking the property to getting the keys. 第一次买拍卖屋？KS 从查屋到拿钥匙一路帮你。<br>Auction properties can't be entered before the sale. 拍卖前不能入屋参观。</p></div></div>{('<div class="pp" style="margin-top:0">' + extra + '</div>') if extra else ''}</div>
{relh}{help_block()}"""
    return page(title, desc, f"lelong/{r['_slug']}.html", body, depth=1, head='<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', nav=r['_s'])

def results_table(res, n=30):
    if not res:
        return ''
    rows = ''.join(f"<tr><td>{e(dinfo(x.get('d'))[0])}</td><td>{e(x.get('t'))}</td><td>{e(x.get('ty'))}</td><td>{rm(x.get('p'))}</td>"
                   f"<td{' class=ok' if x.get('rc') == 's' else ''}>{e(x.get('re'))} · {e(x.get('r'))}{' · ' + rm(x['sp']) if x.get('sp') else ''}</td></tr>" for x in res[:n])
    return f'<section class="sec"><div class="w"><h2>Recent results · 最近拍卖结果</h2><p class="sub">Past auctions and what happened. 已拍卖的结果。</p><div class="scroll"><table class="res"><tr><th>Date</th><th>Town</th><th>Type</th><th>Reserve</th><th>Result · 结果</th></tr>{rows}</table></div></div></section>'

def listing_page(path, nav, h1, h1zh, intro, ps, res, title, desc, towns_link=True):
    towns = sorted({r.get('t') for r in ps}, key=lambda t: -sum(1 for r in ps if r.get('t') == t))
    cats = sorted({r.get('c') for r in ps if r.get('c')})
    tsel = '' if len(towns) < 2 else '<select name="t"><option value="">All towns · 全部地区</option>' + ''.join(f'<option>{e(t)}</option>' for t in towns) + '</select>'
    if not tsel:
        tsel = '<input type="hidden" name="t" value="">'
    csel = '<select name="c"><option value="">All types · 全部类型</option>' + ''.join(f'<option value="{c}">{CAT[c][0]} · {CAT[c][1]}</option>' for c in cats if c in CAT) + '</select>'
    psel = '<select name="p"><option value="">Any price · 不限价格</option>' + ''.join(f'<option value="{v}">Up to {rm_short(v)}</option>' for v in (150000, 250000, 400000, 600000, 1000000)) + '</select>'
    chips = ''
    if towns_link and len(towns) > 1:
        chips = '<div class="towns" style="margin-bottom:14px">' + ''.join(f'<a href="{slugify(t)}.html">{e(t)}<b>{sum(1 for r in ps if r.get("t") == t)}</b></a>' for t in towns) + '</div>'
    body = f"""<section class="hero"><div class="w"><h1>{h1} <em>{h1zh}</em></h1><p>{intro}</p>
<a class="btn" href="{wa('Hi KS, I want to buy an auction property. Budget and area:')}">{WA_SVG} Tell KS your budget · 告诉我预算</a></div></section>
<section class="sec"><div class="w">{chips}<form class="filter" id="flt" onsubmit="return false">{tsel}{csel}{psel}<span class="n" id="cnt"></span></form>
<div class="grid">{''.join(card(r) for r in ps)}</div></div></section>{results_table(res)}{FILTER_JS}"""
    return page(title, desc, path, body, nav=nav)

def index_page(props, results, town_pages):
    counts = {s: sum(1 for r in props if r['_s'] == s) for s in STATES}
    week = [r for r in props if dinfo(r.get('d'))[2] is not None and dinfo(r.get('d'))[2] <= 7]
    cheapest = sorted([r for r in props if r.get('c') in ('landed', 'apt')], key=lambda r: float(r.get('p') or 9e9))[:8]
    chips = ''.join(f'<a href="{slugify(t)}.html">{e(t)}<b>{n}</b></a>' for t, n in town_pages)
    body = f"""<section class="hero"><div class="w"><h1>Buy below market at <em>bank auction</em><br>银行拍卖屋 · 砂拉越 &amp; 沙巴</h1>
<p>Every upcoming bank auction property in Sarawak and Sabah in one place, updated daily. KS checks the property, the outstanding fees and the loan for you, and goes with you on auction day.<br>
砂拉越和沙巴全部即将拍卖的银行拍卖屋，每天更新。KS 帮你查屋、查欠款、安排贷款，拍卖当天陪你去。</p>
<a class="btn" href="{wa('Hi KS, I want to buy an auction property. Budget and area:')}">{WA_SVG} Tell KS your budget</a>
<a class="btn ghost" href="#week" style="margin-left:6px">This week's auctions</a>
<div class="stats"><div><b>{len(props)}</b>upcoming auctions · 即将拍卖</div><div><b>{counts['swk']}</b>Sarawak · 砂拉越</div><div><b>{counts['sbh']}</b>Sabah · 沙巴</div><div><b>{len(week)}</b>this week · 本周</div></div></div></section>
<section class="sec"><div class="w"><h2>Browse by town · 按地区看</h2><p class="sub">Tap a town to see all its auctions. 点地区看全部拍卖屋。</p><div class="towns">{chips}</div></div></section>
<section class="sec" id="week" style="padding-top:0"><div class="w"><h2>Auctions this week · 本周拍卖</h2><p class="sub">Act fast: talk to KS before auction day. 快拍了，尽早联系 KS。</p><div class="grid">{''.join(card(r) for r in (week or props[:8])[:12])}</div></div></section>
<section class="sec" style="padding-top:0"><div class="w"><h2>Lowest-priced homes · 最便宜的房子</h2><p class="sub">Houses and apartments with the lowest reserve prices. 底价最低的有地房和公寓。</p><div class="grid">{''.join(card(r) for r in cheapest)}</div></div></section>
{help_block()}"""
    title = 'KS Lelong – Sarawak & Sabah Bank Auction Properties | Rumah Lelong | 银行拍卖屋'
    desc = f'{len(props)} upcoming bank auction properties in Kuching, Miri, Sibu, Kota Kinabalu and more. Rumah lelong Sarawak & Sabah, updated daily. WhatsApp KS 012-903 5253.'
    return page(title, desc, '', body, nav='home')

def main():
    props, results = load()
    out = os.path.abspath(OUT)
    for sub in ('lelong', 'img'):
        shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
    for f in os.listdir(out) if os.path.isdir(out) else []:
        if f.endswith('.html') and not f.startswith('google'):
            os.remove(os.path.join(out, f))
    os.makedirs(os.path.join(out, 'lelong'), exist_ok=True)
    os.makedirs(os.path.join(out, 'img'), exist_ok=True)
    shutil.copy(os.path.join(HERE, 'img', 'logo.png'), os.path.join(out, 'img', 'logo.png'))
    for s in STATES:
        os.makedirs(os.path.join(out, 'img', s), exist_ok=True)
    urls = ['']
    for r in props:
        if r['_img']:
            shutil.copy(os.path.join(HERE, r['_img']), os.path.join(out, r['_img']))
        open(os.path.join(out, 'lelong', r['_slug'] + '.html'), 'w').write(prop_page(r, props))
    for s, (en, zh) in STATES.items():
        ps = [r for r in props if r['_s'] == s]
        open(os.path.join(out, f'{s}.html'), 'w').write(listing_page(
            f'{s}.html', s, f'{en} bank auction properties', f'{zh}银行拍卖屋',
            f'{len(ps)} upcoming auctions in {en}, sorted by auction date. Filter by town, type and price. 共 {len(ps)} 间即将拍卖，按日期排列。',
            ps, [x for x in results if x['_s'] == s],
            f'{en} Bank Auction Properties {TODAY[:4]} – Rumah Lelong {en} | {zh}银行拍卖屋',
            f'{len(ps)} upcoming bank auction houses, apartments and shops in {en}. Rumah lelong {en}, updated daily. {zh}拍卖屋清单，每天更新。'))
        urls.append(f'{s}.html')
    town_pages = []
    towns = {}
    for r in props:
        towns.setdefault((r['_s'], r.get('t')), []).append(r)
    for (s, t), ps in sorted(towns.items(), key=lambda kv: -len(kv[1])):
        en, zh = STATES[s]
        town_pages.append((t, len(ps)))
        open(os.path.join(out, f'{slugify(t)}.html'), 'w').write(listing_page(
            f'{slugify(t)}.html', s, f'{t} bank auction properties', f'{t}银行拍卖屋',
            f'{len(ps)} upcoming bank auctions in {t}, {en}. Rumah lelong {t}. {t}共 {len(ps)} 间即将拍卖。',
            ps, [x for x in results if x.get('t') == t],
            f'Rumah Lelong {t} {TODAY[:4]} – {len(ps)} Bank Auction Properties in {t} | {t}拍卖屋',
            f'{len(ps)} upcoming bank auction houses, apartments and shops in {t}, {en}. Reserve prices from {rm(min(float(r.get("p") or 0) for r in ps))}. WhatsApp KS 012-903 5253.',
            towns_link=False))
        urls.append(f'{slugify(t)}.html')
    open(os.path.join(out, 'index.html'), 'w').write(index_page(props, results, town_pages))
    urls += [f"lelong/{r['_slug']}.html" for r in props]
    open(os.path.join(out, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'<url><loc>{BASE}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    open(os.path.join(out, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
    print(f'{len(props)} property pages ({sum(1 for r in props if r["_img"])} with photos), {len(town_pages)} town pages, {len(results)} results')

if __name__ == '__main__':
    main()
