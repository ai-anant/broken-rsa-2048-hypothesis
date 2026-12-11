# Unexpired certificates behind RSA ≤2048 CAs

Generated 2026-12-11T00:22:53+00:00 · source bundle `e356a5219f234da6…` · 3/20 CAs measured

`direct` = certificates the CA signed itself (for a root: mostly intermediates).
A CA whose child fetches failed is retried on the next run, and its subtree is a floor.
`subtree` = direct + everything its child CAs signed (one level down).

| CA | key | CA ID | child CAs | direct | via child CAs | subtree | expired |
|----|-----|-------|----------:|-------:|--------------:|--------:|--------:|
| C=IN, OU=emSign PKI, O=eMudhra Technologies Limited, CN=emSign Root CA - G1 | RSA-2048 | [96590](https://crt.sh/?caid=96590) | 10 | 11 | 1,514 | 1,525 | 2 |
| C=TR, L=Gebze - Kocaeli, O=Turkiye Bilimsel ve Teknolojik Arastirma Kurumu - TUBITAK, OU=Kamu Sertifikasyon Merkezi - Kamu SM, CN=TUBITAK Kamu SM SSL Kok Sertifikasi - Surum 1 | RSA-2048 | [30475](https://crt.sh/?caid=30475) | 3 | 3 | 9 | 12 | 3 |
| C=TW, O=TAIWAN-CA, OU=Root CA, CN=TWCA Root Certification Authority | RSA-2048 | [1240](https://crt.sh/?caid=1240) | 8 | 3 | 0 | 3 | 8 |

**Direct issuance: 17 unexpired certificates.**
**Including child CAs one level down: 1,540 unexpired certificates.**
