'Construct the track, braces and two-person carriage in their own coordinates.'
from math import pi, sin, cos
import numpy as np
from pathway import norm, sample, pos, right, tang, top, L


def runat(d):
    return tuple((sample(x, d) for x in [pos, right, tang, top]))



def vect(d, x, y, z):
    p, r, t, u = runat(d)
    return p + r * x + t * y + u * z



def rows(A):
    return np.array(A, dtype='f').reshape(-1, 3)



class Parts:

    def __init__(self):
        self.out = []

    def add(self, m, pts, ti, sm=False):
        self.out.append((m, rows(pts), np.array(ti, dtype='i4').reshape(-1, 3), sm))

    def tubes(self, m, a, b, R, k=10, r1=None, caps=True):
        a, b = (rows(a), rows(b))
        d = norm(b - a)
        base = np.array([0, 0, 1.0]) + np.where(abs(d[:, 2:3]) > 0.94, [1, 0, -1.0], [0, 0, 0])
        x = norm(np.cross(d, base))
        z = np.cross(d, x)
        q = np.arange(k) * 2 * pi / k
        v = x[:, None, :] * np.cos(q)[:, None] + z[:, None, :] * np.sin(q)[:, None]
        pts = np.concatenate((a[:, None, :] + v * R, b[:, None, :] + v * (r1 if r1 is not None else R)), axis=1)
        f = []
        for j in range(k):
            l = (j + 1) % k
            f.extend([(j, l, j + k), (l, l + k, j + k)])
        if caps:
            for j in range(1, k - 1):
                f.extend([(0, j + 1, j), (k, k + j, k + j + 1)])
        self.add(m, pts, np.array(f)[None, :, :] + (np.arange(len(a)) * 2 * k)[:, None, None], True)

    def tube(self, m, coords, r, k=10):
        self.tubes(m, coords[:-1], coords[1:], r, k)

    def boxes(self, m, c, x, y, z):
        c, x, y, z = map(rows, (c, x, y, z))
        pts = np.stack([c + i * x + j * y + w * z for w in [-1, 1] for j in [-1, 1] for i in [-1, 1]], axis=1)
        f = []
        for a, b, k, l in [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]:
            f.extend([(a, b, k), (a, k, l)])
        self.add(m, pts, np.array(f)[None, :, :] + (np.arange(len(c)) * 8)[:, None, None])

    def box(self, m, c, a, b, h):
        self.boxes(m, c, (a / 2, 0, 0), (0, b / 2, 0), (0, 0, h / 2))

    def rail(self, m, d, x, z, R, k):
        p, r, t, u = runat(d)
        q = np.arange(k) * 2 * pi / k
        pts = p[:, None, :] + r[:, None, :] * (x + R * np.cos(q))[:, None] + u[:, None, :] * (z + R * np.sin(q))[:, None]
        j = np.arange(len(d) * k).reshape(-1, k)
        l = np.roll(j, -1, axis=1)
        a = np.roll(j, -1, axis=0)
        b = np.roll(l, -1, axis=0)
        self.add(m, pts, np.stack([j, a, l, l, a, b], axis=-1), True)

    def arrays(self):
        vs = []
        ts = []
        ids = []
        sm = []
        n = 0
        for m, v, i, f in self.out:
            vs.append(v)
            ts.append(i + n)
            n += len(v)
            ids.append(np.full(len(i), m, 'i4'))
            sm.append(np.full(len(i), f, bool))
        v = np.concatenate(vs)
        ts = np.concatenate(ts)
        ids = np.concatenate(ids)
        sm = np.concatenate(sm)
        assert np.isfinite(v).all()
        return (v, ts, ids - 190, sm)


# Slot order in the Blender rail materials. Values are sRGB, metallic and roughness.
style = [
    ('朱漆', (0.66, 0.095, 0.066), 0.18, 0.31),
    ('古金', (0.968, 0.651, 0.191), 0.72, 0.22),
    ('孔雀青', (0.032, 0.297, 0.314), 0.34, 0.26),
    ('轨钢', (0.64, 0.66, 0.65), 0.76, 0.22),
    ('乌金', (0.116, 0.107, 0.098), 0.6, 0.33),
    ('棕皮', (0.234, 0.076, 0.046), 0.08, 0.52),
    ('浅金', (0.997, 0.838, 0.488), 0.64, 0.19),
    ('黛蓝', (0.055, 0.121, 0.147), 0.37, 0.3),
]


def rails():
    b = Parts()
    d = np.linspace(0, L, round(L / 0.396), endpoint=False)
    for k in (-1, 1):
        b.rail(193, d, 0.477 * k, 0, 0.068, 12)
        b.rail(191, d, 0.533 * k, -0.104, 0.021, 6)
        b.rail(190, d, 0.42 * k, -0.138, 0.059, 8)
    b.rail(197, d, 0, -0.397, 0.121, 10)
    b.rail(191, d, 0, -0.526, 0.022, 6)
    railmesh = b.arrays()
    b = Parts()
    d = np.linspace(0, L, round(L / 1.32), endpoint=False)
    p, r, t, u = runat(d)
    b.boxes(190, p - u * 0.156, r * 0.572, t * 0.067, u * 0.046)
    for sg in (-1, 1):
        b.boxes(191, p + sg * r * 0.475 - u * 0.109, r * 0.103, t * 0.079, u * 0.044)
        b.tubes(192, p - u * 0.158 + r * 0.45 * sg, p - u * 0.404, 0.045, 6, caps=False)
        b.tubes(190, p - u * 0.407, vect(np.roll(d, -1), sg * 0.462, 0, -0.191), 0.04, 6, caps=False)
    b.boxes(191, p - u * 0.241, r * 0.056, t * 0.071, u * 0.102)
    return (railmesh, b.arrays())



