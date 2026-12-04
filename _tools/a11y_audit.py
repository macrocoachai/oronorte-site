import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r"""
() => {
 function lum(c){const m=c.match(/[\d.]+/g);if(!m)return null;const [r,g,b,a]=m.map(Number);if(a===0)return null;return [r,g,b].map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)}).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0)}
 function bg(el){while(el){const cs=getComputedStyle(el);if(el===document.body||el===document.documentElement)return lum('rgb(7,6,5)');if(cs.backgroundImage!=='none')return null;const c=cs.backgroundColor;const m=c.match(/[\d.]+/g);if(m&&(m.length<4||+m[3]>=.6))return lum(c);el=el.parentElement}return lum('rgb(7,6,5)')}
 const out={lowContrast:[],smallTap:[],tinyText:[],overflow:document.documentElement.scrollWidth>innerWidth,noLabel:[]};
 for(const el of document.querySelectorAll('body *')){const cs=getComputedStyle(el);if(cs.display==='none'||cs.visibility==='hidden')continue;
  const txt=[...el.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');
  const r=el.getBoundingClientRect();if(r.width===0)continue;
  if(txt){const fs=parseFloat(cs.fontSize);if(cs.webkitTextFillColor==='rgba(0, 0, 0, 0)'||cs.color==='rgba(0, 0, 0, 0)')continue;const fg=lum(cs.color),b=bg(el);if(fg!==null&&b!==null){const cr=(Math.max(fg,b)+.05)/(Math.min(fg,b)+.05);const need=(fs>=24||(fs>=18.66&&+cs.fontWeight>=700))?3:4.5;if(cr<need)out.lowContrast.push(`${cr.toFixed(2)} ${cs.color} ${fs}px "${txt.slice(0,40)}"`)}
   if(fs<12)out.tinyText.push(`${fs}px "${txt.slice(0,40)}"`)}
  if(el.matches('a,button,input,select,summary,[role=button]')&&(r.height<44||r.width<44)&&!(el.matches('a')&&getComputedStyle(el).display==='inline'))out.smallTap.push(`${Math.round(r.width)}x${Math.round(r.height)} ${el.tagName} "${(el.textContent||el.placeholder||'').trim().slice(0,30)}"`);
  if(el.matches('input:not([type=checkbox]):not([type=hidden]),select')&&!el.labels?.length&&!el.getAttribute('aria-label'))out.noLabel.push(el.id||el.placeholder)}
 for(const k of ['lowContrast','smallTap','tinyText'])out[k]=[...new Set(out[k])];
 return out}
"""
async def run():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for url in sys.argv[1:]:
      pg=await b.new_page(viewport={'width':390,'height':844})
      await pg.route('**/*posthog*',lambda r:r.abort())
      await pg.goto('http://localhost:8765'+url,wait_until='load');await pg.wait_for_timeout(1500)
      r=await pg.evaluate(JS)
      print('==',url,'overflow:',r['overflow'],'| noLabel:',r['noLabel'])
      for k in ['lowContrast','smallTap','tinyText']:print(' ',k,len(r[k]),r[k][:12])
    await b.close()
asyncio.run(run())
