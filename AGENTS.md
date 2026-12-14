# Anki project instructions

Read this file before editing decks, templates, media, or build scripts. It is
this repository's single source of project instructions and invariants.

For new or replacement illustrations, follow **Matching illustrations for future
cards** below. It contains the reusable style prompt, existing reference images,
the stricter image-first question criteria, and the save/review/build workflow.
Historical prompts live in `assets/card-visuals/generation-prompts.json`.

Personal Japanese-study Anki decks, edited programmatically and re-imported into
Anki (AnkiMobile iOS is the primary platform) via import-merge. Zach studies at
~N4 / Genki L23 level. See README.md for the user-facing feature overview.

## What's here

- `decks/GENKI I Vocab.apkg` — 660 notes, lessons 1–12 (tags `genki-01` through `genki-12` + part of speech)
- `decks/GENKI II Vocab.apkg` — 589 notes, GENKI II lessons 13–23
- `decks/JLPT N4.apkg` — 1150 notes
- `decks/JLPT N5.apkg` — 751 notes (built Sep 2026; see "JLPT N5 deck" below)
- `decks/Quartet I Vocab.apkg` — 175 notes (L1–L2 so far; tags `lesson-1`, `lesson-2`)
- `templates/`, `assets/`, `scripts/` — template sources, stroke-data asset and the
  apply script (see the stroke-order pass below)
- No backup snapshots — every deck version is in git history (`git show
  <rev>:"decks/JLPT N4.apkg" > old.apkg` to recover one).
- `.apkg` files are binary (zip); `git diff` is meaningless on them.

## .apkg format (legacy packaging — keep it)

Each `.apkg` is a zip containing:

- `collection.anki21` — the real SQLite DB (589 / 1150 notes). Edit this one.
- `collection.anki2` — 1-note "please update Anki" stub. Copy through unchanged.
- `meta` — copy through unchanged.
- `media` — JSON map of zip member name → filename (`{"0": "n4_wd_….mp3", …}`).
  Media files themselves are stored under numeric member names (`0`, `1`, …).

Rebuild by rezipping the same structure (mp3s can be STORED, rest DEFLATED).

## Note model (same in both decks)

`Vocab+Furigana+Audio`, fields in order (0-indexed, `\x1f`-separated in `notes.flds`):

0 Word · 1 Reading · 2 Meaning · 3 PartOfSpeech · 4 ExampleJA ·
5 FuriganaExample · 6 ExampleEN · 7 KanjiBreakdown · 8 WordAudio · 9 ExampleAudio

- WordAudio format: `[sound:<deck>_wd_<16hex>.mp3]` (deck prefix `genki2` / `n4`)
- ExampleAudio format: `<audio src="…mp3" preload="none"></audio>`
- Two templates per note: Recognition (JA→EN) and Production (EN→JA). Audio is
  played by tap targets in the templates — don't change the field HTML shapes.
- KanjiBreakdown HTML comes from KANJIDIC2/JMdict via jamdict, with Nihongo app
  deep links (`nihongo-app.com/dictionary/...`). Follow existing markup classes
  when adding entries. Since Aug 2026 restyle: each `k-brk` has a `k-head`
  (kanji link + `k-stats` stat columns: `k-stat` > `k-stat-v`/`k-stat-l` for
  strokes and JLPT — no `k-meta` span, no grade), a `k-mean` line with NO
  "Meanings:" prefix, and `k-radical`/`k-components` labels wrapped in
  `<span class="k-label">`. Kanji entries are separated by CSS rules
  (`.k-brk + .k-brk` border-top), not boxes; tap affordance is dotted
  underlines. Match this shape for any new entry.
- Template wrapper (Sep 2026): the breakdown is rendered inside
  `<div class="kanji-breakdown"><div class="kb-content">…</div></div>` — a plain
  always-open div, no `<details>`/`<summary>`, `.example`-style card with a
  Nihongo-green left border.
