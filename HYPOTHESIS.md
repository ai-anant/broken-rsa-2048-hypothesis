# Hypothesis

The experiment is only useful if it can fail. Each claim below has a stated
prediction, the measurement that tests it, and the observation that would falsify it.

The premise: **assume RSA-2048 signatures are forgeable.** No other primitive is
broken. What is reachable to an attacker who can mint signatures with any 2048-bit
RSA key?

## Context for the premise

The hypothesis is not a reaction to a factoring result. It is a stress test of the
infrastructure we have, prompted by three documents that all say "move" without saying
what is at stake:

- [CIRG's assessment of Anthropic's lattice findings](https://cirg.org/statements/1/)
  (30 Nov 2026) — the new quantum attack is asymptotic and *galactic* in cost at
  standardised parameters; no classical improvement; migration confirmed, standards not
  broken.
- [The NSA advisory](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)
  (Dec 2026) — accelerate to PQC immediately, before "outdated systems can be exploited".
- [Valsorda's reading of it](https://words.filippo.io/nsa-advisory/) (2 Dec 2026) —
  256-bit EC likely weaker than believed, RSA/P-384 possibly an interim, ML-DSA/ML-KEM
  the destination.

If the EC reading is correct, the answer to "what should I migrate to" is not
"Ed25519" — which is why the recommendations in this repository separate *removing
1024-bit keys and SHA-1* (uncontroversial) from *choosing the replacement curve* (open).
The unmeasured surfaces are listed in [surface/SURFACE.md](surface/SURFACE.md) §2.

---

## H1 — A non-trivial share of trusted CAs use RSA ≤2048

**Claim.** Between 10% and 30% of the distinct certificates in curl's CA bundle have
an RSA public key of 2048 bits or fewer.

**Measurement.** `ca-analysis/ca_inventory.py`, counting distinct certificates
(deduplicated by SHA-256) in `https://curl.se/ca/cacert.pem`.

**Falsified if.** The share is below 5% or above 50%.

**Why we expect this.** Mozilla's root program has accepted 2048-bit RSA roots for
two decades. New roots are 4096-bit RSA or P-384, but old roots stay in the store
until they are removed. The bundle is a snapshot of history, not of current practice.

---

## H2 — Those CAs still have unexpired certificates in circulation

**Claim.** RSA ≤2048 CAs collectively have thousands of unexpired certificates whose
signature chain depends on them.

**Measurement.** `ca-analysis/ct_volume.py` against Certificate Transparency
(crt.sh), counting only unexpired certificates per CA.

**Falsified if.** The total unexpired count behind measured RSA ≤2048 CAs is under
1,000, or if most measured CAs return zero.

**Why we expect this.** A root that was cross-signed or that still runs an active
sub-CA keeps issuing. Expiry cleans up old leaves but not the intermediates.

---

## H3 — Exposure is concentrated in the intermediate layer

**Claim.** For any given root, the number of unexpired certificates directly issued
by the root is much smaller than the number reachable through its intermediates.

**Measurement.** Roots sign intermediates, intermediates sign leaves, so for every
measured root `ct_volume.py` also walks one level down: crt.sh lists the CA's **Child
CAs**, and each child's unexpired count is added. `subtree = direct + Σ(children)`.

**Falsified if.** The subtree/direct ratio is close to 1 — i.e. roots sign leaves
themselves, or their children issue at the same rate as the root.

**Why it matters.** It changes remediation: rotating a root is a decade-long program;
rotating an intermediate is a 90-day one. If the risk lives in intermediates, the fix
is cheaper than it looks.

**Status.** Measured, one level deep. Amazon Root CA 1 signs 40 certificates directly;
its child Amazon RSA 2048 M01 alone carries 6.6M unexpired certificates — a ratio of
~165,000:1. Depth-2 (sub-CAs below an intermediate) is not walked, so every subtree
figure is a lower bound.

---

## H4 — The same weakness is present outside the CA system

**Claim.** RSA ≤2048 is still common in deployed SSH keys, JWT/OIDC signing keys and
live TLS chains, at rates high enough to matter for anyone rotating credentials.

**Measurement.** `credential-audit/*` against whatever keys, tokens and hosts the
operator supplies.

**Falsified if.** Audits of real estates find essentially no RSA ≤2048 material, or
find it only in explicitly legacy systems already scheduled for removal.

**Why we expect this.** SSH defaults to RSA for compatibility with old clients. JWT
libraries default to RS256. DNSSEC's root KSK is RSA-2048 by design. All of them
encourage 2048-bit keys because that is the smallest size every verifier accepts.

**Status — measured (2026-11-30).** Same weakness, different systems:

- DNSSEC: root KSK and ZSK both `RSASHA256-2048`; 12/23 zones RSA ≤2048; eight TLDs
  still on RSA-1024 ZSKs.
- DKIM: 19/19 discovered records at RSA ≤2048 (11 of them RSA-1024).
- OIDC: 9/12 readable issuers sign with RSA-2048.
- TLS: 114/193 reachable top-300 hosts carry RSA-2048 somewhere in the chain.

H4 is confirmed for every surface measured so far. What remains unknown is the size of
the unmeasured surfaces in [surface/SURFACE.md](surface/SURFACE.md) §2 — code
signing, firmware, VPN, smart cards, document signing.

---

## What would change the conclusion

- A CRQC timeline measured in decades, not years: then H1–H4 are true but not urgent.
- A standardised migration to ML-DSA / SLH-DSA with hybrid certificates deployed at
  the root and intermediate layers: then the counts fall below the falsification
  thresholds on their own.
- Evidence that clients reject RSA-2048 chains already: then the "unexpired" metric
  overstates reachability, and the count should be further filtered by client policy.

## Scoring

Every report states, per CA and per credential, one of:

| verdict | meaning |
|---------|---------|
| `critical` | broken today, independent of the hypothesis (DSA-1024, SHA-1, alg=none) |
| `high` | forgeable if RSA-2048 falls |
| `medium` | depends on configuration or on data we could not obtain |
| `low` | hygiene issue that compounds the above |
| `ok` | survives the hypothesis |
