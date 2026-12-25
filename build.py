import os
BASE=os.path.dirname(os.path.abspath(__file__))
exec(open(BASE+'/derive.py',encoding='utf8').read())
import json,re
rd=lambda x:round(x,4) if isinstance(x,float) else x
meta=d['meta']['dict']
WZ={'Slash':'斬','Stab':'突','Strike':'打'}
used=set()
def cp(p):
    t=p['skill_type']
    if t=='TokenChangeTimeline': return None
    used.add((t,p.get('skill_type_zh')))
    o={'t':t,'tg':p.get('target'),'p':[rd(x) for x in p.get('power',[0,0])]}
    if p.get('elements'): o['el']=EL.get(p['elements'][0],'')
    if p.get('attack_type') in WZ: o['at']=WZ[p['attack_type']]
    if 'multiplier' in p: m=p['multiplier'];o['m']=[rd(m.get('dp',0)),rd(m.get('hp',0)),rd(m.get('dr',0))]
    if 'value' in p: o['v']=[rd(x) for x in p['value']]
    if p.get('stat_threshold'): o['th']=p['stat_threshold']
    if p.get('stat_weights'): o['sw']=p['stat_weights']
    if p.get('power_by_level'): o['L']={k:[rd(x) for x in v] for k,v in p['power_by_level'].items()}
    e=p.get('effect')
    if e and e.get('exit_cond'): o['ef']=[e['exit_cond'],(e.get('exit_val') or [0])[0]]
    if p.get('variants'):
        o['vr']=[{'n':v.get('name_ja'),'d':v.get('desc_ja'),'hit':v.get('hit_count'),'ps':[x for x in map(cp,v.get('parts',[])) if x]} for v in p['variants']]
    return o
def csk(s):
    return {'n':s.get('name_ja'),'d':s.get('desc_ja'),'tg':s.get('target'),'cost':s.get('sp_cost'),'ct':s.get('consume_type'),'hit':s.get('hit_count'),'ml':s.get('max_level',1),'ps':[x for x in map(cp,s.get('parts',[])) if x]}
LBT={'Power':'str','Wisdom':'wis','Dexterity':'dex'}
def clb(s):
    out=[]
    for st in s['limit_break'].get('steps',[]):
        bs=[]
        for b in st.get('bonus',[]):
            if 'category' in b:
                t=b['type']
                bs.append({'a':1,'v':rd(b['value'][0])} if t=='ParamAllOtherCard' else {'st':LBT.get(t,t),'v':rd(b['value'][0])})
            else:
                bs.append({'n':b.get('name_ja'),'d':b.get('desc_ja') or b.get('info_ja'),'tm':b.get('timing'),'ps':[x for x in map(cp,b.get('parts',[])) if x]})
        if bs: out.append({'s':st['step'],'c':st['level_cap'],'b':bs})
    return out
DB=[None]*386;SKN={}
for i,s in enumerate(S):
    k=final[i]
    DB[k]={'rel':s['release'],'nj':s['name_ja'],'cj':s['chara_ja'],'lb':clb(s),'og':1 if any(b.get('type')=='ParamAllOtherCard' for st in s['limit_break'].get('steps',[]) for b in st.get('bonus',[])) else 0,'bp':s['base_param'],
      'pas':[{'n':pa.get('name_ja'),'d':pa.get('desc_ja') or pa.get('info_ja'),'tm':pa.get('timing'),'ps':[x for x in map(cp,pa.get('parts',[])) if x]} for pa in s['passives']],
      'sk':[csk(x) for x in s['skills']]}
    SKN[k]=sorted(derive(s,('skill','passive')))

J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
NG=[('回復・生存','DP回復 持續DP回復 DP吸收 DP復活 傷害無效化 無敵護盾 減益無效 BREAK阻斷 減益解除 增益解除 回復效果上升 回復量下降 體力上升 反擊'),
('SP・OD・EP','SP回復 SP吸收 消耗SP減少 消耗SP變化 SP上限變化 SP固定 技能次數回復 OD量表上升 OD量表消耗 EP提升'),
('效果增幅','增益效果上升 減益效果上升 空間強化 運氣提升 全能力上升 全能力下降'),
('追加・連動','追加回合 弱點追加回合 EX技能後追加效果 擊倒敵人後追加效果 BREAK後追加效果 指定技能後追加效果 其他觸發型追加效果 EX技能連續發動 取代普攻／追擊'),
('特殊攻擊','比例攻擊 貫通暴擊 弱點技能強化 無視E護盾屬性 倒下回合延長 超倒下 自損（犧牲DP／反作用力）'),
('其他狀態','幹勁 刻印 輕快 永恆的誓言 聖誕禮服 幼兒回歸 悲觀 聖歌的祝福 櫻花之箭 晚夏之陣 魔界騎兵啟動 小玉合奏')]
have=collections.Counter(t for v in SKN.values() for t in v)
NGJS=''.join("GROUPS.push(%s);\n"%J([n,False,[t for t in l.split() if have[t]]]) for n,l in NG)

TGROUP={'single':0,'all':1,'self':2,'allyfront':3,'allyfrontwithoutself':3,'allyall':4,'allyallwithoutself':4,'allysingle':5,'allysinglewithoutself':5,'allyback':6,'allysub':6}
ORIGT={'single':'敵方單體','all':'敵方全體','self':'自己','allyfront':'前衛','allyfrontwithoutself':'前衛(自己除外)','allyall':'我方全體','allyallwithoutself':'我方全體(自己除外)','allysingle':'我方單體','allysinglewithoutself':'我方單體(自己除外)','allyback':'後衛','allysub':'後衛','field':'強化空間','minimumdp':'DP最低的目標','maximumdp':'DP最大的目標','none':'無對象'}
HT=sorted({t for v in SKN.values() for t in v});HTI={t:i for i,t in enumerate(HT)};HO=[];HOI={}
SKH=[None]*386
for i,s_ in enumerate(S):
    seen=set();out=[]
    for _,_,p in allparts(s_,('skill','passive')):
        t=(p.get('target') or 'none').lower();g=TGROUP.get(t,7);o=ORIGT.get(t,t)
        for tag in tags_of(p,'x'):
            key=(tag,g,o)
            if key in seen: continue
            seen.add(key)
            if o not in HOI: HOI[o]=len(HO);HO.append(o)
            out.append([HTI[tag],g,HOI[o]])
    SKH[final[i]]=out
TY={}
for t,z in sorted(used,key=lambda x:(x[0],str(x[1]))):
    TY[t]=(meta['skill_type'].get(t,{}).get('zh_TW')) or z or t
TG={k.lower():v for k,v in meta['TargetType']['zh_TW'].items()}
ST={k:v for k,v in meta['StatusName']['zh_TW'].items()}
TM={k:v for k,v in meta['Timing']['zh_TW'].items()}

