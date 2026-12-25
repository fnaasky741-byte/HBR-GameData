const {JSDOM}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync(process.argv[2]||__dirname+'/../output/緋染天空_戰型圖鑑.html','utf8');
const EXP=JSON.parse(`[{"name": "心眼+我方全體", "effects": ["心眼"], "targets": ["我方全體"], "logic": "or", "keys": [21, 32, 39, 40, 42, 51, 54, 114, 125, 126, 249, 306]}, {"name": "心眼+自己/前衛", "effects": ["心眼"], "targets": ["自己", "前衛"], "logic": "or", "keys": [48, 63, 81, 101, 108, 144, 223, 232, 249]}, {"name": "防禦力下降(回合)+敵方全體", "effects": ["防禦力下降(回合)"], "targets": ["敵方全體"], "logic": "or", "keys": [6, 10, 11, 31, 36, 47, 53, 60, 88, 100, 133, 135, 153, 157, 189, 212, 339, 348, 352]}, {"name": "只選後衛", "effects": [], "targets": ["後衛"], "logic": "or", "keys": [55, 79, 171, 176, 229, 230]}, {"name": "AND 心眼+暴擊率上升+我方全體", "effects": ["心眼", "暴擊率上升"], "targets": ["我方全體"], "logic": "and", "keys": [54, 125]}, {"name": "OR 技能攻擊力上升+暴擊率上升+前衛", "effects": ["技能攻擊力上升", "暴擊率上升"], "targets": ["前衛"], "logic": "or", "keys": [2, 5, 21, 26, 32, 37, 39, 40, 54, 96, 101, 117, 118, 125, 139, 199, 223, 238, 317, 329, 330, 333, 344, 346, 358, 364, 370, 378]}, {"name": "ANY屬性連擊(大)+自己", "effects": ["ANY:屬性連擊(大)"], "targets": ["自己"], "logic": "or", "keys": []}, {"name": "只選其他", "effects": [], "targets": ["其他"], "logic": "or", "keys": [8, 17, 21, 23, 27, 35, 46, 53, 61, 84, 95, 96, 111, 122, 133, 142, 165, 169, 199, 221, 256, 259, 306, 318, 330, 342]}, {"name": "只選敵方單體+敵方全體", "effects": [], "targets": ["敵方單體", "敵方全體"], "logic": "or", "keys": [1, 2, 3, 4, 6, 9, 10, 11, 12, 13, 15, 16, 17, 19, 20, 21, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 36, 37, 39, 40, 43, 45, 47, 48, 49, 50, 52, 53, 55, 56, 57, 58, 60, 61, 63, 68, 77, 78, 85, 87, 88, 90, 95, 98, 100, 105, 110, 112, 113, 120, 123, 124, 126, 128, 129, 133, 135, 136, 138, 139, 141, 142, 147, 149, 150, 152, 153, 155, 157, 158, 159, 161, 162, 163, 165, 166, 167, 168, 169, 174, 175, 180, 181, 183, 187, 189, 192, 194, 197, 198, 205, 206, 208, 211, 212, 214, 217, 218, 220, 221, 224, 226, 227, 231, 232, 235, 237, 242, 243, 246, 247, 248, 253, 254, 259, 263, 264, 267, 268, 271, 273, 276, 277, 278, 279, 283, 285, 287, 294, 296, 297, 300, 301, 302, 303, 314, 315, 316, 325, 330, 331, 337, 338, 339, 342, 348, 352, 353, 359, 366, 371, 374, 376, 380, 382]}, {"name": "SP回復+自己", "effects": ["SP回復"], "targets": ["自己"], "logic": "or", "keys": [2, 4, 20, 25, 26, 27, 28, 30, 56, 62, 68, 73, 78, 83, 101, 103, 111, 116, 119, 136, 139, 146, 151, 152, 160, 163, 168, 172, 186, 195, 197, 215, 230, 232, 262, 274, 291, 306, 318, 323, 347, 350, 354]}]`);
function load(){const dom=new JSDOM(html,{runScripts:'dangerously',url:'http://localhost/',pretendToBeVisual:true,beforeParse(w){w.scrollTo=()=>{};w.__e=[];w.confirm=()=>true;w.addEventListener('error',e=>w.__e.push(e.message))}});return dom.window}
const R=[];const ok=(n,c,x='')=>R.push([c?'PASS':'FAIL',n,x]);
const w=load(),d=w.document;const $=s=>d.querySelector(s),$$=s=>[...d.querySelectorAll(s)],ev=s=>w.eval(s);
ok('載入無錯誤',w.__e.length===0,w.__e.join(';'));
$('#t2').click();
// --- UI structure
const row=$('#stg');const btns=$$('#stg .chip').map(b=>b.textContent);
ok('「對象」列：8 顆按鈕、順序正確',btns.join(',')==='敵方單體,敵方全體,自己,前衛,我方全體,我方單體,後衛,其他',btns.join(','));
ok('敵／我／其他之間有 2 條分隔線',$$('#stg .sep').length===2);
ok('按鈕不顯示人數',!$$('#stg .chip').some(b=>/\d/.test(b.textContent)));
ok('位置在「類型」與「職階」之間',$('#swp').nextElementSibling===row&&row.nextElementSibling===$('#sro'));
ok('標籤「對象」',$('#stg .lbl').textContent==='對象');
const chipK=k=>$$('#sk-body .chip[data-k]').find(b=>b.dataset.k===k);
const tgl=n=>$$('#stg .chip').find(b=>b.textContent===n);
// --- part-level matching vs independent expectation
let allok=true;
for(const e of EXP){
  $('#sk-rs').click();
  $('#sk-body [data-l='+e.logic+']').click();
  e.targets.forEach(t=>tgl(t).click());
  let skipped=false;
  for(const k of e.effects){const c=chipK(k);if(!c||c.disabled){skipped=true;break}c.click()}
  let got;
  if(skipped){got=[]}
  else{
    if(!e.effects.length){const b=$('#sk-body .inl .pbtn[data-bt]');if(b&&/展開/.test(b.textContent))b.click()}
    got=$$('#sk-body .inl .c').map(c=>+c.dataset.k).sort((a,b)=>a-b);
  }
  const pass=JSON.stringify(got)===JSON.stringify(e.keys);if(!pass)allok=false;
  ok('比對：'+e.name,pass,'實際 '+got.length+' / 預期 '+e.keys.length+(skipped?'（按鈕為灰色＝0）':''));
}
$('#sk-rs').click();
// --- counts follow targets
const base=+chipK('心眼').textContent.match(/\((\d+)\)/)[1];tgl('我方全體').click();const c2=+chipK('心眼').textContent.match(/\((\d+)\)/)[1];
ok('效果按鈕數字套用對象（心眼 '+base+' → '+c2+'）',c2===12&&c2<base);
tgl('我方全體').click();tgl('自己').click();ok('對象之間 OR（自己＋前衛）',(tgl('前衛').click(),+chipK('心眼').textContent.match(/\((\d+)\)/)[1]===9));
$('#sk-rs').click();
// --- capsules
chipK('心眼').click();ok('只選效果時：卡片顯示命中的「效果・對象」膠囊',$$('#sk-body .inl .c').every(c=>c.querySelector('.caps'))&&/心眼・/.test($('#sk-body .inl .caps').textContent),$('#sk-body .inl .caps').textContent);
tgl('我方全體').click();ok('效果＋對象：只顯示符合的膠囊',$$('#sk-body .inl .cap:not([hidden])').every(c=>/^心眼・我方全體(\(自己除外\))?$/.test(c.textContent)),$('#sk-body .inl .cap').textContent);
$('#sk-rs').click();ok('未選效果與對象時卡片不顯示膠囊',$$('#sk-body .caps').length===0);
// 3-cap limit + expand/collapse
tgl('自己').click();$('#sk-body .inl .pbtn[data-bt]')&&/展開/.test($('#sk-body .inl .pbtn[data-bt]').textContent)&&$('#sk-body .inl .pbtn[data-bt]').click();
const cardMany=$$('#sk-body .inl .c').find(c=>c.querySelectorAll('.cap').length>4);
ok('只選對象時，命中多個效果的卡片存在',!!cardMany);
if(cardMany){const vis=()=>[...cardMany.querySelectorAll('.cap:not(.cap-more):not([hidden])')].length;const mo=cardMany.querySelector('.cap-more');
 ok('預設最多顯示 3 個，並有「+N」',vis()===3&&/^\+\d+$/.test(mo.textContent),'+'+mo.dataset.n);
 const n=+mo.dataset.n,total=cardMany.querySelectorAll('.cap:not(.cap-more)').length;ok('+N 的 N＝未顯示的數量',n===total-3);
 mo.click();ok('點「+N」就地展開全部、按鈕變「收起」',vis()===total&&mo.textContent==='收起'&&mo.getAttribute('aria-expanded')==='true'&&$('#md').hidden);
 mo.click();ok('再點一次收回',vis()===3&&mo.textContent==='+'+n);
 ok('膠囊使用完整名稱與原始對象寫法',[...cardMany.querySelectorAll('.cap:not(.cap-more)')].every(c=>/^.+・(自己)$/.test(c.textContent)));
}
// original-target wording for (自己除外)
$('#sk-rs').click();tgl('前衛').click();$('#sk-body .inl .pbtn[data-bt]')&&/展開/.test($('#sk-body .inl .pbtn[data-bt]').textContent)&&$('#sk-body .inl .pbtn[data-bt]').click();
const txt=ev("[...new Set(SKH.flatMap(a=>a.map(x=>HO[x[2]])))].sort().join('、')");ok('原始對象名稱寫法',/前衛\(自己除外\)/.test(txt)&&/我方單體\(自己除外\)/.test(txt)&&!/ \(/.test(txt),txt);
// tag fix
ok('已移除「技能攻擊力上升・敵方」的異常組合',ev("SKH.every(a=>a.every(x=>!(HT[x[0]]==='技能攻擊力上升'&&(x[1]===0||x[1]===1))))"));
// click card behaviours inside results still work
$('#sk-rs').click();chipK('心眼').click();const c0=$('#sk-body .inl .c');c0.querySelector('.pb').click();ok('結果卡片「＋」可加入編隊',ev('PT.length')===1);c0.click();ok('點卡片開詳細視窗',!$('#md').hidden);$('#mx').click();
// reset clears targets
tgl('自己').click();$('#sk-rs').click();ok('清除條件會取消對象',$$('#stg .chip[aria-pressed="true"]').length===0&&ev('STG.size')===0);
// base panel title shows 對象
tgl('後衛').click();ok('基礎條件標題顯示「對象：後衛」',/對象：後衛/.test($('#sk-body .inl .ih b').textContent),$('#sk-body .inl .ih b').textContent.replace(/\s+/g,' '));
// help
ok('功能說明已加入對象一句',/「對象」可複選/.test($('#help').textContent)&&$$('#help li').length===10);
// style tab untouched
$('#t1').click();ok('戰型分頁卡片不顯示膠囊',$$('#list .caps').length===0);
ok('全程無 JS 錯誤',w.__e.length===0,w.__e.join(';'));
for(const r of R)console.log(r[0],r[1],r[2]?'— '+String(r[2]).slice(0,110):'');console.log('\n總計',R.length,'失敗',R.filter(r=>r[0]==='FAIL').length);
