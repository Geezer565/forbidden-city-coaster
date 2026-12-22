'Passenger camera and the four opening shots. Times in seconds.'
from math import sin, cos, radians, pi
import numpy as np
from pathway import L, at, when, blur, envelope, norm, ramp, sample, pos, right, tang, top, speed, rooms, roll, fps, frames


def orient(d):
    d = np.atleast_1d(d)
    p, r, t, u = [sample(x, d) for x in [pos, right, tang, top]]
    return (p, norm(r), norm(t), norm(u))



def keyframes(d):
    p, r, t, u = orient(d)
    v = sample(speed, d)
    fast = ramp(v, 12.0, 45.0)
    eye = p + u * (1.4 - 0.051 * fast[:, None] + 0.265 * envelope(d, 791, 804, 7)[:, None]) - t * 0.37
    eye += r * (0.012 * np.sin(d * 0.49) + fast * 0.0032 * np.sin(d * 1.53))[:, None] + u * (0.009 * np.sin(d * 0.78) + fast * 0.0037 * np.sin(d * 2 * pi / 2.64))[:, None]
    lead = 1.85 + v * 0.25
    gaze = norm(sample(pos, d + lead) - p)
    gaze = norm(gaze * 0.61 + t * 0.39 - u * (0.074 + 0.033 * fast)[:, None])
    look = np.zeros_like(v)
    for a, b, pt, end in [
        (406, 425, (0, -92.65, 13.26), 9.0),
        (481, 496.7, (0, -27.95, 11.99), 6.5),
        (545, 562.8, (0, 32.3, 12.54), 8.6),
        (746, 763, (0, 226.58, 6.32), 7.8),
        (789, 800.4, (0.2, 261.48, 5.56), 6.75),
        (829, 842, (-11.6, 294.42, 5.52), 7.1)
    ]:
        w = envelope(d, a, b, end)
        aim = norm(np.array(pt) - eye)
        view = norm(gaze * 0.118 + aim * 0.882)
        w *= ramp((aim * t).sum(1), -0.92, 0.11)
        look += w
        gaze = norm(gaze * (1.0 - w[:, None]) + view * w[:, None])
    gaze = norm(gaze + np.array([0.0, 0.0, 1.0]) * (0.15 * envelope(d, 422, 425, 4) + 0.115 * envelope(d, 757, 760, 4))[:, None])
    gaze = norm(blur(gaze, 31))
    sky = norm(blur(u, 8))
    strength = (0.16 + 0.6 * sum((envelope(d, a, b, 5) for a, b in rooms))) * (1.0 - ramp(abs(np.sin(sample(roll, d) * 0.5)), 0.05, 0.52))
    axis = norm(np.cross(gaze, norm(sky * (1 - strength[:, None]) + np.array([0, 0, 1]) * strength[:, None])))
    up = norm(np.cross(axis, gaze))
    lens = blur(18.36 - 0.071 * v + look * 2.5, 22)
    return (eye, axis, gaze, up, lens)

keys = keyframes(at(np.arange(2 * frames) / (fps * 2)))


def cameras(d):
    j = np.atleast_1d(when(np.asarray(d) % L)) * fps * 2
    i = j.astype(int)
    fr = j - i
    out = []
    for n, block in enumerate(keys):
        w = fr if n == 4 else fr[:, None]
        a = block[i % len(block)] * (1 - w) + block[(i + 1) % len(block)] * w
        out.append(norm(a) if n in (1, 2, 3) else a)
    return tuple(out)



def timed(t):
    return tuple((x[0] for x in cameras(at(t))))



def ease(v):
    a = min(max(v, 0.0), 1.0)
    return a ** 3 * (a * (a * 6 - 15) + 10)



def turn(ts, start, mid, end):
    return ease((ts - start) / (mid - start)) if ts < mid else 1.0 - ease((ts - mid) / (end - mid))



def clock(t):
    """Map film time to route time. The train rests until 26 seconds."""
    u = (t - 26.0) / 4.0
    return 0.0 if t <= 26 else 4 * u ** 3 - 2 * u ** 4 if t < 30 else t - 28.0



def look(c, f, l):
    c = np.array(c)
    f = norm(np.array(f) - c)
    x = norm(np.cross(f, [0, 0, 1]))
    h = norm(np.cross(x, f))
    return (c, x, f, h, l)



