"""디토 겹하트를 실제 입체로 만든다: 윤곽은 앱 아이콘 그대로, 안쪽은 풍선처럼 부풀린 곡면.
디토 아이콘은 하트 두 개가 아니라 하나의 덩어리다. 전체 윤곽을 한 번에 부풀린다(푸아송 방정식).
빚은 젤리처럼 보이게 윤곽의 뾰족한 홈과 끝은 먼저 둥글린다. 결과 = assets/home/heart-mesh.js"""
import base64
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

G, PAD, DEPTH = .125, 2.0, 17.5            # 격자 간격, 여백, 가장 두꺼운 곳의 절반 두께 (윤곽은 110 x 71)
CX, CY, NA, NR = 55.0, 31.0, 448, 28       # 그물의 중심, 둘레 칸, 안쪽 칸


def one(x, y):
    a, b = (x - 38.15) + (y - 38.14), (y - 38.14) - (x - 38.15)      # 45도 돌린 네모
    r, q = 20 * 2 ** .5, 4.2
    sq = (np.abs(a) <= r) & (np.abs(b) <= r)
    tip = (a > r - q * 2 ** .5) & (b > r - q * 2 ** .5)               # 아래 끝은 둥글게
    c = r - q * 2 ** .5
    sq &= ~tip | ((a - c) ** 2 + (b - c) ** 2 <= 2 * q * q)
    return sq | ((x - 24.01) ** 2 + (y - 24) ** 2 <= 400) | ((x - 52.29) ** 2 + (y - 24) ** 2 <= 400)


def inside(x, y):
    return one(x, y) | one(x - 33.70, y)


xs, ys = np.arange(-PAD, 112, G), np.arange(-PAD, 73, G)
X, Y = np.meshgrid(xs, ys)
HOLE, TIP = 5.0, 6.0                       # 홈을 메우는 반지름, 끝을 둥글리는 반지름


def soften():
    m = np.pad(inside(X, Y), 160); d = lambda a: edt(a) * G
    m = d(~m) <= HOLE; m = d(m) > HOLE     # 홈 메우기
    m = d(m) > TIP; m = d(~m) <= TIP       # 끝 둥글리기
    f = np.where(m, d(m), -d(~m))[160:-160, 160:-160]
    return gaussian_filter(f, 6)


SD = soften()                              # 안쪽이 양수인 거리


def inflate():
    m = SD > 0; idx = -np.ones(m.shape, int); idx[m] = np.arange(m.sum()); n = m.sum(); me = idx[m]
    r, c, v = [me], [me], [np.full(n, 4.0)]
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        o = np.roll(idx, s, ax)[m]; k = o >= 0; r.append(me[k]); c.append(o[k]); v.append(np.full(k.sum(), -1.0))
    A = coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), shape=(n, n)).tocsc()
    u = np.zeros(m.shape); u[m] = spsolve(A, np.ones(n)); return u / u.max()


U = gaussian_filter(inflate(), 12) * DEPTH ** 2
gy, gx = np.gradient(U, G)

at = lambda F, x, y: map_coordinates(F, [(y + PAD) / G, (x + PAD) / G], order=1, mode='nearest')
th = np.arange(NA) / NA * 2 * np.pi; dc, ds = np.cos(th), np.sin(th)
R = np.zeros(NA)
for s in np.arange(0, 70, .02): R = np.where(at(SD, CX + dc * s, CY + ds * s) > 0, s, R)
P, N = [], []
for i in range(NR + 1):
    f = 1 - (1 - i / NR) ** 2                # 가장자리로 갈수록 촘촘하게
    d = R * f; x, y = CX + dc * d, CY + ds * d
    e = np.minimum(d, np.maximum(R - 1.6, 0)); ex, ey = CX + dc * e, CY + ds * e
    u = np.where(d > R - 1.6, at(U, ex, ey) * np.clip((R - d) / 1.6, 0, 1), at(U, x, y))
    z = np.sqrt(np.maximum(u, 0)); n = np.stack([-at(gx, ex, ey), -at(gy, ex, ey), 2 * z]); n /= np.linalg.norm(n, axis=0) + 1e-9
    P.append(np.stack([(x - CX) / 55, (35.5 - y) / 55, z / 55], 1)); N.append(np.stack([n[0], -n[1], n[2]], 1))
P, N = np.array(P), np.array(N)
q = np.round(np.concatenate([P, N], 2) * 32767).astype('<i2')
out = Path(__file__).resolve().parent.parent / 'assets/home/heart-mesh.js'
out.write_text('/* scripts/heart_mesh.py 가 만든다. 직접 고치지 않는다 */\nwindow.HEART_MESH={a:%d,r:%d,d:"%s"};\n' % (NA, NR, base64.b64encode(q.tobytes()).decode()))
print('점', P.shape, '두께', P[..., 2].max() * 110, '파일 KB', out.stat().st_size // 1024, '윤곽', R.min(), R.max())
