import json,collections,re
exec(open(BASE+'/match.py',encoding='utf8').read().replace("for key,js,rs in amb: print","for key,js,rs in []: print").replace("print('left","#"))
h=open(U+'base_old.html',encoding='utf8').read()
SKold=json.loads(re.search(r'const SK=(\{.*?\});\nconst ELS',h,re.S).group(1))
EL={'Fire':'火','Ice':'冰','Thunder':'雷','Light':'光','Dark':'闇','Void':'虚','Nonelement':'無','None':'無'}
def _rec(parts,tag,o):
    for p in parts:
        yield tag,o,p
        for v in p.get('variants',[]) or []:
            yield from _rec(v.get('parts',[]),tag,v)
def allparts(s,use=('skill','passive','lb')):
    if 'skill' in use:
        for sk in s['skills']: yield from _rec(sk.get('parts',[]),'skill',sk)
    if 'passive' in use:
        for pa in s['passives']: yield from _rec(pa.get('parts',[]),'passive',pa)
    if 'lb' in use:
        for st in s['limit_break']['steps']:
            for b in st.get('bonus',[]): yield from _rec(b.get('parts',[]),'lb',b)
def elof(p):
    e=p.get('elements')
    if e: return EL[e[0]]
    m=re.search(r'IsNatureElement\((\w+)\)',p.get('target_condition') or '')
    if m: return EL[m.group(1)]
    m=re.search(r'IsWeakElement\((\w+)\)',p.get('target_condition') or '')
    if m: return EL[m.group(1)]
    return None

def funsz(v):
    return '小' if v<=0.08 else '中' if v<=0.18 else '大' if v<=0.35 else '特大'
COOK={'Steak','DimSum','Tea','Curry','Gelato','Shchi','Mocktail','Makeup'}
def tags_of(p,src,ctx=None):
    t=p['skill_type'];e=elof(p);ex=p.get('effect') or {};eter=ex.get('exit_cond')=='Eternal'
    out=[]
    def el(x,generic=None):
        out.append((e+':屬性'+x) if e else (generic or x))
    pw=p['power'][0]
    if t in('AttackUp','AttackUpIncludeNormal','AttackUpRangeByAllDamageRate','AttackUpOnlyNormal'):
        if t!='AttackUpOnlyNormal' and (p.get('target') or '').lower() not in ('single','all','minimumdp','maximumdp'): el('技能攻擊力上升','技能攻擊力上升')
    elif t=='CriticalRateUp': el('暴擊率上升','暴擊率上升')
    elif t=='CriticalDamageUp': el('暴擊傷害上升','暴擊傷害上升')
    elif t=='Funnel':
        sz=funsz(p['value'][0]); el('連擊('+sz+')','連擊('+sz+')')
    elif t=='MindEye': out.append('心眼')
    elif t=='BuffCharge': out.append('充能')
    elif t in('DefenseUp','DefenseUpPerToken'): out.append('防禦力上升')
    elif t=='Morale': out.append('士氣')
    elif t=='FightingSpirit': out.append('鬥志')
    elif t=='Provoke': out.append('挑釁')
    elif t=='Cover': out.append('注目')
    elif t in('DamageRateUp','DamageRateUpPerToken'): out.append('破壞率上升量增加')
    elif t=='DefenseDown':
        if not (p.get('target') or '').startswith(('Self','Ally')): el('防禦力下降('+('永久' if eter else '一般')+')','防禦力下降('+('永久' if eter else '一般')+')')
    elif t=='ResistDown':
        if e: out.append(e+':屬性抗性下降('+('永久' if eter else '一般')+')')
    elif t=='ResistDownOverwrite':
        if e: out.append(e+':屬性抗性消除')
    elif t=='Fragile': out.append('脆弱('+('永久' if eter else '一般')+')')
    elif t=='AttackDown':
        if not (p.get('target') or '').startswith(('Self','Ally')): out.append('攻擊力下降')
    elif t=='BorderRefPDownByAdmiral':
        if e: out.append(e+':屬性超越(Admiral)')
        else: out.append('敵方能力下降')
    elif t=='Zone':
        if e: out.append(e+':屬性場地'+('(大)' if pw>=1.7 else ''))
    elif t.endswith('Mark') and t[:-4] in('Fire','Ice','Thunder','Light','Dark'): out.append(EL[t[:-4]]+':屬性印記')
    elif t=='ShadowClone': out.append('影分身')
    elif t=='Diva': out.append('歌姬的加護')
    elif t=='Shredding': out.append('速彈')
    elif t=='Dodge': out.append('迴避率上升')
    elif t=='BIYamawakiServant': out.append('山脇大人的僕人')
    elif t=='HighBoost': out.append('高增幅')
    elif t in('Auspicious',): out.append('吉兆')
    elif t in COOK: out.append('料理增益')
    elif t in('TokenSet','TokenSetByAttacking','TokenSetByAttacked','TokenSetByHealedDp'): out.append('Token累積')
    elif t in('AttackUpPerToken','TokenAttack'): out.append('Token威力強化')
    elif t in('HealSpByToken','OverDrivePointUpByToken','AttackUpByToken'): out.append('Token消耗')
    elif t=='Misfortune': out+=['厄','敵方能力下降']
    elif t=='Hacking': out+=['駭客入侵','敵方能力下降']
    elif t=='FearOfDevil': out+=['魔王的畏懼','敵方能力下降']
    elif t=='Undermine': out+=['蝕','敵方能力下降']
    elif t=='Talisman': out+=['靈符','敵方能力下降']
    elif t=='Disaster': out+=['禍','敵方能力下降']
    elif t=='Venom': out.append('猛毒')
    elif t=='StunRandom': out.append('暈眩')
    elif t=='ImprisonRandom': out.append('封印')
    elif t=='ConfusionRandom': out.append('混亂')
    elif t=='SuperBreak': out.append('強力破壞')
    return out
