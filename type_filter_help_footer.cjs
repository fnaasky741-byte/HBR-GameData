const {JSDOM}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync((process.argv[2]||__dirname+'/../output/緋染天空_戰型圖鑑.html'),'utf8');
const w=new JSDOM(html,{runScripts:'dangerously',url:'http://localhost/',pretendToBeVisual:true,beforeParse(w){w.scrollTo=()=>{};w.__e=[];w.addEventListener('error',e=>w.__e.push(e.message))}}).window,d=w.document;
const $=s=>d.querySelector(s),$$=s=>[...d.querySelectorAll(s)],ev=s=>w.eval(s);const R=[];const ok=(n,c,x='')=>R.push([c?'PASS':'FAIL',n,x]);
ok('載入無錯誤',w.__e.length===0,w.__e.join(';'));
$('#t2').click();
ok('技能分頁基礎列順序',$$('#v-skills > .row').map(r=>r.id).join(',').includes('sra,su,se,swp,stg,sro'),$$('#v-skills > .row').map(r=>r.id).join(','));
const chips=$$('#swp .chip');ok('技能分頁有「類型」列：斬／突／打',$('#swp .lbl').textContent==='類型'&&chips.map(b=>b.textContent.trim()).join(',')==='斬,突,打',chips.map(b=>b.textContent.trim()).join(','));
let allok=true,det=[];
for(let i=0;i<chips.length;i++){$('#sk-rs').click();const b=$$('#swp .chip')[i];b.click();const t=b.textContent.trim();const got=+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0],exp=ev(`D.filter(d=>d.w==='${t}').length`);det.push(t+':'+got);if(got!==exp)allok=false}
ok('每顆類型按鈕數量正確',allok,det.join(' '));
$('#sk-rs').click();$$('#swp .chip')[0].click();$$('#swp .chip')[1].click();ok('類型可複選（斬＋突）',+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0]===ev("D.filter(d=>d.w==='斬'||d.w==='突').length"));
const k='心眼';$$('#sk-body .chip[data-k]').find(b=>b.dataset.k===k).click();ok('類型＋效果按鈕：結果正確',+$('#sk-body .inl .ih span').textContent.match(/\d+/)[0]===ev("D.filter(d=>(d.w==='斬'||d.w==='突')&&hasTag(d,'心眼')).length"),$('#sk-body .inl .ih b').textContent.replace(/\s+/g,' '));
$('#sk-rs').click();$$('#swp .chip')[2].click();const c2=$$('#sk-body .chip[data-k]').find(b=>b.dataset.k==='脆弱(回合)');ok('效果按鈕的數字套用類型條件',+c2.textContent.match(/\((\d+)\)/)[1]===ev("D.filter(d=>d.w==='打'&&hasTag(d,'脆弱(回合)')).length"));
$('#sk-rs').click();ok('清除條件會取消類型',$$('#swp .chip[aria-pressed="true"]').length===0&&ev('SWp.size')===0);
// sanity: style tab type row unchanged
$('#t1').click();ok('戰型分頁的「類型」篩選仍正常',$$('#wp .chip').length===3);
// help
const li=$$('#help li');ok('功能說明 10 條',li.length===10&&/另有 8 項/.test($('#help .more').textContent));
console.log(li.map((l,i)=>(i+1)+'. '+l.textContent).join('\n'));
// footer
const fl=$$('.foot .note li');ok('最下方說明逐條列出（4 條）',fl.length===4&&$('.foot .note b').textContent==='聲明與資料來源');
console.log(fl.map((l,i)=>(i+1)+'. '+l.textContent).join('\n'));
ok('386 數字與連結仍正常',$('#n').textContent==='386'&&$('.foot a').href==='https://hbr.quest/');
for(const r of R)console.log(r[0],r[1],r[2]?'— '+String(r[2]).slice(0,100):'');console.log('總計',R.length,'失敗',R.filter(r=>r[0]==='FAIL').length);
