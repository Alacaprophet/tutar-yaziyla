'use strict';

// tutar-yaziyla — Python paketinin JS karşılığı.
// Büyük sayılar (milyar, trilyon...) Number'a sığmadığı için içeride BigInt
// kullanıyoruz. Dışarıdan number, string ya da bigint verebilirsiniz.

const BIRLER = ['', 'bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz'];
const ONLAR = ['', 'on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan'];
const BIRIMLER = ['', 'bin', 'milyon', 'milyar', 'trilyon', 'katrilyon', 'kentilyon'];
const SINIR = 1000n ** BigInt(BIRIMLER.length); // 10^21

const PARA_BIRIMLERI = {
  TRY: ['Türk lirası', 'kuruş', 'TL', 'Kr'],
  USD: ['Amerikan doları', 'sent', 'USD', 'Cent'],
  EUR: ['avro', 'sent', 'EUR', 'Cent'],
  GBP: ['İngiliz sterlini', 'peni', 'GBP', 'Pence'],
};

// toUpperCase('tr') da var ama her ortamda (eski Android WebView, bazı
// sunucusuz runtime'lar) ICU tam gelmeyebiliyor. Elle yapmak daha garanti.
function trBuyuk(s) {
  return s.replace(/i/g, 'İ').replace(/ı/g, 'I').toUpperCase();
}

function trKucuk(s) {
  return s.replace(/İ/g, 'i').replace(/I/g, 'ı').toLowerCase();
}

function trBaslik(s) {
  return s.split(' ').map(k => trBuyuk(k.slice(0, 1)) + k.slice(1)).join(' ');
}

function uclu(n) {
  const yuz = Math.floor(n / 100);
  const on = Math.floor((n % 100) / 10);
  const bir = n % 10;
  const k = [];
  if (yuz) {
    if (yuz > 1) k.push(BIRLER[yuz]);
    k.push('yüz');
  }
  if (on) k.push(ONLAR[on]);
  if (bir) k.push(BIRLER[bir]);
  return k;
}

function toBigInt(n) {
  if (typeof n === 'bigint') return n;
  if (typeof n === 'number' && Number.isSafeInteger(n)) return BigInt(n);
  if (typeof n === 'string' && /^-?\d+$/.test(n.trim())) return BigInt(n.trim());
  throw new TypeError(`sayiYaziyla tam sayı bekler, ${n} geldi`);
}

function sayiYaziyla(input) {
  let n = toBigInt(input);
  if (n === 0n) return 'sıfır';
  if (n < 0n) return 'eksi ' + sayiYaziyla(-n);
  if (n >= SINIR) throw new RangeError('Sayı çok büyük (en fazla 10^21 - 1)');

  const gruplar = [];
  let i = 0;
  while (n > 0n) {
    const u = Number(n % 1000n);
    n /= 1000n;
    if (u) {
      const k = (i === 1 && u === 1) ? ['bin'] : uclu(u).concat(i ? [BIRIMLER[i]] : []);
      gruplar.push(k.join(' '));
    }
    i++;
  }
  return gruplar.reverse().join(' ');
}

const DEGERLER = {};
BIRLER.forEach((k, v) => { if (k) DEGERLER[k] = v; });
ONLAR.forEach((k, v) => { if (k) DEGERLER[k] = v * 10; });
const CARPANLAR = {};
BIRIMLER.forEach((k, i) => { if (k) CARPANLAR[k] = 1000n ** BigInt(i); });

// Sonuç Number.MAX_SAFE_INTEGER'ı aşarsa BigInt, aşmazsa number döner.
function yazidanSayiya(metin) {
  if (typeof metin !== 'string' || !metin.trim()) throw new Error('Boş metin');
  let kelimeler = trKucuk(metin).trim().split(/\s+/);
  let isaret = 1n;
  if (kelimeler[0] === 'eksi') {
    isaret = -1n;
    kelimeler = kelimeler.slice(1);
  }
  if (kelimeler.length === 1 && kelimeler[0] === 'sıfır') return 0;

  const hata = () => new Error(`Sayı olarak okunamadı: ${metin}`);
  let toplam = 0n;
  let mevcut = 0n;
  let son = null;
  let sonCarpan = SINIR;

  for (const k of kelimeler) {
    const deger = DEGERLER[k];
    if (deger !== undefined && deger < 10) {
      if (![null, 'yuz', 'on'].includes(son)) throw hata();
      mevcut += BigInt(deger);
      son = 'bir';
    } else if (deger !== undefined) {
      if (![null, 'yuz'].includes(son)) throw hata();
      mevcut += BigInt(deger);
      son = 'on';
    } else if (k === 'yüz') {
      if (![null, 'bir'].includes(son) || mevcut >= 10n) throw hata();
      mevcut = (mevcut || 1n) * 100n;
      son = 'yuz';
    } else if (CARPANLAR[k] !== undefined) {
      const carpan = CARPANLAR[k];
      if (carpan >= sonCarpan) throw hata();
      toplam += (mevcut || 1n) * carpan;
      mevcut = 0n;
      son = null;
      sonCarpan = carpan;
    } else {
      throw new Error(`Tanınmayan kelime: ${k}`);
    }
  }
  const sonuc = isaret * (toplam + mevcut);
  const max = BigInt(Number.MAX_SAFE_INTEGER);
  return (sonuc <= max && sonuc >= -max) ? Number(sonuc) : sonuc;
}