- **Stroke-order pass (Sep 13 2026)** — presentation now comes from the
  template, not the field. Sources are tracked in `templates/` and applied with
  `python3 scripts/apply_templates.py` (patches all five decks,
  verifies guids/media, replaces in place). Do NOT hand-edit the CSS/templates
  inside an `.apkg`; edit `templates/` and re-run the script.
  - `templates/runtime.js` (inlined into both back templates) re-lays out each
    `.k-brk` at render time into `.k-head2` (`.k-box` grid box + `.k-readings`
    with `.k-reading2` On/Kun rows and a floated `.k-stats2` column: green `語`
    kanji deep link, `N画` stroke count, JLPT level only if present) and
    `.k-mean2`; radical/components are dropped from view. It adds `kb-v2` on
    `.kanji-breakdown` when done, so the `.kb-v2` CSS only applies after the
    script has run and the old `.k-brk` CSS remains as a no-JS fallback. The
    field markup shape is therefore UNCHANGED — keep generating entries exactly
    as before (`k-head` > `k-link` > `k-char`, `k-stats` with `k-stat-v`/
    `k-stat-l` labelled "Strokes"/"JLPT", `k-mean`, `k-reading` On/Kun with
    `k-label` + `k-r` spans, `k-radical`, `k-components`).
  - Stroke data: `assets/_kanji_strokes.js` sets `window.KANJI_STROKES`
    (kanji → KanjiVG path list, viewBox 0 0 109 109) for every kanji in the
    five decks (901). `apply_templates.py` embeds it in each `.apkg` as a
    `_`-prefixed media file under a CONTENT-HASHED name
    (`_kanji_strokes_<md5[:8]>.js`) and rewrites the templates' `<script src>`
    to match (the template sources keep the plain name). Reason (found Sep 27
    2026): Anki's import does not replace a media file that already exists
    under the same name, so after kanji were appended (Quartet L2 on Sep 18,
    N5 on Sep 19) Zach's phone still had the Sep 13 file and those kanji
    (件和啓宛居拝旬流異突解過頃 …) showed the plain fallback glyph and did not
    animate. Every edit to the asset now gets a new filename automatically;
    old versions are dropped from the media map. Adding notes with a kanji not in the map just shows the plain
    glyph in the box (`.k-fallback`); to extend, fetch
    `raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/<5-hex codepoint>.svg`,
    take the `<path d>` values in stroke order, add them to the map, re-run the
    apply script. Animation: ghost `#bdbdbd`, ink `#1f1f1f`, cursor `#49c248`
    (sampled from Nihongo), 90 ms + 4.6 ms/unit per stroke, 70 ms gap.
  - Back templates: Recognition = `word-block` (`.front-word-ruby` word with
    furigana + `.meaning`; the whole block taps to click the hidden WordAudio
    button; no furigana when the word has no kanji or reading == word) → `.wordinfo` (POS text + grey `語` word deep link;
    gradient rises behind the meaning) → `.example` (whole card taps to play
    the sentence `<audio>`) → breakdown. Production = `front-english` on top,
    then the same blocks (card gets class `prod`). Fronts: see "Tap guard" below. Every audio
    / play tap calls `stopPropagation` on click + touchend so it never reaches
    Anki's tap gestures. The old `.reading` line and `.pos-tag` pill are gone
    from the templates (CSS kept).
  - Furigana over the word: no `<ruby>`. The template emits
    `<span class="fw-base">{{Word}}</span><span class="fw-read">{{Reading}}</span>`
    and `runtime.js` rewrites it into `.fk` spans (kanji run + absolutely
    positioned `.fr` kana centred above it). The word is split into kanji/kana
    runs, kana runs are matched literally against the (hiragana-normalised)
    Reading, and each kanji run gets the kana in between — お願いします →
    お願[ねが]いします. Readings with okurigana parens / `a/b` alternates / `〜`
    are normalised first; if no match, the whole reading sits over the whole
    word. `.front-word-ruby` keeps the front word's exact box (margin
    24px/-10px, line-height 1.6) so the word does not move on flip; the
    furigana hangs in the top margin out of flow.
  - `@media (max-width: 480px)`: `body` side margins 0 and `.card` padding
    `14px 12px 24px`, so on iPhone the side margin equals the 12px gap between
    sections; wider screens keep max-width 600 + 20px padding.

## Two example sentences per note (Sep 20 2026)

