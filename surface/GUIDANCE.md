# Guidance: what breaks, and what to change

This page lists configuration guidelines for moving closer to a PQC-compliant environment.
Each section states what an attacker gains when the 2048-bit key falls, the configuration
that removes the dependency, and the command that proves the change from outside the
service.

Three rules apply throughout. Migrate the key rather than the protocol: a 4096-bit RSA key
over TLS 1.3 is fine, a 2048-bit one is the exposure, so turning off TLS 1.2 changes
nothing. Verify from the client side, because a config file that reads correctly can still
serve the old chain. And treat every version number here as a threshold to check rather
than a fact about your estate.

Version note, December 2026: the NSA advisory as read by Valsorda points at 256-bit
elliptic curves as the weaker link rather than RSA. Each section therefore says what the
hedge is, which is usually to keep an RSA-4096 path while adding ML-DSA or ML-KEM, not to
swap everything to Ed25519.

---

## Priority order

Rank by what the attacker gains, not by how easy the fix is.

| # | surface | if it falls, an attacker can | realistic fix time |
|---|---------|------------------------------|--------------------|
| 1 | DNSSEC root or TLD KSK | sign a delegation for a whole TLD, invisible to TLS | years |
| 2 | CA root or intermediate | mint trusted certificates for any name | months to years |
| 3 | OIDC, SAML or JWT signing key | mint tokens and assertions for any user | days to weeks |
| 4 | DKIM key | send mail that passes DMARC as your domain | hours |
| 5 | Code-signing key | sign malware as you, bypassing SmartScreen and driver policy | weeks |
| 6 | SSH host key | impersonate the host on every first connection | hours |
| 7 | TLS leaf certificate | impersonate that hostname | hours |
| 8 | Package repository key | ship a malicious update to every host using it | days |
| 9 | VPN or Wi-Fi server certificate | impersonate the concentrator or access point | days |

---

## OpenSSH

**What breaks.** An RSA-2048 host key lets an attacker impersonate the server to anyone
connecting for the first time, or after `known_hosts` is cleared. An RSA-2048 user key
lets them log in wherever that key is authorised. `known_hosts` does not help in the first
case, because it pins what you already saw and cannot detect a forged key you have never
seen.

**Change.** Stop using 2048-bit RSA for authentication and stop accepting SHA-1
signatures. These are separate switches: `ssh-rsa` is the SHA-1 scheme, while
`rsa-sha2-256` and `rsa-sha2-512` are SHA-2 schemes over the same key type. Disable the
first, and a 4096-bit key using the second remains acceptable.

```sshconfig
# /etc/ssh/sshd_config
HostKey                  /etc/ssh/ssh_host_ed25519_key
HostKey                  /etc/ssh/ssh_host_rsa4096_key

HostKeyAlgorithms        ssh-ed25519,rsa-sha2-512,rsa-sha2-256
PubkeyAcceptedAlgorithms ssh-ed25519,rsa-sha2-512,rsa-sha2-256
KexAlgorithms            mlkem768x25519-sha256,sntrup761x25519-sha512,curve25519-sha256
Ciphers                  chacha20-poly1305@openssh.com,aes256-gcm@openssh.com,aes128-gcm@openssh.com
MACs                     hmac-sha2-512-etm@openssh.com,hmac-sha2-256-etm@openssh.com
```

Generate the host key once, and do not overwrite an existing one without a plan:

```bash
ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N "" -C "host-ed25519"
ssh-keygen -t rsa -b 4096 -f /etc/ssh/ssh_host_rsa4096_key -N "" -C "host-rsa4096"
```

Client side, so that a weak server fails closed instead of falling back:

```sshconfig
# ~/.ssh/config
Host *
    HostKeyAlgorithms        ssh-ed25519,rsa-sha2-512,rsa-sha2-256
    PubkeyAcceptedAlgorithms ssh-ed25519,rsa-sha2-512
    KexAlgorithms            mlkem768x25519-sha256,curve25519-sha256
```

**Verify.**

```bash
sshd -T | grep -Ei "hostkeyalgorithms|pubkeyaccepted|kexalgorithms"
ssh -Q kex | grep -i mlkem
ssh -o HostKeyAlgorithms=ssh-rsa host true    # must fail, not warn
nmap --script ssh2-enum-algos -p 22 host      # what the server actually offers
```

Add the new host key and algorithms before removing the old ones. Doing it the other way
locks you out of hosts you administer with an RSA key, and the rollback is physical access.

