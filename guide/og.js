#!/usr/bin/env node
/* Laver og.png (1200x630) til Open Graph ud fra sidens eget delekort.
   Kør fra repoets rod: node guide/og.js   (kræver Playwright, som skud.js)
   Billedet bruger de samme data som siden: var SIM=, CELLS og PATHS. */
const {chromium}=require('playwright');
const path=require('path'), fs=require('fs');
(async()=>{
  const b=await chromium.launch();
  const p=await b.newPage({viewport:{width:1280,height:900}});
  await p.goto('file://'+path.join(__dirname,'..','index.html'),{waitUntil:'load'});
  await p.waitForSelector('.row .cell.on');
  await p.waitForFunction(()=>window.KORT&&window.KORT.dataURL,{timeout:20000});
  const url=await p.evaluate(()=>window.KORT.dataURL(1));
  const b64=url.replace(/^data:image\/png;base64,/, '');
  const buf=Buffer.from(b64,'base64');
  fs.writeFileSync(path.join(__dirname,'..','og.png'),buf);
  /* samme kort bruges i guiden i begge temaer, fordi kortet altid er i mørkt design */
  fs.writeFileSync(path.join(__dirname,'og-lys.png'),buf);
  fs.writeFileSync(path.join(__dirname,'og-moerk.png'),buf);
  console.log('og.png, guide/og-lys.png og guide/og-moerk.png skrevet');
  await b.close();
})();
