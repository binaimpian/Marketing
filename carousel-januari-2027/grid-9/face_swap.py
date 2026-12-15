"""Tukar muka AI dalam assets/team-grid-v2.webp dengan muka team sebenar
(poster-open-day/team-cut/*.png) guna landmark MediaPipe + warp segitiga + seamlessClone.
Guna: python3 face_swap.py <face_landmarker.task> <output.png>"""
import sys
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from pathlib import Path

HERE = Path(__file__).parent
CUT = HERE.parent.parent / "poster-open-day/team-cut"
MODEL, OUT = sys.argv[1], sys.argv[2]

det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL), num_faces=1))

# slot: (kotak cari muka x0,y0,x1,y1 dalam gambar target, fail sumber)
SLOTS = {
    "TL": ((60, 200, 260, 360), "IMG_1960.png"),
    "TC": ((600, 190, 780, 360), "IMG_1852.png"),
    "TR": ((1040, 200, 1220, 360), "IMG_1852.png"),
    "ML": ((60, 590, 230, 760), "IMG_1760.png"),
    "C":  ((480, 590, 660, 760), "IMG_1822.png"),
    "MR": ((1060, 590, 1240, 760), "IMG_1736.png"),
    "BL": ((220, 950, 400, 1110), "IMG_1852.png"),
    "BC": ((470, 960, 640, 1120), "IMG_1960.png"),
    "BR": ((1050, 930, 1230, 1100), "IMG_1824.png"),
}


def landmarks(bgr):
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    if not r.face_landmarks:
        return None
    h, w = bgr.shape[:2]
    return np.array([(p.x * w, p.y * h) for p in r.face_landmarks[0]], np.float32)


def load_src(name):
    rgba = cv2.imread(str(CUT / name), cv2.IMREAD_UNCHANGED)
    # potong separuh atas sahaja (kepala) supaya pengesan fokus
    rgba = rgba[: rgba.shape[0] // 3]
    a = rgba[:, :, 3:4] / 255.0
    bgr = (rgba[:, :, :3] * a + 255 * (1 - a)).astype(np.uint8)
    return bgr, landmarks(bgr)


FACE_OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400,
             377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]


def swap(dst, box, src, sp):
    x0, y0, x1, y1 = box
    S = 4  # besarkan kawasan target supaya pengesan nampak muka kecil
    crop = cv2.resize(dst[y0:y1, x0:x1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    dp = landmarks(crop)
    if dp is None:
        print("  muka tak dijumpai dalam", box)
        return dst
    dp = (dp / S + (x0, y0)).astype(np.float32)
    # warp segitiga
    hull = cv2.convexHull(dp[FACE_OVAL].astype(np.int32))
    rect = cv2.boundingRect(hull)
    sub = cv2.Subdiv2D(rect)
    for p in dp:
        if rect[0] <= p[0] < rect[0] + rect[2] and rect[1] <= p[1] < rect[1] + rect[3]:
            sub.insert((float(p[0]), float(p[1])))
    acc = np.zeros(dst.shape, np.float32)
    wsum = np.zeros(dst.shape[:2], np.float32)
    def idx(pt):
        d = np.linalg.norm(dp - pt, axis=1)
        return int(d.argmin()) if d.min() < 1 else None
    H, W = src.shape[:2]
    for t in sub.getTriangleList():
        tri = [idx(np.array(t[i:i + 2])) for i in (0, 2, 4)]
        if None in tri:
            continue
        s3, d3 = sp[tri], dp[tri]
        cross = lambda p: (p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0])
        if cross(s3) * cross(d3) <= 0 or abs(cross(d3)) < 0.3:   # segitiga terlipat (muka menoleh)
            continue
        rd = list(cv2.boundingRect(d3))
        rd = [rd[0] - 2, rd[1] - 2, rd[2] + 4, rd[3] + 4]
        # transformasi penuh dari sumber ke kotak target (tiada potongan sumber -> tiada tepi gelap)
        M = cv2.getAffineTransform(np.float32(s3), np.float32(d3 - rd[:2]))
        patch = cv2.warpAffine(src, M, (rd[2], rd[3]), flags=cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        m = np.zeros((rd[3] * 4, rd[2] * 4), np.uint8)
        cv2.fillConvexPoly(m, np.int32((d3 - rd[:2]) * 4), 255)
        m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        m = cv2.resize(m, (rd[2], rd[3]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        acc[rd[1]:rd[1] + rd[3], rd[0]:rd[0] + rd[2]] += patch * m[..., None]
        wsum[rd[1]:rd[1] + rd[3], rd[0]:rd[0] + rd[2]] += m
    warped = dst.copy()
    ok = wsum > 0.01
    warped[ok] = (acc[ok] / wsum[ok][:, None]).clip(0, 255).astype(np.uint8)
    mask = np.zeros(dst.shape[:2], np.uint8)
    cv2.fillConvexPoly(mask, hull, 255)
    mask = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=4)
    mask[~ok] = 0
    x, y, w, h = cv2.boundingRect(hull)
    return cv2.seamlessClone(warped, dst, mask, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)


img = cv2.imread(str(HERE / "assets/team-grid-v2.webp"))
cache = {}
for k, (box, name) in SLOTS.items():
    if name not in cache:
        cache[name] = load_src(name)
    src, sp = cache[name]
    print(k, name, "sumber ok" if sp is not None else "SUMBER TAK JUMPA")
    if sp is not None:
        img = swap(img, box, src, sp)
cv2.imwrite(OUT, img)