---

## TLS servers: nginx, Apache, Caddy, HAProxy, Envoy

**What breaks.** The leaf certificate and every certificate above it in the chain. A forged
RSA-2048 intermediate is indistinguishable from the real one to any client that does not
pin.

### nginx

```nginx
ssl_certificate     /etc/ssl/rsa/fullchain4096.pem;
ssl_certificate_key /etc/ssl/rsa/privkey4096.pem;
ssl_certificate     /etc/ssl/ec/fullchain.pem;
ssl_certificate_key /etc/ssl/ec/privkey.pem;

ssl_protocols             TLSv1.2 TLSv1.3;
ssl_prefer_server_ciphers off;

ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:
             ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:
             ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256';

ssl_conf_command Groups X25519MLKEM768:X25519:P-256;

ssl_stapling on;
ssl_stapling_verify on;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

`ssl_conf_command` requires nginx 1.19.4 or later built against OpenSSL 1.1.1 or later.
The `Groups` directive needs the group to exist in the OpenSSL build, which you can check
with `openssl list -tls-groups`. `ssl_ecdh_curve` is the older spelling of the same knob
and accepts a single curve.

### Apache httpd

```apache
SSLProtocol             -all +TLSv1.2 +TLSv1.3
SSLCipherSuite          ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305
SSLHonorCipherOrder     off

SSLOpenSSLConfCmd       Groups X25519MLKEM768:X25519:P-256

SSLCertificateFile      /etc/ssl/rsa/fullchain4096.pem
SSLCertificateKeyFile   /etc/ssl/rsa/privkey4096.pem
SSLCertificateFile      /etc/ssl/ec/fullchain.pem
SSLCertificateKeyFile   /etc/ssl/ec/privkey.pem

SSLUseStapling          on
```

Two certificate pairs on one virtual host require 2.4.59 or later.

### Caddy

```caddyfile
example.com {
    tls {
        curves x25519mlkem768 x25519 p256
        ciphers TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384 TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384
    }
}
```

Caddy orders curves by Go's `tls` package, and the hybrid group appears once the Go
toolchain supports it. Check the built version with `caddy version` and the negotiated
group from the client.

### HAProxy

```haproxy
global
    ssl-default-bind-ciphersuites TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_128_GCM_SHA256
    ssl-default-bind-ciphers ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384
    ssl-default-bind-options ssl-min-ver TLSv1.2

frontend https
    bind :443 ssl crt /etc/haproxy/certs/ alpn h2,http/1.1
    bind :443 ssl crt /etc/haproxy/certs/ curves X25519MLKEM768:X25519:P-256
```

HAProxy compiles against a specific OpenSSL, and the `curves` keyword accepts the hybrid
name only on 3.x builds that provide it.

### Envoy

```yaml
transport_socket:
  name: envoy.transport_sockets.tls
  typed_config:
    "@type": type.googleapis.com/envoy.extensions.transport_sockets.tls.v3.DownstreamTlsContext
    common_tls_context:
      tls_params:
        tls_minimum_protocol_version: TLSv1_2
        ecdh_curves: [X25519MLKEM768, X25519, P-256]
      tls_certificates:
        - certificate_chain: { filename: /certs/rsa-chain.pem }
          private_key: { filename: /certs/rsa-key.pem }
        - certificate_chain: { filename: /certs/ec-chain.pem }
          private_key: { filename: /certs/ec-key.pem }
