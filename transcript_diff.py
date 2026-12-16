#!/usr/bin/env python3
"""Offline structural diff for UTF-8 Chinese/Mandarin–Taiwanese transcripts."""
# SPDX-License-Identifier: MIT
from __future__ import annotations

import argparse
from collections import Counter
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import unicodedata

NEG = re.compile(r"不得|不能|不要|沒有|未曾|無法|毋通|袂當|未必|無|毋|袂|沒|不|未|勿")
NUM = re.compile(r"[+-]?[0-9]+(?:[.,:/-][0-9]+)*(?:[%％])?|[零〇一二兩三四五六七八九十百千萬億]+")
PUNCT = str.maketrans("", "", "，。！？、；「」『』《》〈〉…!?;“”‘’")
MAX_BYTES = 2_000_000
MAX_LINES = 2000


def normalized(text: str) -> str:
    return "".join(unicodedata.normalize("NFKC", text.translate(PUNCT)).split())


def tokens(pattern, lines):
    return tuple(
        token for _, text in lines
        for token in pattern.findall(unicodedata.normalize("NFKC", text))
    )


def lines(text):
    result = [(i, s) for i, s in enumerate(text.splitlines(), 1) if s.strip()]
    if len(result) > MAX_LINES:
        raise ValueError(f"最多 {MAX_LINES} 個非空白行，請先分段。")
    return result


def line_span(block):
    return [block[0][0], block[-1][0]] if block else None


def compare(reference, revision, show_text=False):
    old, new = lines(reference), lines(revision)
    a, b = ([normalized(s) for _, s in group] for group in (old, new))
    ca, cb = Counter(a), Counter(b)
    report = []
    for kind, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if kind == "equal":
            continue
        src, dst = old[i:j], new[k:l]
        flags = []
        if tokens(NEG, src) != tokens(NEG, dst):
            flags.append("negation_review")
        if tokens(NUM, src) != tokens(NUM, dst):
            flags.append("number_review")
        if any(max(ca[s], cb[s]) > 1 and ca[s] != cb[s] for s in set(a[i:j] + b[k:l])):
            flags.append("repeat_count_review")
        row = dict(kind=kind, reference_lines=line_span(src), revision_lines=line_span(dst),
                   reference_count=len(src), revision_count=len(dst), flags=flags)
        if show_text:
            row["reference_text"] = [s for _, s in src]
            row["revision_text"] = [s for _, s in dst]
        report.append(row)
    return dict(reference_line_count=len(old), revision_line_count=len(new), differences=report)


def read_text(path):
    with Path(path).open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"檔案最多 {MAX_BYTES} bytes，請先分段。")
    return data.decode("utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description="離線比對兩份 UTF-8 純文字逐字稿；一行一句或一段。")
    parser.add_argument("reference", help="原始文字")
    parser.add_argument("revision", help="修訂文字")
    parser.add_argument("--show-text", action="store_true", help="在本機報告中附原文與修訂文字")
    args = parser.parse_args()
    try:
        result = compare(read_text(args.reference), read_text(args.revision), args.show_text)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"無法比對：{exc}\n")
    # ASCII JSON works even if a terminal's active code page is not UTF-8.
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
