// Verify real exported Emergency Practice cards at phone width.
// Run build_packaged.py first; requires Playwright and local Chrome.
const {chromium}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const repaired=new Set(process.argv[2]?[]:['反対','美しい','その前の日までに','どうぞお先に','すっかり治りました','片付けなくてもいい','止める','割る']);
const batchPath=process.argv[2]||path.join(root,'assets/emergency-practice/additions-2026-12-01.json');
const batch=JSON.parse(fs.readFileSync(batchPath,'utf8')),additions=batch.rows;
const reviewDirectory=path.join(root,batch.work_directory||'_to_delete/emergency-extension','phone');
const reportPath=path.join(root,'assets/emergency-practice',path.basename(batchPath).replace('additions-','browser-check-'));
for(const row of additions)repaired.add(row.fields[0]);
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 const results=[];
 try{
  const page=await browser.newPage({viewport:{width:450,height:1100},deviceScaleFactor:2});
  const errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.goto('file://'+path.join(root,'experiments/image-production/packaged.html'));
  await page.locator('#phone').check();
  const options=await page.locator('#sample option').allTextContents();
  const samples=options.map((label,index)=>({label,index})).filter(s=>s.label.startsWith('N4 Emergency Practice · '));
  assert.equal(samples.length,(batch.expected_notes||66)*2,'All notes, both templates, must be previewed');
  for(const mode of ['light','dark','reduced']){
   await page.emulateMedia({colorScheme:mode==='dark'?'dark':'light',reducedMotion:mode==='reduced'?'reduce':'no-preference'});
   for(const sample of samples){
    const word=sample.label.split(' · ')[1];
    if(mode!=='light'&&!repaired.has(word))continue;
    await page.locator('#sample').selectOption(String(sample.index));
    const frame=page.frames().find(f=>f.parentFrame());
    await frame.locator('body').evaluate((el,dark)=>el.classList.toggle('nightMode',dark),mode==='dark');
    assert.equal(await frame.locator('.card[data-notap]').count(),0,'Question remains tappable');
    if(!await frame.locator('.image-production-question').count())assert.equal(await frame.locator('.vocab-visual').count(),0,'Answer artwork stays off English/Japanese question');
    await page.locator('#flip').click();
    await frame.locator('.card.visual-ready').waitFor();
    await frame.locator('.vocab-visual img').evaluate(img=>img.decode());
    await page.waitForTimeout(100);
    const motion=await frame.locator('div.card[data-notap]').evaluate(el=>({
     imageQuestion:el.classList.contains('image-production-answer'),
     animations:el.getAnimations({subtree:true}).map(a=>({name:a.animationName,duration:a.effect.getTiming().duration})),
     examples:el.querySelectorAll('.ex-item').length,
     audio:el.querySelectorAll('.ex-item audio').length,
     images:[...el.querySelectorAll('img')].every(i=>i.complete&&i.naturalWidth>0),
     emptyBreakdown:[...el.querySelectorAll('.kanji-breakdown')].some(x=>!x.querySelector('.k-brk')&&!x.textContent.trim())
    }));
    assert.equal(motion.examples,2,sample.label);assert.equal(motion.audio,2,sample.label);
    assert.ok(motion.images,sample.label);assert.equal(motion.emptyBreakdown,false,sample.label);
    for(const name of motion.imageQuestion?[]:['visual-entrance','visual-content-slide']){
     const animation=motion.animations.find(a=>a.name===name);
     if(mode==='reduced')assert.equal(animation,undefined,'Respect reduced motion');
     else assert.equal(animation?.duration,560,'Artwork and complete answer use the shared reveal timing');
    }
    if(motion.imageQuestion&&mode!=='reduced')assert.equal(motion.animations.filter(a=>!a.name&&a.duration===440).length,2,'Image and complete answer share the shrink timeline');
    await page.waitForTimeout(540);
    const layout=await frame.locator('div.card[data-notap]').evaluate(el=>({
     width:el.getBoundingClientRect().width,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth,
     unfinishedStrokes:el.querySelectorAll('.k-box:not(.has-svg)').length,
     visible:getComputedStyle(el).opacity==='1',
     contentTransform:getComputedStyle(el.querySelector('.visual-content, .image-production-content')).transform
    }));
    assert.equal(layout.overflow,false,sample.label+' horizontal overflow');
    assert.equal(layout.unfinishedStrokes,0,sample.label+' stroke assets');assert.ok(layout.visible,sample.label);
    const addedIndex=additions.findIndex(row=>row.fields[0]===word);
    if(addedIndex>=0&&sample.label.endsWith('Production')&&mode!=='reduced'){
     const directory=reviewDirectory;fs.mkdirSync(directory,{recursive:true});
     await frame.locator('.vocab-visual').screenshot({path:path.join(directory,`${mode}-${String(addedIndex).padStart(2,'0')}.png`)});
     if(process.argv[2]||['港','濡れる','入口','用意','寝坊'].includes(word))await page.locator('iframe').screenshot({path:path.join(directory,`${mode}-${String(addedIndex).padStart(2,'0')}-card.png`)});
    }
    results.push({label:sample.label,mode,passed:true});
    if(results.length%10===0)console.log('Verified',results.length,'card views');
   }
  }
  assert.deepEqual(errors,[],'No script errors');
  fs.writeFileSync(reportPath,JSON.stringify({engine:'Chromium',viewportWidth:375,views:results.length,results},null,2)+'\n');
  console.log('PASS:',results.length,'real packaged card views; images, two examples, audio elements, stroke data, shared transitions, reduced motion and tap guards.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
