# First-snapshot summary

Generated 2026-11-30 07:30 UTC from `https://curl.se/ca/cacert.pem` (bundle `427c064216761a1e…`).

## What curl trusts

- 118 unique CA certificates (118 roots, 0 intermediates)
- RSA-2048 or smaller: **20**
- RSA key sizes: {'2048': 20, '4096': 59}
- EC certificates: 39

## What is still valid behind the RSA ≤2048 CAs

- CAs measured: **18/20** (+2 unresolved)
- Subtree walk completed for **2/18** measured CAs — the rest still show direct-only counts, so the totals below are partial.
- Certificates signed *directly* by those CAs: **608**
- Certificates signed by their child CAs (the issuing intermediates): **13,742,353**
- **Total unexpired certificates reachable through those roots (one level down): 13,742,961**
- Expired certificates behind the same CAs (excluded): 1,024

Roots do not issue end-entity certificates; they issue intermediates, and the
intermediates issue the leaves. The `subtree` column is the number that matters:
every leaf under a child CA is forgeable when the root key falls.


| CA | key | crt.sh CA | child CAs | direct | subtree |
|----|-----|-----------|----------:|-------:|--------:|
| C=US, O=Amazon, CN=Amazon Root CA 1 | RSA-2048 | [9323](https://crt.sh/?caid=9323) | 35 | 40 | 13,739,317 |
| C=PL, O=Unizeto Technologies S.A., OU=Certum Certification Authority, CN=Certum Trusted Network CA | RSA-2048 | [367](https://crt.sh/?caid=367) | 37 | 36 | 3,112 |
| C=US, O=DigiCert Inc, OU=www.digicert.com, CN=DigiCert Assured ID Root G2 | RSA-2048 | [5651](https://crt.sh/?caid=5651) | 0 | 153 | 153 |
| OU=GlobalSign Root CA - R3, O=GlobalSign, CN=GlobalSign | RSA-2048 | [874](https://crt.sh/?caid=874) | 0 | 107 | 107 |
| C=US, O=DigiCert Inc, OU=www.digicert.com, CN=DigiCert Global Root G2 | RSA-2048 | [5885](https://crt.sh/?caid=5885) | 0 | 89 | 89 |
| C=HU, L=Budapest, O=Microsec Ltd., CN=Microsec e-Szigno Root CA 2009, emailAddress=info@e-szigno.hu | RSA-2048 | [778](https://crt.sh/?caid=778) | 0 | 66 | 66 |
| C=DE, O=T-Systems Enterprise Services GmbH, OU=T-Systems Trust Center, CN=T-TeleSec GlobalRoot Class 2 | RSA-2048 | [6068](https://crt.sh/?caid=6068) | 0 | 26 | 26 |
| C=US, ST=Arizona, L=Scottsdale, O=Starfield Technologies, Inc., CN=Starfield Services Root Certificate Authority - G2 | RSA-2048 | [953](https://crt.sh/?caid=953) | 0 | 14 | 14 |
| C=CH, O=WISeKey, OU=OISTE Foundation Endorsed, CN=OISTE WISeKey Global Root GB CA | RSA-2048 | [14559](https://crt.sh/?caid=14559) | 0 | 14 | 14 |
| C=IN, OU=emSign PKI, O=eMudhra Technologies Limited, CN=emSign Root CA - G1 | RSA-2048 | [96590](https://crt.sh/?caid=96590) | 0 | 11 | 11 |
| C=US, ST=Arizona, L=Scottsdale, O=Starfield Technologies, Inc., CN=Starfield Root Certificate Authority - G2 | RSA-2048 | [796](https://crt.sh/?caid=796) | 0 | 10 | 10 |
| C=DE, O=D-Trust GmbH, CN=D-TRUST Root Class 3 CA 2 2009 | RSA-2048 | [712](https://crt.sh/?caid=712) | 0 | 8 | 8 |
| C=DE, O=D-Trust GmbH, CN=D-TRUST Root Class 3 CA 2 EV 2009 | RSA-2048 | [915](https://crt.sh/?caid=915) | 0 | 8 | 8 |
| C=PL, O=Krajowa Izba Rozliczeniowa S.A., CN=SZAFIR ROOT CA2 | RSA-2048 | [14976](https://crt.sh/?caid=14976) | 0 | 7 | 7 |
| C=DE, O=T-Systems Enterprise Services GmbH, OU=T-Systems Trust Center, CN=T-TeleSec GlobalRoot Class 3 | RSA-2048 | [814](https://crt.sh/?caid=814) | 0 | 7 | 7 |
| C=US, ST=Arizona, L=Scottsdale, O=GoDaddy.com, Inc., CN=Go Daddy Root Certificate Authority - G2 | RSA-2048 | [903](https://crt.sh/?caid=903) | 0 | 6 | 6 |
| C=TR, L=Gebze - Kocaeli, O=Turkiye Bilimsel ve Teknolojik Arastirma Kurumu - TUBITAK, OU=Kamu Sertifikasyon Merkezi - Kamu SM, CN=TUBITAK Kamu SM SSL Kok Sertifikasi - Surum 1 | RSA-2048 | [30475](https://crt.sh/?caid=30475) | 0 | 3 | 3 |
| C=TW, O=TAIWAN-CA, OU=Root CA, CN=TWCA Root Certification Authority | RSA-2048 | [1240](https://crt.sh/?caid=1240) | 0 | 3 | 3 |

### Unresolved (2)

- C=JP, O=SECOM Trust Systems CO.,LTD., OU=Security Communication RootCA2 — CA page did not match the local certificate
- C=HU, L=Budapest, O=NetLock Kft., OU=Tanúsítványkiadók (Certification Services), CN=NetLock Arany (Class Gold) Főtanúsítvány — CA page did not match the local certificate

Per-CA detail with evidence URLs: [ct_volume.md](ct_volume.md).
Method and limits: [METHODOLOGY.md](../METHODOLOGY.md).
