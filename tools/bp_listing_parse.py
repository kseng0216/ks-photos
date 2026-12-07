import json,re,collections,datetime,unicodedata,sys
RAW=sys.argv[1] if len(sys.argv)>1 else 'raw.json'
OUT=sys.argv[2] if len(sys.argv)>2 else 'listings.json'
d=json.load(open(RAW))
d.sort(key=lambda x:x['ts'])
AREAS=['Batu Kawa','Matang','Stutong','Tabuan Jaya','Tabuan','Samarahan','Petra Jaya','Petrajaya','Kota Sentosa','BDC','Pending','Tondong','Bau','Siburan','Jalan Song','Song','Moyan','Muara Tuang','MJC','Saradise','Vivacity','Kenyalang','Satok','Padungan','Stampin','Simpang Tiga','Sejingkat','Demak','Santubong','Serian','Lundu','Unimas','Riveria','Green Road','Hui Sing','Sungai Tapang','Rock Road','Penrissen','Sungai Maong','Tun Jugah','Batu Lintang','Stapok','Tabuan Desa','Jalan Wan Alwi','Wan Alwi','Chawan','Kubah Ria','Lee Ling','Sejijak','Sungai Tengah','Bintawa','Pending','Tanah Puteh','Tabuan Heights','Arang Road','Siol Kandis','Semariang','Matang Jaya','Bandar Baru Samariang','Kuching Sentral','Jalan Tun Razak','Ong Tiang Swee','Sky Avenue','Emart','The Spring','Kota Padawan','Padawan','Beratok','Mile 7','Mile 8','Mile 10','Mile 4','Batu 7','Taman Uni','Uni Garden','Desa Ilmu','Dahlia','Tapah','Asajaya','Sri Aman','Sibu','Miri','Bintulu','Kenny Hill','Jalan Datuk Tawi Sli','Tabuan Laru','Lorong Kenyalang','Jln Song','Batu Kitang','Kitang','Rampangi','Astana','Sungai Apong','Gita','Bako','Telaga Air']
CAT=[('Room','\\broom for rent\\b|\\bsingle room\\b|\\bmaster room\\b|\\bmiddle room\\b|\\bbilik\\b|\\broom\\b(?!s)'),('Land','\\bland\\b|\\btanah\\b|\\bacre|\\bekar\\b'),('Shoplot / Commercial','shop ?lot|shophouse|shop house|commercial|office|kedai|warehouse|factory|gudang'),('Condo / Apartment','condo|apartment|apartmen|soho|flat|residen[cs]e|suites?|\\bunit\\b|penthouse|studio'),('Semi-D','semi[- ]?d|semi detached|semi-detached'),('Bungalow / Detached','bungalow|detached'),('Terrace','terrace|teres|double storey|single storey|double-storey|single-storey|intermediate|corner|townhouse|house|rumah')]
ORDER=[('Room',r'room for rent|single room|master room|middle room|\bbilik\b|rooms? available|room rental|room to let'),
 ('Shoplot / Commercial',r'shop ?lot|shophouse|shop house|commercial|office|kedai|warehouse|factory|gudang|industrial'),
 ('Semi-D',r'semi[- ]?d\b|semi[- ]detached'),
 ('Bungalow / Detached',r'bungalow|\bdetached'),
 ('Condo / Apartment',r'condo|apartment|apartmen|\bsoho\b|\bflat\b|penthouse|studio|pr1ma|residences?\b|suites?\b'),
 ('Terrace',r'terrace|teres|double[- ]storey|single[- ]storey|intermediate|corner lot|townhouse|\bhouse\b|\brumah\b'),
 ('Land',r'\bland\b|\btanah\b|\bacres?\b|\bekar\b')]
def cat(t):
    head='\n'.join(t.split('\n')[:3]).lower(); tl=t.lower()
    for part in (head,tl):
        for c,p in ORDER:
            if re.search(p,part): return c
    return 'Others'
def area(t):
    for a in AREAS:
        if re.search(r'\b'+re.escape(a)+r'\b',t,re.I): 
            return {'Petrajaya':'Petra Jaya','Jln Song':'Jalan Song','Song':'Jalan Song','Wan Alwi':'Jalan Wan Alwi','Tabuan':'Tabuan Jaya','Kitang':'Batu Kitang'}.get(a,a)
    return ''
def money(s):
    s=s.replace(',','').strip().lower()
    m=re.match(r'([\d.]+)\s*(k|mil|m\b|million|j|juta)?',s)
    if not m: return None
    v=float(m.group(1)); u=m.group(2)
    if u=='k': v*=1e3
    elif u in('mil','m','million','j','juta'): v*=1e6
    return v
