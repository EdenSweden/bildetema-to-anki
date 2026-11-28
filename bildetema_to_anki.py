#!/usr/bin/env python3
"""
Bildetema -> Anki CSV

Turns the Bildetema dictionary dump into a CSV you can import into Anki,
with images and audio referenced by URL (nothing is downloaded).

Usage:
    # 1. See which languages the dump holds
    python bildetema_to_anki.py bildetema-db.json.tar.gz --languages

    # 2. See what themes exist
    python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe --list

    # 3. Build a CSV from the themes you want
    python bildetema_to_anki.py bildetema-db.json.tar.gz --lang swe -o cards.csv

--lang is required everywhere except --languages.

Accepts .json, .json.gz or .json.tar.gz.
"""

import argparse
import gzip
import io
import json
import os
import sys
import tarfile
import unicodedata


# ---------------------------------------------------------------- loading

def load_database(path):
    """Read the dump whether it's plain, gzipped, or a gzipped tarball."""
    with open(path, "rb") as fh:
        head = fh.read(2)
        fh.seek(0)
        raw = fh.read()

    if head == b"\x1f\x8b":  # gzip magic number
        try:
            tar = tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz")
            member = next(m for m in tar.getmembers() if m.name.endswith(".json"))
            raw = tar.extractfile(member).read()
        except (tarfile.TarError, StopIteration):
            raw = gzip.decompress(raw)
    elif raw[:1] not in (b"{", b"["):  # not plain JSON: try an uncompressed tar
        try:
            tar = tarfile.open(fileobj=io.BytesIO(raw), mode="r:")
            member = next(m for m in tar.getmembers() if m.name.endswith(".json"))
            raw = tar.extractfile(member).read()
        except (tarfile.TarError, StopIteration):
            pass  # fall through and let the JSON parser report the problem

    data = json.loads(raw.decode("utf-8"))

    # SuperJSON wraps the payload under a "json" key
    if "topics" not in data and isinstance(data.get("json"), dict):
        data = data["json"]

    # The 2026 dump uses flat lookup tables instead of nested topics; convert it
    # into the older nested shape so everything downstream works unchanged.
    if "topics" not in data and "idToWords" in data:
        data = convert_flat_format(data)

    if "topics" not in data:
        sys.exit("Could not find a 'topics' key. Is this the right file?")
    return data


# Where media lives. The 2026 dump stores bare filenames ("V0002a.jpeg") rather
# than full URLs, so they're joined onto this. If Bildetema moves CDNs again,
# this is the line to change (the old host was cdn-prod-bildetema.azureedge.net).
MEDIA_BASE = "https://cdn-newprod-bildetema-adgbdqd3dpgtd9a3.a01.azurefd.net"

IMAGE_WIDTHS = {"small": 200, "medium": 350, "large": 600, "xlarge": 1000}


def as_dict(value):
    """SuperJSON serializes JS Maps as lists of [key, value] pairs."""
    if isinstance(value, dict):
        return value
    return {k: v for k, v in (value or [])}


