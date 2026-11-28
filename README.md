# Bildetema → Anki

Turn the Bildetema picture dictionary into Anki flashcards — a photo on the
front, the word and its audio on the back, in any of 30 languages.

`bildetema_to_anki.py` reads Bildetema's dictionary dump and writes a CSV you
import into Anki. Images and audio are referenced by URL, so no media is
downloaded to your machine and the CSV stays small — a full 1208-card Swedish
deck is about 350 KB of text.

Python 3, standard library only. Nothing to install.

Source: <https://nybildetema.oslomet.no> (OsloMet / NAFO)

---

## Quick start

Five steps, about fifteen minutes. Steps 2 and 3 are both required — the deck
looks broken without either. Each heading links to the full detail further down.

### 1. Get the code and the data → [details](#setup)

```powershell
git clone https://github.com/EdenSweden/bildetema-to-anki.git
cd bildetema-to-anki
curl.exe -o bildetema-db.json.tar.gz "https://cdn-newprod-bildetema-adgbdqd3dpgtd9a3.a01.azurefd.net/data/data.json.tar.gz"
```

The dump isn't in the repo — it's OsloMet's data, so you fetch your own copy.
Python 3 is all you need; there's nothing to install.

### 2. Create the note type and its fields → [details](#note-type)

**Tools → Manage Note Types → Add → Clone: Basic**, name it `Bildetema`. Then
**Fields…**: rename `Front` → `WordId`, rename `Back` → `Word`, and add the other
three. Five in this order, with **sort by this field** ticked on `Word`:

```
WordId    Word    Picture    Audio    Translation
```

Rename Basic's two fields rather than keeping them — seven fields breaks the
import mapping. Do this before importing; the import screen won't create fields.

### 3. Replace the card templates → [details](#card-template)

**Cards…**, then overwrite both boxes. Cloning Basic leaves its
`{{Front}}`/`{{Back}}` layout behind, and skipping this is why cards show only a
WordId.

There are **three** boxes to fill in, not two — the Styling pane is easy to miss.

Front Template:

```
{{Picture}}
<br />
<br />
{{Translation}}
```

Back Template:

```
{{FrontSide}}
<hr id="answer" />
{{Word}}
<br />
<br />
{{Audio}}
<script>
  (function () {
    var a = document.querySelector("audio");
    if (a) { a.play().catch(function () {}); }
  })();
</script>
```

Styling:

```css
.card {
  font-family: arial;
  font-size: 22px;
  text-align: center;
  color: black;
  background-color: white;
}

img {
  width: 100%;
  height: 50vh;
  object-fit: contain;
}
```

