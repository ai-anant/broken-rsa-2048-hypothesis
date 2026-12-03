#!/usr/bin/env python3
"""Fail if the built site has an internal link that does not resolve to a file."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else "site/dist")
    if not d.is_dir():
        print(f"no build directory at {d}", file=sys.stderr)
        return 2
    names = {p.name for p in d.iterdir()}
    broken = []
    for p in sorted(d.glob("*.html")):
        for attr in re.findall(r'(?:href|src)="([^"]+)"', p.read_text()):
            if attr.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = attr.split("#")[0].split("?")[0]
            if target and target not in names:
                broken.append(f"{p.name}: {attr}")
    pages = len(list(d.glob("*.html")))
    if broken:
        print("broken internal links:")
        for b in broken:
            print("  " + b)
        return 1
    print(f"ok: {pages} pages, no broken internal links")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
