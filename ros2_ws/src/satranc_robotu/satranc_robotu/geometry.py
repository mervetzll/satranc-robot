"""Satranç robotunun geometrisi: tahta, taşlar, bölmeler ve ters kinematik.

Tarayıcı simülatöründeki hesapların aynısıdır; tek fark uzunlukların metre olmasıdır.
Koordinatlar: tahtanın merkezi (0, 0), x ekseni a → h sütunu, y ekseni 1 → 8. sıra,
z ekseni yukarı (zemin = 0). Robot 8. sıranın arkasında durur ve tahtaya (−y) bakar.
"""
import math
from dataclasses import dataclass

FILES = 'abcdefgh'

# YEDEK TASARIM: RoboChess taşları (RoboChess_Taslar STL, keçe dahil): boy ve taban çapı, metre.
# Uzun çeneler her taşı aynı Ø22 halkadan (tabandan 14,5-23 mm) tutar.
REAL_PIECE = {
    'K': (0.095, 0.040), 'Q': (0.085, 0.036), 'B': (0.070, 0.030),
    'N': (0.060, 0.030), 'R': (0.055, 0.027), 'P': (0.050, 0.024),
}
RING_D = 0.022
RING_Z = (0.0145, 0.023)
GRIP_OPEN = 0.0063      # çene eklemi: açık (her çene 7,3 mm dışarı)
GRIP_CLOSE = -0.0008    # kapalı: ped halkayı 1,3 mm sıkar

# Staunton oranları: (boy / kare kenarı, taban çapı / kare kenarı)
PIECE = {
    'K': (1.75, 0.78), 'Q': (1.55, 0.76), 'B': (1.30, 0.70),
    'N': (1.20, 0.70), 'R': (1.05, 0.70), 'P': (0.95, 0.60),
}


def _wrap(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a <= -math.pi:
        a += 2 * math.pi
    return a


@dataclass
class Geometry:
    s: float = 0.05            # kare kenarı
    base_gap: float = 0.095    # taban merkezi → tahta kenarı
    zone_gap: float = 0.03     # Boardson: yan tepsiler tahtadan 30 mm uzakta
    zone_cols: int = 4         # 4×4 bölme: yenebilecek 15 taşın hepsi sığar
    zone_rows: int = 4
    board_top: float = 0.001   # karelerin renkli plakası 1 mm; taşlar Boardson ızgarasının içinde masada durur
    L1: float = 0.10           # zemin → omuz ekseni
    L2: float = 0.24           # üst kol
    L3: float = 0.30           # ön kol
    L4: float = 0.2634         # bilek ekseni → taşın tabanı (uzun çeneli gripper, J5 flanşı 42 mm + 221,4 mm)
    tilt_deg: float = 0.0      # uzun çene dik inmeli: 1° eğimde bile hedef/komşu taşa çarpar (egim testi)
    tilt_near_deg: float = 0.0
    grasp_frac: float = 0.45   # kavrama yüksekliği / taş boyu
    clearance: float = 0.005   # taşırken taşın tabanı en uzun taşın (95 mm) tepesinden bu kadar yukarıda

    @property
    def half(self):
        return 4 * self.s

    def piece_h(self, t):
        return REAL_PIECE[t][0]

    def piece_d(self, t):
        return REAL_PIECE[t][1]

    def grasp_d(self, t):
        return RING_D

    def grasp_z(self, t):
        # ters kinematiğin hedefi tutma noktası = taşın tabanı (çene halkayı sabit yükseklikte tutar)
        return self.board_top

    def travel_z(self):
        # taşınan taşın tabanı en uzun taşın tepesinin üstünde
        return self.board_top + self.piece_h('K') + self.clearance

    def square_xy(self, key):
        f, r = FILES.index(key[0]), int(key[1]) - 1
        return (-self.half + self.s * (f + 0.5), -self.half + self.s * (r + 0.5))

    def zone_xy(self, side, idx):
        c, r = idx % self.zone_cols, idx // self.zone_cols
        x = (self.half + self.zone_gap + self.s * (c + 0.5)) * (-1 if side == 'w' else 1)
        return (x, self.half - self.s * (r + 0.5))

    @property
    def zone_slots(self):
        return self.zone_cols * self.zone_rows

    def tilt_at(self, y):
        """Tutucu eğimi (derece). 3. sıranın önünde tilt_deg, 7. sıranın arkasında tilt_near_deg,
        arada doğrusal geçiş. Taban 8. sıranın arkasında olduğundan, yakın sıralarda bileğin
        tabana doğru yatması 8. sıradaki şaha/vezire çarpar; eğim ters çevrilince bilek boş tarafa yatar."""
        y0, y1 = -self.half + 2.5 * self.s, -self.half + 6.5 * self.s
        k = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
        return self.tilt_deg + (self.tilt_near_deg - self.tilt_deg) * k

    def base_xy(self):
        return (0.0, self.half + self.base_gap)

    def board_to_base(self, x, y):
        """Tahta koordinatı → robot taban çerçevesi (ileri = +x, sol = +y)."""
        bx, by = self.base_xy()
        return (by - y, x - bx)

    def home_xyz(self):
        bx, by = self.base_xy()
        return (bx, by - 0.32, self.travel_z() + 0.02)

    def ik(self, x, y, z):
        """Parmak ucunun tahta koordinatındaki hedefi → (j1, j2, j3, j4, j5) radyan.

        j1 taban, j2 omuz (yataydan yukarı +), j3 dirsek ve j4 bilek bir önceki
        uzva göre (aşağı −), j5 çeneyi tahtanın köşegenine çevirir.
        Ulaşılamayan noktada None döner.
        """
        xb, yb = self.board_to_base(x, y)
        th1 = math.atan2(yb, xb)
        r = math.hypot(xb, yb)
        ph4 = -math.pi / 2 + math.radians(self.tilt_at(y))
        wr = r - self.L4 * math.cos(ph4)
        dz = z - self.L4 * math.sin(ph4) - self.L1
        D = math.hypot(wr, dz)
        if D > self.L2 + self.L3 or D < abs(self.L2 - self.L3) + 1e-4:
            return None
        a = math.atan2(dz, wr)
        b = math.acos(max(-1.0, min(1.0, (self.L2 ** 2 + D ** 2 - self.L3 ** 2) / (2 * self.L2 * D))))
        th2 = a + b
        ex, ez = self.L2 * math.cos(th2), self.L2 * math.sin(th2)
        ph3 = math.atan2(dz - ez, wr - ex)
        q3 = _wrap(ph3 - th2)
        q4 = _wrap(ph4 - ph3)
        psi = th1 - math.pi / 4
        while psi > math.pi / 4:
            psi -= math.pi / 2
        while psi < -math.pi / 4:
            psi += math.pi / 2
        return (th1, th2, q3, q4, psi)


def joints_to_servo_deg(j):
    """Eklem açıları (rad) → servo açıları (0–180°). Tarayıcı simülatörüyle aynı eşleme."""
    d = [math.degrees(v) for v in j]
    return [90 + d[0], d[1], -d[2], 180 + d[3], 90 + d[4]]