Copy the contents only — the ` ``` ` fence lines are Markdown and will
render as literal text on your cards if pasted in. Unlike the fields, templates
can be fixed later and apply to cards already imported.

The `<script>` autoplays the audio when you reveal the answer; see
[Autoplaying the audio](#autoplaying-the-audio). Prefer the translation hidden
behind a click? Use `{{hint:Translation}}` — see
[plain vs. hint](#showing-the-translation-plain-vs-hint).

### 4. Build a CSV → [details](#build-a-csv)

```powershell
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe --translation eng -o svenska.csv
```

Every theme, Swedish on the card, English on the back — 1208 cards, ~350 KB.
Swap `--lang` for any of the [30 language codes](#language-codes); run
`--languages` to see them, or `--list` to pick individual themes.

### 5. Import into Anki → [details](#import)

**File → Import**, choose `svenska.csv`, confirm the note type says `Bildetema`,
then Import. The deck and tags come from the file — nothing else to set, and no
separate save step.

The deck lands at `Bildetema::Swedish`, which is a **subdeck**: expand
`Bildetema` in the deck list to find it. Every language you build goes under that
same parent. [Can't see it?](#where-did-the-deck-go) ·
[Change the layout](#deck-layout)

---

**Studying Arabic, Dari, Pashto, Persian, Sorani or Urdu?** Those need a
note type with right-to-left ticked — [why](#note-type).

---

## Setup

**1. Get the data.** One file holds every language:

```
https://cdn-newprod-bildetema-adgbdqd3dpgtd9a3.a01.azurefd.net/data/data.json.tar.gz
```

Easiest way to grab it without the browser mangling it — open PowerShell in the
folder where you want it, then:

```powershell
curl.exe -o bildetema-db.json.tar.gz "https://cdn-newprod-bildetema-adgbdqd3dpgtd9a3.a01.azurefd.net/data/data.json.tar.gz"
```

The `-o` names the local copy `bildetema-db.json.tar.gz` rather than the CDN's
generic `data.json.tar.gz`, so it's still obvious what the file is a year
from now. Every example below uses that name; substitute your own if you chose
differently.

The script accepts `.json`, `.json.gz`, `.tar` or `.tar.gz` — it detects the
format from the file's contents, not its name, so the name is yours to pick. If
your browser decompressed it on download and you ended up with
`bildetema-db.tar` or `bildetema-db.json`, that's fine too. What matters is that
you type the name **exactly as it exists on disk**, which on Windows is not
necessarily the name Explorer shows you.

> ### ⚠️ Windows hides part of the filename
>
> File Explorer hides the extension of file types it recognizes, and it hides
> only the **last** one. `.gz` is recognized on most machines — Windows 11 reads
> these archives natively, and installing 7-Zip or WinRAR registers it too — so a
> file genuinely named:
>
> ```
> bildetema-db.json.tar.gz
> ```
>
> is displayed on your Desktop as `bildetema-db.json.tar` — with no indication
> anything was trimmed. Type what you see and Python reports the file doesn't
> exist, which is confusing precisely because you can see it sitting right there.
>
> Three ways to get the real name:
>
> - **Tab completion** — type `python bildetema_to_anki.py data` and press
>   <kbd>Tab</kbd>. PowerShell completes the true filename. Fastest fix, and it
>   can't be fooled.
> - **`dir`** in the folder — the terminal always prints real names.
> - **Turn the hiding off** — in Explorer, View → Show → **File name
>   extensions**. Worth doing permanently if you work with files like these.
>
> If you get `No such file or directory` for a file you can plainly see, a hidden
> `.gz` is the first thing to suspect.

**2. Put the script and the data file in the same folder**, then open a terminal
there. In Windows Explorer, type `powershell` in the address bar and press Enter
to start in the right place. Run `dir` to confirm you can see both files.

The dump is deliberately **not** committed to this repo — it's OsloMet's data,
not ours to redistribute, so everyone fetches their own. See
[Data and licensing](#data-and-licensing).

**3. Use `python`** on Windows (`python3` on macOS/Linux). No extra packages
needed — standard library only.

---

## Usage

`--lang` is **required** on every run except `--languages`. There's no default
language: guessing at which one you meant would quietly build the wrong deck, so
the script stops and asks instead.

### See which languages exist

```
python bildetema_to_anki.py bildetema-db.json.tar.gz --languages
```

Start here. It's the only command that runs without `--lang`, since it's how you
find out what to pass. Writes no files.

### See what themes exist

```
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe --list
```

Prints every theme and subtheme with its ID and how many words it has in the
selected language. Subthemes are indented under their parent and use a dotted ID
that joins both halves — `T009.T106`, not `T009.S01`. Both halves carry the `T`
prefix. Writes no files.

Note the `words` column: **top-level themes mostly have 0 words of their own.**
The vocabulary lives in their subthemes, which matters for `--topics` below.

```
T009                0  Familj
T009.T106          28    └ Familjemedlemmar
T009.T107          12    └ Annas familj
```

### Build a CSV

```
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe -o svenska.csv
```

All themes by default. Narrow with `--topics`, or subtract with `--exclude`.

> ### 🛑 The script will not overwrite an existing file
>
> If the name you pass to `-o` already exists, the run **stops before writing
> anything** and your file is left untouched:
>
> ```
> 'svenska.csv' already exists — not overwriting it.
>
> Pick another name with -o, or pass --force to replace this file.
> There is no undo: --force discards the existing file entirely.
> ```
>
> This is deliberate. Building a deck is cheap and repeatable; the edited CSV you
> spent an hour on is not. **Give each run its own filename** —
> `svenska.csv`, `svenska-kropp.csv`, `polski.csv` — and this never comes up.
>
> `--force` exists for when you genuinely mean to replace a file, usually
> regenerating a deck after changing flags. It deletes the old contents outright:
> no prompt, no backup, no recovering it afterwards. Type it deliberately.
>
> The check runs first, before the dump is even read, so you find out
> instantly rather than after a build.

**Writing the CSV outside the repo.** `-o` takes any path Python can open —
absolute, relative, or with `..` — so decks can live in their own folder well
away from the code:

```powershell
# absolute
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe -o "C:\Users\you\Documents\Anki decks\svenska.csv"