def derive(s,use=('skill','passive')):
    r=set()
    for src,o,p in allparts(s,use): r.update(tags_of(p,src))
    return r

NEWMAP={
 'HealDp':'DP回復','HealDpRate':'DP回復','HealDpByDamage':'DP吸收','RegenerationDp':'持續DP回復',
 'ReviveDp':'DP復活','ReviveDpRate':'DP復活','ReviveTerritory':'DP復活','Invincible':'傷害無效化','EAGuard':'無敵護盾',
 'DebuffGuard':'減益無效','BreakGuard':'BREAK阻斷','RemoveDebuff':'減益解除','RemoveSpecialStatus':'減益解除',
 'RemoveBuff':'增益解除','GiveHealUp':'回復效果上升','HealDown':'回復量下降','ToughnessUpValue':'體力上升',
 'ToughnessUpValuePerRevengeLevel':'體力上升','Revenge':'反擊',
 'HealSp':'SP回復','HealSpRandom':'SP回復','HealSpOnPreTurn':'SP回復','DamageSp':'SP吸收','ReduceSp':'消耗SP減少',
 'OverwriteSp':'消耗SP變化','SpLimitOverwrite':'SP上限變化','SpecifySp':'SP固定','HealSkillUsedCount':'技能次數回復',
 'SkillLimitCountUp':'技能次數回復','OverDrivePointUp':'OD量表上升','OverDrivePointUpRandom':'OD量表上升',
 'OverDrivePointDown':'OD量表消耗','ReduceConsumeOverDrive':'OD量表消耗','HealEp':'EP提升','EpLimitOverwrite':'EP提升',
 'GiveAttackBuffUp':'增益效果上升','GiveDefenseDebuffUp':'減益效果上升','GiveDebuffUp':'減益效果上升',
 'GiveDebuffTurnUp':'減益效果上升','ZoneUp':'空間強化','ZoneUpEternal':'空間強化','AuspiciousUp':'吉兆',
 'LuckUpValue':'運氣提升','AllStatusUpRate':'全能力上升','AllStatusUpValue':'全能力上升',
 'AllStatusDownRate':'全能力下降','AllStatusDownValue':'全能力下降',
 'AdditionalTurn':'追加回合','AdditionalHitOnWeak':'弱點追加回合','AdditionalHitOnExtraSkill':'EX技能後追加效果',
 'AdditionalHitOnKill':'擊倒敵人後追加效果','AdditionalHitOnKillCount':'擊倒敵人後追加效果',
 'AdditionalHitOnBreaking':'BREAK後追加效果','AdditionalHitOnSpecifiedSkill':'指定技能後追加效果',
 'AdditionalHitOnHealedSpWithoutSelfHeal':'其他觸發型追加效果','AdditionalHitOnRemovingBuff':'其他觸發型追加效果',
 'AdditionalHitOnZone':'其他觸發型追加效果','AdditionalHitOnOverDrivePointDownSkill':'其他觸發型追加效果',
 'AdditionalHitOnPursuit':'其他觸發型追加效果','AdditionalHitOnAttacked':'其他觸發型追加效果',
 'AdditionalHitOnConsumeTokenAll':'其他觸發型追加效果','AdditionalHitOnTokenSetAll':'其他觸發型追加效果',
 'AdditionalHitOnDebuff':'其他觸發型追加效果',
 'DoubleActionExtraSkill':'EX技能連續發動','ByakkoDoubleActionAttackSkill':'EX技能連續發動',
 'DamageRateChangeAttackSkill':'弱點技能強化','PenetrationCriticalAttack':'貫通暴擊','IgnoreEShieldElement':'無視E護盾屬性',
 'BreakDownTurnUp':'倒下回合延長','SuperBreakDown':'超倒下','ReplaceNormalSkill':'取代普攻／追擊','ReplacePursuit':'取代普攻／追擊',
 'AttackByOwnDpRate':'比例攻擊','AttackBySp':'比例攻擊','FixedHpDamageRateAttack':'比例攻擊','InscriptionAttack':'比例攻擊',
 'RecoilRandom':'自損（犧牲DP／反作用力）','SelfDamage':'自損（犧牲DP／反作用力）',
 'Motivation':'幹勁','Inscription':'刻印','Sprightly':'輕快','EternalOath':'永恆的誓言','SantaDress':'聖誕禮服',
 'Infantilized':'幼兒回歸','NegativeMind':'悲觀','HymnBlessing':'聖歌的祝福','ArrowCherryBlossoms':'櫻花之箭',
 'SummersEndTerritory':'晚夏之陣','SpecialCommandCountUp':'魔界騎兵啟動','ExecuteSkillOnPreTurn':'小玉合奏',
}
_t0=tags_of
def tags_of(p,src,ctx=None):
    r=_t0(p,src,ctx);n=NEWMAP.get(p['skill_type'])
    if n and n not in r: r.append(n)
    return r
