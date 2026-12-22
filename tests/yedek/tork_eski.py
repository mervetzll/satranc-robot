"""Eski 5 eksenli kol: statik tork (kg·cm) - eski servolar/eski tutucu, eski servolar/yeni gripper, DS5160/yeni gripper.
Kabuller: kol 3,1 g/cm (alüminyum + kablo); gripper gövdesi+plaka+dişli 79 g, ES3054 20 g, 2 uzun çene 53,2 g, adaptör 5 g.
DS5160: 162 g, 6 V durma torku ~58 kg·cm (ekibin mekanik raporundaki %63 = 36,5 kg·cm oranından).
"""
import math
exec(open('erisim_eski.py', encoding='utf8').read().split("t = harita")[0])
KGM = 0.31
DS5160 = (0.162, 58.0)
SERVOLAR = {
    'eski':   {'dirsek': (0.060, 20.5), 'bilek': (0.055, 11.0), 'donus': (0.0134, 2.2), 'omuz': (0.060, 32.0)},  # DS3218, MG996R, MG90S, DS3235
    'DS5160': {'dirsek': DS5160, 'bilek': DS5160, 'donus': DS5160, 'omuz': DS5160},
}
ESKI_TUTUCU = [(0.0484, 0.020)]
YENI = [(0.079, 0.0501), (0.020, 0.060), (0.0532, 0.1579), (0.005, 0.0)]
def tork(sv, grip, yuk, yuk_d, q):
    th2, q3, q4 = q
    a2, a3, a4 = th2, th2 + q3, th2 + q3 + q4
    e = L2 * math.cos(a2); w = e + L3 * math.cos(a3); f = w + WR * math.cos(a4)
    p = [(KGM * L2, L2 / 2 * math.cos(a2)), (sv['dirsek'][0], e), (KGM * L3, e + L3 / 2 * math.cos(a3)),
         (sv['bilek'][0], w), (sv['donus'][0], w + WR / 2 * math.cos(a4))]
    p += [(m, f + d * math.cos(a4)) for m, d in grip]
    if yuk: p.append((yuk, f + yuk_d * math.cos(a4)))
    T2 = sum(m * x for m, x in p) * 100
    T3 = sum(m * (x - e) for m, x in p[2:]) * 100
    T4 = sum(m * (x - w) for m, x in p[4:]) * 100
    return abs(T2), abs(T3), abs(T4)
def satir(ad, sv, T):
    s = SERVOLAR[sv]; lim = (s['omuz'][1], s['dirsek'][1], s['bilek'][1])
    print(f'   {ad:40}' + '  '.join(f'{n} {t:5.1f} (%{t / l * 100:3.0f})' for n, t, l in zip(('omuz', 'dirsek', 'bilek'), T, lim)))
print('1) En kötü durum: kol ve gripper yatay, tam açık (kg·cm, durma torkuna oran)')
for ad, sv, grip, yuk, yd in (('eski servolar + eski tutucu + 45 g şah', 'eski', ESKI_TUTUCU, 0.045, 0.06),
                              ('eski servolar + yeni gripper + 45 g şah', 'eski', YENI, 0.045, 0.190),
                              ('DS5160 + yeni gripper, yüksüz', 'DS5160', YENI, 0, 0),
                              ('DS5160 + yeni gripper + 45 g şah', 'DS5160', YENI, 0.045, 0.190),
                              ('DS5160 + yeni gripper + 100 g yük', 'DS5160', YENI, 0.100, 0.190)):
    satir(ad, sv, tork(SERVOLAR[sv], grip, yuk, yd, (0, 0, 0)))
print('2) Gerçek çalışma: gripper dik, ulaşılan karelerin hepsi, üç yükseklik, şah taşınırken en kötü değer')
for sv in ('eski', 'DS5160'):
    en = [0, 0, 0]; nerede = [''] * 3
    for r in range(1, 9):
        for f in range(8):
            for ek in (0, 0.05, 0.10):
                d, _ = ik(*kare(f, r), ek)
                if not d: continue
                T = tork(SERVOLAR[sv], YENI, 0.045, 0.190, tuple(math.radians(d[k]) for k in ('j2', 'j3', 'j4')))
                for i in range(3):
                    if T[i] > en[i]: en[i] = T[i]; nerede[i] = 'abcdefgh'[f] + str(r)
    s = SERVOLAR[sv]
    print(f'   {sv:7} servolar: ' + '  '.join(f'{n} {t:5.1f} (%{t / s[k][1] * 100:.0f}, {w})'
                                     for n, k, t, w in zip(('omuz', 'dirsek', 'bilek'), ('omuz', 'dirsek', 'bilek'), en, nerede)))
toplam = 4 * 0.162 + 0.162 + 0.020
print(f'3) Servo kütlesi: 5 × DS5160 + ES3054 = {toplam * 1000:.0f} g (eski: {(0.055+0.060+0.060+0.055+0.0134+0.0134)*1000:.0f} g)')
