const {JSDOM}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync((process.argv[2]||__dirname+'/../output/緋染天空_戰型圖鑑.html'),'utf8');
function load(store,opt={}){const dom=new JSDOM(html,{runScripts:'dangerously',url:'http://localhost/',pretendToBeVisual:true,beforeParse(w){if(store)for(const k in store)w.localStorage.setItem(k,store[k]);w.scrollTo=o=>{w.__st=o};w.confirm=()=>opt.confirm!==false;w.__errs=[];w.addEventListener('error',e=>w.__errs.push(e.message))}});return dom.window}
const R=[];const ok=(n,c,x='')=>{R.push([c?'PASS':'FAIL',n,x]);};
(async()=>{
let w=load(),d=w.document;const $=s=>d.querySelector(s),$$=s=>[...d.querySelectorAll(s)],ev=s=>w.eval(s),sl=ms=>new Promise(r=>setTimeout(r,ms));
const chipBy=(sel,t)=>$$(sel+' .chip').find(b=>b.textContent.trim().startsWith(t));
// ===== 1 load
ok('載入無錯誤',w.__errs.length===0,w.__errs.join(';'));
ok('戰型卡片 386 張',$$('#list .c').length===386,$('#cnt').textContent);
ok('頁尾說明 386 / 連結',$('#n').textContent==='386'&&$$('.foot .note li').length===4&&$('.foot a').href==='https://hbr.quest/');
const rels=ev('D.map(d=>d.rel)');ok('預設依實裝日新→舊',rels.every((x,i)=>i==0||rels[i-1]>=x),rels[0]+' … '+rels[rels.length-1]);
// ===== 2 style-tab filters
const q=$('#q');q.value='柊木';q.dispatchEvent(new w.Event('input'));ok('搜尋「柊木」',$$('#list .c').length>0&&$$('#list .c').every(c=>c.textContent.includes('柊木')),$('#cnt').textContent);q.value='';q.dispatchEvent(new w.Event('input'));
for(const [id,vals] of [['ra',['彩SS','SS','S','A']],['el',['火','冰','雷','光','闇','虛','無']],['wp',null],['ro',null]]){
  const chips=$$('#'+id+' .chip');const labs=chips.map(b=>b.textContent.trim());
  let allok=true,det=[];
  for(const b of chips){$('#rs').click();b.click();const n=$$('#list .c').length;
    const t=b.textContent.trim();
    const key={ra:'ra',el:'e',wp:'w',ro:'r'}[id];
    const exp=ev(`D.filter(d=>${id==='el'?`d.e.includes('${t}')`:`d.${key}==='${t.replace(/'/g,"\\'")}'`}).length`);
    if(n!==exp){allok=false;det.push(t+':'+n+'/'+exp)}}
  ok('篩選列「'+id+'」每顆按鈕 ('+labs.length+')',allok,labs.join(',')+(det.length?' 不符:'+det.join(','):''));
}
{const chips=$$('#un .chip');let allok=true;for(const b of chips){$('#rs').click();b.click();const exp=ev(`D.filter(d=>d.u==='${b.textContent.trim()}').length`);if($$('#list .c').length!==exp)allok=false}ok('篩選列「部隊」每顆按鈕 ('+chips.length+')',allok,chips.map(b=>b.textContent.trim()).join(','))}
$('#rs').click();chipBy('#ra','彩SS').click();chipBy('#el','火').click();ok('組合篩選 彩SS＋火',$$('#list .c').length===ev("D.filter(d=>d.ra==='彩SS'&&d.e.includes('火')).length"),$('#cnt').textContent);
$('#rs').click();ok('清除條件後回到 386',$$('#list .c').length===386);
for(const v of ['u','c','d']){const s=$('#sort');s.value=v;s.dispatchEvent(new w.Event('change'));}
$('#sort').value='d';$('#sort').dispatchEvent(new w.Event('change'));ok('排序切換無錯誤、還原新→舊',ev('D.map(d=>d.rel)').length===386&&$$('#list .c').length===386);
// ===== 3 modal for ALL styles
let bad=[];
for(let k=0;k<386;k++){try{ev(`openM(${k})`);const t=d.getElementById('mbody').textContent;if(/undefined|NaN|\[object/.test(t)||t.length<60)bad.push(k+':'+t.slice(0,40));
  const sel=d.getElementById('lvsel');const mx=sel.options.length;for(const lv of [1,mx]){sel.value=String(lv);sel.onchange();const t2=d.getElementById('skl').textContent;if(/undefined|NaN|\[object/.test(t2))bad.push(k+'@Lv'+lv)}}catch(e){bad.push(k+' EXC '+e.message)}}
ok('386 個戰型詳細視窗（Lv.1 與滿等）皆可開啟且無 undefined/NaN',bad.length===0&&w.__errs.length===0,bad.slice(0,5).join(' | '));
// level switching changes values
const kk=ev("DB.findIndex(x=>x.sk.some(s=>s.ps.some(p=>p.L&&!/Attack/.test(p.t)&&Object.keys(p.L).length>1)))");ev(`openM(${kk})`);let sel=d.getElementById('lvsel');sel.value='1';sel.onchange();const a1=d.getElementById('skl').textContent;sel.value=String(sel.options.length);sel.onchange();const a2=d.getElementById('skl').textContent;
ok('技能等級與效果數值已隱藏（下拉選單隱藏、無 Lv. 標示）',d.querySelector('#mbody h3 label').hidden&&!/Lv\./.test(d.getElementById('skl').textContent)&&!/威力\s*[\d,]|達\s*\d+\s*時為最大/.test(d.getElementById('skl').textContent),'SHOWVAL / SHOWLV = false');
ok('視窗含基礎屬性／固有被動／主動技能',/基礎屬性/.test(d.getElementById('mbody').textContent)&&/固有被動/.test(d.getElementById('mbody').textContent)&&/主動技能/.test(d.getElementById('mbody').textContent));
d.getElementById('mx').click();ok('× 關閉',$('#md').hidden);
ev('openM(0)');$('#md').click();ok('點背景關閉',$('#md').hidden);
ev('openM(0)');d.dispatchEvent(new w.KeyboardEvent('keydown',{key:'Escape'}));ok('Esc 關閉',$('#md').hidden);
$$('#list .c')[0].click();ok('點卡片開啟視窗',!$('#md').hidden);$('#mx').click();
// ===== 5 party bar
ok('編隊欄預設收合',$('#pbar').dataset.open==='0'&&$('#ptog').textContent.includes('展開'));
$('#ptog').click();ok('展開',$('#pbar').dataset.open==='1');$('#ptog').click();ok('再收合',$('#pbar').dataset.open==='0');$('#ptog').click();
const pbs=$$('#list .pb');for(let i=0;i<3;i++)pbs[i].click();
ok('加入 3 人',$('#pcnt').textContent==='已選 3/6 人'&&$$('.sl[data-f]').length===3&&pbs[0].getAttribute('aria-pressed')==='true');
ok('Buff/Debuff 彙整有分類與標籤',$$('#psum .tc').length>0&&$$('#psum .pg').length>0,$$('#psum .tc').length+' 個標籤');
const t0=$('#psum .tc');t0.click();ok('點標籤顯示提供者',/提供者/.test($('#pdet').textContent),$('#pdet').textContent.slice(0,40));
ok('缺口提示與預期一致',JSON.stringify($$('#pgap [data-g]').map(b=>b.dataset.g))===JSON.stringify(ev("CORE.filter(([n,re])=>!PT.some(k=>hasCat(k,re))).map(c=>c[0])")));
const g=$('#pgap [data-g]');g.click();const cands=$$('#pgap [data-add]').length;ok('點缺口列出補位戰型',cands>0,g.dataset.g+' → '+cands+' 位');
const before=ev('PT.length');$('#pgap [data-add]').click();ok('補位名單一鍵加入',ev('PT.length')===before+1);
for(const b of $$('#list .pb').slice(3,9))b.click();ok('滿 6 人上限',ev('PT.length')===6&&/已滿/.test($('#phint').textContent));
$('.sl[data-p]').click();ok('點頭像移除',ev('PT.length')===5);
const saved=w.localStorage.getItem('hbr_party');const w2=load({hbr_party:saved});ok('重新整理保留編隊',w2.eval('PT.length')===5&&w2.document.querySelector('#pbar').dataset.open==='0');
$('#pclr').click();ok('清空',ev('PT.length')===0&&$('#pgap').innerHTML==='');
// ===== 6 ownership
const obs=$$('#list .ob');obs[0].click();obs[1].click();obs[2].click();
ok('★ 標記 3 個＋半透明樣式',ev('OWN.size')===3&&d.body.classList.contains('has-own')&&$$('#list .c.own').length===3);
ok('持有紀錄存入 localStorage',JSON.parse(w.localStorage.getItem('hbr_owned')).length===3);
ok('重新整理保留持有',load({hbr_owned:w.localStorage.getItem('hbr_owned')}).eval('OWN.size')===3);
chipBy('#own1','僅已持有').click();ok('僅已持有',$$('#list .c').length===3);chipBy('#own1','僅未持有').click();ok('僅未持有',$$('#list .c').length===383);chipBy('#own1','全部').click();ok('全部',$$('#list .c').length===386);
let clip='';w.navigator.clipboard={writeText:async t=>{clip=t}};$('#own3 [data-oa=copy]').click();await sl(60);
ok('複製已持有清單格式',/^我持有的戰型（共 3 個）：\n(\[(彩SS|SS|S|A)\] .+ - .+\n?){3}$/.test(clip),clip.split('\n')[1]);
let blob='';w.URL.createObjectURL=b=>{b.text().then(t=>blob=t);return 'blob:x'};w.URL.revokeObjectURL=()=>{};let dl='';w.HTMLAnchorElement.prototype.click=function(){dl=this.download};
$('#own3 [data-oa=exp]').click();await sl(60);ok('匯出 JSON',/^hbr_owned_\d{4}-\d{2}-\d{2}\.json$/.test(dl)&&JSON.parse(blob).owned.length===3,dl);
const w3=load();w3.eval('ownImport('+JSON.stringify(blob)+')');ok('匯入 JSON（另一個瀏覽器）',w3.eval('OWN.size')===3);
w3.eval('ownImport("{bad")');ok('匯入壞檔會提示',/失敗/.test(w3.document.querySelector('#own3 .omsg').textContent));
$('#own3 [data-oa=clr]').click();ok('清空持有紀錄',ev('OWN.size')===0&&!d.body.classList.contains('has-own')&&w.localStorage.getItem('hbr_owned')==='[]');
// ===== 7 skill tab: every chip
$('#t2').click();ok('切到技能分頁',!$('#v-skills').hidden&&$('#v-styles').hidden);
const SKchips=()=>$$('#sk-body .chip[data-k]');
const keys=SKchips().map(b=>b.dataset.k);let enabled=0,disabled=0,badc=[];
for(const k of keys){$('#sk-rs').click();const c=SKchips().find(b=>b.dataset.k===k);if(c.disabled){disabled++;continue}enabled++;const n=+c.textContent.match(/\((\d+)\)/)[1];c.click();const got=+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0];const exp=ev(`D.filter(d=>hasTag(d,${JSON.stringify(k)})).length`);if(got!==n||got!==exp)badc.push(k+':'+n+'/'+got+'/'+exp)}
ok('全部技能按鈕逐一點擊（'+enabled+' 顆亮、'+disabled+' 顆灰）：數量與資料一致',badc.length===0,badc.slice(0,4).join(' | '));
$('#sk-rs').click();
for(const [id,sel,attr] of [['sra','#sra','ra'],['su','#su','u'],['sro','#sro','ro'],['se','#se','e']]){const chips=$$(sel+' .chip');let allok=true;for(let i=0;i<chips.length;i++){$('#sk-rs').click();const b=$$(sel+' .chip')[i];b.click();const t=b.textContent.trim();const exp=ev({sra:`D.filter(d=>d.ra==='${t}')`,su:`D.filter(d=>d.u==='${t}')`,sro:`D.filter(d=>d.r==='${t}')`,se:`D.filter(d=>d.e.includes('${t}'))`}[id]+'.length');const got=+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0];if(got!==exp)allok=false}ok('技能分頁基礎列「'+id+'」每顆 ('+chips.length+')',allok)}
$('#sk-rs').click();
// OR / AND
const a='防禦力下降(回合)',b='脆弱(回合)';SKchips().find(x=>x.dataset.k===a).click();SKchips().find(x=>x.dataset.k===b).click();
const orN=+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0];$('#sk-body [data-l=and]').click();const andN=+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0];
ok('OR／AND',orN===ev(`D.filter(d=>hasTag(d,'${a}')||hasTag(d,'${b}')).length`)&&andN===ev(`D.filter(d=>hasTag(d,'${a}')&&hasTag(d,'${b}')).length`),'OR '+orN+' / AND '+andN);
ok('結果展開在第一個已選分類下方',$('#sk-body .inl').previousElementSibling===SKchips().find(x=>x.dataset.k===a).parentElement);
$('#sk-body [data-clr]').click();ok('清除已選技能',SKchips().filter(x=>x.getAttribute('aria-pressed')==='true').length===0);
$('#sk-body [data-l=or]').click();
// base panel collapse
chipBy('#sra','彩SS').click();ok('符合基礎條件預設收合',$$('#sk-body .inl .c').length===0&&/展開/.test($('#sk-body .inl .pbtn').textContent));$('#sk-body .inl .pbtn').click();ok('展開後顯示卡片',$$('#sk-body .inl .c').length>0);$('#sk-body .inl .ih b').click();ok('點標題列再收合',$$('#sk-body .inl .c').length===0);
$('#sk-rs').click();
// element semantics
chipBy('#se','雷').click();const ek='雷:屬性防禦力下降(回合)';SKchips().find(x=>x.dataset.k===ek).click();ok('帶屬性效果不限戰型屬性',+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0]===ev(`D.filter(d=>hasTag(d,'${ek}')).length`));
$('#sk-rs').click();
// skill tab own filter
$$('#list .ob')[0].click();chipBy('#own2','僅已持有').click();ok('技能分頁持有篩選',ev('pool().length')===1);chipBy('#own2','全部').click();$$('#list .ob')[0].click();
// cards in panel
SKchips().find(x=>x.dataset.k==='心眼').click();const pc=$('#sk-body .inl .c');pc.querySelector('.pb').click();ok('展開卡片「＋」加入編隊',ev('PT.length')===1);pc.querySelector('.ob').click();ok('展開卡片「★」標記持有',ev('OWN.size')===1);pc.click();ok('展開卡片點擊開詳細視窗',!$('#md').hidden);$('#mx').click();$('#own3 [data-oa=clr]').click();$('#pclr').click();
// ===== 9 theme + scroll btns
ok('預設深色',d.documentElement.dataset.theme==='dark'&&$('#theme').textContent.includes('護眼淺色'));$('#theme').click();ok('切換淺色並記住',d.documentElement.dataset.theme==='light'&&w.localStorage.getItem('hbr_theme')==='light');
ok('重新整理維持淺色',load({hbr_theme:'light'}).document.documentElement.dataset.theme==='light');$('#theme').click();
Object.defineProperty(d.documentElement,'scrollHeight',{value:12000,configurable:true});Object.defineProperty(w,'innerHeight',{value:800,configurable:true});Object.defineProperty(w,'scrollY',{value:0,configurable:true,writable:true});w.dispatchEvent(new w.Event('scroll'));await sl(50);
ok('頁首：↓ 浮現、↑ 隱藏',$('#bot').dataset.show==='1'&&$('#top').dataset.show==='0');$('#bot').click();ok('↓ 平滑捲到底',w.__st&&w.__st.top===12000&&w.__st.behavior==='smooth');
Object.defineProperty(w,'scrollY',{value:11300,configurable:true});w.dispatchEvent(new w.Event('scroll'));await sl(50);ok('底部：↑ 浮現、↓ 隱藏',$('#top').dataset.show==='1'&&$('#bot').dataset.show==='0');$('#top').click();ok('↑ 平滑回頂',w.__st.top===0&&w.__st.behavior==='smooth');
ok('全程無 JS 錯誤',w.__errs.length===0,w.__errs.join(';'));
const f=R.filter(r=>r[0]==='FAIL');
for(const r of R)console.log(r[0],r[1],r[2]?'— '+String(r[2]).slice(0,110):'');
console.log('\n總計',R.length,'項，失敗',f.length);
})();
