"""Things of glass for a table. Every piece stands on y = 0 at the origin;
walls have an inner and an outer side, liquids are bodies of their own."""
import numpy as np

from .shapes import Mesh, turn, unit
from .village import smooth_line


def curve(points, steps=7):
    return smooth_line([(r, y, 0.0) for r, y in points], steps)[:, :2]


def blown(material, outer, inner, sides=72, sizes=None):
    """`outer` goes up from the foot to the rim, `inner` back down to the axis."""
    m = Mesh(sizes)
    m.lathe(material, np.vstack([curve(outer), curve(inner)]), sides=sides, crease=60)
    return m


def wine_glass():
    """The glass and the wine in it."""
    foot = [(0.0, 0.0), (0.036, 0.0), (0.0375, 0.0012), (0.030, 0.0030), (0.012, 0.0062), (0.0052, 0.013), (0.0038, 0.030), (0.0036, 0.065),
            (0.0042, 0.086), (0.0100, 0.0965), (0.026, 0.108), (0.0375, 0.128), (0.0405, 0.150), (0.0385, 0.178), (0.0340, 0.205), (0.0322, 0.216)]
    bowl = [(0.0314, 0.2163), (0.0332, 0.205), (0.0377, 0.178), (0.0397, 0.150), (0.0367, 0.1285), (0.0252, 0.1092), (0.0090, 0.0985), (0.0, 0.0972)]
    glass = blown("thin glass", foot, bowl)
    wine = Mesh()
    side = [(0.0, 0.0976), (0.0088, 0.0989), (0.0249, 0.1097), (0.0363, 0.1289), (0.0386, 0.139)]
    wine.lathe("wine", np.vstack([curve(side), [(0.0389, 0.1412), (0.0378, 0.1402), (0.0, 0.1400)]]), sides=72, crease=50)
    return glass, wine


def bottle():
    """A wine bottle: glass, wine, cork and a paper label."""
    outer = [(0.0, 0.004), (0.030, 0.0), (0.0365, 0.004), (0.0375, 0.012), (0.0375, 0.10), (0.0375, 0.182), (0.0350, 0.200), (0.0240, 0.222),
             (0.0160, 0.240), (0.0145, 0.262), (0.0143, 0.284)]
    lip = [(0.0143, 0.2845), (0.0162, 0.2855), (0.0162, 0.2945), (0.0148, 0.2965), (0.0100, 0.2965), (0.0095, 0.2945), (0.0095, 0.262)]
    inner = [(0.0110, 0.240), (0.0195, 0.222), (0.0312, 0.199), (0.0338, 0.181), (0.0338, 0.014), (0.0300, 0.008), (0.0, 0.022)]
    glass = Mesh()
    glass.lathe("bottle glass", np.vstack([curve(outer), lip, curve(inner, 5)]), sides=72, crease=55)
    m = Mesh()
    m.lathe("cork", [(0.0092, 0.274), (0.0092, 0.299), (0.0085, 0.301), (0.0, 0.301)], sides=28)
    angle, rows = np.linspace(-1.25, 1.25, 40), []
    for y in (0.150, 0.062):
        rows.append([(0.0378 * np.sin(a), y, 0.0378 * np.cos(a)) for a in angle])
    m.grid("label", np.array(rows), [[(u, v) for u in np.linspace(0, 1, 40)] for v in (0.0, 1.0)],
           normals=np.array([[(np.sin(a), 0, np.cos(a)) for a in angle]] * 2))
    return glass, m


