#!/usr/bin/env node
/* Skærmbilleder til guide.html. Kun et udviklingsværktøj: siden selv bruger ingen biblioteker.
   Kør fra repoets rod:   node guide/skud.js
   Kræver Playwright:     npm i --no-save playwright   (eller NODE_PATH=<mappe med playwright>/node_modules)
   Laver guide/<navn>-lys.png og guide/<navn>-moerk.png, plus guide/skud-data.js med billedstørrelser og
   markørernes placering i procent (window.SKUD), så .pin-markørerne i guiden rammer præcist. */
const {chromium}=require('playwright');
const path=require('path'), fs=require('fs');
const ROOT=path.resolve(__dirname,'..'), URL='file://'+path.join(ROOT,'index.html'), OUT=__dirname;
const vent=ms=>new Promise(r=>setTimeout(r,ms));

/* Hvert skud: forbered siden, vælg det element der fotograferes, og navngiv de punkter markørerne peger på. */
const SKUD=[
  {navn:'matrix',w:1000,mål:'#matrix',pins:{celle:'.row >> nth=2 >> .cell >> nth=0',kant:'.row >> nth=2 >> .cell.edge >> nth=1',hb:'.heads .hb >> nth=5',guld:'.legend span >> nth=3',top6:'.g-champ'}},
  {navn:'celle',w:1000,før:async p=>{await p.click('.row >> nth=2 >> .cell.on >> nth=2');await vent(700);},mål:'#sheetcard',pins:{me:'.sh-row.me .sh-bar',streg:'.sh-row >> nth=0 >> .sh-bar b'}},
  {navn:'detaljer',w:1000,før:async p=>{await p.click('.row >> nth=2 >> .nm');await vent(700);},mål:'.row.open',pins:{status:'.row.open .chip',kampe:'.row.open .opp',stats:'.row.open .stat >> nth=3',range:'.row.open .range'}},
  {navn:'skyder',w:1000,før:async p=>{await p.fill('#left','2');await p.dispatchEvent('#left','input');await vent(900);},mål:'#view-matrix',klip:{h:620},pins:{play:'#play',skyder:'#left',hint:'#hint'}},
  {navn:'tredje',w:1000,før:async p=>{await p.click('#tab-3');await p.waitForSelector('#stage canvas',{timeout:20000});await vent(3500);},mål:'#view-3d .panel',pins:{stage:'#stage',chips:'#chips3'},valgfri:true},
  {navn:'hvis',w:1000,hash:'#hvis=AGF-RFC:H,FCM-SIF:U,VFF-SJF:T',før:async p=>{await vent(500);await p.click('.hv-m[data-k="FCN-LBK"] .hv-o[data-v="H"]');await vent(500);},mål:'#hvis',pins:{runde:'.hv-rb[aria-selected=true]',valg:'.hv-m[data-k="FCN-LBK"] .hv-o[data-v="H"]',nulstil:'#hv-reset'}},
  {navn:'hvis-matrix',w:1000,hash:'#hvis=AGF-RFC:H,FCM-SIF:U,VFF-SJF:T,FCN-LBK:H',før:async p=>{await vent(500);await p.click('.row >> nth=6 >> .nm');await vent(800);},mål:'#matrix',klip:{h:760},pins:{chip:'.row.open .chip',pts:'.row >> nth=6 >> .pts',cyc:'.row.open .hv-cyc >> nth=1'},forfra:'#view-matrix'},
  {navn:'kritiske',w:1000,før:async p=>{await p.waitForSelector('.kr-m');await p.click('.kr-rb[data-r="alle"]');await vent(1200);},mål:'#kritiske',pins:{top:'.kr-m >> nth=0 >> .kr-t',bar:'.kr-m >> nth=0 >> .kr-bar',faner:'.kr-rb >> nth=0'}},
  {navn:'mithold',w:1000,lager:{'superliga-mit-hold':'VFF'},før:async p=>{await p.waitForSelector('#mit-hold .mh-stats');await vent(900);},mål:'#mit-hold',pins:{saet:'#mit-hold .mh-x',sikker:'#mit-hold .mh-stat >> nth=2',skift:'#mh-skift'}},
  {navn:'sandsynligheder',w:1000,før:async p=>{await vent(700);await p.evaluate(()=>{const m=document.getElementById('matrix');if(m)m.scrollIntoView({block:'center'})});await vent(500);},mål:'#matrix',klip:{h:600},pins:{pct:'.cell.on .sp-p',top6:'.row .pts .sp-top'}},
  {navn:'tooltip',w:1000,efter:async p=>{await p.locator('.row >> nth=3 >> .cell >> nth=11').hover();await vent(700);},mål:'#matrix',klip:{fra:'.row >> nth=1',h:240},pins:{boble:'.tp'}},
  {navn:'vej',w:1000,før:async p=>{await p.click('.row >> nth=2 >> .cell.on >> nth=5');await vent(600);await p.click('.vej-tabs [data-tab="vej"]');await p.waitForSelector('.vej-node',{timeout:5000});await vent(1100);await p.evaluate(()=>{const b=document.querySelector('#sheetcard .vej-scroll'),r=document.querySelector('.vej-node.root');if(b&&r)b.scrollTop=Math.max(0,r.offsetTop-b.clientHeight/2);});await vent(300);},mål:'#sheetcard',pins:{rod:'.vej-node.root',gren:'.vej-node:not(.root)',forklaring:'#vej-detail'}},
  {navn:'vej-blad',w:1000,før:async p=>{await p.click('.row >> nth=2 >> .cell.on >> nth=5');await vent(600);await p.click('.vej-tabs [data-tab="vej"]');await p.waitForSelector('.vej-node',{timeout:5000});await vent(900);await p.evaluate(()=>{const e=document.querySelector('.vej-node.dep');if(e)e.click()});await vent(400);
      await p.evaluate(()=>{const b=document.querySelector('#sheetcard .vej-scroll'),e=document.querySelector('.vej-node[aria-selected="true"]');
        if(b&&e){b.scrollLeft=Math.max(0,e.offsetLeft+e.offsetWidth-b.clientWidth+28);b.scrollTop=Math.max(0,e.offsetTop-b.clientHeight/2);}});
      await vent(400);for(let n=0;n<40;n++){const t=await p.textContent('#vej-detail');if(/Mulig, hvis/.test(t)&&!/Regner/.test(t))break;await vent(200);}await vent(400);},mål:'#sheetcard',pins:{valgt:'.vej-node[aria-selected="true"]',betingelse:'#vej-detail .vej-cond span'}},
  {navn:'kort',w:1000,før:async p=>{await vent(600);await p.click('#kort');await p.waitForSelector('#kt.open',{timeout:5000});await vent(900);},mål:'.kt-card',pins:{kort:'#kt-canvas',hent:'#kt-ned',del:'#kt-del'}},
  {navn:'mobil',w:390,h:844,før:async p=>{await p.evaluate(()=>localStorage.setItem('superliga-mit-hold','BIF'));await p.reload();await p.waitForSelector('#mit-hold .mh-stats');await vent(1800);},mål:null,pins:{}}
];

