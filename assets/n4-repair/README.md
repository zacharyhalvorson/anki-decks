# N4 sentence furigana repair — December 14, 2026

All 1,150 notes / 2,300 example sentences were scanned for ruby round trips,
contextual readings, partial compounds, and dictionary alternatives accidentally
inserted into sentence readings. The explicit correction ledger updates 91
notes (one example each). It retains valid readings such as 日本 = にほん and
私 = わたし rather than blindly applying a tokenizer's preferred alternative.
Examples include 上がる = あがる, 分かる = わかる, 二人 = ふたり,
八百 = はっぴゃく, 三本 = さんぼん, 梅雨 = つゆ and 大嫌い = だいきらい.
The final counter refinements also cover 八十歳 = はちじゅっさい and
十ページ = じゅっページ, checked against the source references recorded in
`dictionary-review.json`.
The existing annotation coverage is preserved; this pass does not add furigana
to every familiar N5 word.

The 上がる exact-sense override uses `n4-rise-20261214.png`, an adult naturally
stepping upward on three wooden stairs. It remains an answer-side reminder;
its Production question keeps English. The source is transparent, and prompt,
style reference, edit provenance and rejected first attempt are recorded in
`../card-visuals/generation-prompts.json`.

`verification.json` records the delivered package checksum and comparison
against the preceding local export. Note/card/model/deck identities, complete
card scheduling and review rows, Japanese/English sentences, kanji markup,
word and example recording bytes, legacy stub and metadata are preserved.
Only the reviewed furigana fields and rise illustration change. Unreferenced
replacement illustrations are pruned, while `_` template assets are retained.
The shared template builder is applied before the targeted repair.

`browser-chromium.json` and `browser-webkit.json` cover every note in both
card directions at 375px, in light, dark and reduced-motion modes. The browser
checks decode images, exercise both example players, check overflow and answer
tap guards, and verify normal/image-only reveal timing. Phone-size galleries of the exact packaged illustration elements on both
backgrounds are saved in the ignored `_to_delete/n4-repair/gallery/` directory.
Changed-card screenshots also show the complete packaged answers. Pre-existing grammatical text-only
entries are explicitly listed in the reports; this repair adds no new exception.

## Existing speech defects waiting for quota

A kana-constrained independent check of ten counter examples found that the
current recordings for `弟は十歳です。` and `十分待ってください。` use incorrect
readings. Correct synthesis inputs are `弟はじゅっさいです。` and
`じゅっぷん待ってください。`. Two individual Nori / ElevenLabs v3 generation
attempts failed because the workspace had **zero credits remaining**. No new
recordings were produced and no fallback voice was substituted. Existing clips
are retained for this furigana/illustration update. The cases are in
`audio-blockers.json` and the already scheduled December 28
`../audio-refresh/n4-refresh-queue.json`. `二十才です。` was independently
confirmed as はたち, and its furigana now matches that recording.

## Reproduce

```sh
python3 scripts/apply_templates.py 'JLPT N4'
python3 scripts/fix_n4_furigana.py --baseline /path/to/pre-repair.apkg
python3 scripts/fix_n4_furigana.py --verify
python3 scripts/build_n4_preview.py
node scripts/preview_n4.cjs --workers=4
node scripts/preview_n4.cjs --webkit --workers=4
```

Use the project's content venv, `cwebp`, Playwright, local Chrome, and WebKit.
The correction script refuses unexpected source text and is idempotent.
These steps build and verify an export; they do not import or sync live Anki.