CSS='''
.c[data-k]{cursor:pointer}.c[data-k]:hover{border-color:var(--acc)}
.ov{position:fixed;inset:0;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:12px;z-index:50}
.ov[hidden]{display:none}
.mb{background:var(--card);color:var(--text);border-radius:16px;width:100%;max-width:560px;max-height:88vh;overflow:auto;position:relative;border:1px solid var(--line)}
.mh{display:flex;gap:12px;align-items:center;padding:14px 48px 12px 16px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--card);z-index:1}
.mh .av{width:52px;height:52px;flex:none;font-size:22px}
.mh .st{font-size:16px}
.mx{position:absolute;top:10px;right:10px;width:32px;height:32px;border-radius:50%;border:1px solid var(--line);background:var(--bg);color:var(--text);font-size:18px;line-height:1;cursor:pointer;z-index:2}
.mc{padding:2px 16px 18px}
.mc h3{font-size:13px;color:var(--mute);margin:16px 0 6px;display:flex;justify-content:space-between;align-items:center;gap:8px}
.mc h3 select{padding:4px 8px;font-size:13px}
.bp{display:grid;grid-template-columns:repeat(auto-fill,minmax(74px,1fr));gap:6px}
.bp div{background:var(--bg);border-radius:8px;padding:5px 8px;font-size:12px;color:var(--mute)}.bp b{display:block;font-size:15px;color:var(--text)}
.ski{border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:8px 0}
.skh{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:14px}
.bd{font-size:11px;padding:1px 7px;border-radius:999px;background:var(--bg);border:1px solid var(--line);color:var(--mute)}
.sd{font-size:12px;color:var(--mute);margin-top:4px;white-space:pre-line}
.pt{font-size:13px;line-height:1.6;margin-top:6px}.pt small{display:block;color:var(--mute);font-size:12px}
.vr{border-left:3px solid var(--line);padding-left:10px;margin-top:8px}
'''
CSS+=r"""
.pb{position:absolute;top:6px;right:6px;width:30px;height:30px;border-radius:50%;border:1px solid var(--line);background:var(--bg);color:var(--text);font-size:17px;line-height:1;cursor:pointer;padding:0;display:grid;place-items:center}
.pb[aria-pressed="true"]{background:var(--acc);color:var(--accT);border-color:var(--acc)}
.pb.pbm{position:static;width:auto;height:auto;border-radius:999px;padding:4px 12px;font-size:12px;margin-top:6px;display:inline-block}
.pbar{position:fixed;left:0;right:0;bottom:0;z-index:40;padding:0 8px calc(8px + env(safe-area-inset-bottom,0px));pointer-events:none}
.pin{pointer-events:auto;max-width:900px;margin:0 auto;background:color-mix(in srgb,var(--card) 88%,transparent);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border:1px solid var(--line);border-radius:14px;box-shadow:0 -4px 18px rgba(0,0,0,.18);padding:8px 10px;overflow:hidden}
.ph{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.ph b{font-size:14px}.ph .pc{font-size:13px;color:var(--mute)}.ph .gap{flex:1}.ph .hn{font-size:12px;color:var(--acc)}
.pbtn{border:1px solid var(--line);background:var(--bg);color:var(--text);border-radius:999px;padding:6px 14px;font-size:13px;cursor:pointer;min-height:34px}
.pbtn.main{background:var(--acc);color:var(--accT);border-color:var(--acc);font-weight:700}
.pbody{margin-top:8px;max-height:52vh;overflow-y:auto;overflow-x:hidden}
.pbar[data-open="0"] .pbody,.pbar[data-open="0"] #pclr,.pbar[data-open="0"] #pshr{display:none}
.pslots{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
.sl{position:relative;aspect-ratio:1;width:100%;min-width:0;border-radius:10px;border:2px dashed var(--line);background:var(--bg);color:var(--mute);font-size:13px;padding:0;cursor:pointer;display:grid;place-items:center;overflow:hidden}
.sl[data-f="1"]{border-style:solid;border-color:var(--ring,var(--line))}
.sl img,.sl .av{width:100%;height:100%;border-radius:0;box-shadow:none;object-fit:cover;font-size:20px}
.sl i{position:absolute;right:2px;bottom:2px;font-style:normal;font-size:10px;line-height:1;background:rgba(0,0,0,.6);color:#fff;border-radius:6px;padding:2px 4px}
.psum{margin-top:8px;display:grid;gap:6px}
.pg{display:flex;gap:6px;align-items:flex-start;min-width:0}
.pg>span{flex:none;font-size:12px;color:var(--mute);width:64px;padding-top:6px}
.pgc{display:flex;flex-wrap:wrap;gap:6px;min-width:0;flex:1}
.tc{border:1px solid var(--line);background:var(--bg);color:var(--text);border-radius:999px;padding:4px 10px;font-size:12px;white-space:nowrap;cursor:pointer;min-height:30px}
.tc small{opacity:.7}
.tc[aria-pressed="true"]{background:var(--acc);color:var(--accT);border-color:var(--acc)}
.pdet{margin-top:6px;font-size:12px;color:var(--mute);line-height:1.6;overflow-wrap:anywhere}
.pe{font-size:12px;color:var(--mute);padding:6px 2px}
.mb{overflow-x:hidden}.mb .pt,.mb .sd,.mb .skh,.mb .tg{overflow-wrap:anywhere}
@media (pointer:coarse){.pb{width:36px;height:36px;font-size:19px}.tc{min-height:36px;padding:6px 12px}.pbtn{min-height:40px}}
@media (max-width:767px){
 .pgc{flex-wrap:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;scrollbar-width:thin;padding-bottom:4px}
 .pg>span{width:52px}
 .pbar{padding:0 4px calc(4px + env(safe-area-inset-bottom,0px))}
 .ov{padding:0;align-items:flex-end}
 .mb{max-width:100%;width:100%;max-height:92vh;border-radius:16px 16px 0 0;border-left:0;border-right:0}
 .grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
}
"""
CSS+=r"""
.inl{margin:8px 0 14px;padding:10px;border:1px solid var(--acc);border-radius:12px;background:color-mix(in srgb,var(--card) 80%,transparent)}
.ih{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:10px;font-size:14px}
.ih span{color:var(--mute);font-size:13px;flex:1;min-width:90px}
.inl .grid{min-width:0}
.ih small{font-weight:400;color:var(--mute)}
.note a{color:var(--acc)}
"""
CSS+=r"""
.top{position:fixed;right:max(12px,env(safe-area-inset-right,0px));bottom:calc(var(--pbh,56px) + 14px);width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:var(--acc);color:var(--accT);font-size:20px;line-height:1;cursor:pointer;z-index:45;box-shadow:0 2px 10px rgba(0,0,0,.25);opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .2s,transform .2s;padding:0}
.top[data-show="1"]{opacity:1;pointer-events:auto;transform:none}
.pbtn:disabled{opacity:.45;cursor:default}
"""
CSS+=r"""
.ob{position:absolute;top:6px;right:42px;width:30px;height:30px;border-radius:50%;border:1px solid var(--line);background:var(--bg);color:var(--mute);font-size:16px;line-height:1;cursor:pointer;padding:0;display:grid;place-items:center}
.ob[aria-pressed="true"]{color:#e0a800;border-color:#e0a800}
.c.own{border-color:#e0a800}
body.has-own .c:not(.own){opacity:.5}body.has-own .c:not(.own):hover{opacity:.85}
.omsg{font-size:12px;color:var(--acc);flex-basis:100%}
.pbtn.sm{padding:4px 12px;font-size:12px;min-height:30px}
@media (pointer:coarse){.ob{width:36px;height:36px;right:48px;font-size:18px}}
"""
CSS+=r"""
.tc.gp{border-style:dashed;color:var(--mute)}.tc.gp[aria-pressed="true"]{color:var(--accT)}
.tc.cd{max-width:100%;overflow:hidden;text-overflow:ellipsis}
"""
CSS+=r"""
.tc.cd{flex:none}
.pgc.cands{flex-wrap:wrap;overflow:visible}
@media (max-width:767px){.pg{flex-direction:column;gap:4px}.pg>span{width:auto;padding-top:0}}
"""
CSS+=r"""
.pb.dup{opacity:.4}
"""
CSS+=r"""
.help{border:1px solid var(--line);background:var(--card);border-radius:12px;padding:10px 14px;margin:0 0 14px}
.help-h{display:flex;align-items:center;justify-content:space-between;gap:8px}
.help-h b{font-size:14px}
.help ol{margin:8px 0 0;padding-left:1.5em;font-size:13px;line-height:1.7;color:var(--mute)}
.help li{margin:3px 0}.help li b{color:var(--text)}
.help .more{margin:4px 0 0;font-size:12px;color:var(--mute)}
.help[data-open="0"] li:nth-child(n+3){display:none}
.help[data-open="1"] .more{display:none}
.foot{max-width:900px;margin:0 auto;padding:0 16px 24px}
.foot .note{margin:0}
"""
CSS+=r"""
.mnv{display:flex;align-items:center;gap:4px;margin-left:auto;flex:none}
.mnv button{width:34px;height:34px;border-radius:50%;border:1px solid var(--line);background:var(--in);color:var(--text);font-size:18px;line-height:1;cursor:pointer;padding:0}
.mnv button:disabled{opacity:.35;cursor:default}
.mnv span{font-size:11px;color:var(--mute);min-width:44px;text-align:center}
@media (max-width:420px){.mnv span{display:none}}
#ssrow input{flex:1;min-width:180px;max-width:360px}
.tsave{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:8px}
.tsave .tl{font-size:12px;color:var(--mute);flex:none}
.tsave select{flex:1;min-width:120px;max-width:100%}
"""
CSS+=r"""
.orig{display:inline-block;font-size:11px;line-height:1.5;padding:0 7px;border-radius:999px;border:1px solid var(--star);color:var(--star);margin-left:4px;vertical-align:1px;white-space:nowrap}
.chip small{opacity:.7}
"""
CSS+=r"""
.foot .note b{font-size:13px;color:var(--text)}
.foot .note ul{margin:6px 0 0;padding-left:1.3em;font-size:12px;line-height:1.8;color:var(--mute)}
.foot .note li{margin:3px 0;overflow-wrap:anywhere}
"""
CSS+=r"""
.sep{display:inline-block;width:1px;height:18px;background:var(--line);margin:0 6px;vertical-align:middle;align-self:center}
.caps{display:flex;flex-wrap:wrap;gap:4px;justify-content:center;margin-top:4px;width:100%}
.cap{display:inline-block;font-size:11px;line-height:1.5;padding:1px 8px;border-radius:999px;background:var(--in);border:1px solid var(--line);color:var(--text);max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cap[hidden]{display:none}
.cap-more{cursor:pointer;color:var(--accx);border-color:var(--acc);background:transparent;font-family:inherit}
"""
CSS+=r"""
#tlwrap{margin-top:8px}
.tl-nav{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:4px 0 10px}
.tl-y{margin:0 0 14px}
.tl-h{display:flex;align-items:center;gap:8px;cursor:pointer;user-select:none}
.tl-yh{position:sticky;top:0;z-index:6;background:var(--bg);padding:8px 4px;border-bottom:1px solid var(--line);font-size:15px}
.tl-mh{position:sticky;top:41px;z-index:5;background:var(--bg);padding:6px 4px;font-size:14px}
.tl-arr{width:1em;color:var(--mute);flex:none}
.tl-c,.tl-n{font-size:12px;color:var(--mute)}
.tl-bar{display:inline-flex;width:90px;height:8px;border-radius:99px;overflow:hidden;background:var(--in);flex:none}
.tl-bar i{display:block;height:100%}
.tl-m{margin:6px 0 10px 8px}
.tl-d{margin:6px 0 8px 8px}
.tl-dh{display:flex;gap:8px;align-items:center;font-size:12px;color:var(--mute);padding:4px 2px}
.orig.newc{color:var(--accx);border-color:var(--accx)}
@media (max-width:520px){.tl-n{display:none}.tl-bar{width:60px}.tl-m,.tl-d{margin-left:2px}}
"""
CSS+=r"""
#tlbar{margin-top:6px;align-items:center}
.cysort{display:inline-flex;gap:6px;align-items:center;font-size:12px;color:var(--mute);margin-left:auto}
.cy-note{font-size:12px;color:var(--mute);margin:8px 0 4px;line-height:1.6}
.cy-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:10px;margin-top:8px}
.cy-c{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;min-width:0}
.cy-top{display:flex;gap:10px;align-items:center}
.cy-top .av{width:52px;height:52px;flex:none;font-size:22px}
.cy-name{font-size:15px;font-weight:700}.cy-unit{font-size:11px;color:var(--mute);font-weight:400;margin-left:6px}
.cy-latest,.cy-meta{font-size:12px;color:var(--mute);line-height:1.6;overflow-wrap:anywhere}
.cy-since{font-size:14px;color:var(--text)}.cy-since b{color:var(--accx);font-size:16px}
.cy-list{list-style:none;margin:10px 0 0;padding:0;font-size:12px}
.cy-list li{display:flex;align-items:center;gap:6px;padding:3px 0;cursor:pointer;min-width:0}
.cy-list li span{overflow-wrap:anywhere}
.cy-list li small{color:var(--mute);margin-left:auto;white-space:nowrap}
.cy-list .cy-gap{cursor:default;color:var(--accx);padding:1px 0 1px 10px;font-size:11px}
@media (max-width:520px){.cy-grid{grid-template-columns:1fr}.cysort{margin-left:0}}
"""
JS=r'''
const TY=__TY__,TG=__TG__,ST=__ST__,TM=__TM__;
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const nf=x=>(x==null?'—':(Math.round(x*100)/100).toLocaleString('en-US',{maximumFractionDigits:2}));
const pc=x=>nf(x*100)+'%';
const PCT=/(AttackUp|CriticalRateUp|CriticalDamageUp|DefenseDown|DefenseUp|Fragile|AttackDown|^ResistDown$|DamageRateUp|MindEye|BuffCharge|DamageUpByOverDrive|Mark$|HealDpRate|ReviveDpRate|ShadowClone|GiveAttackBuffUp|GiveDefenseDebuffUp|GiveHealUp|GiveDebuffUp|HealDown)/;
const rg=(p,f)=>p[1]>0&&p[1]!==p[0]?f(p[0])+' ~ '+f(p[1]):f(p[0]);
function dur(ef){if(!ef)return'';const c=ef[0],v=ef[1];if(c==='Eternal')return'永久';if(c==='OverDriveEnd')return'OD 期間';const u={Count:'次',PlayerTurnEnd:'回合',EnemyTurnEnd:'敵方回合',EnemyTurnStart:'敵方回合'}[c];return u?(v||1)+' '+u:''}
const SHOWVAL=false; /* 技能效果的數值（威力、對DP／HP／破壞率倍率、增益／減益百分比、「達N時為最大」）；改成 true 即可恢復顯示 */
const SHOWLV=false; /* 技能等級下拉選單與「Lv.N」標示；改成 true 即可恢復 */
function partHTML(p,lv){
  const nm=(p.el?p.el+'屬性 ':'')+(TY[p.t]||p.t);let pw=p.p,val='',meta=[];
  if(p.L){const ks=Object.keys(p.L).map(Number),k=Math.min(lv,Math.max(...ks));pw=p.L[k]||pw}
  const atk=/Attack/.test(p.t)&&!/Up|Down|Buff|Condition/.test(p.t);
  if(atk){if(SHOWVAL){val='威力 <b>'+nf(pw[0])+' ~ '+nf(pw[1])+'</b>';if(p.m)meta.push('對DP ×'+nf(p.m[0])+'　對HP ×'+nf(p.m[1])+'　破壞率 ×'+nf(p.m[2]))}if(p.at)meta.push(p.at+'屬性攻擊')}
  else if(p.t==='Funnel'&&p.v)val='<b>'+pc(p.v[0])+'</b> × '+nf(pw[0])+' 次追擊';
  else if(PCT.test(p.t))val='<b>'+rg(pw,pc)+'</b>';
  else if(pw&&(pw[0]||pw[1]))val='<b>'+rg(pw,nf)+'</b>';
  if(!SHOWVAL)val='';
  const d=dur(p.ef);if(d)meta.push('持續 '+d);
  if(p.tg)meta.push('對象：'+(TG[p.tg.toLowerCase()]||p.tg));
  if(p.th&&p.sw)meta.push('依 '+Object.entries(p.sw).map(([k,v])=>(ST[k]||k)+'×'+v).join('＋')+' 提升'+(SHOWVAL?'，達 '+p.th+' 時為最大':''));
  let h='<div class="pt"><span>'+esc(nm)+'</span> '+val+(meta.length?'<small>'+meta.map(esc).join('　·　').replace(/&lt;b&gt;/g,'')+'</small>':'')+'</div>';
  if(p.vr)h+=p.vr.map(v=>'<div class="vr"><div class="skh"><b>'+esc(v.n)+'</b>'+(v.hit>0?'<span class="bd">'+v.hit+' 連擊</span>':'')+'</div>'+(v.d?'<div class="sd">'+esc(v.d)+'</div>':'')+v.ps.map(x=>partHTML(x,lv)).join('')+'</div>').join('');
  return h}
function skHTML(s,lv){
  const L=Math.min(lv,s.ml||1);
  return '<div class="ski"><div class="skh"><b>'+esc(s.n)+'</b>'+(s.cost!=null&&s.ct?'<span class="bd sp">'+esc(String(s.ct).toUpperCase()==='TOKEN'?'象徵':String(s.ct).toUpperCase())+' '+s.cost+'</span>':'')+(s.hit>0?'<span class="bd">攻擊 '+s.hit+' 次</span>':'')+'<span class="bd">'+esc(TG[(s.tg||'').toLowerCase()]||s.tg||'')+'</span>'+(SHOWLV?'<span class="bd">Lv.'+L+(L===s.ml?'（滿）':'')+'</span>':'')+'</div>'+(s.d?'<div class="sd">'+esc(s.d)+'</div>':'')+s.ps.map(p=>partHTML(p,L)).join('')+'</div>'}
document.body.insertAdjacentHTML('beforeend','<div class="ov" id="md" hidden><div class="mb" role="dialog" aria-modal="true"><button class="mx" id="mx" type="button" aria-label="關閉">×</button><div id="mbody"></div></div></div>');
let CUR=null;
function drawSk(){const lv=+gid('lvsel').value,db=DB[CUR];gid('skl').innerHTML=db.sk.map(s=>skHTML(s,lv)).join('')||'<div class="hint">無主動技能資料</div>'}
function openM(k,ctx,keep){
  const d=D.find(x=>x.k===k),db=DB[k];CUR=k;
  if(ctx)NAV=ctx;if(!NAV.includes(k))NAV=D.map(x=>x.k);NAVI=NAV.indexOf(k);if(!keep)LVSEL=0;
  const mx=Math.max(1,...db.sk.map(s=>s.ml||1)),SEL=keep&&LVSEL?Math.min(LVSEL,mx):mx;
  const navHTML='<div class="mnv"><button type="button" id="mprev" aria-label="上一個戰型"'+(NAVI<=0?' disabled':'')+'>‹</button><span>'+(NAVI+1)+'/'+NAV.length+'</span><button type="button" id="mnext" aria-label="下一個戰型"'+(NAVI>=NAV.length-1?' disabled':'')+'>›</button></div>';
  const bp=['dp','hp','sp','str','dex','con','spr','wis','luk'].filter(x=>db.bp[x]).map(x=>'<div>'+(ST[x]||x)+'<b>'+nf(db.bp[x])+'</b></div>').join('')||'<div class="hint">無加成</div>';
  const opts=Array.from({length:mx},(_,i)=>'<option value="'+(i+1)+'"'+(i+1===SEL?' selected':'')+'>Lv.'+(i+1)+(i+1===mx?'（滿等）':'')+'</option>').join('');
  gid('mbody').innerHTML='<div class="mh">'+(IMGS[k]?'<img class="av" alt="" style="--ring:var(--'+d.e[0]+')" src="data:image/jpeg;base64,'+IMGS[k]+'">':'<div class="av" style="background:var(--'+d.e[0]+')">'+d.c[0]+'</div>')+'<div><div class="st">'+esc(d.s)+'</div><div class="ch">'+esc(d.c)+(db.og?' <span class="orig">原皮</span>':'')+' <span class="rb" data-r="'+d.ra+'" style="position:static">'+d.ra+'</span></div><div class="tg">'+d.u+' · '+d.e.join('/')+'屬性 · '+d.w+' · '+d.r+' · 實裝 '+db.rel+'</div><button class="pb pbm" type="button" data-p="'+k+'"></button></div>'+navHTML+'</div><div class="mc"><div class="tg">日文名：'+esc(db.nj)+'</div><h3>基礎屬性</h3><div class="bp">'+bp+'</div><h3>固有被動</h3>'+(db.pas.map(p=>'<div class="ski"><div class="skh"><b>'+esc(p.n)+'</b>'+(p.tm?'<span class="bd">'+esc((TM[p.tm]||p.tm).replace('%turn%','N'))+'</span>':'')+'</div>'+(p.d?'<div class="sd">'+esc(p.d)+'</div>':'')+p.ps.map(x=>partHTML(x,1)).join('')+'</div>').join('')||'<div class="hint">無被動資料</div>')+'<h3><span>主動技能</span><label'+(SHOWLV?'':' hidden')+'>技能等級 <select id="lvsel">'+opts+'</select></label></h3><div id="skl"></div><h3>限界突破加成</h3>'+lbHTML(db)+'</div>';
  gid('lvsel').onchange=()=>{LVSEL=+gid('lvsel').value;drawSk()};gid('mprev').onclick=()=>navM(-1);gid('mnext').onclick=()=>navM(1);drawSk();syncPb();gid('md').hidden=false;document.body.style.overflow='hidden';gid('md').querySelector('.mb').scrollTop=0}
function closeM(){gid('md').hidden=true;document.body.style.overflow=''}
gid('mx').onclick=closeM;gid('md').onclick=e=>{if(e.target===gid('md'))closeM()};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!gid('md').hidden)closeM()});
const openC=e=>{const mo=e.target.closest('.cap-more');if(mo){const open=mo.getAttribute('aria-expanded')==='true';mo.parentElement.querySelectorAll('.cap[data-x]').forEach(x=>x.hidden=open);mo.setAttribute('aria-expanded',String(!open));mo.textContent=open?'+'+mo.dataset.n:'收起';return}const o=e.target.closest('.ob');if(o){toggleOwn(+o.dataset.o);return}const b=e.target.closest('.pb');if(b){toggleP(+b.dataset.p);return}const c=e.target.closest('.c[data-k]');if(c)openM(+c.dataset.k,(c.closest('#tlwrap')?[...gid('tlwrap').querySelectorAll('.c[data-k]')]:[...c.parentElement.children].filter(x=>x.classList.contains('c')&&x.dataset.k!==undefined)).map(x=>+x.dataset.k))};
gid('list').addEventListener('click',openC);gid('sk-list').addEventListener('click',openC);gid('sk-body').addEventListener('click',openC);
'''
JS+=r'''
const PGN=(()=>{const m=new Map(),ord=new Map();let n=0;for(const [name,isEl,list] of GROUPS){for(const x of list){const ks=isEl?ELS.map(e=>e+':'+x):[x];for(const k of ks){m.set(k,name);ord.set(k,n++)}}}return{m,ord,names:[...new Set(GROUPS.map(g=>g[0]))]}})();
const tagLabel=k=>{const i=k.indexOf(':');if(i<0)return k;const e=k.slice(0,i),r=k.slice(i+1);return r==='屬性印記'?e+'之印':e+r};
const savePT=()=>{try{localStorage.setItem('hbr_party',JSON.stringify(PT))}catch(e){}};
let PSEL=null,HINT='';
document.body.insertAdjacentHTML('beforeend','<div class="pbar" id="pbar" data-open="0"><div class="pin"><div class="ph"><b>編隊</b><span class="pc" id="pcnt"></span><span class="hn" id="phint"></span><span class="gap"></span><button class="pbtn" id="pclr" type="button">清空</button><button class="pbtn" id="pshr" type="button">分享連結</button><button class="pbtn main" id="ptog" type="button" aria-expanded="false">展開 ▴</button></div><div class="pbody"><div class="pslots" id="pslots"></div><div class="tsave" id="tsave"></div><div class="psum" id="psum"></div><div class="pdet" id="pdet"></div><div class="psum" id="pgap"></div></div></div></div>');
function syncPb(){const tc=new Set(PT.map(CH));document.querySelectorAll('.pb').forEach(b=>{const on=PT.includes(+b.dataset.p),m=b.classList.contains('pbm'),dup=!on&&tc.has(CH(+b.dataset.p));b.classList.toggle('dup',dup);b.textContent=m?(on?'✓ 已在編隊（點擊移除）':'＋ 加入編隊'):(on?'✓':'+');b.setAttribute('aria-pressed',on);b.title=on?'已加入編隊，再點一次取消':dup?'同角色已在隊伍中，不可重複':'加入編隊'})}
function drawParty(){
  gid('pcnt').textContent='已選 '+PT.length+'/6 人';gid('phint').textContent=HINT;
  gid('pslots').innerHTML=Array.from({length:6},(_,i)=>{const k=PT[i];if(k==null)return'<button class="sl" type="button" disabled aria-label="空位 '+(i+1)+'">'+(i+1)+'</button>';const d=D.find(x=>x.k===k);return'<button class="sl" type="button" data-f="1" data-p="'+k+'" style="--ring:var(--'+d.e[0]+')" title="'+esc(d.c+'／'+d.s)+'（點擊移除）" aria-label="移除 '+esc(d.s)+'">'+(IMGS[k]?'<img alt="" src="data:image/jpeg;base64,'+IMGS[k]+'">':'<div class="av" style="background:var(--'+d.e[0]+')">'+d.c[0]+'</div>')+'<i>×</i></button>'}).join('');
  const prov=new Map();
  for(const k of PT){const d=D.find(x=>x.k===k);for(const t of (SK[k]||[])){if(!prov.has(t))prov.set(t,[]);prov.get(t).push(d.c+'（'+d.s+'）')}}
  if(PSEL&&!prov.has(PSEL))PSEL=null;
  const by={};for(const t of prov.keys()){const g=PGN.m.get(t)||'其他';(by[g]=by[g]||[]).push(t)}
  const names=[...PGN.names,'其他'].filter(n=>by[n]);
  gid('psum').innerHTML=names.length?names.map(n=>'<div class="pg"><span>'+esc(n)+'</span><div class="pgc">'+by[n].sort((a,b)=>(PGN.ord.get(a)??9999)-(PGN.ord.get(b)??9999)).map(t=>'<button class="tc" type="button" data-t="'+esc(t)+'" aria-pressed="'+(t===PSEL)+'" title="提供者：'+esc(prov.get(t).join('、'))+'">'+esc(tagLabel(t))+' <small>×'+prov.get(t).length+'</small></button>').join('')+'</div></div>').join(''):'<div class="pe">'+(PT.length?'選中的戰型目前沒有效果標籤資料。':'點擊卡片右上角的「＋」加入戰型，這裡會彙整隊伍擁有的所有 Buff / Debuff。')+'</div>';
  gid('pdet').textContent=PSEL?'「'+tagLabel(PSEL)+'」提供者：'+prov.get(PSEL).join('、'):(names.length?'點擊（或滑鼠懸停）標籤，可查看由哪幾位提供。':'');
  drawGap();syncPb();fitBar()}
function fitBar(){const h=gid('pbar').offsetHeight;document.body.style.paddingBottom=(h+8)+'px';document.documentElement.style.setProperty('--pbh',h+'px')}
var _CHM=null;function CH(k){if(!_CHM)_CHM=new Map(D.map(d=>[d.k,d.c]));return _CHM.get(k)}
function ptDedupe(){const seen=new Set();PT=PT.filter(k=>{const c=CH(k);if(c==null||seen.has(c))return false;seen.add(c);return true})}
function toggleP(k){const i=PT.indexOf(k);HINT='';const hint=t=>{HINT=t;setTimeout(()=>{HINT='';gid('phint').textContent=''},2400)};
  if(i>=0)PT.splice(i,1);
  else if(PT.length>=6)hint('隊伍已滿 6 人');
  else{const c=CH(k);if(PT.some(p=>CH(p)===c))hint('同角色不可重複：隊伍已有「'+c+'」的戰型');else PT.push(k)}
  savePT();drawParty()}
gid('pslots').onclick=e=>{const b=e.target.closest('.sl[data-p]');if(b)toggleP(+b.dataset.p)};
gid('psum').onclick=e=>{const b=e.target.closest('.tc');if(!b)return;PSEL=PSEL===b.dataset.t?null:b.dataset.t;drawParty()};
gid('pclr').onclick=()=>{PT.length=0;PSEL=null;savePT();drawParty()};
gid('ptog').onclick=()=>{const o=gid('pbar').dataset.open==='1';gid('pbar').dataset.open=o?'0':'1';gid('ptog').textContent=o?'展開 ▴':'收合 ▾';gid('ptog').setAttribute('aria-expanded',!o);fitBar()};
gid('md').addEventListener('click',e=>{const b=e.target.closest('.pb');if(b)toggleP(+b.dataset.p)});
window.addEventListener('resize',fitBar);if(window.ResizeObserver)new ResizeObserver(fitBar).observe(gid('pbar'));
const CORE=[['屬性超越(Admiral)',/屬性超越\(Admiral\)/],['心眼',/^心眼$/],['脆弱',/^脆弱/],['防禦力下降',/防禦力下降/],['抗性下降',/抗性(下降|消除)/],['技能攻擊力上升',/技能攻擊力上升/],['暴擊率上升',/暴擊率上升/],['暴擊傷害上升',/暴擊傷害上升/],['連擊',/連擊/],['士氣',/^士氣$/],['屬性場地',/場地/],['DP回復',/^(DP回復|持續DP回復|DP吸收)$/],['SP回復',/^SP回復$/],['追加回合',/^追加回合$/]];
const hasCat=(k,re)=>(SK[k]||[]).some(t=>re.test(t));
let PGAP=null,GALL=false,GEL=new Set(),GUN=new Set(),GLIM=12;
function drawGap(){
  const el=gid('pgap');if(!PT.length){el.innerHTML='';PGAP=null;return}
  const miss=CORE.filter(([n,re])=>!PT.some(k=>hasCat(k,re)));
  if(PGAP&&!miss.some(m=>m[0]===PGAP))PGAP=null;
  let h='<div class="pg"><span>缺少</span><div class="pgc">'+(miss.length?miss.map(([n])=>'<button class="tc gp" type="button" data-g="'+n+'" aria-pressed="'+(n===PGAP)+'">'+n+'</button>').join(''):'<span class="pe">核心功能已齊全</span>')+'</div></div>';
  if(PGAP){
    const re=CORE.find(c=>c[0]===PGAP)[1],useOwn=OWN.size>0&&!GALL;
    const tc=new Set(PT.map(CH));const c=D.filter(d=>!tc.has(d.c)&&(!useOwn||OWN.has(d.k))&&hasCat(d.k,re));
    const eC={},uC={};for(const d of c){for(const e of d.e)eC[e]=(eC[e]||0)+1;uC[d.u]=(uC[d.u]||0)+1}
    const c2=c.filter(d=>(!GEL.size||d.e.some(e=>GEL.has(e)))&&(!GUN.size||GUN.has(d.u)));
    h+='<div class="pdet">可補「'+PGAP+'」的戰型（'+(useOwn?'僅限你持有的':'全部戰型')+'，符合 '+c2.length+' / '+c.length+' 個）'+(OWN.size?' <button class="tc" type="button" data-gall="1">'+(useOwn?'改看全部':'只看持有')+'</button>':'')+'</div>';
    const row=(label,attr,order,cnt,set)=>'<div class="pg"><span>'+label+'</span><div class="pgc">'+order.filter(x=>cnt[x]||set.has(x)).map(x=>'<button class="tc" type="button" data-'+attr+'="'+x+'" aria-pressed="'+set.has(x)+'">'+x+' <small>'+(cnt[x]||0)+'</small></button>').join('')+'</div></div>';
    h+=row('屬性','ge',ELS,eC,GEL)+row('部隊','gu',UO,uC,GUN);
    h+=c2.length?'<div class="pg"><span>點擊加入</span><div class="pgc cands">'+c2.slice(0,GLIM).map(d=>'<button class="tc cd" type="button" data-add="'+d.k+'" title="'+esc(d.c+'／'+d.s)+'">＋ '+esc(d.c)+' <small>'+esc(d.s)+' · '+d.e.join('/')+' · '+d.u+'</small></button>').join('')+(c2.length>GLIM?'<button class="tc" type="button" data-more="1">再顯示 12 個</button>':'')+'</div></div>':'<div class="pe">沒有符合的戰型。</div>';
  }
  el.innerHTML=h}
gid('pgap').onclick=e=>{const t=e.target;const g=t.closest('[data-g]');if(g){PGAP=PGAP===g.dataset.g?null:g.dataset.g;GEL.clear();GUN.clear();GLIM=12;drawGap();fitBar();return}
  if(t.closest('[data-gall]')){GALL=!GALL;GLIM=12;drawGap();fitBar();return}
  const ge=t.closest('[data-ge]');if(ge){const v=ge.dataset.ge;GEL.has(v)?GEL.delete(v):GEL.add(v);GLIM=12;drawGap();fitBar();return}
  const gu=t.closest('[data-gu]');if(gu){const v=gu.dataset.gu;GUN.has(v)?GUN.delete(v):GUN.add(v);GLIM=12;drawGap();fitBar();return}
  if(t.closest('[data-more]')){GLIM+=12;drawGap();fitBar();return}
  const a=t.closest('[data-add]');if(a)toggleP(+a.dataset.add)};
document.body.insertAdjacentHTML('beforeend','<button class="bot" id="bot" type="button" aria-label="滑到最底部" title="滑到最底部" data-show="0">↓</button><button class="top" id="top" type="button" aria-label="回到頂部" title="回到頂部" data-show="0">↑</button>');
(()=>{const t=gid('top'),b=gid('bot');let q=false;const sm=()=>(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)?'auto':'smooth';
const upd=()=>{q=false;const H=window.innerHeight,y=window.scrollY,tot=document.documentElement.scrollHeight;t.dataset.show=y>H?'1':'0';b.dataset.show=(tot-y-H>H)?'1':'0'};
const sched=()=>{if(!q){q=true;requestAnimationFrame(upd)}};
window.addEventListener('scroll',sched,{passive:true});window.addEventListener('resize',sched);if(window.ResizeObserver)new ResizeObserver(sched).observe(document.body);
t.onclick=()=>window.scrollTo({top:0,behavior:sm()});
b.onclick=()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:sm()});upd()})();
drawParty();
'''
JS+=r'''
function ownOk(d){return OWNF==='all'||(OWNF==='own')===OWN.has(d.k)}
function okey(d){return d.c+'|'+d.s}
function ownBody(){document.body.classList.toggle('has-own',OWN.size>0)}
function ownSave(){try{localStorage.setItem('hbr_owned',JSON.stringify(D.filter(d=>OWN.has(d.k)).map(okey)))}catch(e){}}
function ownLoad(){try{const a=JSON.parse(localStorage.getItem('hbr_owned')||'[]'),m=new Map(D.map(d=>[okey(d),d.k]));for(const [a2,k2] of aliasPairs())m.set(a2,k2);OWN=new Set(a.map(x=>m.get(x)).filter(x=>x!=null))}catch(e){OWN=new Set()}ownBody()}
let OMSG='',OT=0;
function omsg(t){OMSG=t;drawOwn();clearTimeout(OT);OT=setTimeout(()=>{OMSG='';drawOwn()},4000)}
function drawOwn(){
  const n=OWN.size;
  const f='<span class="lbl">持有</span>'+[['all','全部（'+D.length+'）'],['own','僅已持有（'+n+'）'],['not','僅未持有（'+(D.length-n)+'）']].map(([v,t])=>'<button class="chip" type="button" data-of="'+v+'" aria-pressed="'+(OWNF===v)+'">'+t+'</button>').join('');
  const m='<span class="lbl">備份</span><button class="pbtn sm" type="button" data-oa="copy">複製已持有清單</button><button class="pbtn sm" type="button" data-oa="exp">匯出紀錄</button><button class="pbtn sm" type="button" data-oa="imp">匯入紀錄</button><button class="pbtn sm" type="button" data-oa="clr"'+(n?'':' disabled')+'>清空持有紀錄</button>'+(OMSG?'<span class="omsg">'+esc(OMSG)+'</span>':'');
  for(const [id,x] of [['own1',f],['own2',f],['own3',m]]){const e=gid(id);if(e)e.innerHTML=x}
  drawGap();fitBar()}
function toggleOwn(k){
  OWN.has(k)?OWN.delete(k):OWN.add(k);ownSave();ownBody();
  if(OWNF==='all')document.querySelectorAll('.ob[data-o="'+k+'"]').forEach(b=>{const on=OWN.has(k);b.setAttribute('aria-pressed',on);b.textContent=on?'★':'☆';b.title=on?'已持有（再點取消）':'標記為已持有';b.closest('.c').classList.toggle('own',on)});
  else{render();renderSk()}
  drawOwn()}
const RORD={'彩SS':0,SS:1,S:2,A:3};
const ownList=()=>D.filter(d=>OWN.has(d.k)).sort((a,b)=>UO.indexOf(a.u)-UO.indexOf(b.u)||a.c.localeCompare(b.c,'zh-Hant')||RORD[a.ra]-RORD[b.ra]);
async function copyText(t){try{await navigator.clipboard.writeText(t);return true}catch(e){const ta=document.createElement('textarea');ta.value=t;ta.style.cssText='position:fixed;top:0;opacity:0';document.body.appendChild(ta);ta.select();let ok=false;try{ok=document.execCommand('copy')}catch(x){}ta.remove();return ok}}
function ownExport(){const o={app:'hbr-zukan',version:1,exported:new Date().toISOString(),count:OWN.size,owned:ownList().map(okey),teams:TEAMS};const u=URL.createObjectURL(new Blob([JSON.stringify(o,null,1)],{type:'application/json'})),a=document.createElement('a');a.href=u;a.download='hbr_owned_'+todayJST()+'.json';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),2000);omsg('已匯出 '+OWN.size+' 筆持有紀錄')}
function ownImport(text){
  let o;try{o=JSON.parse(text)}catch(e){omsg('匯入失敗：不是有效的 JSON 檔');return}
  const a=Array.isArray(o)?o:(o&&Array.isArray(o.owned)?o.owned:null);if(!a){omsg('匯入失敗：找不到持有清單');return}
  const m=new Map(D.map(d=>[okey(d),d.k])),ks=[];for(const [a2,k2] of aliasPairs())m.set(a2,k2);let miss=0;
  for(const x of a){const key=typeof x==='string'?x:(x&&x.c&&x.s?x.c+'|'+x.s:'');const k=m.get(key);k==null?miss++:ks.push(k)}
  if(!ks.length){omsg('匯入失敗：沒有對應到任何戰型');return}
  if(OWN.size&&!confirm('匯入會以檔案內容取代目前 '+OWN.size+' 筆持有紀錄，確定嗎？'))return;
  OWN=new Set(ks);ownSave();ownBody();render();renderSk();drawOwn();
  let tn=0;if(Array.isArray(o.teams)){for(const t of o.teams){if(!t||typeof t.n!=='string'||!Array.isArray(t.t))continue;const v={n:t.n.slice(0,20),t:t.t.filter(x=>typeof x==='string').slice(0,6)},i=TEAMS.findIndex(x=>x.n===v.n);if(i>=0)TEAMS[i]=v;else if(TEAMS.length<20)TEAMS.push(v);else continue;tn++}saveTeams();drawTeams()}
  omsg('已匯入 '+ks.length+' 筆'+(tn?'，編隊存檔 '+tn+' 組':'')+(miss?'，另有 '+miss+' 筆找不到對應戰型':''))}
document.body.insertAdjacentHTML('beforeend','<input type="file" id="ofile" accept=".json,application/json" hidden>');
gid('ofile').onchange=async e=>{const f=e.target.files[0];if(f)ownImport(await f.text());e.target.value=''};
document.addEventListener('click',e=>{
  const f=e.target.closest('[data-of]');if(f){OWNF=f.dataset.of;drawOwn();render();renderSk();return}
  const a=e.target.closest('[data-oa]');if(!a)return;const t=a.dataset.oa;
  if(t==='copy')(async()=>{const l=ownList();if(!l.length){omsg('尚未標記任何持有戰型');return}const ok=await copyText('我持有的戰型（共 '+l.length+' 個）：\n'+l.map(d=>'['+d.ra+'] '+d.c+' - '+d.s).join('\n'));omsg(ok?'已複製 '+l.length+' 個戰型到剪貼簿':'複製失敗，請改用「匯出紀錄」')})();
  else if(t==='exp')ownExport();else if(t==='clr'){if(!OWN.size)return;if(!confirm('確定要清空全部 '+OWN.size+' 筆持有紀錄嗎？建議先「匯出紀錄」備份。'))return;OWN=new Set();ownSave();ownBody();render();renderSk();drawOwn();omsg('已清空持有紀錄')}else gid('ofile').click()});
function setTheme(t,save){const e=document.documentElement,b=gid('theme');e.setAttribute('data-theme',t);b.textContent=t==='dark'?'☀️ 護眼淺色':'🌙 護眼深色';b.setAttribute('aria-label',t==='dark'?'切換為護眼淺色模式':'切換為護眼深色模式');if(save){try{localStorage.setItem('hbr_theme',t)}catch(x){}}}
setTheme(document.documentElement.getAttribute('data-theme')==='light'?'light':'dark');
gid('theme').onclick=()=>setTheme(document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark',true);
gid('helpTog').onclick=()=>{const e=gid('help'),o=e.dataset.open==='1';e.dataset.open=o?'0':'1';gid('helpTog').textContent=o?'展開 ▾':'收合 ▴';gid('helpTog').setAttribute('aria-expanded',String(!o))};
drawOwn();
'''
JS+=r'''
var NAV=[],NAVI=-1,LVSEL=0,PHT=0,_SID=null,_S2K=null;
function nameHit(d,t){const x=t.toLowerCase(),db=DB[d.k];return [d.s,d.c,db.nj,db.cj].some(v=>v&&v.toLowerCase().includes(x))}
function navM(dx){const i=NAVI+dx;if(i<0||i>=NAV.length)return;openM(NAV[i],NAV,true)}
function lbHTML(db){
  if(!db.lb||!db.lb.length)return '<div class="hint">無限界突破加成資料</div>';
  return db.lb.map(s=>'<div class="ski"><div class="skh"><b>突破 '+s.s+'</b><span class="bd">等級上限 '+s.c+'</span></div>'+s.b.map(b=>b.a?'<div class="pt">全能力 <b>+'+nf(b.v)+'%</b></div>':b.st?'<div class="pt">'+(ST[b.st]||b.st)+' <b>+'+nf(b.v)+'</b></div>':'<div class="pt"><b>'+esc(b.n)+'</b>'+(b.tm?' <span class="bd">'+esc((TM[b.tm]||b.tm).replace('%turn%','N'))+'</span>':'')+(b.d?'<div class="sd">'+esc(b.d)+'</div>':'')+b.ps.map(x=>partHTML(x,1)).join('')+'</div>').join('')+'</div>').join('')}
document.addEventListener('keydown',e=>{if(gid('md').hidden)return;if(e.target&&/^(SELECT|INPUT|TEXTAREA)$/.test(e.target.tagName))return;if(e.key==='ArrowLeft')navM(-1);else if(e.key==='ArrowRight')navM(1)});
gid('sq').oninput=()=>{SQ=gid('sq').value.trim();renderSk()};
/* ---- stable ids, share link, team slots ---- */
function fnv(str){let h=0x811c9dc5;for(let i=0;i<str.length;i++){h^=str.charCodeAt(i);h=Math.imul(h,0x01000193)>>>0}return h}
function sidInit(){_SID=new Map();_S2K=new Map();for(const d of D){const id=fnv(d.c+'|'+d.s).toString(36);_SID.set(d.k,id);_S2K.set(id,d.k)}for(const [a2,k2] of aliasPairs())_S2K.set(fnv(a2).toString(36),k2)}
function SID(k){if(!_SID)sidInit();return _SID.get(k)}
function S2K(id){if(!_SID)sidInit();return _S2K.get(id)}
function idsToKeys(ids){const out=[],seen=new Set();for(const id of ids){const k=S2K(id);if(k==null||out.includes(k))continue;const c=CH(k);if(seen.has(c))continue;seen.add(c);out.push(k);if(out.length>=6)break}return out}
function pHint(t){HINT=t;gid('phint').textContent=t;clearTimeout(PHT);PHT=setTimeout(()=>{HINT='';gid('phint').textContent=''},2800)}
function openBar(){gid('pbar').dataset.open='1';gid('ptog').textContent='收合 ▾';gid('ptog').setAttribute('aria-expanded','true');fitBar()}
async function shareTeam(){
  if(!PT.length){pHint('隊伍是空的，先加入戰型');return}
  const url=location.href.split('#')[0]+'#t='+PT.map(SID).join('.');
  if(await copyText(url))pHint('已複製分享連結');else prompt('請複製以下連結：',url)}
function applyHash(){
  const m=location.hash.match(/^#t=([0-9a-z.]+)$/i);if(!m)return;
  const ks=idsToKeys(m[1].split('.'));
  try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
  if(!ks.length){pHint('分享連結沒有對應到任何戰型');return}
  if(PT.length&&!(ks.length===PT.length&&ks.every(k=>PT.includes(k)))&&!confirm('要用分享連結的編隊（'+ks.length+' 人）取代目前的編隊嗎？'))return;
  PT=ks;savePT();openBar();drawParty();pHint('已載入分享的編隊（'+ks.length+' 人）')}
gid('pshr').onclick=shareTeam;
window.addEventListener('hashchange',applyHash);
var TEAMS=(()=>{try{const a=JSON.parse(localStorage.getItem('hbr_teams')||'[]');return Array.isArray(a)?a.filter(x=>x&&typeof x.n==='string'&&Array.isArray(x.t)).slice(0,20):[]}catch(e){return[]}})();
function saveTeams(){try{localStorage.setItem('hbr_teams',JSON.stringify(TEAMS))}catch(e){}}
var TSEL='';
function drawTeams(){const el=gid('tsave');if(!el)return;
  el.innerHTML='<span class="tl">編隊存檔</span><select id="tsel" aria-label="已儲存的編隊"><option value="">'+(TEAMS.length?'選擇存檔…':'（尚無存檔）')+'</option>'+TEAMS.map((t,i)=>'<option value="'+i+'"'+(String(i)===TSEL?' selected':'')+'>'+esc(t.n)+'（'+t.t.length+' 人）</option>').join('')+'</select><button class="pbtn sm" type="button" data-ts="load">載入</button><button class="pbtn sm" type="button" data-ts="save">另存目前編隊</button><button class="pbtn sm" type="button" data-ts="del">刪除</button>'}
gid('tsave').addEventListener('change',e=>{if(e.target.id==='tsel')TSEL=e.target.value});
gid('tsave').addEventListener('click',e=>{
  const b=e.target.closest('[data-ts]');if(!b)return;const a=b.dataset.ts;
  if(a==='save'){
    if(!PT.length){pHint('隊伍是空的，無法存檔');return}
    const dn='編隊 '+(TEAMS.length+1);let n=prompt('編隊名稱：',(TSEL!==''&&TEAMS[+TSEL])?TEAMS[+TSEL].n:dn);if(n===null)return;n=n.trim().slice(0,20)||dn;
    const i=TEAMS.findIndex(t=>t.n===n);
    if(i>=0){if(!confirm('已有同名存檔「'+n+'」，要覆蓋嗎？'))return;TEAMS[i]={n,t:PT.map(SID)};TSEL=String(i)}
    else{if(TEAMS.length>=20){pHint('存檔已達 20 組上限，請先刪除');return}TEAMS.push({n,t:PT.map(SID)});TSEL=String(TEAMS.length-1)}
    saveTeams();drawTeams();pHint('已儲存「'+n+'」');return}
  const t=TEAMS[+TSEL];if(TSEL===''||!t){pHint('請先選擇一組存檔');return}
  if(a==='load'){const ks=idsToKeys(t.t);if(!ks.length){pHint('這組存檔的戰型已不存在');return}PT=ks;savePT();drawParty();pHint('已載入「'+t.n+'」'+(ks.length<t.t.length?'（部分戰型找不到）':''))}
  else if(a==='del'){if(!confirm('確定刪除存檔「'+t.n+'」嗎？'))return;TEAMS.splice(+TSEL,1);TSEL='';saveTeams();drawTeams();pHint('已刪除')}});
drawTeams();applyHash();

var TLSUB='tl',CYSORT='since_desc',CY=null;
function dayDiff(a,b){const x=a.split('-'),y=b.split('-');return Math.round((Date.UTC(+y[0],y[1]-1,+y[2])-Date.UTC(+x[0],x[1]-1,+x[2]))/86400000)}
function todayJST(){const t=new Date(new Date().getTime()+32400000);return t.getUTCFullYear()+'-'+String(t.getUTCMonth()+1).padStart(2,'0')+'-'+String(t.getUTCDate()).padStart(2,'0')}
function todayUTC(){const x=todayJST().split('-');return Date.UTC(+x[0],x[1]-1,+x[2])}
function sinceDays(rel){const x=rel.split('-');return Math.round((todayUTC()-Date.UTC(+x[0],x[1]-1,+x[2]))/86400000)}
function cyPrep(){
  if(CY)return;tlPrep();const m=new Map();
  for(const d of D){if(d.ra==='A')continue;if(!m.has(d.c))m.set(d.c,[]);m.get(d.c).push(d)}
  CY=[];
  for(const [c,list] of m){
    list.sort((a,b)=>a.rel<b.rel?-1:a.rel>b.rel?1:_ORD.get(a.k)-_ORD.get(b.k));
    const batches=[];for(const d of list){const l=batches[batches.length-1];if(l&&l.date===d.rel)l.items.push(d);else batches.push({date:d.rel,items:[d]})}
    const ivs=[];for(let i=1;i<batches.length;i++)ivs.push(dayDiff(batches[i-1].date,batches[i].date));
    CY.push({c,list,batches,ivs,avg:ivs.length?Math.round(ivs.reduce((a,b)=>a+b,0)/ivs.length):null,latest:batches[batches.length-1]})}}
function cyCard(o){
  const ld=o.latest.items[0],k=ld.k,n=sinceDays(o.latest.date);
  const av=IMGS[k]?'<img class="av" alt="" style="--ring:var(--'+ld.e[0]+')" src="data:image/jpeg;base64,'+IMGS[k]+'">':'<div class="av" style="background:var(--'+ld.e[0]+')">'+esc(o.c[0])+'</div>';
  const rb=ra=>'<span class="rb" data-r="'+ra+'" style="position:static">'+ra+'</span>';
  const latest=o.latest.items.map(d=>'<b>'+esc(d.s)+'</b> '+rb(d.ra)).join('、');
  let li='';
  o.batches.forEach((b,i)=>{
    if(i>0)li+='<li class="cy-gap">↓ 間隔 '+o.ivs[i-1]+' 天</li>';
    for(const d of b.items)li+='<li data-cyk="'+d.k+'">'+rb(d.ra)+'<span>'+esc(d.s)+'</span><small>'+d.rel+'</small></li>'});
  return '<article class="cy-c"><div class="cy-top">'+av+'<div><div class="cy-name">'+esc(o.c)+'<span class="cy-unit">'+esc(ld.u)+'</span></div><div class="cy-latest">最新戰型：'+latest+'　'+o.latest.date+'</div><div class="cy-since">'+(n>=0?'<b>距今 '+n+' 天</b>':'<b>'+(-n)+' 天後實裝</b>')+'<span class="cy-meta">　'+(o.avg==null?'僅 1 套，無間隔':'平均間隔 '+o.avg+' 天（共 '+o.list.length+' 套）')+'</span></div></div></div><ol class="cy-list">'+li+'</ol></article>'}
function renderCycle(r){
  cyPrep();const el=gid('tlwrap'),RK=new Set(r.map(d=>d.k));
  let rows=CY.filter(o=>o.list.some(d=>RK.has(d.k)));
  const s=CYSORT,cmpName=(a,b)=>a.c.localeCompare(b.c,'zh-Hant');
  rows.sort((a,b)=>{
    if(s==='since_desc')return a.latest.date<b.latest.date?-1:a.latest.date>b.latest.date?1:cmpName(a,b);
    if(s==='since_asc')return a.latest.date<b.latest.date?1:a.latest.date>b.latest.date?-1:cmpName(a,b);
    const x=a.avg,y=b.avg;if(x==null&&y==null)return cmpName(a,b);if(x==null)return 1;if(y==null)return -1;
    return (s==='avg_desc'?y-x:x-y)||cmpName(a,b)});
  gid('cnt').textContent='符合 '+rows.length+' / '+CY.length+' 位角色';
  const note='<p class="cy-note">統計範圍：S／SS／彩SS 戰型（不含 A 階）；同一天實裝的多套視為同一批計算間隔；統計一律用該角色所有符合的戰型計算，上方篩選只決定顯示哪些角色；「距今」以日本時間（JST）的今天計算。</p>';
  el.innerHTML=note+(rows.length?'<div class="cy-grid">'+rows.map(cyCard).join('')+'</div>':'<div class="empty">沒有符合條件的角色。請放寬上方的篩選條件（A 階戰型不納入此統計）。</div>')}
function renderTL(r){if(TLSUB==='cy')renderCycle(r);else renderTLine(r)}
function setSub(v){TLSUB=v;gid('tlv-tl').setAttribute('aria-pressed',v==='tl');gid('tlv-cy').setAttribute('aria-pressed',v==='cy');gid('cysortw').style.display=v==='cy'?'':'none';render()}
gid('tlv-tl').onclick=()=>setSub('tl');gid('tlv-cy').onclick=()=>setSub('cy');
gid('cysort').onchange=()=>{CYSORT=gid('cysort').value;render()};
gid('tlwrap').addEventListener('click',e=>{const li=e.target.closest('[data-cyk]');if(!li)return;const keys=[...li.closest('.cy-c').querySelectorAll('[data-cyk]')].map(x=>+x.dataset.cyk);openM(+li.dataset.cyk,keys)});

var TLOPEN=new Set(),_ORD=null,_FIRST=null,_MIN=null;
function tlPrep(){if(_ORD)return;_ORD=new Map(D.map((d,i)=>[d.k,i]));_FIRST=new Map();_MIN=D.reduce((m,d)=>d.rel<m?d.rel:m,'9999');for(const d of D){if(!_FIRST.has(d.c)||d.rel<_FIRST.get(d.c))_FIRST.set(d.c,d.rel)}}
var TLRC={'彩SS':'var(--r-cai1)','SS':'var(--r-ss)','S':'var(--r-s)','A':'var(--r-a)'},TLRO=['彩SS','SS','S','A'];
function tlStat(list){const c={};for(const d of list)c[d.ra]=(c[d.ra]||0)+1;const ks=TLRO.filter(k=>c[k]),n=list.length;return '<span class="tl-bar" aria-hidden="true">'+ks.map(k=>'<i style="width:'+(c[k]/n*100)+'%;background:'+TLRC[k]+'"></i>').join('')+'</span><span class="tl-n">'+ks.map(k=>k+' '+c[k]).join('・')+'</span>'}
function tlCard(d){let h=card(d);if(d.rel===_FIRST.get(d.c)&&d.rel>_MIN)h=h.replace(/(<div class="ch">)(.*?)(<\/div>)/,'$1$2 <span class="orig newc">新角色</span>$3');return h}
function tlHead(key,cls,open,html){return '<div class="tl-h '+cls+'" data-tlk="'+key+'" role="button" tabindex="0" aria-expanded="'+open+'"><span class="tl-arr">'+(open?'▾':'▸')+'</span>'+html+'</div>'}
function renderTLine(r){
  tlPrep();const el=gid('tlwrap');
  if(!r.length){el.innerHTML='<div class="empty">沒有符合條件的戰型，試著放寬條件吧。</div>';return}
  const L=r.slice().sort((a,b)=>a.rel<b.rel?1:a.rel>b.rel?-1:_ORD.get(a.k)-_ORD.get(b.k)),Y=new Map();
  for(const d of L){const y=d.rel.slice(0,4),m=d.rel.slice(0,7);if(!Y.has(y))Y.set(y,new Map());const M=Y.get(y);if(!M.has(m))M.set(m,new Map());const Dm=M.get(m);if(!Dm.has(d.rel))Dm.set(d.rel,[]);Dm.get(d.rel).push(d)}
  const shown=new Set();for(const [y,M] of Y){shown.add('Y'+y);for(const m of M.keys())shown.add('M'+m)}
  if(![...TLOPEN].some(k=>shown.has(k))){const y=[...Y.keys()][0];TLOPEN.add('Y'+y);TLOPEN.add('M'+[...Y.get(y).keys()][0])}
  let h='<div class="tl-nav"><span class="lbl">年份</span>'+[...Y.keys()].map(y=>'<button class="chip" type="button" data-tly="'+y+'">'+y+'</button>').join('')+'</div>';
  for(const [y,M] of Y){
    const yl=[...M.values()].flatMap(m=>[...m.values()].flat()),yo=TLOPEN.has('Y'+y);
    h+='<section class="tl-y" id="tly-'+y+'">'+tlHead('Y'+y,'tl-yh',yo,'<b>'+y+' 年</b><span class="tl-c">'+yl.length+' 個</span>'+tlStat(yl));
    if(yo){h+='<div class="tl-yb">';
      for(const [m,Dm] of M){const ml=[...Dm.values()].flat(),mo=TLOPEN.has('M'+m);
        h+='<div class="tl-m">'+tlHead('M'+m,'tl-mh',mo,'<b>'+(+m.slice(5))+' 月</b><span class="tl-c">'+ml.length+' 個</span>'+tlStat(ml));
        if(mo){for(const [dt,dl] of Dm){const launch=dt===_MIN,dk='D'+dt,dopen=!launch||TLOPEN.has(dk);
          h+='<div class="tl-d">'+(launch?tlHead(dk,'tl-dh',dopen,'<span>'+dt+'　遊戲上線</span><span class="tl-c">'+dl.length+' 個</span>'):'<div class="tl-dh"><span>'+dt+'</span><span class="tl-c">'+dl.length+' 個</span></div>')+(dopen?'<div class="grid">'+dl.map(tlCard).join('')+'</div>':'')+'</div>'}}
        h+='</div>'}
      h+='</div>'}
    h+='</section>'}
  el.innerHTML=h}
gid('tlwrap').addEventListener('click',e=>{
  const k=e.target.closest('[data-tlk]');
  if(k){const key=k.dataset.tlk;TLOPEN.has(key)?TLOPEN.delete(key):TLOPEN.add(key);render();return}
  const yb=e.target.closest('[data-tly]');
  if(yb){const y=yb.dataset.tly;TLOPEN.add('Y'+y);render();let sec=gid('tly-'+y);
    if(sec&&!sec.querySelector('.tl-mh[aria-expanded="true"]')){const f=sec.querySelector('.tl-mh');if(f){TLOPEN.add(f.dataset.tlk);render()}}
    sec=gid('tly-'+y);if(sec&&sec.scrollIntoView)sec.scrollIntoView({behavior:(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)?'auto':'smooth',block:'start'})}});
gid('tlwrap').addEventListener('click',openC);
gid('tlwrap').addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.dataset&&e.target.dataset.tlk){e.preventDefault();e.target.click()}});

var PM=null;
function buildPM(){PM=SKH.map(a=>{const m={};if(a)for(const [ti,g] of a)m[HT[ti]]=(m[HT[ti]]||0)|(1<<g);return m})}
function tmask(){let m=0;for(const g of STG){const i=TGL.indexOf(g);if(i>=0)m|=1<<i}return m}
function tagHit(key,t){if(key.startsWith('ANY:')){const i=t.indexOf(':');return i>0&&ELS.includes(t.slice(0,i))&&t.slice(i+1)===key.slice(4)}return t===key}
function maskOf(k,key){if(!PM)buildPM();const m=PM[k]||{};if(key.startsWith('ANY:')){let r=0;for(const t in m)if(tagHit(key,t))r|=m[t];return r}return m[key]||0}
function hasTagT(d,k){return !TMASK?hasTag(d,k):(maskOf(d.k,k)&TMASK)!==0}
function anyTgt(d){if(!PM)buildPM();const m=PM[d.k]||{};for(const t in m)if(m[t]&TMASK)return true;return false}
function capsHTML(d){
  if(!SSel.size&&!STG.size)return '';
  const keys=[...SSel],seen=new Set(),out=[];
  for(const [ti,g,oi] of (SKH[d.k]||[])){const t=HT[ti];
    if(TMASK&&!(TMASK&(1<<g)))continue;
    if(keys.length&&!keys.some(k=>tagHit(k,t)))continue;
    const txt=tagLabel(t)+'・'+HO[oi];if(seen.has(txt))continue;seen.add(txt);out.push(txt)}
  if(!out.length)return '';
  const N=3,more=out.length-N;
  return '<div class="caps">'+out.map((x,i)=>'<span class="cap"'+(i>=N?' hidden data-x="1"':'')+'>'+esc(x)+'</span>').join('')+(more>0?'<button class="cap cap-more" type="button" data-n="'+more+'" aria-expanded="false">+'+more+'</button>':'')+'</div>'}
function cardX(d){const h=card(d),c=capsHTML(d);return c?h.replace(/<\/div>\s*$/,c+'</div>'):h}

function aliasPairs(){const O={'神祕莫測的妳':'神秘莫測的'+'妳','紀念日的風馳電掣':'紀念日的風馳電'+'擊'},out=[];for(const d of D){if(O[d.s])out.push([d.c+'|'+O[d.s],d.k])}return out}
var ORIGF=false;
function origOk(d){return !ORIGF||!!DB[d.k].og}
function drawTag(){const n=DB.filter(x=>x.og).length,h='<span class="lbl">標籤</span><button class="chip" type="button" data-tgo="1" aria-pressed="'+ORIGF+'">原皮 <small>'+n+'</small></button>';['tg1','tg2'].forEach(id=>{const e=gid(id);if(e)e.innerHTML=h})}
document.addEventListener('click',e=>{if(!e.target.closest('[data-tgo]'))return;ORIGF=!ORIGF;drawTag();render();renderSk()});
drawTag();
'''
JS=JS.replace('__TY__',J(TY)).replace('__TG__',J(TG)).replace('__ST__',J(ST)).replace('__TM__',J(TM))