def shot(t, k):
    """Return position, right, front, up and focal length for one camera."""
    if k == 0:
        u = t / 8.12
        return look((143 - 150 * u, 1434 - 223 * u, 352 - 114 * u), (3 - 3 * u, 96 + 49 * u, 1), 28.55 - 1.15 * u)
    if k == 1:
        u = (t - 7.01) / 6.04
        return look((-445.2 + 55.2 * u, 520.0 + 27 * u, 14.5 + 16.7 * u), (-365.0 - 0.4 * u, 467.8, 14.59 + 1.5 * u), 36.0 - 1.2 * u)
    if k == 2:
        u = (t - 11.74) / 6.27
        return look((38.0 - 44 * u, -201.0 + 32.0 * u, 52.0 - 8.0 * u), (-2, -92.0, 21.75 - 0.9 * u), 36.0 - 3.7 * u)
    if k == 3:
        u = min(1.0, max(0.0, (t - 16.67) / 5.04))
        q = 1.0 - (1.0 - u) ** 1.76
        settle = ease((t - 19.58) / 2.13)
        base = look((-16 * (1 - q) ** 1.51, -593.0 + 81.656 * q, 32.4 - 29.755 * q), (0, -484.0, 16.4 - 11.21 * q), 26.0 - 8.532 * q)
        eye = ridecam(t)
        return tuple((a + (b - a) * settle for a, b in zip(base, eye)))
    return ridecam(t)



def ridecam(t):
    """Glances stay attached to the seat, including the two crests."""
    d = clock(t)
    c, r, f, u, l = timed(d)
    yaw = 0
    pitch = 0
    if t < 29.8:
        q = ease((t - 21.73) / 1.27)
        h = ease((t - 23.0) / 2.08)
        b = ease((t - 25.08) / 1.58)
        yaw = 28.4 * q - 49.8 * h + 21.4 * b
        pitch = 10.4 * (1.0 - ease((t - 21.73) / 2.04)) - 9.4 * turn(t, 22.95, 24.67, 26.67) - 2.61 * turn(t, 26.36, 27.78, 29.8)
        c = c + u * (0.008 * sin(t * 2.03) * float(1.0 - ease((t - 26.0) / 2.0)))
    # Start, peak and end in route time, then extra yaw and pitch in degrees.
    for a, m, e, Y, P in [
        (3.5, 6.0, 8.6, -21, -4),
        (10.6, 13.45, 16.1, 15, -3),
        (18.45, 20.91, 22.93, 0, 9),
        (25.52, 27.25, 30.5, 36, 34),
        (31.4, 32.97, 35.19, -15, 1),
        (35.1, 36.6, 38.45, 8, 5),
        (40.3, 41.87, 44.3, -32, 6),
        (49.25, 51.06, 52.58, -5, 4),
        (54.47, 56.23, 58.86, 40, 12),
        (68.95, 71.6, 74.16, -14, 8),
        (74.43, 75.53, 77.79, -9, 9),
        (79.8, 81.69, 83.38, -25, 1),
        (84.0, 85.27, 87.13, 18, 8),
        (92.35, 94.65, 96.92, 12, 3),
        (96.9, 98.67, 101.3, 32, 0),
        (119.23, 123.32, 125.94, -51, -14),
        (196.6, 199.86, 202.03, 45, -13)
    ]:
        if a < d < e:
            w = turn(d, a, m, e)
            yaw += Y * w
            pitch += P * w
    yaw = radians(yaw)
    pitch = radians(pitch)
    nx = r * cos(yaw) - f * sin(yaw)
    ff = f * cos(yaw) + r * sin(yaw)
    return (c, nx, ff * cos(pitch) + u * sin(pitch), u * cos(pitch) - ff * sin(pitch), l)

cuts = [7.62, 12.39, 17.42, 21.67]


def slate(t):
    """Index of outgoing shot and incoming weight during each dissolve."""
    for j, (c, span) in enumerate(zip(cuts, [1.12, 1.05, 1.13, 1.34])):
        if t < c - span / 2:
            return (j, 0)
        if t < c + span / 2:
            return (j, ease((t - c) / span + 0.5))
    return (4, 0)
