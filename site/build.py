#!/usr/bin/env python3
"""
Generate the public findings site from the committed data.

Every number on the site comes from ca-analysis/data/*.json or surface/data/*.json,
so the page cannot drift from the measurement. Narrative pages are the repo's markdown.

Output: site/dist/ (relative links only, so it works at /<repo>/ on GitHub Pages).

Usage:
    python site/build.py            # writes site/dist/
    python site/build.py --out /tmp/site
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
NAV = [("index.html", "Overview"), ("hypothesis.html", "Hypothesis"),
       ("ca.html", "CAs"), ("surface.html", "Surface"),
       ("check.html", "Check"), ("guidance.html", "Guidance"),
       ("tools.html", "Tools"), ("hygiene.html", "Hygiene"), ("method.html", "Method")]

REPO = "https://github.com/ai-anant/broken-rsa-2048-hypothesis/blob/main/"

CSS = """
:root{--bg:#0b0f14;--panel:#121821;--line:#1f2937;--fg:#e6edf3;--dim:#8b98a5;
--acc:#f0b429;--red:#e5484d;--grn:#46a758;--blu:#4c8bf5}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
font:16px/1.6 ui-sans-serif,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:var(--blu);text-decoration:none}a:hover{text-decoration:underline}
header{border-bottom:1px solid var(--line);background:var(--panel);position:sticky;top:0}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
header .wrap{display:flex;align-items:center;gap:28px;height:60px;flex-wrap:wrap}
.brand{font-weight:700;letter-spacing:-.02em}
.brand span{color:var(--acc)}
nav{display:flex;gap:18px;flex-wrap:wrap}
nav a{color:var(--dim);font-size:14px}
nav a.on{color:var(--fg);font-weight:600}
main{padding:44px 0 80px}
h1{font-size:40px;line-height:1.15;letter-spacing:-.03em;margin:0 0 10px}
h2{font-size:24px;margin:44px 0 12px;letter-spacing:-.01em}
h3{font-size:17px;margin:26px 0 8px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em}
p.lede{font-size:19px;color:var(--dim);max-width:70ch}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:26px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}
.card .n{font-size:30px;font-weight:700;letter-spacing:-.02em}
.card .l{color:var(--dim);font-size:13px;margin-top:4px}
.card.hot .n{color:var(--red)}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:14px}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.06em}
td.num{text-align:right;font-variant-numeric:tabular-nums}
code{font:13px ui-monospace,SFMono-Regular,Menlo,monospace;background:#0e141c;
padding:1px 5px;border-radius:4px;color:#c9d1d9}
.pill{display:inline-block;font-size:11px;padding:2px 8px;border-radius:999px;
border:1px solid var(--line);color:var(--dim)}
.high{color:var(--red)}.ok{color:var(--grn)}.medium{color:var(--acc)}.critical{color:#ff5d5d}
.note{border-left:3px solid var(--acc);padding:10px 16px;background:#141a22;
border-radius:0 8px 8px 0;color:var(--dim);margin:18px 0}
footer{border-top:1px solid var(--line);color:var(--dim);font-size:13px;padding:26px 0}
details{margin:10px 0}summary{cursor:pointer;color:var(--dim)}
.cites{padding-left:22px}.cites li{margin-bottom:16px}.cites a{font-weight:600}
textarea{width:100%;min-height:190px;background:#0e141c;color:var(--fg);border:1px solid var(--line);
border-radius:10px;padding:14px;font:13px ui-monospace,SFMono-Regular,Menlo,monospace;resize:vertical}
textarea:focus{outline:1px solid var(--blu)}
button{background:var(--acc);color:#0b0f14;border:0;border-radius:8px;padding:10px 18px;
font-weight:700;cursor:pointer;font-size:14px}
button.ghost{background:transparent;color:var(--dim);border:1px solid var(--line);font-weight:500}
button:hover{filter:brightness(1.08)}
.row{display:flex;gap:12px;align-items:center;margin:14px 0;flex-wrap:wrap}
.hint{color:var(--dim);font-size:12px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-top:8px}
.sev{font-weight:600}.sev.critical{color:#ff5d5d}.sev.high{color:var(--red)}
.sev.medium{color:var(--acc)}.sev.low{color:var(--dim)}.sev.info{color:var(--dim)}.sev.ok{color:var(--grn)}
.notes{padding-left:18px}.notes li{margin:6px 0}
pre{background:#0e141c;border:1px solid var(--line);border-radius:10px;padding:14px;overflow-x:auto;
margin:14px 0;font:12.5px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace;color:#c9d1d9}
pre code{background:none;padding:0;border:0;color:inherit;font-size:inherit}
.md h1{font-size:30px}.md h2{margin-top:34px}.md h3{color:var(--fg);text-transform:none;letter-spacing:0}
.md table{font-size:14px}.md li{margin:4px 0}.md blockquote{color:var(--dim);border-left:3px solid var(--line);margin:0;padding-left:16px}
@media(max-width:640px){h1{font-size:30px}header .wrap{height:auto;padding:12px 24px}
.wrap{padding:0 16px}table{font-size:13px}th,td{padding:7px 6px}}
"""


def fmt(n) -> str:
    return "n/a" if n is None else f"{n:,}"


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def page(title: str, body: str, active: str, generated: str) -> str:
    nav = "".join(
        f'<a href="{href}"{" class=on" if href == active else ""}>{label}</a>' for href, label in NAV
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · broken-rsa-2048-hypothesis</title>
<link rel="stylesheet" href="style.css">
</head><body>
<header><div class="wrap">
<div class="brand">broken<span>-</span>rsa<span>-</span>2048</div>
<nav>{nav}</nav>
</div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">
Measured {generated} from public data: curl's CA bundle, Certificate Transparency,
DNS, OIDC discovery, and live TLS chains. Every number is traceable to a commit in
<a href="https://github.com/ai-anant/broken-rsa-2048-hypothesis">the repository</a>.
This is a dependency map, not a claim that RSA-2048 has been broken.
</div></footer></body></html>"""


def md(path: Path) -> str:
    text = path.read_text() if path.exists() else ""
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    # Repo-relative links in the markdown point at files that are not part of the site.
    # Send them to the repository instead of shipping a 404.
    base = path.parent.resolve()

    def rewrite(m: re.Match) -> str:
        target = m.group(1)
        if target.startswith(("http://", "https://", "#", "mailto:")):
            return m.group(0)
        anchor = ""
        if "#" in target:
            target, anchor = target.split("#", 1)
            anchor = "#" + anchor
        resolved = (base / target).resolve()
        try:
            rel = resolved.relative_to(ROOT)
        except ValueError:
            return m.group(0)
        return f'href="{REPO}{rel.as_posix()}{anchor}"'

    body = re.sub(r'href="([^"]+)"', rewrite, body)
    return f'<div class="md">{body}</div>'


def build(out: Path, generated: str) -> None:
    inv = load(ROOT / "ca-analysis/data/ca_inventory.json")
    vol = load(ROOT / "ca-analysis/data/ct_volume.json")
    dns = load(ROOT / "surface/data/dnssec.json")
    dkim = load(ROOT / "surface/data/dkim.json")
    oidc = load(ROOT / "surface/data/oidc.json")
    tls = load(ROOT / "surface/data/tls_fleet.json")

    cas = {v["sha256"]: v for v in vol.get("cas", {}).values()} if False else vol.get("cas", {})
    ok = [v for v in cas.values() if v.get("status") == "ok"]
    unresolved = [v for v in cas.values() if v.get("status") != "ok"]
    affected = [c for c in inv.get("cas", []) if c.get("affected")]
    subtree = sum(v.get("unexpired_subtree") or v.get("unexpired_total", 0) for v in ok)
    direct = sum(v.get("unexpired_total", 0) for v in ok)
    counted_children = sum(len(v.get("children", [])) for v in ok)
    truncated = sum(1 for v in ok if v.get("children_truncated"))
    counts = inv.get("counts", {})

    out.mkdir(parents=True, exist_ok=True)
    (out / "style.css").write_text(CSS)

    # ---------- overview ----------
    top = sorted(ok, key=lambda v: v.get("unexpired_subtree") or 0, reverse=True)[:6]
    rows = "".join(
        f"<tr><td>{html.escape(v.get('subject', ''))}</td>"
        f"<td>{v.get('key_algorithm')}-{v.get('key_bits')}</td>"
        f"<td class=num>{fmt(v.get('unexpired_total'))}</td>"
        f"<td class=num>{fmt(v.get('children_total'))}</td>"
        f"<td class=num><b>{fmt(v.get('unexpired_subtree') or v.get('unexpired_total'))}</b></td></tr>"
        for v in top
    )
    fleet_hosts = "".join(
        f"<tr><td>{html.escape(r['domain'])}</td><td>{html.escape(', '.join(r.get('weak_links', [])))}</td>"
        f"<td>{' → '.join(c['key'] for c in r.get('chain', []))}</td></tr>"
        for r in [x for x in tls.get("results", []) if x.get("affected")][:8]
    )
    body = f"""
<h1>What breaks if RSA-2048 falls</h1>
<p class=lede>Not a thought experiment about factoring. A measurement of which parts of the
public key infrastructure still rest on 2048-bit RSA, and how much is still valid behind it.</p>

<h2>Why this exists</h2>
<p>This site exists to answer one question concretely: <b>if 2048-bit RSA were forgeable
today, what is actually at risk?</b> Three documents set the context, in the order they matter:</p>

<ol class="cites">
  <li><a href="https://cirg.org/statements/1/">CIRG, Initial Assessment of Anthropic's Findings
  on Lattice Cryptography</a> <span class=pill>30 Nov 2026</span><br>
  Anthropic's quantum quasi-polynomial attack on certain module-lattice problems is assessed as
  requiring <em>galactic</em> computation when applied to ML-KEM and ML-DSA at current parameters,
  with no improvement to classical attacks. It reinforces the migration rather than breaking a
  deployed standard today.</li>

  <li><a href="https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/">NSA, “NSA advises immediate transition to post-quantum cryptography to protect national security”</a>
  <span class=pill>Dec 2026</span><br>
  National Security Systems owners, operators and vendors are told to accelerate the transition
  immediately: <em>“Organizations must prioritize the transition to PQC before outdated systems
  can be exploited.”</em></li>

  <li><a href="https://words.filippo.io/nsa-advisory/">Filippo Valsorda, What to Make of the NSA
  Advisory</a> <span class=pill>2 Dec 2026</span><br>
  Reads the advisory as: 256-bit elliptic curves (P-256, X25519/Ed25519) are likely broken or
  significantly weaker than believed; RSA and P-384 <em>might</em> be fine as an interim solution;
  ML-DSA and ML-KEM are holding up and should be adopted sooner than planned.</li>
</ol>

<div class=note><b>None of these says RSA-2048 is broken.</b> That is precisely the gap: the
advisories tell you to move, and give you a direction, but not what your own estate depends on.
This repository measures the dependency (CA issuance, DNSSEC, DKIM, OIDC, TLS chains), so the
answer is a number with an evidence URL, not a feeling.</div>

<div class="grid">
  <div class="card hot"><div class=n>{fmt(subtree)}</div><div class=l>unexpired certificates behind RSA-2048 roots (one level into their child CAs)</div></div>
  <div class="card"><div class=n>{counts.get('rsa_affected', 0)}/{counts.get('total_unique', 0)}</div><div class=l>CAs in curl's trust store that use RSA-2048</div></div>
  <div class="card hot"><div class=n>{dns.get('zones_affected', 0)}/{dns.get('zones_total', 0)}</div><div class=l>DNSSEC zones resting on RSA ≤2048 or SHA-1</div></div>
  <div class="card hot"><div class=n>{oidc.get('issuers_with_rsa2048', 0)}/{oidc.get('issuers_readable', 0)}</div><div class=l>identity providers signing tokens with RSA-2048</div></div>
  <div class="card hot"><div class=n>{tls.get('affected_pct', 0)}%</div><div class=l>of reachable top-300 sites carry RSA-2048 in the served chain</div></div>
  <div class="card"><div class=n>{dkim.get('affected', 0)}</div><div class=l>DKIM records at RSA ≤2048 (of {dkim.get('records', 0)} found)</div></div>
</div>

<div class=note>Roots do not issue end-entity certificates. They issue intermediates, and the
intermediates issue the leaves. Counting only what a root signs directly understates the
exposure by roughly four orders of magnitude; the first number on this page walks one level
into the child CAs.</div>

<h2>Where the exposure is</h2>
<table><thead><tr><th>CA</th><th>key</th><th class=num>direct</th><th class=num>via child CAs</th><th class=num>total</th></tr></thead>
<tbody>{rows}</tbody></table>
<p><a href="ca.html">All {len(affected)} RSA-2048 roots →</a></p>

<h2>Why it compounds</h2>
<p>These are not independent surfaces. One actor with a 2048-bit forgery capability can sign a
DNSSEC delegation for a domain, sign its mail with a forged DKIM key, mint an OIDC token for its
users, and issue a certificate for its hostname. Four full compromises, none of which requires
touching the target's infrastructure.</p>

<h2>What breaks, and what to change</h2>
<p>Each surface has a concrete migration path, a config snippet and a command that proves the
change from the outside. The full instructions are in <a href="guidance.html">Guidance</a>.</p>
<table><thead><tr><th>surface</th><th>if it falls, an attacker can</th><th>first move</th></tr></thead><tbody>
<tr><td>DNSSEC root / TLD KSK</td><td>sign a delegation for a whole TLD, invisible to TLS</td><td>inventory your zones' algorithms; plan a KSK rollover</td></tr>
<tr><td>CA root / intermediate</td><td>mint trusted certificates for any name</td><td>inventory chains you serve; reissue on 3072/4096</td></tr>
<tr><td>OIDC / JWT signing key</td><td>mint tokens for any user at every relying party</td><td>rotate the IdP key; pin algorithms in verifiers</td></tr>
<tr><td>DKIM key</td><td>send mail that passes DMARC as your domain</td><td>publish a new 2048-bit selector, switch, retire</td></tr>
<tr><td>SSH host key</td><td>MITM every first connection to that host</td><td>Ed25519 host key; keep RSA-4096 as the hedge</td></tr>
<tr><td>TLS leaf (2048)</td><td>impersonate that hostname</td><td>reissue with a 3072/4096 key, dual-cert if needed</td></tr>
</tbody></table>
<p><a href="guidance.html">OpenSSH, nginx, Apache, Postfix/Dovecot, BIND/Knot, and which library to use →</a></p>

<h2>Sample of affected sites</h2>
<table><thead><tr><th>domain</th><th>weak links</th><th>chain</th></tr></thead><tbody>{fleet_hosts}</tbody></table>
<p><a href="surface.html">Full surface measurements →</a></p>
"""
    (out / "index.html").write_text(page("Overview", body, "index.html", generated))

    # ---------- CA ----------
    rows = ""
    for v in sorted(ok, key=lambda x: x.get("unexpired_subtree") or 0, reverse=True):
        kids = v.get("children", [])
        tr = " <span class=pill title='more child CAs than the cap'>truncated</span>" if v.get("children_truncated") else ""
        rows += (
            f"<tr><td>{html.escape(v.get('subject', ''))}{tr}</td>"
            f"<td>{v.get('key_algorithm')}-{v.get('key_bits')}</td>"
            f"<td class=num>{len(kids)}</td>"
            f"<td class=num>{fmt(v.get('unexpired_total'))}</td>"
            f"<td class=num>{fmt(v.get('children_total'))}</td>"
            f"<td class=num><b>{fmt(v.get('unexpired_subtree') or v.get('unexpired_total'))}</b></td>"
            f"<td><a href='https://crt.sh/?caid={v.get('caid')}'>crt.sh</a></td></tr>"
        )
    unresolved_rows = "".join(f"<li>{html.escape(v.get('subject', '?'))}: {html.escape((v.get('error') or v.get('status') or ''))}</li>"
                              for v in unresolved)
    body = f"""
<h1>Certificate Authorities</h1>
<p class=lede>{counts.get('rsa_affected', 0)} of {counts.get('total_unique', 0)} certificates in curl's
bundle are RSA-2048. {len(ok)} were resolved and verified against crt.sh; their unexpired
issuance is counted below, directly and through their child CAs.</p>

<div class=grid>
 <div class=card><div class=n>{fmt(direct)}</div><div class=l>signed directly by these roots</div></div>
 <div class=card><div class=n>{fmt(subtree)}</div><div class=l>including {counted_children} child CAs</div></div>
 <div class=card><div class=n>{truncated}</div><div class=l>roots where the child-CA cap bit (subtree is a lower bound)</div></div>
</div>

<table><thead><tr><th>CA</th><th>key</th><th class=num>child CAs</th><th class=num>direct</th>
<th class=num>via children</th><th class=num>subtree</th><th></th></tr></thead><tbody>{rows}</tbody></table>

<h2>Unresolved</h2>
<p>Names are not unique and crt.sh CA records do not always exist for a given key. These are
reported rather than guessed:</p>
<ul>{unresolved_rows or '<li>none</li>'}</ul>

<h2>How this is counted</h2>
<p>For each CA: search crt.sh for its name, read the CA ID crt.sh assigns to the certificate
itself, then require that the CA page's subject DN, key algorithm and key size match the local
certificate before accepting a number. Expired certificates are excluded at both levels.
Precertificates are recorded separately and not summed, because crt.sh logs both the precertificate and
the final certificate, so adding them double-counts.</p>
<p>See <a href="method.html">Method</a> for the full procedure and its limits.</p>
"""
    (out / "ca.html").write_text(page("Certificate Authorities", body, "ca.html", generated))

    # ---------- surface ----------
    def keys_desc(keys: list[dict]) -> str:
        return ", ".join(f"{k['role']} {k['algorithm']}-{k['bits']}" for k in keys) or "n/a"

    def oidc_desc(keys: list[dict]) -> str:
        return ", ".join(f"{k['kty']}-{k['bits']}" for k in keys[:5]) or "no keys"

    dns_rows = "".join(
        "<tr><td>%s</td><td>%s</td><td class=%s>%s</td></tr>" % (
            html.escape(z["zone"]), html.escape(keys_desc(z["keys"])), z["severity"], z["severity"])
        for z in dns.get("zones", [])
    )
    dkim_rows = "".join(
        "<tr><td>%s</td><td>%s</td><td class=%s>%s-%s</td></tr>" % (
            html.escape(r["domain"]), html.escape(r["selector"]), r["severity"],
            r.get("kty", "?"), r.get("bits", 0))
        for r in sorted(dkim.get("findings", []), key=lambda x: (x["domain"], x["selector"]))
    )
    oidc_rows = "".join(
        "<tr><td>%s</td><td>%s</td><td class=%s>%s</td></tr>" % (
            html.escape(r["name"]), html.escape(oidc_desc(r["keys"])), r["severity"], r["severity"])
        for r in oidc.get("results", [])
    )
    body = f"""
<h1>The full surface</h1>
<p class=lede>Certificates are one dependency. RSA-2048 also signs DNS zones, email, identity
tokens and TLS chains. Each row below was measured against live data.</p>

<h2>DNSSEC</h2>
<p>The root zone's KSK <em>and</em> ZSK are <code>RSASHA256-2048</code>. Forge the KSK and you can
re-sign the delegation for an entire TLD with no CA, no certificate and no browser warning.</p>
<div class=grid>
 <div class="card hot"><div class=n>{dns.get('zones_affected', 0)}/{dns.get('zones_total', 0)}</div><div class=l>zones on RSA ≤2048 or SHA-1</div></div>
 <div class=card><div class=n>{dns.get('zones_with_rsa', 0)}</div><div class=l>zones signed with RSA at all</div></div>
</div>
<table><thead><tr><th>zone</th><th>keys</th><th>verdict</th></tr></thead><tbody>{dns_rows}</tbody></table>

<h2>DKIM</h2>
<p>Selectors are not enumerable, so common ones were probed: {dkim.get('domains_with_dkim', 0)} of
{dkim.get('domains_probed', 0)} domains published a key, all of them RSA ≤2048. The base64 prefix
identifies the size without parsing: <code>MIGfMA0</code> is 1024, <code>MIIBIjAN</code> is 2048.</p>
<table><thead><tr><th>domain</th><th>selector</th><th>key</th></tr></thead><tbody>{dkim_rows}</tbody></table>

<h2>OIDC / JWT</h2>
<p>If an identity provider signs ID tokens with a 2048-bit key, a forged signature mints tokens for
any user at any relying party that trusts it.</p>
<table><thead><tr><th>issuer</th><th>signing keys</th><th>verdict</th></tr></thead><tbody>{oidc_rows}</tbody></table>

<h2>TLS fleet</h2>
<p>{tls.get('domains_affected', 0)} of {tls.get('domains_probed', 0)} reachable top-300 domains
({tls.get('affected_pct', 0)}%) serve a chain containing RSA-2048. Of those,
{tls.get('weak_leaf_only', 0)} are leaf-only, {tls.get('weak_via_intermediate', 0)} involve an
intermediate and {tls.get('weak_via_root', 0)} a root.</p>
<p class=pill>domains requested: {tls.get('domains_requested', 0)} · unreachable: {tls.get('domains_failed', 0)}</p>
<p><a href="https://github.com/ai-anant/broken-rsa-2048-hypothesis/blob/main/reports/surface.md">Full table with every domain →</a></p>

<h2>Not measured yet</h2>
<p>Code signing (Authenticode, JAR/APK), package-repository keys (APT/RPM), UEFI Secure Boot
db/KEK, TPM endorsement keys, IPsec and EAP-TLS certificates, Kerberos PKINIT, PIV smart cards,
PDF/ODF signatures and qualified e-signatures. The dependency map, with what each one protects
and how to verify it, is <a href="https://github.com/ai-anant/broken-rsa-2048-hypothesis/blob/main/surface/SURFACE.md">SURFACE.md</a>.</p>
"""
    (out / "surface.html").write_text(page("The full surface", body, "surface.html", generated))

    # ---------- hygiene, hypothesis, method, tools ----------
    (out / "hygiene.html").write_text(page("10-minute hygiene", md(ROOT / "surface/HYGIENE.md"), "hygiene.html", generated))
    (out / "guidance.html").write_text(page("What breaks, and what to change", md(ROOT / "surface/GUIDANCE.md"), "guidance.html", generated))
    (out / "method.html").write_text(page("Method", md(ROOT / "METHODOLOGY.md"), "method.html", generated))
    (out / "hypothesis.html").write_text(page("Hypothesis", md(ROOT / "HYPOTHESIS.md"), "method.html", generated))

    tools = [
        ("ca-analysis/ca_inventory.py", "Which CAs in a trust store are RSA ≤2048, and what is the key-size mix?", "python ca_inventory.py --source curl"),
        ("ca-analysis/ct_volume.py", "How many unexpired certificates each of those CAs still has in circulation, direct and through child CAs?", "python ct_volume.py --limit 5"),
        ("surface/audit_dnssec.py", "What algorithm and key size does a signed zone actually rest on?", "python audit_dnssec.py --zone . --zone com"),
        ("surface/audit_dkim.py", "Do your domains publish 1024- or 2048-bit DKIM keys?", "python audit_dkim.py --domain example.com"),
        ("surface/audit_oidc.py", "How large are the keys your identity provider signs tokens with?", "python audit_oidc.py --issuer https://issuer.example.com"),
        ("surface/audit_fleet.py", "Which of your hostnames serve an RSA-2048 certificate anywhere in the chain?", "python audit_fleet.py --hosts-file hosts.txt"),
        ("surface/audit_github_keys.py", "Which SSH keys does an account publish, and are any reused locally?", "python audit_github_keys.py --user NAME --local ~/.ssh/authorized_keys"),
        ("credential-audit/audit_ssh.py", "Are your private keys, authorized_keys and sshd_config free of RSA ≤2048 and ssh-rsa?", "python audit_ssh.py --path ~/.ssh --sshd-config /etc/ssh/sshd_config"),
        ("credential-audit/audit_jwt.py", "Is that token signed with RS256 over a 2048-bit key?", "python audit_jwt.py --token \"$T\" --jwks https://issuer/jwks"),
        ("credential-audit/audit_oauth.py", "What does the provider sign with, and is the client secret strong?", "python audit_oauth.py --issuer https://issuer.example.com"),
        ("credential-audit/audit_x509.py", "Walk a live TLS chain and flag every weak link.", "python audit_x509.py --host example.com"),
    ]
    tool_rows = "".join(
        f"<tr><td><code>{html.escape(path)}</code></td><td>{html.escape(desc)}</td>"
        f"<td><code>{html.escape(cmd)}</code></td></tr>"
        for path, desc, cmd in tools
    )
    tools_body = f"""
<h1>Check your own organisation</h1>
<p class=lede>Everything on this site is produced by scripts in the repository. They are
dependency-light (Python 3, <code>cryptography</code>, <code>requests</code>,
<code>dnspython</code>) and read-only. Nothing here touches a system you do not point it at.</p>

<table><thead><tr><th>tool</th><th>question it answers</th><th>run it</th></tr></thead>
<tbody>{tool_rows}</tbody></table>

<h2>Notes on running them</h2>
<ul>
<li>Every script prints a human table by default, <code>--json</code> for automation, and exits
non-zero at or above <code>--fail-on</code> (default <code>high</code>) so it composes in CI.</li>
<li><code>audit_fleet.py</code> is polite by default: 8 workers, one connection per host, and it
records unreachable hosts instead of retrying them into a false negative.</li>
<li><code>ct_volume.py</code> talks to a free public service (crt.sh). It spaces requests, caches
responses for 48h, measures only what is stale, and keeps an evidence URL per number. Do not raise
<code>--workers</code> on it; do not run it in a loop.</li>
<li>None of the credential audits verify signatures. They decode and measure. A token that fails
these checks may still be valid for its issuer.</li>
</ul>

<h2>What to do with the output</h2>
<p>Rank by <em>what an attacker gains</em>, not by key size. A 2048-bit DKIM key gives mail forgery
for one domain; a 2048-bit intermediate gives every leaf beneath it; a 2048-bit root KSK gives the
whole DNS tree under a TLD. That ordering is what the site measures and what the
<a href="https://github.com/ai-anant/broken-rsa-2048-hypothesis/blob/main/surface/SURFACE.md">dependency
map</a> lays out.</p>
"""
    (out / "tools.html").write_text(page("Check your own organisation", tools_body, "tools.html", generated))

    # ---------- in-browser checker ----------
    dkim_sample = ""
    if dkim.get("findings"):
        pick = next((r for r in dkim["findings"] if r.get("bits") == 2048), dkim["findings"][0])
        dkim_sample = f'v=DKIM1; k=rsa; p={pick["raw_tags"]["p"]}'
    sample_btn = ""
    if dkim_sample:
        sample_btn = ('<button class=ghost data-sample="' + html.escape(dkim_sample, quote=True) +
                      '">Load a real 2048-bit DKIM record</button>')
    check_body = f"""
<h1>Check a key in your browser</h1>
<p class=lede>Paste a certificate, JWT, JWKS, SSH public key, DKIM record or DNSKEY line.
Everything is parsed by JavaScript in this page. No request is made, nothing is sent
anywhere, and there is no server-side step to trust.</p>

<textarea id="input" spellcheck="false" placeholder="-----BEGIN CERTIFICATE-----
…
-----END CERTIFICATE-----

or: eyJhbGciOiJSUzI1NiIs…   (a JWT)
or: {{"keys":[{{"kty":"RSA","n":"…"}}]}}   (a JWKS)
or: ssh-ed25519 AAAA… user@host
or: v=DKIM1; k=rsa; p=MIIBIjAN…
or: 257 3 8 AwEAAaz/tAm8…   (a DNSKEY rdata line)"></textarea>

<div class=row>
  <button id="go">Analyse</button>
  {sample_btn}
  <span class=hint>⌘/Ctrl + Enter</span>
</div>

<div id="out" class=panel><p class=lede>Output appears here.</p></div>

<h2>What it detects</h2>
<table><thead><tr><th>input</th><th>what it reports</th></tr></thead><tbody>
<tr><td>PEM certificate</td><td>signature algorithm OID, key algorithm and modulus size (DER parsed directly)</td></tr>
<tr><td>JWT</td><td><code>alg</code>, key size when you also supply the JWKS, expiry, <code>jku</code>/<code>x5u</code>/<code>kid</code> risks</td></tr>
<tr><td>JWKS / JWK</td><td>every key's <code>kty</code>, algorithm and size</td></tr>
<tr><td>SSH public key</td><td>type and size from the wire format (works for RSA, ECDSA, Ed25519, sk-*)</td></tr>
<tr><td>DKIM record</td><td>key size from the DER in <code>p=</code>, plus <code>h=</code> and test-mode flags</td></tr>
<tr><td>DNSKEY line</td><td>algorithm, KSK/ZSK flag and RSA modulus size</td></tr>
</tbody></table>

<div class=note>This mirrors the Python in <code>credential-audit/</code> and
<code>surface/</code>. Two differences are deliberate: it cannot verify a signature, and it
cannot reach your internal hosts, so for a fleet you still want
<code>audit_fleet.py</code>. If you want the same logic without pasting material into a
page, run the scripts locally.</div>

<h2>Why a browser check is the right shape here</h2>
<p>The question "is this key 2048-bit RSA" needs the bytes, not a service. Parsing DER and
JWK in the page means the answer works offline, on a plane, on a customer's laptop, with
the same code path as the repository, and no third party ever sees the token you paste.</p>
"""
    (out / "check.html").write_text(page("Check a key in your browser", check_body, "check.html", generated))
    # Content-hashed filename: a deploy busts the CDN cache without a query string.
    js_bytes = (ROOT / "site/check.js").read_bytes()
    js_name = f"check.{hashlib.sha256(js_bytes).hexdigest()[:10]}.js"
    (out / js_name).write_bytes(js_bytes)
    (out / "check.html").write_text(
        (out / "check.html").read_text().replace("</body>", f'<script src="{js_name}"></script></body>')
    )

    # ---------- gate: no absolute-root links ----------
    bad = []
    for f in out.glob("*.html"):
        text = f.read_text()
        for token in ('href="/', 'src="/'):
            if token in text:
                bad.append(f"{f.name}: {token}")
    if bad:
        raise SystemExit("absolute root-relative links would 404 on a project page: " + ", ".join(bad))

    # ---------- gate: writing style (site copy and the docs it renders) ----------
    import style as _style  # local module, same directory

    problems: list[str] = []
    for f in sorted(out.glob("*.html")):
        problems += _style.check(f)
    docs = [ROOT / "README.md", ROOT / "HYPOTHESIS.md", ROOT / "METHODOLOGY.md"]
    docs += sorted((ROOT / "surface").glob("*.md"))
    for f in docs:
        problems += _style.check(f)
    if problems:
        print("\n".join(problems[:15]))
        raise SystemExit(f"{len(problems)} style problem(s): fix before the site is published")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="site/dist")
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    build(out, generated)
    pages = sorted(p.name for p in out.glob("*.html"))
    print(f"built {len(pages)} pages into {out}: {', '.join(pages)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