h=open(U+'base_old.html',encoding='utf8').read()
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:50],s.count(a));return s.replace(a,b)
h=rep(h,'</style>',CSS+'</style>')
h=rep(h,'<option value="d">原始順序</option>','<option value="d">實裝日(新→舊)</option>')
h=rep(h,'資料初稿整理自 Game8。','戰型數值整合自 hbr_clean_db.json,點擊卡片可查看詳細數值。')
h=rep(h,'<div class="row" id="su"></div>','<div class="row" id="sra"></div>\n<div class="row" id="su"></div>')
h=rep(h,'<div class="row" id="se"></div>','<div class="row" id="se"></div>\n<div class="row" id="swp"></div>\n<div class="row" id="stg"></div>\n<div class="row" id="sro"></div>')
h=rep(h,'<div class="row" id="ro"><span class="lbl">役割</span></div>','<div class="row" id="ro"><span class="lbl">役割</span></div>\n<div class="row" id="tg1"></div>\n<div class="row" id="own1"></div>\n<div class="row" id="own3"></div>')
h=rep(h,'<div class="row" id="sra"></div>','<div class="row" id="ssrow"><span class="lbl">搜尋</span><input id="sq" type="search" placeholder="角色或戰型名稱（中日文皆可）" autocomplete="off"></div>\n<div class="row" id="tg2"></div>\n<div class="row" id="own2"></div>\n<div class="row" id="sra"></div>')
FOOT='<footer class="foot"><div class="note"><b>聲明與資料來源</b><ul><li>本網站為《緋染天空 Heaven Burns Red》非官方玩家自製圖鑑，僅供玩家社群免費交流使用，無任何商業營利行為。</li><li>遊戲名稱、角色與相關數據之版權，均歸 Wright Flyer Studios / VISUAL ARTS / Key 所有。</li><li>底層數值資料參考整理自 <a href="https://hbr.quest/" target="_blank" rel="noopener noreferrer">Seraph Database (hbr.quest)</a>。</li><li>角色與戰型名稱已對照繁體中文版核對；目前共收錄 <span id="n"></span> 個戰型，預設依實裝日由新到舊排列。</li></ul></div></footer>'
HELP='<section class="help" id="help" data-open="0"><div class="help-h"><b>功能說明</b><button class="pbtn sm" id="helpTog" type="button" aria-expanded="false" aria-controls="helpBody">展開 ▾</button></div><ol id="helpBody"><li><b>詳細數值</b>：點擊戰型卡片，可查看基礎屬性、固有被動、各技能的效果與對象、限界突破加成；視窗內可用「‹ ›」（或鍵盤左右鍵）切換上一個／下一個戰型。</li><li><b>6 格編隊欄</b>：點卡片右上角的「＋」加入編隊（同一角色不可重複），欄內會即時彙整全隊的 Buff／Debuff。</li><li><b>缺口提示</b>：展開編隊欄，可看到隊伍缺少的核心功能；點選缺口，可依屬性、部隊篩選能補位的戰型並一鍵加入（有標記持有時，預設只列出你持有的戰型）。</li><li><b>編隊存檔與分享</b>：可將目前編隊命名存檔（最多 20 組）並隨時載入；「分享連結」會複製含編隊內容的網址，對方開啟後即可載入同一組隊伍。</li><li><b>持有標記</b>：點卡片上的「★」標記個人持有狀態，並可篩選已持有／未持有；資料只儲存在你的瀏覽器中，可用「匯出紀錄」備份。</li><li><b>技能篩選</b>：效果按鈕可複選，符合的戰型會展開在該分類下方；「包含任一」會合併列出符合任一效果的戰型，「同時具備」則只列出擁有全部已選效果的戰型。</li><li><b>基礎條件</b>：技能分頁上方的稀有度、部隊、屬性、類型與職階，會套用到所有結果；點選帶屬性的效果（如「光屬性連擊」）時，屬性條件改為該效果的屬性，不限制戰型本身的屬性。「對象」可複選，與效果一起選時，必須是同一個效果的對象符合（例如「心眼＋我方全體」）。</li><li><b>年表</b>：與戰型分頁共用篩選，依年、月、日列出各戰型；年、月標題有稀有度統計，2022-02-10 標為「遊戲上線」並預設收合，角色第一次登場的戰型會標上「新角色」。</li><li><b>角色實裝週期</b>：在年表分頁切換，依角色列出 S／SS／彩SS 戰型（不含 A 階）的實裝順序、相鄰間隔與平均間隔；同一天實裝的視為同一批，「距今」以日本時間（JST）的今天計算，可依距今或平均間隔排序。</li><li><b>搜尋</b>：戰型與技能分頁都有搜尋框，角色與戰型名稱可用中文或日文搜尋。</li></ol><p class="more">⋯ 另有 8 項說明，按「展開」查看全部</p></section>'
h=re.sub(r'<p class="note">非官方粉絲作品.*?</p>',lambda m:HELP,h,count=1,flags=re.S);assert 'id="help"' in h
h=rep(h,'</main>','</main>\n'+FOOT);assert 'Seraph Database' in h
h=rep(h,'<p class="note" id="sk-note"></p>','<p class="note" id="sk-note" hidden></p>')
h=rep(h,'placeholder="輸入角色或戰型名稱"','placeholder="輸入角色或戰型名稱（中日文皆可）"')
h=rep(h,'<button class="chip" id="t2" type="button" aria-pressed="false">技能</button></div>','<button class="chip" id="t2" type="button" aria-pressed="false">技能</button><button class="chip" id="t3" type="button" aria-pressed="false">年表</button></div>')
h=rep(h,'<div class="grid" id="list"></div>','<div class="grid" id="list"></div>\n<div class="row" id="tlbar" style="display:none"><span class="lbl">檢視</span><button class="chip" id="tlv-tl" type="button" aria-pressed="true">時間軸</button><button class="chip" id="tlv-cy" type="button" aria-pressed="false">角色實裝週期</button><label class="cysort" id="cysortw" style="display:none">排序 <select id="cysort"><option value="since_desc">距今最久 → 最近</option><option value="since_asc">距今最近 → 最久</option><option value="avg_desc">平均間隔最長</option><option value="avg_asc">平均間隔最短</option></select></label></div><div id="tlwrap" style="display:none"></div>')
a=h.index('<script>')+8
sc=h[a:h.index('</script>',a)]
m=re.search(r'const SK=\{.*?\};\nconst ELS',sc,re.S)
sc=sc[:m.start()]+'const SK='+J({str(k):v for k,v in SKN.items()})+';\nconst ELS'+sc[m.end():]
sc=rep(sc,"(SK[d.s]||[])","(SK[d.k]||[])")
sc=rep(sc,"((FULL.has(k)||k.startsWith('R:'))?'':'+')","''")
sc=rep(sc,'<div class="c" data-r="${d.ra}">','<div class="c" data-r="${d.ra}" data-k="${d.k}" tabindex="0" role="button">',2)
NEWRENDER=r'''let LOGIC='or',BCOL=true;
const lblSk=k=>k.startsWith('ANY:')?k.slice(4):(SE&&k.startsWith(SE+':'))?(k.slice(SE.length+1)==='屬性印記'?SE+'之印':SE+k.slice(SE.length+1)):k;
const isElKey=k=>k.startsWith('ANY:')||(k[1]===':'&&ELS.includes(k[0]));
const dropEl=()=>{for(const k of [...SSel])if(isElKey(k))SSel.delete(k)};
const inlHTML=(res,title,btn)=>'<div class="inl"><div class="ih"'+(btn==='tog'?' data-bt="1" style="cursor:pointer"':'')+'><b>'+title+'</b><span>符合 '+res.length+' 個戰型</span>'+(btn==='tog'?'<button class="pbtn" type="button" data-bt="1" aria-expanded="'+!BCOL+'">'+(BCOL?'展開 ▾':'收合 ▴')+'</button>':btn?'<button class="pbtn" type="button" data-clr="1">清除已選技能</button>':'')+'</div>'+(btn==='tog'&&BCOL?'':res.length?'<div class="grid">'+res.map(cardX).join('')+'</div>':'<div class="empty">沒有符合的戰型。</div>')+'</div>';
function renderSk(){
  TMASK=tmask();
  const chips=(label,arr,on,attr)=>'<span class="lbl">'+label+'</span>'+arr.map(v=>'<button class="chip" type="button" data-'+attr+'="'+v+'" aria-pressed="'+on(v)+'">'+v+'</button>').join('');
  gid('sra').innerHTML=chips('稀有度',opts.ra,v=>SRa.has(v),'ra');
  gid('su').innerHTML=chips('部隊',UNITS,v=>SU.has(v),'u');
  gid('se').innerHTML=chips('屬性',ELS,v=>v===SE,'e');
  gid('swp').innerHTML=chips('類型',opts.wp,v=>SWp.has(v),'wp');
  gid('stg').innerHTML='<span class="lbl">對象</span>'+TGL.map((g,i)=>(i===2||i===7?'<span class="sep" aria-hidden="true"></span>':'')+'<button class="chip" type="button" data-tg="'+g+'" aria-pressed="'+STG.has(g)+'">'+g+'</button>').join('');
  gid('sro').innerHTML=chips('職階',opts.ro,v=>SRo.has(v),'ro');
  const base=!!(SU.size||SRa.size||SRo.size||SWp.size||STG.size||SE||SQ||ORIGF||OWNF!=='all'),sk=SSel.size,eSel=[...SSel].some(isElKey),res=(sk||base)?pool(eSel).filter(matchSk):[];
  const bt=[ORIGF&&'原皮',STG.size&&('對象：'+[...STG].join('、')),SQ&&('搜尋：'+SQ),SE&&(eSel?SE+'屬性效果':SE+'屬性'),...SRa,...SWp,...SRo,...SU,OWNF==='own'?'僅已持有':OWNF==='not'?'僅未持有':''].filter(Boolean).join('、'),sub=bt?' <small>｜基礎條件：'+bt+'</small>':'';
  let h='<div class="row"><span class="lbl">技能條件</span><button class="chip" type="button" data-l="or" aria-pressed="'+(LOGIC==='or')+'">包含任一 (OR)</button><button class="chip" type="button" data-l="and" aria-pressed="'+(LOGIC==='and')+'">同時具備 (AND)</button><button class="pbtn" type="button" data-clr="1"'+(sk?'':' disabled')+'>清除已選技能'+(sk?'（'+sk+'）':'')+'</button></div>';
  if(!sk){h+='<div class="hint">點下方的效果按鈕可複選（再點一次取消）；符合的戰型會展開在第一個已選分類的下方。</div>';if(base)h+=inlHTML(res,'符合基礎條件'+sub,'tog')}
  const panel=sk?inlHTML(res,(LOGIC==='and'?'同時具備：':'包含任一：')+[...SSel].map(lblSk).join(LOGIC==='and'?' ＋ ':' ／ ')+sub,true):'';
  let placed=false;
  for(const [name,isEl,list] of GROUPS){
    const keys=list.map(x=>isEl?(SE?SE+':'+x:'ANY:'+x):x);
    h+='<div class="sec">'+name+'</div><div class="row">'+list.map((x,i)=>{
      const k=keys[i];
      const label=isEl?(SE?(x==='屬性印記'?SE+'之印':SE+x):x):x;
      return chipHTML(k,label,pool(isEl).filter(d=>hasTagT(d,k)).length);
    }).join('')+'</div>';
    if(panel&&!placed&&keys.some(k=>SSel.has(k))){h+=panel;placed=true}
  }
  if(panel&&!placed)h+=panel;
  gid('sk-body').innerHTML=h;
  gid('sk-cnt').textContent=(sk||base)?('符合 '+res.length+' 個戰型'):'';
  gid('sk-list').innerHTML='';
  gid('sk-note').textContent='';
}
const togg=(S,v)=>S.has(v)?S.delete(v):S.add(v);
gid('sra').onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.ra){togg(SRa,b.dataset.ra);renderSk()}};
gid('sro').onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.ro){togg(SRo,b.dataset.ro);renderSk()}};
gid('swp').onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.wp){togg(SWp,b.dataset.wp);renderSk()}};
gid('stg').onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.tg){togg(STG,b.dataset.tg);renderSk()}};
'''

