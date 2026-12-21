import random
from decimal import Decimal

import pytest

from tutar_yaziyla import (
    fatura_yaziyla, sayi_yaziyla, tr_baslik, tr_buyuk, tutar_yaziyla,
    yazidan_sayiya,
)


@pytest.mark.parametrize("n, beklenen", [
    (0, "sıfır"),
    (1, "bir"),
    (10, "on"),
    (11, "on bir"),
    (40, "kırk"),
    (99, "doksan dokuz"),
    (100, "yüz"),
    (101, "yüz bir"),
    (200, "iki yüz"),
    (999, "dokuz yüz doksan dokuz"),
    (1000, "bin"),
    (1001, "bin bir"),
    (1100, "bin yüz"),
    (1923, "bin dokuz yüz yirmi üç"),
    (2000, "iki bin"),
    (10000, "on bin"),
    (11000, "on bir bin"),
    (100000, "yüz bin"),
    (101000, "yüz bir bin"),
    (1000000, "bir milyon"),
    (1001000, "bir milyon bin"),
    (1000001, "bir milyon bir"),
    (2500000000, "iki milyar beş yüz milyon"),
    (10 ** 12, "bir trilyon"),
    (10 ** 18, "bir kentilyon"),
    (-7, "eksi yedi"),
])
def test_sayi_yaziyla(n, beklenen):
    assert sayi_yaziyla(n) == beklenen


def test_sinirlar():
    sayi_yaziyla(10 ** 21 - 1)
    with pytest.raises(ValueError):
        sayi_yaziyla(10 ** 21)
    with pytest.raises(TypeError):
        sayi_yaziyla(1.5)
    with pytest.raises(TypeError):
        sayi_yaziyla(True)


def test_gidis_donus():
    rng = random.Random(1453)
    sayilar = list(range(0, 2100)) + [rng.randrange(10 ** rng.randint(3, 20)) for _ in range(5000)]
    for n in sayilar:
        assert yazidan_sayiya(sayi_yaziyla(n)) == n, n
        assert yazidan_sayiya(sayi_yaziyla(-n)) == -n, n


@pytest.mark.parametrize("metin", [
    "beş beş", "on yirmi", "yüz yüz", "on yüz", "bin milyon", "bin bin",
    "elma", "", "   ",
])
def test_yazidan_sayiya_hatali(metin):
    with pytest.raises(ValueError):
        yazidan_sayiya(metin)


def test_yazidan_sayiya_harf_duyarsiz():
    assert yazidan_sayiya("BİN DOKUZ YÜZ YİRMİ ÜÇ") == 1923
    assert yazidan_sayiya("Kırk Altı") == 46
    assert yazidan_sayiya("KIRK ALTI") == 46


# --- Tutar ------------------------------------------------------------------

@pytest.mark.parametrize("tutar, beklenen", [
    (0, "sıfır Türk lirası"),
    (1, "bir Türk lirası"),
    (0.5, "elli kuruş"),
    (0.01, "bir kuruş"),
    (1234.56, "bin iki yüz otuz dört Türk lirası elli altı kuruş"),
    ("1.234,56", "bin iki yüz otuz dört Türk lirası elli altı kuruş"),
    ("1234.56", "bin iki yüz otuz dört Türk lirası elli altı kuruş"),
    ("₺1.000,00", "bin Türk lirası"),
    ("250 TL", "iki yüz elli Türk lirası"),
    (Decimal("10.10"), "on Türk lirası on kuruş"),
    (-5.25, "eksi beş Türk lirası yirmi beş kuruş"),
])
def test_tutar(tutar, beklenen):
    assert tutar_yaziyla(tutar) == beklenen


def test_yuvarlama_float_hatasina_dusmez():
    # 1.005 float olarak 1.00499999... ama kullanıcı 1.005 yazdı
    assert tutar_yaziyla(1.005) == "bir Türk lirası bir kuruş"
    assert tutar_yaziyla(2.675) == "iki Türk lirası altmış sekiz kuruş"
    assert tutar_yaziyla(0.004) == "sıfır Türk lirası"
    assert tutar_yaziyla(-0.004) == "sıfır Türk lirası"   # "eksi sıfır" olmamalı
    assert tutar_yaziyla(0.995) == "bir Türk lirası"


def test_para_birimleri():
    assert tutar_yaziyla(12.5, "USD") == "on iki Amerikan doları elli sent"
    assert tutar_yaziyla(3, "eur") == "üç avro"
    assert tutar_yaziyla(1, "GBP", harf="baslik") == "Bir İngiliz Sterlini"
    assert tutar_yaziyla(7, ("dinar", "fils")) == "yedi dinar"
    with pytest.raises(ValueError):
        tutar_yaziyla(1, "XYZ")


def test_bicimler():
    assert tutar_yaziyla(1234.5, kisa=True) == "bin iki yüz otuz dört TL elli Kr"
    assert tutar_yaziyla(1234.5, kisa=True, harf="baslik", ayrac="") == "BinİkiYüzOtuzDörtTLElliKr"
    assert tutar_yaziyla(41.6, harf="buyuk") == "KIRK BİR TÜRK LİRASI ALTMIŞ KURUŞ"
    assert tutar_yaziyla(5, sifir_kurus=True) == "beş Türk lirası sıfır kuruş"
    with pytest.raises(ValueError):
        tutar_yaziyla(5, harf="yanlis")


def test_fatura():
    assert fatura_yaziyla("1.234,56") == "Yalnız: Bin İki Yüz Otuz Dört Türk Lirası Elli Altı Kuruş"
    assert fatura_yaziyla(99.9, harf="buyuk", on_ek="#") == "#DOKSAN DOKUZ TÜRK LİRASI DOKSAN KURUŞ"
    assert fatura_yaziyla(10, harf="buyuk") == "YALNIZ: ON TÜRK LİRASI"


@pytest.mark.parametrize("bozuk", ["abc", "", "1,2,3", float("nan"), float("inf"), None, True])
def test_bozuk_tutar(bozuk):
    with pytest.raises((ValueError, TypeError)):
        tutar_yaziyla(bozuk)


def test_turkce_harf():
    assert tr_buyuk("ışık iğne") == "IŞIK İĞNE"
    assert tr_baslik("iki ılık") == "İki Ilık"
