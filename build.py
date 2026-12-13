#!/usr/bin/env python3
"""Bundle words.md into words.js so index.html works offline (opened as a file).

Run this after editing words.md:  python3 build.py
"""
import hashlib
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent
SEP = re.compile(r"\s+[—–=-]\s+|\t")


def main():
    text = re.sub(r"<!--.*?-->", "", (ROOT / "words.md").read_text(encoding="utf-8"), flags=re.S)
    words, topic, seen, skipped = [], "", set(), []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("# "):
            continue
        if line.startswith("## "):
            topic = line[3:].strip()
            continue
        line = re.sub(r"^[-*]\s+|^\d+\.\s+", "", line)          # tolerate list bullets
        line, _, note = line.partition(" | ")
        parts = SEP.split(line, maxsplit=1)
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            skipped.append(f"  line {n}: {raw}")
            continue
        es, en = parts[0].strip(), parts[1].strip()
        key = unicodedata.normalize("NFC", es).lower()
        if key in seen:
            continue
        seen.add(key)
        words.append({"id": hashlib.sha1(key.encode()).hexdigest()[:12], "es": es, "en": en,
                      "note": note.strip(), "topic": topic})
    (ROOT / "words.js").write_text("window.WORDS = " + json.dumps(words, ensure_ascii=False, indent=1) + ";\n",
                                   encoding="utf-8")
    print(f"words.js: {len(words)} words")
    if skipped:
        print("Skipped lines with no 'español — English' separator:\n" + "\n".join(skipped))


if __name__ == "__main__":
    main()
