# Değişiklikler

Biçim [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) ve
[Semantic Versioning](https://semver.org/lang/tr/) kurallarına uyar.

## [0.1.0] - 2026-12-20

İlk sürüm.

### Eklendi
- `sayi_yaziyla`: tam sayıyı Türkçe yazıya çevirme (10^21'e kadar)
- `tutar_yaziyla`: para tutarını yazıya çevirme; TRY, USD, EUR, GBP ve özel birim
- `fatura_yaziyla`: "Yalnız: ..." fatura satırı
- `yazidan_sayiya`: yazıyla sayıyı tam sayıya çevirme
- Türkçe büyük/küçük harf yardımcıları (`tr_buyuk`, `tr_baslik`)
- Türk sayı yazımı ("1.234,56") desteği
- JavaScript/TypeScript sürümü (BigInt destekli; npm'de `sayi-yaziyla` adıyla), Python ile parity testi
