#!/usr/bin/env python3
"""Validate a locked-narration cut sheet.

Checks, in order: verbatim rebuild, pause-aware timeline continuity, legal pause
values, shot_id monotonicity, and subtitle presence. Exit code 1 means findings;
2 means the input could not be parsed. Never repairs the source text.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PAUSE_SECONDS = {"none": 0.0, "breath": 0.2, "beat": 0.5, "hold": 1.0}
EPS = 1e-6


def check(data: dict, strict_timeline: bool = True) -> list[str]:
    errors: list[str] = []
    original = data.get("original")
    segments = data.get("segments")
    if not isinstance(original, str) or not original:
        errors.append("missing non-empty 'original'")
    if not isinstance(segments, list) or not segments:
        errors.append("missing non-empty 'segments'")
    if errors:
        return errors

    # 1. verbatim rebuild - the non-negotiable rule
    rebuilt = "".join(str(s.get("text", "")) for s in segments)
    if rebuilt != original:
        limit = min(len(rebuilt), len(original))
        pos = next((i for i in range(limit) if rebuilt[i] != original[i]), limit)
        errors.append(
            "verbatim mismatch at char %d: rebuilt=%r original=%r"
            % (pos, rebuilt[pos:pos + 12], original[pos:pos + 12])
        )

    prev_end = None
    prev_expected_start = None
    prev_shot = None
    for idx, seg in enumerate(segments, 1):
        if not isinstance(seg, dict):
            errors.append("segment %d: not an object" % idx)
            continue
        start, end = seg.get("start_s"), seg.get("end_s")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            errors.append("segment %d: start_s/end_s must be numbers" % idx)
            continue
        if end <= start:
            errors.append("segment %d: end_s <= start_s" % idx)
        if strict_timeline and prev_expected_start is not None:
            if abs(start - prev_expected_start) > EPS:
                errors.append(
                    "segment %d: timeline breaks; expected start %.3f (prev end %.3f + pause), got %.3f"
                    % (idx, prev_expected_start, prev_end, start)
                )
        elif prev_end is not None and start < prev_end - EPS:
            errors.append("segment %d: overlaps previous segment" % idx)
        pause = seg.get("pause", "none")
        if pause not in PAUSE_SECONDS:
            errors.append("segment %d: illegal pause %r (allowed: %s)"
                          % (idx, pause, ", ".join(sorted(PAUSE_SECONDS))))
            pause = "none"
        prev_end = end
        prev_expected_start = end + PAUSE_SECONDS[pause]
        shot = seg.get("shot_id")
        if not shot:
            errors.append("segment %d: missing shot_id" % idx)
        elif prev_shot is not None and str(shot) < str(prev_shot):
            errors.append("segment %d: shot_id goes backwards (%s -> %s)"
                          % (idx, prev_shot, shot))
        else:
            prev_shot = str(shot)
        if not seg.get("subtitle"):
            errors.append("segment %d: missing subtitle" % idx)

    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("package", type=Path, help="JSON with 'original' and 'segments'")
    ap.add_argument("--no-timeline", action="store_true",
                    help="skip pause-aware continuity check")
    args = ap.parse_args(argv)
    try:
        data = json.loads(args.package.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL: cannot read package: %s" % exc)
        return 2
    errors = check(data, strict_timeline=not args.no_timeline)
    n = len(data.get("segments", [])) if isinstance(data.get("segments"), list) else 0
    if errors:
        for e in errors:
            print("FAIL: " + e)
        print("Narration check: %d segment(s), %d finding(s). Source text was NOT modified."
              % (n, len(errors)))
        return 1
    print("OK: %d segment(s); verbatim rebuild matches, timeline, pauses and shot order valid."
          % n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
