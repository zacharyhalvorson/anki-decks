(function () {
  var keys = document.querySelectorAll('.visual-key');
  var root = keys.length && keys[keys.length - 1].closest('div.card');
  if (!root) return;
  var KANJI_RE = /[㐀-鿿豈-﫿々]/;
  /* ---- align a kana reading to the kanji runs of a word: お願いします + おねがいします -> お<ruby>願<rt>ねが</rt></ruby>います ---- */
  function toHira(s){ return s.replace(/[ァ-ヶ]/g, function(c){ return String.fromCharCode(c.charCodeAt(0) - 0x60); }); }
  function isKanji(c){ return KANJI_RE.test(c); }
  function isKana(c){ return /[ぁ-ゟ゠-ヿ]/.test(c); }
  function esc(s){ return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  function alignFurigana(word, reading){
    reading = (reading || '').replace(/\s+/g, '');
    if (word.indexOf('(') < 0) reading = reading.replace(/[（(][^)）]*[)）]/g, '');
    if (word.indexOf('/') < 0 && reading.indexOf('/') >= 0) reading = reading.split('/')[0];
    var hira = toHira(reading);
    // split the word into runs: kanji / kana / other
    var runs = [], i, c, t, cur = null;
    for (i = 0; i < word.length; i++) {
      c = word.charAt(i); t = isKanji(c) ? 'k' : (isKana(c) ? 'a' : 'o');
      if (c === '々' && cur && cur.t === 'k') t = 'k';
      if (cur && cur.t === t) cur.s += c; else { cur = {t:t, s:c}; runs.push(cur); }
    }
    var kanjiRuns = 0; for (i = 0; i < runs.length; i++) if (runs[i].t === 'k') kanjiRuns++;
    if (!kanjiRuns) return null;
    var pat = '^';
    for (i = 0; i < runs.length; i++) {
      if (runs[i].t === 'k') pat += '(.+?)';
      else if (runs[i].t === 'a') pat += esc(toHira(runs[i].s));
      else pat += '(?:' + esc(runs[i].s) + ')?';
    }
    pat += '$';
    var m = hira.match(new RegExp(pat));
    if (!m) return null;
    var out = [], gi = 1, pos = 0;
    for (i = 0; i < runs.length; i++) {
      if (runs[i].t === 'k') {
        // take the kana slice from the original reading (keeps katakana if it was katakana)
        var idx = hira.indexOf(m[gi], pos); if (idx < 0) return null;
        out.push({kanji: runs[i].s, kana: reading.substr(idx, m[gi].length)});
        pos = idx + m[gi].length; gi++;
      } else { out.push({text: runs[i].s}); if (runs[i].t === 'a') pos += runs[i].s.length; }
    }
    return out;
  }
  function fk(kanji, kana){
    var s = document.createElement('span'); s.className = 'fk'; s.appendChild(document.createTextNode(kanji));
    if (root.querySelector('.word-block')) {
      var r = document.createElement('span'); r.className = 'fr'; r.textContent = kana; s.appendChild(r);
    }
    return s;
  }
  function renderFurigana(container, word, reading){
    var parts = alignFurigana(word, reading);
    if (!parts) return false;
    while (container.firstChild) container.removeChild(container.firstChild);
    for (var i = 0; i < parts.length; i++) {
      if (parts[i].kanji) container.appendChild(fk(parts[i].kanji, parts[i].kana));
      else container.appendChild(document.createTextNode(parts[i].text));
    }
    return true;
  }
  function renderWhole(container, word, reading){
    while (container.firstChild) container.removeChild(container.firstChild);
    if (reading) container.appendChild(fk(word, reading)); else container.appendChild(document.createTextNode(word));
  }

  /* ---- 1. furigana over the word: only over the kanji, hung above the glyphs so the word sits exactly where it does on the front ---- */
  var fw = root.querySelector('.word-spelling');
  if (fw) {
    var baseEl = fw.querySelector('.fw-base'), readEl = fw.querySelector('.fw-read');
    var base = baseEl.textContent.trim(), reading = readEl.textContent.trim();
    if (!KANJI_RE.test(base) || reading === base || !reading) renderWhole(fw, base, '');
    else if (!renderFurigana(fw, base, reading)) renderWhole(fw, base, reading);
  }
})();
