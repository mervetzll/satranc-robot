"""Gazebo için tahta ve taş modelleri (SDF metni olarak üretilir).

Tahta durağan bir modeldir: 64 kare, iki bölme tepsisi. Taşlar fizik uygulanan iki
silindirden oluşur: geniş taban ve kavranan ince gövde. Ölçüler Geometry'den gelir.
"""
import math
import os

from .geometry import FILES, RING_D, RING_Z, Geometry

try:
    from ament_index_python.packages import get_package_share_directory
    MESH = os.path.join(get_package_share_directory('satranc_robotu'), 'meshes')
except Exception:  # paket kurulu değilse (testler)
    MESH = os.path.join(os.path.dirname(__file__), '..', 'meshes')
MESH_ADI = {'K': 'sah', 'Q': 'vezir', 'B': 'fil', 'N': 'at', 'R': 'kale', 'P': 'piyon'}
KUTLE = {'K': 0.045, 'Q': 0.040, 'B': 0.032, 'N': 0.032, 'R': 0.030, 'P': 0.022}

WHITE = '0.93 0.90 0.84 1'
BLACK = '0.17 0.18 0.20 1'
LIGHT = '0.92 0.85 0.73 1'
DARK = '0.55 0.40 0.28 1'
TRAY = '0.36 0.26 0.19 1'
RESERVE = '0.91 0.78 0.66 1'


def _box_visual(name, x, y, z, sx, sy, sz, rgba):
    return (f'<visual name="{name}"><pose>{x} {y} {z} 0 0 0</pose>'
            f'<geometry><box><size>{sx} {sy} {sz}</size></box></geometry>'
            f'<material><ambient>{rgba}</ambient><diffuse>{rgba}</diffuse></material></visual>')


def board_sdf(g: Geometry):
    t, s, h = g.board_top, g.s, g.half
    size = 8 * s + 0.016  # 8 mm çerçeve
    parts = [
        f'<collision name="tahta"><pose>0 0 {t / 2} 0 0 0</pose>'
        f'<geometry><box><size>{size} {size} {t}</size></box></geometry></collision>',
    ]
    # Çerçeve, tahta kalınken çizilir; 1 mm'lik yüzeyde kalınlık 0 olur ve Gazebo 0'ı 1 m sayıp dev bir kutu çizer
    if t - 0.001 > 0.0005:
        parts.append(_box_visual('cerceve', 0, 0, t / 2 - 0.0005, size, size, t - 0.001, TRAY))
    for f in range(8):
        for r in range(8):
            x, y = g.square_xy(FILES[f] + str(r + 1))
            parts.append(_box_visual(f'kare_{FILES[f]}{r + 1}', x, y, t - 0.0005, s, s, 0.001,
                                     DARK if (f + r) % 2 == 0 else LIGHT))
    for side in ('w', 'b'):
        sign = -1 if side == 'w' else 1
        cx = sign * (h + g.zone_gap + g.zone_cols * s / 2)
        cy = h - g.zone_rows * s / 2
        sx, sy = g.zone_cols * s + 0.008, g.zone_rows * s + 0.008
        parts.append(f'<collision name="bolme_{side}"><pose>{cx} {cy} {t / 2} 0 0 0</pose>'
                     f'<geometry><box><size>{sx} {sy} {t}</size></box></geometry></collision>')
        parts.append(_box_visual(f'bolme_{side}', cx, cy, t / 2, sx, sy, t, TRAY))
        for i in range(g.zone_slots):
            x, y = g.zone_xy(side, i)
            parts.append(_box_visual(f'goz_{side}{i}', x, y, t + 0.0005, s * 0.92, s * 0.92, 0.001,
                                     RESERVE if i == 0 else LIGHT))
    # Boardson.stl: 18 mm ızgara duvarları ve iki yan tepsi (8. sıra kenarı stl'de y = 0)
    parts.append('<visual name="boardson"><pose>%.4f %.4f 0 0 0 %.6f</pose><geometry><mesh>'
                 '<uri>file://%s</uri><scale>0.001 0.001 0.001</scale></mesh></geometry>'
                 '<material><ambient>0.80 0.62 0.40 1</ambient><diffuse>0.80 0.62 0.40 1</diffuse></material></visual>'
                 % (h, h, math.pi, os.path.abspath(os.path.join(MESH, 'tahta.stl'))))
    return ('<?xml version="1.0"?><sdf version="1.9"><model name="tahta"><static>true</static>'
            '<link name="link">' + ''.join(parts) + '</link></model></sdf>')