def price(t,deal):
    pats=[r'(?:selling price|asking price|asking|selling|price|harga|rental|monthly rental|rent|sewa|monthly)[^\dR\n]{0,20}(?:rm|RM)?\s*([\d,.]+\s*(?:k|mil|million|j|juta|m\b)?)', r'rm\s*([\d,.]+\s*(?:k|mil|million|j|juta|m\b)?)']
    for p in pats:
        for m in re.finditer(p,t,re.I):
            v=money(m.group(1))
            if v and v>=100 and not (deal=='SALE' and v<10000 and 'k' not in m.group(1).lower()): return v
    return None
def size(t):
    m=re.search(r'([\d,.]+)\s*(sq\.?\s?ft|sqft|square ?f(?:ee)?t|sf\b)',t,re.I)
    if m: return m.group(1).replace(',','')+' sq.ft'
    m=re.search(r'([\d,.]+)\s*(pts|points|point)\b',t,re.I)
    if m: return m.group(1)+' pts'
    m=re.search(r'([\d,.]+)\s*(acres?|ekar)\b',t,re.I)
    if m: return m.group(1)+' acre'
    m=re.search(r'([\d,.]+)\s*(sq\.?\s?m(?:etres|eters)?|m2|m²)\b',t,re.I)
    if m: return m.group(1).replace(',','')+' m²'
    return ''
def beds(t):
    m=re.search(r'(\d)\s*(?:\+\s*\d\s*)?(?:bed ?rooms?|bedrooms?|beds?|br\b|rooms\b|bilik)',t,re.I)
    return m.group(1) if m else ''
def phone(t):
    m=re.search(r'(\+?6?0?1\d[\s-]?\d{3,4}[\s-]?\d{3,4})',t)
    return re.sub(r'\D','',m.group(1)) if m else ''
def comm(t):
    m=re.search(r'(?:comm?ission|komisen)[^\d\n]{0,10}(\d+(?:\.\d+)?)\s*%',t,re.I) or re.search(r'(\d+(?:\.\d+)?)\s*%\s*(?:comm?ission|komisen)',t,re.I)
    return m.group(1)+'%' if m else ''
WANT=re.compile(r'(\bcari\b|looking for|\bWTB\b|\bWTR\b|customer cari|client looking|perlukan|nak sewa)',re.I)
rows=[];seen={}
for i,x in enumerate(d):
    t=x['txt'].replace(' ',' ').strip()
    t=re.sub(r'\n?edited$','',t).strip()
    if len(t)<40: continue
    deal='RENT' if x['topic']=='RENT' else 'SALE'
    lines=[l.strip(' -–|•*') for l in t.split('\n') if l.strip(' -–|•*')]
    GEN=re.compile(r'^(\d+\.\s*)?(property|for sale|for rent|to let|sale|rent|dijual|disewa|untuk dijual|untuk disewa|property details?|details?|hi|hello|good (morning|afternoon|evening)[,!.]*)[\s!:.,]*$',re.I)
    cand=[l for l in lines if not GEN.match(l) and len(l)>8]
    title=(cand[0] if cand else (lines[0] if lines else ''))[:90]
    kind='Wanted' if WANT.search(t[:160]) else ('Update' if len(t)<140 and t.count('\n')<4 else 'Listing')
    # photos: same sender nearby with photos
    ph=x['photos']
    for y in d[max(0,i-12):i+12]:
        if y is not x and abs(y['ts']-x['ts'])<=120 and y['photos']>0 and (y['name']==x['name'] or not y['name'] or not x['name']): ph=max(ph,y['photos'])
    sid=int(x['mid'])-4294967296
    r=dict(id=sid,deal=deal,kind=kind,cat=cat(t),area=area(t),title=title,price=price(t,deal),size=size(t),beds=beds(t),phone=phone(t),comm=comm(t),agent=x['name'] if not x['name'].isdigit() else '',date=datetime.datetime.fromtimestamp(x['ts'],datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d'),photos=ph,text=t,link=f'https://t.me/c/1479295130/{sid}')
    key=re.sub(r'[^a-z0-9]','',t.lower())[:120]
    if key in seen: rows[seen[key]].update(date=r['date'],id=r['id'],link=r['link'],reposts=rows[seen[key]].get('reposts',1)+1); continue
    seen[key]=len(rows); r['reposts']=1; rows.append(r)
rows.sort(key=lambda r:r['date'],reverse=True)
meta={'updated':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M'),'source':'Kuching BP Property Listing (Telegram) · RENT & Sale topics · 2026','count':len(rows)}
json.dump({'meta':meta,'rows':rows},open(OUT,'w'),ensure_ascii=False)
c=collections.Counter((r['deal'],r['kind']) for r in rows);print(c)
print(collections.Counter(r['cat'] for r in rows))
print('no area',sum(1 for r in rows if not r['area']),'no price',sum(1 for r in rows if not r['price'] and r['kind']=='Listing'))
for r in rows[:8]: print(r['deal'],r['cat'],r['area'],r['price'],r['size'],r['beds'],r['phone'],r['comm'],'|',r['title'])
