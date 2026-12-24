"""A racing helmet of the sixties, open at the face, with goggles."""
import numpy as np

from .bodywork import Shell, bent, facing
from .shapes import Mesh, unit
from .skin import join, meet


def helmet(head, size):
    """For a head whose middle is `head` and that is `size` (wide, tall, deep)
    metres large; it looks along +Z."""
    head = np.asarray(head, float)
    half = np.asarray(size, float) / 2 + [0.016, 0.024, 0.018]
    middle = np.array([0, 0.012, -0.004])
    ball = lambda p, grow: (np.linalg.norm((p - middle) / (half + grow), axis=-1) - 1) * half.min()

    def field(p):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
        # Low behind, over the ears at the side, above the brow in front.
        rim = np.where(z > 0, 0.052 + 0.012 * np.clip(z / half[2], 0, 1), 0) + np.where(z <= 0, 0.052 * np.exp(-((z / 0.055) ** 2)), 0) - 0.052 * np.exp(-(((z + 0.02) / 0.05) ** 2)) - 0.050 * (z < 0) * (1 - np.exp(-((z / 0.055) ** 2)))
        shell = meet(ball(p, 0.007), -ball(p, -0.004), 0.004)
        shell = meet(shell, (rim - y) * 0.75, 0.006)
        # The peak.
        arc = np.abs(y - 0.070 + 0.45 * (z - half[2]) + 2.6 * x * x) - 0.0035
        peak = meet(arc, (np.hypot(x / 0.092, (z - half[2] * 0.72) / 0.078) - 1) * 0.075, 0.004)
        return join(shell, np.maximum(peak, -ball(p, 0.0)), 0.006)

    r = half + 0.012
    shell = Shell(field, (-r[0] - 0.02, -0.12, -r[2] - 0.03), (r[0] + 0.02, r[1] + 0.03, 0.19), 0.0048, "helmet")
    shell.paint("paint red", "top", lambda x, z: np.abs(x) - 0.017, "top", -2, lambda p: p[:, 1] > 0.02)
    m = Mesh({"leather": 0.5})
    shell.into(m)
    front = half[2] + 0.018
    for s in (-1, 1):
        # Leather over the ears, down to the strap under the chin.
        flap = [[(s * (half[0] + 0.001 - 0.030 * v), 0.012 - 0.105 * v, -0.045 + 0.06 * u + 0.02 * v) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 6)]
        uvs = [[(u * 0.06, v * 0.1) for u in range(5)] for v in range(6)]
        m.grid("leather", flap, uvs, flip=s < 0)
        m.grid("leather", np.array(flap) - [s * 0.003, 0, 0], uvs, flip=s > 0)
        jaw = np.array(flap[-1][2])
        m.tube("leather", bent([jaw + [0, 0.012, 0], jaw * [0.80, 1, 1] + [0, -0.026, 0.022], [0, jaw[1] - 0.034, jaw[2] + 0.036]]), 0.0045, 8)
        # Goggles, pushed up on the helmet.
        way = unit((s * 0.32, 0.62, 1))
        at = np.array([s * 0.036, 0.098, front - 0.030])
        spin = facing(way)
        m.lathe("chrome", [(0.030, -0.012), (0.034, -0.008), (0.034, 0.004), (0.030, 0.007), (0.027, 0.004)], at, 28, spin, crease=60)
        m.lathe("window", [(0.029, 0.002), (0.018, 0.006), (0.0, 0.0075)], at, 28, spin, crease=80)
        m.lathe("leather", [(0.028, -0.022), (0.040, -0.014), (0.037, -0.006), (0.030, -0.006)], at, 28, spin, crease=70)
    band = [((half[0] + 0.0095) * np.sin(a), 0.100 - 0.055 * (1 - np.cos(a)) / 2, (half[2] + 0.0095) * np.cos(a) * 0.98) for a in np.linspace(0.42, 2 * np.pi - 0.42, 33)]
    band = np.array([(p - middle) / np.linalg.norm((p - middle) / (half + 0.0085)) + middle for p in band])
    m.grid("leather", np.stack([band + [0, 0.009, 0], band - [0, 0.009, 0]]), [[(i * 0.02, k * 0.02) for i in range(33)] for k in range(2)], flip=True)
    m.grid("leather", np.stack([band + [0, 0.009, 0], band - [0, 0.009, 0]]), [[(i * 0.02, k * 0.02) for i in range(33)] for k in range(2)])
    out = Mesh({"leather": 0.5})
    out.put(m, head)
    return out