m=re.search(r"function renderSk\(\)\{.*?\n\}\n(?=gid\('su'\)\.onclick)",sc,re.S);assert m
sc=sc[:m.start()]+NEWRENDER+sc[m.end():]
sc=rep(sc,"const UNITS=['31A','31B','31C','31D','31E','31F','31X','30G'];","const UNITS=UO.slice();")
sc=rep(sc,"(!t||d.s.includes(t)||d.c.includes(t))","(!t||nameHit(d,t))")
sc=rep(sc,"const ELS=['火','冰','雷','光','闇'];","const ELS=['火','冰','雷','光','闇','虚','無'];")
sc=rep(sc,"const pool=()=>SU.size?D.filter(d=>SU.has(d.u)):D;","const SRa=new Set(),SRo=new Set(),SWp=new Set(),STG=new Set();let SQ='',TMASK=0;const TGL=['敵方單體','敵方全體','自己','前衛','我方全體','我方單體','後衛','其他'];\nconst pool=noEl=>D.filter(d=>(!SU.size||SU.has(d.u))&&(!SRa.size||SRa.has(d.ra))&&(!SRo.size||SRo.has(d.r))&&(!SWp.size||SWp.has(d.w))&&(!SQ||nameHit(d,SQ))&&(noEl||!SE||d.e.includes(SE)));")
sc=rep(sc,"let SE='闇';const SSel=new Set();",NGJS+"let SE=null;const SSel=new Set();")
sc=rep(sc,"const matchSk=d=>[...SSel].every(k=>k.startsWith('R:')?(d.e.includes(SE)&&d.r===k.slice(2)):hasTag(d,k));","const matchSk=d=>{if(!SSel.size)return !TMASK||anyTgt(d);const a=[...SSel];return LOGIC==='and'?a.every(k=>hasTagT(d,k)):a.some(k=>hasTagT(d,k))};")
sc=rep(sc,"const hasTag=(d,k)=>(SK[d.k]||[]).includes(k);","const hasTag=(d,k)=>k.startsWith('ANY:')?(SK[d.k]||[]).some(t=>{const i=t.indexOf(':');return i>0&&ELS.includes(t.slice(0,i))&&t.slice(i+1)===k.slice(4)}):(SK[d.k]||[]).includes(k);")
sc=rep(sc,"gid('se').onclick=e=>{const b=e.target.closest('button');if(!b||!b.dataset.e)return;SE=b.dataset.e;SSel.clear();renderSk()};","gid('se').onclick=e=>{const b=e.target.closest('button');if(!b||!b.dataset.e)return;SE=SE===b.dataset.e?null:b.dataset.e;dropEl();renderSk()};")
sc=rep(sc,"gid('sk-body').onclick=e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const k=b.dataset.k;SSel.has(k)?SSel.delete(k):SSel.add(k);renderSk()};","gid('sk-body').onclick=e=>{if(e.target.closest('[data-bt]')){BCOL=!BCOL;renderSk();return}const l=e.target.closest('[data-l]');if(l){LOGIC=l.dataset.l;renderSk();return}if(e.target.closest('[data-clr]')){SSel.clear();renderSk();return}const b=e.target.closest('.chip[data-k]');if(!b||b.disabled)return;togg(SSel,b.dataset.k);renderSk()};")
sc=rep(sc,"gid('sk-rs').onclick=()=>{SSel.clear();SU.clear();renderSk()};","gid('sk-rs').onclick=()=>{SSel.clear();SU.clear();SRa.clear();SRo.clear();SWp.clear();STG.clear();SE=null;SQ='';ORIGF=false;gid('sq').value='';drawTag();renderSk()};")
sc=rep(sc,'<div class="c" data-r="${d.ra}" data-k="${d.k}" tabindex="0" role="button">','<div class="c${OWN.has(d.k)?\' own\':\'\'}" data-r="${d.ra}" data-k="${d.k}" tabindex="0" role="button">',2)
sc=rep(sc,"&&has(S.ro,d.r));","&&has(S.ro,d.r)&&ownOk(d)&&origOk(d));")
sc=rep(sc,"&&(noEl||!SE||d.e.includes(SE)));","&&(noEl||!SE||d.e.includes(SE))&&ownOk(d)&&origOk(d));")
sc=rep(sc,"b.setAttribute('aria-pressed','false'));render()};","b.setAttribute('aria-pressed','false'));OWNF='all';ORIGF=false;drawOwn();drawTag();render()};")
sc=rep(sc,'<div class="ch">${d.c}</div>','<div class="ch">${d.c}${DB[d.k].og?\' <span class="orig">原皮</span>\':\'\'}</div>',2)
sc=rep(sc,"function tab(n){gid('v-styles').hidden=n!==1;gid('v-skills').hidden=n!==2;gid('t1').setAttribute('aria-pressed',n===1);gid('t2').setAttribute('aria-pressed',n===2);if(n===2)renderSk()}\ngid('t1').onclick=()=>tab(1);gid('t2').onclick=()=>tab(2);","var TLM=false;\nfunction tab(n){gid('v-styles').hidden=!(n===1||n===3);gid('v-skills').hidden=n!==2;gid('t1').setAttribute('aria-pressed',n===1);gid('t2').setAttribute('aria-pressed',n===2);gid('t3').setAttribute('aria-pressed',n===3);TLM=n===3;gid('list').style.display=TLM?'none':'';gid('tlwrap').style.display=TLM?'':'none';gid('sort').style.display=TLM?'none':'';gid('tlbar').style.display=TLM?'':'none';if(n===2)renderSk();else render()}\ngid('t1').onclick=()=>tab(1);gid('t2').onclick=()=>tab(2);gid('t3').onclick=()=>tab(3);")
sc=rep(sc,"document.getElementById('cnt').textContent='符合 '+r.length+' / '+D.length+' 個戰型';\n","document.getElementById('cnt').textContent='符合 '+r.length+' / '+D.length+' 個戰型';\nif(TLM){renderTL(r);return}\n")
assert 'function renderSk' in sc
sc=rep(sc,'<span class="rb" data-r="${d.ra}">${d.ra}</span>','<span class="rb" data-r="${d.ra}">${d.ra}</span><button class="pb" type="button" data-p="${d.k}" aria-pressed="${PT.includes(d.k)}" title="加入編隊">${PT.includes(d.k)?'+"'✓'"+':'+"'+'"+'}</button>',2)
sc=rep(sc,"${PT.includes(d.k)?'✓':'+'}</button>","${PT.includes(d.k)?'✓':'+'}</button><button class=\"ob\" type=\"button\" data-o=\"${d.k}\" aria-pressed=\"${OWN.has(d.k)}\" title=\"${OWN.has(d.k)?'已持有（再點取消）':'標記為已持有'}\">${OWN.has(d.k)?'★':'☆'}</button>",2)
sc=rep(sc,"const U={","var OWN=new Set(),OWNF='all';var PT=(()=>{try{return JSON.parse(localStorage.getItem('hbr_party')||'[]').filter(k=>Number.isInteger(k)&&k>=0&&k<386).slice(0,6)}catch(e){return[]}})();\nconst DB="+J(DB)+";\nconst HT="+J(HT)+",HO="+J(HO)+",SKH="+J(SKH)+";\nconst U={")
sc=rep(sc,"const F={ra:'ra'","D.forEach(d=>{d.rel=DB[d.k].rel});D.sort((a,b)=>a.rel<b.rel?1:a.rel>b.rel?-1:a.k-b.k);ownLoad();ptDedupe();\nconst F={ra:'ra'")
sc=sc.rstrip()+'\n'+JS
# gid is defined mid-script before use at runtime of JS? ensure order: JS appended last
h=h[:a]+sc+h[h.index('</script>',a):]
os.makedirs(BASE+'/output',exist_ok=True)

