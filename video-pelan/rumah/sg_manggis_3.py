# Sg. Manggis 3: koordinat dalam KAKI (x 0-20 kiri->kanan, y 0-30 atas->bawah), dari pelan PDF
LOKASI = "SG. MANGGIS 3"
LEBAR, PANJANG, KELUASAN = 20, 30, 560
OUT = "video-pelan-sg-manggis-3.mp4"

HOUSE = (0, 0, 20, 30)
FIT = (330, 160, 700, 850)        # tinggi termasuk ramp (35 kaki)
FIT_H_UNITS = 35
WALL_W = 11

FLOOR_POLY = [[(0, 0), (16, 0), (16, 10.3), (20, 10.3), (20, 30), (10, 30), (10, 26), (0, 26)]]
LIGHT = [(0, 26, 10, 30), (16, 0, 20, 10.3)]   # veranda, ruang render (luar)
WALLS = [
    (0, 0, 16, 0), (0, 0, 0, 26), (20, 10.3, 20, 30), (10, 30, 20, 30),
    (16, 0, 16, 10.3), (16, 10.3, 16.3, 10.3), (19.4, 10.3, 20, 10.3),
    (0, 5, 8, 5), (8, 0, 8, 2.5),
    (0, 12, 10, 12),
    (10, 20, 16.5, 20), (10, 20, 10, 30),
    (0, 26, 5, 26), (9.6, 26, 10, 26),
]
WINDOWS = [(11.6, 0, 14.1, 0), (0, 1.4, 0, 3.3), (0, 7, 0, 10.5), (0, 13.7, 0, 15.5), (0, 23, 0, 24.9),
           (1.3, 26, 3.1, 26), (20, 14.2, 20, 17), (10.6, 30, 12.8, 30), (17.2, 30, 19.4, 30)]
VENTS = [(20, 21.7, 20, 28.3)]   # batu angin
SLIDING = []
DOORS = [
    (8, 4.8, 2.2, 180, 270, (5.8, 4.8)),        # bilik air
    (16.3, 10.3, 3.1, 270, 360, (16.3, 7.2)),   # dapur -> render
    (19.3, 20, 2.8, 90, 180, (19.3, 22.8)),     # bilik tidur
    (5, 26, 1.4, 270, 360, (5, 24.6)),          # pintu utama (daun kecil)
    (9.6, 26, 3.0, 180, 270, (9.6, 23.0)),      # pintu utama (daun besar)
]
THIN = [
    [(10.75, 0.3), (10.75, 2.4), (13.75, 2.4), (13.75, 7.4), (15.6, 7.4), (15.6, 0.3)],  # kaunter dapur
    [(16, 0), (20, 0), (20, 10.3)],                                   # garisan ruang render
    [(0, 26), (0, 30), (10, 30)],                                     # veranda
    [(0, 30), (0, 35), (5, 35), (5, 30)],                             # ramp
    [(0.4, 33.0), (2.5, 32.0), (4.6, 33.0)], [(0.4, 34.4), (2.5, 33.4), (4.6, 34.4)],
]
SINKS = [(11.4, 0.8, 13.0, 2.1)]
POSTS = [(0, 29.1, 0.9, 30)]
LABELS = {
    "BILIK AIR": (3.3, 3.5), "SURAU": (4, 8.6), "DAPUR": (12.6, 9.2), "RENDER\n4' × 10'": (18, 4.6),
    "RUANG MAKAN": (15, 15.5), "RUANG TAMU": (5, 19), "BILIK TIDUR": (15, 25.4),
    "VERANDA": (5, 28.2), "RAMP": (2.5, 31.1),
}
BADGE_OFFSET = {"BILIK AIR": (0, -62)}
LABEL_SIZE = {"BILIK AIR": 21, "RENDER\n4' × 10'": 17, "RAMP": 17}
GROUPS = [
    ("BILIK TIDUR", "gold", [((10, 20, 20, 30), 1, "BILIK TIDUR")]),
    ("BILIK AIR", "blue", [((0, 0, 8, 5), 1, "BILIK AIR")]),
    ("SURAU", "green", [((0, 5, 8, 12), 1, "SURAU")]),
]
