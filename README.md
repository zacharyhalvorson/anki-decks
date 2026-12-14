# Japanese vocabulary decks for Anki

The deck exports are in [`decks/`](decks/). Choose a deck for your textbook or JLPT level. Each download includes the vocabulary, illustrations, and recordings for the words and example sentences.

| Download | Coverage | Vocabulary notes | File size |
|---|---|---:|---:|
| [GENKI I (.apkg)](https://github.com/zacharyhalvorson/anki-decks/raw/refs/heads/main/decks/GENKI%20I%20Vocab.apkg) | Lessons 1–12 | 660 | 76 MB |
| [GENKI II (.apkg)](https://github.com/zacharyhalvorson/anki-decks/raw/refs/heads/main/decks/GENKI%20II%20Vocab.apkg) | Lessons 13–23 | 589 | 111 MB |
| [Quartet I (.apkg)](https://github.com/zacharyhalvorson/anki-decks/raw/refs/heads/main/decks/Quartet%20I%20Vocab.apkg) | Lessons 1–2 | 175 | 39 MB |
| [JLPT N5 (.apkg)](https://github.com/zacharyhalvorson/anki-decks/raw/refs/heads/main/decks/JLPT%20N5.apkg) | Beginner vocabulary | 751 | 106 MB |
| [JLPT N4 (.apkg)](https://github.com/zacharyhalvorson/anki-decks/raw/refs/heads/main/decks/JLPT%20N4.apkg) | N4 vocabulary | 1,150 | 190 MB |
| [N4 Emergency Practice (.apkg)](decks/N4%20Emergency%20Practice.apkg) | Missed vocabulary and listening phrases from Nov 22/29 v2 and Nov 30 v1 practice | 79 | 27 MB |

## Card examples

Each vocabulary note gives you **two cards: Recognition and Production**. Production uses an English cue, or a picture for selected concrete words with an unmistakable visual meaning. The table shows both Production variants.

| Card | Question | Answer |
|---|---|---|
| **Recognition · Japanese → English**<br>Recall the meaning of 読む. | <img src="docs/images/recognition-question.png" width="240" alt="Recognition question showing 読む and asking what it means."> | <img src="docs/images/recognition-answer.png" width="240" alt="Recognition answer for 読む, with reading, English meaning, illustration, two examples, and kanji details."> |
| **Production · English → Japanese**<br>Recall the Japanese for “to read.” | <img src="docs/images/production-english-question.png" width="240" alt="Production question showing the English cue to read."> | <img src="docs/images/production-english-answer.png" width="240" alt="Production answer revealing 読む and its reading, illustration, examples, and kanji details."> |
| **Production · Picture → Japanese**<br>Name the pictured animal: 猫. | <img src="docs/images/production-image-question.png" width="240" alt="Image-only Production question showing a cat without an English or Japanese answer cue."> | <img src="docs/images/production-image-answer.png" width="240" alt="Picture Production answer revealing 猫, its reading and meaning, with a compact illustration, two examples, and kanji details."> |

On illustrated cards, the tested Japanese or English text shrinks on reveal and keeps its original line breaks.

Examples are browser renders of the exported GENKI I cards at phone width. Anki's review buttons are outside the card and aren't shown.

On the answer, tap the word to replay its audio or either example sentence to hear that sentence. Tap a kanji box to replay its stroke order, or an underlined on'yomi or kun'yomi to hear the reading. Tap the question to reveal the answer; use Anki's rating buttons to move on.

On November 28, 2026, all 1,150 N4 word recordings were restored to the original gTTS audio. Quartet retains its original word audio. ElevenLabs is reserved for example sentences. A subsequent sentence-audio repair removed 35 isolated post-speech transients, added quiet fades and trailing silence, and passed a more sensitive scan of all 2,257 unique sentence clips. The chair and clothing replacements are included. Reimport the latest export for these changes. [Sentence repair report](assets/audio-refresh/n4-pop-repair-2026-11-28.json). Card content, illustrations, identities, templates, and scheduling are preserved. Reimport N4 to receive the restored word recordings. [Word restoration report](assets/audio-refresh/word-audio-restoration-2026-11-28.json).

The December 14 N4 repair corrects 91 example-sentence furigana fields and replaces the 上がる (“to go up; rise”) illustration. Sentence text, word recordings, note/card identities, and scheduling are preserved. Two existing counter-pronunciation errors are queued for the December 28 ElevenLabs refresh because the workspace has no credits remaining. [Repair checks and outstanding audio](assets/n4-repair/README.md).

Emergency Practice contains 79 notes (158 cards), each with a reviewed answer-side illustration, word audio, and two example sentences recorded with ElevenLabs. The December 1 additions cover 39 more requested words across two batches; four from the first batch were already present. The listening phrases and contextual illustrations keep English questions. It is included in the shared template build; the [repair report](assets/emergency-practice/media-and-motion-2026-11-30.json) records image coverage and package checks.

## Add a deck to Anki

### iPhone or iPad

1. Install [AnkiMobile Flashcards from the App Store](https://apps.apple.com/app/id373493387).
2. In Safari, choose a `.apkg` download from the table above and wait for the download to finish. Each package includes its images and audio.
3. Open **Files → Downloads** (or the folder you saved it to), then tap the `.apkg` file to open it in AnkiMobile. If needed, touch and hold the file, choose **Share**, and select **Anki**; look under **More** if it isn't listed.
4. Complete the import in AnkiMobile, then open the deck to start studying.
5. To study on other devices, sign into the same [AnkiWeb account](https://ankiweb.net/) in each Anki app and sync after importing.

For an updated deck, import the newer `.apkg` into the same collection. Matching notes update in place, preserving your existing review progress. See [Anki's packaged-deck import guide](https://docs.ankiweb.net/manual/importing/packaged-decks).

### Computer or web browser

Install [Anki for macOS, Windows, or Linux](https://apps.ankiweb.net/), open it, and choose **File → Import** to select the downloaded `.apkg`. Sync with AnkiWeb to access the cards in AnkiMobile or study at [AnkiWeb](https://ankiweb.net/). AnkiWeb itself does not import `.apkg` files.

## Open dictionary entries in Nihongo

Install [Nihongo – Japanese Dictionary from the App Store](https://apps.apple.com/app/id881697245) for direct dictionary lookups while reviewing on iPhone or iPad. Nihongo is optional; you can study the decks in Anki without it.

- Tap the **grey 語** beside the part of speech to look up the full word.
- Tap the **green 語** beside a kanji's stroke count to open that kanji's entry.

These links open Nihongo when it is installed. Otherwise, they open a webpage with an App Store link. See [Nihongo's app-link guide](https://nihongo-app.com/faq.html#app-links).

[GENKI I coverage and build notes](assets/genki1/README.md) · [Cards without illustrations](assets/genki1/text-only-notes.md) · [Card features and data sources](docs/deck-guide.md) · [Maintaining the decks and creating matching artwork](AGENTS.md)
