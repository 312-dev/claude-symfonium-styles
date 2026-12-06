#!/usr/bin/env python3
"""Unpack, repack and check Symfonium style files (Symfonium 16).

A style export nests JSON inside JSON strings up to three deep, which makes it unreadable and
unsafe to edit by hand. `unpack` expands every layer into one plain JSON tree; `pack` folds the
tree back into the exact layering the app imports.

  symstyle.py unpack  style.json  style.unpacked.json
  symstyle.py pack    style.unpacked.json  style.json [--name NAME] [--new-id]
  symstyle.py check   style.json
  symstyle.py wrap    body.json  style.json --type application|nowplaying --name NAME
  symstyle.py keys    style.json            list every preference key per bucket

In an unpacked tree a value that was a JSON string in the original is stored as
{"__json__": <decoded value>}; `pack` turns each such wrapper back into a string. Leave the
wrappers in place and edit inside them.

`wrap` takes a bare style body ({"i":{},"a":{},"d":{}}, packed or unpacked) and adds the envelope.
"""
import argparse
import base64
import json
import sys
import uuid

WRAP = "__json__"
APP_VERSION = "16.0.0"
BUCKETS = {"application": ("i", "a", "d"), "nowplaying": ("i",)}
NOW_PLAYING_KEY = "now.playing.page.configuration"


def expand(v):
    if isinstance(v, str):
        s = v.strip()
        if len(s) > 1 and s[0] in "{[" and s[-1] in "}]":
            try:
                return {WRAP: expand(json.loads(s))}
            except ValueError:
                return v
        return v
    if isinstance(v, dict):
        return {k: expand(x) for k, x in v.items()}
    if isinstance(v, list):
        return [expand(x) for x in v]
    return v


def fold(v):
    if isinstance(v, dict):
        if set(v) == {WRAP}:
            return json.dumps(fold(v[WRAP]), separators=(",", ":"), ensure_ascii=False)
        return {k: fold(x) for k, x in v.items()}
    if isinstance(v, list):
        return [fold(x) for x in v]
    return v


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(obj, path, pretty):
    with open(path, "w", encoding="utf-8") as f:
        if pretty:
            json.dump(obj, f, indent=1, ensure_ascii=False)
        else:
            json.dump(obj, f, separators=(",", ":"), ensure_ascii=False)


def kind_of(doc):
    """Mirror the app's own type detection order."""
    if isinstance(doc.get("schemes"), dict):
        return "color_theme"
    style = doc.get("style")
    if isinstance(style, str):
        try:
            body = json.loads(style)
        except ValueError:
            return None
        t = (doc.get("type") or "").strip().lower() or None
        if t in (None, "application") and all(isinstance(body.get(b), dict) for b in "iad"):
            return "application"
        if t == "nowplaying" and isinstance(body.get("i"), dict):
            return "nowplaying"
    return None


def check(path):
    doc = load(path)
    problems, notes = [], []
    kind = kind_of(doc)
    if kind is None:
        if all(isinstance(doc.get(b), dict) for b in "iad") or isinstance(doc.get("i"), dict):
            problems.append("bare style body without an envelope: run `wrap` before importing")
        else:
            problems.append("not recognised as a color theme, application style or now playing style")
        return kind, problems, notes
    if kind == "color_theme":
        for mode in ("light", "dark"):
            if not isinstance(doc["schemes"].get(mode), dict):
                problems.append(f"schemes.{mode} missing")
        return kind, problems, notes
    body = json.loads(doc["style"])
    for bucket in BUCKETS[kind]:
        for key, val in body[bucket].items():
            if isinstance(val, str) and val[:1] in ("{", "["):
                try:
                    json.loads(val)
                except ValueError as e:
                    problems.append(f"{bucket}/{key}: nested JSON does not parse ({e})")
            elif isinstance(val, (dict, list)):
                problems.append(f"{bucket}/{key}: must be a JSON string, found a raw {type(val).__name__}")
    i = body["i"]
    if NOW_PLAYING_KEY not in i:
        notes.append(f"i/{NOW_PLAYING_KEY} absent")
    if i.get("home.icon") == "custom":
        ci = body.get("ci")
        if not ci:
            problems.append('home.icon is "custom" but the style carries no "ci" image')
        else:
            try:
                raw = base64.urlsafe_b64decode(ci + "=" * (-len(ci) % 4))
                if raw[:8] != b"\x89PNG\r\n\x1a\n":
                    notes.append("ci decodes but is not a PNG")
            except ValueError:
                problems.append("ci is not URL-safe base64")
    pack = i.get("active.icon.pack.id")
    if pack:
        notes.append(f"depends on icon pack {pack} being installed")
    if not isinstance(doc.get("appVersion"), str):
        notes.append("appVersion missing")
    return kind, problems, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("unpack"); p.add_argument("src"); p.add_argument("dst")
    p = sub.add_parser("pack"); p.add_argument("src"); p.add_argument("dst")
    p.add_argument("--name"); p.add_argument("--new-id", action="store_true")
    p = sub.add_parser("check"); p.add_argument("src")
    p = sub.add_parser("keys"); p.add_argument("src")
    p = sub.add_parser("wrap"); p.add_argument("src"); p.add_argument("dst")
    p.add_argument("--type", required=True, choices=sorted(BUCKETS)); p.add_argument("--name", required=True)
    a = ap.parse_args()

    if a.cmd == "unpack":
        dump(expand(load(a.src)), a.dst, pretty=True)
    elif a.cmd == "pack":
        doc = fold(load(a.src))
        if a.name:
            doc["name"] = a.name
        if a.new_id and "id" in doc:
            doc["id"] = str(uuid.uuid4())
        dump(doc, a.dst, pretty=False)
    elif a.cmd == "wrap":
        body = fold(load(a.src))
        missing = [b for b in BUCKETS[a.type] if not isinstance(body.get(b), dict)]
        if missing:
            sys.exit(f"body lacks bucket(s) {missing} required for type {a.type}")
        doc = {"name": a.name, "type": a.type, "id": str(uuid.uuid4()), "imported": True,
               "version": 1, "appVersion": APP_VERSION,
               "style": json.dumps(body, separators=(",", ":"), ensure_ascii=False)}
        dump(doc, a.dst, pretty=False)
    elif a.cmd == "keys":
        doc = load(a.src)
        body = json.loads(doc["style"]) if isinstance(doc.get("style"), str) else doc
        for bucket, val in body.items():
            if isinstance(val, dict):
                for key in val:
                    print(f"{bucket}\t{key}")
            else:
                print(f"{bucket}\t<{type(val).__name__}, {len(val)} chars>")
    elif a.cmd == "check":
        kind, problems, notes = check(a.src)
        print(f"type: {kind}")
        for n in notes:
            print(f"note: {n}")
        for pr in problems:
            print(f"PROBLEM: {pr}")
        sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