def convert_flat_format(flat):
    """Rebuild the nested topics[] structure from the 2026 flat layout.

    idToWords holds every theme (T...) and word (V...) with its translations
    and image filenames; idToContent maps each theme to its children in display
    order, with 'root' listing the top-level themes.
    """
    entries = as_dict(flat.get("idToWords"))
    content = as_dict(flat.get("idToContent"))

    def images(names):
        out = []
        for name in names or []:
            out.append({
                "src": f"{MEDIA_BASE}/images/large/{name}",
                "srcSets": [{"src": f"{MEDIA_BASE}/images/{size}/{name}", "width": w}
                            for size, w in IMAGE_WIDTHS.items()],
            })
        return out

    def localized(entry, lang, translation):
        """One language's view of a word or theme, in the old entry shape."""
        labels = translation.get("labels") or []
        first = (labels[0].get("label") if labels else "") or ""
        return {
            "id": entry["id"],
            "label": first,
            "labels": labels,
            "images": images(entry.get("images")),
            "audioFiles": [{"url": f"{MEDIA_BASE}/audio/{lang}/{entry['id']}.mp3"}],
        }

    def topic(tid):
        entry = entries.get(tid) or {"id": tid}
        trans = as_dict(entry.get("translations"))
        node = {
            "id": tid,
            "label": ((trans.get("nob") or {}).get("labels") or [{}])[0].get("label", tid),
            "labelTranslations": {lang: localized(entry, lang, t) for lang, t in trans.items()},
            "images": images(entry.get("images")),
            "subTopics": [],
            "words": {},
        }
        for child in content.get(tid) or []:
            if child.startswith("T"):  # theme IDs are T..., word IDs V...
                node["subTopics"].append(topic(child))
            elif child in entries:
                word = entries[child]
                for lang, t in as_dict(word.get("translations")).items():
                    node["words"].setdefault(lang, []).append(localized(word, lang, t))
        return node

    roots = content.get("root") or [k for k in content if k != "root"]
    return {
        "topics": [topic(tid) for tid in roots],
        "languages": flat.get("languages") or list(as_dict(flat.get("langCodeTolanguages")).values()),
    }


def walk_topics(topics, parent=None):
    """Yield (path_id, topic, parent) for every topic and subtopic."""
    if isinstance(topics, dict):
        topics = list(topics.values())
    for topic in topics:
        tid = topic.get("id", "")
        path_id = f"{parent['id']}.{tid}" if parent else tid
        yield path_id, topic, parent
        subs = topic.get("subTopics") or {}
        yield from walk_topics(subs, topic)


# ---------------------------------------------------------------- helpers

# Deck layout. '{language}' is filled in with the English language name, and '::'
# is Anki's subdeck separator — so the default gathers every language under one
# Bildetema parent. Change this line to pick a different layout for every run
# (e.g. '{language}::Bildetema' to nest the other way, or a bare 'Bildetema' for
# one flat deck); --deck overrides it for a single run.
DEFAULT_DECK = "Bildetema::{language}"


# English names for deck naming. Bildetema's own labels are Norwegian ("Russisk",
# "Svensk"), which makes for odd deck names in an otherwise English collection, so
# these win when the code is known. Covers all 30 languages in the dump, plus
# extras in case the dataset grows.
ENGLISH_NAMES = {
    # in the dump
    "ara": "Arabic", "ckb": "Sorani Kurdish", "dan": "Danish", "eng": "English",
    "fas": "Persian", "fil": "Filipino", "fra": "French", "isl": "Icelandic",
    "lit": "Lithuanian", "nno": "Norwegian Nynorsk", "nob": "Norwegian Bokmal",
    "pol": "Polish", "prs": "Dari", "pus": "Pashto", "ron": "Romanian",
    "rus": "Russian", "sme": "Northern Sami", "som": "Somali", "spa": "Spanish",
    "swe": "Swedish", "tha": "Thai", "tir": "Tigrinya", "tur": "Turkish",
    "ukr": "Ukrainian", "urd": "Urdu", "vie": "Vietnamese",
    # added in the 2026 dump
    "fao": "Faroese", "kmr": "Kurmanji Kurdish", "rmy": "Romani", "swa": "Swahili",
    # not in the dump, kept in case it grows
    "deu": "German", "ita": "Italian", "por": "Portuguese", "nld": "Dutch",
    "fin": "Finnish", "est": "Estonian", "lav": "Latvian", "ces": "Czech",
    "slk": "Slovak", "hun": "Hungarian", "heb": "Hebrew", "snd": "Sindhi",
    "uig": "Uyghur", "div": "Dhivehi", "amh": "Amharic", "bul": "Bulgarian",
    "srp": "Serbian", "mkd": "Macedonian", "ell": "Greek", "hye": "Armenian",
    "kat": "Georgian", "lao": "Lao", "khm": "Khmer", "mya": "Burmese",
    "hin": "Hindi", "ben": "Bengali", "pan": "Punjabi", "guj": "Gujarati",
    "tam": "Tamil", "tel": "Telugu", "kan": "Kannada", "mal": "Malayalam",
    "sin": "Sinhala", "nep": "Nepali", "zho": "Chinese", "cmn": "Chinese",
    "jpn": "Japanese", "kor": "Korean", "kaz": "Kazakh", "mon": "Mongolian",
    "tig": "Tigre", "ti": "Tigrinya",
}


