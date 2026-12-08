#!/usr/bin/env python3
"""Scan a directory for leftover occurrences of an old project name, in every case form.

Usage:
    python scan_leftovers.py DIR --old "fast sock" [--new "Samvad"]
                             [--allow SUBSTRING ...] [--skip-dir NAME ...]
                             [--max-file-mb 2]

The old name is split into words, so "FastSock", "fast-sock", "fast_sock" and
"fast sock" all give the same words. Forms searched:
    UPPER_SNAKE FAST_SOCK   snake fast_sock   kebab fast-sock   camel fastSock
    Pascal FastSock         UPPER_FLAT FASTSOCK   flat fastsock (any case)
    spaced "fast sock" (any case)
Code-style forms are matched case-sensitively. Flat and spaced forms ignore case.
Matches are not limited to whole words, so compound identifiers such as
FastSockServer are found.

Skipped: .git, node_modules, __pycache__, .venv, venv, plus --skip-dir names,
binary files (NUL byte in the first 8 KB) and files above --max-file-mb.

Hits whose path contains an --allow substring are listed as allowed and do not
count against the score. Use --allow for the migration note and changelog.

Score: percent of scanned text files that have no counted hit.
Exit code is always 0. This is a report, not a gate.
"""
import argparse
import os
import re
import sys

DEFAULT_SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv"}
CASE_SENSITIVE = {"UPPER_SNAKE", "snake", "kebab", "camel", "Pascal", "UPPER_FLAT"}


def split_words(name):
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name.strip())
    spaced = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", spaced)
    return [w.lower() for w in re.split(r"[\s_\-]+", spaced) if w]


def forms(words):
    """Return an ordered dict of variant name -> form string for the given words."""
    if not words:
        return {}
    return {
        "UPPER_SNAKE": "_".join(w.upper() for w in words),
        "snake": "_".join(words),
        "kebab": "-".join(words),
        "camel": words[0] + "".join(w.capitalize() for w in words[1:]),
        "Pascal": "".join(w.capitalize() for w in words),
        "UPPER_FLAT": "".join(words).upper(),
        "flat": "".join(words),
        "spaced": " ".join(words),
    }


def unique_forms(form_map):
    """Drop variants that spell the same text. Case-sensitive forms compare exactly."""
    seen, out = set(), {}
    for label, form in form_map.items():
        key = form if label in CASE_SENSITIVE else form.lower()
        if key in seen:
            continue
        seen.add(key)
        out[label] = form
    return out


def is_text(path, max_bytes):
    try:
        if os.path.getsize(path) > max_bytes:
            return False
        with open(path, "rb") as handle:
            return b"\x00" not in handle.read(8192)
    except OSError:
        return False


def build_patterns(old_forms):
    patterns = []
    for label, form in old_forms.items():
        flags = 0 if label in CASE_SENSITIVE else re.IGNORECASE
        patterns.append((label, form, re.compile(re.escape(form), flags)))
    return patterns


def scan_line(line, patterns, taken):
    hits = []
    for label, form, regex in patterns:
        for match in regex.finditer(line):
            span = match.span()
            if any(span[0] < end and start < span[1] for start, end in taken):
                continue
            taken.append(span)
            hits.append((label, match.group(0), span))
    return hits


def main():
    parser = argparse.ArgumentParser(description="Find leftover old-name occurrences in all case forms.")
    parser.add_argument("directory")
    parser.add_argument("--old", required=True, help="old project name, any case or separator")
    parser.add_argument("--new", default=None, help="new project name, for the replacement column")
    parser.add_argument("--allow", action="append", default=[], help="path substring whose hits are allowed")
    parser.add_argument("--skip-dir", action="append", default=[], help="extra directory name to skip")
    parser.add_argument("--max-file-mb", type=float, default=2.0)
    args = parser.parse_args()

    words = split_words(args.old)
    old_forms = unique_forms(forms(words))
    new_forms = forms(split_words(args.new)) if args.new else {}
    patterns = build_patterns(old_forms)
    skip = DEFAULT_SKIP_DIRS | set(args.skip_dir)
    max_bytes = int(args.max_file_mb * 1024 * 1024)
    root = os.path.abspath(args.directory)
    if not os.path.isdir(root):
        print(f"Not a directory: {root}")
        return

    print(f"Old name words: {words}")
    print("Forms searched:")
    for label, form in old_forms.items():
        target = f" -> {new_forms[label]}" if label in new_forms else ""
        print(f"  {label:<11} {form}{target}")
    print()

    scanned, dirty = 0, set()
    counted, allowed = [], []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            if not is_text(full, max_bytes):
                continue
            scanned += 1
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            try:
                with open(full, encoding="utf-8", errors="replace") as handle:
                    lines = handle.read().splitlines()
            except OSError:
                continue
            is_allowed = any(sub in rel for sub in args.allow)
            for lineno, line in enumerate(lines, start=1):
                taken = []
                for label, text, _ in scan_line(line, patterns, taken):
                    replacement = new_forms.get(label, "(no --new given)")
                    entry = (rel, lineno, label, text, replacement, line.strip()[:120])
                    if is_allowed:
                        allowed.append(entry)
                    else:
                        counted.append(entry)
                        dirty.add(rel)

    for rel, lineno, label, text, replacement, snippet in counted:
        print(f"{rel}:{lineno}: [{label}] '{text}' -> {replacement}")
        print(f"    {snippet}")
    if allowed:
        print()
        print(f"Allowed hits (not scored): {len(allowed)}")
        for rel, lineno, label, text, _, _ in allowed[:50]:
            print(f"  {rel}:{lineno}: [{label}] '{text}'")

    print()
    by_label = {}
    for entry in counted:
        by_label[entry[2]] = by_label.get(entry[2], 0) + 1
    print(f"Files scanned: {scanned}  files with old-name hits: {len(dirty)}  hits: {len(counted)}")
    if by_label:
        print("By form: " + ", ".join(f"{k}={v}" for k, v in sorted(by_label.items())))
    score = round(100 * (scanned - len(dirty)) / scanned) if scanned else 100
    print(f"Score: {score}/100 (clean files over scanned files)")


if __name__ == "__main__":
    main()