```

**Verify, for any of them.**

```bash
nginx -t || apachectl configtest || haproxy -c -f /etc/haproxy/haproxy.cfg
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | grep -E "Protocol|Cipher|Negotiated TLS1.3 group"
openssl s_client -connect example.com:443 -servername example.com -cipher 'kRSA' </dev/null  # must fail
```

---

## Mail: Postfix, Dovecot, OpenDKIM, S/MIME

**What breaks.** DKIM first. A forged signature over a message you did not send is accepted
by every verifier that trusts your published key, and DMARC alignment passes with it.
SMTP TLS certificates matter less because the transport is opportunistic, though a forged
MTA certificate enables a targeted downgrade.

**Postfix.**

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

**Dovecot.**

```ini
ssl = required
ssl_min_protocol          = TLSv1.2
ssl_prefer_server_ciphers = no
ssl_cert                  = </etc/ssl/mail/fullchain4096.pem
ssl_key                   = </etc/ssl/mail/privkey4096.pem
```

**DKIM.** Generate a new key, publish it under a new selector, switch the signer, then
retire the old selector after a week. There is no atomic replacement, because mail already
in flight must keep validating.

```bash
opendkim-genkey -b 2048 -s s2 -d example.com -D /etc/dkimkeys
# publish s2._domainkey.example.com TXT from /etc/dkimkeys/s2.txt
opendkim-testkey -d example.com -s s2 -vv     # expect "key OK"
```

Publish Ed25519 alongside (`ed25519._domainkey`) where the verifiers you care about support
it, but do not make it the only path while the curve question is open.

**S/MIME.** Certificates are issued by the same CAs as TLS, so the migration is a
reissue through your CA plus a key escrow decision: if the old key was used for key
transport, historic mail is already exposed and reissuing does not fix it.

**Verify.**

```bash
openssl s_client -starttls smtp -connect mx.example.com:25 </dev/null 2>/dev/null | grep -E "Protocol|Cipher"
openssl s_client -starttls imap -connect mail.example.com:143 </dev/null 2>/dev/null | grep Protocol
dig +short TXT s2._domainkey.example.com
```

---

## DNS: BIND, Knot, NSD, PowerDNS

**What breaks.** Your zone's signatures, and at the root everyone's delegation. A forged KSK
at the apex lets an attacker replace the DS record for a TLD, after which every validating
resolver believes a zone that was never signed. Your own ZSK decides whether your zone can
be forged, and several TLDs still run RSA-1024 ZSKs.

**BIND 9.18 and later.**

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

The built-in `default` policy uses ECDSA P-256. If you accept the EC reading, keep an
explicit `rsasha256 4096` policy as the interim and plan ML-DSA once signers and validators
support it. Rollover runs pre-publish, switch, retire, and never a hard swap:

```bash
rndc dnssec -checkds -key <keyid> published example.com
rndc dnssec -rollover -key <keyid> example.com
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

**NSD and PowerDNS.** NSD signs offline, so a key rollover is a re-sign and a file
replacement; PowerDNS with `pdnsutil` does it in place:

```bash
pdnsutil show-zone example.com
pdnsutil activate-zone-key example.com <keyid>
pdnsutil deactivate-zone-key example.com <old-keyid>
```

**Verify.**

```bash
dig +dnssec +multi DNSKEY example.com @localhost
delv @127.0.0.1 example.com A +rtrace
dnssec-verify -o example.com db.example.com.signed
```

---

## Identity: OIDC, SAML, OAuth client authentication, mTLS, Kerberos

**What breaks.** A forged signing key mints tokens or assertions for any user at every
relying party that trusts that issuer. No password, session or phishing step is involved.

**OIDC and JWT.** Rotate the IdP signing key, and pin an algorithm allowlist in every
verifier so `none` and RS-to-HS confusion fail instead of passing.

```python
# verifier side: allowlist, never "whatever the header says"
ALLOWED = {"RS256", "PS256", "ES256", "EdDSA"}
if header["alg"] not in ALLOWED:
    raise ValueError("unexpected alg")
```

```bash
# what does the IdP actually publish?
curl -s https://issuer.example.com/.well-known/openid-configuration | jq .jwks_uri
curl -s "$(curl -s https://issuer.example.com/.well-known/openid-configuration | jq -r .jwks_uri)" | jq '.keys[] | {kid, kty, alg}'
```

**SAML.** Assertions are signed with the IdP's RSA key inside the metadata. Reissue the
signing certificate, publish both `<KeyDescriptor>` entries during the overlap, and confirm
that every SP validates against the new certificate:

```bash
xmlsec1 --verify --pubkey-cert-pem new-idp.pem --id-attr:ID Assertion response.xml
```

**OAuth client authentication (`private_key_jwt`).** Client assertions are signed with the
client's own RSA key, so the client side carries the same dependency as the IdP. Rotate the
client key through the registration endpoint, publishing the new `jwks` before switching.

**mTLS.** Client certificates are leaf certificates with the same rules. Check expiry and
key size before you check the chain, because a 2048-bit client certificate is forgeable
regardless of who issued it.

**Kerberos PKINIT.** Smart-card logon uses the certificate's key to prove identity to the
KDC. Reissue the card certificate, and remember that a forged 2048-bit key authenticates to
the domain without a password.

---

## SSH-adjacent: GitHub, Git, CI secrets

