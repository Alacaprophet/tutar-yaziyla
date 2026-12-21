# Katkı rehberi

```bash
cd python && pip install -e . pytest && pytest
cd js && npm test
python scripts/parity.py   # iki sürüm aynı çıktıyı veriyor mu
```

- Python ve JS sürümleri aynı davranmalı. Bir tarafı değiştiren PR diğerini de güncellemeli.
- Bağımlılık eklemeyin.
- Yazım kuralı değişikliklerinde (ör. "bir bin" / "bin") kaynak gösterin: TDK yazım kılavuzu,
  bir muhasebe programının çıktısı vb.
- README kökte; yayın sırasında `python/` ve `js/` içine kopyalanıyor.

Katkıya açık konular: sıra sayıları (birinci, ikinci), üleştirme sayıları (birer, ikişer),
yazıdan sayıya çevirmede bitişik yazımı ("bindokuzyüz") okuma.