# relative, one level up from the repo
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe -o ..\anki-decks\svenska.csv
```

Relative paths resolve against the folder you're standing in, not the script's
folder. Quote any path containing spaces. The target directory must already
exist — the script won't create it, and you'll get `FileNotFoundError` if it's
missing.

Writing decks outside the repo is worth doing for a second reason: a folder you
keep hand-edited CSVs in is exactly where an accidental overwrite would hurt
most, and the refusal above is what stands between a mistyped `-o` and losing
one. `*.csv` is gitignored regardless, as a backstop for decks written into the
repo by accident.

### Typical run

```
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe --exclude T001 T004 -o svenska.csv
```

### Another language later

Same data file, same note type — only the flags change:

```
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang pol --translation swe --deck "Polski::Bildetema" -o polski.csv
```

**Change `-o` every time you change `--lang`.** Reusing `svenska.csv` for a
Polish build is the easiest way to lose a deck — and the reason the script stops
rather than overwriting. Name the file after the language and it takes care of
itself.

---

## Flags

| Flag                    | Default                 | What it does                                                                                                                             |
| ----------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `--list`                | —                       | Print themes and exit. Needs `--lang`. Safe; writes nothing.                                                                             |
| `--topics ID [ID ...]`  | all themes              | Include only these themes. Accepts `T009` or `T009.T106`. **Does not include subthemes** — see below.                                    |
| `--exclude ID [ID ...]` | none                    | Leave these out. Excluding a parent _does_ also drop its subthemes. Combines with `--topics`.                                            |
| `-o`, `--output FILE`   | `anki_cards.csv`        | Where to write the CSV. Absolute or relative path, both fine. **Refuses to overwrite an existing file** unless `--force`.                |
| `-f`, `--force`         | off                     | Allow the run to replace an existing output file. **Destroys the old file with no backup and no undo.**                                  |
| `--languages`           | —                       | Print the language codes below and exit. The one command that runs without `--lang`. Safe; writes nothing.                               |
| `--lang CODE`           | **required**            | The language you're learning. **Must be one of the 30 codes below**; anything else stops the run. See [Language codes](#language-codes). |
| `--translation CODE`    | `eng`                   | Language for the back of the card. **Must be one of the 30 codes below.** An unrecognized code warns and falls back to English.          |
| `--deck NAME`           | `Bildetema::{language}` | Deck the cards import into. `{language}` is replaced with the English language name; `::` makes subdecks. See [Deck layout](#deck-layout).                    |
| `--size`                | `medium`                | Image width: `small` 200px, `medium` 350px, `large` 600px, `xlarge` 1000px.                                                              |
| `--no-article`          | off                     | Drop the article before nouns — Swedish `en`/`ett` and the equivalent in other languages. Usually worth keeping.                         |
| `--no-audio`            | off                     | Omit the audio player column.                                                                                                            |
| `--no-theme-words`      | off                     | Skip the card made from each theme's own name. Theme names have their own picture and audio and are included by default.                 |
| `--synonyms`            | off                     | Include all labels for a word, joined by `/`, not just the first. Only affects `spa`, `fra` and `fao` — see below.                              |
| `--no-dedupe`           | off                     | Keep words that appear in more than one theme. Off by default because duplicates are common when including all themes.                   |

Both `--topics` and `--exclude` print `warning: no theme matching 'X'` to stderr
for an ID that matches nothing. Only `--exclude` also prints an
`Excluded N theme(s).` line — with `--topics`, compare the reported card count
against the `words` column from `--list` instead.

### `--topics` does not descend into subthemes

This is the one behavior most likely to surprise you, because `--exclude` is
asymmetric with it:

```
--topics  T009      →  1 card     (only the theme's own name card)
--topics  T009.T106 →  29 cards   (the subtheme's 28 words + its name card)
--exclude T009      →  drops 5 themes (T009 and all four of its subthemes)
```

Since top-level themes hold no words of their own, selecting one gets you a
single card for the theme name and nothing else. **List the subthemes you
actually want**, or select nothing and subtract with `--exclude`, which _does_
apply to everything nested beneath the ID you name.

### `--synonyms` affects only three languages

The flag joins a word's multiple labels with `/`. In this dump only Spanish
(121 words), French (66) and Faroese (46) have any word carrying more than one
label — for the other 27 languages it changes nothing at all.

If you see a slash in Swedish output like `en mor / mamma`, that is not this flag:
the slash is part of the source label itself, a single string in the data. It
appears with or without `--synonyms`.

### Deck layout

`--deck` sets where the cards land. `::` is Anki's subdeck separator, and
`{language}` is replaced with the English name of `--lang`, so one command works
unchanged for every language.

| `--deck` | Result for `--lang swe` | Shape |
|---|---|---|
| *(default)* `Bildetema::{language}` | `Bildetema::Swedish` | every language under one Bildetema parent |
| `{language}::Bildetema` | `Swedish::Bildetema` | Bildetema nested under each language |
| `Bildetema` | `Bildetema` | one flat deck, all languages mixed |
| `Language study::Bildetema::{language}` | `Language study::Bildetema::Swedish` | nest as deep as you like |

**Existing decks are reused, never duplicated.** Anki identifies a deck by its
full name, so importing `Bildetema::Polish` when `Bildetema` already exists adds
`Polish` beneath it and leaves everything else alone. Only missing levels get
created. That's why the default gives you one tidy parent no matter how many
languages you build:

```
Bildetema
  ├ Arabic     1208
  ├ Danish     1208
  ├ English    1208
  └ …
```

The parent has to be spelled **identically** each run — `bildetema::Polish` or
`Bildetema ::Polish` risks a second tree beside the first. That's the argument
for `{language}` over typing the language into the deck name yourself: the part
you retype stays constant.

Empty segments are dropped, so a stray `Bildetema::` or `X::::{language}` still
resolves cleanly rather than creating an unnamed subdeck.

#### Setting the layout you want

Two ways, depending on whether it's a one-off or your standing preference.

**For a single run**, pass `--deck`:

```powershell
python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe --deck "{language}::Bildetema" -o svenska.csv
```

**For every run**, edit one line near the top of `bildetema_to_anki.py` and then
drop the flag entirely:

```python
DEFAULT_DECK = "Bildetema::{language}"     # ← the shipped default
```

Change that string to whichever row of the table you want. Anything valid in
`--deck` is valid here — `{language}` is substituted the same way, and `::`
nests the same way. A few examples:

```python
DEFAULT_DECK = "{language}::Bildetema"              # Swedish::Bildetema
DEFAULT_DECK = "Bildetema"                          # one flat deck
DEFAULT_DECK = "Vocab::Bildetema::{language}"       # Vocab::Bildetema::Swedish
DEFAULT_DECK = "Bildetema::{language}::Pictures"    # Bildetema::Swedish::Pictures
```

`--deck` still overrides whatever you set, so changing the default costs you no
flexibility.

**Renaming afterwards also works.** Deck layout isn't baked into the cards — if
you decide later that you'd rather nest things differently, right-click a deck in
Anki and choose **Rename**. Renaming a parent moves everything beneath it, and
typing a name with `::` re-parents a deck without touching your CSVs. So this
isn't a decision you're stuck with.

---

## Language codes

30 languages, usable with either `--lang` or `--translation`. Print the list any
time with:

```
python bildetema_to_anki.py bildetema-db.json.tar.gz --languages
```

All 30 carry the full 1115 words — there are no partial languages, so any pair
of codes gives complete coverage on both sides of the card.

| Code  | Language          | Script  | Default deck                   |
| ----- | ----------------- | ------- | ------------------------------ |
| `ara` | Arabic            | **RTL** | `Bildetema::Arabic`            |
| `ckb` | Sorani Kurdish    | **RTL** | `Bildetema::Sorani Kurdish`    |
| `dan` | Danish            | LTR     | `Bildetema::Danish`            |
| `eng` | English           | LTR     | `Bildetema::English`           |
| `fao` | Faroese           | LTR     | `Bildetema::Faroese`           |
| `fas` | Persian (Farsi)   | **RTL** | `Bildetema::Persian`           |
| `fil` | Filipino          | LTR     | `Bildetema::Filipino`          |
| `fra` | French            | LTR     | `Bildetema::French`            |
| `isl` | Icelandic         | LTR     | `Bildetema::Icelandic`         |
| `kmr` | Kurmanji Kurdish  | LTR     | `Bildetema::Kurmanji Kurdish`  |
| `lit` | Lithuanian        | LTR     | `Bildetema::Lithuanian`        |
| `nno` | Norwegian Nynorsk | LTR     | `Bildetema::Norwegian Nynorsk` |
| `nob` | Norwegian Bokmål  | LTR     | `Bildetema::Norwegian Bokmal`  |
| `pol` | Polish            | LTR     | `Bildetema::Polish`            |
| `prs` | Dari              | **RTL** | `Bildetema::Dari`              |
| `pus` | Pashto            | **RTL** | `Bildetema::Pashto`            |
| `rmy` | Romani            | LTR     | `Bildetema::Romani`            |
| `ron` | Romanian          | LTR     | `Bildetema::Romanian`          |
| `rus` | Russian           | LTR     | `Bildetema::Russian`           |
| `sme` | Northern Sami     | LTR     | `Bildetema::Northern Sami`     |
| `som` | Somali            | LTR     | `Bildetema::Somali`            |
| `spa` | Spanish           | LTR     | `Bildetema::Spanish`           |
| `swa` | Swahili           | LTR     | `Bildetema::Swahili`           |
| `swe` | Swedish           | LTR     | `Bildetema::Swedish`           |
| `tha` | Thai              | LTR     | `Bildetema::Thai`              |
| `tir` | Tigrinya          | LTR     | `Bildetema::Tigrinya`          |
| `tur` | Turkish           | LTR     | `Bildetema::Turkish`           |
| `ukr` | Ukrainian         | LTR     | `Bildetema::Ukrainian`         |
| `urd` | Urdu              | **RTL** | `Bildetema::Urdu`              |
| `vie` | Vietnamese        | LTR     | `Bildetema::Vietnamese`        |

Three things worth knowing:

- **Both flags are limited to these 30 codes.** Nothing outside the list exists
  in the data — `deu`, `ita`, `por` and the rest simply aren't there — and the
  two flags handle that differently, on purpose:
  - `--lang` **stops the run** with `No language 'deu'`. It's also required in
    the first place: omitting it exits with `--lang is required`. There's no
    sensible guess at which language you meant to study, and the alternative is
    a CSV with zero cards in it.
  - `--translation` **warns and falls back to English**, so you get a usable
    deck rather than a full set of blank backs. Watch stderr for
    `warning: no language 'xx'; falling back to English`.
- **Deck names are English, the data's labels are Norwegian.** Bildetema uses
  Norwegian as its pivot language, so the dump calls Swedish "Svensk" and Russian
  "Russisk". The script maps codes to English names for deck naming; `--deck`
  overrides it. The one concession is `nob`, spelled `Norwegian Bokmal` without
  the å, since deck names are easier to type and search in ASCII.
- **The six RTL languages need their own note type** with field direction set to
  right-to-left, per the note under [Anki setup](#anki-setup). This matters when
  RTL is the `--lang`; as a `--translation` it only affects the hint line.

---

## Output

Tab-separated, with Anki header lines that set the separator, enable HTML and
name the deck. Six columns, in the same order as the note type fields below, so
the import screen should line up with no manual remapping:

```
WordId    Word    Picture    Audio    Translation    tags
```

The run also reports how many cards got an image, audio and a translation. All
three should equal the card count. Every word in the dump has a picture, and the
audio link is built from the word ID, so a lower number means something has
changed in the data.

A full Swedish run is 1208 cards: 1115 words plus 93 theme-name cards. Some words
appear in more than one theme, and dedupe keeps each one once, dropping 19 repeat
appearances (`--no-dedupe` gives 1227).

**Where the Translation column comes from.** The site itself shows one language
at a time and has no translation field of its own. The dump, though, stores every
word in all 30 languages under a shared word ID, so the script builds the back of
the card by looking that same ID up in whichever language you name with
`--translation`. So the pairing is yours to choose and isn't limited to anything
the site displays — but it can only be chosen from the 30 codes in the dump. No
pair is more "native" than another: `--lang swe --translation ukr` is exactly as
complete as `--lang swe --translation eng`.

Tags are nested by theme, so themes appear as an expandable tree in Anki's
sidebar. Spaces become underscores, since Anki tags can't contain spaces:

```
bildetema::Familj
bildetema::Familj::Familjemedlemmar
bildetema::Familj::Annas_familj
```

A full Swedish run produces 93 distinct tags, 72 of them nested two deep.

---

## Anki setup

### Note type

The CSV has six columns in a fixed order, so the note type has to have five
fields in that same order (the sixth column is tags, which Anki handles
separately). Do this **before** importing — the import screen maps columns onto
fields that already exist; it won't create them for you.

> **A note on menu names.** The labels below are the English ones. Anki is
> translated into many languages, so if you're running a localised build, go by
> the position of each item rather than its exact wording. Two things that don't
> change with language: **Ctrl+Shift+N** opens Manage Note Types from the main
> window, and the field options always sit in the panel to the right of (or
> below) the field list.

**1. Create the note type.**

Tools → Manage Note Types → **Add** → **Clone: Basic** → name it `Bildetema`.

Clone Basic rather than "Add: Basic" so you inherit a working card template to
edit instead of starting from an empty one.

**2. Set up the fields.**

With `Bildetema` selected, click **Fields…**. A cloned Basic note type starts
with two fields, `Front` and `Back`.

> **Rename those two — don't leave them and add five more.**
>
> `Front` becomes `WordId`. `Back` becomes `Word`. Neither name survives.

So: **Rename** the two existing fields, **Add** the remaining three, and finish
with exactly five, in this order:

| #   | Field name    | Was                    | Holds                                     |
| --- | ------------- | ---------------------- | ----------------------------------------- |
| 1   | `WordId`      | _renamed from_ `Front` | `V0042` — the stable ID from the dump     |
| 2   | `Word`        | _renamed from_ `Back`  | the word you're learning                  |
| 3   | `Picture`     | added                  | `<img src="…">`                           |
| 4   | `Audio`       | added                  | `<audio controls preload="auto" src="…">` |
| 5   | `Translation` | added                  | the word in your `--translation` language |

**Reposition** fixes the order if something lands in the wrong slot. Spelling
must match exactly — Anki field names are case-sensitive, and the card template
references them by name.

Renaming is safe: Anki carries any existing content across and updates the
template's references for you. That last part is why the card template still
needs replacing afterwards — see [Card template](#card-template).

`WordId` goes first because Anki checks the **first field** to decide whether a
note is a duplicate. Swedish has homographs across themes, so putting `Word`
first would make importing silently overwrite one entry with another.

**3. Set the per-field options.**

Click a field name to select it, then set its options in the panel beside the
list. Only four settings matter here:

| Field              | Setting                                                     | Why                                                                                                                           |
| ------------------ | ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `Word`             | **Sort by this field in the browser**                       | Without it the browser's Sort Field column shows `V0001`, `V0002` — useless for finding a word. Only one field can hold this. |
| `Word`             | **Reverse text direction (RTL)** — _only for RTL languages_ | See below. Leave off for the other 24.                                                                                        |
| `WordId`           | **Collapse by default**                                     | Collapses the field to a single line in the editor.                                                                           |
| `Picture`, `Audio` | **Use HTML editor by default**                              | These hold a raw tag, so seeing the markup beats seeing a broken-image icon.                                                  |

**Collapse by default** on `WordId` is the one that's purely for comfort. The ID
exists so the media can be re-fetched by script later; you never read it while
reviewing and never edit it by hand. Collapsing it keeps the editor from opening
with a line of `V0042` above every word you actually care about. It stays fully
searchable and still does its duplicate-checking job — this only affects how the
editor draws it.

**Reverse text direction (RTL)** on `Word` is the one that's not optional if it
applies to you. Six of the 30 languages are right-to-left — `ara`, `ckb`, `fas`,
`prs`, `pus`, `urd`. Without this ticked, Anki renders those words
left-to-right: punctuation drifts to the wrong end and words with mixed
Arabic-and-Latin content come out in a scrambled order. Tick it on `Word`
whenever `--lang` is one of those six. If instead an RTL language is only your
`--translation`, tick it on `Translation` rather than `Word` — that's the field
holding the RTL text.

**4. If you're building decks for several languages.**

Reuse one `Bildetema` note type across all of them and keep the languages apart
by deck — that way one template edit improves every deck at once.

**The exception is mixing RTL and LTR languages.** Text direction is a property
of the _note type's field_, not of the deck or the note, so a single note type
cannot render Swedish left-to-right and Arabic right-to-left. Ticking RTL to fix
your Arabic deck would flip your Swedish one too. So make two note types:

```
Bildetema        → RTL off for Word field   → swe, pol, rus, vie, …  (24 languages)
Bildetema RTL    → RTL on for Word field    → ara, ckb, fas, prs, pus, urd
```

Easiest route is to finish `Bildetema` completely — fields, options, template,
styling — then Manage Note Types → **Add** → **Clone: Bildetema**, name it
`Bildetema RTL`, and tick RTL on its `Word` field. Everything else carries over.
Then just pick the matching note type in the import screen for each CSV.

Only bother with the second one if you actually study an RTL language; a single
note type is simpler if all your languages run the same direction.

### Card template

Setting up the fields is only half the job. Until you do this, cards will show
the WordId on the front and the word on the back — see
[the symptom below](#cards-show-the-wordid-instead-of-the-picture).

**Manage Note Types → `Bildetema` → Cards…**, then fill in all three boxes.

Front Template:

```html
{{Picture}}
<br />
<br />
{{Translation}}
```

Back Template:

```html
{{FrontSide}}
<hr id="answer" />
{{Word}}
<br />
<br />
{{Audio}}
<script>
  (function () {
    var a = document.querySelector("audio");
    if (a) { a.play().catch(function () {}); }
  })();
</script>
```

`{{FrontSide}}` keeps the image visible next to the answer, so you're not
comparing the picture against a memory of it. The `<script>` is what makes the
audio play on its own — [how and why it works](#autoplaying-the-audio).

#### Showing the translation: plain vs. hint

The front above uses plain `{{Translation}}`, which always displays it. Anki also
has a **hint filter**, `{{hint:Translation}}`, which renders a small clickable
link labeled with the field name and reveals the text only when you click it:

| Front template | What you see | What the card tests |
|---|---|---|
| `{{Translation}}` | picture **and** the English word | recall the Swedish, with the English disambiguating the picture |
| `{{hint:Translation}}` | picture, plus a "Translation" link | recall the Swedish from the image alone; click only when stuck |

The hint version is the harder, more picture-driven card, but expect to click
often — Bildetema images frequently show a whole scene where several words could
apply, and "which word is being asked for?" isn't always obvious from the
photograph.

`hint:` is a general Anki template filter, not something this script provides —
it works on any field, e.g. `{{hint:Word}}`.

Either way it's one word in the template, changeable at any time, and it applies
immediately to cards you've already imported.

**`WordId` appears in neither box, and that's how it stays hidden.** A field
renders only if a template references it. Leaving it out keeps it off the card
while it still does its real job — matching notes on re-import so decks update
instead of duplicating.

#### Cards show the WordId instead of the picture

The usual first-run symptom, and it means the template step above hasn't been
done yet. Cloning Basic gives you its `{{Front}}` / `{{Back}}` template; when you
rename those fields, Anki rewrites the references to match, leaving you with
`{{WordId}}` on the front and `{{Word}}` on the back. The fields are correct —
the layout was never changed.

Fixing it is just the two replacements above. **No re-import is needed:**
templates belong to the note type, not to individual cards, so saving updates
every card you've already imported.

#### The preview shows `(Picture)`, `(Word)`, `(Audio)`

Correct, and not what it looks like.

Opened from **Manage Note Types**, the Cards screen has no note to render, so it
substitutes each field reference with its name in parentheses — `{{Picture}}`
previews as `(Picture)`. That's confirmation the reference resolved: a misspelled
`{{Pciture}}` would show an error instead.

Seeing the front's content repeated at the top of the back is also right — that's
`{{FrontSide}}` working as intended.

If you use `{{hint:Translation}}` rather than plain `{{Translation}}`, that one
renders as a bare clickable word instead of a parenthesized placeholder, since
the hint link is generated regardless of whether there's content behind it.

**To preview with real content**, bind the screen to an actual note:

1. **Browse** (<kbd>B</kbd>)
2. Select any imported note
3. <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd> to preview, or <kbd>Ctrl</kbd>+<kbd>L</kbd>
   to reopen Cards bound to that note

You'll get the real photo and working audio. Media loads from OsloMet's CDN, so
you need to be online.

Styling:

```css
.card {
  font-family: arial;
  font-size: 22px;
  text-align: center;
  color: black;
  background-color: white;
}

img {
  width: 100%;
  height: 50vh;
  object-fit: contain;
}
```

**Why the image gets fixed dimensions rather than `max-width` / `max-height`.**
With maximums alone the image has no size until the browser has decoded it and
learned its intrinsic dimensions, so the card lays out at nothing, then reflows
once the picture arrives. On a phone that reads as a visible flicker — the image
appears small, then jumps — and it's worst on the back, where `{{FrontSide}}`
re-renders the image into a freshly built page.

Fixed `width` and `height` reserve the space from the first frame, so nothing
moves. `object-fit: contain` scales the picture to fit inside that box without
distorting it, letterboxing when the proportions don't match.

The side effect is that every image occupies 50vh regardless of its shape. That's
arguably a benefit during review: the word underneath lands in the same place on
every card, so your eye stops hunting for it.

Every word in the dump has both an image and audio, so blank fronts shouldn't
occur. If you want to be defensive anyway — in case the dump changes — wrap the
field in a conditional so the card doesn't render an empty box:

```html
{{#Picture}}{{Picture}}{{/Picture}}
```

### Autoplaying the audio

Anki has two audio systems, and these cards use the one its autoplay setting
doesn't control:

| | `[sound:file.mp3]` | `<audio>` — what this script emits |
|---|---|---|
| Played by | Anki's own player | the webview, as plain HTML |
| Deck Options → autoplay | ✅ | ❌ doesn't see it |
| `R` to replay | ✅ | ❌ |
| Works offline | ✅ | ❌ needs the CDN |

`[sound:]` only accepts filenames in `collection.media`, so it can't reference a
URL — hence the HTML player. But you don't need `[sound:]` to get autoplay. The
script already at the end of the [Back Template](#card-template) handles it:

```
<script>
  (function () {
    var a = document.querySelector("audio");
    if (a) { a.play().catch(function () {}); }
  })();
</script>
```

**Confirmed working on Anki desktop and AnkiDroid.** The reason it works despite
browser autoplay restrictions: revealing an answer is itself a user gesture, and
`play()` called right after one is generally permitted. A cold page load would be
blocked; a keypress-or-tap then play is not.

AnkiMobile on iOS is untested — WKWebView has the strictest autoplay policy of
the three, so that's the one most likely to decline. Nothing breaks if it does.

The `.catch()` is required. Where playback *is* blocked the promise rejects, and
without it you'd get console noise on every card. With it, blocked degrades
silently to the play button you had before.

This gets you autoplay on both platforms with **no media downloaded** — the
cards still reference OsloMet's CDN. Pulling files local remains necessary only
for offline review and the `R` replay key.

#### Trimming the pause before it plays

The mp3 is fetched from OsloMet's CDN at reveal time, so there's a short wait.
The generated tag carries `preload="auto"`, which makes the browser fetch the
whole file as soon as the element exists rather than just its metadata — but the
element is only created when the back renders, so this helps less than it looks.

To actually remove the wait, put the player on the *front* where it can load
while you're still looking at the picture, then reveal it on the back. Front
Template:

```
{{Picture}}
<br />
<br />
{{Translation}}
<div id="audio-holder" style="visibility:hidden;height:0">{{Audio}}</div>
```

Back Template:

```
{{FrontSide}}
<hr id="answer" />
{{Word}}
<script>
  (function () {
    // <hr id="answer"> exists only on the back, so this can never fire on the front
    if (!document.getElementById("answer")) { return; }
    var h = document.getElementById("audio-holder");
    if (h) { h.style.visibility = "visible"; h.style.height = "auto"; }
    var a = document.querySelector("audio");
    if (a) { a.play().catch(function () {}); }
  })();
</script>
```

Note `{{Audio}}` now appears only on the front — `{{FrontSide}}` carries it
through to the back, so adding it again would create a second player and
double-play. `visibility:hidden` rather than `display:none` is deliberate: it
keeps the element in layout so the browser reliably preloads it.

#### It will not play while you're still on the front

Worth stating plainly, because a preloading player on the front sounds like it
might give the answer away. It can't. HTML5 audio only begins playing from three
things: the `autoplay` attribute, a JavaScript `play()` call, or a click on the
control.

- **No `autoplay` attribute is ever generated.** The tag is only
  `controls preload="auto"`.
- **`preload` downloads, it does not play.** Buffering and playback are separate
  mechanisms; a fully preloaded file sits silent until something plays it.
- **The `play()` call lives in the Back Template**, which renders only when the
  answer is shown — and the `#answer` guard above makes that explicit rather than
  relying on where you pasted it.

In the simpler layout (`{{Audio}}` on the back only) the point is stronger still:
no `<audio>` element exists on the front at all, so there is nothing to play.

### Import

File → Import → select the CSV → check the mapping → Import.

Two things to confirm on that screen before clicking Import:

- **Note type** is `Bildetema` (or `Bildetema RTL` for the six RTL languages).
  Anki remembers whatever you imported with last, so this is the setting most
  likely to be wrong on your second language.
- **Field mapping** reads `Column 1 → WordId`, `Column 2 → Word`, and so on. If
  the fields were created in the order above, this lines up on its own and needs
  no manual remapping.

The deck and the tags come from the header lines in the CSV, so you don't set
those here. There's no separate "save to deck" step — the import creates the deck
and puts the cards in it.

#### Where did the deck go?

It's there, one level down. The default deck name is `Bildetema::{language}`, and
`::` is Anki's subdeck separator — so `--lang swe` doesn't create a deck called
`Swedish`, it creates `Swedish` **nested inside** `Bildetema`:

```
Bildetema            ← this is what the deck list shows
  └ Swedish  1208    ← your cards, hidden until you expand it
```

Click the **+** / **▸** beside the parent to expand it. To confirm the cards
exist at all, press <kbd>B</kbd> for Browse and search `tag:bildetema`, which
finds them regardless of which deck they landed in.

If Browse finds nothing, the import didn't run — Anki reports "N notes added" on
success, and it's easy to close the mapping screen without clicking Import.

Want a different arrangement? See
[Setting the layout you want](#setting-the-layout-you-want).

Re-running the script later and re-importing **updates** rather than duplicates,
because the first field matches. So you can start with a couple of themes, adjust
the template, and add more whenever.

When you do regenerate, the script won't write over the previous CSV — pass
`--force` if you want to replace it, or `-o` a new name if you'd rather keep both.
`--force` is the one flag here that destroys something, so read the filename in
your command before pressing Enter.

---

## Notes

- **Words you already know:** import them anyway, then in Browse search
  `tag:bildetema::Familj`, select, and press **Ctrl+J** to suspend. Suspended
  cards never come up but stay in the collection, so unsuspending is one keystroke
  if you were overconfident. Better than deleting.
- **New card order:** cards are introduced in theme order by default. If learning
  ten kinship terms in one sitting causes interference, set Deck Options →
  Display Order → New card gather order → `Random notes`.
- **Offline:** images and audio load from the CDN, so an offline phone shows the
  word and an empty box. To fix, use AnkiConnect's `storeMediaFile` action, which
  downloads by URL into `collection.media` — the `WordId` column exists to make
  that scriptable.
- **Audio playback:** see [Autoplaying the audio](#autoplaying-the-audio). Anki's
  own autoplay setting and the `R` shortcut only act on local `[sound:...]`
  files, but a few lines of template JavaScript get autoplay working with the
  URL-based player and no downloads.
- **Syncing is private.** AnkiWeb sync ≠ publishing. Sharing a deck requires
  deliberately exporting an `.apkg` and uploading it via the Shared Decks form —
  which you shouldn't do with this deck. See [Data and licensing](#data-and-licensing).

---

## Data and licensing

Everything here rests on other people's work, so it's worth being precise about
which parts can be passed along and which can't.

**The dump is not redistributable.** `bildetema-db.json.tar.gz` is OsloMet's
compiled database — every word, label and media filename in all 30 languages,
about 3 MB unpacked. It's in `.gitignore` and should stay there. Anyone using this
script fetches their own copy with the `curl` line in [Setup](#setup); that keeps
the repo small and means they get current data rather than a snapshot. Beyond
copyright in the compilation, the EU/EEA database right protects substantial
extraction from a database even where the individual facts wouldn't be
copyrightable, and a complete dump is as substantial as it gets.

**Generated CSVs are also gitignored.** They embed the same CDN URLs and go stale
when Bildetema updates. Rebuild rather than commit.

**Images and audio are referenced, never copied.** The CSV contains
`<img src="https://cdn-newprod-bildetema…">` — no media file is downloaded, stored,
or served by you. That's a meaningfully different position from hosting copies,
and it's the reason a full deck is 350 KB of text. It isn't a blanket
permission, though: the images are Adobe Stock, licensed to OsloMet for their own
site, and that license doesn't extend to you.

**Don't publish the deck.** Exporting an `.apkg` to AnkiWeb's Shared Decks —
especially after pulling the media local with AnkiConnect, which turns references
into actual copies — is straightforwardly redistributing Adobe Stock imagery.
Personal study, syncing to your own devices, and sharing the _script_ are all
fine. Sharing a built deck isn't.

**The script itself is MIT licensed.** Copyright (c) 2026 EdenSweden — see
[LICENSE](LICENSE). Use, modify and redistribute the code freely. That grant
covers the script and this documentation only; it can't and doesn't extend to
Bildetema's data or the Adobe Stock imagery, which is spelled out at the bottom
of the license file.

**Attribution.** Bildetema is produced by OsloMet / NAFO —
<https://nybildetema.oslomet.no>. If you publish anything built with this script,
credit them and link the source.

_None of the above is legal advice._
