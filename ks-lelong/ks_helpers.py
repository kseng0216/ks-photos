"""KS Lelong daily-update helpers. Run with: python3 -I ks_helpers.py <command> [args]
Works on /home/claude/web/data.json and /home/claude/web/index.html.

Commands
  known                 -> print known IDs per source as JSON (paste into browser JS)
  past YYYY-MM-DD       -> list rows whose auction date is before the given date
  move N RC [SP]        -> move row N to past results (RC: s=sold u=no bidder c=called off t=postponed n=no result)
  setdate YYYY-MM-DD    -> set TODAY and the "data as of" date in index.html
  add FILE.json         -> append the rows in FILE.json (list of dicts) as new rows (n, ad, psf, ds filled in)
  check                 -> sanity-check data.json
"""
import json, re, sys, datetime, collections
W='/home/claude/web/'
RES={'s':('已售出','Sold'),'u':('无人出价','No bidder'),'c':('取消','Called off'),'t':('延期','Postponed'),'n':('结果未公布','No result published')}
def load(): return json.load(open(W+'data.json'))
def save(d): json.dump(d,open(W+'data.json','w'),ensure_ascii=False,separators=(',',':'))
def links(r): return [u for u in ([r.get('l')]+(r.get('ls') or [])+[r.get('rl')]) if u]
def known():
    d=load(); k=collections.defaultdict(set); addrs=[]
    for r in d['rows']+d['ex']:
        addrs.append((r.get('a') or '')[:90])
        for u in links(r):
            if 'lelongtips' in u and '/property/' in u: k['lt'].add(u.split('/property/')[1].split('/')[0])
            m=re.search(r'bidnow\.my/.*/(\d+)/?$',u);  m and k['bn'].add(m.group(1))
            m=re.search(r'ngchanmau\.com/property/(\d+)',u); m and k['ncm'].add(m.group(1))
            m=re.search(r'lelongsale\.my/.*-(\d{5,})$',u); m and k['ls'].add(m.group(1))
            m=re.search(r'wtwy\.com/properties/view/(\d+)',u); m and k['ww'].add(m.group(1))
            if 'projectDetails/' in u: k['eh'].add(u.split('/')[-1])
    out={a:sorted(b) for a,b in k.items()}
    for a in ('ncm','ls','ww'): out[a+'_max']=max(map(int,out.get(a,['0'])))
    print(json.dumps(out))
def past(day):
    for r in load()['rows']:
        if r.get('d') and r['d']<day: print(r['n'],r['d'],r['p'],(r.get('a') or '')[:80],links(r)[:3])
def move(n,rc,sp=''):
    d=load(); r=[x for x in d['rows'] if x['n']==int(n)][0]
    zh,en=RES[rc]
    e={'d':r['d'],'t':r['t'],'ty':r['ty'],'p':r['p'],'mv':r.get('mv') or '', 'r':zh,'re':en,'rc':rc,'sp':sp,'n':str(r.get('au') or ''),'rl':'','a':r.get('a',''),'l':r.get('l',''),
       'note':f"{r['d'][5:].replace('-','/')} 拍卖结果：{zh}" if rc!='n' else '各网站暂未公布结果，要向拍卖行查询',
       'ne':f"Auction result: {en}" if rc!='n' else 'No site has published a result yet; ask the auctioneer'}
    d['ex'].append(e); d['rows']=[x for x in d['rows'] if x['n']!=int(n)]; save(d); print('moved',n,rc)
def setdate(day):
    dt=datetime.date.fromisoformat(day); h=dt.strftime('%-d %b %Y')
    s=open(W+'index.html').read()
    s=re.sub(r"const TODAY=new Date\('[\d-]+T00:00:00'\)",f"const TODAY=new Date('{day}T00:00:00')",s)
    s=re.sub(r"资料日期 \d{1,2} [A-Z][a-z]{2} \d{4}",'资料日期 '+h,s); s=re.sub(r"data as of \d{1,2} [A-Z][a-z]{2} \d{4}",'data as of '+h,s)
    open(W+'index.html','w').write(s); print('date set',day,h)
def add(f):
    d=load(); new=json.load(open(f)); n=max(r['n'] for r in d['rows']+[{'n':0}])
    ex_n=[int(x.get('n')) for x in [] ]
    today=datetime.date.today().isoformat()
    for r in new:
        n+=1; r['n']=n; r.setdefault('ad',today)
        if r.get('mv'): r['ds']=round((r['mv']-r['p'])/r['mv']*100)
        sz=r.get('bu') or r.get('la')
        if sz: r['psf']=round(r['p']/sz)
        r.setdefault('ls',[r['l']]); r.setdefault('f',['新增']); r.setdefault('fe',['New'])
        d['rows'].append(r); print('added',n,r['a'][:70])
    save(d)
def check():
    d=load(); need=['n','d','t','ty','p','a','l','c','ad']; bad=[]
    for r in d['rows']:
        miss=[k for k in need if k not in r]
        if miss or r.get('c') not in ('landed','apt','com','land'): bad.append((r.get('n'),miss,r.get('c')))
    ns=[r['n'] for r in d['rows']]; print('rows',len(ns),'ex',len(d['ex']),'dup n',[x for x,c in collections.Counter(ns).items() if c>1],'problems',bad[:20])
if __name__=='__main__':
    c,*a=sys.argv[1:]; {'known':known,'past':past,'move':move,'setdate':setdate,'add':add,'check':check}[c](*a)
