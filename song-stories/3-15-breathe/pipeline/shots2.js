const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file:///home/user/songstory/breathe/index.html?capture');await p.waitForTimeout(800);
const ts=process.argv.slice(2).map(Number);
for(const t of ts){await p.evaluate(t=>__render(t),t);await p.screenshot({path:`/tmp/claude-0/s/494461541995/scratchpad/b${t}.png`});}
console.log(errs.join('\n')||'no errors');await b.close();})();
