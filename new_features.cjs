const {JSDOM}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync((process.argv[2]||__dirname+'/../output/緋染天空_戰型圖鑑.html'),'utf8');
function load(store,url,opt={}){const dom=new JSDOM(html,{runScripts:'dangerously',url:url||'http://localhost/',pretendToBeVisual:true,beforeParse(w){if(store)for(const k in store)w.localStorage.setItem(k,store[k]);w.scrollTo=()=>{};w.__e=[];w.__prompts=[];w.confirm=()=>opt.confirm!==false;w.prompt=(m,v)=>{w.__prompts.push(m);return opt.prompt!==undefined?opt.prompt:v};w.addEventListener('error',e=>w.__e.push(e.message))}});return dom.window}
const R=[];const ok=(n,c,x='')=>R.push([c?'PASS':'FAIL',n,x]);
(async()=>{
let w=load(),d=w.document;const $=s=>d.querySelector(s),$$=s=>[...d.querySelectorAll(s)],ev=s=>w.eval(s),sl=ms=>new Promise(r=>setTimeout(r,ms));
ok('載入無錯誤',w.__e.length===0,w.__e.join(';'));
// ===== 限界突破
let bad=[],withLB=0;for(let k=0;k<386;k++){ev(`openM(${k})`);const t=d.getElementById('mbody').textContent;if(!/限界突破加成/.test(t)||/undefined|NaN|\[object/.test(t))bad.push(k);if(!/無限界突破加成資料/.test(t))withLB++}
ok('386 個視窗都有「限界突破加成」區且無 undefined/NaN',bad.length===0,'有資料者 '+withLB+' 個 '+bad.slice(0,5));
const kLB=ev("DB.findIndex(x=>x.lb.some(s=>s.b.some(b=>b.n)))");ev(`openM(${kLB})`);ok('技能型加成顯示名稱',/突破 \d+/.test($('#mbody').textContent),$('#mbody .ski:last-child').textContent.slice(0,60));
const kSt=ev("DB.findIndex(x=>x.lb.some(s=>s.b.some(b=>b.st)))");ev(`openM(${kSt})`);ok('能力值加成（智力／靈巧／力量）',/(智力|靈巧|力量) \+\d/.test($('#mbody').textContent));
const kA=ev("DB.findIndex(x=>x.lb.some(s=>s.b.some(b=>b.a)))");ev(`openM(${kA})`);ok('全能力加成',/全能力 \+10%/.test($('#mbody').textContent));
// ===== 前後切換
$('#rs').click();$$('#ra .chip').find(b=>b.textContent==='彩SS').click();
const keys=$$('#list .c').map(c=>+c.dataset.k);$$('#list .c')[0].click();
ok('從篩選列表開啟：上一個停用',$('#mprev').disabled&&!$('#mnext').disabled,$('#mbody .mnv span').textContent);
$('#mnext').click();ok('下一個＝列表第 2 張',ev('CUR')===keys[1]&&$('#mbody .mnv span').textContent===('2/'+keys.length));
$('#mprev').click();ok('上一個回到第 1 張',ev('CUR')===keys[0]);
// level kept
let sel=$('#lvsel');const mx=sel.options.length;sel.value='3';sel.onchange();$('#mnext').click();ok('切換戰型時保留所選技能等級',+$('#lvsel').value===Math.min(3,$('#lvsel').options.length),'Lv.'+$('#lvsel').value);
d.dispatchEvent(new w.KeyboardEvent('keydown',{key:'ArrowRight'}));ok('鍵盤 → 下一個',ev('CUR')===keys[2]);
d.dispatchEvent(new w.KeyboardEvent('keydown',{key:'ArrowLeft'}));ok('鍵盤 ← 上一個',ev('CUR')===keys[1]);
// at end
ev(`openM(${keys[keys.length-1]},${JSON.stringify(keys)})`);ok('最後一張：下一個停用',$('#mnext').disabled);$('#mx').click();
// nav inside skill-tab panel
$('#t2').click();$$('#sk-body .chip[data-k]').find(b=>b.dataset.k==='心眼').click();const pk=$$('#sk-body .inl .c').map(c=>+c.dataset.k);$$('#sk-body .inl .c')[0].click();$('#mnext').click();ok('技能分頁展開結果內也能前後切換',ev('CUR')===pk[1],pk.length+' 張');$('#mx').click();$('#sk-rs').click();
// ===== 搜尋
$('#t1').click();$('#rs').click();const q=$('#q');
const nj=ev("DB[5].nj"),cj=ev("DB[5].cj"),zs=ev("D.find(d=>d.k===5).s");
q.value=nj;q.dispatchEvent(new w.Event('input'));ok('戰型分頁：日文戰型名搜尋',$$('#list .c').some(c=>+c.dataset.k===5),nj+' → '+$('#cnt').textContent);
q.value=cj;q.dispatchEvent(new w.Event('input'));ok('戰型分頁：日文角色名搜尋',$$('#list .c').some(c=>+c.dataset.k===5)&&$$('#list .c').length===ev(`D.filter(d=>DB[d.k].cj==='${cj}').length`),cj+' → '+$('#cnt').textContent);
q.value=zs;q.dispatchEvent(new w.Event('input'));ok('戰型分頁：中文仍可搜尋',$$('#list .c').some(c=>+c.dataset.k===5));
q.value='';q.dispatchEvent(new w.Event('input'));
$('#t2').click();const sq=$('#sq');ok('技能分頁有搜尋框',!!sq&&sq.placeholder.includes('中日文'));
sq.value=cj;sq.dispatchEvent(new w.Event('input'));ok('技能分頁：日文角色名搜尋→基礎條件結果',+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0]===ev(`D.filter(d=>DB[d.k].cj==='${cj}').length`),$('#sk-body .inl .ih b').textContent.replace(/\s+/g,' '));
sq.value='';sq.dispatchEvent(new w.Event('input'));const cj2=ev("DB[D.find(d=>hasTag(d,'心眼')).k].cj");sq.value=cj2;sq.dispatchEvent(new w.Event('input'));$$('#sk-body .chip[data-k]').find(b=>b.dataset.k==='心眼').click();ok('搜尋＋效果按鈕疊加',+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0]===ev(`D.filter(d=>nameHit(d,'${cj2}')&&hasTag(d,'心眼')).length`)&&ev(`D.filter(d=>nameHit(d,'${cj2}')&&hasTag(d,'心眼')).length`)>0,cj2);
ok('搜尋框輸入時保持焦點（未被重繪）',d.getElementById('sq')===sq);
$('#sk-rs').click();ok('清除條件會清空搜尋框',sq.value===''&&ev('SQ')==='');
// ===== share link
$('#t1').click();$$('#list .pb').slice(0,3).forEach(b=>b.click());
ok('ID 全部唯一（386）',ev("new Set(D.map(d=>SID(d.k))).size")===386);
let clip='';w.navigator.clipboard={writeText:async t=>{clip=t}};$('#ptog').click();$('#pshr').click();await sl(60);
ok('分享連結已複製',/^http:\/\/localhost\/#t=[0-9a-z.]+$/.test(clip),clip);
ok('提示文字',$('#phint').textContent==='已複製分享連結');
const hashOnly=clip.replace('http://localhost/','');
const w2=load(null,'http://localhost/'+hashOnly);
ok('開啟連結載入同一組隊伍',w2.eval('PT.join(",")')===ev('PT.join(",")'),w2.eval('PT.map(CH).join("、")'));
ok('載入後編隊欄自動展開、網址 # 已清除',w2.document.querySelector('#pbar').dataset.open==='1'&&w2.location.hash==='');
ok('載入提示',/已載入分享的編隊/.test(w2.document.querySelector('#phint').textContent));
ok('載入後無錯誤',w2.__e.length===0,w2.__e.join(';'));
// existing team differs -> confirm
const w3=load({hbr_party:JSON.stringify([ev("D.find(d=>!PT.includes(d.k)).k")].map(()=>200))},'http://localhost/'+hashOnly,{confirm:false});
ok('已有不同隊伍時詢問、取消則保留原隊伍',w3.eval('PT.join(",")')==='200',w3.eval('PT.join(",")'));
const w4=load({hbr_party:JSON.stringify([200])},'http://localhost/'+hashOnly,{confirm:true});
ok('確認後取代為分享的隊伍',w4.eval('PT.join(",")')===ev('PT.join(",")'));
const w5=load(null,'http://localhost/#t=zzzz.yyyy');ok('無效連結不會出錯',w5.__e.length===0&&w5.eval('PT.length')===0,w5.document.querySelector('#phint').textContent);
// same character dedupe + 6 cap in link
const two=ev("(()=>{const m={};D.forEach(d=>(m[d.c]=m[d.c]||[]).push(d.k));const a=Object.values(m).find(a=>a.length>=2);return a.slice(0,2)})()");
const w6=load(null,'http://localhost/#t='+two.map(k=>ev(`SID(${k})`)).join('.'));ok('連結裡同角色只保留第一個',w6.eval('PT.length')===1);
// ===== team slots
ok('編隊存檔列存在',!!$('#tsave #tsel')&&$('#tsel').options.length===1,$('#tsel').options[0].textContent);
let wt=load(null,'http://localhost/',{prompt:'測試隊A'});let dt=wt.document;const $t=s=>dt.querySelector(s),$$t=s=>[...dt.querySelectorAll(s)];
$$t('#list .pb').slice(0,3).forEach(b=>b.click());$t('#ptog').click();
$t('#tsave [data-ts="save"]').click();ok('另存目前編隊',wt.eval('TEAMS.length')===1&&wt.eval('TEAMS[0].n')==='測試隊A'&&wt.eval('TEAMS[0].t.length')===3,$t('#tsel').options[1].textContent);
ok('存入 localStorage',JSON.parse(wt.localStorage.getItem('hbr_teams')).length===1);
$t('#pclr').click();ok('清空後隊伍為 0',wt.eval('PT.length')===0);
wt.eval("TSEL='';drawTeams()");$t('#tsave [data-ts="load"]').click();ok('未選存檔時提示',/請先選擇/.test($t('#phint').textContent));
$t('#tsel').value='0';$t('#tsel').dispatchEvent(new wt.Event('change',{bubbles:true}));$t('#tsave [data-ts="load"]').click();ok('載入存檔',wt.eval('PT.length')===3,$t('#phint').textContent);
$$t('#list .pb')[10].click();$t('#tsave [data-ts="save"]').click();ok('同名另存→覆蓋（確認後）',wt.eval('TEAMS.length')===1&&wt.eval('TEAMS[0].t.length')===4);
wt.prompt=()=>'測試隊B';$t('#tsave [data-ts="save"]').click();ok('不同名稱→新增第二組',wt.eval('TEAMS.length')===2);
const wt2=load({hbr_teams:wt.localStorage.getItem('hbr_teams')});ok('重新整理保留存檔',wt2.eval('TEAMS.length')===2&&wt2.document.querySelector('#tsel').options.length===3);
$t('#tsave [data-ts="del"]').click();ok('刪除選取存檔',wt.eval('TEAMS.length')===1);
wt.prompt=()=>null;$t('#tsave [data-ts="save"]').click();ok('取消命名不會新增',wt.eval('TEAMS.length')===1);
// cap 20
for(let i=0;i<25;i++){wt.prompt=()=>'T'+i;wt.document.querySelector('#tsave [data-ts="save"]').click()}ok('存檔上限 20 組',wt.eval('TEAMS.length')===20);
// empty team cannot save
wt.eval('PT.length=0;drawParty()');$t('#tsave [data-ts="save"]').click();ok('空隊伍不能存檔',/隊伍是空的/.test($t('#phint').textContent));
// export/import with teams
const w7=load(null,'http://localhost/',{prompt:'隊X'});const d7=w7.document;[...d7.querySelectorAll('#list .ob')].slice(0,2).forEach(b=>b.click());[...d7.querySelectorAll('#list .pb')].slice(0,2).forEach(b=>b.click());d7.querySelector('#tsave [data-ts="save"]').click();
let blob='';w7.URL.createObjectURL=b=>{b.text().then(t=>blob=t);return 'blob:x'};w7.URL.revokeObjectURL=()=>{};w7.HTMLAnchorElement.prototype.click=function(){};
d7.querySelector('#own3 [data-oa=exp]').click();await sl(60);
const J=JSON.parse(blob);ok('匯出含 teams',Array.isArray(J.teams)&&J.teams.length===1&&J.owned.length===2);
const w8=load();w8.eval('ownImport('+JSON.stringify(blob)+')');ok('匯入後還原持有與編隊存檔',w8.eval('OWN.size')===2&&w8.eval('TEAMS.length')===1&&w8.eval('TEAMS[0].n')==='隊X',w8.document.querySelector('#own3 .omsg').textContent);
// help text
const li=[...document=0||[]];
ok('功能說明已更新（10 項，收合顯示 2 項）',$$('#help li').length===10&&/另有 8 項/.test($('#help .more').textContent));
ok('全程無 JS 錯誤',w.__e.length===0&&wt.__e.length===0&&w2.__e.length===0,w.__e.join(';')+wt.__e.join(';'));
for(const r of R)console.log(r[0],r[1],r[2]?'— '+String(r[2]).slice(0,100):'');
console.log('\n總計',R.length,'失敗',R.filter(r=>r[0]==='FAIL').length);
})();
