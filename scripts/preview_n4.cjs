// Exhaustive phone verification of the final N4 package, both directions and modes.
const {chromium,webkit}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..'),useWebkit=process.argv.includes('--webkit'),engine=useWebkit?'webkit':'chromium';
const option=(n,d)=>Number(process.argv.find(a=>a.startsWith('--'+n+'='))?.split('=')[1]??d);
const workers=option('workers',4),part=option('part',-1),work=path.join(root,'_to_delete/n4-repair'),reportPath=path.join(root,'assets/n4-repair','browser-'+engine+'.json');
const sha=()=>crypto.createHash('sha256').update(fs.readFileSync(path.join(root,'decks/JLPT N4.apkg'))).digest('hex');
(async()=>{
 if(part<0){
  const {spawn}=require('node:child_process');
  await Promise.all(Array.from({length:workers},(_,i)=>new Promise((resolve,reject)=>{
   const child=spawn(process.execPath,[__filename,...(useWebkit?['--webkit']:[]),'--workers='+workers,'--part='+i],{stdio:'inherit'});
   child.on('error',reject);child.on('exit',code=>code===0?resolve():reject(Error('N4 worker '+i+' failed: '+code)));
  })));
  const reports=Array.from({length:workers},(_,i)=>JSON.parse(fs.readFileSync(path.join(work,engine+'-'+i+'.json'))));
  const views=reports.flatMap(r=>r.results);for(const r of reports)assert.equal(r.package_sha256,sha());
  assert.equal(views.length,1150*2*3);
  const played=new Set(reports.flatMap(r=>r.played_audio_sources));assert.equal(played.size,2257);for(const view of views){assert.equal(view.audio_sources.length,2);assert.ok(view.audio_sources.every(x=>played.has(x)));}
  for(const mode of ['light','dark','reduced'])assert.equal(new Set(views.filter(r=>r.mode===mode).map(r=>r.nid+':'+r.ordinal)).size,2300);
  fs.writeFileSync(reportPath,JSON.stringify({package_sha256:sha(),engine,viewport_width:375,notes:1150,templates:2,modes:['light','dark','reduced'],views:views.length,first_new_card:reports[0].first_new_card,unique_example_clips_played:played.size,every_view_audio_sources_verified:true,all_passed:true,inherited_text_only:reports.flatMap(r=>r.textOnly),results:views},null,2)+'\n');
  if(!useWebkit){
   const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
   try{const page=await browser.newPage({viewport:{width:1125,height:1900},deviceScaleFactor:1});await page.goto('file://'+path.join(work,'preview/gallery.html'));const count=await page.evaluate(()=>images.length),out=path.join(work,'gallery');fs.mkdirSync(out,{recursive:true});
    for(const dark of [false,true])for(let start=0;start<count;start+=36){await page.evaluate(({start,dark})=>showGallery(start,dark),{start,dark});await page.locator('#grid').screenshot({path:path.join(out,(dark?'dark':'light')+'-'+String(start/36).padStart(2,'0')+'.png')});}
    fs.writeFileSync(path.join(root,'assets/n4-repair/gallery-review.json'),JSON.stringify({package_sha256:sha(),distinct_illustrations:count,backgrounds:['light','dark'],phone_image_width:351,gallery_directory:'_to_delete/n4-repair/gallery',image_elements_from_package:true},null,2)+'\n');
   }finally{await browser.close();}
  }
  console.log('PASS',engine,views.length,'N4 views');return;
 }
 const browser=await(useWebkit?webkit.launch({headless:true}):chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'}));
 const results=[],textOnly=[],errors=[],playedAudio=new Set(),out=path.join(work,engine+'-screens');fs.mkdirSync(out,{recursive:true});
 try{
  const page=await browser.newPage({viewport:{width:375,height:1800},deviceScaleFactor:1});page.setDefaultTimeout(15000);page.on('pageerror',e=>errors.push(String(e)));
  await page.goto('file://'+path.join(work,'preview/index.html'));const notes=await page.evaluate(()=>deck.notes.map(n=>({nid:n.nid,word:n.fields[0],illustrated:n.fields[7].includes('vocab-visual'),audioSources:[...n.fields[9].matchAll(/src="([^"]+)"/g)].map(m=>m[1])})));
  assert.equal(notes.length,1150);const first=notes[0];assert.ok(first.illustrated);
  for(const mode of ['reduced','light','dark']){
   await page.emulateMedia({colorScheme:mode==='dark'?'dark':'light',reducedMotion:mode==='reduced'?'reduce':'no-preference'});
   for(let i=part;i<notes.length;i+=workers){for(let ordinal=0;ordinal<2;ordinal++){
    const n=notes[i];await page.evaluate(({i,ordinal})=>selectCard(i,ordinal),{i,ordinal});const frame=page.frames().find(f=>f.parentFrame());
    await frame.locator('body').evaluate((e,dark)=>e.classList.toggle('nightMode',dark),mode==='dark');
    assert.equal(await frame.locator('.card[data-notap]').count(),0);
    assert.equal(await frame.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,n.word+' question overflow');
    const isImage=await frame.locator('.image-production-question').count();if(isImage)await frame.locator('.image-production-question img').evaluate(i=>i.decode());
    await frame.evaluate(()=>{
     window.__n4Motion=[];
     if(window.__n4MotionInstalled)return;window.__n4MotionInstalled=true;
     const original=Element.prototype.animate;
     Element.prototype.animate=function(frames,options){const a=original.call(this,frames,options);window.__n4Motion.push({name:null,duration:typeof options==='number'?options:options.duration,time:performance.now()});return a;};
     document.addEventListener('animationstart',e=>{if(!e.target.closest('.card'))return;const style=getComputedStyle(e.target),names=style.animationName.split(',').map(x=>x.trim()),durations=style.animationDuration.split(',').map(x=>parseFloat(x)*1000);window.__n4Motion.push({name:e.animationName,duration:durations[names.indexOf(e.animationName)%durations.length],time:performance.now()});},true);
    });
    await page.evaluate(()=>flipCard());
    await frame.locator('body').evaluate((e,dark)=>e.classList.toggle('nightMode',dark),mode==='dark');
    if(n.illustrated&&mode!=='reduced'){
     const handle=await frame.waitForFunction(()=>{
      const image=document.querySelector('.card')?.classList.contains('image-production-answer'),a=window.__n4Motion||[];
      const ready=image?a.filter(x=>!x.name&&x.duration===440).length===2:a.some(x=>x.name==='visual-entrance');
      return ready?{image,animations:a}:false;
     }).catch(e=>{throw Error(n.word+' '+mode+' '+ordinal+': '+e.message)});
     const motion=await handle.jsonValue();await handle.dispose();
     if(motion.image){const paired=motion.animations.filter(a=>!a.name&&a.duration===440);assert.equal(paired.length,2);assert.ok(Math.abs(paired[0].time-paired[1].time)<20,'Shared image/content start');}
     else for(const name of ['visual-entrance','visual-content-slide'])assert.equal(motion.animations.find(a=>a.name===name)?.duration,560,n.word+' shared timeline');
     await frame.evaluate(()=>document.getAnimations().forEach(a=>a.finish()));
    }
    await frame.waitForFunction(()=>document.querySelectorAll('.ex-item').length===2);
    await frame.locator('img').evaluateAll(xs=>Promise.all(xs.map(i=>i.decode())));
    const state=await frame.evaluate(async(played)=>{
     await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
     const card=document.querySelector('.card'),audio=[...document.querySelectorAll('.ex-item audio')];
     for(const a of audio){if(played.includes(a.getAttribute('src')))continue;await Promise.race([a.play(),new Promise((_,reject)=>setTimeout(()=>reject(Error('Example playback did not start')),10000))]);a.pause();}
     return {sources:audio.map(a=>a.getAttribute('src')),guard:!!card?.hasAttribute('data-notap'),audio:audio.length,overflow:document.documentElement.scrollWidth>innerWidth,broken:[...document.images].some(i=>!i.complete||!i.naturalWidth),visual:document.querySelectorAll('.vocab-visual').length,visible:[...document.querySelectorAll('.vocab-visual')].every(e=>e.getBoundingClientRect().height>0&&getComputedStyle(e).opacity!=='0')};
    },[...playedAudio]);
    assert.deepEqual(state.sources,n.audioSources,'Every rendered view retains its two verified audio sources');state.sources.forEach(x=>playedAudio.add(x));
    assert.equal(state.guard,true);assert.equal(state.audio,2);assert.equal(state.overflow,false,n.word+' answer overflow');assert.equal(state.broken,false);assert.equal(state.visual,n.illustrated?1:0);assert.equal(state.visible,true);
    if(!n.illustrated&&ordinal===0&&mode==='light')textOnly.push({nid:n.nid,word:n.word,reason:'Existing text-only entry; artwork unchanged in this repair.'});
    if(n.word==='上がる'||(ordinal===0&&mode!=='reduced'&&['分かる','子供','十'].includes(n.word)))await frame.locator('.card').screenshot({path:path.join(out,mode+'-'+n.nid+'-'+ordinal+'.png')});
    if(results.length%100===0)console.log(engine,part,mode,i,n.word);
    results.push({nid:n.nid,word:n.word,ordinal,mode,illustrated:n.illustrated,audio_sources:state.sources,passed:true});
   }}
   console.log(engine,part,mode,results.length,'views');
  }
  assert.deepEqual(errors,[]);fs.writeFileSync(path.join(work,engine+'-'+part+'.json'),JSON.stringify({package_sha256:sha(),first_new_card:first.word,played_audio_sources:[...playedAudio],textOnly,results}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
