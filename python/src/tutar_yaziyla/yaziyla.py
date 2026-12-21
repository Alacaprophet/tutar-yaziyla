"""Tam sayı <-> Türkçe yazı dönüşümü."""

BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
BIRIMLER = ["", "bin", "milyon", "milyar", "trilyon", "katrilyon", "kentilyon"]

_SINIR = 1000 ** len(BIRIMLER)  # 10^21, bundan büyüğüne ad vermiyoruz


def _uclu(n):
    """0-999 arası sayıyı kelime listesine çevirir."""
    yuz, kalan = divmod(n, 100)
    on, bir = divmod(kalan, 10)
    kelimeler = []
    if yuz:
        # "bir yüz" denmez, sadece "yüz"
        if yuz > 1:
            kelimeler.append(BIRLER[yuz])
        kelimeler.append("yüz")
    if on:
        kelimeler.append(ONLAR[on])
    if bir:
        kelimeler.append(BIRLER[bir])
    return kelimeler


def sayi_yaziyla(n):
    """Tam sayıyı Türkçe yazıya çevirir.

    >>> sayi_yaziyla(0)
    'sıfır'
    >>> sayi_yaziyla(1001)
    'bin bir'
    >>> sayi_yaziyla(1000000)
    'bir milyon'
    >>> sayi_yaziyla(-45)
    'eksi kırk beş'
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("sayi_yaziyla tam sayı bekler, %s geldi" % type(n).__name__)
    if n == 0:
        return "sıfır"
    if n < 0:
        return "eksi " + sayi_yaziyla(-n)
    if n >= _SINIR:
        raise ValueError("Sayı çok büyük (en fazla 10^21 - 1)")

    gruplar = []
    i = 0
    while n:
        n, uclu = divmod(n, 1000)
        if uclu:
            if i == 1 and uclu == 1:
                kelimeler = ["bin"]  # "bir bin" denmez
            else:
                kelimeler = _uclu(uclu) + ([BIRIMLER[i]] if i else [])
            gruplar.append(" ".join(kelimeler))
        i += 1
    return " ".join(reversed(gruplar))


_DEGERLER = {k: v for v, k in enumerate(BIRLER) if k}
_DEGERLER.update({k: v * 10 for v, k in enumerate(ONLAR) if k})
_DEGERLER["sıfır"] = 0
_CARPANLAR = {k: 1000 ** i for i, k in enumerate(BIRIMLER) if k}


def yazidan_sayiya(metin):
    """Türkçe yazılmış sayıyı tam sayıya çevirir.

    Kelimeler boşlukla ayrılmış olmalı. Büyük/küçük harf fark etmez.

    >>> yazidan_sayiya("iki yüz elli bin üç")
    250003
    >>> yazidan_sayiya("Bin Dokuz Yüz Yirmi Üç")
    1923
    """
    if not isinstance(metin, str) or not metin.strip():
        raise ValueError("Boş metin")

    kelimeler = tr_kucuk(metin).split()
    isaret = 1
    if kelimeler[0] == "eksi":
        isaret = -1
        kelimeler = kelimeler[1:]

    if kelimeler == ["sıfır"]:
        return 0

    toplam = 0
    mevcut = 0          # içinde bulunduğumuz üçlü grup (0-999)
    son = None          # gruptaki son kelimenin türü: "bir", "on", "yuz"
    son_carpan = _SINIR

    def hata():
        return ValueError("Sayı olarak okunamadı: %r" % metin)

    for k in kelimeler:
        if k in _DEGERLER and _DEGERLER[k] < 10 and k != "sıfır":
            if son not in (None, "yuz", "on"):
                raise hata()          # "beş beş"
            mevcut += _DEGERLER[k]
            son = "bir"
        elif k in _DEGERLER and _DEGERLER[k] >= 10:
            if son not in (None, "yuz"):
                raise hata()          # "beş on", "on yirmi"
            mevcut += _DEGERLER[k]
            son = "on"
        elif k == "yüz":
            if son not in (None, "bir") or mevcut >= 10:
                raise hata()          # "yüz yüz", "on yüz"
            mevcut = (mevcut or 1) * 100
            son = "yuz"
        elif k in _CARPANLAR:
            carpan = _CARPANLAR[k]
            if carpan >= son_carpan:  # "bin milyon"
                raise hata()
            toplam += (mevcut or 1) * carpan
            mevcut = 0
            son = None
            son_carpan = carpan
        else:
            raise ValueError("Tanınmayan kelime: %r" % k)
    return isaret * (toplam + mevcut)


# Python'un str.upper() / lower() Türkçe i/ı ayrımını bilmez:
# "i".upper() -> "I" (doğrusu İ), "I".lower() -> "i" (doğrusu ı)

def tr_buyuk(metin):
    """Türkçe kurallarıyla büyük harf: "iki" -> "İKİ", "kırk" -> "KIRK"."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def tr_kucuk(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower()


def tr_baslik(metin):
    """Her kelimenin ilk harfi büyük: "iki yüz" -> "İki Yüz"."""
    return " ".join(tr_buyuk(k[:1]) + k[1:] for k in metin.split(" "))
