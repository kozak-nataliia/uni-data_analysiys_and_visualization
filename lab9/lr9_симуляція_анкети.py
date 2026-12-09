"""СИМУЛЯЦІЯ анкети ЛР9 (варіант 6, велосипед) — НЕ справжні респонденти.
Згенеровано ШІ (Claude), бо справжнього опитування не проводили. Коди SIM01…SIM12 позначають симульованих «респондентів».
Модель: кожен симульований респондент має власні пороги («доступна ціна» ≤ свого бюджету, «легкий» ≤ своєї межі ваги,
мінімум передач і років гарантії), важливість 1–5 і оцінює 9 ситуацій за функцією корисності від ціни й ваги з шумом."""
import numpy as np, pandas as pd, json, os

rng = np.random.default_rng(2026)
V = json.load(open(os.path.join('дані', 'lr9_варіанти.json'), encoding='utf-8'))['6']['вибір']
lv = {c['ключ']: c['рівні'] for c in V['критерії']}
rows = []
for k in range(12):
    budget = rng.choice([12, 15, 18, 20, 24, 30], p=[.15, .2, .25, .2, .12, .08])   # тис. грн
    wmax = rng.normal(12.8, 1.3)                                                 # кг
    gmin = rng.choice([1, 3, 7, 9], p=[.15, .25, .4, .2])                         # передач
    wrmin = rng.choice([1, 2, 3], p=[.3, .45, .25])                               # років гарантії
    r = {'респондент': 'SIM%02d' % (k + 1)}
    for x in lv['price']: r['price=%s' % x] = int(x <= budget)
    for x in lv['weight']: r['weight=%s' % x] = int(x <= wmax)
    for x in lv['gears']: r['gears=%s' % x] = int(x >= gmin)
    for x in lv['warranty']: r['warranty=%s' % ('%g' % x)] = int(x >= wrmin)
    imp = {'price': rng.choice([3, 4, 5], p=[.2, .4, .4]), 'weight': rng.choice([2, 3, 4, 5], p=[.2, .35, .3, .15]),
           'gears': rng.choice([1, 2, 3, 4], p=[.2, .35, .3, .15]), 'warranty': rng.choice([2, 3, 4], p=[.3, .45, .25])}
    for c, v in imp.items(): r['важливість_%s' % c] = int(v)
    P, W = [8, 18, 36], [10, 12.5, 17]
    for a in range(3):
        for b in range(3):
            up = 1 / (1 + np.exp((P[a] - budget) / 3))        # наскільки ціна в межах бюджету
            uw = 1 / (1 + np.exp((W[b] - wmax) / 1.2))        # наскільки легкий
            s = 10 * (up ** (imp['price'] / 4)) * (0.35 + 0.65 * uw) + rng.normal(0, 0.8)
            r['оцінка_%d_%d' % (a, b)] = int(np.clip(round(s), 0, 10))
    rows.append(r)
S = pd.DataFrame(rows)
S.to_csv('lr9_відповіді_06.csv', index=False)
print(S.shape); print(S.iloc[:, :8].to_string(index=False))
