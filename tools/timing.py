"""Map a 60 fps delivery timeline to the continuous clocks of the Metal shots.

Each shot contains output/source times (in seconds). Source time is sampled
directly by the camera, material and motion-blur shaders on every frame.
The last control point is the first instant outside the shot.
"""

from bisect import bisect_right

FPS = 60
SHOTS = {
    "pulse": [
        (18, [(0, 0), (0.5, 0.55), (1, 1.067), (1.5, 1.5)]),
        (17, [(1.5, 1.5), (2, 2.078)]),
        (15, [(2, 2.5), (2.25, 2.794), (2.5, 3.193), (2.75, 3.5)]),
        (
            7,
            [
                (2.75, 3.5),
                (3, 3.938),
                (3.375, 4.245),
                (3.75, 4.531),
                (4.78, 5.445),
                (5.375, 5.842),
                (5.5, 6),
            ],
        ),
    ],
    "symbol": [
        (
            8,
            [
                (5.5, 6),
                (5.75, 6.217),
                (6.25, 6.694),
                (6.75, 7.118),
                (7, 7.422),
                (7.5, 7.836),
                (8, 8.218),
                (8.5, 8.75),
            ],
        ),
        (10, [(8.5, 8.75), (9, 9.361), (10.5, 10.75)]),
        (8, [(10.5, 10.75), (11.25, 11.5)]),
    ],
    "curve": [
        (6, [(11.25, 11.5), (11.75, 12.116), (12, 12.433), (13, 13.5)]),
        (11, [(13, 13.5), (14, 14.5)]),
        (11, [(14, 14.5), (14.5, 15)]),
        (13, [(14.5, 15), (15, 15.393), (15.5, 15.75)]),
    ],
    "glass": [
        (10, [(15.5, 15.75), (16, 16.407), (16.5, 16.826), (17, 17.187)]),
        (
            8,
            [
                (17, 17.187),
                (17.5, 17.778),
                (18, 18.316),
                (18.5, 18.680),
                (18.875, 18.951),
                (19, 19.083),
                (19.5, 19.548),
                (20, 20.039),
                (21, 21.007),
                (21.25, 21.5),
            ],
        ),
    ],
    "player": [
        (
            7,
            [
                (21.25, 21.5),
                (21.5, 21.784),
                (21.87, 22.059),
                (22.5, 22.5),
                (24.86, 24.86),
                (25.375, 25.369),
                (25.5, 25.5),
            ],
        ),
    ],
    "assembly": [
        (
            8,
            [
                (25.5, 25.5),
                (25.75, 25.748),
                (26, 26.038),
                (26.75, 26.882),
                (26.875, 27.052),
                (27, 27.235),
                (27.5, 27.855),
                (28, 28.312),
                (28.5, 28.586),
                (29, 29.142),
                (29.5, 29.5),
            ],
        ),
    ],
    "device": [
        (
            9,
            [
                (29.5, 29.5),
                (30.5, 30.497),
                (31, 31.028),
                (32, 32.012),
                (33.8, 33.826),
                (34.25, 34.203),
                (34.5, 34.424),
            ],
        ),
    ],
    "finale": [
        (16, [(34.5, 34.5), (35, 35)]),
        (16, [(35, 35), (35.5, 35.5)]),
        (16, [(35.5, 35.5), (36, 36)]),
        (11, [(36, 36), (36.5, 36.461), (37, 36.93), (37.5, 37.451)]),
        (8, [(37.5, 37.451), (37.75, 37.716), (38, 38.207), (38.5, 38.716)]),
        (4, [(38.5, 38.716), (42, 42)]),
    ],
}


def clock(points):
    """Cubic monotone interpolation. A shot never runs backwards."""
    x, y = zip(*points)
    slopes = [(b - a) / (t - s) for s, t, a, b in zip(x, x[1:], y, y[1:])]
    if min(slopes) <= 0:
        raise ValueError(points)
    tangents = [slopes[0]] + [2 * a * b / (a + b) for a, b in zip(slopes, slopes[1:])] + [slopes[-1]]

    def evaluate(t):
        i = min(len(slopes) - 1, max(0, bisect_right(x, t) - 1))
        span = x[i + 1] - x[i]
        q = (t - x[i]) / span
        return (
            y[i]
            + (y[i + 1] - y[i]) * q * q * (3 - 2 * q)
            + span * q * (1 - q) * ((1 - q) * tangents[i] - q * tangents[i + 1])
        )

    return evaluate


def timeline():
    head = 0
    for scene, runs in SHOTS.items():
        for samples, pts in runs:
            start, end = round(pts[0][0] * FPS), round(pts[-1][0] * FPS)
            if start != head or start >= end:
                raise ValueError((scene, start, head))
            head = end
            mapping = clock(pts)
            times = [mapping(i / FPS) for i in range(start, end)]
            yield scene, samples, times, pts[0][1], pts[-1][1]
    if head != 42 * FPS:
        raise ValueError(head)