Every note in all five decks carries TWO example sentences. The note type was NOT changed (a schema change breaks
import-merge); the second sentence lives in the same fields, after a separator:

- `ExampleJA`, `FuriganaExample`, `ExampleEN` = `first<hr class="ex-sep">second` (FuriganaExample may stay empty only
  when neither sentence has furigana; if only one has, the other half is the plain sentence).
- `ExampleAudio` = two `<audio src="…" preload="none"></audio>` tags back to back, in sentence order.
- `templates/runtime.js` (section 2b) splits the rendered fields on the `<hr>` into `.ex-item` rows inside `.example`
  (adds `ex-v2`); each WHOLE row (padding included) is the tap target for its own clip, a rule like the kanji entries
  separates them, and the card swallows every tap inside it. Anki's `{{furigana:}}` filter passes the `<hr>` through.
- Max two sentences. New notes should be built with two from the start; anything that regenerates example audio must
  split ExampleJA on the separator first.
- Content rule for the second sentence: show the word in its most typical collocation / with commonly paired words (or a
  second common sense the first sentence lacks), clearly different from the first, one sentence, grammar no higher than
  the note's source level (GENKI lesson tag, N5/N4 tag, Quartet lesson). Kanji numerals, no Latin letters in the TTS text.
- Furigana convention per deck: every kanji annotated in GENKI I/II and N5; in `JLPT N4` only words that are not in
  the N5 deck's word list get furigana; Quartet has none (FuriganaExample blank, since Sep 27 2026).
- In `JLPT N4`, the 564 notes whose word+reading also exist in `JLPT N5` reuse the N5 deck's second sentence.
- Audio: gTTS for GENKI I / N4 / N5 / Quartet (`<prefix>_ex_<md5("gtts-ja:"+text)[:16]>.mp3`), Nanami −10% for GENKI II.
  Every clip was transcribed with whisper (kana output) and compared with the furigana; clips where the engine picked
  another valid reading were re-synthesised with that word in kana (the hash is of the text actually synthesised).
  Words the engines get wrong from kanji: Nanami — 町(ちょう), 開く(ひらく), 来ない(くない), 辛い(つらい), この間(このかん),
  間に合う, 何に(なんに), 私=わたくし; gTTS — 角(つの/かく), 怒る(いかる), 後(のち), 間(ま), 方(かた), 降りる(ふりる), 通う(とおう),
  二十歳, 一月=ひとつき, 花瓶, 九つ, 開く, 五分. Write these in kana in the TTS text from the start.

## Tappable on/kun readings (Sep 20 2026)

- Every `.k-r` reading in the kanji breakdown is tappable and plays `_kr_<hex>.mp3`, where `<hex>` is the 4-digit hex
  code of each character of the reading after: dropping `-`, `.`, parentheses (okurigana stays: `ねが(う)` → ねがう) and
  converting katakana to hiragana. So on and kun share clips (キ and き are the same file). `krFile()` in
  `templates/runtime.js` and `kr_name()` in `scripts/apply_templates.py` implement the same rule — keep them in sync.
- Clips live in `assets/kr/` (1,639 files, gTTS from the hiragana; readings ending in は/へ are synthesised from katakana
  so they are not read as particles). `apply_templates.py` embeds into each deck only the clips its breakdowns need, as
  `_`-prefixed template media (not referenced by any field, so they survive Check Media), and warns about missing ones.
  New kanji → generate the missing clips into `assets/kr/` with the same naming, then re-run the script.
- CSS: dotted grey underline (`.k-r-tap`), green flash while playing; the whole `.k-head2` row swallows taps so a near
  miss never flips the card. `apply_templates.py` now accepts deck names as arguments to patch a subset.

## Tap handling on iOS (Sep 27 2026)

- Zach saw some stroke-order boxes not reacting to a tap. The stroke data and the animation were verified for all 883
  kanji in WebKit and Chromium (headless Playwright), so the misses were the taps themselves: iOS drops the `click` after a
  touch that stops a momentum scroll (the breakdown is at the bottom of long cards) or that it takes for a double-tap,
  and the runtime used to give the 740 KB `_kanji_strokes.js` only 3 s to load before giving up on the boxes.
