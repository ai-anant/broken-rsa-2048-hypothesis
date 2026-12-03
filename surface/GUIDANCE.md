# Guidance: what breaks, and what to change

The measurements say where RSA-2048 still sits. This page is the other half: for each
piece of software, **what an attacker gains when that key falls**, the configuration that
removes the dependency, and the command that proves the change took effect.

Two rules before the details:

- **Migrate the key, not the protocol.** A 4096-bit RSA key over TLS 1.3 is fine; a
  2048-bit one is the exposure. Turning off TLS 1.2 does nothing about it.
- **Do not trust a config you have not verified from the outside.** Every section below
  ends with a command that talks to the running service.

> Version note (Dec 2026): the NSA advisory read by Valsorda points at 256-bit elliptic
> curves as the weaker link, not RSA. Where that matters, each section says what the
> hedge looks like — usually "keep an RSA-4096 path while you add ML-DSA/ML-KEM", not
> "swap everything to Ed25519".

---

## Priority order

Rank by what the attacker gains, not by how easy the fix is.

| # | surface | if it falls, attacker can | fix cost |
|---|---------|---------------------------|----------|
| 1 | DNSSEC root/TLD KSK | sign a delegation for a whole TLD, invisible to TLS | years (protocol + registry) |
| 2 | CA root / intermediate | mint trusted certificates for any name | months–years (CA + trust store) |
| 3 | OIDC/JWT signing key | mint tokens for any user at every relying party | days–weeks (IdP rotation) |
| 4 | DKIM key | send mail that passes DMARC as your domain | hours (DNS record) |
| 5 | SSH host key | MITM every *first* connection to that host | hours (new host key) |
| 6 | Code-signing key | sign malware as you; bypass SmartScreen/driver policy | weeks (HSM + reissue) |
| 7 | TLS leaf (2048) | impersonate that hostname | hours (reissue with 3072/4096) |

---

## OpenSSH

**What breaks.** An RSA-2048 **host** key lets an attacker impersonate the server to
anyone connecting for the first time (or after `known_hosts` is cleared). An RSA-2048
**user** key lets them log in wherever that key is authorised. Neither is mitigated by
`known_hosts`: it pins what you already saw, it does not detect a forged key you have
not seen.

**Fix.** Stop using 2048-bit RSA for authentication, and stop accepting SHA-1 signatures.
Note the two are different switches: `ssh-rsa` is the SHA-1 scheme, `rsa-sha2-256/512`
are the SHA-2 schemes over the same key type. Disable the first; a 4096-bit key using the
second is still acceptable.

```sshconfig
# /etc/ssh/sshd_config
HostKey                 /etc/ssh/ssh_host_ed25519_key
HostKey                 /etc/ssh/ssh_host_rsa4096_key     # hedge: keep a strong RSA path

HostKeyAlgorithms       ssh-ed25519,rsa-sha2-512,rsa-sha2-256
PubkeyAcceptedAlgorithms ssh-ed25519,rsa-sha2-512,rsa-sha2-256
KexAlgorithms           mlkem768x25519-sha256,sntrup761x25519-sha512,curve25519-sha256
Ciphers                 chacha20-poly1305@openssh.com,aes256-gcm@openssh.com,aes128-gcm@openssh.com
MACs                    hmac-sha2-512-etm@openssh.com,hmac-sha2-256-etm@openssh.com
```

Generate the host key once (never overwrite an existing one without a plan):

```bash
ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N "" -C "host-ed25519"
# optional hedge, survives the EC question
ssh-keygen -t rsa -b 4096 -f /etc/ssh/ssh_host_rsa4096_key -N "" -C "host-rsa4096"
```

Client side, so you fail closed rather than fall back:

```sshconfig
# ~/.ssh/config
Host *
    HostKeyAlgorithms      ssh-ed25519,rsa-sha2-512,rsa-sha2-256
    PubkeyAcceptedAlgorithms ssh-ed25519,rsa-sha2-512
    KexAlgorithms          mlkem768x25519-sha256,curve25519-sha256
```

**Verify.**

```bash
sshd -T | grep -Ei "hostkeyalgorithms|pubkeyaccepted|kexalgorithms"
ssh -Q kex | grep -i mlkem                 # client supports the hybrid
ssh -o HostKeyAlgorithms=ssh-rsa host true # must fail, not warn
nmap --script ssh2-enum-algos -p 22 host   # what the server actually offers
```

**Order of operations** matters: add the new host key and algorithms *before* removing
the old ones, or you lock yourself out of hosts you manage with an RSA key.

---

