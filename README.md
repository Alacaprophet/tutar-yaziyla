# tutar-yaziyla

[![CI](https://github.com/Alacaprophet/tutar-yaziyla/actions/workflows/ci.yml/badge.svg)](https://github.com/Alacaprophet/tutar-yaziyla/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/tutar-yaziyla)](https://pypi.org/project/tutar-yaziyla/)
[![npm](https://img.shields.io/npm/v/tutaryaziyla)](https://www.npmjs.com/package/tutaryaziyla)

**Sayıyı ve para tutarını Türkçe yazıya çevirir.** Fatura, makbuz, çek, senet,
dekont ve sözleşmelerdeki "Yalnız: Bin İki Yüz Otuz Dört Türk Lirası Elli Altı
Kuruş" satırı için. Tersini de yapar: yazıyla yazılmış sayıyı rakama çevirir.

Python ve JavaScript/TypeScript, sıfır bağımlılık, iki dilde aynı çıktı.

*English summary [below](#english).*

```python
>>> from tutar_yaziyla import fatura_yaziyla
>>> fatura_yaziyla("1.234,56")
'Yalnız: Bin İki Yüz Otuz Dört Türk Lirası Elli Altı Kuruş'
```

## Kurulum

```bash
pip install tutar-yaziyla
```

```bash
npm install tutaryaziyla
```

## Kullanım

### Python

```python
from tutar_yaziyla import sayi_yaziyla, tutar_yaziyla, fatura_yaziyla, yazidan_sayiya

sayi_yaziyla(1923)              # 'bin dokuz yüz yirmi üç'
sayi_yaziyla(1_000_000)         # 'bir milyon'

tutar_yaziyla(1234.56)          # 'bin iki yüz otuz dört Türk lirası elli altı kuruş'
tutar_yaziyla("1.234,56")       # aynı sonuç, Türk yazımı da olur
tutar_yaziyla(0.5)              # 'elli kuruş'
tutar_yaziyla(12.5, "USD")      # 'on iki Amerikan doları elli sent'

fatura_yaziyla(1250)            # 'Yalnız: Bin İki Yüz Elli Türk Lirası'

yazidan_sayiya("iki yüz elli bin üç")    # 250003
```

### JavaScript / TypeScript

```js
import { tutarYaziyla, faturaYaziyla, sayiYaziyla, yazidanSayiya } from 'tutaryaziyla';
// const { tutarYaziyla } = require('tutaryaziyla');

tutarYaziyla('1.234,56');
// 'bin iki yüz otuz dört Türk lirası elli altı kuruş'

faturaYaziyla(99.9, { harf: 'buyuk', onEk: '#' });
// '#DOKSAN DOKUZ TÜRK LİRASI DOKSAN KURUŞ'

sayiYaziyla(987654321987654321n);  // BigInt de olur
```

## Fatura formatları

Her muhasebe programı yazıyla tutarı biraz farklı basıyor. Sık görülenler:

| İstenen çıktı | Python | JS |
|---|---|---|
| `Yalnız: Bin İki Yüz Otuz Dört Türk Lirası Elli Altı Kuruş` | `fatura_yaziyla(t)` | `faturaYaziyla(t)` |
| `YALNIZ: BİN İKİ YÜZ OTUZ DÖRT TÜRK LİRASI ELLİ ALTI KURUŞ` | `fatura_yaziyla(t, harf="buyuk")` | `faturaYaziyla(t, { harf: 'buyuk' })` |
| `BinİkiYüzOtuzDörtTLElliAltıKr` | `tutar_yaziyla(t, kisa=True, harf="baslik", ayrac="")` | `tutarYaziyla(t, { kisa: true, harf: 'baslik', ayrac: '' })` |
| `#bin iki yüz otuz dört TL elli altı Kr#` | `"#" + tutar_yaziyla(t, kisa=True) + "#"` | `'#' + tutarYaziyla(t, { kisa: true }) + '#'` |
| `on Türk lirası sıfır kuruş` | `tutar_yaziyla(10, sifir_kurus=True)` | `tutarYaziyla(10, { sifirKurus: true })` |

Seçenekler:

- `para_birimi` / `paraBirimi`: `"TRY"` (varsayılan), `"USD"`, `"EUR"`, `"GBP"`
  ya da kendi birimin için `("dinar", "fils")`
- `kisa`: `TL` / `Kr` gibi kısa adlar
- `harf`: `"kucuk"`, `"buyuk"`, `"baslik"`
- `ayrac`: kelimeler arası ayraç, bitişik yazım için `""`
- `sifir_kurus` / `sifirKurus`: kuruş 0 iken de yazılsın

## Doğru yaptığımızı düşündüğümüz birkaç ayrıntı

- **"bir bin" değil "bin", "bir yüz" değil "yüz".** Ama "bir milyon".
- **Türkçe büyük harf.** `"iki".upper()` Python'da `"IKI"` verir, doğrusu
  `"İKİ"`. `"kırk"` da `"KIRK"` olmalı, `"KİRK"` değil. Bu paket ikisini de
  doğru yapar.
- **Float yuvarlaması.** `1.005` bilgisayarda aslında `1.00499999...` olarak
  tutulur; düz `round()` 1 kuruş eksik yazar. Burada tutarı kullanıcının
  yazdığı haliyle alıp `ROUND_HALF_UP` ile yuvarlıyoruz: `1.005` → bir lira bir kuruş.
- **"eksi sıfır" yok.** `-0.004` sıfıra yuvarlanınca başında "eksi" kalmaz.
- **Büyük sayılar.** 10^21'e kadar (kentilyon). JS'te BigInt kullanılıyor,
  `Number`'ın 2^53 sınırına takılmıyor.

## Sık sorulan sorular

**Excel'de sayıyı yazıya çevirme nasıl yapılır?**
Excel'in kendi fonksiyonu yok. Bu paketle bir Python ya da Office Scripts
(JS) yardımcı fonksiyonu yazabilirsiniz. Python'daki `openpyxl` ile örnek:

```python
for row in ws.iter_rows(min_row=2):
    row[1].value = fatura_yaziyla(row[0].value)
```

**e-Fatura'da tutarın yazıyla gösterilmesi zorunlu mu?**
e-Fatura XSLT şablonlarının çoğunda "Yalnız" satırı bulunur ve alışılmış bir
gösterimdir. Mevzuat yorumu için mali müşavirinize danışın; bu paket sadece
metni üretir.

**JavaScript'te sayıyı Türkçe yazıya çevirme**
`npm install tutaryaziyla`, sonra `sayiYaziyla(1234)` ya da
`tutarYaziyla(1234.56)`. Tarayıcıda da çalışır, bağımlılığı yoktur.

**num2words varken neden bu paket?**
num2words birçok dili destekleyen iyi bir kütüphane. Ancak Türkçe çıktısında
geliştirme sırasında karşılaştırdığımızda (0.5.14 sürümü) bazı sayılarda kelime
düştüğünü gördük. Örneğin `num2words(361153, lang="tr")` sonucu
`"üçyüzaltmışbinyüzelliüç"`; doğrusu "üç yüz altmış **bir** bin yüz elli
üç". Ayrıca para birimi, kuruş, fatura biçimleri ve Türkçe büyük harf bu
paketin odak noktası.

**Sıra sayıları (birinci, ikinci...) destekleniyor mu?**
Henüz değil, katkıya açık bir konu.

## Katkı

Issue ve PR'lar açık. Python ve JS sürümleri aynı davranmalı; CI'daki parity
testi bunu 30.000 girdi üzerinde kontrol ediyor. Ayrıntılar
[CONTRIBUTING.md](CONTRIBUTING.md) içinde.

---

## English

**Convert numbers and money amounts to Turkish words** for invoices, receipts,
cheques and contracts (e.g. *"Yalnız: Bin İki Yüz Otuz Dört Türk Lirası Elli
Altı Kuruş"*), and parse Turkish number words back to integers. Python and
JavaScript/TypeScript, zero dependencies, identical output in both.

```bash
pip install tutar-yaziyla    # Python
npm install tutaryaziyla     # JavaScript
```

Handles Turkish casing rules (i/İ, ı/I), half-up rounding of float amounts,
TRY/USD/EUR/GBP, and numbers up to 10^21.

## Lisans

MIT
