"""Sayıları ve para tutarlarını Türkçe yazıya çevirir.

    >>> sayi_yaziyla(1234)
    'bin iki yüz otuz dört'
    >>> tutar_yaziyla("1.234,56")
    'bin iki yüz otuz dört Türk lirası elli altı kuruş'
    >>> fatura_yaziyla(1250)
    'Yalnız: Bin İki Yüz Elli Türk Lirası'
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from .yaziyla import (
    BIRIMLER, sayi_yaziyla, tr_baslik, tr_buyuk, yazidan_sayiya,
)

__version__ = "0.1.0"

__all__ = [
    "sayi_yaziyla", "tutar_yaziyla", "fatura_yaziyla", "yazidan_sayiya",
    "PARA_BIRIMLERI", "tr_buyuk", "tr_baslik", "BIRIMLER",
]

# kod: (uzun ad, alt birim, kısa ad, kısa alt birim)
PARA_BIRIMLERI = {
    "TRY": ("Türk lirası", "kuruş", "TL", "Kr"),
    "USD": ("Amerikan doları", "sent", "USD", "Cent"),
    "EUR": ("avro", "sent", "EUR", "Cent"),
    "GBP": ("İngiliz sterlini", "peni", "GBP", "Pence"),
}


def _to_decimal(tutar):
    """int, float, Decimal ve str kabul eder.

    String'lerde Türk yazımı ("1.234,56") desteklenir: virgül varsa ondalık
    ayırıcı virgüldür ve noktalar binlik ayırıcı sayılır. Virgül yoksa
    Python'un normal yazımı geçerlidir ("1234.56").
    """
    if isinstance(tutar, bool):
        raise TypeError("bool bir tutar değil")
    if isinstance(tutar, float):
        # Decimal(0.1) yerine Decimal("0.1"), yoksa 0.1000000000000000055...
        tutar = repr(tutar)
    if isinstance(tutar, str):
        s = tutar.strip().replace(" ", "")
        for sembol in ("₺", "TL", "tl"):
            s = s.replace(sembol, "")
        if "," in s:
            s = s.replace(".", "").replace(",", ".")
        tutar = s
    try:
        d = Decimal(tutar)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Tutar anlaşılamadı: %r" % (tutar,)) from None
    if not d.is_finite():
        raise ValueError("Tutar sonlu bir sayı olmalı: %r" % (tutar,))
    return d


def _harf(metin, harf):
    if harf == "kucuk":
        return metin
    if harf == "buyuk":
        return tr_buyuk(metin)
    if harf == "baslik":
        return tr_baslik(metin)
    raise ValueError("harf 'kucuk', 'buyuk' veya 'baslik' olmalı")


def tutar_yaziyla(tutar, para_birimi="TRY", kisa=False, harf="kucuk",
                  ayrac=" ", sifir_kurus=False):
    """Para tutarını yazıya çevirir.

    tutar:        int, float, Decimal ya da "1.234,56" gibi bir string
    para_birimi:  "TRY", "USD", "EUR", "GBP" ya da (ad, alt_birim) tuple'ı
    kisa:         True ise "TL" / "Kr" gibi kısa adlar kullanılır
    harf:         "kucuk", "buyuk" (BİN İKİ YÜZ) ya da "baslik" (Bin İki Yüz)
    ayrac:        kelimeler arası ayraç; bitişik yazım için ""
    sifir_kurus:  kuruş 0 ise "sıfır kuruş" diye yazılsın mı

    Kuruş, ROUND_HALF_UP ile 2 haneye yuvarlanır (1,005 -> 1,01).

    >>> tutar_yaziyla(1234.5, kisa=True, harf="baslik", ayrac="")
    'BinİkiYüzOtuzDörtTLElliKr'
    """
    d = _to_decimal(tutar).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    if isinstance(para_birimi, tuple):
        ad, alt = para_birimi
    else:
        try:
            uzun, alt_uzun, k, alt_k = PARA_BIRIMLERI[para_birimi.upper()]
        except (KeyError, AttributeError):
            raise ValueError("Bilinmeyen para birimi: %r" % (para_birimi,)) from None
        ad, alt = (k, alt_k) if kisa else (uzun, alt_uzun)

    negatif = d < 0
    d = abs(d)
    lira = int(d)
    kurus = int((d - lira) * 100)

    parcalar = []
    if negatif:
        parcalar.append("eksi")
    if lira or not kurus:
        parcalar += [sayi_yaziyla(lira), ad]
    if kurus or sifir_kurus:
        parcalar += [sayi_yaziyla(kurus), alt]

    kelimeler = " ".join(parcalar).split(" ")
    return ayrac.join(_harf(k, harf) for k in kelimeler)


def fatura_yaziyla(tutar, para_birimi="TRY", harf="baslik", on_ek="Yalnız: "):
    """Faturalarda alışılmış "Yalnız: ..." satırını üretir.

    >>> fatura_yaziyla("1.234,56")
    'Yalnız: Bin İki Yüz Otuz Dört Türk Lirası Elli Altı Kuruş'
    >>> fatura_yaziyla(99.9, harf="buyuk", on_ek="#")
    '#DOKSAN DOKUZ TÜRK LİRASI DOKSAN KURUŞ'
    """
    metin = tutar_yaziyla(tutar, para_birimi=para_birimi, harf=harf)
    return _harf(on_ek, harf) + metin
