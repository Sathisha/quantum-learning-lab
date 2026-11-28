"""Shared pieces for the quantum-foundations animations: palette, a Bloch sphere drawn
with an oblique projection (computed exactly, no 3-D renderer), and the state maths."""
from manim import *
import numpy as np

BG, INK, MUT, LINE = "#0f141b", "#e4e9f0", "#9aa7b9", "#3a4656"
BLUE, MAG, AMB, GRN, RED = "#7eb0ff", "#f28ab9", "#f0aa5a", "#6fd39d", "#ff8f86"
FONT = "DejaVu Sans"
config.background_color = BG
config.frame_rate = 30
config.pixel_width, config.pixel_height = 1280, 720

S2 = np.sqrt(2)
K0, K1 = np.array([1, 0], complex), np.array([0, 1], complex)
KP, KM = (K0 + K1) / S2, (K0 - K1) / S2
KPI, KMI = (K0 + 1j * K1) / S2, (K0 - 1j * K1) / S2
I2 = np.eye(2); X = np.array([[0, 1], [1, 0]], complex); Z = np.diag([1, -1]).astype(complex)
H = np.array([[1, 1], [1, -1]], complex) / S2; S = np.diag([1, 1j]); T = np.diag([1, np.exp(1j * np.pi / 4)])
M = np.array([[-0.40, 0.93, 0.0], [-0.30, 0.0, 0.93]])   # 3-D Bloch (x, y, z) -> 2-D screen


def bloch(psi):
    a, b = psi
    q = np.conj(a) * b
    return np.array([2 * q.real, 2 * q.imag, abs(a) ** 2 - abs(b) ** 2])


def state(theta, phi):
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])


def rod(v, n, g):
    n = np.asarray(n, float) / np.linalg.norm(n)
    return v * np.cos(g) + np.cross(n, v) * np.sin(g) + n * (n @ v) * (1 - np.cos(g))


def axis_angle(U):
    """Rotation of the Bloch sphere done by U: axis = Bloch vector of eigenvector v1,
    angle = arg(lambda2 / lambda1) (counter-clockwise about that axis)."""
    w, V = np.linalg.eig(U)
    v1 = V[:, 0] / np.linalg.norm(V[:, 0])
    return bloch(v1), float(np.angle(w[1] / w[0]) % (2 * np.pi)), w, V


def txt(s, size=26, color=INK, **kw):
    return Text(s, font=FONT, font_size=size, color=color, **kw)


class Bloch:
    """A Bloch sphere centred at c with radius r, drawn as a 2-D picture."""
    def __init__(self, c=ORIGIN, r=2.4):
        self.c, self.r = np.array(c, float), r

    def P(self, v):
        x, y = M @ np.asarray(v, float)
        return self.c + self.r * np.array([x, y, 0.0])

    def curve(self, f, color=LINE, width=2, dashed=False):
        m = ParametricFunction(lambda t: self.P(f(t)), t_range=[0, TAU, TAU / 120], color=color, stroke_width=width)
        return DashedVMobject(m, num_dashes=60) if dashed else m

    def frame(self, labels=True):
        U, s, _ = np.linalg.svd(M)            # silhouette of a sphere under a linear map is an ellipse
        ell = Ellipse(width=2 * self.r * s[0], height=2 * self.r * s[1], color=LINE, stroke_width=3)
        ell.rotate(np.arctan2(U[1, 0], U[0, 0])).move_to(self.c)
        g = VGroup(ell,
                   self.curve(lambda t: [np.cos(t), np.sin(t), 0], dashed=True),
                   self.curve(lambda t: [np.sin(t), 0, np.cos(t)], dashed=True, width=1.5))
        for a in ([1, 0, 0], [0, 1, 0], [0, 0, 1]):
            g.add(Line(self.P(-np.array(a)), self.P(a), color=LINE, stroke_width=1.5))
        if labels:
            g.add(self.labels())
        return g

    def labels(self, size=22):
        out = VGroup()
        for name, v, d in [("|0⟩", [0, 0, 1], UP), ("|1⟩", [0, 0, -1], DOWN), ("|+⟩", [1, 0, 0], DL * 0.8),
                           ("|−⟩", [-1, 0, 0], UR * 0.8), ("|+i⟩", [0, 1, 0], RIGHT), ("|−i⟩", [0, -1, 0], LEFT)]:
            out.add(txt(name, size, MUT).next_to(self.P(v), d, buff=0.12))
        return out

    def arrow(self, v, color=BLUE, width=6):
        return Arrow(self.c, self.P(v), buff=0, color=color, stroke_width=width,
                     max_tip_length_to_length_ratio=0.14, max_stroke_width_to_length_ratio=12)

    def diameter(self, v, color, width=6):
        v = np.asarray(v, float)
        return VGroup(Line(self.P(-v), self.P(v), color=color, stroke_width=width),
                      Dot(self.P(v), color=color, radius=0.09), Dot(self.P(-v), color=color, radius=0.09))


class VecTracker:
    """Holds a Bloch vector that an animation can turn about an axis."""
    def __init__(self, v):
        self.v0 = np.asarray(v, float); self.n = np.array([0, 0, 1.0]); self.t = ValueTracker(0)

    def get(self):
        return rod(self.v0, self.n, self.t.get_value())

    def reset(self, v, n=(0, 0, 1)):
        self.v0 = np.asarray(v, float); self.n = np.asarray(n, float); self.t.set_value(0)


def fmt(z, d=3):
    z = complex(z); re = 0.0 if abs(z.real) < 1e-9 else z.real; im = 0.0 if abs(z.imag) < 1e-9 else z.imag
    f = lambda x: f"{x:.{d}f}".rstrip("0").rstrip(".").replace("-", "−")
    if im == 0: return f(re)
    if re == 0: return f(im) + "i"
    return f"({f(re)} {'−' if im < 0 else '+'} {f(abs(im))}i)"
