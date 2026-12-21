'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const t = require('..');

test('sayiYaziyla', () => {
  const ornekler = [
    [0, 'sıfır'], [11, 'on bir'], [100, 'yüz'], [101, 'yüz bir'], [1000, 'bin'],
    [1001, 'bin bir'], [1923, 'bin dokuz yüz yirmi üç'], [11000, 'on bir bin'],
    [100000, 'yüz bin'], [361153, 'üç yüz altmış bir bin yüz elli üç'],
    [1000000, 'bir milyon'], [-7, 'eksi yedi'],
    [10n ** 18n, 'bir kentilyon'], ['2500000000', 'iki milyar beş yüz milyon'],
  ];
  for (const [n, beklenen] of ornekler) assert.equal(t.sayiYaziyla(n), beklenen, String(n));
  assert.throws(() => t.sayiYaziyla(10n ** 21n), RangeError);
  assert.throws(() => t.sayiYaziyla(1.5), TypeError);
});

test('gidiş-dönüş', () => {
  for (let n = 0; n < 3000; n++) assert.equal(t.yazidanSayiya(t.sayiYaziyla(n)), n);
  const buyuk = 987654321987654321n;
  assert.equal(t.yazidanSayiya(t.sayiYaziyla(buyuk)), buyuk);
  assert.equal(t.yazidanSayiya('BİN DOKUZ YÜZ YİRMİ ÜÇ'), 1923);
  assert.equal(t.yazidanSayiya('eksi kırk'), -40);
  for (const bozuk of ['beş beş', 'on yirmi', 'yüz yüz', 'bin milyon', 'elma', '']) {
    assert.throws(() => t.yazidanSayiya(bozuk), undefined, bozuk);
  }
});

test('tutarYaziyla', () => {
  assert.equal(t.tutarYaziyla(1234.56), 'bin iki yüz otuz dört Türk lirası elli altı kuruş');
  assert.equal(t.tutarYaziyla('1.234,56'), 'bin iki yüz otuz dört Türk lirası elli altı kuruş');
  assert.equal(t.tutarYaziyla('₺1.000,00'), 'bin Türk lirası');
  assert.equal(t.tutarYaziyla(0.5), 'elli kuruş');
  assert.equal(t.tutarYaziyla(0), 'sıfır Türk lirası');
  assert.equal(t.tutarYaziyla(-5.25), 'eksi beş Türk lirası yirmi beş kuruş');
});

test('yuvarlama', () => {
  assert.equal(t.tutarYaziyla(1.005), 'bir Türk lirası bir kuruş');
  assert.equal(t.tutarYaziyla(2.675), 'iki Türk lirası altmış sekiz kuruş');
  assert.equal(t.tutarYaziyla(-0.004), 'sıfır Türk lirası');
  assert.equal(t.tutarYaziyla(0.995), 'bir Türk lirası');
});

test('biçimler ve para birimleri', () => {
  assert.equal(t.tutarYaziyla(1234.5, { kisa: true, harf: 'baslik', ayrac: '' }), 'BinİkiYüzOtuzDörtTLElliKr');
  assert.equal(t.tutarYaziyla(41.6, { harf: 'buyuk' }), 'KIRK BİR TÜRK LİRASI ALTMIŞ KURUŞ');
  assert.equal(t.tutarYaziyla(12.5, { paraBirimi: 'USD' }), 'on iki Amerikan doları elli sent');
  assert.equal(t.tutarYaziyla(7, { paraBirimi: ['dinar', 'fils'] }), 'yedi dinar');
  assert.throws(() => t.tutarYaziyla(1, { paraBirimi: 'XYZ' }));
  assert.equal(t.faturaYaziyla('1.234,56'), 'Yalnız: Bin İki Yüz Otuz Dört Türk Lirası Elli Altı Kuruş');
  assert.equal(t.faturaYaziyla(10, { harf: 'buyuk' }), 'YALNIZ: ON TÜRK LİRASI');
});

test('bozuk girdiler', () => {
  for (const bozuk of ['abc', '', '1,2,3', NaN, Infinity, null, true]) {
    assert.throws(() => t.tutarYaziyla(bozuk), undefined, String(bozuk));
  }
});
