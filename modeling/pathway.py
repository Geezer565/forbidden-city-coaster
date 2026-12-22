'The closed route in metres. +X east, +Y north, +Z up.'
from math import sqrt, pi
import numpy as np

# (east, north, altitude, optional landmark) in travel order.
K = [
    (0, -511, 1.24, '午门'),
    (0, -491, 1.19),
    (0, -472, 1.22),
    (0, -452, 1.65),
    (0, -423, 3.6),
    (0, -400, 4.15, '内金水桥'),
    (0, -372, 4.66),
    (0, -342, 6.03),
    (0, -324, 5.39),
    (0, -307, 5.26, '太和门'),
    (0, -290, 5.67),
    (0, -264, 13.5),
    (-7, -235, 23, '太和殿广场'),
    (-10, -210, 22),
    (-5, -185, 15.5),
    (-0.6, -159, 10.69),
    (0, -134, 10.21),
    (0, -117, 10.44, '太和殿'),
    (0, -108.3, 10.58),
    (-0.52, -104.7, 10.94),
    (-3.2, -101.35, 12.13),
    (-6.38, -98.62, 13.22),
    (-6.85, -94, 13.36, '金銮宝座'),
    (-6.82, -89, 12.94),
    (-6.42, -83, 12.26),
    (-6.35, -78, 11.9),
    (-6.41, -73.1, 12.44),
    (-5, -64, 11.45),
    (-1, -54, 10.2),
    (0, -42, 9.67, '中和殿'),
    (0, -36, 9.62),
    (1.74, -34.53, 10.39),
    (4.73, -33.23, 11.36),
    (5.36, -29, 11.66),
    (4.95, -24.8, 11.2),
    (5.72, -19, 10.43),
    (5.65, -13, 10.29),
    (1, -2, 14.3),
    (0, 9, 10.8),
    (0, 16, 9.7, '保和殿'),
    (0, 20.6, 9.63),
    (-1.28, 23, 10.18),
    (-5.59, 25.44, 11.16),
    (-7.31, 29.03, 11.67),
    (-7.16, 33, 11.43),
    (-6.41, 41, 10.72),
    (-6.19, 48, 10.58),
    (-4, 60, 13.1),
    (-0.4, 75, 10.89),
    (0, 95, 7.27),
    (0, 110, 3.57),
    (0, 124, 3.35, '乾清门'),
    (0, 141, 4.88),
    (0, 165, 8.13),
    (0, 190, 5.76),
    (0, 207, 3.89, '乾清宫'),
    (0, 214.9, 3.88),
    (0.51, 217.78, 4.25),
    (3.02, 220.4, 5.25),
    (6.17, 222.9, 6.17),
    (6.48, 225.7, 6.68, '正大光明'),
    (5.83, 229.2, 6.82),
    (5.79, 232.6, 6.6),
    (5.89, 236.9, 5.71),
    (4.88, 240, 5.43),
    (1.48, 245, 5.0),
    (0, 249, 4.1, '交泰殿'),
    (0, 253.7, 3.53),
    (-1.59, 256, 4.42),
    (-2.24, 257.82, 5.16),
    (-2.93, 260.2, 5.46),
    (-2.37, 263.7, 5.34),
    (-1.58, 269.31, 4.43),
    (-1.52, 273.1, 4.57),
    (0.26, 277.9, 5.16),
    (4.51, 282, 4.02, '坤宁宫'),
    (5.1, 285.7, 3.72),
    (4.27, 288.75, 3.73),
    (1.3, 291.03, 4.17),
    (-4.25, 292.28, 4.34, '祭祀厅'),
    (-5.56, 295.33, 5.6),
    (-5.48, 301.25, 6.73),
    (-5.48, 307.79, 6.18),
    (-8.94, 317.42, 15.84),
    (-17, 334, 27.85),
    (-46, 367, 29, '御花园'),
    (-114, 353, 25),
    (-166, 280, 43, '西六宫'),
    (-152, 187, 29),
    (-104, 91, 42),
    (-118, 6, 84, '西路云端'),
    (-152, -42, 109),
    (-174, -65, 112, '凌空俯冲'),
    (-190, -78, 98),
    (-207, -91, 52),
    (-220, -102, 34),
    (-244, -122, 29),
    (-286, -171, 39),
    (-310, -214, 31, '武英殿'),
    (-284, -293, 30),
    (-281, -362, 43),
    (-334, -440, 35, '西南角楼'),
    (-388, -475, 34),
    (-414, -442, 20),
    (-420, -352, 9, '西华门'),
    (-417, -272, 6),
    (-390, -168, 34),
    (-333, -57, 63, '西城垣'),
    (-342, 51, 42),
    (-363, 109, 33, '西墙翻滚'),
    (-390, 188, 30),
    (-414, 257, 14),
    (-411, 352, 15),
    (-384, 436, 41, '西北角楼'),
    (-326, 493, 37),
    (-235, 505, 17),
    (-130, 468, 27),
    (-18, 435, 47, '神武门'),
    (90, 424, 36),
    (191, 455, 24),
    (283, 506, 18),
    (355, 503, 22, '东北角楼'),
    (414, 454, 21),
    (425, 365, 7, '筒子河'),
    (407, 286, 17),
    (350, 206, 42),
    (292, 117, 65, '宁寿宫'),
    (310, 32, 97),
    (333, -9, 101, '东路飞降'),
    (345, -25, 88),
    (358, -49, 37),
    (377, -81, 26),
    (396, -126, 29),
    (411, -160, 36, '东城垣'),
    (420, -210, 40, '东墙翻滚'),
    (421, -288, 33),
    (399, -345, 27, '东华门'),
    (362, -421, 53),
    (320, -474, 42, '东南角楼'),
    (251, -514, 17),
    (184, -528, 23),
    (120, -529, 42),
    (72, -545, 47, '午门回旋'),
    (25, -548, 20),
    (6, -539, 6),
    (1, -527, 2.4),
]
NAMES = [v[3] if len(v) == 4 else '' for v in K]


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-09)



