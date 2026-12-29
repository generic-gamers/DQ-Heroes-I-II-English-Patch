# Names, articles and plurals: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Status 27 Dec 2026 (later): Tasks 1 to 5 are done in the source and tested in a CPU emulator; Task 6 is done except 11 lines (one more was already right). No patch is built and nothing is seen in game. What changed against the plan:**

- Space: DQH1 and DQH2 carry the same print function twice. DQH1 now uses DQH2's copy, which frees 4,272 bytes; the routine needs 3,202.
- The exact PS4 rules were read from the PS4 program: "one" means a number below 2; "those/that", an/a and he/she come from flags stored per name (DQH2 entry 6075, DQH1 entry 6229).
- Tasks 4 and 5 needed no separate search: battle notices and dialogue windows fill in their text with the same print function (`0x9a8968`), so the routine looks up the controlled character itself. Only the centring of a notice needed one more change (`0x9a8650`).
- TT-19249 needs one changed table entry (`0x1041dd4`). TT-20103 needs no program change. TT-02754: the number is now part of the label and the separate number is moved off screen (`0x1db2a8`, `0x1db30c`).
- Not done: 10 lines with he/she outside the DQH2 dialogue windows (9 in DQH1, 1 in DQH2) and TT-02877, where the game passes no number. They keep neutral wording.

The text below is the plan as first written.

**Goal:** show the exact PS4 English text for the 30 messages whose name, item or plural the Switch version does not supply, with the right name, article and plural every time.

**Architecture:** the PS4 files store four English forms for each name ("iron sword", "an iron sword", "the iron sword", "iron swords"). The Switch files store one. The patch adds the PS4 forms to the Switch name lists and adds one small formatter to each game. The formatter runs where the game fills names and numbers into a message, so the screens themselves mostly stay as they are. Two message groups that receive no name today get the character's name first.

**Tech stack:** Python text pipeline (`tools/`), C and AArch64 assembly (`tools/dqh2_ps4text`), IPS patch for the main program.

**Spec:** the user's request of 26 Dec 2026, and sheet "Names or amounts missing" in `docs/PS4_Text_Changes_v1.23.xlsx`.

## Global constraints

- PS4 wording, spelling and capitals exactly; no text shortened.
- No patch build and no GitHub push until the user asks. Every test patch comes with a test list.
- The formatter must fit inside the real code section (up to 0xdc2440). Ryujinx does not load anything after it.
- Messages without the new codes must come out byte for byte as today.

## What is already known

Checked in the files and the program code (not in game):

| Fact | Value |
|---|---|
| Message fill-in function | DQH1 `0x14d98c` (226 calls), DQH2 `0x8a520c` (310 calls); arguments: buffer, size, message, names/numbers |
| Names with PS4 forms | DQH1 475, DQH2 624 |
| Same name with different forms | DQH1 1, DQH2 2; none of them matters: double space in "the ", a stage name against an item name, and "unused" |
| Names found in the patched Switch text by exact spelling | DQH1 471, DQH2 602. Most of the rest contain "ü"/"é"; also "bonus ball" and "gold coin" |
| Size of the added forms | about 18 KB (DQH1), 28 KB (DQH2) |
| Longest possible result in the 30 messages | 232 bytes (TT-19555); the shop buffers seen hold 256 |
| Character name by id | DQH2 `0x6ed584(id)`; it also returns the names typed by the player |
| Vocation name by id | DQH2 `0x6ed6dc(id)` |
| Text of a battle notice | DQH2 `0x6ee024(row)` (entry 39); shown by `0x9a8530(window, text, time, kind)` |

Not known yet: how the field dialogue (entry 42) fetches its text, where DQH1 shows the completion rate next to its label, how much code space is free, and which character the PS4 means in the field dialogue (the leader or the one being controlled).

## The 30 messages