## nginx + OpenSSL

**What breaks.** The certificate and every certificate above it in the chain. A forged
RSA-2048 intermediate is indistinguishable from the real one to any client that does not
pin.

```nginx
# RSA and ECDSA side by side — the hedge, and the compatibility path
ssl_certificate     /etc/ssl/rsa/fullchain4096.pem;
ssl_certificate_key /etc/ssl/rsa/privkey4096.pem;
ssl_certificate     /etc/ssl/ec/fullchain.pem;        # optional second pair
ssl_certificate_key /etc/ssl/ec/privkey.pem;

ssl_protocols             TLSv1.2 TLSv1.3;
ssl_prefer_server_ciphers off;                        # let the client order TLS 1.3

# TLS 1.2: no static RSA key exchange, no CBC, no SHA-1
ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:
             ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:
             ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256';

# Post-quantum key agreement (needs nginx >= 1.19.4 built against OpenSSL 3.5+)
ssl_conf_command Groups X25519MLKEM768:X25519:P-256;

ssl_stapling on;
ssl_stapling_verify on;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

**Notes.** `ssl_ecdh_curve` is the older spelling of the same knob and only takes one
curve — prefer `ssl_conf_command Groups`. The `Groups` name must exist in the OpenSSL
build; check with `openssl list -tls-groups`.

**Verify.**

```bash
nginx -t
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | grep -E "Protocol|Cipher|Server Temp Key|Negotiated TLS1.3 group"
openssl s_client -connect example.com:443 -servername example.com -cipher 'kRSA' </dev/null  # must fail
```

---

## Apache httpd + OpenSSL

```apache
SSLProtocol             -all +TLSv1.2 +TLSv1.3
SSLCipherSuite          ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305
SSLHonorCipherOrder     off

# 2.4.59+ with OpenSSL 3.5
SSLOpenSSLConfCmd       Groups X25519MLKEM768:X25519:P-256
SSLOpenSSLConfCmd       Curves X25519:P-256:P-384

# two certificate pairs (2.4.59+): RSA and ECDSA served side by side
SSLCertificateFile      /etc/ssl/rsa/fullchain4096.pem
SSLCertificateKeyFile   /etc/ssl/rsa/privkey4096.pem
SSLCertificateFile      /etc/ssl/ec/fullchain.pem
SSLCertificateKeyFile   /etc/ssl/ec/privkey.pem

SSLUseStapling          on
```

**Verify.**

```bash
apachectl configtest
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | grep -E "Protocol|Cipher"
```

---

## Mail: Postfix, Dovecot, DKIM

**What breaks.** DKIM first: a forged signature over a message you did not send, accepted
by every verifier that trusts your published key, and DMARC alignment passed. SMTP TLS
certificates matter less — opportunistic TLS — but a forged MTA certificate enables a
targeted downgrade.

**Postfix (SMTP TLS).**

```ini
smtpd_tls_security_level      = may
smtpd_tls_protocols           = >=TLSv1.2
smtpd_tls_mandatory_protocols = >=TLSv1.2
smtpd_tls_cert_file           = /etc/ssl/mail/fullchain4096.pem
smtpd_tls_key_file            = /etc/ssl/mail/privkey4096.pem
smtpd_tls_mandatory_ciphers   = high
smtp_tls_security_level       = may
smtp_tls_mandatory_protocols  = >=TLSv1.2
```

**Dovecot (IMAP/POP).**

```ini
ssl = required
ssl_min_protocol   = TLSv1.2
ssl_prefer_server_ciphers = no
ssl_cert = </etc/ssl/mail/fullchain4096.pem
ssl_key  = </etc/ssl/mail/privkey4096.pem
```

**DKIM (OpenDKIM).** Generate 2048 or 4096, publish as a *new selector*, switch the
signer, keep the old selector published for at least a week:

```bash
opendkim-genkey -b 2048 -s s2 -d example.com -D /etc/dkimkeys
# publish s2._domainkey.example.com TXT from /etc/dkimkeys/s2.txt
opendkim-testkey -d example.com -s s2 -vv   # must print "key OK"
```

If your MTA and verifiers support it, publish Ed25519 as well
(`ed25519._domainkey`) — but see the EC caveat above before you make it the only path.

**Verify.**

```bash
openssl s_client -starttls smtp -connect mx.example.com:25 </dev/null 2>/dev/null | grep -E "Protocol|Cipher"
dig +short TXT s2._domainkey.example.com
```

---

## DNS: BIND and Knot (DNSSEC)

**What breaks.** Your zone's signatures, and — at the root — everyone's delegation. A
forged KSK at the apex lets an attacker replace the DS record for a TLD, and every
validating resolver then believes a zone they never signed. Your own ZSK decides whether
*your* zone can be forged; several TLDs still run RSA-1024 ZSKs.

**BIND 9.18+.**

```conf
dnssec-policy "rsa4096" {
    keys {
        ksk key-directory lifetime unlimited algorithm rsasha256 4096;
        zsk key-directory lifetime P30D     algorithm rsasha256 2048;
    };
};
zone "example.com" {
    type primary;
    file "/var/lib/bind/db.example.com";
    dnssec-policy "rsa4096";
    inline-signing yes;
};
```

The built-in `default` policy uses ECDSA P-256. If you accept the EC reading, prefer an
explicit `rsasha256 4096` policy as the interim and plan ML-DSA once your signer and
validators support it. Rollover is pre-publish → switch → retire, never a hard swap:

```bash
rndc dnssec -checkds -key <keyid> published example.com   # after the DS is in the parent
rndc dnssec -rollover -key <keyid> example.com            # only when the old key is safe to retire
```

**Knot DNS.**

```yaml
policy:
  - id: rsasha4096
    ksk:
      - algorithm: RSASHA256
        ksk-size: 4096
    zsk:
      - algorithm: RSASHA256
        zsk-size: 2048
