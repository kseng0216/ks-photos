import json,re,collections,datetime,unicodedata,sys
RAW=sys.argv[1] if len(sys.argv)>1 else 'raw.json'
OUT=sys.argv[2] if len(sys.argv)>2 else 'listings.json'
d=json.load(open(RAW))
d.sort(key=lambda x:x['ts'])
AREAS=['Viva City','Ryegates','Green Height','Eden Height','Northbank','Avona','Tabuan Tranquility','TT2','Somerset','Bukit Mata','Hospital Umum','Petanak','Stakan','Stephen Yong','Tematu','Merdang','Everrise','Entanak','Betong','Siol South','Kota Kinabalu','Razak City','9 miles','9th mile','Batu Kawa','Matang','Stutong','Tabuan Jaya','Tabuan','Samarahan','Petra Jaya','Petrajaya','Kota Sentosa','BDC','Pending','Tondong','Bau','Siburan','Jalan Song','Song','Moyan','Muara Tuang','MJC','Saradise','Vivacity','Kenyalang','Satok','Padungan','Stampin','Simpang Tiga','Sejingkat','Demak','Santubong','Serian','Lundu','Unimas','Riveria','Green Road','Hui Sing','Sungai Tapang','Rock Road','Penrissen','Sungai Maong','Tun Jugah','Batu Lintang','Stapok','Tabuan Desa','Jalan Wan Alwi','Wan Alwi','Chawan','Kubah Ria','Lee Ling','Sejijak','Sungai Tengah','Bintawa','Pending','Tanah Puteh','Tabuan Heights','Arang Road','Siol Kandis','Semariang','Matang Jaya','Bandar Baru Samariang','Kuching Sentral','Jalan Tun Razak','Ong Tiang Swee','Sky Avenue','Emart','The Spring','Kota Padawan','Padawan','Beratok','Mile 7','Mile 8','Mile 10','Mile 4','Batu 7','Taman Uni','Uni Garden','Desa Ilmu','Dahlia','Tapah','Asajaya','Sri Aman','Sibu','Miri','Bintulu','Kenny Hill','Jalan Datuk Tawi Sli','Tabuan Laru','Lorong Kenyalang','Jln Song','Batu Kitang','Kitang','Rampangi','Astana','Sungai Apong','Gita','Bako','Telaga Air']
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
            return {'Viva City':'Vivacity','Ryegates':'Stampin','Eden Height':'Green Heights','Green Height':'Green Heights','Avona':'Northbank','TT2':'Tabuan Tranquility','Somerset':'Kuching city','Bukit Mata':'Kuching city','Hospital Umum':'Kuching city','Petanak':'Kuching city','Tematu':'Stephen Yong','Entanak':'Betong','Siol South':'Siol Kandis','9 miles':'Kota Sentosa','9th mile':'Kota Sentosa','Petrajaya':'Petra Jaya','Jln Song':'Jalan Song','Song':'Jalan Song','Wan Alwi':'Jalan Wan Alwi','Tabuan':'Tabuan Jaya','Kitang':'Batu Kitang'}.get(a,a)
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
GEO={'Batu Kawa':(1.515,110.30),'Samarahan':(1.46,110.43),'Kota Samarahan':(1.46,110.43),'Tabuan Jaya':(1.528,110.38),'Matang':(1.565,110.30),'Matang Jaya':(1.57,110.29),'Serian':(1.17,110.57),'MJC':(1.503,110.312),'Petra Jaya':(1.59,110.33),'Vivacity':(1.533,110.357),'Stutong':(1.51,110.36),'Arang Road':(1.54,110.345),'BDC':(1.518,110.366),'Satok':(1.55,110.335),'Moyan':(1.52,110.27),'Sungai Tapang':(1.48,110.35),'The Spring':(1.505,110.35),'Pending':(1.55,110.38),'Kenyalang':(1.545,110.355),'Tondong':(1.42,110.18),'Miri':(4.39,113.99),'Bintawa':(1.56,110.37),'Desa Ilmu':(1.47,110.43),'Unimas':(1.465,110.43),'Stampin':(1.505,110.355),'Stapok':(1.49,110.32),'Jalan Song':(1.52,110.37),'Kuching Sentral':(1.49,110.34),'Sri Aman':(1.24,111.46),'Demak':(1.6,110.36),'Lundu':(1.67,109.85),'Sibu':(2.3,111.83),'Siol Kandis':(1.6,110.32),'Penrissen':(1.47,110.33),'Bau':(1.42,110.15),'Sejingkat':(1.6,110.42),'Kubah Ria':(1.57,110.29),'Green Heights':(1.525,110.365),'Kuching city':(1.553,110.345),'Northbank':(1.565,110.36),'Tabuan Tranquility':(1.528,110.385),'Betong':(1.41,111.53),'Stephen Yong':(1.48,110.32),'Everrise':(1.53,110.35),'Stakan':(1.45,110.36),'Merdang':(1.42,110.34),'Kota Sentosa':(1.45,110.35),'Padungan':(1.555,110.355),'Simpang Tiga':(1.53,110.345),'Tabuan Desa':(1.52,110.38),'Lee Ling':(1.57,110.28),'Sejijak':(1.58,110.25),'Sungai Tengah':(1.6,110.25),'Siburan':(1.38,110.36),'Kota Padawan':(1.4,110.34),'Padawan':(1.4,110.34),'Muara Tuang':(1.45,110.47),'Rock Road':(1.535,110.345),'Hui Sing':(1.515,110.37),'Kenny Hill':(1.54,110.34),'Tabuan Heights':(1.52,110.39),'Semariang':(1.62,110.32),'Santubong':(1.72,110.33),'Telaga Air':(1.69,110.17),'Bako':(1.69,110.44),'Asajaya':(1.55,110.6),'Tapah':(1.3,110.48),'Bintulu':(3.17,113.04),'Batu Kitang':(1.48,110.3),'Tun Jugah':(1.515,110.355),'Batu Lintang':(1.535,110.34),'Tanah Puteh':(1.555,110.37),'Jalan Wan Alwi':(1.52,110.375),'Chawan':(1.535,110.34),'Emart':None,'Kota Kinabalu':None,'Razak City':None}
REGION={'Miri':'Miri','Sibu':'Sibu','Bintulu':'Bintulu','Sri Aman':'Sri Aman','Betong':'Sri Aman','Serian':'Serian','Samarahan':'Samarahan','Desa Ilmu':'Samarahan','Unimas':'Samarahan','Asajaya':'Samarahan','Muara Tuang':'Samarahan','Lundu':'Lundu','Bau':'Bau','Tondong':'Bau'}
def geo(t,a):
    m=re.search(r'[?@=](-?\d\.\d{3,}),\s*(1\d\d\.\d{3,})',t)
    if m: return [round(float(m.group(1)),4),round(float(m.group(2)),4)]
    g=GEO.get(a)
    return list(g) if g else None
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
    ph=x['photos']; pm=[x['topic']+':'+x['mid']] if x['photos'] else []
    for y in d[max(0,i-12):i+12]:
        if y is not x and y['topic']==x['topic'] and abs(y['ts']-x['ts'])<=120 and y['photos']>0 and (y['name']==x['name'] or not y['name'] or not x['name']): ph=max(ph,y['photos']); pm.append(y['topic']+':'+y['mid'])
    sid=int(x['mid'])-4294967296
    r=dict(pm=pm,id=sid,deal=deal,kind=kind,cat=cat(t),area=area(t),title=title,price=price(t,deal),size=size(t),beds=beds(t),phone=phone(t),comm=comm(t),agent=x['name'] if not x['name'].isdigit() else '',date=datetime.datetime.fromtimestamp(x['ts'],datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d'),photos=ph,text=t,link=f'https://t.me/c/1479295130/{sid}')
    r['g']=geo(t,r['area']); r['region']=REGION.get(r['area'],'Kuching') if r['g'] else ''
    key=re.sub(r'[^a-z0-9]','',t.lower())[:120]
    if key in seen: rows[seen[key]].update(date=r['date'],lid=r['id'],link=r['link'],reposts=rows[seen[key]].get('reposts',1)+1); continue
    r['lid']=r['id']
    seen[key]=len(rows); r['reposts']=1; rows.append(r)
# manual corrections (reviewed by Claude/KS), keyed by stable id = first message id
import os
OVP=os.path.join(os.path.dirname(os.path.abspath(OUT)),'overrides.json')
if len(sys.argv)>3: OVP=sys.argv[3]
OV=json.load(open(OVP)) if os.path.exists(OVP) else {}
for r in rows:
    o=OV.get(str(r['id']))
    if not o: continue
    r.update({k:v for k,v in o.items() if k!='note'})
    if 'area' in o and 'g' not in o:
        r['g']=list(GEO[o['area']]) if GEO.get(o['area']) else None
    if 'area' in o or 'g' in o:
        r['region']=o.get('region') or (REGION.get(r['area'],'Kuching') if r['g'] else '')
rows.sort(key=lambda r:r['date'],reverse=True)
meta={'updated':datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M'),'source':'Kuching BP Property Listing (Telegram) · RENT & Sale topics · 2026','count':len(rows)}
json.dump({'meta':meta,'rows':rows},open(OUT,'w'),ensure_ascii=False)
c=collections.Counter((r['deal'],r['kind']) for r in rows);print(c)
print(collections.Counter(r['cat'] for r in rows))
print('no area',sum(1 for r in rows if not r['area']),'no price',sum(1 for r in rows if not r['price'] and r['kind']=='Listing'))
for r in rows[:8]: print(r['deal'],r['cat'],r['area'],r['price'],r['size'],r['beds'],r['phone'],r['comm'],'|',r['title'])