def tumbler():
    """A cut glass with a finger of whisky and a cube of ice."""
    glass, whisky, ice = Mesh(), Mesh(), Mesh()
    sides, tall = 10, 0.088
    angle = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = lambda r, y: np.array([(r * np.cos(a), y, -r * np.sin(a)) for a in angle])
    lines = [ring(0.0335, 0.0), ring(0.0375, 0.006), ring(0.0395, 0.055), ring(0.0385, 0.066)]
    glass.polygon("solid glass", lines[0][::-1])
    for low, high in zip(lines, lines[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            glass.polygon("solid glass", [low[i], low[j], high[j], high[i]])
    glass.lathe("solid glass", np.vstack([[(0.0385 * np.cos(np.pi / sides), 0.066)], curve([(0.0390, 0.070), (0.0395, tall - 0.001), (0.0385, tall), (0.0372, tall - 0.001),
                                                                                       (0.0350, 0.030), (0.0325, 0.020), (0.0, 0.0185)])]), sides=60, crease=50)
    whisky.lathe("whisky", [*curve([(0.0, 0.0190), (0.0318, 0.0205), (0.0346, 0.0300), (0.0356, 0.0440)]), (0.0, 0.0438)], sides=60, crease=50)
    ice.box("ice", (0.006, 0.040, 0.004), (0.030, 0.029, 0.030), turn(32) @ turn(12, "x") @ turn(9, "z"), bevel=0.0035)
    return glass, whisky, ice


def ball(r=0.045):
    """A solid ball on a turned foot of brass."""
    m = Mesh()
    a = np.linspace(-np.pi / 2, np.pi / 2, 41)
    m.lathe("crystal", np.column_stack([r * np.cos(a), r * np.sin(a) + r + 0.012]), sides=80, crease=80)
    foot = Mesh()
    foot.lathe("brass", curve([(0.0, 0.0), (0.030, 0.0), (0.031, 0.003), (0.024, 0.007), (0.021, 0.012), (0.0245, 0.0215), (0.0235, 0.0225), (0.018, 0.0165), (0.0, 0.0125)]), sides=48, crease=50)
    return m, foot


def brilliant(wide=0.05):
    """A round brilliant lying on its point's side."""
    r, m = wide / 2, Mesh()
    ring = lambda n, radius, y, off=0.0: [np.array([radius * np.cos(t), y, radius * np.sin(t)]) for t in 2 * np.pi * (np.arange(n) + off) / n]
    table, stars, high, low = ring(8, 0.55 * r, 0.30 * r), ring(8, 0.78 * r, 0.17 * r, 0.5), ring(16, r, 0.02 * r), ring(16, r, -0.02 * r)
    belly, point = ring(8, 0.40 * r, -0.53 * r, 0.5), np.array([0, -0.87 * r, 0])
    faces = [table]
    for i in range(8):
        j = (i + 1) % 8
        faces += [[table[i], table[j], stars[i]], [table[i], stars[i], high[2 * i], stars[i - 1]], [stars[i], high[2 * i], high[2 * i + 1]],
                  [stars[i], high[2 * i + 1], high[(2 * i + 2) % 16]], [belly[i], low[2 * i], low[2 * i + 1]], [belly[i], low[2 * i + 1], low[(2 * i + 2) % 16]],
                  [point, belly[i - 1], low[2 * i], belly[i]]]
    faces += [[high[i], high[(i + 1) % 16], low[(i + 1) % 16], low[i]] for i in range(16)]
    middle = np.array([0, -0.2 * r, 0])
    for f in faces:
        f = np.array(f)
        n = np.cross(f[1] - f[0], f[2] - f[0])
        m.polygon("diamond", f if n @ (f.mean(0) - middle) > 0 else f[::-1])
    # On a facet of its lower half, leaning on the edge.
    out = Mesh()
    out.put(m, (0, 0, 0), turn(-41, "z"))
    low = min(p[:, 1].min() for part in out.parts.values() for p in part.points)
    put = Mesh()
    put.put(out, (0, -low, 0))
    return put


def candle_holder():
    """A frosted cup with a burning candle in it."""
    cup = blown("frosted glass", [(0.0, 0.0), (0.030, 0.0), (0.034, 0.004), (0.036, 0.030), (0.038, 0.075), (0.0385, 0.082)],
                [(0.0360, 0.0820), (0.0355, 0.075), (0.0335, 0.030), (0.0305, 0.009), (0.0, 0.008)])
    m = Mesh()
    m.lathe("wax", [(0.0, 0.0085), (0.0215, 0.0085), (0.0220, 0.034), (0.0205, 0.0375), (0.012, 0.0355), (0.0, 0.0350)], sides=36, crease=60)
    m.tube("iron", [(0, 0.035, 0), (0.0004, 0.041, 0), (0.0012, 0.045, 0)], 0.0009, 6)
    m.lathe("flame", curve([(0.0, 0.0405), (0.0032, 0.044), (0.0040, 0.049), (0.0026, 0.057), (0.0010, 0.064), (0.0, 0.069)]), sides=16, crease=80)
    return cup, m


def lemons():
    """Two of them, one lying against the other."""
    profile = [(0.0, -0.043), (0.0045, -0.041), (0.0075, -0.036), (0.0165, -0.029), (0.0265, -0.012), (0.0275, 0.006), (0.0190, 0.027),
               (0.0085, 0.036), (0.0050, 0.0405), (0.0, 0.0420)]
    m, one = Mesh(), Mesh()
    one.lathe("lemon", curve(profile), sides=40, crease=80)
    m.put(one, (0, 0.027, 0), turn(35) @ turn(90, "x"))
    m.put(one, (0.060, 0.0265, 0.022), turn(-50) @ turn(86, "x"))
    return m