(async()=>{
  const b=await chromium.launch(); const data={};
  for(const s of SKUD){
    for(const [tema,suffix] of [['light','lys'],['dark','moerk']]){
      const ctx=await b.newContext({viewport:{width:s.w,height:s.h||1000},deviceScaleFactor:2,colorScheme:tema,reducedMotion:'reduce'});
      const p=await ctx.newPage(); const fejl=[]; p.on('pageerror',e=>fejl.push(e.message));
      if(s.lager)await p.addInitScript(l=>{for(const k in l)localStorage.setItem(k,l[k]);},s.lager);
      try{
        await p.goto(URL+(s.hash||'')); await vent(900);
        if(s.før)await s.før(p);
        await p.mouse.move(1,1); await vent(250);   /* ingen hængende hover-bobler på billedet */
        let box;
        if(s.mål){const el=p.locator(s.mål).first(); await el.scrollIntoViewIfNeeded(); await vent(200); box=await el.boundingBox();}
        if(s.efter)await s.efter(p);   /* fx hover, efter at siden er scrollet på plads */
        else box={x:0,y:0,width:s.w,height:s.h||1000};
        if(s.klip&&s.klip.fra){const f=await p.locator(s.klip.fra).first().boundingBox(); box={x:box.x,y:f.y-70,width:box.width,height:s.klip.h};}
        else if(s.klip&&s.klip.h)box={x:box.x,y:box.y,width:box.width,height:Math.min(box.height,s.klip.h)};
        box={x:Math.max(0,box.x-8),y:Math.max(0,box.y-8),width:box.width+16,height:box.height+16};
        const pins={};
        for(const n in s.pins){const pb=await p.locator(s.pins[n]).first().boundingBox().catch(()=>null);
          if(!pb)continue;
          const px=+((pb.x+pb.width/2-box.x)/box.width*100).toFixed(1), py=+((pb.y+pb.height/2-box.y)/box.height*100).toFixed(1);
          if(px<0||px>100||py<0||py>100){console.log('  advarsel: markør',n,'ligger uden for billedet ('+px+','+py+') og springes over');continue;}
          pins[n]=[px,py];}
        await p.screenshot({path:path.join(OUT,s.navn+'-'+suffix+'.png'),clip:box});
        if(suffix==='lys')data[s.navn]={w:Math.round(box.width),h:Math.round(box.height),pins};
        console.log('ok',s.navn,suffix,Object.keys(pins).join(','),fejl.length?'FEJL '+fejl:'');
      }catch(e){console.log((s.valgfri?'sprunget over ':'FEJL ')+s.navn+' '+suffix+': '+e.message.split('\n')[0]); if(!s.valgfri)process.exitCode=1;}
      await ctx.close();
    }
  }
  fs.writeFileSync(path.join(OUT,'skud-data.js'),'/* Lavet af guide/skud.js. Ret ikke i hånden. */\nwindow.SKUD='+JSON.stringify(data)+';\n');
  await b.close();
})();
