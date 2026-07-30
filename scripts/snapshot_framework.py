#!/usr/bin/env python3
"""Create an immutable metadata snapshot of an evaluation framework file."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    target = args.target.expanduser().resolve()
    if not target.is_file():
        parser.error(f"target not found: {target}")

    raw = target.read_bytes()
    text = raw.decode("utf-8")
    headings = [
        {"level": len(match.group(1)), "title": match.group(2).strip(), "line": index}
        for index, line in enumerate(text.splitlines(), start=1)
        if (match := re.match(r"^(#{1,6})\s+(.+?)\s*$", line))
    ]
    dimension_signals = [
        {"line": index, "text": line.strip()}
        for index, line in enumerate(text.splitlines(), start=1)
        if re.search(r"维度|dimension|rubric|评分|权重|weight|评委|judge|validation", line, re.I)
    ][:200]
    snapshot = {
        "schema": "framework_snapshot_v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "path": str(target),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
        "lines": len(text.splitlines()),
        "headings": headings,
        "dimension_signals": dimension_signals,
    }
    serialized = json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n"
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(serialized, encoding="utf-8")
    print(serialized, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