def is_latin_script(text):
    """True if the string's letters are Latin (so it reads fine in a deck name)."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return False
    return all("LATIN" in unicodedata.name(c, "") for c in letters)


def language_label(data, code):
    """A typeable English name for the language, for use in the deck name."""
    if code in ENGLISH_NAMES:
        return ENGLISH_NAMES[code]

    # unknown code: fall back to the dump's own label if it's readable
    label = ""
    for lang in data.get("languages") or []:
        if lang.get("code") == code:
            label = (lang.get("label") or "").strip()
            break

    if label and is_latin_script(label):
        # '::' is Anki's deck separator and '"' breaks deck names
        return label.replace("::", " ").replace('"', "")

    return code.upper()


def topic_label(topic, lang):
    tr = (topic.get("labelTranslations") or {}).get(lang) or {}
    return tr.get("label") or topic.get("label") or topic.get("id", "")


def word_count(topic, lang):
    return len((topic.get("words") or {}).get(lang) or [])


def word_text(word, include_article, join_synonyms):
    """Build the display text from the labels array."""
    labels = word.get("labels")
    if not labels:  # topic-level entries use a plain 'label'
        labels = [{"label": word.get("label", ""), "article": word.get("article")}]

    parts = []
    for entry in labels:
        label = (entry.get("label") or "").strip()
        if not label:
            continue
        article = (entry.get("article") or "").strip()
        parts.append(f"{article} {label}" if article and include_article else label)

    if not parts:
        return ""
    return " / ".join(parts) if join_synonyms else parts[0]


def image_html(word, size):
    """Pick the requested size out of srcSets, falling back to src."""
    images = word.get("images") or []
    if not images:
        return ""
    img = images[0]

    widths = {"small": 200, "medium": 350, "large": 600, "xlarge": 1000}
    want = widths.get(size)
    for candidate in img.get("srcSets") or []:
        if candidate.get("width") == want:
            return f'<img src="{candidate["src"]}">'

    src = img.get("src", "")
    return f'<img src="{src}">' if src else ""


def audio_html(word):
    """An HTML5 player. preload='auto' fetches the whole file as soon as the
    element exists, rather than just metadata, which trims the pause before
    autoplay starts."""
    files = word.get("audioFiles") or []
    if not files:
        return ""
    url = files[0].get("url", "")
    return f'<audio controls preload="auto" src="{url}"></audio>' if url else ""


def clean_tag(text):
    """Anki tags cannot contain spaces."""
    return "".join(c if c.isalnum() else "_" for c in text).strip("_")


def resolve_deck(template, language):
    """Fill in {language} and tidy the '::' path into a usable deck name.

    Empty segments are dropped, so a trailing or doubled '::' can't produce the
    unnamed subdeck Anki would otherwise create.
    """
    name = template.replace("{language}", language).replace('"', "")
    parts = [part.strip() for part in name.split("::")]
    parts = [part for part in parts if part]
    if not parts:
        sys.exit(f"--deck {template!r} resolves to an empty deck name.")
    return "::".join(parts)


# ---------------------------------------------------------------- commands

def cmd_languages(data):
    langs = data.get("languages") or []
    if not langs:
        sys.exit("No 'languages' array found in this file.")
    print(f"{'CODE':<6}  {'DIR':<5}  LANGUAGE")
    print("-" * 40)
    rtl = 0
    for lang in sorted(langs, key=lambda x: x.get("label", "")):
        is_rtl = bool(lang.get("rtl"))
        rtl += is_rtl
        print(f"{lang.get('code',''):<6}  {'RTL' if is_rtl else 'LTR':<5}  {lang.get('label','')}")
    print(f"\n{len(langs)} languages, {rtl} right-to-left.")
    print("Use with --lang / --translation.")
    if rtl:
        print("RTL languages need their own note type with the field "
              "direction set to right-to-left.")


def cmd_list(data, lang):
    print(f"{'ID':<14} {'words':>6}  theme")
    print("-" * 60)
    for path_id, topic, parent in walk_topics(data["topics"]):
        n = word_count(topic, lang)
        indent = "  └ " if parent else ""
        print(f"{path_id:<14} {n:>6}  {indent}{topic_label(topic, lang)}")


def cmd_build(data, args):
    all_topics = list(walk_topics(data["topics"]))

    if args.topics:
        wanted = set(args.topics)
        selected = [
            (pid, t, p) for pid, t, p in all_topics
            if pid in wanted or t.get("id") in wanted
        ]

        found = {pid for pid, _, _ in selected} | {t.get("id") for _, t, _ in selected}
        for missing in wanted - found:
            print(f"warning: no theme matching '{missing}'", file=sys.stderr)
    else:
        selected = all_topics  # default: everything

    if args.exclude:
        drop = set(args.exclude)
        known = {pid for pid, _, _ in all_topics} | {t.get("id") for _, t, _ in all_topics}
        for missing in drop - known:
            print(f"warning: no theme matching '{missing}'", file=sys.stderr)

        def excluded(path_id, topic):
            # drop the theme itself, and anything nested beneath it
            if topic.get("id") in drop:
                return True
            parts = path_id.split(".")
            return any(".".join(parts[:i + 1]) in drop for i in range(len(parts)))

        before = len(selected)
        selected = [(p, t, par) for p, t, par in selected if not excluded(p, t)]
        print(f"Excluded {before - len(selected)} theme(s).", file=sys.stderr)

    if not selected:
        sys.exit("Nothing selected. Check the IDs against --list.")

    rows, seen = [], set()
    for path_id, topic, parent in selected:
        words = (topic.get("words") or {}).get(args.lang) or []
        others = (topic.get("words") or {}).get(args.translation) or []
        by_id = {w.get("id"): w for w in others}

        name = topic_label(topic, args.lang)
        tag = clean_tag(name)
        if parent:
            tag = f"{clean_tag(topic_label(parent, args.lang))}::{tag}"

        entries = list(words)
        if not args.no_theme_words:
            # the theme's own label is a vocabulary item too, with its own media
            own = (topic.get("labelTranslations") or {}).get(args.lang)
            if own:
                if not own.get("images"):
                    own = dict(own, images=topic.get("images") or [])
                entries.insert(0, own)
                other_own = (topic.get("labelTranslations") or {}).get(args.translation)
                if other_own:
                    by_id.setdefault(own.get("id"), other_own)

        for word in entries:
            wid = word.get("id")
            if not args.no_dedupe and wid in seen:
                continue
            seen.add(wid)

            front = word_text(word, not args.no_article, args.synonyms)
            if not front:
                continue

            translation = ""
            if by_id.get(wid):
                translation = word_text(by_id[wid], False, args.synonyms)

            rows.append([
                wid,
                front,
                image_html(word, args.size),
                audio_html(word) if not args.no_audio else "",
                translation,
                f"bildetema::{tag}",
            ])

    def scrub(value):
        """Fields must not contain tabs or newlines, which would break the row."""
        return str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ")

    # 'x' refuses to open a file that already exists, so a missed --force can't
    # clobber a deck even if the check in main() were somehow bypassed.
    mode = "w" if args.force else "x"
    with open(args.output, mode, encoding="utf-8", newline="\n") as fh:
        fh.write("#separator:tab\n")
        fh.write("#html:true\n")
        fh.write(f"#deck:{args.deck}\n")
        fh.write("#columns:WordId\tWord\tPicture\tAudio\tTranslation\ttags\n")
        fh.write("#tags column:6\n")
        for row in rows:
            fh.write("\t".join(scrub(cell) for cell in row) + "\n")

    with_img = sum(1 for r in rows if r[2])
    with_snd = sum(1 for r in rows if r[3])
    with_tr = sum(1 for r in rows if r[4])
    print(f"Wrote {len(rows)} cards to {args.output}")
    print(f"  {with_img} with an image, {with_snd} with audio, "
          f"{with_tr} with a translation")


# ---------------------------------------------------------------- entry

def main():
    p = argparse.ArgumentParser(description="Convert Bildetema data to an Anki CSV.")
    p.add_argument("database",
                   help="the Bildetema dump, e.g. bildetema-db.json.tar.gz "
                        "(.json / .json.gz / .tar / .tar.gz all work)")
    p.add_argument("--list", action="store_true", help="list themes and exit")
    p.add_argument("--languages", action="store_true",
                   help="list available language codes and exit")
    p.add_argument("--topics", nargs="+", default=[],
                   help="only these theme IDs (default: all themes)")
    p.add_argument("--exclude", nargs="+", default=[],
                   help="theme IDs to leave out")
    p.add_argument("-o", "--output", default="anki_cards.csv")
    p.add_argument("--lang", default=None,
                   help="language to learn (required; see --languages)")
    p.add_argument("--translation", default="eng", help="language for the back")
    p.add_argument("--deck", default=DEFAULT_DECK,
                   help="target deck; '{language}' is replaced with the language "
                        "name, '::' makes subdecks "
                        f"(default: {DEFAULT_DECK!r})")
    p.add_argument("--size", default="medium",
                   choices=["small", "medium", "large", "xlarge"])
    p.add_argument("--no-article", action="store_true",
                   help="omit en/ett before the noun")
    p.add_argument("--no-audio", action="store_true")
    p.add_argument("--no-theme-words", action="store_true",
                   help="skip the card for each theme name itself")
    p.add_argument("--synonyms", action="store_true",
                   help="include all labels, not just the first")
    p.add_argument("--no-dedupe", action="store_true",
                   help="keep words that appear in more than one theme")
    p.add_argument("-f", "--force", action="store_true",
                   help="overwrite the output file if it already exists")
    args = p.parse_args()

    # --lang is required for everything except --languages, which is how you
    # find out what to pass to it in the first place.
    if args.lang is None and not args.languages:
        p.error("--lang is required. Run with --languages to see the codes.")

    # Check before loading the dump, so you find out immediately rather
    # than after a build. --list and --languages write nothing, so they skip it.
    writes_a_file = not (args.list or args.languages)
    if writes_a_file and not args.force and os.path.exists(args.output):
        sys.exit(
            f"'{args.output}' already exists — not overwriting it.\n"
            f"\n"
            f"Pick another name with -o, or pass --force to replace this file.\n"
            f"There is no undo: --force discards the existing file entirely."
        )

    data = load_database(args.database)

    if args.languages:
        cmd_languages(data)
        return

    codes = {lang.get("code") for lang in (data.get("languages") or [])}

    # A bad --lang cannot be guessed at, so stop instead of writing a CSV with
    # zero cards in it.
    if codes and args.lang not in codes:
        sys.exit(f"No language '{args.lang}'. Run --languages to see the codes.")

    # An unrecognized --translation would silently leave every back blank, so
    # fall back to English rather than producing a deck of half-cards.
    if codes and args.translation not in codes:
        if "eng" in codes:
            print(f"warning: no language '{args.translation}'; falling back to "
                  "English for the translation. Run --languages to see the codes.",
                  file=sys.stderr)
            args.translation = "eng"
        else:
            print(f"warning: no language '{args.translation}'; the Translation "
                  "column will be empty.", file=sys.stderr)

    args.deck = resolve_deck(args.deck, language_label(data, args.lang))

    if args.list:
        cmd_list(data, args.lang)
    else:
        cmd_build(data, args)


if __name__ == "__main__":
    main()