**What breaks.** A GitHub App private key mints installation tokens for every repository the
app can reach. A deploy key exposes one repository. A machine user's SSH key exposes
whatever that account can push to.

```bash
# what does an account publish?
curl -s https://github.com/USERNAME.keys
# is a published key also present locally (reuse)?
python surface/audit_github_keys.py --user USERNAME --local ~/.ssh/authorized_keys
```

Rotate GitHub App keys on a schedule, scope the installation to the repositories it needs,
and prefer an ephemeral token from OIDC federation over a long-lived key. For commit
signing, add an Ed25519 or an SSH signing key alongside the existing GPG key before retiring
it, and check verification with `git log --show-signature`.

**Verify.**

```bash
gh api /app | jq '.permissions'          # what the app can do
gh api /installation/repositories | jq '.total_count'
git log --show-signature -1
```

---

## Code and artefact signing

**What breaks.** Signing malware as a trusted vendor, or shipping a malicious update to
every machine that trusts the repository.

**Authenticode (Windows).** Move to an EV certificate on a hardware token or HSM, keep
timestamping so existing signatures outlive the certificate, and check the chain of any
binary you receive before trusting it:

```powershell
Get-AuthenticodeSignature .\app.exe | Format-List Status, SignerCertificate, TimeStamperCertificate
```

**APK (Android).** v2 and v3 signatures cover the whole archive; a 2048-bit signing key is
forgeable, so rotate through Play App Signing and keep the upload key separate.

**JAR.** `jarsigner -verify -verbose -certs app.jar` prints the algorithm; a `SHA1withRSA`
line is the signal to re-sign with a modern algorithm and timestamp.

**Containers.** Use Sigstore or Notation rather than hand-rolled signing, verify at
admission, and pin the identity rather than the key:

```bash
cosign verify --certificate-identity-regexp '^https://github.com/org/repo/' \
              --certificate-oidc-issuer https://token.actions.githubusercontent.com ghcr.io/org/app:tag
```

**Package repositories.** APT and RPM trust is a keyring, not a certificate. Audit it before
you audit anything else, because a forged repository key is remote code execution on every
host that runs `apt upgrade`:

```bash
gpg --show-keys --with-colons /etc/apt/trusted.gpg.d/*.asc | awk -F: '/^pub:/ {print $3" bits, algo "$4}'
```

Debian's archive keys in this container are RSA-4096 for signing and Ed25519-255 for the
automatic keyring, which is the right shape: strong RSA where compatibility matters, modern
curves where it does not.

---

## Firmware, boot and platform attestation

**What breaks.** A forged UEFI `db` or `KEK` key signs a bootloader that Secure Boot
accepts, which is a persistent bootkit. A forged TPM endorsement key breaks platform
attestation and can defeat key sealing.

- **Secure Boot.** Microsoft's third-party CA and each vendor's KEK are RSA-2048 in many
  fleets. Customise `db` with your own key only if you can maintain it, and rotate `KEK`
  before `db`, because the order is what keeps the machine bootable.
- **TPM.** EK certificates are typically RSA-2048. Plan for EK re-provisioning as part of
  hardware refresh rather than an in-place change, and prefer `tpm2_createek` with a fresh
  template over reusing the vendor EK.
- **Measured boot.** PCR values do not depend on RSA, but the event log's signatures do.
  Verify with `tpm2_eventlog` against a known-good log.

```bash
mokutil --db | head -40
tpm2_getekcertificate -o ek.pem
openssl x509 -in ek.pem -noout -text | grep -E "Public-Key|Signature Algorithm"
```

---

## Network: VPN, Wi-Fi, TLS inspection

**What breaks.** Impersonating the concentrator or the access point, which puts an attacker
inline for everything the client sends.

- **IPsec/IKEv2.** Server certificates are RSA leaves. IKEv2 allows RSA and ECDSA
  authentication; pin the CA and prefer `ecdsa` where both ends support it.
- **OpenVPN.** `--remote-cert-tls server` plus `tls-version-min 1.2`; the certificate is
  the identity, so a forged leaf is a silent MITM.
- **WireGuard.** Curve25519 and ChaCha20, no RSA anywhere. It is not affected by this
  hypothesis, though it is affected by the EC question.
- **Wi-Fi EAP-TLS.** The RADIUS server certificate is the only thing stopping a rogue AP
  from collecting credentials. Pin the CA in the client profile, and check the served
  chain for RSA-2048.
