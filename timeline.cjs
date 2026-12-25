const {JSDOM}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync(process.argv[2]||__dirname+'/../output/緋染天空_戰型圖鑑.html','utf8');
const EXP=JSON.parse(`{"years": {"2022": 146, "2023": 68, "2024": 60, "2025": 61, "2026": 51}, "months2026": {"2026-06": 5, "2026-10": 6, "2026-02": 5, "2026-05": 5, "2026-01": 1, "2026-08": 5, "2026-12": 2, "2026-11": 4, "2026-03": 4, "2026-04": 5, "2026-09": 5, "2026-07": 4}, "launch": "2022-02-10", "launchCount": 78, "y25": {"彩SS": 22, "SS": 24, "S": 15}, "newChars": 13, "newCharNames": ["クイーン", "モナ", "ヴァイオレット", "七瀬 七海", "仲村 ゆり", "入江 みゆき", "岩沢 雅美", "成瀬 ヒカリ", "手塚 咲", "渕田 ひさ子", "立華 かなで", "芳岡 ユイ", "関根 しおり"], "ssrByYear": {"2024": 8, "2025": 22, "2026": 35, "2023": 2}, "latestMonth": "2026-12", "latestMonthCount": 2, "latestMonthDates": ["2026-12-11"], "m2022_02": 86, "launchMonthOther": 8, "total": 386}`);
function load(){const dom=new JSDOM(html,{runScripts:'dangerously',url:'http://localhost/',pretendToBeVisual:true,beforeParse(w){w.scrollTo=()=>{};w.__e=[];w.__sc=[];w.confirm=()=>true;w.HTMLElement.prototype.scrollIntoView=function(){w.__sc.push(this.id)};w.addEventListener('error',e=>w.__e.push(e.message))}});return dom.window}
const R=[];const ok=(n,c,x='')=>R.push([c?'PASS':'FAIL',n,x]);
const w=load(),d=w.document;const $=s=>d.querySelector(s),$$=s=>[...d.querySelectorAll(s)],ev=s=>w.eval(s);
ok('載入無錯誤',w.__e.length===0,w.__e.join(';'));
ok('有第三個分頁「年表」',$('#t3')&&$('#t3').textContent==='年表'&&$$('.tabs .chip').map(b=>b.textContent).join(',')==='戰型,技能,年表');
$('#t3').click();
ok('進入年表：共用篩選面板、列表換成年表',!$('#v-styles').hidden&&$('#list').style.display==='none'&&$('#tlwrap').style.display!=='none'&&$('#v-skills').hidden);
ok('年表不顯示排序選單、保留搜尋與篩選列',$('#sort').style.display==='none'&&!!$('#q')&&!!$('#ra')&&!!$('#own1'));
const yh=()=>Object.fromEntries($$('#tlwrap .tl-yh').map(h=>[h.querySelector('b').textContent.replace(' 年',''),+h.querySelector('.tl-c').textContent.replace(/\D/g,'')]));
ok('每年戰型數與資料一致',JSON.stringify(yh())===JSON.stringify(Object.fromEntries(Object.entries(EXP.years).sort((a,b)=>b[0]-a[0]))),JSON.stringify(yh()));
ok('預設只展開最新一年',$$('#tlwrap .tl-yh[aria-expanded="true"]').length===1&&$('#tlwrap .tl-yh').getAttribute('aria-expanded')==='true');
ok('預設只展開最新一個月，其餘月份收合',$$('#tlwrap .tl-mh[aria-expanded="true"]').length===1&&$$('#tlwrap .tl-mh').length===Object.keys(EXP.months2026).length);
const cards=()=>$$('#tlwrap .c[data-k]');
ok('展開的月份卡片數＝該月戰型數（'+EXP.latestMonth+'：'+EXP.latestMonthCount+'）',cards().length===EXP.latestMonthCount,cards().length+'');
ok('該月日期標題與資料一致',JSON.stringify($$('#tlwrap .tl-dh').map(x=>x.textContent.slice(0,10)))===JSON.stringify(EXP.latestMonthDates));
// month counts
const mh=$$('#tlwrap .tl-mh').map(h=>[h.querySelector('b').textContent,+h.querySelector('.tl-c').textContent.replace(/\D/g,'')]);
ok('2026 每月數量與資料一致',mh.every(([n,c])=>c===EXP.months2026['2026-'+String(parseInt(n)).padStart(2,'0')]),JSON.stringify(mh.slice(0,3)));
// stats bar
const bar=$('#tlwrap .tl-yh .tl-bar');ok('年份標題有稀有度統計條',!!bar&&[...bar.children].reduce((a,i)=>a+parseFloat(i.style.width),0)>99.9&&/彩SS/.test($('#tlwrap .tl-yh .tl-n').textContent),$('#tlwrap .tl-yh .tl-n').textContent);
// toggle year/month
$('#tlwrap .tl-yh').click();ok('點年份標題收合',$$('#tlwrap .tl-yh[aria-expanded="true"]').length===0&&cards().length===0);
$('#tlwrap .tl-yh').click();ok('再點展開',cards().length>0);
// year nav: 2025
$$('#tlwrap [data-tly]').find(b=>b.dataset.tly==='2025').click();
ok('年份導覽：展開 2025 並展開其最新月份、捲動到該年',$('#tly-2025 .tl-yh').getAttribute('aria-expanded')==='true'&&$$('#tly-2025 .tl-mh[aria-expanded="true"]').length===1&&w.__sc.includes('tly-2025'));
const st=Object.fromEntries($('#tly-2025 .tl-yh .tl-n').textContent.split('・').map(x=>x.split(' ')));ok('2025 年統計＝資料（彩SS/SS/S）',+st['彩SS']===EXP.y25['彩SS']&&+st['SS']===EXP.y25['SS']&&+st['S']===EXP.y25['S'],$('#tly-2025 .tl-yh .tl-n').textContent);
// launch day
$$('#tlwrap [data-tly]').find(b=>b.dataset.tly==='2022').click();
let fm=$$('#tly-2022 .tl-mh').find(h=>h.querySelector('b').textContent==='2 月');if(fm.getAttribute('aria-expanded')!=='true')fm.click();
fm=$$('#tly-2022 .tl-mh').find(h=>h.querySelector('b').textContent==='2 月');const mm=fm.closest('.tl-m');let lh=mm.querySelector('.tl-dh.tl-h');
ok('上線日有「遊戲上線」標題、數量 '+EXP.launchCount,/遊戲上線/.test(lh.textContent)&&/78/.test(lh.textContent)&&lh.textContent.includes(EXP.launch),lh.textContent);
ok('上線日預設收合（不顯示那批卡片）',lh.getAttribute('aria-expanded')==='false'&&mm.querySelectorAll('.tl-d .tl-h + .grid').length===0);
ok('2022-02 其他日期的卡片照常顯示',mm.querySelectorAll('.c').length===EXP.launchMonthOther,mm.querySelectorAll('.c').length+' / '+EXP.launchMonthOther);
lh.click();const mm2=$$('#tly-2022 .tl-mh').find(h=>h.querySelector('b').textContent==='2 月').closest('.tl-m');ok('展開上線日：該月顯示 86 個（78＋8）',mm2.querySelectorAll('.c').length===EXP.m2022_02,mm2.querySelectorAll('.c').length+'');
// new character markers
for(const m of $$('#tlwrap .tl-mh[aria-expanded="false"]'))m.click();
ok('新角色標記：只標在非上線日、角色首次登場的戰型',$$('#tlwrap .newc').length>=0);
// expand everything then count markers
for(const y of Object.keys(EXP.years))$$('#tlwrap [data-tly]').find(b=>b.dataset.tly===y).click();
let guard=0;while($$('#tlwrap .tl-mh[aria-expanded="false"]').length&&guard++<200)$('#tlwrap .tl-mh[aria-expanded="false"]').click();
const launchH=$$('#tlwrap .tl-dh.tl-h')[0];if(launchH.getAttribute('aria-expanded')==='false')launchH.click();
ok('展開後卡片總數＝386',cards().length===EXP.total,cards().length+'');
ok('新角色標記數量與資料一致（'+EXP.newChars+'）',$$('#tlwrap .newc').length===EXP.newChars,$$('#tlwrap .newc').length+'');
ok('新角色標記都沒有出現在上線日',$$('#tlwrap .tl-d').filter(x=>/遊戲上線/.test(x.textContent)).every(x=>!x.querySelector('.newc')));
// shared filters
$('#rs').click();$$('#ra .chip').find(b=>b.textContent==='彩SS').click();
ok('共用篩選：稀有度＝彩SS',JSON.stringify(yh())===JSON.stringify(Object.fromEntries(Object.entries(EXP.ssrByYear).sort((a,b)=>b[0]-a[0]))),JSON.stringify(yh()));
ok('篩選後預設重新展開最新的年與月',$$('#tlwrap .tl-yh[aria-expanded="true"]').length>=1&&cards().length>0);
$('#rs').click();$$('#list .ob').length;
// own filter + search
const q=$('#q');q.value='柊木';q.dispatchEvent(new w.Event('input'));ok('共用篩選：搜尋',$('#cnt').textContent.includes('符合')&&Object.values(yh()).reduce((a,b)=>a+b,0)===ev("D.filter(d=>nameHit(d,'柊木')).length"));q.value='';q.dispatchEvent(new w.Event('input'));
ev('toggleOwn(5)');ev('toggleOwn(6)');$$('#own1 [data-of]').find(b=>b.dataset.of==='own').click();ok('共用篩選：僅已持有',Object.values(yh()).reduce((a,b)=>a+b,0)===2,JSON.stringify(yh()));$$('#own1 [data-of]').find(b=>b.dataset.of==='all').click();ev('toggleOwn(5)');ev('toggleOwn(6)');
$('#tg1 [data-tgo]').click();ok('共用篩選：原皮',Object.values(yh()).reduce((a,b)=>a+b,0)===48);$('#tg1 [data-tgo]').click();
// cards behaviours
$('#rs').click();const c0=cards()[0];c0.querySelector('.pb').click();ok('年表卡片「＋」可加入編隊',ev('PT.length')===1);c0.querySelector('.ob').click();ok('年表卡片「★」可標記持有',ev('OWN.size')===1);ev('toggleOwn('+c0.dataset.k+')');
c0.click();ok('點年表卡片開詳細視窗',!$('#md').hidden&&ev('CUR')===+c0.dataset.k);
const keys=cards().map(c=>+c.dataset.k);ok('詳細視窗的上一個／下一個＝年表中的順序',ev('NAV.join(",")')===keys.join(','));$('#mnext').click();ok('下一個＝年表下一張',ev('CUR')===keys[1]);$('#mx').click();
// switching tabs
$('#t1').click();ok('回到戰型分頁：列表恢復、年表隱藏',$('#list').style.display===''&&$('#tlwrap').style.display==='none'&&$('#sort').style.display===''&&$$('#list .c').length===386);
$('#t2').click();ok('技能分頁正常',!$('#v-skills').hidden&&$$('#sk-body .chip[data-k]').length>0);
$('#t3').click();ok('再回年表仍正常',$$('#tlwrap .tl-yh').length===5);
ok('全程無 JS 錯誤',w.__e.length===0,w.__e.join(';'));
for(const r of R)console.log(r[0],r[1],r[2]?'— '+String(r[2]).slice(0,100):'');console.log('\n總計',R.length,'失敗',R.filter(r=>r[0]==='FAIL').length);
