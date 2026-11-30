#!/usr/bin/env python3
"""
Fold the inventory and the crt.sh measurement into a single readable report.

Input  : data/ca_inventory.json, data/ct_volume.json
Output : reports/summary.md

Nothing here computes new facts. Every number comes from the two JSON files, and every
count links back to its crt.sh evidence URL, so the report can be checked by hand.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def fmt(n: int | None) -> str:
    return "—" if n is None else f"{n:,}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", default="data/ca_inventory.json")
    ap.add_argument("--volume", default="data/ct_volume.json")
    ap.add_argument("--out", default="../reports/summary.md")
    args = ap.parse_args()

    inv = load(Path(args.inventory))
    vol = load(Path(args.volume))
    if not inv:
        raise SystemExit("no inventory: run ca_inventory.py first")

    cas = inv.get("cas", [])
    affected = [c for c in cas if c.get("affected")]
    measured = vol.get("cas", {})
    ok = {k: v for k, v in measured.items() if v.get("status") == "ok"}
    unresolved = {k: v for k, v in measured.items() if v.get("status") != "ok"}
    total_unexpired = sum(v.get("unexpired_total", 0) for v in ok.values())
    total_expired = sum(v.get("expired_certs", 0) for v in ok.values())
    counts = inv.get("counts", {})

    lines = [
        "# First-snapshot summary",
        "",
        f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC} from "
        f"`{inv.get('source', '?')}` (bundle `{(inv.get('bundle_sha256') or '')[:16]}…`).",
        "",
        "## What curl trusts",
        "",
        f"- {fmt(counts.get('total_unique'))} unique CA certificates "
        f"({counts.get('roots', 0)} roots, {counts.get('intermediates', 0)} intermediates)",
        f"- RSA-2048 or smaller: **{fmt(counts.get('rsa_affected'))}**",
        f"- RSA key sizes: {counts.get('rsa_key_size_distribution')}",
        f"- EC certificates: {fmt(counts.get('ec'))}",
        "",
        "## What is still valid behind the RSA ≤2048 CAs",
        "",
        f"- CAs measured: **{len(ok)}/{len(affected)}**"
        + (f" (+{len(unresolved)} unresolved)" if unresolved else ""),
        f"- Unexpired certificates directly issued by measured CAs: **{total_unexpired:,}**",
        f"- Expired certificates behind the same CAs (excluded from the headline): {total_expired:,}",
        "",
        "> Direct issuance only. A root that signs 40 intermediates and no leaves reports 40,",
        "> even if those intermediates sign millions of leaves. Treat the total as a lower bound.",
        "",
        "| CA | key | crt.sh CA | unexpired | expired | total |",
        "|----|-----|-----------|----------:|--------:|------:|",
    ]
    for sha, v in sorted(ok.items(), key=lambda kv: kv[1].get("unexpired_total", 0), reverse=True):
        caid = v.get("caid")
        name = v.get("subject", "?").replace("|", "\\|")
        lines.append(
            f"| {name} | {v.get('key_algorithm')}-{v.get('key_bits')} | "
            f"[{caid}](https://crt.sh/?caid={caid}) | {fmt(v.get('unexpired_certs'))} | "
            f"{fmt(v.get('expired_certs'))} | {fmt(v.get('total_certs'))} |"
        )

    pending = [c for c in affected if c["sha256"] not in measured]
    if pending:
        lines += ["", f"### Not yet measured ({len(pending)})", ""]
        lines += [f"- {c['subject']}" for c in pending]

    if unresolved:
        lines += ["", f"### Unresolved ({len(unresolved)})", ""]
        for v in unresolved.values():
            err = (v.get("error") or v.get("status") or "?").splitlines()[0][:120]
            lines.append(f"- {v.get('subject', '?')} — {err}")

    lines += [
        "",
        "Per-CA detail with evidence URLs: [ct_volume.md](ct_volume.md).",
        "Method and limits: [METHODOLOGY.md](../METHODOLOGY.md).",
        "",
    ]

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines))
    print(f"wrote {out}")
    print(f"measured {len(ok)}/{len(affected)} · {total_unexpired:,} unexpired certs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
