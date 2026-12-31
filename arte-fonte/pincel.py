# Pinta a cena por cima com pinceladas, das largas às finas, seguindo as formas. python pincel.py entrada.png saida.png [semente]
import sys, cv2, numpy as np
from scipy import ndimage as nd
ent, sai = sys.argv[1:3]; rs = np.random.RandomState(int(sys.argv[3]) if len(sys.argv) > 3 else 3)
R = cv2.imread(ent).astype(np.float32); H, W = R.shape[:2]
# Variação de tom que a tinta tem, antes de pintar
n = sum(cv2.resize(rs.randn(H // k + 2, W // k + 2).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for k, a in ((160, 5), (60, 4), (24, 3)))
R = np.clip(R + n[..., None] * np.array([0.7, 1, 1.15], np.float32), 0, 255)
T = cv2.GaussianBlur(R, (0, 0), 6); alto = np.zeros((H, W), np.float32)
def direcao(I, s):
    g = cv2.cvtColor(I.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5)
    a, b, c = (cv2.GaussianBlur(x, (0, 0), s) for x in (gx * gx, gx * gy, gy * gy)); return 0.5 * np.arctan2(2 * b, a - c) + np.pi / 2
for r, passo, lim, comp, bor in ((26, 20, 0, 9, 9), (13, 10, 9, 8, 4.5), (7, 6, 10, 7, 2.4), (3.6, 3.6, 11, 6, 1.1), (2, 2.6, 12, 5, 0.6), (1.2, 1.8, 13, 5, 0.3)):
    B = cv2.GaussianBlur(R, (0, 0), bor); D = direcao(B, bor * 1.6 + 1); E = np.abs(T - B).sum(2) / 3; E = cv2.GaussianBlur(E, (0, 0), r * 0.4)
    ys, xs = np.mgrid[0:H:passo, 0:W:passo]; P = np.stack([xs.ravel(), ys.ravel()], 1) + rs.uniform(-passo * 0.6, passo * 0.6, (xs.size, 2)); P = P[(P[:, 0] >= 0) & (P[:, 0] < W) & (P[:, 1] >= 0) & (P[:, 1] < H)]
    ix = P.astype(int); P = P[E[ix[:, 1], ix[:, 0]] >= lim]; rs.shuffle(P)
    for x, y in P:
        c = B[int(y), int(x)]; L = [(x, y)]; ang = None; px, py = x, y
        for _ in range(comp):
            i, j = int(py), int(px); d = D[i, j]
            if ang is not None and np.cos(d - ang) < 0: d += np.pi
            ang = d if ang is None else ang + 0.6 * np.arctan2(np.sin(d - ang), np.cos(d - ang)); px += np.cos(ang) * r * 0.9; py += np.sin(ang) * r * 0.9
            if not (0 <= px < W and 0 <= py < H) or np.abs(B[int(py), int(px)] - c).sum() > 42: break
            L.append((px, py))
        cor = np.clip(c * (1 + rs.randn() * 0.028) + rs.randn(3) * 2.4, 0, 255); pts = (np.array(L if len(L) > 1 else [(x, y), (x + 1, y)]) * 8).astype(np.int32)
        cv2.polylines(T, [pts], False, cor.tolist(), max(1, int(round(r * 2 * rs.uniform(0.75, 1.1)))), cv2.LINE_AA, 3); cv2.polylines(alto, [pts], False, float(rs.uniform(0.2, 1)), max(1, int(r * 1.7)), cv2.LINE_AA, 3)
# Cerdas: um relevo leve ao longo das pinceladas
D = direcao(T, 3); z = rs.randn(H, W).astype(np.float32); Y, X = np.mgrid[0:H, 0:W].astype(np.float32); s = np.zeros_like(z)
for k in range(-7, 8): s += cv2.remap(z, X + np.cos(D).astype(np.float32) * k, Y + np.sin(D).astype(np.float32) * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
s = (s - s.mean()) / s.std(); rel = cv2.GaussianBlur(alto, (0, 0), 1) * 0.9 + s * 0.12; luz = nd.sobel(rel, 0) + nd.sobel(rel, 1); T = T * (1 + np.clip(luz, -1.6, 1.6)[..., None] * 0.03)
cv2.imwrite(sai, np.clip(T, 0, 255).astype(np.uint8))
