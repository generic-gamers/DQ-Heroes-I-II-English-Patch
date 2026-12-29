# DQ Heroes I & II: PS4 English capitalisation and formatting rules

These rules were measured from the official PS4 English text of both games: 35,678 strings in all, leaving out patch-override and unused tables. Counts are given in brackets. The Switch patch (v1.15) follows them.

## 1. Capitalisation

### Names
- **Ordinary monsters are lowercase**, in both the singular and the plural: slime, dracky, walking corpse, hammerhood, stone golem. This covers 124 of 145 names in DQH1 and 236 of 305 in DQH2.
- **Unique bosses and named characters are capitalised:** Velasco, Marquis de Léon, Atlas, Merry Man, KM-001.
- **In names built on a proper noun, only the proper noun is capitalised:** Pandora's box, Dunisian soldier, Kadavan commander.
- **Articles are stored separately and are always lowercase:** the, a, an, some.
  - DQH2's battle-message name table also has a Title Case display column, for example "Sand Sniper".
- **Items are lowercase.** This covers weapons, accessories, orbs, materials, alchemy recipes, key items and weapon types: goodybag abacus, robo-bow, builder's mallet, aurora blade, quicksilver key, bonus ball, mini medal (54 lowercase, 3 capitalised), monster medal (50 lowercase, 12 capitalised).
  - A few branded or proper items keep their capitals, for example **Healstone** (70 against 7).
- **Costume names use one capital or Title Case:** Luceus, Dragon Quest I.
- **Monster ally nicknames use one capital:** Slimey, Drackers.

### Titles and labels: Title Case
- Title Case is used for:
  - quest and battle titles (165 of 167);
  - chapter titles (115 of 115);
  - theatre scene titles;
  - accolade names;
  - area, map and dungeon names;
  - skill and ability names (431 Title Case, 101 single word);
  - help-topic names;
  - letter subjects;
  - stat and equipment-effect labels.
- In Title Case, minor words stay lowercase unless they come first: **of, the, by, a, with, to, for, in, and, an, at, on** (lowercase 1,004 times, capitalised 15 times).
- Menu and option labels mix Title Case with single words. Longer prompts are in sentence case.

### Everything else: sentence case
- Sentence case is used for dialogue, subtitles, battle notifications, objectives, descriptions and system messages.

### Proper nouns and forms of address
- **Capitalised:**
  - **forms of address:** Your Majesty (143, never lowercase), Your Highness;
  - **specific royals:** the King (79 against 8), the Prince, the Tsarevna;
  - **titles before a name:** King, Sir, Lady, Master;
  - **specific names:** the Goddess, the World Tree / Yggdrasil.
- **Lowercase:**
  - **generic game words:** tension (101 against 45), high-tension (hyphenated), gold, experience, vocation, adventure log (63 against 11), dimensional dungeon;
  - **the move name in running text:** coup de grâce (25), with Coup de Grâce kept for the skill name (8).

## 2. Punctuation and typography
- **Ellipsis:** always three ASCII dots, "..." (5,128 times). The Unicode "…" is never used.
  - It is attached directly to the next word when a sentence continues or is cut off, as in "...while" (1,342 times).
  - "......" is used for silence.
- **Quotation marks:** curly single quotes ‘…’ (586 times), including around game titles: ‘DRAGON QUEST HEROES: The World Tree's Woe and the Blight Below’.
  - Straight or curly double quotes are never used.
- **Apostrophes:** straight ' (13,426 times). The curly ’ appears only as a closing quote.
- **Dashes:** no em dashes or en dashes at all. Interrupted speech ends in "..." and placeholders use "---".
- **Combined marks:** "!?", never "?!" (474 against 1). There is no space before ! or ?.
- **Abbreviations:** Lv. (with a full stop), Mt (no full stop: Mt Neverest), HP, MP, Okay (176 against 3 for OK).
- **Numbers:** small numbers are written as words in dialogue (1,118 against 309 for digits). Digits are used for values and counters.

## 3. Spelling
- British spelling throughout:
  - **-our:** 216 words such as colour, honour, armour, behaviour; none spelled -or.
  - **-ise:** realise, organise, recognise, apologise (40 against 0 for the -ize forms).

## 4. Line layout and codes
- **Text encoding differs by game:**
  - **DQH1 (PS4):** punctuation is written literally. A pause is `\eMU`. Line breaks are hard-coded into the text.
  - **DQH2 (PS4):** punctuation uses codes: `\eFG` = !, `\eFH` = ?, `\eFI` = :, and `\eFG\eFH` = "!?". A pause is `\eMV`.
  - **The Switch patch** writes punctuation literally in both games and wraps lines automatically, so no hard-coded breaks are needed. The codes in official PS4 lines are converted at build time.
- **Typical line widths in characters**, measured at the 50th and 95th percentile of lines:
  - DQH1 cutscene subtitles: 40 / 87;
  - DQH2 cutscene subtitles: 36 / 83;
  - DQH2 town NPC dialogue: 67 / 103;
  - DQH2 menu and system messages: 29 / 120.

## 5. What v1.15 changed to match these rules
- **Double quotes:** replaced with ‘…’ (game titles in the launcher and in save messages, ‘stalker’, ‘Skills’…).
- **Em dashes:** removed. Key-config prompts now use ". Swap these assignments?" and debug placeholders use "---".
- **Other punctuation and wording:**
  - "Hm?!" became "Hm!?".
  - "Is this OK?" became "Is this okay?" in 3 places.
- **Name capitalisation:** done in v1.14. Monsters and items are lowercase, as in "stone golem minion A" and "monster medal".
- **Executable strings that didn't fit:** 6 system messages had never been written in English because their English was longer than the space available, so they showed in Japanese. They were shortened to fit:
  - the "no ‘DRAGON QUEST HEROES’ save data" message;
  - the "another user's save data" message;
  - the "not enough free space" message;
  - the two Japanese-version save-transfer messages;
  - the Windows 8.1 warning, which is a leftover from the PC release.
- The full list is in DQH_v1.15_format_changes.csv.
