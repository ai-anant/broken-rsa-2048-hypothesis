# First-snapshot summary

Generated 2026-12-11 00:22 UTC from `https://curl.se/ca/cacert.pem` (bundle `e356a5219f234da6…`).

## What curl trusts

- 113 unique CA certificates (113 roots, 0 intermediates)
- RSA-2048 or smaller: **20**
- RSA key sizes: {'2048': 20, '4096': 54}
- EC certificates: 39

## What is still valid behind the RSA ≤2048 CAs

- CAs measured: **3/20** (+17 unresolved)
- Subtree walk completed for **3/3** measured CAs
- Certificates signed *directly* by those CAs: **17**
- Certificates signed by their child CAs (the issuing intermediates): **1,523**
- **Total unexpired certificates reachable through those roots (one level down): 1,540**
- Expired certificates behind the same CAs (excluded): 13
- 3 child CA fetches failed during this pass; those subtrees are floors and are retried within 12 hours.

Roots do not issue end-entity certificates; they issue intermediates, and the
intermediates issue the leaves. The `subtree` column is the number that matters:
every leaf under a child CA is forgeable when the root key falls.


| CA | key | crt.sh CA | child CAs | direct | subtree |
|----|-----|-----------|----------:|-------:|--------:|
| C=IN, OU=emSign PKI, O=eMudhra Technologies Limited, CN=emSign Root CA - G1 | RSA-2048 | [96590](https://crt.sh/?caid=96590) | 10 | 11 | 1,525 |
| C=TR, L=Gebze - Kocaeli, O=Turkiye Bilimsel ve Teknolojik Arastirma Kurumu - TUBITAK, OU=Kamu Sertifikasyon Merkezi - Kamu SM, CN=TUBITAK Kamu SM SSL Kok Sertifikasi - Surum 1 | RSA-2048 | [30475](https://crt.sh/?caid=30475) | 3 | 3 | 12 |
| C=TW, O=TAIWAN-CA, OU=Root CA, CN=TWCA Root Certification Authority | RSA-2048 | [1240](https://crt.sh/?caid=1240) | 8 | 3 | 3 |

### Unresolved (17)

- C=US, ST=Arizona, L=Scottsdale, O=Starfield Technologies, Inc., CN=Starfield Root Certificate Authority - G2 — O search failed: ConnectionError
- C=HU, L=Budapest, O=Microsec Ltd., CN=Microsec e-Szigno Root CA 2009, emailAddress=info@e-szigno.hu — O search failed: ConnectionError
- C=US, ST=Arizona, L=Scottsdale, O=GoDaddy.com, Inc., CN=Go Daddy Root Certificate Authority - G2 — O search failed: ConnectionError
- C=DE, O=D-Trust GmbH, CN=D-TRUST Root Class 3 CA 2 2009 — O search failed: ConnectionError
- C=JP, O=SECOM Trust Systems CO.,LTD., OU=Security Communication RootCA2 — O search failed: ConnectionError
- C=US, ST=Arizona, L=Scottsdale, O=Starfield Technologies, Inc., CN=Starfield Services Root Certificate Authority - G2 — O search failed: ConnectionError
- C=PL, O=Unizeto Technologies S.A., OU=Certum Certification Authority, CN=Certum Trusted Network CA — OU search failed: ConnectionError
- C=CH, O=WISeKey, OU=OISTE Foundation Endorsed, CN=OISTE WISeKey Global Root GB CA — OU search failed: ConnectionError
- C=HU, L=Budapest, O=NetLock Kft., OU=Tanúsítványkiadók (Certification Services), CN=NetLock Arany (Class Gold) Főtanúsítvány — OU search failed: ConnectionError
- C=US, O=DigiCert Inc, OU=www.digicert.com, CN=DigiCert Assured ID Root G2 — OU search failed: ConnectionError
- C=US, O=Amazon, CN=Amazon Root CA 1 — O search failed: ConnectionError
- C=DE, O=T-Systems Enterprise Services GmbH, OU=T-Systems Trust Center, CN=T-TeleSec GlobalRoot Class 2 — OU search failed: ConnectionError
- C=PL, O=Krajowa Izba Rozliczeniowa S.A., CN=SZAFIR ROOT CA2 — O search failed: ConnectionError
- C=US, O=DigiCert Inc, OU=www.digicert.com, CN=DigiCert Global Root G2 — OU search failed: ConnectionError
- OU=GlobalSign Root CA - R3, O=GlobalSign, CN=GlobalSign — OU search failed: ConnectionError
- C=DE, O=D-Trust GmbH, CN=D-TRUST Root Class 3 CA 2 EV 2009 — O search failed: ConnectionError
- C=DE, O=T-Systems Enterprise Services GmbH, OU=T-Systems Trust Center, CN=T-TeleSec GlobalRoot Class 3 — OU search failed: ConnectionError

Per-CA detail with evidence URLs: [ct_volume.md](ct_volume.md).
Method and limits: [METHODOLOGY.md](../METHODOLOGY.md).