- `tap(node, fn)` in `templates/runtime.js` now drives the kanji boxes, the on/kun readings and the example rows: on
  touch devices it fires on `touchend` of an unmoved single touch and calls `preventDefault()` so the synthetic click is
  not fired again; mouse/desktop still use `click`. All tap targets have `touch-action: manipulation`. The asset poll
  waits ~27 s and also hooks the script's `load` event; a box tapped before its SVG was built builds it on the spot.
- Test page: one `.k-brk` entry per kanji in the stroke map plus the real templates, run under Playwright `webkit`
  (`node <global playwright>/cli.js install webkit` works in the cloud container).

## Tap guard, answer side only (Oct 10–11 2026)

- Zach kept tapping the right side of the screen by accident, which on AnkiMobile answers the card. Rule: on the ANSWER
  side a tap on the card area never answers the card; only the buttons under the card move on. The QUESTION side is
  deliberately unguarded: tapping it must still flip to the answer. (The first version on Oct 10 guarded both sides;
  Zach reported the next day that tap-to-flip was gone, which indicates the guard does take effect in AnkiMobile, and
  asked for the fronts back.) Do not add the guard to a front template; `apply_templates.py` asserts it is in both backs and in no front.
- `templates/tap_guard.js` is inlined into both back templates. The fronts are tracked too
  (`templates/recognition_front.html`, `production_front.html`, plain markup) and `apply_templates.py` writes `qfmt`
  as well as `afmt`. Do not drop the guard, the `.tap-shield` div or the wrapper's `tappable` / `data-notap` /
  `onclick` attributes when editing a back template.