// Tutarı "işaret, tam kısım (BigInt), kuruş (0-99)" olarak döndürür.
// Yuvarlama Python'daki Decimal ROUND_HALF_UP ile aynı: 1.005 -> 1.01
function tutarParcala(tutar) {
  let s;
  if (typeof tutar === 'bigint') {
    s = tutar.toString();
  } else if (typeof tutar === 'number') {
    if (!Number.isFinite(tutar)) throw new Error(`Tutar sonlu bir sayı olmalı: ${tutar}`);
    // String(1e-7) "1e-7" verir; bu kadar küçük tutar zaten 0 kuruşa yuvarlanır
    s = Math.abs(tutar) < 1e-6 ? '0' : String(tutar);
  } else if (typeof tutar === 'string') {
    s = tutar.trim().replace(/\s/g, '').replace(/₺|TL|tl/g, '');
    if (s.includes(',')) s = s.replace(/\./g, '').replace(',', '.');
  } else {
    throw new TypeError(`Tutar anlaşılamadı: ${tutar}`);
  }

  const m = /^([+-]?)(\d*)(?:\.(\d*))?$/.exec(s);
  if (!m || (m[2] === '' && !m[3])) throw new Error(`Tutar anlaşılamadı: ${tutar}`);

  const frac = (m[3] || '').padEnd(3, '0');
  let kurusToplam = BigInt(m[2] || '0') * 100n + BigInt(frac.slice(0, 2));
  if (Number(frac[2]) >= 5) kurusToplam += 1n;

  return {
    negatif: m[1] === '-' && kurusToplam > 0n,
    lira: kurusToplam / 100n,
    kurus: Number(kurusToplam % 100n),
  };
}

function harfUygula(metin, harf) {
  if (harf === 'kucuk') return metin;
  if (harf === 'buyuk') return trBuyuk(metin);
  if (harf === 'baslik') return trBaslik(metin);
  throw new Error("harf 'kucuk', 'buyuk' veya 'baslik' olmalı");
}

function tutarYaziyla(tutar, {
  paraBirimi = 'TRY', kisa = false, harf = 'kucuk', ayrac = ' ', sifirKurus = false,
} = {}) {
  const { negatif, lira, kurus } = tutarParcala(tutar);

  let ad, alt;
  if (Array.isArray(paraBirimi)) {
    [ad, alt] = paraBirimi;
  } else {
    const p = typeof paraBirimi === 'string' && PARA_BIRIMLERI[paraBirimi.toUpperCase()];
    if (!p) throw new Error(`Bilinmeyen para birimi: ${paraBirimi}`);
    [ad, alt] = kisa ? [p[2], p[3]] : [p[0], p[1]];
  }

  const parcalar = [];
  if (negatif) parcalar.push('eksi');
  if (lira || !kurus) parcalar.push(sayiYaziyla(lira), ad);
  if (kurus || sifirKurus) parcalar.push(sayiYaziyla(kurus), alt);

  return parcalar.join(' ').split(' ').map(k => harfUygula(k, harf)).join(ayrac);
}

function faturaYaziyla(tutar, { paraBirimi = 'TRY', harf = 'baslik', onEk = 'Yalnız: ' } = {}) {
  return harfUygula(onEk, harf) + tutarYaziyla(tutar, { paraBirimi, harf });
}

module.exports = {
  sayiYaziyla, tutarYaziyla, faturaYaziyla, yazidanSayiya,
  trBuyuk, trKucuk, trBaslik, PARA_BIRIMLERI,
};