zone:
  - domain: example.com
    dnssec-signing: on
    dnssec-policy: rsasha4096
```

**Verify.**

```bash
dig +dnssec +multi DNSKEY example.com @localhost
delv @127.0.0.1 example.com A +rtrace      # chain of trust, key by key
dnssec-verify -o example.com db.example.com.signed
```

---

## Libraries and languages

Pick the library by the primitive it gives you, not by the language you like. As of
December 2026 the ML-KEM/ML-DSA support looks like this — verify against the version you
actually run, because this list ages fast.

| stack | use | gives you | note |
|-------|-----|-----------|------|
| C / general | **OpenSSL 3.5+** | ML-KEM, ML-DSA, SLH-DSA, `X25519MLKEM768` group | `openssl list -kem-algorithms`, `-signature-algorithms` |
| C / TLS | **BoringSSL / aws-lc** | `X25519MLKEM768` by default in Chrome's stack | used by Chrome, AWS-LC |
| Rust | **rustls** + `aws-lc-rs` | hybrid KEX in the default provider | `ring` provider lags on PQ |
| Go | **Go 1.24+** | `crypto/mlkem`; `X25519MLKEM768` in the TLS client's default curves | server side opt-in via `CurvePreferences` |
| Java | **JDK 24/25** | ML-KEM (JEP 496), ML-DSA (JEP 497) | `KeyPairGenerator.getInstance("ML-KEM")` |
| .NET | **.NET 10** | `System.Security.Cryptography.MLKem` | pairs with `SslStream` for TLS |
| Node | **Node 24+** (OpenSSL 3.5) | ML-KEM via OpenSSL; hybrid group if enabled | check `process.versions.openssl` |
| Python | **cryptography ≥ 44** | ML-KEM keygen/serialisation | web stacks still depend on the OpenSSL underneath |
| JWT anywhere | pin an **algorithm allowlist** | rejects `alg=none` and RS→HS confusion | then pick ES256/EdDSA *or* ML-DSA where supported |

**Do not use** for anything new: OpenSSL 1.0.2/1.1.1, pycrypto/pyCrypto, `ssh-rsa`
signatures, TLS ≤1.1, RSA key transport (`kRSA`), MD5/SHA-1 signatures.

**Language-level checks that catch regressions:**

```bash
# what TLS stack does this binary actually link?
ldd ./app | grep -E "libssl|libcrypto"
openssl version -a
# what does the JWT library accept?
grep -rn "alg" --include=*.py --include=*.js . | grep -i allowed
```

---

## What "done" looks like

A stack is out of the RSA-2048 blast radius when all of these are true:

1. No RSA key below 3072 is in any chain you serve, sign with, or trust for authentication.
2. `ssh-rsa` and SHA-1 signature schemes are refused, not merely deprioritised.
3. Signing keys have a rotation path you have executed at least once.
4. The verification command in each section above runs in CI, against the deployed
   service, not against the config file.

The repository's scripts are the same checks in code: `credential-audit/audit_ssh.py`,
`audit_jwt.py`, `audit_x509.py`, `surface/audit_dnssec.py`, `audit_dkim.py`,
`audit_oidc.py`, `audit_fleet.py`. Run them before and after each change — the
before/after diff is the evidence that the migration happened.