- How (AnkiMobile's tap detection is closed source, so three layers): (1) class `tappable` on everything inside the
  card wrapper, on the full-screen `.tap-shield` (transparent `position: fixed` layer behind the card, so the empty
  space around a short card is covered) and on the wrapper's ancestors up to `<html>`; AnkiMobile's manual says taps
  on `tappable` / `onclick` / A / BUTTON elements are handed to the page; (2) `onclick="void 0"` on wrapper and
  shield; (3) trusted `click` and unmoved-`touchend` events are stopped at wrapper, shield and `<html>`. Moved touches
  (scroll, swipe) and scripted clicks (the word block clicking the hidden audio button) pass. Nodes added later (stroke
  SVGs) are tagged by a MutationObserver. The page-level listeners check for `.card[data-notap]` on every event and
  remove the classes they put on ancestors (`data-notap-page`) as soon as an unguarded side (the next question, or
  another note type) is on screen, so nothing carries over from an answer to the next question.
- `.card[data-notap]` is `position: relative; z-index: 1` so it sits above the shield.
- Tested in headless Chromium with touch emulation against stand-in tap detectors (document/window/body listeners,
  capture and bubble, class checks on target / ancestors / elementFromPoint): on the backs 0 taps reach the app, on the
  fronts every tap does (also right after a guarded back on the same page), with audio / stroke / reading / link
  taps, scrolling and swipes still working.
- App-level alternative if ever needed: Preferences (gear) > Review > Taps lets each zone be set per side (applies
  to every deck).

## Invariants for import-merge (do not break)

- NEVER change note `guid`s or the model/deck IDs — Anki merges by guid and
  preserves the review scheduling on Zach's devices.
- For every note you modify: set `mod` = current epoch seconds and `usn = -1`,
  or the merge will not pick up the change. Also bump `col.mod` (milliseconds).
- Media filenames must be ASCII-safe hashes (iOS media resolution breaks on
  non-ASCII names). When replacing a media file, give it a NEW name and update
  the field reference — same-name replacement is unreliable on import. This
  applies to template assets too — `_kanji_strokes.js` is versioned by hash for
  this reason; reading clips (`_kr_*.mp3`) are never edited in place.
- When rebuilding, drop media files no longer referenced by any field (keep
  `_`-prefixed files, which are template assets). Old audio left in the zip
  bloats every import.

## Current example audio for N4 Emergency Practice

Keep exactly one deliverable: `decks/N4 Emergency Practice.apkg`. Update it in
place; never deliver numbered, dated, or alternate-name Emergency packages.
Before delivery, run `check_emergency_exports(ROOT)` from
`scripts/emergency_export_guard.py`. If duplicates appear, compare contents and
retain the latest verified corrections under the canonical filename, moving
obsolete exports to `_to_delete/`. Preserve deck ID `1869048000100`, model ID
`1869048000101`, and all released note GUIDs and card IDs. A duplicate in a live
Anki collection requires inspecting its cards and review histories separately;
cleaning export files alone does not merge live decks.

All 158 example sentences use ElevenLabs Japanese speech. Preserve the word recordings. For an exact sentence already in the released N4 deck, reuse its verified example clip. Generate each remaining sentence individually with the Nori or Hiyori voice. Check the final packaged clip against the Japanese sentence and scan for abrupt edges and isolated tail sounds. See `assets/audio-refresh/audio-policy.json` for the other decks using ElevenLabs.

## Audio conventions (as of Aug 2026)

- ALL audio — word and example sentence — is gTTS Japanese (`gTTS(text, lang="ja")`),
  one consistent voice. Do not use macOS `say`/Kyoko or other TTS (a Kyoko pass
  happened once only because a proxy blocked gTTS; it has been fully replaced).
- Word audio is generated from the **Reading** field (kana), not the kanji Word
  field, normalized first: strip `〜`/`～`, drop parenthesized parts
  (`しあわせ(な)` → `しあわせ`), turn `/`-separated alternate readings into a
  pause (`し/よん` → `し、よん`), strip whitespace. Fall back to Word if empty.
- Example audio is generated from ExampleJA (plain sentence, no furigana markup) — one clip per sentence; see
  "Two example sentences per note" for the separator.
- Filenames: `<deck>_wd_<md5("gtts-ja:"+text)[:16]>.mp3` — deterministic, so
  identical texts dedupe and reruns are idempotent.
- Rate-limit gTTS: ~0.25 s between calls, retry with backoff; sanity-check each
  file is > 500 bytes and starts with an ID3/MPEG header.
- gTTS may be blocked from some machines (proxy). The Claude cloud container
  can reach it; generate there if the local machine can't.

## Workflow

1. Unzip, edit `collection.anki21`, regenerate media as needed.
2. Rezip; verify before delivering: note count and guids unchanged, every
   `[sound:]` / `src="…"` reference resolves to a media entry, example audio
   untouched unless intentionally changed.
3. Write the new `.apkg` into `decks/`, update README.md if features changed,
   git commit with a conventional message (`fix:`/`feat:`/`docs:`) — but only
   commit when Zach asks; he also works on this repo from another computer.
4. Zach then imports the `.apkg` in Anki (merge by guid) and runs Check Media
   to purge superseded audio.

## Cowork/cloud session notes

- The device→cloud write cap is 20 MB per file: an `.apkg` over that must be
  split into <20 MB chunks, committed, then `cat` together on-device and
  md5-verified (chunks named `*.tmp` are gitignored; stash leftovers in
  `_to_delete/`).
- File deletion is blocked in device shells — `mv` cruft into `_to_delete/`
  instead. A failed git op can leave `.git/index.lock`; move it to
  `_to_delete/` too.

## Content preferences

- Furigana in study material only on first occurrence of harder words; common
  N4-level words need none.
- Example sentences should stay at Genki-level grammar (class is at L23).
- Per-deck override for Quartet decks: example sentences match the source
  book's lesson level (Quartet I is early-intermediate, roughly N3-adjacent),
  not Genki L23. Use patterns like 〜ば / 〜ように / 〜ために / 〜そう /
  〜ばかり / 〜ながら / 〜のに / 〜ても / 〜わけ / 〜たびに / 〜ところ where
  they fit, and don't shy away from compound sentences. Kanji usage matches
  Quartet's assumed reader. Since Sep 27 2026 the Quartet deck shows NO furigana
  on example sentences: FuriganaExample is blank on every note (the template then
  renders ExampleJA as-is). Keep it blank for new Quartet notes; the annotated
  versions are in git history / `_to_delete/claude-tmp-ex2/patch_all.json` if
  ever needed again.
- Quartet vocab source: the textbook's 単語リスト appendix (Quartet I 1st ed. PDF
  pages 290–293 = L1, 294–297 = L2, four pages per lesson; book page = PDF page − 26;
  the PDF is a scan with no text layer, so render pages and read/OCR them).
  The deck takes the 読み物1 + 読み物2 lists, skipping proper nouns (names, titles)
  and bare grammar patterns; (お)-words are stored with the お (お花見/お弁当/お酒).
  Meanings lead with the textbook gloss. L2 added Sep 2026 (83 notes; POS labels
  added for it: Conjunction, Suffix, Counter, の-Adjective). New kanji get
  breakdowns from KANJIDIC2/KRADFILE (JLPT shown as "N"+old KANJIDIC level, same
  as jamdict) and strokes from KanjiVG, appended to `assets/_kanji_strokes.js`,
  then `scripts/apply_templates.py` embeds the asset in every deck.