import re as _re
_a=h.index('<style>');_b=h.index('</style>');css=h[_a:_b]
def cr(old,new):
    global css
    assert css.count(old)==1,(old[:60],css.count(old));css=css.replace(old,new)
def fix(sel,old,new):
    global css
    i=css.index(sel+'{');j=css.index('}',i);seg=css[i:j];assert old in seg,(sel,old);css=css[:i]+seg.replace(old,new)+css[j:]
cr(':root{--bg:#f7f3f2;--card:#fff;--text:#2a2023;--mute:#7a6b70;--line:#eadcdf;--acc:#c8263f;--accT:#fff;--sky1:#ffd9d2;--sky2:#cfe6ff;',
   ':root{color-scheme:dark;--bg:#18181B;--card:#27272A;--in:#1F1F23;--text:#E4E4E7;--mute:#A1A1AA;--line:#3F3F46;--acc:#9F1239;--accT:#FDF2F4;--accx:#F4A3B5;--star:#E8B84A;--sp:#7DD3FC;--gap:#F2C46D;--sky1:#2B2430;--sky2:#1E2A3A;--r-cai1:#C4A1FF;--r-ss:#F0B04A;--r-s:#7DB8FF;--r-a:#FF8A7A;')
LIGHT=':root[data-theme="light"]{color-scheme:light;--bg:#F5F3EE;--card:#FCFBF8;--in:#F0EDE6;--text:#292524;--mute:#6B645E;--line:#DDD7CC;--acc:#B0243F;--accT:#FFFFFF;--accx:#A3153B;--star:#996200;--sp:#0369A1;--gap:#9F4A06;--sky1:#EFE6DF;--sky2:#E4EAEE;--r-cai1:#7F3FD6;--r-ss:#B86E00;--r-s:#2563C9;--r-a:#C73A2E}\n'
css,n=_re.subn(r'@media \(prefers-color-scheme:dark\)\{.*?\}\}\n:root\[data-theme="dark"\]\{.*?\}\n',lambda m:LIGHT,css,flags=_re.S);assert n==1
cr(':root{--r-cai1:#a35cff;--r-cai2:#ff5fd0;--r-ss:#ee9a12;--r-s:#4a9dff;--r-a:#ff5646}',':root{--r-cai2:#ff5fd0}')
cr('h1 b{color:var(--acc)}','h1 b{color:var(--accx)}')
fix('.reset','color:var(--acc)','color:var(--accx)')
fix('.omsg','color:var(--acc)','color:var(--accx)')
cr('.note a{color:var(--acc)}','.note a{color:var(--accx)}')
cr('.ph .hn{font-size:12px;color:var(--acc)}','.ph .hn{font-size:12px;color:var(--accx)}')
cr('input,select{background:var(--bg)','input,select{background:var(--in)')
for sel in ['.bp div','.bd','.pbtn','.tc','.pb','.ob','.mx','.sl']: fix(sel,'background:var(--bg)','background:var(--in)')
cr('.ski{border:1px solid var(--line);','.ski{background:var(--in);border:1px solid var(--line);')
cr('.tc.gp{border-style:dashed;color:var(--mute)}','.tc.gp{border-style:dashed;border-color:var(--gap);color:var(--gap)}\n.bd.sp{color:var(--sp);border-color:var(--sp)}')
cr('.ob[aria-pressed="true"]{color:#e0a800;border-color:#e0a800}','.ob[aria-pressed="true"]{color:var(--star);border-color:var(--star)}')
cr('.c.own{border-color:#e0a800}','.c.own{border-color:var(--star)}')
cr('.top{','.top,.bot{')
cr('.top[data-show="1"]{','.top[data-show="1"],.bot[data-show="1"]{')
css+='.bot{right:calc(max(12px,env(safe-area-inset-right,0px)) + 52px)}\nheader{position:relative}header>div{position:relative}\n.theme{position:absolute;top:0;right:0;font-size:13px;padding:6px 12px}\n@media (max-width:420px){.theme{font-size:12px;padding:5px 9px}}\n'
h=h[:_a]+css+h[_b:]
h=h.replace('<html lang="zh-Hant">','<html lang="zh-Hant" data-theme="dark">',1)
h=h.replace('<style>','<script id="th0">try{var _t=localStorage.getItem("hbr_theme");document.documentElement.setAttribute("data-theme",_t==="light"?"light":"dark")}catch(e){}</script>\n<style>',1)
h=rep(h,'<div class="sub">Heaven Burns Red 粉絲製篩選器</div>','<div class="sub">Heaven Burns Red 粉絲製篩選器</div><button class="pbtn theme" id="theme" type="button">☀️ 護眼淺色</button>')
h=h.replace('Heaven Burns Red 粉絲製篩選器','Heaven Burns Red 篩選器').replace('粉絲製戰型','戰型');assert '粉絲' not in h
assert '虛' not in h
h=h.replace('虚','虛')
h=h.replace('駭客入侵','駭入破解').replace('Token累積','象徵累積').replace('Token威力強化','象徵威力強化').replace('Token消耗','象徵消耗')
h=h.replace('(一般)','(回合)').replace('「一般」','「回合」')
open(BASE+'/output/緋染天空_戰型圖鑑.html','w',encoding='utf8').write(h)
print(len(h),len(J(DB)),sum(len(v) for v in SKN.values()))