def cart():
    b = Parts()
    b.box(194, [0, 0, 0.213], 1.11, 1.91, 0.19)
    b.box(192, [0, 0, 0.317], 1.22, 1.93, 0.125)
    b.box(191, [0, 0, 0.386], 1.22, 1.92, 0.025)
    for sg in (-1, 1):
        x = sg * 0.48
        for y in [-0.58, 0.58]:
            for z in [0.128, -0.115]:
                b.tubes(194, [x - 0.083, y, z], [x + 0.083, y, z], 0.071 if z < 0 else 0.079, 18)
            b.tubes(191, [x - 0.1, y, 0.13], [x + 0.1, y, 0.13], 0.047, 14)
            b.box(197, [sg * 0.596, y, 0.015], 0.055, 0.18, 0.34)
        b.box(190, [sg * 0.566, -0.016, 0.568], 0.101, 1.81, 0.41)
        b.box(191, [sg * 0.572, -0.019, 0.769], 0.117, 1.811, 0.038)
        b.box(192, [sg * 0.609, -0.016, 0.596], 0.03, 1.7, 0.206)
        for y in np.linspace(-0.74, 0.74, 9):
            b.tubes(191, [sg * 0.619, y, 0.594], [sg * 0.642, y, 0.594], 0.029, 12)
        b.tube(191, [[sg * 0.523, -0.56, 0.743], [sg * 0.523, -0.44, 0.894], [sg * 0.523, 0.4, 0.894], [sg * 0.523, 0.758, 0.741]], 0.037, 12)
        b.box(195, [sg * 0.254, -0.53, 0.49], 0.45, 0.61, 0.182)
        b.box(195, [sg * 0.254, -0.831, 0.864], 0.443, 0.174, 0.773)
        b.box(197, [sg * 0.254, -0.858, 1.333], 0.424, 0.17, 0.233)
        b.tube(194, [[sg * 0.26, -0.77, 1.21], [sg * 0.408, -0.468, 1.08], [sg * 0.412, -0.183, 0.83], [sg * 0.36, -0.127, 0.812]], 0.043)
    xs = np.linspace(-0.606, 0.606, 65)
    zs = 0.765 + 0.097 * np.exp(-(xs / 0.185) ** 2) + 0.081 * (xs / 0.606) ** 4
    ys = 0.89 - 0.39 * xs ** 2
    topedge = np.stack((xs, ys, zs), 1)
    b.tube(191, topedge, 0.027, 12)
    b.tube(191, topedge - [0, 0, 0.129], 0.011, 8)
    for j in range(len(xs) - 1):
        a = topedge[j]
        h = topedge[j + 1]
        for zz, ee, m in [(a[2] - 0.124, h[2] - 0.124, 192), (0.344, 0.344, 190)]:
            bottom = a.copy()
            bottom[2] = zz
            end = h.copy()
            end[2] = ee
            b.add(m, [a, h, bottom, end], [[0, 2, 1], [1, 2, 3]])
            a = bottom
            h = end
    for sg in [-1, 1]:
        for j in range(2):
            c = 0.282 + 0.172 * j
            a = np.linspace(0, 2.67 * pi, 36)
            radius = np.linspace(0.009, 0.052, len(a))
            x = sg * (c - radius * np.cos(a))
            z = 0.702 + 0.028 * j + radius * np.sin(a)
            b.tube(196, np.stack([x, 0.878 - 0.39 * x * x, z], 1), 0.006, 6)
        b.tube(191, [[sg * 0.485, 0.55, 0.42], [sg * 0.483, 0.61, 0.77], [sg * 0.364, 0.625, 0.841], [sg * 0.219, 0.625, 0.841], [sg * 0.18, 0.58, 0.687]], 0.023)
        b.tubes(195, [sg * 0.375, 0.625, 0.841], [sg * 0.22, 0.625, 0.841], 0.029, 12)
    for m, r0, depth in [(191, 0.129, 0.87), (194, 0.112, 0.855), (191, 0.101, 0.847), (190, 0.09, 0.838)]:
        b.tubes(m, [0, depth, 0.731], [0, depth + 0.046, 0.731], r0, 36)
    for j in range(8):
        a = j * pi / 4
        b.tubes(196, [0.018 * cos(a), 0.83, 0.731 + 0.018 * sin(a)], [0.074 * cos(a), 0.83, 0.731 + 0.074 * sin(a)], 0.012, 9, 0.002)
    return b.arrays()