## Tag conventions

- GENKI decks: one lesson tag per note, `genki-NN` zero-padded to two digits
  (`genki-01` … `genki-12` in GENKI I, `genki-13` … `genki-23` in GENKI II), plus a
  lowercase part-of-speech tag (`noun`, `u-verb`, `ru-verb`, `irregular-verb`,
  `i-adjective`, `na-adjective`, `adverb-expression`, `counter`, `number`, `suffix`).
  GENKI I used `lesson-1` until Sep 19 2026 — that collided with Quartet's `lesson-N`
  tags inside one Anki collection, so new GENKI I lessons must use `genki-NN`.
- Quartet: `lesson-N`. JLPT decks: `JLPT-N4` / `JLPT-N5` + POS + topic tags.

## JLPT N5 deck (Sep 19 2026)

- Source list: the 718-entry community N5 list (tanos.co.uk-derived, via
  `jamsinclair/open-anki-jlpt-decks` `src/n5.csv`, MIT). There is no official list —
  this is the old Level-4 test spec that every N5 resource uses. 有る/在る, 掛ける/かける
  and the two 九 rows were merged (715 notes), archaic kanji spellings were modernised
  (綺麗→きれい, 沢山→たくさん, 眼鏡→めがね, 醤油→しょうゆ, 鞄→かばん …), plus 36
  everyday words the list omits (greetings, months, 彼/彼女/僕, 日本/日本語 …) tagged
  `supplement`.
- ~540 notes reuse the wording of the `JLPT-N5`-tagged notes in `decks/JLPT N4.apkg`, but
  every FuriganaExample was regenerated (every kanji run gets furigana) and checked
  against a morphological analyser; duplicate example sentences were rewritten. The
  N5 notes have their OWN guids (`md5("jlptn5:"+word+":"+reading)[:10]`), model
  `Vocab+Furigana+Audio (JLPT N5)` id 1800000000005, deck id 1800000000006, so the
  same word can exist in both JLPT decks.
- Audio: gTTS for words (from the kana reading) and sentences. Sentences were
  verified with whisper forced to kana output; the ones gTTS misread from kanji
  (時々, 二十歳, 角, 開きました, 木の下, 花瓶, 歌を, 私=わたくし, 十分 …) were
  synthesised from kana / digits instead, so the filename hash is of the text that
  was actually synthesised, not always of ExampleJA.
- New-card order is topical (greetings → pronouns → numbers/counters → time →
  family → daily life → …), not gojūon order.

## Audio reality check (Sep 19 2026 audit)

- GENKI II: word clips are gTTS (`genki2_wd_*`), but the ~586 example-sentence clips
  are still the original edge-tts `ja-JP-NanamiNeural` −10% clips
  (`genki2-<md5(voice+"|"+text)[:24]>.mp3`), NOT gTTS as the section above says.
  edge-tts cannot be reached from the cloud container (the proxy blocks WebSockets)
  but works from the on-device shell (`pip install --user edge-tts`).
- Verifying audio: whisper `small` via faster-whisper with a hiragana
  `initial_prompt` and kanji/digit tokens suppressed gives kana transcripts that can
  be diffed against the card reading; normal whisper output hides misreadings
  behind kanji.

## Image-first Production (November 2026)

