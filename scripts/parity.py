"""Python ve JS sürümlerini aynı girdilerle çalıştırıp karşılaştırır.

    python scripts/parity.py
"""

import json
import os
import random
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python", "src"))

from tutar_yaziyla import sayi_yaziyla, tutar_yaziyla  # noqa: E402

JS = r"""
const t = require(process.argv[1]);
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = cases.map(([kind, v]) => {
  try {
    return kind === 'sayi' ? t.sayiYaziyla(v) : t.tutarYaziyla(v, { kisa: true, harf: 'baslik' });
  } catch (e) { return 'HATA'; }
});
process.stdout.write(JSON.stringify(out));
"""


def py_run(kind, v):
    try:
        if kind == "sayi":
            return sayi_yaziyla(int(v))
        return tutar_yaziyla(v, kisa=True, harf="baslik")
    except (ValueError, TypeError):
        return "HATA"


def main():
    rng = random.Random(2023)
    cases = [["sayi", str(rng.randrange(10 ** rng.randint(1, 21)))] for _ in range(10000)]
    for _ in range(10000):
        lira = rng.randrange(10 ** rng.randint(0, 12))
        kurus = rng.randint(0, 999)
        cases.append(["tutar", "%d.%03d" % (lira, kurus)])
        cases.append(["tutar", "{:,}".format(lira).replace(",", ".") + ",%02d" % (kurus % 100)])
    cases += [["tutar", s] for s in ["", "abc", "1,2,3", "-0,004", "₺12,5", "1.005", "2.675"]]

    py = [py_run(k, v) for k, v in cases]
    res = subprocess.run(["node", "-e", JS, os.path.join(ROOT, "js")],
                         input=json.dumps(cases), capture_output=True, text=True, check=True)
    js = json.loads(res.stdout)

    diffs = [(c, a, b) for c, a, b in zip(cases, py, js) if a != b]
    print("%d girdi denendi, %d fark" % (len(cases), len(diffs)))
    for c, a, b in diffs[:10]:
        print("  %r\n    py: %s\n    js: %s" % (c, a, b))
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
