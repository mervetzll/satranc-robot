"""Eski kol: statik tork, eski gripper ile yeni uzun çeneli gripper karşılaştırması (kg·cm)."""
import math
exec(open('erisim_eski.py',encoding='utf8').read().split("t = harita")[0])
KGM = 0.31                       # alüminyum kol 2,5 g/cm + kablo 0,6 g/cm
M_DIRSEK, M_BILEK, M_DONUS = 0.060, 0.055, 0.0134   # DS3218, MG996R, MG90S
STALL = {'omuz (DS3235)': 32.0, 'dirsek (DS3218)': 20.5, 'bilek (MG996R)': 11.0}
# Gripper parçaları: (kütle kg, J5 flanşından eksen boyunca uzaklık m)
ESKI = [(0.0484, 0.020)]                                   # 35 g gövde + MG90S tutucu servosu
YENI = [(0.079, 0.0501), (0.020, 0.060), (0.0532, 0.1579), (0.005, 0.0)]  # gövde+plaka+dişli, ES3054, 2 çene, adaptör
def parcalar(grip, yuk, yuk_d, q):
    """q = (omuz, dirsek, bilek) mutlak açılar değil: th2, q3, q4 (rad). Döner: (kütle, x) listesi (omuzdan yatay)."""
    th2, q3, q4 = q
    a2, a3, a4 = th2, th2 + q3, th2 + q3 + q4
    e = L2 * math.cos(a2); w = e + L3 * math.cos(a3); f = w + WR * math.cos(a4)
    out = [(KGM * L2, L2 / 2 * math.cos(a2)), (M_DIRSEK, e), (KGM * L3, e + L3 / 2 * math.cos(a3)), (M_BILEK, w),
           (M_DONUS, w + WR / 2 * math.cos(a4))]
    out += [(m, f + d * math.cos(a4)) for m, d in grip]
    if yuk: out.append((yuk, f + yuk_d * math.cos(a4)))
    return out, e, w
def tork(grip, yuk, yuk_d, q):
    p, e, w = parcalar(grip, yuk, yuk_d, q)
    T2 = sum(m * x for m, x in p) * 100
    T3 = sum(m * (x - e) for m, x in p[2:]) * 100   # dirsekten sonraki parçalar
    T4 = sum(m * (x - w) for m, x in p[4:]) * 100
    return abs(T2), abs(T3), abs(T4)
YATAY = (0.0, 0.0, 0.0)
print('1) En kötü durum: kol ve gripper yatay, tam açık')
for ad, grip, yuk, yd in (('eski gripper, yüksüz', ESKI, 0, 0), ('eski gripper + 45 g şah', ESKI, 0.045, 0.06),
                          ('yeni gripper, yüksüz', YENI, 0, 0), ('yeni gripper + 45 g şah', YENI, 0.045, 0.190),
                          ('yeni gripper + 100 g yük', YENI, 0.100, 0.190)):
    T = tork(grip, yuk, yd, YATAY)
    print(f'   {ad:28}' + '  '.join(f'{k.split()[0]} {t:5.1f} (%{t / s * 100:3.0f})' for (k, s), t in zip(STALL.items(), T)))
print('2) Gerçek çalışma: gripper dik, 64 karenin hepsi ve üç yükseklik, şah taşınırken en kötü değer')
en = [0, 0, 0]; nerede = ['', '', '']
for r in range(1, 9):
    for f in range(8):
        for ek in (0, 0.05, 0.10):
            d, _ = ik(*kare(f, r), ek)
            if not d: continue
            q = (math.radians(d['j2']), math.radians(d['j3']), math.radians(d['j4']))
            T = tork(YENI, 0.045, 0.190, q)
            for i in range(3):
                if T[i] > en[i]: en[i] = T[i]; nerede[i] = 'abcdefgh'[f] + str(r) + f' +{int(ek*1000)} mm'
for (k, s), t, n in zip(STALL.items(), en, nerede):
    print(f'   {k:18} {t:5.1f} kg·cm  durma torkunun %{t / s * 100:.0f}  ({n})')