def diff(v, n=1):
    return np.roll(v, -n, axis=0) - np.roll(v, n, axis=0)



def blur(v, steps):
    a = np.arange(-steps, steps + 1)
    f = np.exp(-0.5 * (a / (steps / 2.7)) ** 2)
    f /= sum(f)
    conv = lambda x: np.convolve(np.pad(x, steps, mode='wrap'), f, 'valid')
    return np.apply_along_axis(conv, 0, v)



def spline(P):
    """Periodic Hermite interpolation with chord-length parameterization."""
    count = len(P)
    i = np.arange(count)
    h = np.linalg.norm(np.roll(P, -1, axis=0) - P, axis=1)
    a = np.roll(h, 1)
    b = h
    slope = (np.roll(P, -1, axis=0) - P) / h[:, None]
    M = np.diag(2 * (a + b))
    M[i, i - 1] = b
    M[i, (i + 1) % count] = a
    D = np.linalg.solve(M, 3 * (b[:, None] * np.roll(slope, 1, axis=0) + a[:, None] * slope))
    chunks = []
    idx = [0]
    for j in i:
        k = (j + 1) % count
        t = np.arange(0, 1, 0.044 / h[j])[:, None]
        chunks.append(P[j] * (1 - t) ** 2 * (1 + 2 * t) + D[j] * h[j] * (1 - t) ** 2 * t + P[k] * t ** 2 * (3 - 2 * t) - D[k] * h[j] * (1 - t) * t ** 2)
        idx.append(idx[-1] + len(t))
    x = np.concatenate(chunks)
    x = np.vstack([x, x[0]])
    l = np.r_[0, np.linalg.norm(np.diff(x, axis=0), axis=1).cumsum()]
    return (x, l, l[idx[:-1]])

# Resample by arc length, approximately every 15 cm.
P = np.array([a[:3] for a in K], float)
X, ar, marks = spline(P)
L = ar[-1]
N = round(L / 0.15)
ds = L / N
s = np.arange(N) * ds
pos = np.array([np.interp(s, ar, c) for c in X.T]).T
tang = norm(diff(pos))
up = np.tile([0.0, 0.0, 1.0], (N, 1))
r = norm(np.cross(tang, up))
u = np.cross(r, tang)
bend = diff(tang) / (ds * 2)
curve = (bend * r).sum(1)


