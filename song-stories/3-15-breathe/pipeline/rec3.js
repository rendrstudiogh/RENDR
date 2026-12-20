const {chromium}=require('playwright');
const [a,b0]=process.argv.slice(2).map(Number);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file:///home/user/songstory/breathe/index.html?capture');await p.waitForTimeout(800);
for(let i=a;i<b0;i++){await p.evaluate(t=>__render(t),i/30);await p.screenshot({path:`/tmp/claude-0/s/494461541995/scratchpad/fr3/${String(i).padStart(4,'0')}.png`});}
await b.close();})();