def piece_sdf(g: Geometry, t, color, mass=None):
    """RoboChess taşı: görünüş STL meshi; çarpışma taban + Ø22 halka + ince üst gövde."""
    mass = KUTLE[t] if mass is None else mass
    hgt, rb, rg = g.piece_h(t), g.piece_d(t) / 2 * 0.9, RING_D / 2
    hb = RING_Z[0]             # taban
    hg = RING_Z[1] - RING_Z[0]  # halka (çenelerin tuttuğu yer)
    hu = hgt - RING_Z[1]        # üst gövde (çarpışma için ince silindir)
    rgba = WHITE if color == 'w' else BLACK
    ixx = mass * (3 * rg * rg + hgt * hgt) / 12
    izz = mass * rg * rg / 2
    surface = '<surface><friction><ode><mu>1.5</mu><mu2>1.5</mu2></ode></friction></surface>'

    def cyl(name, r, length, z):
        geo = f'<geometry><cylinder><radius>{r}</radius><length>{length}</length></cylinder></geometry>'
        return (f'<collision name="{name}"><pose>0 0 {z} 0 0 0</pose>{geo}{surface}</collision>'
                f'<visual name="{name}"><pose>0 0 {z} 0 0 0</pose>{geo}'
                f'<material><ambient>{rgba}</ambient><diffuse>{rgba}</diffuse></material></visual>')

    def col(name, r, length, z):
        geo = f'<geometry><cylinder><radius>{r}</radius><length>{length}</length></cylinder></geometry>'
        return f'<collision name="{name}"><pose>0 0 {z} 0 0 0</pose>{geo}{surface}</collision>'

    mesh = os.path.abspath(os.path.join(MESH, MESH_ADI[t] + '.stl'))
    yaw = 0.0 if color == 'w' else math.pi
    gorunus = (f'<visual name="mesh"><pose>0 0 0 0 0 {yaw}</pose><geometry><mesh><uri>file://{mesh}</uri>'
               f'<scale>0.001 0.001 0.001</scale></mesh></geometry>'
               f'<material><ambient>{rgba}</ambient><diffuse>{rgba}</diffuse></material></visual>')
    return ('<?xml version="1.0"?><sdf version="1.9"><model name="tas"><link name="link">'
            f'<inertial><pose>0 0 {hgt / 3} 0 0 0</pose><mass>{mass}</mass>'
            f'<inertia><ixx>{ixx}</ixx><iyy>{ixx}</iyy><izz>{izz}</izz>'
            '<ixy>0</ixy><ixz>0</ixz><iyz>0</iyz></inertia></inertial>'
            + col('taban', rb, hb, hb / 2) + col('halka', rg, hg, hb + hg / 2)
            + col('ust', 0.008, hu, RING_Z[1] + hu / 2) + gorunus
            + '</link></model></sdf>')


def start_pieces(g: Geometry):
    """Başlangıç dizilişi + her bölmenin 0. gözündeki yedek vezir: (ad, tür, renk, x, y)."""
    back = 'RNBQKBNR'
    out = []
    for f in range(8):
        for color, rank, kind in (('w', 1, back[f]), ('w', 2, 'P'), ('b', 7, 'P'), ('b', 8, back[f])):
            x, y = g.square_xy(FILES[f] + str(rank))
            out.append((f'{color}{kind}_{FILES[f]}{rank}', kind, color, x, y))
    for side in ('w', 'b'):
        x, y = g.zone_xy(side, 0)
        out.append((f'{side}Q_yedek', 'Q', side, x, y))
    return out