- **TLS inspection appliances.** A middlebox that re-signs traffic holds a CA key, and
  that key is often RSA-2048 with a long life. Treat it as a CA, because that is what it is.

```bash
openssl s_client -connect vpn.example.com:443 -showcerts </dev/null 2>/dev/null | openssl x509 -noout -text | grep "Public-Key"
openssl s_client -connect radius.example.com:2083 </dev/null 2>/dev/null | grep -E "Protocol|Cipher"
```

---

## Platform and runtime: Kubernetes, Java, .NET, databases

**Kubernetes.** Several distinct keys, each with its own lifetime:

- Ingress TLS: usually cert-manager. Switch the `Issuer` to a CA that issues 3072 or 4096,
  or to an ACME profile with a larger key.
- Admission webhooks: the API server calls the webhook over TLS with a self-signed CA.
  Certificate expiry breaks the cluster in a way that looks like an unrelated outage.
- Service account tokens: with `service-account-issuer` and bound tokens, the signing key is
  RSA-2048 by default. Rotate through `--service-account-signing-key-file` and keep the old
  key in `--service-account-key-file` during the overlap.
- Service mesh mTLS: short-lived certificates from the mesh CA, so the root of trust is the
  only long-lived key to worry about.

```bash
kubectl get secrets -A --field-selector type=kubernetes.io/tls
kubectl get --raw /openid/v1/jwks | jq '.keys[] | {kty, alg}'
```

**Java.** Keystores hide the key size behind an alias, so list before you plan:

```bash
keytool -list -v -keystore truststore.p12 -storepass changeit | grep -E "Alias|Signature algorithm|Key algorithm"
```

**Databases.** Postgres `ssl_cert_file`, MySQL `ssl_ca`/`ssl_cert`, MongoDB `tlsCertificateKeyFile`.
Server certificates are leaves, and client certificates are leaves too. The same 3072 rule
applies, and `sslmode=verify-full` is the only setting that actually checks the hostname.

**.NET.** `SslStream` with a 2048-bit server certificate is exposed exactly like nginx. The
framework choice does not change the certificate, so rotate the certificate first and the
runtime second.

---

## Libraries and languages

Pick the library by the primitive it gives you, not by the language. These are the current
thresholds, and they age quickly.

| stack | use | gives you | check |
|-------|-----|-----------|-------|
| C, general | OpenSSL 3.5 or later | ML-KEM, ML-DSA, SLH-DSA, `X25519MLKEM768` | `openssl list -kem-algorithms` |
| C, TLS | BoringSSL or aws-lc | `X25519MLKEM768` in Chrome's stack | `aws-lc` version in build |
| Rust | rustls with `aws-lc-rs` | hybrid KEX in the default provider | `ring` provider lags on PQ |
| Go | 1.24 or later | `crypto/mlkem`, hybrid group in TLS client | `go version` |
| Java | JDK 24 or 25 | ML-KEM (JEP 496), ML-DSA (JEP 497) | `KeyPairGenerator.getInstance("ML-KEM")` |
| .NET | .NET 10 | `System.Security.Cryptography.MLKem` | `MLKem.IsSupported` |
| Node | 24 or later | OpenSSL 3.5 underneath | `process.versions.openssl` |
| Python | `cryptography` 44 or later | ML-KEM key generation | `cryptography.__version__` |
| JWT, any language | an algorithm allowlist | rejects `none` and RS-to-HS confusion | code review, not a version |

Do not use for anything new: OpenSSL 1.0.2 or 1.1.1, pycrypto, `ssh-rsa` signatures, TLS 1.1
or older, RSA key transport, MD5 or SHA-1 signatures.

---

## What done looks like

A stack is out of the RSA-2048 blast radius when four things hold. No RSA key below 3072 is
in any chain you serve, sign with, or trust for authentication. SHA-1 signature schemes are
refused rather than deprioritised. Every signing key has a rotation path you have executed at
least once. And the verification command for each surface runs in CI against the deployed
service, not against the config file.

The repository's scripts are the same checks in code: `credential-audit/audit_ssh.py`,
`audit_jwt.py`, `audit_x509.py`, `surface/audit_dnssec.py`, `audit_dkim.py`,
`audit_oidc.py`, `audit_fleet.py`, `audit_github_keys.py`. Run them before and after each
change. The before and after diff is the evidence that the migration happened.