The two-template, ten-field schema remains unchanged. Production uses an image-only front for exact senses in `assets/card-visuals/image-production.json` (reviewed artwork hash required), and English for everything else. `templates/image_production.js` is inlined into both Production sides by `apply_templates.py`. Do not put Anki field placeholders in script comments: they are expanded and may register audio even on the front. Keep automatic word playback native to Anki to avoid double playback. `scripts/test_image_production.py` checks this and the packaged selection.

## Matching illustrations for future cards

### Required coverage and release gate (December 8, 2026)

For new decks, the normal procedure includes an appropriate answer-side
illustration on **every note**, including abstract terms and calls where a
contextual reminder is suitable. Do not silently mark large groups text-only.
Record an exact-sense decision for each note; any requested exception needs a
specific reason and Zach's agreement. Reuse a scene only when it meaningfully
supports that sense; do not attach generic filler just to meet the count.
Image-only Production remains a separate, stricter review decision.

Before delivering a new or repaired deck:

- Assert source vocabulary keys equal reviewed visual keys and every packaged
  note contains exactly one resolving illustration. Check the first card in
  actual new-card order explicitly. Missing or unreviewed artwork blocks release.
- Render **every note in both templates** from the final package at phone width,
  in light, dark and reduced-motion modes. Check the image is visible after
  reveal, media decode, two playable examples, no overflow and answer tap guards.
- Exercise the normal text/image entrance and image-only reveal transitions in
  Chromium and WebKit. Assert their shared image/content timing and settled
  spacing; a static screenshot or a successful build alone is insufficient.
- Inspect each distinct illustration in the packaged phone-size card on both
  backgrounds. Save coverage and browser reports against the delivered checksum.
- Preserve Zach's chosen deck name in both the canonical filename and SQLite
  deck metadata. A rename must keep model, deck, note and card IDs unchanged.

Never weaken the assertions to get an incomplete deck through release.

Read this section before adding or replacing card artwork. The historical prompts
are in `assets/card-visuals/generation-prompts.json`; the accepted artwork is
indexed by `manifest.json`, with exact-sense exceptions in `sense-overrides.json`.
The image-first rollout reused those images; it did not generate a new style.

### Reusable visual-style prompt

Use the following as the base, filling in the exact word, reading, meaning, and
scene. This consolidates the saved generation prompts; it is not a verbatim
record of every historical image request.

> Create ONE Japanese vocabulary illustration for [WORD] ([READING]), meaning
> [EXACT SENSE]. Scene: [ONE CLEAR, SPECIFIC SCENE]. Warm hand-painted storybook
> gouache with fine pencil texture; restrained olive, terracotta, ochre, and muted
> blue colors. Clean, readable silhouettes and natural proportions. Wide 3:1
> horizontal composition with genuine transparent alpha background. Compact,
> isolated vignette with only essential props, whole subjects fully visible and
> centered, at least 15% transparent padding above and below and 10% at left and
> right. Readable at approximately 390 × 130 pixels on both white and charcoal
> card backgrounds. No lettering, labels, captions, logos, watermark, opaque
> background, paper rectangle, scene-wide floor, broad drop shadow, halo, mist,
> or glow. If a person is necessary, use an expressive adult character with
> anatomically natural hands. Match the palette, brush texture, and rendering of
> the supplied existing illustrations without copying their subject matter.

Use the image-generation tool with transparency explicitly enabled. Supply one
or two existing PNGs from `assets/card-visuals/images/` as style references when
supported; inspect them first. Good representative references are
`stairs-transparent.png`, `vocab-330471442ce4-v2.png` (chair), and
`vocab-fdf9d40719eb.png` (cat). Inspect the manifest if any path has changed.

### Image-first prompt versus answer-side reminder

For a concrete noun intended to replace an English question, add:

> This image will be the ONLY question cue. Make [TARGET OBJECT] the unmistakable
> visual focus. Prefer the object alone; add a person or prop only if needed to
> identify it. Avoid competing objects and actions that suggest a different
> answer. Do not reveal the answer through writing, labels, or symbols.

An answer-side mnemonic may use a more contextual scene, but that does not make
it suitable as a question. Abstract meanings, social roles, tiny targets, and
ambiguous scenes keep English prompts. Do not automatically enable image-first
Production for every noun or every illustrated word. Do not add a third card
or new phrase cards. Japanese-to-English Recognition remains unchanged.

