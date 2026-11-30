# First-snapshot summary

Generated 2026-11-30 06:51 UTC from `https://curl.se/ca/cacert.pem` (bundle `427c064216761a1e…`).

## What curl trusts

- 118 unique CA certificates (118 roots, 0 intermediates)
- RSA-2048 or smaller: **20**
- RSA key sizes: {'2048': 20, '4096': 59}
- EC certificates: 39

## What is still valid behind the RSA ≤2048 CAs

- CAs measured: **18/20** (+2 unresolved)
- Unexpired certificates directly issued by measured CAs: **608**
- Expired certificates behind the same CAs (excluded from the headline): 1,024

> Direct issuance only. A root that signs 40 intermediates and no leaves reports 40,
> even if those intermediates sign millions of leaves. Treat the total as a lower bound.

| CA | key | crt.sh CA | unexpired | expired | total |
|----|-----|-----------|----------:|--------:|------:|
| C=US, O=DigiCert Inc, OU=www.digicert.com, CN=DigiCert Assured ID Root G2 | RSA-2048 | [5651](https://crt.sh/?caid=5651) | 153 | 11 | 164 |
| OU=GlobalSign Root CA - R3, O=GlobalSign, CN=GlobalSign | RSA-2048 | [874](https://crt.sh/?caid=874) | 107 | 119 | 226 |
| C=US, O=DigiCert Inc, OU=www.digicert.com, CN=DigiCert Global Root G2 | RSA-2048 | [5885](https://crt.sh/?caid=5885) | 89 | 20 | 109 |
| C=HU, L=Budapest, O=Microsec Ltd., CN=Microsec e-Szigno Root CA 2009, emailAddress=info@e-szigno.hu | RSA-2048 | [778](https://crt.sh/?caid=778) | 66 | 791 | 857 |
| C=US, O=Amazon, CN=Amazon Root CA 1 | RSA-2048 | [9323](https://crt.sh/?caid=9323) | 40 | 7 | 47 |
| C=PL, O=Unizeto Technologies S.A., OU=Certum Certification Authority, CN=Certum Trusted Network CA | RSA-2048 | [367](https://crt.sh/?caid=367) | 36 | 16 | 52 |
| C=DE, O=T-Systems Enterprise Services GmbH, OU=T-Systems Trust Center, CN=T-TeleSec GlobalRoot Class 2 | RSA-2048 | [6068](https://crt.sh/?caid=6068) | 26 | 12 | 38 |
| C=US, ST=Arizona, L=Scottsdale, O=Starfield Technologies, Inc., CN=Starfield Services Root Certificate Authority - G2 | RSA-2048 | [953](https://crt.sh/?caid=953) | 14 | 13 | 27 |
| C=CH, O=WISeKey, OU=OISTE Foundation Endorsed, CN=OISTE WISeKey Global Root GB CA | RSA-2048 | [14559](https://crt.sh/?caid=14559) | 14 | 5 | 19 |
| C=IN, OU=emSign PKI, O=eMudhra Technologies Limited, CN=emSign Root CA - G1 | RSA-2048 | [96590](https://crt.sh/?caid=96590) | 11 | 2 | 13 |
| C=US, ST=Arizona, L=Scottsdale, O=Starfield Technologies, Inc., CN=Starfield Root Certificate Authority - G2 | RSA-2048 | [796](https://crt.sh/?caid=796) | 10 | 2 | 12 |
| C=DE, O=D-Trust GmbH, CN=D-TRUST Root Class 3 CA 2 2009 | RSA-2048 | [712](https://crt.sh/?caid=712) | 8 | 0 | 8 |
| C=DE, O=D-Trust GmbH, CN=D-TRUST Root Class 3 CA 2 EV 2009 | RSA-2048 | [915](https://crt.sh/?caid=915) | 8 | 0 | 8 |
| C=PL, O=Krajowa Izba Rozliczeniowa S.A., CN=SZAFIR ROOT CA2 | RSA-2048 | [14976](https://crt.sh/?caid=14976) | 7 | 3 | 10 |
| C=DE, O=T-Systems Enterprise Services GmbH, OU=T-Systems Trust Center, CN=T-TeleSec GlobalRoot Class 3 | RSA-2048 | [814](https://crt.sh/?caid=814) | 7 | 10 | 17 |
| C=US, ST=Arizona, L=Scottsdale, O=GoDaddy.com, Inc., CN=Go Daddy Root Certificate Authority - G2 | RSA-2048 | [903](https://crt.sh/?caid=903) | 6 | 2 | 8 |
| C=TR, L=Gebze - Kocaeli, O=Turkiye Bilimsel ve Teknolojik Arastirma Kurumu - TUBITAK, OU=Kamu Sertifikasyon Merkezi - Kamu SM, CN=TUBITAK Kamu SM SSL Kok Sertifikasi - Surum 1 | RSA-2048 | [30475](https://crt.sh/?caid=30475) | 3 | 3 | 6 |
| C=TW, O=TAIWAN-CA, OU=Root CA, CN=TWCA Root Certification Authority | RSA-2048 | [1240](https://crt.sh/?caid=1240) | 3 | 8 | 11 |

### Unresolved (2)

- C=JP, O=SECOM Trust Systems CO.,LTD., OU=Security Communication RootCA2 — CA page did not match the local certificate
- C=HU, L=Budapest, O=NetLock Kft., OU=Tanúsítványkiadók (Certification Services), CN=NetLock Arany (Class Gold) Főtanúsítvány — CA page did not match the local certificate

Per-CA detail with evidence URLs: [ct_volume.md](ct_volume.md).
Method and limits: [METHODOLOGY.md](../METHODOLOGY.md).