| Group | Messages | What is missing | Task |
|---|---|---|---|
| A1 | TT-03544, 03596, 03638, 03642, 03649, 03732, 03771, 18954, 18967, 18995, 19010, 19025, 19074, 19548, 19555 (15) | Name and number arrive; article, plural and number wording do not | 1, 2 |
| A2 | TT-20103 (1) | Name and costume arrive in the opposite order | 3 |
| A3 | TT-19249 (1) | Vocation name does not arrive | 3 |
| A4 | TT-02754 (1) | The number does not arrive | 3 |
| B1 | TT-21820, 21821, 21826, 21831, 21832, 21834, 21835, 21838 (8) | Name of the affected character; "himself/herself" | 4 |
| B2 | TT-23224, 23744, 24107, 24503 (4) | Name of the character; "he/she" | 5 |

## Review focus

- A name that is not in the list (typed hero name, "ü" names): show it unchanged, never empty and never with a wrong article.
- Exactly one item, and exactly one gold coin: "an iron sword", "one gold coin", not "1 iron swords".
- Pair and "some" items: "a pair of iron fans" / "3 pairs of iron fans", with "those/them" where the PS4 uses it.
- Two items in one message (TT-19555): each number belongs to its own item.
- A long result in a small window: complete text, wrapped by the existing PS4 text engine.

---

### Task 1: Name forms and message codes in the text build

**Files:** create `tools/name_forms.py`, `tools/test_name_forms.py`; modify `tools/assemble_text.py`, `tools/verify_text.py`.

**Interfaces:**
- `load_forms(game) -> dict[str, Forms]`; key = name in lower case; `Forms(plain, a, the, plural, is_plural_noun)`.
- `encode(ps4_text, jp_text) -> bytes`: PS4 text with its codes in a compact form. The first byte is 0x02, which marks the message for the formatter.
- `render(encoded, args) -> str`: reference version of the formatter, used to test Task 2.
- In the name tables each name is stored as `name NUL a-form NUL the-form NUL plural NUL flag`. The game reads up to the first NUL, so lists look as before.

- [ ] Write tests with these exact results:
  - TT-18954, iron sword, 1, 1 → `An iron sword, eh? I'll give you one gold coin. Deal?`
  - TT-18954, iron sword, 3, 300 → `3 iron swords, eh? I'll give you 300 gold coins. Deal?`
  - TT-19010, iron fans, 2, 90 → `2 pairs of iron fans? I'll buy them off you for 90 gold coins. Does that sound acceptable?`
  - an unknown name `Zzz`, 1 → `Zzz` without article
- [ ] Run them: they fail.
- [ ] Write the three functions. Codes: `\eI0` plain, `\eI1` plural, `\eI6` the, `\eI8` a/an, `\eF4` capital, `\eE5/6/7` one/many, `\eEH/I/J` plural noun, `\eE8/9/A` an/a, `\eE0/3/4` and `\eEK/L/M` he/she, `\eG` number. `\eI7` and `\eI9` occur once each in DQH2: read their meaning in the PS4 program first.
- [ ] Prove with a parse of the rebuilt tables that every name still reads the same and only the bytes after NUL are new.
- [ ] Run the tests and the full text assembly: all pass, 0 problems.

### Task 2: The formatter in both programs

**Files:** create `tools/namefmt/namefmt.c`, `tools/namefmt/hook.S`, `tools/namefmt/test_namefmt.py`; modify `tools/exepatch.py`.

**Interfaces:** `int namefmt(char *dst, int size, const char *msg, va_list args)`; called from the first instruction of `0x14d98c` and `0x8a520c` when the message starts with 0x02; every other message continues in the original code.

- [ ] Measure the free space inside the code section after the existing text engine. If the formatter does not fit, stop and report before going on.
- [ ] Write the test: run the compiled routine in the CPU emulator already used for the text engine, for all 15 A1 messages × every item name × counts 1, 2 and 99, and compare with `render()`. Also run 200 ordinary messages and compare with the untouched function.
- [ ] Write the routine. It finds the forms by comparing the received name with the name tables, because some shops pass a copy of the name.
- [ ] Run the test: no differences, no result over the buffer size.