def ramp(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)



def envelope(t, a, b, edge):
    return ramp(t, a - edge, a) * (1 - ramp(t, b, b + edge))


# South and north boundaries of each room, maximum speed in metres per second.
zones = [
    (-110, -76, 3.25),
    (-39, -18, 2.89),
    (18, 43, 3.28),
    (213, 236, 2.87),
    (251, 271, 2.65),
    (284, 303, 2.72),
]


def dY(y):
    sel = np.where(s < 920)[0]
    return float(np.interp(y, pos[sel, 1], s[sel]))

rooms = [(dY(a), dY(b)) for a, b, v in zones]


def D(name):
    return marks[NAMES.index(name)]



def speedplan():
    """Set artistic speed limits and smooth braking and acceleration."""
    thrill = ramp(s, D('西六宫'), D('西路云端'))
    v = np.minimum(47, np.sqrt((14 + 13 * thrill) / np.maximum(0.0001, np.linalg.norm(bend, axis=1))))
    v = np.minimum(v, np.sqrt(2 * 10.3 * np.maximum(6, 123 - pos[:, 2])))
    for a, b, maxv in [(0, 39, 15), (42, 233, 22)] + [(dY(a), dY(b), v) for a, b, v in zones]:
        v = np.where((s > a) & (s < b), np.minimum(maxv, v), v)
    v = np.minimum(v, 1.09 / np.maximum(0.001, np.linalg.norm(bend, axis=1)))
    v[0] = 12
    for z in range(3):
        for k in range(N - 1, -1, -1):
            v[k] = min(v[k], sqrt(v[(k + 1) % N] ** 2 + ds * 12))
        for k in range(N):
            v[k] = min(v[k], sqrt(v[k - 1] ** 2 + ds * 8))
    return blur(v, 10)

speed = speedplan()
for key in ['凌空俯冲', '东路飞降']:
    a = D(key)
    speed *= 1 + 0.175 * envelope(s, a + 40, a + 74, 45)
speed = np.minimum(speed, 47.0)
bank = blur(np.clip(np.arctan(speed ** 2 * curve / 9.8), -1.0, 1.0), 20)
bank *= 1.0 - 0.91 * sum((envelope(s, a, b, 9) for a, b in rooms))
tb = np.r_[0, np.cumsum(ds / speed)]
grid = np.linspace(0, tb[-1], int(tb[-1] * 60), endpoint=False)
bank = np.interp(tb[:-1], grid, blur(np.interp(grid, tb[:-1], bank), 49), period=tb[-1])
# One full revolution on the west, then the reverse on the east.
roll = np.zeros_like(s)
for label, direction, half in [('西墙翻滚', 1, 75), ('东墙翻滚', -1, 71)]:
    center = D(label)
    roll += direction * 2 * pi * ramp(s, center - half, center + half)
bank += roll
right = r * np.cos(bank[:, None]) - u * np.sin(bank[:, None])
top = np.cross(right, tang)
tm = np.r_[0, np.cumsum(ds * 2 / (speed + np.roll(speed, -1)))]
fps = 30
frames = round(tm[-1] * fps)
duration = frames / fps
tm *= duration / tm[-1]


def sample(x, d):
    a = np.atleast_1d(d) % L / ds
    i = a.astype(int) % N
    t = (a - np.floor(a)).reshape((-1,) + (1,) * (x.ndim - 1))
    return (1 - t) * x[i] + t * x[(i + 1) % N]



def at(time):
    """Route distance in metres at a given ride time, wrapping around one lap."""
    return np.interp(np.asarray(time) % duration, tm, np.r_[s, L])



def when(d):
    return np.interp(d, np.r_[s, L], tm)

if __name__ == '__main__':
    print(f'{len(K)} control points, {L:.3f} m, {frames} ride frames at {fps} fps')
    for j, label in enumerate(NAMES):
        if label:
            print(f'{label}\t{marks[j]:.2f} m\t{when(marks[j]):.2f} s')
