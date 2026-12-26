import json,re,collections
U=BASE+'/inputs/'
d=json.load(open(U+'hbr_clean_db.json'));S=d['styles']
h=open(U+'base_old.html',encoding='utf8').read()
raw=re.search(r'const RAW=`(.*?)`;',h,re.S).group(1).split('\n')
R=[]
for k,l in enumerate(raw):
    s,c,e,w,r,*rr=l.split('|'); R.append(dict(k=k,s=s,c=c,e=e,w=w,r=r,ra=rr[0] if rr else '彩SS'))
tmap={'SSR':'彩SS','SS':'SS','S':'S','A':'A'}
wmap={'Slash':'斬','Stab':'突','Strike':'打'}
CM={}
for ch in set(s['chara_ja'] for s in S):
    sig=collections.Counter((tmap[s['tier']],s['role'],wmap[s['attack_type']]) for s in S if s['chara_ja']==ch)
    for zc in set(r['c'] for r in R):
        if collections.Counter((r['ra'],r['r'],r['w']) for r in R if r['c']==zc)==sig: CM[ch]=zc
groups=collections.defaultdict(lambda:([],[]))
for i,s in enumerate(S): groups[(CM[s['chara_ja']],tmap[s['tier']],s['role'],wmap[s['attack_type']])][0].append(i)
for r in R: groups[(r['c'],r['ra'],r['r'],r['w'])][1].append(r['k'])
MATCH={}  # json idx -> raw k
amb=[]
for key,(js,rs) in groups.items():
    assert len(js)==len(rs),(key,js,rs)
    if len(js)==1: MATCH[js[0]]=rs[0]
    else: amb.append((key,js,rs))
print('unique',len(MATCH),'ambiguous groups',len(amb))
for key,js,rs in amb: print(key,[(S[i]['release'],S[i]['name_ja']) for i in js],[R[k]['s'] for k in rs])

EL={'Fire':'火','Ice':'冰','Thunder':'雷','Light':'光','Dark':'闇','Void':'虚','Nonelement':'無','None':'無'}
def jel(s): return frozenset(EL[x] for x in s.get('elements') or [])
def rel(r): return frozenset(r['e'].split('/')) if r['e'] else frozenset()
# name-equal exact first
final=dict(MATCH)
left=[]
for key,js,rs in amb:
    js=list(js);rs=list(rs)
    # 1. exact same name
    for i in js[:]:
        for k in rs:
            if R[k]['s']==S[i]['name_ja'].replace('！','!') or R[k]['s']==S[i]['name_ja']:
                final[i]=k;js.remove(i);rs.remove(k);break
    # 2. by element signature where unique
    changed=True
    while changed and js:
        changed=False
        for i in js[:]:
            c=[k for k in rs if rel(R[k])==jel(S[i])]
            c2=[j for j in js if jel(S[j])==jel(S[i])]
            if len(c)==1 and len(c2)==1:
                final[i]=c[0];js.remove(i);rs.remove(c[0]);changed=True
    if js: left.append((key,js,rs))
print('left groups',len(left),sum(len(j) for _,j,_ in left))

HAND={32:307,37:140,33:318,34:268,51:322,53:269,58:143,61:325,65:127,107:335,110:222,124:242,129:77,132:341,137:100,140:305,146:5,141:276,142:224,167:286,172:71,169:183,170:108,182:275,185:182,199:385,201:257,206:272,209:151,227:350,229:213,231:121,228:255,230:207,232:114,255:355,257:228,262:357,265:106,282:230,284:170,307:193,311:65,341:264,342:150,350:185,353:66}
for i,k in HAND.items(): final[i]=k
assert len(final)==386 and len(set(final.values()))==386