### Task 3: Three messages with wrong or missing arguments

**Files:** modify `tools/exepatch.py`; test in `tools/namefmt/test_namefmt.py`.

- [ ] TT-20103: at `0x6e6080`-`0x6e6090` and `0x6e6110`-`0x6e6124` check which value is the name and which the costume, then let the formatter take them in the PS4 order. Expected form: `Received the <costume> costume for <name>.`
- [ ] TT-19249: the class-change screen prepares its messages at `0xa7f7a0`. A neighbouring message already loads the person from `[x20+0x30]` and the vocation from `[x20+0x34]`. Use the same two values here. Expected form: `Hm? A <vocation>? But <name> already treads the path of that particular profession, my child.`
- [ ] TT-02754: the label is loaded at `0x1db290`. Find where the number is drawn, pass it to the label, and stop drawing it separately. Compare the screen with the PS4 layout first. Expected form: `57% completed`.

### Task 4: Battle notices (8 messages)

**Files:** modify `tools/namefmt/hook.S`, `tools/exepatch.py`; test in `tools/namefmt/test_namefmt.py`.

- [ ] Confirm which code shows rows 5, 6, 11, 16, 17, 19, 20 and 23. Best candidate: `0x64e42c`, which takes the notice row from the status effect's own data (`+0x1f`, `+0x20`), has the affected character in a register and only shows the notice for the character being controlled. Other callers: `0x682fc8`, `0x6c6080`, `0x6c608c`, `0x68e304`.
- [ ] Before the notice is shown, fill in that character's name with `0x6ed584` and the gender for TT-21838.
- [ ] Test each row with a typed hero name, a typed cousin name and one other character. Expected: `<name> is frozen!`, `<name> clones himself!` / `<name> clones herself!`

### Task 5: Field dialogue (4 messages)

**Files:** as Task 4.

- [ ] Find how entry 42 rows reach the dialogue window. Start from the window's own text call (`0x9149b8`) and go backwards.
- [ ] Read in the PS4 program which character `\eI041` stands for in these four messages.
- [ ] Send rows 1163, 1683, 2046 and 2442 through the formatter with that character's name and gender.
- [ ] Test with one male and one female character. Expected example: `<name> examines the chest...but it's empty...`

### Task 6: The other messages with articles and plurals

Found while making this plan: up to 266 more messages have the same problem in a milder form. They are listed in sheet "Articles and plurals" of `docs/PS4_Text_Changes_v1.23.xlsx`.
- 182 (DQH1 107, DQH2 75) contain a name with a PS4 article or plural. The patch shows the bare name: `You picked up %s medal!` instead of `You picked up a ... medal!`
- 84 (DQH1 30, DQH2 54) contain only a number or he/she wording. The patch always uses one fixed form, for example `1 gold coins`.

- [ ] Switch these rows to `encode()` once Tasks 1 and 2 pass.
- [ ] List every row whose arguments do not match the PS4 codes; handle those one by one.
- [ ] Repeat the Task 2 comparison for all of them.

### Task 7: Test patch (only when the user asks)

- [ ] Build in a folder named after the version, with this test list: sell 1 and 3 of an item; sell a pair item; buy 1 and 3; dismantle one accessory and several; collect an accolade; receive a costume; choose the current vocation; Battle Records completion rate; get frozen, poisoned, asleep; read the sign from behind; open an empty chest; register a Zoomstone.

## Order and risk

| Step | Messages finished | Risk |
|---|---|---|
| Tasks 1 and 2 | 15 of 30 | Medium: changes a function used by almost every message, so ordinary messages are compared before and after |
| Task 3 | 18 | Low for TT-20103 and TT-19249; medium for TT-02754 (screen layout) |
| Task 4 | 26 | Medium: call site not proven yet |
| Task 5 | 30 | Highest: the text path is still unknown |
| Task 6 | + up to 266 | Low after Tasks 1 and 2 |

If a task cannot be solved, its messages keep today's correct wording without a name; they do not block the others.
