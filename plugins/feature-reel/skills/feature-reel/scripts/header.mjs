// Render a phone-style address bar PNG to stack above phone frames: node header.mjs example.org header.png [width=1080]
import {launch} from './browser.mjs';
const [domain='example.org',out='header.png',width='1080']=process.argv.slice(2),W=+width,H=Math.round(W*156/1080),k=W/1080;
const b=await launch(),p=await b.newPage({viewport:{width:W,height:H}});
await p.setContent(`<style>html,body{margin:0;width:${W}px;height:${H}px;overflow:hidden;background:${process.env.HEADER_BG||'#f4f1e8'};font-family:-apple-system,"Segoe UI","Helvetica Neue",Helvetica,Arial,sans-serif}
.bar{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;border-bottom:${2*k}px solid #d9d3c4}
.pill{width:${900*k}px;height:${96*k}px;border-radius:${48*k}px;background:${process.env.HEADER_PILL||'#e6e0d1'};display:flex;align-items:center;justify-content:center;gap:${18*k}px;color:#191713;font-size:${40*k}px}
svg{width:${30*k}px;height:${36*k}px}</style><div class="bar"><div class="pill"><svg viewBox="0 0 20 24"><rect x="2" y="10" width="16" height="13" rx="3" fill="#191713"/><path d="M5.5 10V7a4.5 4.5 0 0 1 9 0v3" fill="none" stroke="#191713" stroke-width="2.6"/></svg><span></span></div></div>`);
await p.locator('span').evaluate((el,d)=>el.textContent=d,domain);await p.screenshot({path:out});await b.close();console.log(out,W+'×'+H);
