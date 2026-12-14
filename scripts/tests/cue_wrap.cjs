// Run build_packaged.py first. Measure the actual glyphs, excluding furigana.
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium, webkit } = require('playwright');

function measure(heading) {
  const walker = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT);
  const lines = [];
  let previousBottom = -Infinity;
  let minX = Infinity;
  let maxX = -Infinity;
  for (let node; (node = walker.nextNode()); ) {
    if (node.parentElement.closest('.fr, [hidden]')) continue;
    for (let offset = 0; offset < node.length; ) {
      const character = String.fromCodePoint(node.textContent.codePointAt(offset));
      const range = document.createRange();
      range.setStart(node, offset);
      offset += character.length;
      range.setEnd(node, offset);
      if (!character.trim()) continue;
      const rect = range.getBoundingClientRect();
      if (rect.top >= previousBottom - 0.5) lines.push('');
      lines[lines.length - 1] += character;
      previousBottom = rect.bottom;
      minX = Math.min(minX, rect.left);
      maxX = Math.max(maxX, rect.right);
    }
  }
  return { lines, width: maxX - minX, fits: minX >= -1 && maxX <= innerWidth + 1 };
}

async function run(engine, options) {
  const browser = await engine.launch(options);
  try {
    const page = await browser.newPage();
    const url = pathToFileURL(path.resolve(__dirname, '../../experiments/image-production/packaged.html'));
    await page.goto(url.href);
    const cases = await page.evaluate(() => samples.map((s, index) => ({ label:s.label, index, check:s.wrapCheck })).filter(s => s.check));
    const decks = new Set();
    let count = 0;
    let wrapped = 0;
    let staticCount = 0;
    for (const width of [320, 375, 430]) {
      await page.locator('iframe').evaluate((el, width) => { el.style.width = width + 'px'; }, width);
      for (const { label, index } of cases) {
        await page.locator('#sample').selectOption(String(index));
        const frame = page.frames().find(f => f.parentFrame());
        const prod = label.endsWith('Production');
        if (await frame.locator('.image-production-question').count()) continue;
        const front = await frame.locator(prod ? '.front-english' : '.front-word').evaluate(measure);
        assert.ok(front.fits, label + ' question extends past viewport');
        await page.locator('#flip').click();
        const face = frame.locator('.tested-cue');
        // Cards without an illustration retain their original heading size.
        // Check their longest curling cues too, without requiring the wrapper
        // that is intentionally created only by the illustrated-card runtime.
        if (!await face.count()) {
          assert.equal(await frame.locator('.vocab-visual').count(), 0, label + ' illustrated cue wrapper missing');
          const answer = await frame.locator(prod ? '.front-english' : '.front-word-ruby').evaluate(measure);
          assert.ok(answer.fits, label + ' static answer extends past viewport');
          assert.deepEqual(answer.lines, front.lines, label + ' static cue rewrapped');
          assert.ok(Math.abs(answer.width-front.width)<1,label+' static cue changed size');
          staticCount++;
          decks.add(label.split(' · ')[0]);
          continue;
        }
        await face.waitFor();
        const widths = [];
        for (const ms of [0, 140, 280, 420, 560]) {
          await face.evaluate((el, time) => {
            for (const a of el.closest('div.card').getAnimations({subtree:true})) {
              a.pause();
              a.currentTime = time;
            }
          }, ms);
          const heightError = await face.evaluate(el => Math.abs(
            el.getBoundingClientRect().height - el.parentElement.getBoundingClientRect().height));
          assert.ok(heightError < 1, label + ' needs room below the shrinking cue');
          const state = await face.evaluate(measure);
          assert.deepEqual(state.lines, front.lines, label + ' rewrapped at ' + ms + ' ms / ' + width + ' px');
          assert.ok(state.fits, label + ' answer extends past viewport');
          widths.push(state.width);
        }
        assert.ok(Math.abs(widths[0] - front.width) < 1, label + ' changed starting size');
        assert.ok(widths.every((v,i) => i === 0 || v < widths[i-1]), label + ' must shrink continuously');
        const ratio = prod ? 22/34 : 32/46;
        assert.ok(Math.abs(widths[4]/widths[0] - ratio) < 0.015, label + ' final scale');
        if (front.lines.length > 1) wrapped++;
        count++;
        decks.add(label.split(' · ')[0]);
      }
    }
    assert.ok(decks.size >= 6, 'Cover every existing deck and any new packaged deck');
    assert.ok(wrapped > 0);
    console.log(engine.name(), count, 'animated flips;', staticCount, 'static flips;', wrapped, 'multiline; five animation positions per animated flip');
  } finally { await browser.close(); }
}
(async () => {
  if (process.argv.includes('--webkit')) await run(webkit, {});
  else await run(chromium, { executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
})().catch(error => { console.error(error); process.exitCode = 1; });
