"""Eski 5 eksenli kol (L1 100, L2 240, L3 300 mm; taban tahtadan 95 mm) + yeni uzun çeneli gripper, dik iniş."""
import math, sys
L1, L2, L3 = 0.10, 0.24, 0.30
WR = 0.042                 # bilek eğim ekseni -> bilek dönüş (J5) ekseni
L4 = WR + 0.2214           # bilek ekseni -> taş tabanı (yeni gripper, tutarken)
S, GAP = 0.05, 0.095
UPPER_H, FORE_H = 0.036, 0.030
ENGEL = 0.100              # 95 mm şah + 5 mm
LIM = {'j1': (-90, 90), 'j2': (0, 180), 'j3': (-180, 0), 'j4': (-180, 0)}
def kare(f, r):            # taban çerçevesi: ileri +x; 8. sıra tabana en yakın
    x = GAP + S * (8 - r) + S / 2
    y = (f - 3.5) * S
    return x, y
def ik(x, y, z, L4=L4, tilt=0.0):
    th1 = math.degrees(math.atan2(y, x)); r = math.hypot(x, y)
    ph4 = -math.pi / 2 + math.radians(tilt)
    wr, dz = r - L4 * math.cos(ph4), z - L4 * math.sin(ph4) - L1
    D = math.hypot(wr, dz)
    if D > L2 + L3: return None, f'kol {D*1000:.0f} mm uzanmalı, boyu {(L2+L3)*1000:.0f} mm'
    a = math.atan2(dz, wr); b = math.acos(max(-1, min(1, (L2**2 + D**2 - L3**2) / (2 * L2 * D))))
    th2 = a + b; ex, ez = L2 * math.cos(th2), L2 * math.sin(th2)
    ph3 = math.atan2(dz - ez, wr - ex); q3 = ph3 - th2; q4 = ph4 - ph3
    q3 = (q3 + math.pi) % (2*math.pi) - math.pi; q4 = (q4 + math.pi) % (2*math.pi) - math.pi
    d = dict(j1=th1, j2=math.degrees(th2), j3=math.degrees(q3), j4=math.degrees(q4))
    for k, (lo, hi) in LIM.items():
        if not lo - 1e-6 <= d[k] <= hi + 1e-6: return None, f'{k} {d[k]:.0f}° olmalı, aralık {lo}..{hi}°'
    # linkler taşların üstünden geçerken (tahta bölgesi: r >= GAP) 100 mm'nin altına inmesin
    pts = [(0, L1, ex, L1 + ez, UPPER_H/2, 'üst kol'), (ex, L1 + ez, wr, L1 + dz, FORE_H/2, 'ön kol')]
    for x0, z0, x1, z1, hh, ad in pts:
        for i in range(31):
            t = i / 30; xx = x0 + (x1 - x0) * t; zz = z0 + (z1 - z0) * t
            if xx >= GAP - 0.01 and zz - hh < ENGEL:
                return None, f'{ad} taşların tepesine çarpar ({(zz-hh)*1000:.0f} mm)'
    return d, ''
def erisim(f, r, **kw):
    x, y = kare(f, r)
    for ek, ad in ((0, 'tutma'), (0.05, 'kaldırma'), (0.10, 'taşıma')):
        d, n = ik(x, y, ek, **kw)
        if d is None: return False, f'{ad}: {n}'
    return True, ''
def harita(baslik, **kw):
    print(baslik); print('      a  b  c  d  e  f  g  h   (8. sıra tabana en yakın)')
    tum = {}
    for r in range(8, 0, -1):
        row = []
        for f in range(8):
            ok, n = erisim(f, r, **kw); tum['abcdefgh'[f] + str(r)] = (ok, n); row.append('✓' if ok else '✗')
        print(f'  {r}   ' + '  '.join(row))
    n = sum(v[0] for v in tum.values()); print(f'  ulaşılan {n}/64')
    return tum
t = harita('YENİ GRIPPER, dik iniş:')
for k, (ok, n) in t.items():
    if not ok: print(f'   ✗ {k}: {n}')