### Save, review, and package

1. Confirm the exact Word, Reading, and Meaning in the target note before
   generating. Check existing artwork for reusable matching senses first.
2. Keep the transparent PNG in `assets/card-visuals/images/`. Save the actual
   prompt, reference filenames, tool, and source/output provenance in
   `generation-prompts.json`. Register accepted artwork in `manifest.json`, or
   `sense-overrides.json` when different meanings share a word/reading.
   `scripts/register_card_visual.py` handles jobs already in
   `generation-queue.json`; its arguments are the job index and source PNG path.
3. Inspect the illustration at card size on light and dark backgrounds. Check
   the intended meaning, obvious target, no answer text, intact subjects, and
   genuine transparency. Inspect the image itself, not just its description.
   Compare the visible subject with accepted artwork using the **packaged card** at phone width. The image element adds padding of its own. When the canvas contains excessive transparent space, a sense override can specify `banner_crop` as `[left, top, width, height]` in source pixels for the shared WebP conversion. Keep the whole subject inside the 3:1 crop and inspect both backgrounds.
4. Only after question-side review, add an entry to `image-production.json`
   containing exact `word`, `reading`, `meaning`, `image`, and `image_sha256`
   (SHA-256 of the original PNG bytes). The builder rejects changed artwork
   until it is reviewed again. Do not rely on old reported selection counts.
5. Run `python3 scripts/apply_templates.py` from `Anki/` to embed content-hashed
   WebPs and templates in the exports. The shared conversion produces 1200px-wide
   WebPs; the compact answer banner uses a 3:1 ratio, at most 480 CSS pixels wide.
   Avoid per-word layout overrides.
6. Run `python3 scripts/test_image_production.py`,
   `python3 scripts/test_visual_senses.py`, and the Node checks in
   `scripts/tests/` (including `image_production_motion.cjs`,
   `image_production_handoff.cjs`, `visual_handoff.cjs`, and
   `visual_script_context.cjs`). Build the actual-package browser preview with
   `python3 experiments/image-production/build_packaged.py`. Include the new
   vocabulary in its sample list when inspecting it.

For text prompts, preserve the visible font-size transition and the question’s line breaks together. Recognition uses the same kanji grouping on both sides, with furigana revealed on the answer. The tested cue lays out at its question size and scales into the compact answer slot. Run `scripts/tests/cue_wrap.cjs` after rebuilding the packaged preview, including its `--webkit` run for the iOS rendering engine.

Keep the accepted interaction: image-only question; automatic native word audio
on reveal; the image shrinks upward while the entire answer block moves upward
from below it on the same timeline; normal compact final spacing; both example
sentences and their audio; kanji breakdown only when it has content. Preserve
normal-card transitions, note/card identity, scheduling, and the ten-field,
two-template schema. Rebuilding packages does not import them into the live
Anki collection. Native Anki behavior must be checked separately from a browser.

## GENKI I lessons 1–12 (November 2026)

The third-edition textbook in `../GENKI /` supplied the vocabulary and additional-vocabulary lists. `assets/genki1/README.md` records page numbers, lesson counts, build commands and visual decisions. The original 66 notes and 132 card rows are preserved; 594 notes were added. Every note has two examples with full furigana and separate gTTS clips. Five original L1 second examples were simplified to L1 grammar. Repeated family/occupation vocabulary retains its earliest existing lesson.

The complete 660-note visual audit is `assets/genki1/visual-audit.json`: 596 illustrated, 64 deliberately text-only. Seventy new illustrations cover actions, adjectives, roles, expressions and concrete nouns; 52 new matching reuses include two aliases of new scenes. Only six newly generated concrete images were approved as image-only questions. All others remain answer-side reminders. Exact-sense overrides distinguish 前 = front and 取る = taking a class / getting a grade.

Use `scripts/build_genki1.py` for content and audio. Its `templates` command runs the unmodified shared apply script in a verified staging tree when iCloud artwork is offline, reusing hash-checked WebPs already in the exports and checksum-verifying selected PNGs. Rebuilding does not import or sync live Anki.
