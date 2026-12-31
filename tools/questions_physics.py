"""Physics questions. Format and rules: tools/question_bank.py.

Run `python tools/questions_physics.py` to check every answer and write site/bank/phy-*.json.
Checks use a different route from the solution where they can: small simulations, sums or solved equations.
"""
import sys
from cmath import phase, rect
from math import asin, atan, atan2, cos, degrees, e, exp, isclose, log, pi, radians, sin, sqrt, tan

from question_bank import Bank, num, only

bank = Bank("phy")
q = bank.q


def value(text):
    return float(str(text).replace(r"\times10^{", "e").replace("}", ""))


def n(section, difficulty, stem, unit, options, solution, computed, tol=1e-5, **rest):
    """A question whose options are numbers with one unit; the first must match `computed`."""
    tail = rf"\ {unit}" if unit else ""
    q(section, difficulty, stem, [f"${o}{tail}$" for o in options], solution, num(computed, *map(value, options), tol=tol), **rest)


def integral(f, a, b, steps=20000):
    h = (b - a) / steps
    return sum(f(a + (i + .5) * h) for i in range(steps)) * h


def diff(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def root(f, a, b):
    """Bisection for a sign change of f between a and b."""
    fa = f(a)
    for _ in range(80):
        m = (a + b) / 2
        if (f(m) > 0) == (fa > 0):
            a = m
        else:
            b = m
    return (a + b) / 2


def step(f, t, y, h):
    k1 = f(t, y)
    k2 = f(t + h / 2, [a + h / 2 * k for a, k in zip(y, k1)])
    k3 = f(t + h / 2, [a + h / 2 * k for a, k in zip(y, k2)])
    k4 = f(t + h, [a + h * k for a, k in zip(y, k3)])
    return [a + h / 6 * (p + 2 * r + 2 * s + u) for a, p, r, s, u in zip(y, k1, k2, k3, k4)]


def solve(f, y, end, steps=2000):
    """Integrates dy/dt = f(t, y) from t = 0 to `end`."""
    h = end / steps
    for i in range(steps):
        y = step(f, i * h, y, h)
    return y


def until(f, y, stop, h=1e-3):
    """Integrates until stop(t, y) changes from false to true; returns t and y there."""
    t = 0
    for _ in range(10 ** 6):
        new = step(f, t, y, h)
        if stop(t + h, new):
            if h < 1e-9:
                return t, y
            h /= 10
        else:
            t, y = t + h, new
    raise RuntimeError("never stopped")


def linear(rows, right):
    """Solves simultaneous equations by elimination (works for complex numbers too)."""
    m = [list(r) + [b] for r, b in zip(rows, right)]
    for i in range(len(m)):
        p = max(range(i, len(m)), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(len(m)):
            if r != i:
                k = m[r][i] / m[i][i]
                m[r] = [a - k * b for a, b in zip(m[r], m[i])]
    return [m[i][-1] / m[i][i] for i in range(len(m))]


def nodes(parts, fixed):
    """Node voltages of a network. parts: (node, node, admittance); fixed: {node: voltage}."""
    free = sorted({x for p in parts for x in p[:2]} - set(fixed))
    rows, right = [], []
    for f in free:
        row, b = dict.fromkeys(free, 0), 0
        for x, y, g in parts:
            if f in (x, y):
                other = y if f == x else x
                row[f] += g
                if other in fixed:
                    b += g * fixed[other]
                else:
                    row[other] -= g
        rows.append([row[k] for k in free])
        right.append(b)
    return {**fixed, **dict(zip(free, linear(rows, right)))}


def resistance(parts, a, b):
    """Resistance between nodes a and b; parts: (node, node, ohms)."""
    v = nodes([(x, y, 1 / r) for x, y, r in parts], {a: 1, b: 0})
    return 1 / sum((v[a] - v[y if x == a else x]) / r for x, y, r in parts if a in (x, y))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    return sqrt(dot(a, a))


class Dim(tuple):
    """Powers of (mass, length, time, current, temperature)."""
    def __mul__(self, o):
        return Dim(a + b for a, b in zip(self, o))

    def __truediv__(self, o):
        return Dim(a - b for a, b in zip(self, o))

    def __pow__(self, k):
        return Dim(a * k for a in self)


KG, M, S, A, K = (Dim(int(i == j) for j in range(5)) for i in range(5))
ONE = M / M
FORCE = KG * M / S ** 2
JOULE = FORCE * M
VOLT = JOULE / (A * S)
MS, MS2 = r"\text{m s}^{-1}", r"\text{m s}^{-2}"

# ---------------------------------------------------------------- Class 11
# 1 Units and Measurements
_eps = (A * S) ** 2 / (FORCE * M ** 2)
_x = (A * S) ** 2 / (_eps * KG * (M / S) ** 2)
q("11-01.6", 2, r"$e$ and $m$ are the charge and mass of an electron, $\epsilon_0$ is the permittivity of free space and $c$ is the speed of light. What does $\dfrac{e^2}{\epsilon_0mc^2}$ have the dimensions of?",
  ["Length", "Energy", "Time", "A pure number"], r"From Coulomb's law, $\dfrac{e^2}{\epsilon_0r^2}$ is a force, so $\dfrac{e^2}{\epsilon_0}$ has the dimensions of force $\times$ distance$^2$ = energy $\times$ length. $mc^2$ is an energy. Dividing leaves a length.",
  only(_x == M, _x == JOULE, _x == S, _x == ONE), covers="2020-15")
_x = JOULE * S / (A * S)
q("11-01.6", 2, r"$h$ is Planck's constant and $e$ is the charge of an electron. The quantity $h/e$ can be measured in the same units as which of these?",
  ["Magnetic flux", "Electric potential", "Electrical resistance", "Magnetic field"], r"$h/e$ is in $\text{J s C}^{-1}=\text{V s}$. By Faraday's law, emf $=\Delta\Phi/\Delta t$, so a volt second is the unit of magnetic flux (weber).",
  only(_x == FORCE / (A * M) * M ** 2, _x == VOLT, _x == VOLT / A, _x == FORCE / (A * M)), covers="2021-15")
_sf = lambda s: len(s.replace(".", "").lstrip("0"))
q("11-01.3", 1, "Four lengths are measured. Which measurement has the most significant figures?",
  [r"$0.2050\ \text{m}$", r"$0.00031\ \text{m}$", r"$1.20\times10^3\ \text{m}$", r"$0.0472\ \text{m}$"],
  "Zeros in front only place the decimal point, so they do not count. Zeros between digits, and zeros at the end after a decimal point, do count. The numbers of significant figures are 4, 2, 3 and 3. A power of ten does not change the count.",
  only(*(_sf(s) == max(map(_sf, ("0.2050", "0.00031", "1.20", "0.0472"))) for s in ("0.2050", "0.00031", "1.20", "0.0472"))), covers="2023-15")
_acc = M / S ** 2
_ok = lambda a, b: a * (M / S) ** 3 == _acc and b * M ** 2 == _acc
q("11-01.5", 2, r"A particle at position $x$ moving with speed $v$ has acceleration $a=\alpha v^3+\beta x^2$, where $\alpha$ and $\beta$ are constants. What are the dimensions of $\alpha$ and $\beta$?",
  [r"$[\alpha]=[L^{-2}T]$, $[\beta]=[L^{-1}T^{-2}]$", r"$[\alpha]=[L^{2}T^{-1}]$, $[\beta]=[L^{-1}T^{-2}]$", r"$[\alpha]=[L^{-2}T]$, $[\beta]=[L^{3}T^{-2}]$", r"$[\alpha]=[L^{-2}T^{-5}]$, $[\beta]=[L^{-1}T^{-2}]$"],
  r"Each term must have the dimensions of acceleration, $[LT^{-2}]$. $[\alpha]=\dfrac{[LT^{-2}]}{[L^3T^{-3}]}=[L^{-2}T]$ and $[\beta]=\dfrac{[LT^{-2}]}{[L^2]}=[L^{-1}T^{-2}]$.",
  only(_ok(S / M ** 2, ONE / M / S ** 2), _ok(M ** 2 / S, ONE / M / S ** 2), _ok(S / M ** 2, M ** 3 / S ** 2), _ok(ONE / M ** 2 / S ** 5, ONE / M / S ** 2)), covers="2026-1")
_rho, _sig = KG / M ** 3, FORCE / M
q("11-01.6", 2, r"A small liquid drop in a spacecraft vibrates about its spherical shape. The period $T$ depends only on its density $\rho$, its radius $r$ and the surface tension $\sigma$ (force per unit length). Which expression for $T$ is dimensionally possible? ($k$ is a pure number.)",
  [r"$k\sqrt{\dfrac{\rho r^3}{\sigma}}$", r"$k\sqrt{\dfrac{\rho r^2}{\sigma}}$", r"$k\sqrt{\dfrac{\sigma}{\rho r^3}}$", r"$k\dfrac{\rho r^3}{\sigma}$"],
  r"$[\rho r^3]=[M]$ and $[\sigma]=[MLT^{-2}]/[L]=[MT^{-2}]$. So $\rho r^3/\sigma$ has dimensions $[T^2]$, and its square root is a time.",
  only(_rho * M ** 3 / _sig == S ** 2, _rho * M ** 2 / _sig == S ** 2, _sig / _rho / M ** 3 == S ** 2, _rho * M ** 3 / _sig == S), covers="2023-10")
n("11-01.5", 2, r"In a new system the unit of mass is $2\ \text{kg}$, the unit of length is $5\ \text{m}$ and the unit of time is $10\ \text{s}$. What is the numerical value of $10\ \text{J}$ in this system?", "",
  [20, 5, 0.5, 100], r"Energy has dimensions $[ML^2T^{-2}]$. The new unit is $\dfrac{2\times5^2}{10^2}=0.5\ \text{J}$, so $10\ \text{J}=20$ new units.", 10 / 2 * (1 / 5) ** 2 * 10 ** 2)
q("11-01.3", 1, r"Three pieces of wire have measured lengths $12.3\ \text{cm}$, $4.567\ \text{cm}$ and $0.89\ \text{cm}$. How should their total length be reported?",
  [r"$17.8\ \text{cm}$", r"$17.76\ \text{cm}$", r"$17.757\ \text{cm}$", r"$18\ \text{cm}$"],
  "The sum is 17.757 cm. In addition, the result keeps only as many decimal places as the least precise value. That is 12.3 cm with one decimal place, so the total is 17.8 cm.",
  only(*(s == f"{12.3 + 4.567 + 0.89:.{min(len(x.split('.')[1]) for x in ('12.3', '4.567', '0.89'))}f}" for s in ("17.8", "17.76", "17.757", "18"))))
# 2 Motion in a Straight Line
n("11-02.4", 2, r"A metro train covers the $1200\ \text{m}$ between two stations in $80\ \text{s}$. It speeds up uniformly from rest for the first $15\ \text{s}$, runs at constant speed, and then slows down uniformly to rest in the last $25\ \text{s}$. What is its constant speed?", MS,
  [20, 15, 30, 24], r"The distance is the area under the speed-time graph, a trapezium with parallel sides $80\ \text{s}$ and $80-15-25=40\ \text{s}$. $\dfrac{80+40}{2}v=1200$, so $v=20\ \text{m s}^{-1}$.",
  1200 / integral(lambda t: min(t / 15, 1, (80 - t) / 25), 0, 80), covers="2021-3")
_k = log(2)
_xx = lambda t: solve(lambda _, y: [y[1], -_k * y[1]], [0, 1], t)[0]
n("11-02.3", 2, r"The engine of a boat is switched off. Water resistance then gives it an acceleration $a=-kv$, where $v$ is its speed and $k$ is a constant. The speed falls to half in time $\tau$. What is the ratio of the distance covered in the first interval $\tau$ to the distance covered in the next interval $\tau$?", "",
  [2, 1, 4, 1.5], r"$\dfrac{dv}{dt}=-k\dfrac{dx}{dt}$, so the distance covered is (loss of speed)$/k$. The speed goes $v_0\to\dfrac{v_0}2\to\dfrac{v_0}4$. The losses are $\dfrac{v_0}2$ and $\dfrac{v_0}4$, a ratio of 2.",
  _xx(1) / (_xx(2) - _xx(1)), covers="2022-1")
_t = root(lambda t: 15 + 10 * t - 5 * t * t, 1, 9)
q("11-02.4", 2, r"A stone is thrown vertically upwards at $10\ \text{m s}^{-1}$ from the top of a tower $15\ \text{m}$ high and falls to the ground at the foot of the tower. For the whole flight, what is the ratio of the average speed to the magnitude of the average velocity? (Take $g=10\ \text{m s}^{-2}$ and ignore air resistance.)",
  [r"$\dfrac53$", r"$\dfrac43$", "$1$", r"$\dfrac73$"], r"It rises $\dfrac{10^2}{2\times10}=5\ \text{m}$, then falls $20\ \text{m}$. The path length is $25\ \text{m}$ and the displacement is $15\ \text{m}$. The time is the same for both, so the ratio is $\dfrac{25}{15}=\dfrac53$.",
  num(integral(lambda t: abs(10 - 10 * t), 0, _t) / abs(integral(lambda t: 10 - 10 * t, 0, _t)), 5 / 3, 4 / 3, 1, 7 / 3), covers="2023-1")
_v = lambda t: min(2 * t, 4, 4 - 2 * (t - 4))
n("11-02.2", 2, r"The graph shows the velocity of a toy car moving along a straight line. What total distance does it cover between $t=0$ and $t=8\ \text{s}$?", r"\text{m}",
  [20, 12, 16, 24], r"Distance is the total area between the graph and the time axis, with every part taken as positive. From 0 to $6\ \text{s}$ the area is $\dfrac{(6+2)}{2}\times4=16\ \text{m}$. From 6 to $8\ \text{s}$ the car moves backwards by $\dfrac12\times2\times4=4\ \text{m}$. The total is $20\ \text{m}$. (The displacement is $16-4=12\ \text{m}$.)",
  integral(lambda t: abs(_v(t)), 0, 8), covers="2023-9",
  figure=("img/phy-vt-toy-car.svg", "Velocity-time graph: velocity rises from 0 to 4 m/s in 2 s, stays at 4 m/s until 4 s, then falls in a straight line through 0 at 6 s to -4 m/s at 8 s"))
n("11-02.4", 2, r"A car moving at a constant $15\ \text{m s}^{-1}$ passes a motorcycle that is just starting from rest in the same direction with constant acceleration $3\ \text{m s}^{-2}$. What is the greatest distance between them before the motorcycle catches the car?", r"\text{m}",
  [37.5, 75, 18.75, 150], r"The gap grows as long as the car is faster, so it is greatest when the speeds are equal: $3t=15$, $t=5\ \text{s}$. The gap is $15\times5-\dfrac12\times3\times5^2=37.5\ \text{m}$.",
  max(15 * i / 1000 - 1.5 * (i / 1000) ** 2 for i in range(10001)), covers="2024-1")
n("11-02.2", 2, r"The position of a particle on the x-axis is $x=t^3-6t^2+9t$, with $x$ in metres and $t$ in seconds. What distance does it travel in the first $3\ \text{s}$?", r"\text{m}",
  [8, 0, 4, 6], r"$v=3t^2-12t+9=3(t-1)(t-3)$, so it turns round at $t=1\ \text{s}$. $x(0)=0$, $x(1)=4\ \text{m}$ and $x(3)=0$. It goes $4\ \text{m}$ out and $4\ \text{m}$ back: $8\ \text{m}$.",
  integral(lambda t: abs(3 * t * t - 12 * t + 9), 0, 3))
n("11-02.3", 2, r"A particle moves along the x-axis with speed $v=4\sqrt{x}$, where $x$ is in metres and $v$ is in $\text{m s}^{-1}$. What is its acceleration?", MS2,
  [8, 4, 2, 16], r"$v^2=16x$. Compare with $v^2=u^2+2ax$: $u=0$ and $2a=16$, so $a=8\ \text{m s}^{-2}$, the same at every point.",
  diff(lambda x: 4 * sqrt(x), 3) * 4 * sqrt(3))
# 3 Motion in a Plane
_ratio = lambda k: (lambda th: max(sin(th) * i / 1e4 - (i / 1e4) ** 2 / 2 for i in range(20001)) / (2 * sin(th) * cos(th)))(atan(k))
q("11-03.9", 2, "A ball is projected so that its maximum height is equal to its horizontal range. What is the angle of projection above the horizontal?",
  [r"$\tan^{-1}4$", r"$\tan^{-1}2$", r"$45^\circ$", r"$\tan^{-1}\dfrac14$"], r"$H=\dfrac{u^2\sin^2\theta}{2g}$ and $R=\dfrac{2u^2\sin\theta\cos\theta}{g}$, so $\dfrac HR=\dfrac{\tan\theta}4$. For $H=R$, $\tan\theta=4$.",
  num(1, *(_ratio(k) for k in (4, 2, 1, .25)), tol=1e-4))
n("11-03.6", 1, r"A swimmer moves at $1.5\ \text{m s}^{-1}$ relative to the water. She wants to reach the point directly opposite on the far bank of a river $240\ \text{m}$ wide that flows at $0.9\ \text{m s}^{-1}$. How long does she take?", r"\text{s}",
  [200, 160, 400, 137], r"She must aim partly upstream so that her upstream component cancels the river's flow. Her speed straight across is $\sqrt{1.5^2-0.9^2}=1.2\ \text{m s}^{-1}$, so the time is $\dfrac{240}{1.2}=200\ \text{s}$.",
  240 / (1.5 * cos(root(lambda a: 1.5 * sin(a) - .9, 0, 1.5))))
n("11-03.9", 1, r"A stone is thrown horizontally at $40\ \text{m s}^{-1}$ from the top of a cliff $45\ \text{m}$ high. With what speed does it hit the ground below? (Take $g=10\ \text{m s}^{-2}$.)", MS,
  [50, 30, 70, 40], r"The horizontal velocity stays $40\ \text{m s}^{-1}$. The vertical velocity becomes $\sqrt{2\times10\times45}=30\ \text{m s}^{-1}$. They are at right angles, so the speed is $\sqrt{40^2+30^2}=50\ \text{m s}^{-1}$.",
  (lambda y: norm(y[2:]))(until(lambda t, y: [y[2], y[3], 0, -10], [0, 45, 40, 0], lambda t, y: y[1] < 0)[1]))
_avg = norm([integral(lambda t: -cos(t), 0, pi / 2) / (pi / 2), integral(lambda t: -sin(t), 0, pi / 2) / (pi / 2)])
q("11-03.10", 3, "A particle moves in a circle at constant speed. What is the ratio of the magnitude of its average acceleration over a quarter of a revolution to the magnitude of its instantaneous acceleration?",
  [r"$\dfrac{2\sqrt2}{\pi}$", "$1$", r"$\dfrac{\sqrt2}{\pi}$", r"$\dfrac{2}{\pi}$"], r"In a quarter turn the velocity turns through $90^\circ$, so $|\Delta\vec v|=\sqrt2v$. The time is $\dfrac{\pi r}{2v}$. The average acceleration is $\dfrac{2\sqrt2}{\pi}\cdot\dfrac{v^2}{r}$, and the instantaneous value is $\dfrac{v^2}r$.",
  num(_avg, 2 * sqrt(2) / pi, 1, sqrt(2) / pi, 2 / pi))
_sp = lambda t: norm((3, 4 * t))
n("11-03.7", 2, r"The position of a particle is $\vec r=3t\,\hat i+2t^2\,\hat j$ in SI units. At what rate is its speed increasing at $t=1\ \text{s}$?", MS2,
  [3.2, 4, 2.4, 0.8], r"$\vec v=3\hat i+4t\hat j$, so the speed is $\sqrt{9+16t^2}$. $\dfrac{d|\vec v|}{dt}=\dfrac{16t}{\sqrt{9+16t^2}}=\dfrac{16}5=3.2\ \text{m s}^{-2}$ at $t=1\ \text{s}$. This is smaller than $|\vec a|=4\ \text{m s}^{-2}$, because part of $\vec a$ only turns the velocity.",
  diff(_sp, 1))
q("11-03.6", 1, r"Two forces of $6\ \text{N}$ and $10\ \text{N}$ act at a point and their resultant is $14\ \text{N}$. What is the angle between the two forces?",
  [r"$60^\circ$", r"$120^\circ$", r"$30^\circ$", r"$90^\circ$"], r"$R^2=A^2+B^2+2AB\cos\theta$: $196=36+100+120\cos\theta$, so $\cos\theta=\dfrac12$ and $\theta=60^\circ$.",
  num(14, *(norm((6 + 10 * cos(radians(a)), 10 * sin(radians(a)))) for a in (60, 120, 30, 90))))
_u, _th = (lambda a, b: (norm((a, b)), atan2(b, a)))(5 * 4, 5 * 2)
n("11-03.9", 3, r"Two balls are thrown from the same point on level ground with the same speed but at different angles. They land at the same place after $2\ \text{s}$ and $4\ \text{s}$ of flight. How far from the starting point do they land? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{m}",
  [40, 20, 80, 30], r"Equal ranges at equal speeds mean the angles are $\theta$ and $90^\circ-\theta$. $T_1T_2=\dfrac{2u\sin\theta}g\cdot\dfrac{2u\cos\theta}g=\dfrac{2R}g$. So $R=\dfrac{gT_1T_2}2=\dfrac{10\times2\times4}2=40\ \text{m}$.",
  2 * _u * cos(_th) * _u * sin(_th) / 10)
# 4 Laws of Motion
_stays = lambda m: abs(m * 10 - 4 * 10 * .6) <= .25 * 4 * 10 * .8 + 1e-9
n("11-04.9", 2, r"A $4\ \text{kg}$ block lies on a fixed rough incline with $\sin\theta=0.6$ and $\cos\theta=0.8$. A light string from the block runs up the incline, over a frictionless pulley at the top, and holds a hanging mass $m$. The coefficient of static friction is $0.25$. What is the largest $m$ for which the system stays at rest?", r"\text{kg}",
  [3.2, 1.6, 2.4, 4.0], r"At the largest $m$ the block is about to slide up, so friction acts down the incline. $mg=Mg\sin\theta+\mu Mg\cos\theta$, so $m=4(0.6+0.25\times0.8)=3.2\ \text{kg}$. (Below $1.6\ \text{kg}$ the block would slide down.)",
  max(i / 1000 for i in range(9000) if _stays(i / 1000)), covers="2020-4")
_top = root(lambda v2: (v2 + 4 + 1) - 3 * (v2 - 1), 1, 50)
q("11-04.10", 2, r"A stone on a light string of length $R$ moves in a vertical circle. The largest tension in the string is 3 times the smallest tension. What is the speed of the stone at the highest point?",
  [r"$2\sqrt{gR}$", r"$\sqrt{gR}$", r"$\sqrt{3gR}$", r"$2\sqrt{2gR}$"], r"At the top, $T_1=\dfrac{mv^2}R-mg$. At the bottom the speed satisfies $V^2=v^2+4gR$, so $T_2=\dfrac{mV^2}R+mg=T_1+6mg$. With $T_2=3T_1$, $T_1=3mg$. Then $\dfrac{mv^2}R=4mg$ and $v=2\sqrt{gR}$.",
  num(sqrt(_top), 2, 1, sqrt(3), 2 * sqrt(2)), covers="2022-2")
n("11-04.5", 1, r"A person of mass $60\ \text{kg}$ stands on a weighing scale in a lift. The lift is moving up and is slowing down at $2\ \text{m s}^{-2}$. What force does the scale show? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{N}",
  [480, 720, 600, 120], r"Slowing down while moving up means the acceleration is $2\ \text{m s}^{-2}$ downwards. $mg-N=ma$ gives $N=60(10-2)=480\ \text{N}$.",
  60 * (10 + diff(lambda t: 8 - 2 * t, 1)))
n("11-04.7", 2, r"Sand falls vertically at $5\ \text{kg s}^{-1}$ onto a conveyor belt moving horizontally at a constant $2\ \text{m s}^{-1}$. What extra horizontal force is needed to keep the belt moving at this speed?", r"\text{N}",
  [10, 20, 2.5, 5], r"Each second, $5\ \text{kg}$ of sand gains a horizontal velocity of $2\ \text{m s}^{-1}$. The force equals the rate of change of momentum: $5\times2=10\ \text{N}$.",
  sum(.005 * 2 for _ in range(1000)) / 1)
_a, _N = linear([[3, 1], [2, -1]], [20 - .2 * 30, -.2 * 20])
n("11-04.11", 2, r"Blocks of $3\ \text{kg}$ and $2\ \text{kg}$ are side by side, touching, on a rough floor with coefficient of kinetic friction $0.2$ for both. A horizontal force of $20\ \text{N}$ pushes the $3\ \text{kg}$ block towards the other, and both slide. What force does the $3\ \text{kg}$ block exert on the $2\ \text{kg}$ block? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{N}",
  [8, 4, 12, 20], r"Together: $20-0.2\times50=5a$, so $a=2\ \text{m s}^{-2}$. For the $2\ \text{kg}$ block: $N-0.2\times20=2\times2$, so $N=8\ \text{N}$.", _N)
_slip = lambda r: root(lambda w: w * w * r - .5 * 10, 0, 100)
q("11-04.10", 2, r"A small coin lies $5\ \text{cm}$ from the centre of a horizontal turntable. The rotation is slowly made faster, and the coin starts to slip at angular speed $\omega$. If the coin is placed $20\ \text{cm}$ from the centre instead, at what angular speed does it start to slip?",
  [r"$\omega/2$", r"$\omega/4$", r"$2\omega$", r"$\omega$"], r"Static friction supplies the centripetal force. At the limit $\mu mg=m\omega^2r$, so $\omega\propto\dfrac1{\sqrt r}$. Four times the radius gives half the angular speed.",
  num(_slip(.2) / _slip(.05), 1 / 2, 1 / 4, 2, 1))
_vi, _vf = (12 * cos(pi / 3), 12 * sin(pi / 3)), (-12 * cos(pi / 3), 12 * sin(pi / 3))
n("11-04.5", 2, r"A ball of mass $0.2\ \text{kg}$ hits a wall at $12\ \text{m s}^{-1}$, moving at $60^\circ$ to the normal to the wall. It bounces off with the same speed at the same angle on the other side of the normal. What is the magnitude of the impulse on the ball?", r"\text{N s}",
  [2.4, 4.8, 1.2, 4.2], r"Only the component along the normal changes: from $12\cos60^\circ=6\ \text{m s}^{-1}$ towards the wall to $6\ \text{m s}^{-1}$ away from it. The impulse is $0.2\times12=2.4\ \text{N s}$.",
  .2 * norm([b - a for a, b in zip(_vi, _vf)]))
n("11-04.9", 1, r"A $5\ \text{kg}$ box is at rest on a floor. The coefficients of static and kinetic friction are $0.5$ and $0.4$. A horizontal push of $18\ \text{N}$ is applied. What is the friction force on the box? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{N}",
  [18, 25, 20, 0], r"The largest possible static friction is $0.5\times50=25\ \text{N}$, more than the push. The box does not move, so friction only balances the push: $18\ \text{N}$.",
  18 if 18 <= .5 * 5 * 10 else .4 * 5 * 10)
# 5 Work, Energy and Power
_U = lambda x: 3 * x * x - 12 * x
n("11-05.8", 2, r"A particle moves along the x-axis with potential energy $U(x)=3x^2-12x$, with $U$ in joules and $x$ in metres. No other force acts on it. It is released from rest at $x=5\ \text{m}$. At what position does it next come to rest?", r"\text{m}",
  [-1, 2, 0, -5], r"It is at rest where $U$ again equals the starting value $U(5)=75-60=15\ \text{J}$. $3x^2-12x=15$ gives $x^2-4x-5=0$, so $x=5$ or $x=-1$. At $x=2\ \text{m}$ the potential energy is least, so there the particle is fastest, not at rest.",
  until(lambda t, y: [y[1], 12 - 6 * y[0]], [5, 0], lambda t, y: t > .1 and y[1] > 0)[1][0], covers="2020-1")
def _patch(height, mu, length):
    left, place, way = height / mu, 0, 1
    while left > length:
        left, place, way = left - length, length - place, -way
    return place + way * left
n("11-05.8", 3, r"A track has two smooth curved ends joined by a rough horizontal floor $3\ \text{m}$ long, with coefficient of kinetic friction $0.2$. A small block is released from rest on the left curved end, $2\ \text{m}$ above the floor. How far from the left end of the floor does it finally stop?", r"\text{m}",
  [2, 1, 3, 0], r"Friction removes all the energy: $mgh=\mu mgs$, so the total distance on the rough floor is $s=\dfrac2{0.2}=10\ \text{m}$. Three crossings use $9\ \text{m}$ and leave the block at the right end. It comes back $1\ \text{m}$, so it stops $2\ \text{m}$ from the left end.",
  _patch(2, .2, 3), tol=1e-6, covers="2022-3")
_va, _vb = linear([[1, 1], [-1, 1]], [5 + 2, 5 - 2])
n("11-05.11", 2, r"Two identical small balls move in the same direction along a straight smooth track. Ball A, at $5\ \text{m s}^{-1}$, catches up with ball B, at $2\ \text{m s}^{-1}$, and they collide elastically. How far apart are the balls $3\ \text{s}$ after the collision?", r"\text{m}",
  [9, 0, 21, 6], r"In a head-on elastic collision, equal masses exchange velocities. A moves on at $2\ \text{m s}^{-1}$ and B at $5\ \text{m s}^{-1}$. The gap grows at $3\ \text{m s}^{-1}$, so it is $9\ \text{m}$ after $3\ \text{s}$.",
  3 * (_vb - _va), covers="2025-1")
_c = until(lambda t, y: [y[2], y[3], -600 * (y[0] - y[1]), 300 * (y[0] - y[1])], [0, 0, 3, 0], lambda t, y: y[2] < y[3], h=1e-4)[1]
n("11-05.9", 3, r"A $2\ \text{kg}$ block with a light spring of force constant $600\ \text{N m}^{-1}$ fixed to one side is at rest on a frictionless floor. A $1\ \text{kg}$ block moving at $3\ \text{m s}^{-1}$ runs into the free end of the spring. What is the greatest compression of the spring?", r"\text{m}",
  ["0.10", "0.12", "0.17", "0.07"], r"At greatest compression both blocks have the same velocity: $1\times3=(1+2)v$, so $v=1\ \text{m s}^{-1}$. The spring energy is $\dfrac12(1)(3)^2-\dfrac12(3)(1)^2=3\ \text{J}$. $\dfrac12(600)x^2=3$ gives $x=0.10\ \text{m}$. The first block does not stop, so not all its energy goes into the spring.",
  _c[0] - _c[1], tol=1e-4, covers="2025-2")
q("11-05.8", 2, r"A small cart of mass $m$ starts from rest on a frictionless track at height $3R$ above the lowest point of a vertical circular loop of radius $R$. What force does the track exert on the cart at the top of the loop?",
  ["$mg$", "$2mg$", "$0$", "$3mg$"], r"The top of the loop is at height $2R$, so the cart has fallen $R$ and $v^2=2gR$. At the top $N+mg=\dfrac{mv^2}R=2mg$, so $N=mg$.",
  num(2 * (3 - 2) / 1 - 1, 1, 2, 0, 3), covers="2025-3")
_need = root(lambda v2: v2 - 2 * 10 * sin(pi / 6) * 2 - 10 * sin(pi / 6), 0, 100)
q("11-05.8", 2, r"A small puck is tied by a light string of length $L$ to a nail on a smooth plane inclined at $30^\circ$ to the horizontal. The puck slides on the plane in a full circle around the nail. What is the least speed it needs at the lowest point of the circle?",
  [r"$\sqrt{\dfrac{5gL}{2}}$", r"$\sqrt{5gL}$", r"$\sqrt{2gL}$", r"$\sqrt{\dfrac{gL}{2}}$"],
  r"Along the plane, the effective acceleration due to gravity is $g\sin30^\circ=\dfrac g2$. A full vertical circle needs $\sqrt{5gL}$ at the bottom. Replacing $g$ by $\dfrac g2$ gives $\sqrt{\dfrac{5gL}2}$.",
  num(sqrt(_need), *(sqrt(10 * k) for k in (2.5, 5, 2, .5))), covers="2024-5")
_d = lambda t: solve(lambda s, y: [y[1], 1 / y[1]], [2 / 3 * sqrt(2) * .001 ** 1.5, sqrt(2 * .001)], t - .001, 20000)[0]
q("11-05.10", 2, r"A car of constant mass starts from rest and is driven by an engine that delivers constant power. Friction is negligible. How does the distance covered depend on time $t$?",
  [r"$\propto t^{3/2}$", r"$\propto t^{2}$", r"$\propto t$", r"$\propto t^{1/2}$"], r"$Pt=\dfrac12mv^2$, so $v\propto t^{1/2}$. Integrating the speed gives a distance $\propto t^{3/2}$.",
  num(log(_d(4) / _d(1), 4), 1.5, 2, 1, .5, tol=1e-3))
n("11-05.5", 1, r"A force $F=3x^2+2x$ (in newtons, with $x$ in metres) acts along the x-axis on a body. How much work does it do as the body moves from $x=1\ \text{m}$ to $x=3\ \text{m}$?", r"\text{J}",
  [34, 36, 56, 28], r"$W=\displaystyle\int_1^3(3x^2+2x)\,dx=\left[x^3+x^2\right]_1^3=36-2=34\ \text{J}$.", integral(lambda x: 3 * x * x + 2 * x, 1, 3))
q("11-05.9", 1, r"Stretching a spring from its natural length by $5\ \text{cm}$ needs work $W$. How much more work is needed to stretch it by a further $5\ \text{cm}$?",
  ["$3W$", "$W$", "$2W$", "$4W$"], r"The energy stored is $\dfrac12kx^2$. At $10\ \text{cm}$ it is $4W$, so the extra work is $4W-W=3W$.",
  num(integral(lambda x: x, 5, 10) / integral(lambda x: x, 0, 5), 3, 1, 2, 4))
# 6 System of Particles and Rotational Motion
_f = root(lambda f: linear([[4]], [100 * 1.5 + 500 * 3 * f])[0] - .5 * 600, 0, 1)
n("11-06.8", 3, r"A uniform ladder of length $5\ \text{m}$ and mass $10\ \text{kg}$ leans against a smooth vertical wall. Its foot is on a rough floor, $3\ \text{m}$ from the wall. The coefficient of static friction at the floor is $0.5$. How far along the ladder can a $50\ \text{kg}$ person climb before it slips? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{m}",
  [3.5, 2.5, 4.2, 5.0], r"The floor's normal force is $600\ \text{N}$, so friction is at most $300\ \text{N}$, and this equals the wall's push. The wall's push acts $4\ \text{m}$ above the floor. Torques about the foot, with the person at a distance $s$ along the ladder: $300\times4=100\times1.5+500\times\dfrac{3s}{5}$. This gives $s=3.5\ \text{m}$.",
  5 * _f, covers="2020-7")
_w = lambda x: 4 / 3 * x / (1 / 3 + 4 / 3 * x * x)
q("11-06.12", 3, r"A uniform rod of mass $M$ and length $L$ lies on a smooth horizontal table and can turn freely about a fixed pin at one end. A lump of clay of mass $\dfrac43M$, sliding at speed $v$ at right angles to the rod, hits it at distance $x$ from the pin and sticks. For which $x$ is the angular speed just after the impact greatest?",
  [r"$\dfrac L2$", r"$L$", r"$\dfrac{2L}3$", r"$\dfrac L4$"], r"Angular momentum about the pin is conserved: $mvx=\left(\dfrac{ML^2}3+mx^2\right)\omega$. So $\omega=\dfrac{mv}{\dfrac{ML^2}{3x}+mx}$. The denominator is least when its two terms are equal: $x^2=\dfrac{ML^2}{3m}=\dfrac{L^2}4$. The clay is not light, so hitting the far end is not the best choice.",
  num(max(range(1, 1001), key=lambda i: _w(i / 1000)) / 1000, .5, 1, 2 / 3, .25), covers="2021-1")
_a, _T = linear([[2, 1], [4 / 2, -1]], [20, 0])
n("11-06.11", 2, r"A light cord is wound round the rim of a uniform solid disc of mass $4\ \text{kg}$ that turns freely about a fixed horizontal axle through its centre. A $2\ \text{kg}$ block hangs from the cord and is released. What is the tension in the cord while the block falls? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{N}",
  [10, 20, 13.3, 5], r"Block: $20-T=2a$. Disc: $TR=\dfrac12MR^2\cdot\dfrac aR$, so $T=\dfrac12(4)a=2a$. Then $20=4a$, $a=5\ \text{m s}^{-2}$ and $T=10\ \text{N}$.", _T, covers="2024-3")
_I = integral(lambda r: 4 / (pi * .25) * 2 * pi * r * r * r, 0, .5)
n("11-06.11", 2, r"A uniform disc of mass $4\ \text{kg}$ and radius $0.5\ \text{m}$ spins about its central axis at $20\ \text{rad s}^{-1}$. A constant braking torque brings it to rest after it has turned through $50\ \text{rad}$. What is the torque?", r"\text{N m}",
  [2, 4, 1, 8], r"$\omega^2=2\alpha\theta$ gives $\alpha=\dfrac{400}{100}=4\ \text{rad s}^{-2}$. $I=\dfrac12(4)(0.5)^2=0.5\ \text{kg m}^2$, so $\tau=I\alpha=2\ \text{N m}$.",
  _I * 20 ** 2 / 2 / 50, covers="2025-4")
_r = lambda t: (t, t * t, 1)
_L = cross(_r(2), [2 * diff(lambda t: _r(t)[i], 2) for i in range(3)])
n("11-06.7", 2, r"The position of a $2\ \text{kg}$ particle is $\vec r=t\,\hat i+t^2\,\hat j+\hat k$ in SI units. At $t=2\ \text{s}$, what is the component of its angular momentum about the origin along the direction of $3\hat i+4\hat k$?", r"\text{kg m}^2\,\text{s}^{-1}",
  [1.6, 8, 11.2, 0.8], r"At $t=2$, $\vec r=(2,4,1)$ and $\vec p=2(1,2t,0)=(2,8,0)$. $\vec L=\vec r\times\vec p=(-8,\,2,\,8)$. The unit vector is $\dfrac{(3,0,4)}5$, so the component is $\dfrac{-24+32}5=1.6$.",
  dot(_L, (.6, 0, .8)), covers="2026-2")
n("11-06.2", 2, r"A uniform thin disc has radius $6\ \text{cm}$. A circular hole of radius $2\ \text{cm}$ is cut in it, with the centre of the hole $3\ \text{cm}$ from the centre of the disc. How far is the centre of mass of the remaining piece from the centre of the original disc?", r"\text{cm}",
  [0.375, 0.333, 1.5, 0.75], r"Mass is proportional to area: the whole disc is 36 units and the hole removes 4, leaving 32. The remaining piece and the cut piece balance about the original centre: $32x=4\times3$, so $x=0.375\ \text{cm}$, on the side away from the hole.",
  abs(sum(x / 10 for x in range(-60, 61) for y in range(-60, 61) if x * x + y * y <= 3600 and (x - 30) ** 2 + y * y > 400) /
      sum(1 for x in range(-60, 61) for y in range(-60, 61) if x * x + y * y <= 3600 and (x - 30) ** 2 + y * y > 400)), tol=.02)
n("11-06.3", 2, r"A $40\ \text{kg}$ child stands at one end of a $160\ \text{kg}$ boat that is at rest in still water. The child walks $3\ \text{m}$ along the boat towards the other end. If the water offers no resistance, how far does the boat move?", r"\text{m}",
  [0.6, 0.75, 2.4, 3], r"No outside horizontal force acts, so the centre of mass stays fixed. If the boat moves back $x$, the child moves forward $3-x$ relative to the water. $40(3-x)=160x$, so $x=0.6\ \text{m}$.",
  linear([[1, 1], [40, -160]], [3, 0])[1])
q("11-06.12", 2, "A dancer spinning freely on ice pulls in her arms and reduces her moment of inertia to one third of its earlier value. What happens to her rotational kinetic energy?",
  ["It becomes 3 times as large", "It stays the same", "It becomes 9 times as large", "It becomes one third as large"],
  r"There is no external torque, so $L=I\omega$ is conserved. The kinetic energy is $\dfrac{L^2}{2I}$, so it becomes 3 times as large. The extra energy comes from the work she does pulling her arms in.",
  num(1 / 3 * (1 / (1 / 3)) ** 2, 3, 1, 9, 1 / 3))
# 7 Gravitation
q("11-07.8", 2, r"A planet has the same mean density as Earth but twice its radius. The escape speed from Earth is $11.2\ \text{km s}^{-1}$. What is the escape speed from the planet?",
  [r"$22.4\ \text{km s}^{-1}$", r"$11.2\ \text{km s}^{-1}$", r"$15.8\ \text{km s}^{-1}$", r"$44.8\ \text{km s}^{-1}$"],
  r"$v_e=\sqrt{2GM/R}$ and $M=\tfrac43\pi R^3\rho$, so $v_e=R\sqrt{8\pi G\rho/3}$. At equal density $v_e\propto R$, so doubling the radius doubles the escape speed to $22.4\ \text{km s}^{-1}$.",
  num(11.2 * sqrt(2 ** 3 / 2), 22.4, 11.2, 15.8, 44.8))
q("11-07.6", 2, r"Treat Earth as a uniform sphere of radius $R$. At what depth below the surface is the acceleration due to gravity equal to its value at a height $\dfrac R2$ above the surface?",
  [r"$\dfrac{5R}9$", r"$\dfrac R2$", r"$\dfrac{4R}9$", r"$\dfrac{R}{3}$"], r"At height $\dfrac R2$: $g'=\dfrac g{(3/2)^2}=\dfrac49g$. At depth $d$: $g'=g\left(1-\dfrac dR\right)$. So $1-\dfrac dR=\dfrac49$ and $d=\dfrac{5R}9$.",
  num(root(lambda d: (1 - d) ** 3 / (1 - d) ** 2 - 1 / 1.5 ** 2, 0, .99), 5 / 9, 1 / 2, 4 / 9, 1 / 3), covers="2020-9")
_pot = lambda x: -1 / x - 9 / (8 - x)
q("11-07.7", 3, r"Two solid spheres of masses $M$ and $9M$, each of radius $R$, are fixed with their centres $8R$ apart. A small body is fired from the surface of the lighter sphere straight towards the other sphere. What is the least speed with which it can reach the heavier sphere?",
  [r"$\sqrt{\dfrac{4GM}{7R}}$", r"$\sqrt{\dfrac{2GM}{R}}$", r"$\sqrt{\dfrac{GM}{R}}$", r"$\sqrt{\dfrac{2GM}{7R}}$"],
  r"It only has to reach the point where the two pulls balance: $\dfrac{M}{x^2}=\dfrac{9M}{(8R-x)^2}$ gives $x=2R$. By energy conservation $\dfrac{v^2}2=GM\left(\dfrac1R+\dfrac9{7R}\right)-GM\left(\dfrac1{2R}+\dfrac9{6R}\right)=\dfrac{2GM}{7R}$. So $v=\sqrt{\dfrac{4GM}{7R}}$.",
  num(sqrt(2 * (max(_pot(1 + i / 1000) for i in range(6001)) - _pot(1))), sqrt(4 / 7), sqrt(2), 1, sqrt(2 / 7)), covers="2023-13")
_per = lambda rho, r: 2 * pi * r / sqrt(4 / 3 * pi * r ** 3 * rho / r)
q("11-07.9", 2, r"A satellite moves in a circular orbit just above the surface of a uniform planet with period $T$. A second uniform planet has 3 times the radius and 4 times the density of the first. What is the period of a satellite orbiting just above its surface?",
  [r"$\dfrac T2$", r"$\dfrac{3T}2$", "$T$", r"$\dfrac T4$"], r"$T=2\pi\sqrt{\dfrac{R^3}{GM}}$ with $M=\dfrac43\pi R^3\rho$ gives $T=\sqrt{\dfrac{3\pi}{G\rho}}$. The radius cancels. With 4 times the density, the period is halved.",
  num(_per(4, 3) / _per(1, 1), 1 / 2, 3 / 2, 1, 1 / 4), covers="2026-3")
q("11-07.10", 2, r"A satellite of mass $m$ moves in a circular orbit of radius $r$ round Earth, of mass $M$. What is the least energy that must be supplied to move it to a circular orbit of radius $2r$?",
  [r"$\dfrac{GMm}{4r}$", r"$\dfrac{GMm}{2r}$", r"$\dfrac{GMm}{r}$", r"$\dfrac{3GMm}{4r}$"], r"The total energy in a circular orbit is $-\dfrac{GMm}{2r}$. The change is $-\dfrac{GMm}{4r}+\dfrac{GMm}{2r}=\dfrac{GMm}{4r}$. The potential energy rises by $\dfrac{GMm}{2r}$, but the kinetic energy falls by $\dfrac{GMm}{4r}$.",
  num((.5 * .5 - 1 / 2) - (.5 * 1 - 1), 1 / 4, 1 / 2, 1, 3 / 4))
def _orbit(near, far):
    speed = sqrt(2 * (1 / near - 1 / far) / (1 - (near / far) ** 2))
    pull = lambda t, y: [y[2], y[3]] + [-c / norm(y[:2]) ** 3 for c in y[:2]]
    return 2 * until(pull, [near, 0, 0, speed], lambda t, y: y[1] < 0, h=2e-2)[0]
q("11-07.2", 2, r"A planet moves round a star in a circle of radius $r$ with period $T$. A comet moves round the same star so that its nearest distance from the star is $r$ and its farthest distance is $7r$. What is the period of the comet?",
  ["$8T$", "$7T$", "$4T$", r"$7\sqrt7\,T$"], r"The semi-major axis of the comet's ellipse is $\dfrac{r+7r}2=4r$. By Kepler's third law, $T^2\propto a^3$, so its period is $4^{3/2}T=8T$.",
  num(_orbit(1, 7) / (2 * pi), 8, 7, 4, 7 * sqrt(7), tol=1e-3))
q("11-07.8", 2, r"A body is thrown straight up from the surface of a planet of radius $R$ with half the escape speed. To what greatest height above the surface does it rise? (There is no atmosphere.)",
  [r"$\dfrac R3$", r"$\dfrac R4$", r"$\dfrac R2$", "$R$"], r"The starting kinetic energy is $\dfrac14$ of the escape energy: $\dfrac{GMm}{4R}$. At the top, $-\dfrac{GMm}{R+h}=-\dfrac{GMm}R+\dfrac{GMm}{4R}=-\dfrac{3GMm}{4R}$. So $R+h=\dfrac{4R}3$ and $h=\dfrac R3$.",
  num(until(lambda t, y: [y[1], -1 / y[0] ** 2], [1, sqrt(2) / 2], lambda t, y: y[1] < 0)[1][0] - 1, 1 / 3, 1 / 4, 1 / 2, 1))
# 8 Mechanical Properties of Solids
q("11-08.5", 2, r"A solid glass sphere of bulk modulus $4\times10^{10}\ \text{Pa}$ is lowered $4\ \text{km}$ into the sea. Take the density of sea water as $1000\ \text{kg m}^{-3}$ and $g=10\ \text{m s}^{-2}$. By what fraction does its radius decrease?",
  [r"$3.3\times10^{-4}$", r"$1.0\times10^{-3}$", r"$3.0\times10^{-3}$", r"$5.0\times10^{-4}$"],
  r"The extra pressure is $\rho gh=4\times10^7\ \text{Pa}$, so $\dfrac{\Delta V}V=\dfrac{4\times10^7}{4\times10^{10}}=10^{-3}$. As $V\propto R^3$, a small change in radius is one third of this: $\dfrac{\Delta R}R=3.3\times10^{-4}$.",
  num(1 - (1 - 1000 * 10 * 4000 / 4e10) ** (1 / 3), 3.3e-4, 1e-3, 3e-3, 5e-4, tol=.02), covers="2026-4")
_ext = lambda length, radius: sum(length / 1000 / (pi * radius ** 2) for _ in range(1000))
q("11-08.5", 1, r"Two wires of the same material carry the same load. Wire P has length $L$ and radius $r$. Wire Q has length $2L$ and radius $2r$. What is the ratio of the extension of P to the extension of Q?",
  ["$2:1$", "$1:2$", "$1:1$", "$4:1$"], r"$\Delta L=\dfrac{FL}{\pi r^2Y}\propto\dfrac L{r^2}$. For P this is $\dfrac L{r^2}$ and for Q it is $\dfrac{2L}{4r^2}$, so the ratio is $2:1$.",
  num(_ext(1, 1) / _ext(2, 2), 2, 1 / 2, 1, 4))
n("11-08.2", 2, r"A metal has density $7800\ \text{kg m}^{-3}$ and breaks at a stress of $3.9\times10^8\ \text{Pa}$. What is the greatest length of a uniform wire of this metal that can hang from one end without breaking under its own weight? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{m}",
  [r"5.0\times10^{3}", r"2.5\times10^{3}", r"1.0\times10^{4}", r"5.0\times10^{4}"], r"The stress is greatest at the top, where the wire holds its whole weight: $\dfrac{AL\rho g}A=L\rho g$. The area cancels. $L=\dfrac{3.9\times10^8}{7800\times10}=5.0\times10^3\ \text{m}$.",
  root(lambda L: integral(lambda x: 7800 * 10, 0, L, 10) - 3.9e8, 1, 1e5))
n("11-08.5", 2, r"A steel wire and a copper wire of equal cross-section are joined end to end and a weight is hung from them. Young's modulus is $2.0\times10^{11}\ \text{Pa}$ for steel and $1.2\times10^{11}\ \text{Pa}$ for copper. The steel wire is $2.5\ \text{m}$ long. What is the length of the copper wire if both wires stretch by the same amount?", r"\text{m}",
  [1.5, 4.2, 2.5, 0.9], r"Both wires carry the same tension and have the same area, so $\Delta L\propto\dfrac LY$. $\dfrac{L_c}{1.2}=\dfrac{2.5}{2.0}$ gives $L_c=1.5\ \text{m}$. The metal that stretches more easily must be shorter.",
  root(lambda L: L / 1.2e11 - 2.5 / 2e11, 0, 10))
n("11-08.5", 2, r"The lower face of a metal cube of side $10\ \text{cm}$ is fixed. A force of $5\times10^4\ \text{N}$ acts along its upper face. The shear modulus is $2.5\times10^{10}\ \text{Pa}$. How far does the upper face move relative to the lower face?", r"\text{m}",
  [r"2\times10^{-5}", r"2\times10^{-4}", r"2\times10^{-6}", r"5\times10^{-5}"], r"The shearing stress is $\dfrac{5\times10^4}{(0.1)^2}=5\times10^6\ \text{Pa}$. The strain is $\dfrac{\Delta x}L=\dfrac{5\times10^6}{2.5\times10^{10}}=2\times10^{-4}$. So $\Delta x=2\times10^{-4}\times0.1=2\times10^{-5}\ \text{m}$.",
  5e4 / (2.5e10 * .1 ** 2 / .1))
_sag = lambda b, d: 1 / integral(lambda y: b * y * y, -d / 2, d / 2)
q("11-08.6", 2, "A beam of rectangular cross-section rests on supports at its two ends and carries a load at its centre. How does the sag at the centre change if the depth (vertical thickness) of the beam is doubled and nothing else is changed?",
  [r"It becomes $\dfrac18$ of its old value", r"It becomes $\dfrac14$ of its old value", r"It becomes $\dfrac12$ of its old value", r"It becomes $\dfrac1{16}$ of its old value"],
  r"The sag is $\delta=\dfrac{Wl^3}{4bd^3Y}$, so $\delta\propto\dfrac1{d^3}$. Doubling $d$ divides the sag by 8. Doubling the breadth $b$ would only halve it, which is why beams are made deep.",
  num(_sag(1, 2) / _sag(1, 1), 1 / 8, 1 / 4, 1 / 2, 1 / 16))
# 9 Mechanical Properties of Fluids
n("11-09.2", 2, r"A beaker of water on a kitchen scale reads $800\ \text{g}$. A metal ball of volume $100\ \text{cm}^3$ and mass $780\ \text{g}$ hangs from a thread held by hand. It is lowered until it is completely under water, without touching the beaker, and no water spills. What does the scale read now?", r"\text{g}",
  [900, 800, 1580, 1480], r"Water pushes the ball up with a force equal to the weight of $100\ \text{cm}^3$ of water. By Newton's third law the ball pushes the water down with the same force, so the reading rises by $100\ \text{g}$ to $900\ \text{g}$. The thread carries the rest of the ball's weight.",
  800 + 780 - (780 - 100 * 1), covers="2022-5")
n("11-09.2", 1, r"A raft has volume $0.5\ \text{m}^3$ and is made of wood of density $600\ \text{kg m}^{-3}$. How many people, each of mass $50\ \text{kg}$, can stand on it in fresh water before its top surface goes under water?", "",
  [4, 6, 10, 5], r"When the raft is just covered it displaces $500\ \text{kg}$ of water. Its own mass is $0.5\times600=300\ \text{kg}$, so it can carry $200\ \text{kg}$, which is 4 people.",
  max(k for k in range(20) if (300 + 50 * k) / 1000 <= .5), covers="2023-2")
n("11-09.2", 1, r"A U-tube open at both ends contains water. Oil of density $800\ \text{kg m}^{-3}$ is poured into one arm until the oil column is $12\ \text{cm}$ long. How much higher is the top of the oil than the water surface in the other arm?", r"\text{cm}",
  [2.4, 9.6, 3.0, 12], r"At the level of the oil-water boundary the pressures in both arms are equal: $800\times12=1000\times h$, so the water stands $9.6\ \text{cm}$ above this level. The difference is $12-9.6=2.4\ \text{cm}$.",
  12 - root(lambda h: 1000 * h - 800 * 12, 0, 50))
_jet = until(lambda t, y: [y[1], 0, y[3], -10], [0, sqrt(2 * 10 * .2), .8, 0], lambda t, y: y[2] < 0)[1][0]
n("11-09.4", 2, r"An open tank standing on the ground is filled with water to a height of $1.0\ \text{m}$. A small hole is made in its side $0.2\ \text{m}$ below the water surface. How far from the tank does the jet hit the ground?", r"\text{m}",
  [0.8, 0.4, 1.0, 1.6], r"The water leaves at $v=\sqrt{2gh}$ with $h=0.2\ \text{m}$. It falls $0.8\ \text{m}$ in time $t=\sqrt{\dfrac{2\times0.8}g}$. The distance is $vt=2\sqrt{0.2\times0.8}=0.8\ \text{m}$.", _jet)
_vt = lambda r: root(lambda v: r ** 3 - r * v, 0, 100)
q("11-09.5", 2, r"Eight identical small raindrops, each falling through air at terminal speed $v$, join to form one drop. If viscous drag follows Stokes' law, what is the terminal speed of the large drop?",
  ["$4v$", "$8v$", "$2v$", "$v$"], r"The volume is 8 times as large, so the radius is 2 times as large. Weight $\propto r^3$ and drag $\propto rv$, so the terminal speed $\propto r^2$. It becomes $4v$.",
  num(_vt(8 ** (1 / 3)) / _vt(1), 4, 8, 2, 1))
q("11-09.6", 2, r"A soap bubble is blown slowly from radius $R$ to radius $2R$. The surface tension of the soap solution is $S$. How much work is done against surface tension?",
  [r"$24\pi SR^2$", r"$12\pi SR^2$", r"$8\pi SR^2$", r"$32\pi SR^2$"], r"A bubble has two surfaces, inner and outer. The increase in area is $2\times4\pi(4R^2-R^2)=24\pi R^2$, so the work is $24\pi SR^2$.",
  num(integral(lambda r: 4 / r * 4 * pi * r * r, 1, 2), 24 * pi, 12 * pi, 8 * pi, 32 * pi))
_rise = lambda area: root(lambda h: 2 * sqrt(pi * area) - area * h, 1e-9, 1e3)
n("11-09.6", 2, r"Water rises $4\ \text{cm}$ in a narrow glass tube. How high does it rise in a tube of the same glass whose cross-sectional area is one quarter as large?", r"\text{cm}",
  [8, 16, 2, 4], r"The rise is $h=\dfrac{2S\cos\theta}{r\rho g}\propto\dfrac1r$. One quarter of the area means half the radius, so the rise doubles to $8\ \text{cm}$.",
  4 * _rise(.25) / _rise(1))
# 10 Thermal Properties of Matter
n("11-10.7", 3, r"The specific heat capacity of a material is proportional to its absolute temperature. Two blocks of this material with equal masses, at $300\ \text{K}$ and $400\ \text{K}$, are placed in contact and lose no heat to the surroundings. What is their final temperature, to the nearest kelvin?", r"\text{K}",
  [354, 350, 346, 357], r"With $c=aT$, the heat to go from $T_1$ to $T_2$ is $\dfrac{ma}2(T_2^2-T_1^2)$. Heat gained = heat lost: $T^2-300^2=400^2-T^2$, so $T=\sqrt{\dfrac{300^2+400^2}2}\approx354\ \text{K}$. It is above $350\ \text{K}$ because the hotter block has the larger heat capacity.",
  root(lambda T: integral(lambda x: x, 300, T, 50) - integral(lambda x: x, T, 400, 50), 300, 400), tol=2e-3, covers="2021-14")
_R = root(lambda R: R ** 2 * 2 ** 4 - 64, 0, 50)
n("11-10.9", 2, "As a star grows old, the wavelength at which it radiates most strongly falls to half its earlier value, and the total power it radiates becomes 64 times as large. Treat the star as a black-body sphere. By what factor does its volume change?", "",
  [8, 4, 2, 64], r"By Wien's law, $\lambda_mT$ is constant, so $T$ doubles. The power is $\sigma AT^4$, and $T^4$ alone gives a factor of 16. The area must therefore grow by $\dfrac{64}{16}=4$, the radius by 2 and the volume by 8.",
  _R ** 3, covers="2025-5")
n("11-10.5", 2, r"A glass vessel of capacity $1000\ \text{cm}^3$ is completely filled with a liquid. The coefficient of volume expansion of the liquid is $1.8\times10^{-4}\ \text{K}^{-1}$ and the coefficient of linear expansion of glass is $1.0\times10^{-5}\ \text{K}^{-1}$. How much liquid overflows when both are heated by $50\ \text{K}$?", r"\text{cm}^3",
  [7.5, 9.0, 8.5, 10.5], r"The liquid expands by $1000\times1.8\times10^{-4}\times50=9.0\ \text{cm}^3$. The vessel's volume coefficient is $3\times10^{-5}\ \text{K}^{-1}$, so its capacity grows by $1.5\ \text{cm}^3$. The overflow is $7.5\ \text{cm}^3$.",
  1000 * (1 + 1.8e-4 * 50) - (10 * (1 + 1e-5 * 50)) ** 3, tol=1e-3)
n("11-10.8", 2, r"$100\ \text{g}$ of ice at $0^\circ\text{C}$ is put into $200\ \text{g}$ of water at $55^\circ\text{C}$. No heat is lost to the surroundings. What is the final temperature? (Latent heat of fusion $=80\ \text{cal g}^{-1}$, specific heat capacity of water $=1\ \text{cal g}^{-1}\,^\circ\text{C}^{-1}$.)", r"^\circ\text{C}",
  [10, 0, 36.7, 15], r"Cooling the water to $0^\circ\text{C}$ would release $200\times55=11000\ \text{cal}$. Melting all the ice takes $8000\ \text{cal}$, so all of it melts. The remaining $3000\ \text{cal}$ warms $300\ \text{g}$ of water by $10^\circ\text{C}$.",
  root(lambda T: 200 * (55 - T) - 8000 - 100 * T, 0, 55))
n("11-10.9", 2, r"Two rods of equal length and equal cross-section are joined end to end. The first rod has 3 times the thermal conductivity of the second. The free end of the first is kept at $100^\circ\text{C}$ and the free end of the second at $0^\circ\text{C}$. The sides are insulated. What is the steady temperature of the junction?", r"^\circ\text{C}",
  [75, 25, 50, 67], r"In the steady state the same heat current flows in both rods: $3K(100-T)=K(T-0)$, so $T=75^\circ\text{C}$. The better conductor has the smaller temperature drop.",
  nodes([("a", "j", 3), ("j", "b", 1)], {"a": 100, "b": 0})["j"])
_kc = log(2) / 10
n("11-10.10", 2, r"A cup of tea in a room at $20^\circ\text{C}$ cools from $80^\circ\text{C}$ to $50^\circ\text{C}$ in $10$ minutes. It follows Newton's law of cooling. What is its temperature after another $10$ minutes?", r"^\circ\text{C}",
  [35, 20, 31, 40], r"The excess over room temperature falls from $60$ to $30$, that is by half, in 10 minutes. In the next 10 minutes it halves again to $15$. The temperature is $20+15=35^\circ\text{C}$.",
  solve(lambda t, y: [-_kc * (y[0] - 20)], [80], 20)[0])
n("11-10.3", 1, r"A faulty thermometer reads $5^\circ$ in melting ice and $95^\circ$ in steam at normal pressure. Its scale is evenly spaced. What is the true temperature when it reads $59^\circ$?", r"^\circ\text{C}",
  [60, 59, 54, 64], r"Its 90 divisions cover $100^\circ\text{C}$. The reading is $59-5=54$ divisions above the ice point, so the true temperature is $\dfrac{54}{90}\times100=60^\circ\text{C}$.",
  root(lambda T: 5 + (95 - 5) * T / 100 - 59, 0, 100))
# 11 Thermodynamics
def _adiabat(v2, cv, steps=20000):
    """Temperature after a slow adiabatic change of one mole from V=1, T=1 to V=v2 (R=1), in small first-law steps."""
    T, h = 1.0, log(v2) / steps
    for _ in range(steps):
        T -= (T - T * h / cv / 2) * h / cv
    return T
q("11-11.8", 3, r"One mole of a monatomic ideal gas at temperature $T$ expands slowly and adiabatically until its volume is 8 times as large. It is then heated at constant volume back to temperature $T$. How much heat does it absorb? ($R$ is the gas constant.)",
  [r"$\dfrac98RT$", r"$\dfrac38RT$", r"$\dfrac32RT$", r"$\dfrac{15}8RT$"], r"$TV^{\gamma-1}$ is constant with $\gamma-1=\dfrac23$, so the temperature falls to $\dfrac T{8^{2/3}}=\dfrac T4$. At constant volume no work is done, so $Q=C_V\Delta T=\dfrac32R\cdot\dfrac{3T}4=\dfrac98RT$. The adiabatic step absorbs no heat.",
  num(1.5 * (1 - _adiabat(8, 1.5)), 9 / 8, 3 / 8, 3 / 2, 15 / 8), covers="2022-6")
_W, _Qc, _Qh = linear([[1, 0, 0], [1, 1, -1], [0, 300, -270]], [500 - 500 * 300 / 500, 0, 0])
n("11-11.11", 3, r"A Carnot engine takes $500\ \text{kJ}$ of heat from a furnace at $500\ \text{K}$ and rejects heat at $300\ \text{K}$. All its work drives a second Carnot engine backwards. The second engine takes heat from cold outside air at $270\ \text{K}$ and delivers heat to a house at $300\ \text{K}$. How much heat does it take from the outside air?", r"\text{kJ}",
  [1800, 2000, 200, 1500], r"The first engine does work $500\left(1-\dfrac{300}{500}\right)=200\ \text{kJ}$. For the reversed engine $\dfrac{Q_c}{Q_h}=\dfrac{270}{300}=0.9$, and $W=Q_h-Q_c=0.1Q_h=200\ \text{kJ}$. So $Q_h=2000\ \text{kJ}$ and $Q_c=1800\ \text{kJ}$.",
  _Qc, covers="2023-12")
q("11-11.8", 2, r"An insulated box is divided by a thin partition. One part, of volume $V$, holds a monatomic ideal gas at temperature $T$. The other part, of volume $7V$, is empty. The partition breaks and the gas fills the box. A piston then slowly compresses the gas back to volume $V$, with no exchange of heat. What is the final temperature?",
  ["$4T$", "$T$", "$2T$", "$8T$"], r"In the free expansion $Q=0$ and $W=0$, so the temperature of the ideal gas stays $T$. In the slow adiabatic compression from $8V$ to $V$, $T'=T\cdot8^{\gamma-1}=T\cdot8^{2/3}=4T$. The free expansion is irreversible, so the gas does not come back to its first state.",
  num(_adiabat(1 / 8, 1.5), 4, 1, 2, 8), covers="2024-7")
n("11-11.11", 2, r"Two Carnot engines work in series. The first takes heat from a source at $900\ \text{K}$ and gives heat to a body at temperature $T$. The second takes this heat from the body and gives heat to a sink at $400\ \text{K}$. For what value of $T$ do the two engines have the same efficiency?", r"\text{K}",
  [600, 650, 500, 450], r"$1-\dfrac T{900}=1-\dfrac{400}T$ gives $T^2=900\times400$, so $T=600\ \text{K}$. Each efficiency is $\dfrac13$. Together they give $\dfrac13+\dfrac13-\dfrac13\cdot\dfrac13=\dfrac59$, the same as one Carnot engine between $900\ \text{K}$ and $400\ \text{K}$.",
  root(lambda T: T / 900 - 400 / T, 401, 899), covers="2026-5")
q("11-11.6", 1, "A monatomic ideal gas is heated at constant pressure. What fraction of the heat supplied is used by the gas to do work?",
  [r"$\dfrac25$", r"$\dfrac35$", r"$\dfrac27$", r"$\dfrac13$"], r"$Q=nC_P\Delta T=\dfrac52nR\Delta T$ and $W=P\Delta V=nR\Delta T$. So $\dfrac WQ=\dfrac25$. The other $\dfrac35$ raises the internal energy.",
  num(integral(lambda v: 1, 1, 2, 10) / (integral(lambda v: 1, 1, 2, 10) + 3 / 2 * (2 - 1)), 2 / 5, 3 / 5, 2 / 7, 1 / 3), covers="2020-14")
_pts = [(1, 1), (3, 3), (3, 1), (1, 1)]
q("11-11.8", 2, r"An ideal gas is taken round a cycle made of three straight lines on a P-V diagram: from $(V_0,P_0)$ to $(3V_0,3P_0)$, then to $(3V_0,P_0)$, and then back to $(V_0,P_0)$. What is the net work done by the gas in one cycle?",
  [r"$2P_0V_0$", r"$-2P_0V_0$", r"$4P_0V_0$", r"$6P_0V_0$"], r"The net work is the area enclosed: $\dfrac12\times2V_0\times2P_0=2P_0V_0$. It is positive because the gas expands along the upper line and is compressed along the lower line (a clockwise cycle).",
  num(sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(_pts, _pts[1:])), 2, -2, 4, 6))
_wk = {"adiabatic": 1.5 * (_adiabat(.5, 1.5) - 1), "isothermal": integral(lambda v: 1 / v, .5, 1), "isobaric": .5}
_best = max(_wk, key=_wk.get)
q("11-11.8", 2, "The same ideal gas, starting from the same state, is slowly compressed to half its volume in three separate ways: isothermally, adiabatically and at constant pressure. In which way is the most work done on the gas?",
  ["Adiabatically", "Isothermally", "At constant pressure", "The work is the same in all three"], "The work done on the gas is the area under its curve on a P-V diagram. In adiabatic compression the gas also gets hotter, so its pressure rises most steeply and the area is greatest. At constant pressure the area is least.",
  only(_best == "adiabatic", _best == "isothermal", _best == "isobaric", len(set(_wk.values())) == 1))
# 12 Kinetic Theory
_mfp = lambda dens: 1 / dens
q("11-12.7", 2, r"Two identical vessels hold the same gas at the same temperature. The mean free paths of the molecules in them are $l$ and $2l$. A valve between the vessels is opened and the gases mix fully. What is the new mean free path?",
  [r"$\dfrac{4l}3$", r"$\dfrac{3l}2$", r"$\sqrt2\,l$", r"$\dfrac{2l}3$"], r"The mean free path is inversely proportional to the number density $n$. In units of $\dfrac1l$, the densities are $1$ and $\dfrac12$. After mixing, the density is their average, $\dfrac34$, so the mean free path is $\dfrac{4l}3$. The mean free paths themselves do not average.",
  num(_mfp((root(lambda x: _mfp(x) - 1, .1, 9) + root(lambda x: _mfp(x) - 2, .1, 9)) / 2), 4 / 3, 3 / 2, sqrt(2), 2 / 3), covers="2020-2")
_T2 = root(lambda T: 1 * (T - 300) - 2 * (450 - T), 300, 450)
q("11-12.7", 2, r"Two insulated vessels of equal volume hold the same ideal gas. The first has $N$ molecules at $300\ \text{K}$ with mean free path $\lambda$. The second has $2N$ molecules at $450\ \text{K}$. A valve joining them is opened. What are the temperature and the mean free path once the gas has settled?",
  [r"$400\ \text{K}$ and $\dfrac{2\lambda}3$", r"$375\ \text{K}$ and $\dfrac{2\lambda}3$", r"$400\ \text{K}$ and $\dfrac{3\lambda}4$", r"$375\ \text{K}$ and $\dfrac{3\lambda}4$"],
  r"Energy is conserved: $T=\dfrac{N(300)+2N(450)}{3N}=400\ \text{K}$. There are now $3N$ molecules in volume $2V$, so the number density is $\dfrac32$ of that in the first vessel. The mean free path is $\dfrac{2\lambda}3$. It depends on number density, not directly on temperature.",
  only(*(isclose(_T2, T) and isclose(3 / 2 * l, 1) for T, l in ((400, 2 / 3), (375, 2 / 3), (400, 3 / 4), (375, 3 / 4)))), covers="2024-8")
n("11-12.4", 2, r"At what temperature is the rms speed of oxygen molecules (molar mass $32\ \text{g mol}^{-1}$) equal to the rms speed of hydrogen molecules (molar mass $2\ \text{g mol}^{-1}$) at $300\ \text{K}$?", r"\text{K}",
  [4800, 1200, 300, 19], r"$v_{rms}=\sqrt{\dfrac{3RT}M}$, so equal speeds need equal $\dfrac TM$. $T=300\times\dfrac{32}2=4800\ \text{K}$. At equal temperature the two gases would have equal average kinetic energy, but the heavier oxygen molecules would be slower.",
  root(lambda T: sqrt(3 * 8.314 * T / .032) - sqrt(3 * 8.314 * 300 / .002), 1, 1e5), covers="2021-13")
q("11-12.3", 2, r"A vessel contains equal masses of hydrogen (molar mass $2\ \text{g mol}^{-1}$) and oxygen (molar mass $32\ \text{g mol}^{-1}$). What fraction of the total pressure is due to hydrogen?",
  [r"$\dfrac{16}{17}$", r"$\dfrac1{17}$", r"$\dfrac12$", r"$\dfrac45$"], r"At the same $T$ and $V$, partial pressure is proportional to the number of moles. For mass $m$ of each, the moles are $\dfrac m2$ and $\dfrac m{32}$, a ratio of $16:1$. Hydrogen gives $\dfrac{16}{17}$ of the pressure.",
  num((1 / 2) / (1 / 2 + 1 / 32), 16 / 17, 1 / 17, 1 / 2, 4 / 5), covers="2026-6")
_Cv = (3 * .5 + 5 * .5) / 2
q("11-12.6", 2, r"One mole of helium is mixed with one mole of oxygen. Treat oxygen as a rigid diatomic gas. What is $\gamma=C_P/C_V$ for the mixture?",
  [r"$\dfrac32$", r"$\dfrac{23}{15}$", r"$\dfrac75$", r"$\dfrac53$"], r"$C_V$ of the mixture is the average per mole: $\dfrac{\frac32R+\frac52R}2=2R$. Then $C_P=3R$ and $\gamma=\dfrac32$. Averaging the two values of $\gamma$ gives the wrong answer $\dfrac{23}{15}$.",
  num((_Cv + 1) / _Cv, 3 / 2, 23 / 15, 7 / 5, 5 / 3))
n("11-12.4", 1, r"A gas has pressure $1.0\times10^5\ \text{Pa}$ and density $1.2\ \text{kg m}^{-3}$. What is the rms speed of its molecules?", MS,
  [500, 290, 410, 710], r"$P=\dfrac13\rho v_{rms}^2$, so $v_{rms}=\sqrt{\dfrac{3P}\rho}=\sqrt{\dfrac{3\times10^5}{1.2}}=\sqrt{2.5\times10^5}=500\ \text{m s}^{-1}$.",
  root(lambda v: 1.2 * v * v / 3 - 1e5, 0, 5000))
q("11-12.3", 2, "A sealed rigid vessel contains a diatomic gas. It is heated until its absolute temperature is doubled, and at this temperature every molecule has split into two atoms. By what factor has the pressure increased?",
  ["4", "2", "8", r"$\sqrt2$"], r"$PV=Nk_BT$. The number of particles $N$ doubles and $T$ doubles, while $V$ is fixed. The pressure becomes 4 times as large.",
  num((2 * 100) * (2 * 300) / (100 * 300), 4, 2, 8, sqrt(2)))
# 13 Oscillations
q("11-13.5", 2, r"A particle in simple harmonic motion has amplitude $A$ and maximum speed $v_m$. What is its speed when its displacement is $A/2$?",
  [r"$\dfrac{\sqrt3}{2}v_m$", r"$\dfrac12 v_m$", r"$\dfrac34 v_m$", r"$\dfrac{1}{\sqrt2}v_m$"],
  r"$v=\omega\sqrt{A^2-x^2}$ and $v_m=\omega A$. At $x=A/2$, $v=\omega A\sqrt{1-\tfrac14}=\dfrac{\sqrt3}{2}v_m$.",
  num(-until(lambda t, y: [y[1], -y[0]], [1, 0], lambda t, y: y[0] < .5)[1][1], sqrt(3) / 2, 1 / 2, 3 / 4, 1 / sqrt(2)))
_m, _E0, _F0 = 1.7, 2.3, 3.1
_ks = root(lambda k: k * sqrt(2 * _E0 / k) - _F0, .01, 100)
_per = 4 * until(lambda t, y: [y[1], -_ks / _m * y[0]], [1, 0], lambda t, y: y[0] < 0)[0]
q("11-13.7", 2, r"A body of mass $m$ performs simple harmonic motion with total energy $E$. The greatest force that acts on it during the motion is $F_0$. What is its time period?",
  [r"$\dfrac{2\pi\sqrt{2mE}}{F_0}$", r"$\dfrac{2\pi\sqrt{mE}}{F_0}$", r"$\dfrac{4\pi\sqrt{mE}}{F_0}$", r"$\dfrac{\pi\sqrt{mE}}{F_0}$"],
  r"$F_0=kA$ and $E=\dfrac12kA^2$. Eliminating $A$ gives $k=\dfrac{F_0^2}{2E}$. So $T=2\pi\sqrt{\dfrac mk}=\dfrac{2\pi\sqrt{2mE}}{F_0}$.",
  num(_per, *(c * pi * sqrt(_m * _E0) / _F0 for c in (2 * sqrt(2), 2, 4, 1))), covers="2021-2")
_hit = until(lambda t, y: [y[1], -y[0]], [-1, 0], lambda t, y: y[0] > 1 / sqrt(2))[0]
q("11-13.8", 3, r"A simple pendulum has period $T$ for small swings. A vertical wall is placed so that the bob, released from rest at a small angle $\theta_0$ on one side, hits the wall when the string is at $\dfrac{\theta_0}{\sqrt2}$ on the other side. The collisions are elastic. What is the period of the motion now?",
  [r"$\dfrac{3T}4$", r"$\dfrac{T}2$", r"$\dfrac{5T}8$", r"$\dfrac{T}{\sqrt2}$"], r"From $\theta_0$ to the lowest point takes $\dfrac T4$. From there $\theta=\theta_0\sin\dfrac{2\pi t}T$ reaches $\dfrac{\theta_0}{\sqrt2}$ after $\dfrac T8$. The bob bounces back with the same speed, so the return takes the same time. The period is $2\left(\dfrac T4+\dfrac T8\right)=\dfrac{3T}4$.",
  num(2 * _hit / (2 * pi), 3 / 4, 1 / 2, 5 / 8, 1 / sqrt(2)), covers="2022-4")
_vm = lambda L: until(lambda t, y: [y[1], -10 / L * sin(y[0])], [.05, 0], lambda t, y: y[0] < 0)
(_t1, _y1), (_t2, _y2) = _vm(1), _vm(3)
q("11-13.8", 2, r"Several simple pendulums of different lengths all swing with the same small angular amplitude at the same place. How does the greatest speed of the bob depend on the period $T$ of the pendulum?",
  [r"$\propto T$", r"$\propto T^2$", r"$\propto\dfrac1T$", "It does not depend on $T$"], r"The greatest speed is $v=L\theta_0\omega=L\theta_0\dfrac{2\pi}T$. Since $T=2\pi\sqrt{\dfrac Lg}$, $L\propto T^2$. So $v\propto\dfrac{T^2}T=T$.",
  num(log(3 * _y2[1] / _y1[1]) / log(_t2 / _t1), 1, 2, -1, 0, tol=1e-3), covers="2024-2")
_xt = lambda t: sin(3 * t) ** 2 + cos(4 * t)
_rep = lambda P: all(abs(_xt(t / 7 + P) - _xt(t / 7)) < 1e-9 for t in range(50))
q("11-13.2", 2, r"The displacement of a particle is $x=\sin^2(3t)+\cos(4t)$, with $t$ in seconds. What is the period of its motion?",
  [r"$\pi\ \text{s}$", r"$2\pi\ \text{s}$", r"$\dfrac{\pi}2\ \text{s}$", r"$\dfrac{\pi}3\ \text{s}$"], r"$\sin^2(3t)=\dfrac{1-\cos6t}2$ has period $\dfrac\pi3$, and $\cos4t$ has period $\dfrac\pi2$. The whole motion repeats after the smallest time that is a whole number of both periods: $3\times\dfrac\pi3=2\times\dfrac\pi2=\pi$ seconds.",
  num(next(k for k in range(1, 100) if _rep(k * pi / 12)) / 12, 1, 2, 1 / 2, 1 / 3), covers="2024-4")
n("11-13.6", 2, r"A uniform wooden cylinder of length $20\ \text{cm}$ and density $500\ \text{kg m}^{-3}$ floats upright in water. It is pushed down a little and released. If drag and the motion of the water are ignored, what is its period? (Take $g=10\ \text{m s}^{-2}$ and density of water $=1000\ \text{kg m}^{-3}$.)", r"\text{s}",
  [0.63, 0.89, 0.44, 1.3], r"It floats with $10\ \text{cm}$ under water. Pushed down by $x$, the extra upthrust is $\rho_wAgx$, so $k=\rho_wAg$. The mass is $\rho_wA(0.10)$. $T=2\pi\sqrt{\dfrac mk}=2\pi\sqrt{\dfrac{0.10}{10}}=0.63\ \text{s}$.",
  4 * until(lambda t, y: [y[1], (1000 * 10 * (.1 - y[0]) - 500 * .2 * 10) / (500 * .2)], [.01, 0], lambda t, y: y[0] < 0)[0], tol=.01, covers="2024-6")
_eq = atan(3 / 4)
_tp = lambda gx, start, end: 4 * until(lambda t, y: [y[1], gx * cos(y[0]) - sin(y[0])], [start, 0], lambda t, y: y[0] < end)[0]
q("11-13.8", 2, r"The bob of a simple pendulum has mass $m$ and positive charge $q$. Its period is $T$. A uniform horizontal electric field $E$ is now switched on in the plane of swing, with $qE=\dfrac34mg$. What is the period of small oscillations about the new rest position?",
  [r"$\dfrac{2T}{\sqrt5}$", r"$\dfrac{\sqrt5\,T}{2}$", "$T$", r"$\dfrac{4T}5$"], r"The steady electric and gravitational forces add to $\sqrt{(mg)^2+\left(\frac34mg\right)^2}=\dfrac54mg$. The bob behaves as if gravity were $\dfrac54g$. $T\propto\dfrac1{\sqrt g}$, so the new period is $T\sqrt{\dfrac45}=\dfrac{2T}{\sqrt5}$.",
  num(_tp(3 / 4, _eq + .002, _eq) / _tp(0, .002, 0), 2 / sqrt(5), sqrt(5) / 2, 1, 4 / 5, tol=1e-4), covers="2026-7")
def _bounce(speed, w=2 * pi):
    """Wall at x=0, free spring end at x=1; the puck starts at the wall."""
    f = lambda t, y: [y[1], -w * w * max(0, y[0] - 1)]
    return until(f, [1e-12, speed], lambda t, y: y[0] < 0)[0]
n("11-13.6", 3, r"A puck slides on a frictionless floor between a rigid wall and the free end of a light spring $1\ \text{m}$ from the wall. The spring is fixed at its far end. The puck moves at $2\ \text{m s}^{-1}$, bounces elastically off the wall and is thrown back by the spring. One full round trip takes $1.5\ \text{s}$. How long does a round trip take if the puck moves at $4\ \text{m s}^{-1}$?", r"\text{s}",
  [1.0, 0.75, 1.5, 1.25], r"At $2\ \text{m s}^{-1}$ the free sliding takes $\dfrac{2\times1}2=1\ \text{s}$, so contact with the spring lasts $0.5\ \text{s}$. This contact is half an oscillation, $\pi\sqrt{\dfrac mk}$, which does not depend on speed. At $4\ \text{m s}^{-1}$ the sliding takes $0.5\ \text{s}$, so the total is $1.0\ \text{s}$.",
  _bounce(4) / _bounce(2) * 1.5, covers="2026-8")
q("11-13.6", 2, r"A block on a spring oscillates with period $T$. The spring is cut into two equal halves, and the block is hung from both halves side by side, so that both stretch equally. What is the new period?",
  [r"$\dfrac T2$", r"$\dfrac T{\sqrt2}$", "$T$", r"$\dfrac T4$"], r"Half a spring is twice as stiff: $2k$. Two of them side by side give $4k$. $T\propto\dfrac1{\sqrt k}$, so the period is halved.",
  num(sqrt(1 / (2 * 1 / (1 / 2))), 1 / 2, 1 / sqrt(2), 1, 1 / 4))
# 14 Waves
_meet = lambda u, lam=20, c=8: sum(1 for k in range(-9000, 9000) if 0 <= k * lam / (c + u) < 1000) / 1000
n("11-14.4", 2, r"Waves on the sea travel at $8\ \text{m s}^{-1}$ and have wavelength $20\ \text{m}$. A boat moves straight into the waves at $4\ \text{m s}^{-1}$. It then turns round and moves at $4\ \text{m s}^{-1}$ in the direction of the waves. By how much does the rate at which wave crests pass the boat fall?", r"\text{s}^{-1}",
  [0.4, 0.2, 0.6, 0.8], r"Going into the waves, the crests approach the boat at $8+4=12\ \text{m s}^{-1}$, so $\dfrac{12}{20}=0.6$ pass per second. Going with the waves, the relative speed is $4\ \text{m s}^{-1}$ and $0.2$ pass per second. The rate falls by $0.4\ \text{s}^{-1}$.",
  _meet(4) - _meet(-4), tol=.02, covers="2021-11")
n("11-14.4", 2, r"An anchored buoy bobs up and down 12 times a minute as sea waves pass it. A boat moving at $3\ \text{m s}^{-1}$ straight towards the oncoming waves meets 21 crests a minute. What is the speed of the waves?", MS,
  [4, 5.25, 7, 2.25], r"The crests are $\lambda$ apart. For the buoy $\dfrac v\lambda=12$ per minute. For the boat the relative speed is $v+3$, so $\dfrac{v+3}\lambda=21$ per minute. Dividing, $\dfrac{v+3}v=\dfrac{21}{12}=1.75$, which gives $v=4\ \text{m s}^{-1}$.",
  linear([[1, -12], [1, -21]], [0, -3])[0], covers="2023-4")
n("11-14.6", 3, r"A solid block hangs from one end of a sonometer wire over a pulley and keeps the wire tight. The fundamental frequency of the wire is $300\ \text{Hz}$. When the block is completely under water, the frequency falls to $200\ \text{Hz}$. What is the relative density of the block?", "",
  [1.8, 3.0, 1.5, 2.25], r"$f=\dfrac1{2L}\sqrt{\dfrac T\mu}$, so $T\propto f^2$. In water, $\dfrac{T'}T=\left(\dfrac{200}{300}\right)^2=\dfrac49$. The upthrust reduces the tension by a fraction $\dfrac1s$, where $s$ is the relative density. $1-\dfrac1s=\dfrac49$ gives $s=\dfrac95=1.8$.",
  root(lambda s: sqrt(1 - 1 / s) - 200 / 300, 1.001, 50), covers="2022-7")
n("11-14.6", 3, r"An open pipe and a pipe closed at one end have the same length and contain the same gas at $300\ \text{K}$. The gas in the open pipe is heated until the frequency of its fundamental equals the frequency of the third harmonic of the closed pipe, whose gas is still at $300\ \text{K}$. What is the temperature in the open pipe?", r"\text{K}",
  [675, 450, 1200, 133], r"The closed pipe's third harmonic is $\dfrac{3v}{4L}$ and the open pipe's fundamental is $\dfrac{v'}{2L}$. Equating them, $v'=\dfrac32v$. The speed of sound is proportional to $\sqrt T$, so $T'=\dfrac94\times300=675\ \text{K}$.",
  root(lambda T: sqrt(T) / 2 - 3 * sqrt(300) / 4, 1, 5000), covers="2025-6")
_amp = lambda deg: max(sin(i / 1000) + sin(i / 1000 + radians(deg)) for i in range(6300))
q("11-14.5", 2, r"Two waves of the same frequency and the same amplitude $a$ travel together in the same direction. The resultant wave also has amplitude $a$. What is the phase difference between the two waves?",
  [r"$120^\circ$", r"$60^\circ$", r"$90^\circ$", r"$150^\circ$"], r"The resultant amplitude is $2a\cos\dfrac\phi2$. Setting it equal to $a$ gives $\cos\dfrac\phi2=\dfrac12$, so $\phi=120^\circ$.",
  num(1, *map(_amp, (120, 60, 90, 150))), covers="2025-7")
n("11-14.4", 2, r"The wave $y=0.02\sin(4x-80t)$, in SI units, travels along a string of mass per unit length $0.05\ \text{kg m}^{-1}$. What is the tension in the string?", r"\text{N}",
  [20, 1, 400, 80], r"The wave speed is $v=\dfrac\omega k=\dfrac{80}4=20\ \text{m s}^{-1}$. $v=\sqrt{\dfrac T\mu}$, so $T=\mu v^2=0.05\times400=20\ \text{N}$.",
  .05 * (root(lambda x: sin(4 * x - 80 * .001), .01, .03) / .001) ** 2)
_cand = [f for f in (252, 260) if abs(f - 256) == 4 and any(abs(f - d - 256) == 2 for d in (1, 2, 3))]
n("11-14.7", 2, r"Tuning fork A has a frequency of $256\ \text{Hz}$. Sounded with fork B, it gives 4 beats per second. A little wax is put on a prong of B, and there are now 2 beats per second with A. What was the frequency of B before the wax was added?", r"\text{Hz}",
  [260, 252, 254, 258], r"B is either $252\ \text{Hz}$ or $260\ \text{Hz}$. Wax adds mass and lowers its frequency. From $252\ \text{Hz}$ this would raise the beat rate, but the beat rate fell. So B was $260\ \text{Hz}$.",
  _cand[0] if len(_cand) == 1 else 0)
n("11-14.6", 1, r"A string fixed at both ends is $1.5\ \text{m}$ long. It vibrates in three loops at $120\ \text{Hz}$. What is the speed of waves on the string?", MS,
  [120, 60, 180, 360], r"Each loop is half a wavelength long: $\dfrac\lambda2=\dfrac{1.5}3=0.5\ \text{m}$, so $\lambda=1.0\ \text{m}$. $v=f\lambda=120\ \text{m s}^{-1}$.",
  120 * root(lambda lam: sin(2 * pi / lam * 1.5) , .9, 1.1))

# ---------------------------------------------------------------- Class 12
# 1 Electric Charges and Fields
q("12-01.14", 2, r"A sphere of radius $R$ has volume charge density $\rho=\rho_0\left(1-\beta\dfrac rR\right)$, where $r$ is the distance from its centre and $\rho_0$ and $\beta$ are constants. For which value of $\beta$ is the electric field zero everywhere outside the sphere?",
  [r"$\dfrac43$", "$1$", r"$\dfrac32$", r"$\dfrac34$"], r"By Gauss's law the field outside is zero if the total charge is zero. $\displaystyle\int_0^R\rho\,4\pi r^2dr=4\pi\rho_0R^3\left(\dfrac13-\dfrac\beta4\right)=0$ gives $\beta=\dfrac43$. The factor $r^2$ matters: outer layers have more volume.",
  num(root(lambda b: integral(lambda r: (1 - b * r) * r * r, 0, 1, 500), 0, 3), 4 / 3, 1, 3 / 2, 3 / 4), covers="2020-8")
_g = [((i + .5) / 12, (j + .5) / 12, (k + .5) / 12) for i in range(-24, 24) for j in range(-24, 24) for k in range(-24, 24)]
_g = [p for p in _g if norm(p) <= 2 and norm((p[0] - 1, p[1], p[2])) > 1]
_field = sum((1 - x) / norm((x - 1, y, z)) ** 3 for x, y, z in _g) / 12 ** 3 / (4 * pi)
q("12-01.14", 3, r"A sphere of radius $2a$ has uniform charge density $\rho$, except for an empty spherical cavity of radius $a$ whose centre is at a distance $a$ from the centre of the sphere. What is the magnitude of the electric field at the centre of the cavity?",
  [r"$\dfrac{\rho a}{3\epsilon_0}$", "$0$", r"$\dfrac{2\rho a}{3\epsilon_0}$", r"$\dfrac{\rho a}{\epsilon_0}$"],
  r"Treat the cavity as a full sphere of density $\rho$ plus a small sphere of density $-\rho$. At the centre of the small sphere its own field is zero. The full sphere gives $\dfrac{\rho r}{3\epsilon_0}$ at $r=a$, which is $\dfrac{\rho a}{3\epsilon_0}$.",
  num(_field, 1 / 3, 0, 2 / 3, 1, tol=.02), covers="2022-9")
_in = sum(1 for i in range(-20000, 20000) if ((i + .5) / 10000) ** 2 + .25 <= 1) / 10000
q("12-01.13", 2, r"A very long straight wire carries charge $\lambda$ per unit length. A sphere of radius $R$ is drawn with its centre at a distance $\dfrac R2$ from the wire. What is the electric flux through the surface of the sphere?",
  [r"$\dfrac{\sqrt3\,\lambda R}{\epsilon_0}$", r"$\dfrac{2\lambda R}{\epsilon_0}$", r"$\dfrac{\sqrt3\,\lambda R}{2\epsilon_0}$", r"$\dfrac{\lambda R}{\epsilon_0}$"],
  r"Only the charge inside the sphere counts. The length of wire inside is a chord: $2\sqrt{R^2-\dfrac{R^2}4}=\sqrt3R$. The charge inside is $\sqrt3\lambda R$, so the flux is $\dfrac{\sqrt3\lambda R}{\epsilon_0}$.",
  num(_in, sqrt(3), 2, sqrt(3) / 2, 1, tol=1e-3), covers="2022-14")
def _hang(q1, q2):
    """Angles of two unit masses on unit threads from one point, found by relaxing the forces."""
    a, b = .3, .5
    for _ in range(4000):
        d = (sin(a) + sin(b), cos(a) - cos(b))
        f = [.01 * q1 * q2 * c / norm(d) ** 3 for c in d]
        a += .1 * (f[0] * cos(a) - f[1] * sin(a) - sin(a))
        b += .1 * (f[0] * cos(b) + f[1] * sin(b) - sin(b))
    return a, b
_a1, _a3 = _hang(1, 3)
q("12-01.5", 1, r"Two small balls of equal mass carry charges $+q$ and $+3q$. They hang from the same point by insulating threads of equal length and come to rest with the threads at angles $\theta_1$ and $\theta_2$ to the vertical. How are the angles related?",
  [r"$\theta_1=\theta_2$", r"$\theta_1=3\theta_2$", r"$\theta_2=3\theta_1$", r"$\tan\theta_1=3\tan\theta_2$"],
  "The force on each ball due to the other has the same size, whatever the charges are (Newton's third law). The weights and the thread lengths are also equal, so the two threads make equal angles with the vertical.",
  only(isclose(_a1, _a3, rel_tol=1e-6), isclose(_a1, 3 * _a3, rel_tol=1e-6), isclose(_a3, 3 * _a1, rel_tol=1e-6), isclose(tan(_a1), 3 * tan(_a3), rel_tol=1e-6)), covers="2023-6")
def _force(charge, at, others):
    out = [0, 0]
    for Q, p in others:
        d = (at[0] - p[0], at[1] - p[1])
        out = [o + charge * Q * c / norm(d) ** 3 for o, c in zip(out, d)]
    return out
_ff = _force(1, (0, sqrt(3) / 2), [(1, (-.5, 0)), (-1, (.5, 0))])
q("12-01.6", 2, r"Charges $+q$ and $-q$ are fixed on the x-axis at $\left(-\dfrac l2,0\right)$ and $\left(\dfrac l2,0\right)$. A third charge $+q$ is placed on the y-axis at $\left(0,\dfrac{\sqrt3}2l\right)$. What is the force on the third charge?",
  [r"$\dfrac{q^2}{4\pi\epsilon_0l^2}\,\hat i$", r"$\dfrac{\sqrt3\,q^2}{4\pi\epsilon_0l^2}\,\hat i$", r"$\dfrac{\sqrt3\,q^2}{4\pi\epsilon_0l^2}\,\hat j$", r"$-\dfrac{q^2}{4\pi\epsilon_0l^2}\,\hat i$"],
  r"The three charges form an equilateral triangle of side $l$, so each force has size $F=\dfrac{q^2}{4\pi\epsilon_0l^2}$. One pushes away from $+q$ and the other pulls towards $-q$. The y-components cancel. The x-components add: $2F\cos60^\circ=F$ along $+\hat i$.",
  only(*(norm([a - b for a, b in zip(_ff, v)]) < 1e-9 for v in ((1, 0), (sqrt(3), 0), (0, sqrt(3)), (-1, 0)))), covers="2024-9")
_sheet = lambda x: sum(s * (1 if x > p else -1) for s, p in ((1, -1), (2, 0), (-1, 1))) / 2
_left, _right = -_sheet(-.5), _sheet(.5)
q("12-01.14", 3, r"Three large parallel plane sheets, each a distance $d$ from the next, have uniform surface charge densities $+\sigma$, $+2\sigma$ and $-\sigma$, from left to right. A sphere of radius $\dfrac d2$ is centred on a point of the middle sheet, which cuts it into a left half and a right half. Which statement about the outward flux through the curved surfaces of the two halves is correct?",
  ["It is zero for the left half and not zero for the right half", "It is equal for the two halves", "It is zero for the right half and not zero for the left half", "It is larger for the left half, but not zero for either half"],
  r"The field of one sheet is its charge density divided by $2\epsilon_0$, pointing away from a positive sheet and towards a negative one. Between the first two sheets the fields are $\dfrac{\sigma-2\sigma+\sigma}{2\epsilon_0}=0$. Between the last two they are $\dfrac{\sigma+2\sigma+\sigma}{2\epsilon_0}=\dfrac{2\sigma}{\epsilon_0}$, to the right. So all the flux leaves through the right half.",
  only(_left == 0 != _right, _left == _right, _right == 0 != _left, _left > _right != 0), covers="2026-9")
_fall = lambda mass, charge: until(lambda t, y: [y[1], charge / mass], [0, 0], lambda t, y: y[0] > 1)[0]
q("12-01.7", 2, "A proton and an alpha particle start from rest in the same uniform electric field. What is the ratio of the time the alpha particle takes to the time the proton takes to travel the same distance? (Take the mass of an alpha particle as 4 times the proton mass.)",
  [r"$\sqrt2$", "$2$", "$1$", r"$\dfrac1{\sqrt2}$"], r"$a=\dfrac{qE}m$ and $d=\dfrac12at^2$, so $t\propto\sqrt{\dfrac mq}$. The alpha particle has 4 times the mass and 2 times the charge, so the ratio is $\sqrt{\dfrac42}=\sqrt2$.",
  num(_fall(4, 2) / _fall(1, 1), sqrt(2), 2, 1, 1 / sqrt(2)), covers="2026-10")
def _bend(mass, charge, volts=5):
    speed = solve(lambda t, y: [y[1], charge * volts / mass], [0, 0], sqrt(2 * mass / (charge * volts)))[1]
    return solve(lambda t, y: [y[1], charge / mass], [0, 0], 1 / speed)[0]
q("12-01.7", 3, r"A proton and an alpha particle are each accelerated from rest through the same potential difference. Each then enters the same region between two charged parallel plates, midway between the plates and moving parallel to them. Neither hits a plate. What is the ratio of the sideways deflection of the alpha particle to that of the proton as they leave the plates?",
  ["$1:1$", "$1:2$", "$2:1$", "$1:4$"], r"The kinetic energy on entry is $K=qV$. The deflection is $y=\dfrac12\cdot\dfrac{qE}m\cdot\dfrac{l^2}{v^2}=\dfrac{qEl^2}{4K}=\dfrac{El^2}{4V}$. Charge and mass both cancel, so the deflections are equal.",
  num(_bend(4, 2) / _bend(1, 1), 1, 1 / 2, 2, 1 / 4), covers="2025-8")
# 2 Electrostatic Potential and Capacitance
_al, _ag, _dT = 3.1e-6, 1.3e-6, 7
_dc = ((1 + _al * _dT) ** 2 / (1 + _ag * _dT) - 1) / _dT
q("12-02.12", 2, r"A parallel plate capacitor has metal plates with coefficient of linear expansion $\alpha_1$. The plates are held apart by thin insulating spacers with coefficient of linear expansion $\alpha_2$. The temperature rises by a small amount $\Delta T$. What is the fractional change in capacitance?",
  [r"$(2\alpha_1-\alpha_2)\Delta T$", r"$(\alpha_1-\alpha_2)\Delta T$", r"$(2\alpha_1+\alpha_2)\Delta T$", r"$(2\alpha_1-3\alpha_2)\Delta T$"],
  r"$C=\dfrac{\epsilon_0A}d$. The plate area grows by the fraction $2\alpha_1\Delta T$ and the gap by $\alpha_2\Delta T$. A larger area raises $C$ and a larger gap lowers it, so $\dfrac{\Delta C}C=(2\alpha_1-\alpha_2)\Delta T$.",
  num(_dc, 2 * _al - _ag, _al - _ag, 2 * _al + _ag, 2 * _al - 3 * _ag, tol=1e-4), covers="2021-4")
_ch = [(1, (0, 0)), (-1, (1, 0)), (1, (1, 1)), (-1, (0, 1)), (3, (.5, .5))]
_en = sum(a[0] * b[0] / norm((a[1][0] - b[1][0], a[1][1] - b[1][1])) for i, a in enumerate(_ch) for b in _ch[:i])
q("12-02.7", 3, r"Charges $+q$, $-q$, $+q$ and $-q$ are fixed in this order at the corners of a square of side $a$. A charge $+3q$ is fixed at the centre of the square. What is the electrostatic potential energy of the system, in units of $\dfrac{q^2}{4\pi\epsilon_0a}$?",
  [r"$\sqrt2-4$", r"$4-\sqrt2$", r"$-4$", r"$7\sqrt2-4$"], r"The four corner charges add to zero and are equally far from the centre, so the potential there is zero and the $+3q$ charge adds nothing. The four sides each give $-1$. The two diagonals each give $+\dfrac1{\sqrt2}$. The total is $-4+\sqrt2$.",
  num(_en, sqrt(2) - 4, 4 - sqrt(2), -4, 7 * sqrt(2) - 4), covers="2021-7")
_shell = lambda r: 1 / max(r, 1) - 2 / max(r, 3)
q("12-02.5", 2, r"Two thin concentric spherical shells have radii $R$ and $3R$. The inner shell has charge $+Q$ and the outer shell has charge $-2Q$. At what distance from the common centre is the electric potential zero? (Take the potential at infinity as zero.)",
  [r"$1.5R$", r"$R$", r"$2R$", r"$2.5R$"], r"Between the shells, $V=\dfrac1{4\pi\epsilon_0}\left(\dfrac Qr-\dfrac{2Q}{3R}\right)$. The outer shell gives a constant potential everywhere inside it. $V=0$ at $r=\dfrac{3R}2$. Inside the inner shell $V$ is constant and positive, and outside both shells it is negative.",
  num(root(_shell, .1, 9), 1.5, 1, 2, 2.5), covers="2022-8")
_vv = root(lambda v: 3 * v + 6 * v - 36, 0, 12)
n("12-02.15", 2, r"A $3\ \mu\text{F}$ capacitor is charged to $12\ \text{V}$ and disconnected from the battery. It is then connected across an uncharged $6\ \mu\text{F}$ capacitor. How much electrostatic energy is lost?", r"\mu\text{J}",
  [144, 72, 216, 108], r"The charge $3\times12=36\ \mu\text{C}$ is shared by $9\ \mu\text{F}$ in all, so the common voltage is $4\ \text{V}$. The energy goes from $\dfrac12(3)(12)^2=216\ \mu\text{J}$ to $\dfrac12(9)(4)^2=72\ \mu\text{J}$. The loss of $144\ \mu\text{J}$ becomes heat in the wires.",
  integral(lambda v: 3 * v, 0, 12) - integral(lambda v: 9 * v, 0, _vv), covers="2024-12")
_bf = nodes([("a", "p", 3), ("p", "b", 6), ("a", "q", 6), ("q", "b", 3)], {"a": 18, "b": 0})
_af = nodes([("a", "p", 9), ("p", "b", 9)], {"a": 18, "b": 0})["p"]
n("12-02.14", 3, r"All four capacitors in the circuit are fully charged by the $18\ \text{V}$ battery while the switch S is open. S is then closed. How much charge flows through S?", r"\mu\text{C}",
  [27, 0, 54, 36], r"With S open, the plates joined at P have no net charge, and neither do those joined at Q. With S closed, P and Q are at the same potential. Each side is then $3+6=9\ \mu\text{F}$, so each side has $9\ \text{V}$ across it. At P the plates carry $-3\times9$ and $+6\times9$, a net $+27\ \mu\text{C}$. This charge must have come through S.",
  6 * (_af - 0) - 3 * (18 - _af) - (6 * _bf["p"] - 3 * (18 - _bf["p"])), covers="2025-9",
  figure=("img/phy-cap-bridge.svg", "An 18 V battery feeds two branches in parallel. The upper branch has 3 microfarad then 6 microfarad with junction P between them. The lower branch has 6 microfarad then 3 microfarad with junction Q between them. An open switch S joins P and Q"))
q("12-02.13", 2, r"The space between the plates of a parallel plate capacitor of capacitance $C$ is empty. A slab of dielectric constant $3$, with the same area as the plates and half the thickness of the gap, is put in parallel to the plates. What is the new capacitance?",
  [r"$\dfrac{3C}2$", r"$2C$", r"$3C$", r"$\dfrac{3C}4$"], r"The two layers act as capacitors in series. The empty half has capacitance $2C$ and the filled half has $2\times3C=6C$. $\dfrac{2C\times6C}{8C}=\dfrac{3C}2$.",
  num(1 / integral(lambda x: 1 if x < .5 else 1 / 3, 0, 1), 1.5, 2, 3, .75))
n("12-02.6", 2, r"The electric potential in a region is $V=2x^2-3y$, with $V$ in volts and distances in metres. What is the magnitude of the electric field at the point $(1,\,2)$?", r"\text{V m}^{-1}",
  [5, 4, 7, 1], r"$E_x=-\dfrac{\partial V}{\partial x}=-4x=-4$ and $E_y=-\dfrac{\partial V}{\partial y}=3$. The magnitude is $\sqrt{16+9}=5\ \text{V m}^{-1}$.",
  norm((diff(lambda x: 2 * x * x - 6, 1), diff(lambda y: 2 - 3 * y, 2))))
q("12-02.15", 1, "A parallel plate capacitor is charged and then disconnected from the battery. The distance between its plates is then doubled. What happens to the energy stored?",
  ["It doubles", "It halves", "It stays the same", "It becomes 4 times as large"], r"The charge $Q$ cannot change. $C$ halves, so $U=\dfrac{Q^2}{2C}$ doubles. The extra energy comes from the work done in pulling the attracting plates apart.",
  num(integral(lambda x: 1, 0, 2, 10) / integral(lambda x: 1, 0, 1, 10), 2, 1 / 2, 1, 4))
# 3 Current Electricity
q("12-03.13", 2, "What is the equivalent resistance between A and C in the network shown?",
  [r"$3.6\ \Omega$", r"$15\ \Omega$", r"$4.5\ \Omega$", r"$2.5\ \Omega$"],
  r"$\dfrac{2}{4}=\dfrac{3}{6}$, so the bridge is balanced and no current flows in the $5\ \Omega$ resistor. This leaves $(2+4)=6\ \Omega$ in parallel with $(3+6)=9\ \Omega$: $\dfrac{6\times9}{6+9}=3.6\ \Omega$.",
  num(resistance([("a", "b", 2), ("b", "c", 4), ("a", "d", 3), ("d", "c", 6), ("b", "d", 5)], "a", "c"), 3.6, 15, 4.5, 2.5),
  figure=("img/bridge-2-4-3-6.svg", "Bridge circuit: AB 2 ohm, BC 4 ohm, AD 3 ohm, DC 6 ohm, and 5 ohm between B and D"))
n("12-03.13", 3, "What is the equivalent resistance between A and B in the network shown?", r"\Omega",
  [5.5, 19, 4.0, 7.1], r"The first group is three resistors in parallel: $\dfrac16+\dfrac16+\dfrac13=\dfrac23$, so $1.5\ \Omega$. The second group is a bridge with $\dfrac24=\dfrac48$, so it is balanced and the $7\ \Omega$ resistor carries no current. It gives $6\ \Omega$ in parallel with $12\ \Omega$, which is $4\ \Omega$. The total is $5.5\ \Omega$.",
  resistance([("a", "m", 6), ("a", "m", 6), ("a", "m", 3), ("m", "x", 2), ("x", "b", 4), ("m", "y", 4), ("y", "b", 8), ("x", "y", 7)], "a", "b"), covers="2020-6",
  figure=("img/phy-net-bridge.svg", "From A, three resistors of 6, 6 and 3 ohm in parallel lead to a point. From this point a bridge leads to B: upper arms 2 ohm and 4 ohm, lower arms 4 ohm and 8 ohm, with 7 ohm between the midpoints of the arms"))
q("12-03.13", 2, r"Six equal resistors, each of resistance $R$, are joined to form the six edges of a regular tetrahedron. What is the resistance between any two corners?",
  [r"$\dfrac R2$", r"$\dfrac{2R}3$", "$R$", r"$\dfrac R3$"], r"Call the corners A, B, C and D and connect a battery across A and B. By symmetry C and D are at the same potential, so no current flows in CD. That leaves $R$ (edge AB), $2R$ (through C) and $2R$ (through D) in parallel: $\dfrac1R+\dfrac1{2R}+\dfrac1{2R}=\dfrac2R$. The resistance is $\dfrac R2$.",
  num(resistance([(a, b, 1) for a, b in ("ab", "ac", "ad", "bc", "bd", "cd")], "a", "b"), 1 / 2, 2 / 3, 1, 1 / 3), covers="2023-11")
def _charging(t=.5):
    f = lambda s, y: [(nodes([("s", "m", 1 / 2e3), ("m", "g", 1 / 4e3), ("m", "c", 1 / 5e3)], {"s": 12, "g": 0, "c": y[0] / 3e-6})["m"] - y[0] / 3e-6) / 5e3]
    return solve(f, [0], t, 400)[0] * 1e6
n("12-03.12", 2, r"Resistors of $2\ \text{k}\Omega$ and $4\ \text{k}\Omega$ are connected in series across a $12\ \text{V}$ battery of negligible internal resistance. A $3\ \mu\text{F}$ capacitor in series with a $5\ \text{k}\Omega$ resistor is connected across the $4\ \text{k}\Omega$ resistor. What is the charge on the capacitor after a long time?", r"\mu\text{C}",
  [24, 36, 12, 18], r"After a long time no current flows into the capacitor, so there is no voltage drop across the $5\ \text{k}\Omega$ resistor. The current in the other two is $\dfrac{12}{6\ \text{k}\Omega}=2\ \text{mA}$. The voltage across $4\ \text{k}\Omega$ is $8\ \text{V}$, so $Q=3\times8=24\ \mu\text{C}$.",
  _charging(), covers="2021-5")
_br = nodes([("a", "p", 1), ("p", "b", 1 / 4), ("a", "q", 1 / 3), ("q", "b", 1 / 2)], {"a": 10, "b": 0})
n("12-03.12", 2, r"The circuit shown has been connected for a long time. The battery has negligible internal resistance. What is the charge on the $5\ \mu\text{F}$ capacitor?", r"\mu\text{C}",
  [20, 50, 10, 60], r"No current flows through the charged capacitor, so each branch is a separate potential divider with total resistance $5\ \text{k}\Omega$. Measured from the negative terminal, P is at $10\times\dfrac45=8\ \text{V}$ and Q is at $10\times\dfrac25=4\ \text{V}$. The capacitor has $4\ \text{V}$ across it: $Q=5\times4=20\ \mu\text{C}$.",
  5 * (_br["p"] - _br["q"]), covers="2022-12",
  figure=("img/phy-rc-bridge.svg", "A 10 V battery feeds two branches in parallel. From the positive side, the upper branch has 1 kilo-ohm then 4 kilo-ohm with junction P between them. The lower branch has 3 kilo-ohm then 2 kilo-ohm with junction Q between them. A 5 microfarad capacitor joins P and Q"))
q("12-03.9", 2, r"A uniform wire connected across an ideal battery gives out heat at rate $P$. The wire is cut into 3 equal pieces, and all three pieces are connected side by side (in parallel) across the same battery. What is the total rate of heating now?",
  ["$9P$", "$3P$", r"$\dfrac P9$", r"$P$"], r"Each piece has resistance $\dfrac R3$ and the full battery voltage, so it gives out $\dfrac{V^2}{R/3}=3P$. Three pieces give $9P$.",
  num(resistance([("a", "b", 1)], "a", "b") / resistance([("a", "b", 1 / 3)] * 3, "a", "b"), 9, 3, 1 / 9, 1), covers="2023-5")
q("12-03.5", 1, "A steady current flows through a copper wire whose diameter at one place narrows to half its value elsewhere. How does the drift speed of the electrons in the narrow part compare with that in the wide part?",
  ["It is 4 times as large", "It is 2 times as large", "It is the same", "It is one quarter as large"], r"The current $I=neAv_d$ is the same everywhere. Half the diameter means one quarter of the area, so $v_d$ is 4 times as large.",
  num(sum(1 for x in range(-200, 200) for y in range(-200, 200) if (x + .5) ** 2 + (y + .5) ** 2 < 40000) / sum(1 for x in range(-200, 200) for y in range(-200, 200) if (x + .5) ** 2 + (y + .5) ** 2 < 10000), 4, 2, 1, 1 / 4, tol=.01))
n("12-03.10", 2, r"A cell sends a current of $1.0\ \text{A}$ through a $2\ \Omega$ resistor. When the resistor is replaced by one of $5\ \Omega$, the current is $0.5\ \text{A}$. What is the emf of the cell?", r"\text{V}",
  [3.0, 2.0, 2.5, 3.5], r"$\varepsilon=I(R+r)$: $1.0(2+r)=0.5(5+r)$, so $r=1\ \Omega$ and $\varepsilon=3.0\ \text{V}$. The terminal voltages $2.0\ \text{V}$ and $2.5\ \text{V}$ are smaller than the emf because of the drop across $r$.",
  linear([[1, -1], [1, -.5]], [2, 2.5])[0])
# 4 Moving Charges and Magnetism
_push = lambda B: norm([a + b for a, b in zip((0, 3e4, 0), cross((2e5, 0, 0), B))]) < 1e-6
q("12-04.2", 2, r"An electron moves with constant velocity $2\times10^5\,\hat i\ \text{m s}^{-1}$ through a region with uniform electric field $3\times10^4\,\hat j\ \text{V m}^{-1}$ and a uniform magnetic field perpendicular to its velocity. What is the magnetic field?",
  [r"$0.15\,\hat k\ \text{T}$", r"$-0.15\,\hat k\ \text{T}$", r"$0.15\,\hat j\ \text{T}$", r"$-0.15\,\hat j\ \text{T}$"],
  r"The velocity is constant, so the total force is zero: $\vec E+\vec v\times\vec B=0$. The charge cancels, so its sign does not matter. We need $\vec v\times\vec B$ along $-\hat j$. As $\hat i\times\hat k=-\hat j$, $\vec B$ is along $+\hat k$, with $B=\dfrac Ev=0.15\ \text{T}$.",
  only(_push((0, 0, .15)), _push((0, 0, -.15)), _push((0, .15, 0)), _push((0, -.15, 0))), covers="2021-6")
_N0 = 2000
_loop = [(cos(2 * pi * i / _N0), max(0, sin(2 * pi * i / _N0)), max(0, -sin(2 * pi * i / _N0))) for i in range(_N0 + 1)]
_mom = [sum(c) / 2 for c in zip(*(cross(a, b) for a, b in zip(_loop, _loop[1:])))]
q("12-04.9", 2, r"A flat circular wire loop of radius $R$ carries a current $I$. It is folded along a diameter until its two halves are in planes at right angles to each other. What is the magnitude of its magnetic moment now?",
  [r"$\dfrac{\pi R^2I}{\sqrt2}$", r"$\pi R^2I$", r"$\dfrac{\pi R^2I}2$", r"$\sqrt2\,\pi R^2I$"],
  r"Imagine equal and opposite currents $I$ along the fold. Each half is then a closed loop with moment $\dfrac{\pi R^2I}2$ perpendicular to its own plane. These two vectors are at right angles, so the total is $\sqrt2\times\dfrac{\pi R^2I}2=\dfrac{\pi R^2I}{\sqrt2}$.",
  num(norm(_mom), pi / sqrt(2), pi, pi / 2, sqrt(2) * pi, tol=1e-4), covers="2024-11")
_vel, _B = (2, 1, 0), (1, 1, 0)
_par = dot(_vel, _B) / norm(_B)
_turn = solve(lambda t, y: y[3:] + list(cross(y[3:], _B)), [0, 0, 0, *_vel], 2 * pi / norm(_B))
_cr = (norm(_vel) ** 2 - _par ** 2) / norm(cross(_vel, _B))
q("12-04.3", 3, r"A charged particle moves with initial velocity $\vec v=v_0(2\hat i+\hat j)$ in a uniform magnetic field $\vec B=B_0(\hat i+\hat j)$. Its path is a helix. What is the ratio of the pitch to the radius of the helix?",
  [r"$6\pi$", r"$2\pi$", r"$\dfrac{2\pi}3$", r"$4\pi$"], r"The component of $\vec v$ along $\vec B$ is $\dfrac{(2+1)v_0}{\sqrt2}=\dfrac{3v_0}{\sqrt2}$. The perpendicular component is $\sqrt{5-\dfrac92}\,v_0=\dfrac{v_0}{\sqrt2}$. Pitch $=v_\parallel\dfrac{2\pi m}{qB}$ and radius $=\dfrac{mv_\perp}{qB}$, so the ratio is $2\pi\dfrac{v_\parallel}{v_\perp}=6\pi$.",
  num(norm(_turn[:3]) / _cr, 6 * pi, 2 * pi, 2 * pi / 3, 4 * pi), covers="2025-10")
def _biot(path):
    """Field at the origin in units of mu0 I, for a path of short straight pieces in the xy-plane."""
    return sum(cross((b[0] - a[0], b[1] - a[1], 0), (-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))[2] / norm(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) ** 3 for a, b in zip(path, path[1:])) / (4 * pi)
_arc = lambda r, k: [(r * cos(pi * i / 1000), r * sin(pi * i / 1000)) for i in range(1001)][::k]
q("12-04.4", 2, r"A closed loop is made of two semicircular wires of radii $a$ and $2a$, both on the same side of their common centre and in one plane, joined by two short straight pieces along the diameter. A current $I$ flows round the loop. What is the magnitude of the magnetic field at the common centre?",
  [r"$\dfrac{\mu_0I}{8a}$", r"$\dfrac{3\mu_0I}{8a}$", r"$\dfrac{\mu_0I}{4a}$", r"$\dfrac{\mu_0I}{8\pi a}$"],
  r"A semicircle of radius $r$ gives $\dfrac{\mu_0I}{4r}$ at its centre. The current goes round the two semicircles in opposite senses, so the fields subtract: $\dfrac{\mu_0I}4\left(\dfrac1a-\dfrac1{2a}\right)=\dfrac{\mu_0I}{8a}$. The straight pieces point towards the centre and give no field there.",
  num(abs(_biot(_arc(1, 1) + _arc(2, -1) + [(1, 0)])), 1 / 8, 3 / 8, 1 / 4, 1 / (8 * pi), tol=1e-4))
_bw = lambda r: min(1, r * r) / r
q("12-04.6", 2, r"A long straight wire of circular cross-section and radius $a$ carries a steady current spread evenly over its cross-section. At what distance from the axis, outside the wire, is the magnetic field equal to the field at a distance $\dfrac a3$ from the axis?",
  ["$3a$", "$9a$", r"$\dfrac{4a}3$", "$2a$"], r"Inside, $B=\dfrac{\mu_0Ir}{2\pi a^2}$, which at $\dfrac a3$ is one third of the surface value. Outside, $B=\dfrac{\mu_0I}{2\pi r}$ falls to one third of the surface value at $r=3a$.",
  num(root(lambda r: _bw(r) - _bw(1 / 3), 1.01, 50), 3, 9, 4 / 3, 2))
n("12-04.8", 1, r"Two long parallel wires $12\ \text{cm}$ apart carry currents of $2\ \text{A}$ and $4\ \text{A}$ in the same direction. How far from the $2\ \text{A}$ wire is the point between them where the magnetic field is zero?", r"\text{cm}",
  [4, 8, 6, 3], r"Between the wires the two fields are in opposite directions. They cancel where $\dfrac2x=\dfrac4{12-x}$, so $x=4\ \text{cm}$. The point is nearer the smaller current.",
  root(lambda x: 2 / x - 4 / (12 - x), .1, 11.9))
n("12-04.10", 1, r"A galvanometer has resistance $50\ \Omega$ and gives full-scale deflection for $2\ \text{mA}$. What resistance must be connected in series with it to make a voltmeter that reads up to $10\ \text{V}$?", r"\Omega",
  [4950, 5000, 5050, 0.01], r"At full scale the total resistance must be $\dfrac{10}{0.002}=5000\ \Omega$. The galvanometer already supplies $50\ \Omega$, so $4950\ \Omega$ must be added.",
  root(lambda R: 10 / (R + 50) - .002, 0, 1e6))
_rad = lambda m, c: m * sqrt(2 / m) / c
q("12-04.3", 2, "A deuteron and an alpha particle have equal kinetic energies. They enter a uniform magnetic field at right angles to it. What is the ratio of the radius of the deuteron's path to the radius of the alpha particle's path? (The mass of an alpha particle is twice that of a deuteron.)",
  [r"$\sqrt2$", r"$\dfrac1{\sqrt2}$", "$1$", "$2$"], r"$r=\dfrac{mv}{qB}=\dfrac{\sqrt{2mK}}{qB}\propto\dfrac{\sqrt m}q$. For the deuteron this is $\dfrac{\sqrt2}1$ and for the alpha particle $\dfrac{\sqrt4}2=1$. The ratio is $\sqrt2$.",
  num(_rad(2, 1) / _rad(4, 2), sqrt(2), 1 / sqrt(2), 1, 2))
# 5 Magnetism and Matter
q("12-05.2", 2, r"A bar magnet of magnetic moment $m$ lies along a uniform magnetic field $B$, in its position of stable equilibrium. How much work must be done to turn it slowly through $120^\circ$?",
  [r"$\dfrac32mB$", r"$\dfrac12mB$", r"$\dfrac{\sqrt3}2mB$", r"$mB$"], r"$U=-mB\cos\theta$. The work is $U(120^\circ)-U(0)=\dfrac12mB+mB=\dfrac32mB$.",
  num(integral(sin, 0, 2 * pi / 3), 3 / 2, 1 / 2, sqrt(3) / 2, 1))
def _dipole(x, y, half=.01):
    """Field of two opposite poles a small distance apart along x."""
    return norm([(c - s) / norm((x - half, y)) ** 3 - (c + s) / norm((x + half, y)) ** 3 for c, s in ((x, half), (y, 0))])
q("12-05.2", 2, r"For a short bar magnet, the magnetic field at a point on its perpendicular bisector (equatorial line), at a distance $r$ from its centre, has magnitude $B$. What is the magnitude of the field on its axis at a distance $2r$ from its centre?",
  [r"$\dfrac B4$", r"$\dfrac B8$", r"$\dfrac B2$", r"$2B$"], r"On the equatorial line $B=\dfrac{\mu_0m}{4\pi r^3}$. On the axis at the same distance the field is twice as large. At twice the distance it is $\dfrac18$ as large. Together: $2\times\dfrac18B=\dfrac B4$.",
  num(_dipole(200, 0, .1) / _dipole(0, 100, .1), 1 / 4, 1 / 8, 1 / 2, 2, tol=1e-3))
_mu0 = 4e-7 * pi
n("12-05.4", 2, r"A long solenoid has 800 turns per metre and carries a current of $0.5\ \text{A}$. It is filled with a material of relative permeability $201$. What is the magnetisation $M$ of the material?", r"\text{A m}^{-1}",
  [r"8.0\times10^{4}", r"4.0\times10^{2}", r"1.6\times10^{5}", r"2.0\times10^{2}"], r"$H=nI=800\times0.5=400\ \text{A m}^{-1}$. $M=\chi H=(\mu_r-1)H=200\times400=8.0\times10^4\ \text{A m}^{-1}$.",
  201 * _mu0 * 800 * .5 / _mu0 - 800 * .5)
q("12-05.5", 1, "A small bar of bismuth, a diamagnetic material, hangs near one pole of a strong magnet, where the magnetic field is not uniform. What does the bar tend to do?",
  ["Move towards the region of weaker field", "Move towards the region of stronger field", "Stay where it is, because it feels no force", "Move towards a north pole but away from a south pole"],
  "In a diamagnetic material the induced magnetic moment is opposite to the applied field, so the bar is pushed from the stronger part of the field to the weaker part. This happens near either pole.",
  "NCERT 12-05.5: stronger to the weaker part of the external magnetic field")
q("12-05.5", 1, "An iron bar is heated to a very high temperature while it stays solid. How does its magnetic behaviour change?",
  ["It changes from ferromagnetic to paramagnetic", "It changes from ferromagnetic to diamagnetic", "It becomes a permanent magnet", "It stays ferromagnetic, because its domains grow larger"],
  "At high temperature the random thermal motion breaks up the domains. The atoms keep their own magnetic moments but no longer line up over large regions, so the iron behaves as a paramagnet.",
  "NCERT 12-05.5: temperature, a ferromagnet becomes a paramagnet")
q("12-05.5", 1, "A piece of metal is cooled until it becomes a superconductor and is then placed in a weak magnetic field. What are the susceptibility and relative permeability of the superconductor?",
  [r"$\chi=-1$ and $\mu_r=0$", r"$\chi=0$ and $\mu_r=1$", r"$\chi=-1$ and $\mu_r=1$", r"$\chi=1$ and $\mu_r=0$"],
  r"A superconductor is a perfect diamagnet: the field lines are completely expelled, so $B=\mu_0(1+\chi)H=0$ inside it. This needs $\chi=-1$, and then $\mu_r=1+\chi=0$.",
  only(*(abs(1 + chi - mu) < 1e-9 and abs(1 + chi) < 1e-9 for chi, mu in ((-1, 0), (0, 1), (-1, 1), (1, 0)))))
n("12-05.3", 1, r"A closed box is placed near a strong magnet. The net outward magnetic flux through five of its six faces is $+3\ \text{mWb}$. What is the outward flux through the sixth face?", r"\text{mWb}",
  [-3, 3, 0, 15], r"Magnetic field lines have no beginning or end, so the net magnetic flux through any closed surface is zero. The sixth face must have an outward flux of $-3\ \text{mWb}$, which means the lines enter through it.",
  root(lambda f: f + 3, -20, 20))
# 6 Electromagnetic Induction
q("12-06.4", 3, r"A long straight wire and a square loop of side $a$ lie in the same plane. Two sides of the loop are parallel to the wire, and the nearer one is at a distance $a$ from it. The current in the wire increases at a steady rate $k$ (in $\text{A s}^{-1}$). What is the magnitude of the emf induced in the loop?",
  [r"$\dfrac{\mu_0ak}{2\pi}\ln2$", r"$\dfrac{\mu_0ak}{2\pi}$", r"$\dfrac{\mu_0ak}{3\pi}$", r"$\dfrac{\mu_0ak}{2\pi}\ln3$"],
  r"The field is not the same all over the loop, so integrate over strips parallel to the wire: $\Phi=\displaystyle\int_a^{2a}\dfrac{\mu_0I}{2\pi x}\,a\,dx=\dfrac{\mu_0Ia}{2\pi}\ln2$. The emf is $\dfrac{d\Phi}{dt}=\dfrac{\mu_0ak}{2\pi}\ln2$.",
  num(integral(lambda x: 1 / x, 1, 2) / (2 * pi), log(2) / (2 * pi), 1 / (2 * pi), 1 / (3 * pi), log(3) / (2 * pi)), covers="2020-10")
_emf = [abs(diff(lambda t: sin(t) ** 2, i * pi / 2000)) for i in range(1001)]
q("12-06.4", 2, r"The magnetic flux through a coil is $\Phi=\Phi_0\sin^2\omega t$. At what time after $t=0$ does the induced emf first have its greatest magnitude?",
  [r"$\dfrac\pi{4\omega}$", r"$\dfrac\pi{2\omega}$", r"$0$", r"$\dfrac\pi\omega$"], r"$|\varepsilon|=\left|\dfrac{d\Phi}{dt}\right|=\Phi_0\omega|\sin2\omega t|$. This is first greatest when $2\omega t=\dfrac\pi2$, so $t=\dfrac\pi{4\omega}$. At $t=\dfrac\pi{2\omega}$ the flux is greatest, but it is not changing at that moment, so the emf is zero.",
  num(_emf.index(max(_emf)) / 2000, 1 / 4, 1 / 2, 0, 1, tol=.01), covers="2023-7")
_i2 = solve(lambda t, y: [y[0] * .5 / (1 - .5 * t)], [1], 1)[0]
q("12-06.7", 3, r"A coil of superconducting wire (zero resistance) has self-inductance $L$ and carries a current $I$. Its two ends are joined together. The coil is slowly pulled out of shape until its self-inductance is $\dfrac L2$. What happens to the energy stored in its magnetic field?",
  ["It becomes 2 times as large", "It becomes half as large", "It stays the same", "It becomes 4 times as large"],
  r"With no resistance the induced emf must be zero, so the flux linkage $LI$ cannot change. The current becomes $2I$. The energy is $\dfrac12\cdot\dfrac L2(2I)^2=LI^2$, twice the old value $\dfrac12LI^2$. The extra energy comes from the work done on the coil.",
  num(.5 * .5 * _i2 ** 2 / (.5 * 1 * 1), 2, 1 / 2, 1, 4), covers="2026-11")
_wall = cross((-1, 0, 0), (0, 0, -1))[1]
_spin = 1 if _wall > 0 else -1
_adds = _spin == -1
q("12-06.5", 2, "A flexible metal ring lies in the plane of the page in a uniform magnetic field directed into the page. The ring is steadily squeezed so that it stays circular while its radius gets smaller. Which statement about the induced current is correct?",
  ["It is clockwise and adds to the field inside the ring", "It is anticlockwise and reduces the field inside the ring", "It is clockwise and reduces the field inside the ring", "It is anticlockwise and adds to the field inside the ring"],
  "The flux into the page is falling because the area is falling. By Lenz's law the induced current opposes this fall, so its own field inside the ring also points into the page. By the right-hand rule this needs a clockwise current.",
  only(_spin == -1 and _adds, _spin == 1 and not _adds, _spin == -1 and not _adds, _spin == 1 and _adds), covers="2025-11")
def _bulbs(t):
    """Bulb currents: one in series with an inductor, one in series with a capacitor (V = R = L = C = 1)."""
    y = solve(lambda s, y: [1 - y[0], 1 - y[1]], [0, 0], t) if t else [0, 0]
    return y[0], 1 - y[1]
_start, _late = _bulbs(0), _bulbs(20)
_glow = lambda p: tuple(x > .5 for x in p)
q("12-06.7", 2, "Two identical bulbs are connected in parallel branches across a battery. Bulb P has an ideal inductor of large inductance in series with it. Bulb Q has an uncharged capacitor of large capacitance in series with it. The switch is closed. Which bulbs glow just after closing the switch, and which glow after a very long time?",
  ["Q just after closing, P after a long time", "P just after closing, Q after a long time", "Both just after closing, P after a long time", "Q just after closing, both after a long time"],
  "An inductor opposes a sudden change of current, so at first there is no current in P. An uncharged capacitor has no voltage across it, so at first Q gets the full battery voltage. After a long time the current in the inductor is steady, so it has no voltage across it and P glows. The capacitor is then fully charged and stops the current in Q.",
  only(*((_glow(_start), _glow(_late)) == g for g in (((False, True), (True, False)), ((True, False), (False, True)), ((True, True), (True, False)), ((False, True), (True, True))))), covers="2022-11")
n("12-06.6", 2, r"A metal rod of length $0.4\ \text{m}$ slides at a constant $5\ \text{m s}^{-1}$ on smooth parallel rails joined at one end by a $2\ \Omega$ resistor. A uniform magnetic field of $0.5\ \text{T}$ is perpendicular to the plane of the rails. The rod and rails have no resistance. What external force keeps the rod moving?", r"\text{N}",
  ["0.10", "0.20", "0.50", "0.25"], r"The emf is $Blv=0.5\times0.4\times5=1.0\ \text{V}$, so the current is $0.5\ \text{A}$. The magnetic force on the rod is $BIl=0.5\times0.5\times0.4=0.10\ \text{N}$, against the motion. An equal external force is needed.",
  (.5 * .4 * 5) ** 2 / 2 / 5)
n("12-06.6", 2, r"A metal rod of length $0.5\ \text{m}$ turns at $40\ \text{rad s}^{-1}$ about one end, in a plane perpendicular to a uniform magnetic field of $0.4\ \text{T}$. What is the emf between its ends?", r"\text{V}",
  [2, 4, 8, 1], r"Points on the rod move at speeds from $0$ to $\omega l$, so the average speed is $\dfrac{\omega l}2$. The emf is $\dfrac12B\omega l^2=\dfrac12\times0.4\times40\times0.25=2\ \text{V}$.",
  integral(lambda r: .4 * 40 * r, 0, .5))
# 7 Alternating Current
_im = lambda w, L=1.0, C=.5, R=1.0: (1 / (R + 1j * w * L) + 1j * w * C).imag
q("12-07.6", 3, r"A coil of inductance $L$ and resistance $R$ is connected in parallel with a capacitor $C$ across an ac source of angular frequency $\omega$. For which value of $\omega$ is the total current drawn from the source in phase with the source voltage?",
  [r"$\sqrt{\dfrac1{LC}-\dfrac{R^2}{L^2}}$", r"$\dfrac1{\sqrt{LC}}$", r"$\sqrt{\dfrac1{LC}+\dfrac{R^2}{L^2}}$", r"$\sqrt{\dfrac1{LC}-\dfrac{R^2}{4L^2}}$"],
  r"The current in the coil lags the voltage. Its out-of-phase part is $\dfrac V{Z}\cdot\dfrac{\omega L}{Z}$ with $Z^2=R^2+\omega^2L^2$. The capacitor current $V\omega C$ leads by $90^\circ$. They cancel when $\dfrac{\omega L}{R^2+\omega^2L^2}=\omega C$, so $R^2+\omega^2L^2=\dfrac LC$ and $\omega=\sqrt{\dfrac1{LC}-\dfrac{R^2}{L^2}}$.",
  num(root(_im, .5, 5), 1, sqrt(2), sqrt(3), sqrt(1.75)), covers="2024-10")
def _current(kind, w):
    """Current amplitude and phase lead for a voltage of amplitude 1 (R = L = C = 1)."""
    z = {"C": 1 / (1j * w), "L": 1j * w, "R": 1}.get(kind) or 1 + 1j * w
    return abs(1 / z), degrees(phase(1 / z))
_fits = lambda k: isclose(_current(k, 2)[0], 2 * _current(k, 1)[0]) and isclose(_current(k, 1)[1], 90)
q("12-07.5", 1, r"A sealed box contains one ideal circuit element or a simple combination. When an alternating voltage is applied to it, the current leads the voltage by $90^\circ$. When the frequency is doubled with the same voltage amplitude, the current amplitude also doubles. What is in the box?",
  ["A capacitor", "An inductor", "A resistor", "A resistor and an inductor in series"], r"In a capacitor the current leads the voltage by $90^\circ$, and $i_m=v_m\omega C$ is proportional to the frequency. In an inductor the current lags and falls as the frequency rises.",
  only(*map(_fits, ("C", "L", "R", "RL"))), covers="2022-11")
n("12-07.7", 2, r"A series circuit with $R=30\ \Omega$, $X_L=80\ \Omega$ and $X_C=40\ \Omega$ is connected to an ac supply of $100\ \text{V}$ (rms). What average power does it use?", r"\text{W}",
  [120, 200, 333, 160], r"$Z=\sqrt{30^2+(80-40)^2}=50\ \Omega$, so $I=2\ \text{A}$ (rms). Only the resistor uses power on average: $I^2R=4\times30=120\ \text{W}$.",
  (100 * (100 / (30 + 40j)).conjugate()).real)
n("12-07.6", 2, r"In a series LCR circuit connected to an ac source, the rms voltages across the resistor, the inductor and the capacitor are $80\ \text{V}$, $100\ \text{V}$ and $40\ \text{V}$. What is the rms voltage of the source?", r"\text{V}",
  [100, 220, 140, 134], r"The voltages across L and C are in opposite phase, so together they give $60\ \text{V}$. This is $90^\circ$ out of phase with the voltage across R. The source voltage is $\sqrt{80^2+60^2}=100\ \text{V}$. The voltages cannot simply be added.",
  sqrt(integral(lambda t: (80 * sin(t) + 100 * cos(t) - 40 * cos(t)) ** 2 * 2, 0, 2 * pi) / (2 * pi)))
n("12-07.8", 2, r"A transformer steps $2200\ \text{V}$ down to $220\ \text{V}$ and supplies $3960\ \text{W}$ to a workshop. Its efficiency is $90\%$. What is the current in its primary coil?", r"\text{A}",
  [2.0, 1.8, 18, 20], r"The input power is $\dfrac{3960}{0.9}=4400\ \text{W}$. The primary current is $\dfrac{4400}{2200}=2.0\ \text{A}$.",
  root(lambda i: 2200 * i * .9 - 3960, 0, 50))
n("12-07.2", 2, r"The current in a resistor is $i=3+4\sqrt2\sin\omega t$, in amperes. What is its rms value?", r"\text{A}",
  [5, 7, 4, 8.7], r"Average $i^2$ over a cycle: $9+24\sqrt2\sin\omega t+32\sin^2\omega t$ has mean $9+0+16=25$. The rms value is $\sqrt{25}=5\ \text{A}$.",
  sqrt(integral(lambda t: (3 + 4 * sqrt(2) * sin(t)) ** 2, 0, 2 * pi) / (2 * pi)))
_peak = lambda L, C: root(lambda w: w * L - 1 / (w * C), 1e-3, 1e3)
q("12-07.6", 1, r"A series LCR circuit has resonant frequency $f$. The inductance is made 2 times as large and the capacitance 8 times as large. What is the new resonant frequency?",
  [r"$\dfrac f4$", r"$\dfrac f{16}$", r"$4f$", r"$\dfrac f2$"], r"$f=\dfrac1{2\pi\sqrt{LC}}$. $LC$ becomes 16 times as large, so the frequency becomes $\dfrac f4$. The resistance does not affect it.",
  num(_peak(2, 8) / _peak(1, 1), 1 / 4, 1 / 16, 4, 1 / 2))
# 8 Electromagnetic Waves
_wave = lambda B: cross((0, 0, 60), B)[0] < 0 and norm(cross((0, 0, 1), B)) > 0 and isclose(norm(B), 60 / 3e8)
q("12-08.3", 2, r"The electric field of an electromagnetic wave in vacuum is $\vec E=60\cos(kx+\omega t)\,\hat k\ \text{V m}^{-1}$. What is its magnetic field, in tesla? (Take $c=3\times10^8\ \text{m s}^{-1}$.)",
  [r"$2\times10^{-7}\cos(kx+\omega t)\,\hat j$", r"$-2\times10^{-7}\cos(kx+\omega t)\,\hat j$", r"$2\times10^{-7}\cos(kx+\omega t)\,\hat i$", r"$1.8\times10^{10}\cos(kx+\omega t)\,\hat j$"],
  r"The phase $kx+\omega t$ means the wave travels along $-x$. $\vec E\times\vec B$ must point along $-\hat i$. As $\hat k\times\hat j=-\hat i$, $\vec B$ is along $+\hat j$ when $\vec E$ is along $+\hat k$. $B_0=\dfrac{E_0}c=\dfrac{60}{3\times10^8}=2\times10^{-7}\ \text{T}$.",
  only(_wave((0, 2e-7, 0)), _wave((0, -2e-7, 0)), _wave((2e-7, 0, 0)), _wave((0, 1.8e10, 0))), covers="2020-11")
n("12-08.2", 2, r"The voltage across a $2\ \mu\text{F}$ parallel plate capacitor is rising at $500\ \text{V s}^{-1}$. What is the displacement current between its plates?", r"\text{mA}",
  [1.0, 0.25, 0, 4.0], r"$i_d=\epsilon_0\dfrac{d\Phi_E}{dt}=C\dfrac{dV}{dt}=2\times10^{-6}\times500=10^{-3}\ \text{A}=1.0\ \text{mA}$. It equals the conduction current in the wires, although no charge crosses the gap.",
  8.854e-12 * diff(lambda t: 500 * t / .001 * (2e-6 * .001 / 8.854e-12), 1) * 1e3)
n("12-08.3", 1, r"In an electromagnetic wave in vacuum, the electric field varies as $E=E_0\sin(kx-6\pi\times10^{8}\,t)$ in SI units. What is the wavelength? (Take $c=3\times10^8\ \text{m s}^{-1}$.)", r"\text{m}",
  [1.0, 2.0, 0.5, 6.3], r"$\omega=6\pi\times10^8\ \text{rad s}^{-1}$, so $f=\dfrac\omega{2\pi}=3\times10^8\ \text{Hz}$. $\lambda=\dfrac cf=1.0\ \text{m}$.",
  2 * pi / root(lambda k: 6 * pi * 1e8 / k - 3e8, .1, 100))
q("12-08.3", 1, "An electric charge oscillates to and fro at a steady frequency. What does it give out?",
  ["Electromagnetic waves of the same frequency", "Electromagnetic waves of twice the frequency", "Only a steady electric field", "Only a steady magnetic field"],
  "An oscillating charge is an accelerated charge, and accelerated charges radiate electromagnetic waves. The fields around it vary with the oscillation of the charge, so the waves have the same frequency.",
  "NCERT 12-08.3: of the electromagnetic wave naturally equals the")
_fm = lambda er, mr: 1 / sqrt(8.854e-12 * er * _mu0 * mr) * sqrt(8.854e-12 * _mu0)
q("12-08.3", 2, r"A transparent medium has relative permittivity $2.25$ and relative permeability $1$. A radio wave of wavelength $30\ \text{m}$ in vacuum enters this medium. What is its wavelength in the medium?",
  [r"$20\ \text{m}$", r"$45\ \text{m}$", r"$30\ \text{m}$", r"$13.3\ \text{m}$"], r"The speed in the medium is $\dfrac c{\sqrt{\mu_r\epsilon_r}}=\dfrac c{1.5}$. The frequency does not change, so the wavelength becomes $\dfrac{30}{1.5}=20\ \text{m}$.",
  num(30 * _fm(2.25, 1), 20, 45, 30, 13.3))
q("12-08.4", 1, "According to NCERT, why is food that contains water heated well in a microwave oven?",
  ["The frequency of the microwaves matches the resonant frequency of water molecules", "Microwaves have a higher frequency than visible light", "Microwaves are strongly absorbed by the walls of the oven, which heat the food", "Microwaves break up the nuclei of the hydrogen atoms in water"],
  "NCERT says the microwave frequency is chosen to match the resonant frequency of water molecules. Energy then passes well from the waves to the molecules, and their kinetic energy rises. Microwaves have a much lower frequency than visible light.",
  "NCERT 12-08.4: is selected to match the resonant frequency of water molecules so that")
# 9 Ray Optics and Optical Instruments
_guides = lambda index: all(cos(asin(sin(i * pi / 2000) / index)) * index >= 1 - 1e-9 for i in range(1001))
q("12-09.4", 3, r"Light enters the flat end face of a long straight transparent rod in air. The end face is at right angles to the length of the rod. What is the smallest refractive index of the rod for which light entering at any angle of incidence is totally reflected at the side surface?",
  [r"$\sqrt2$", r"$1.5$", r"$\dfrac2{\sqrt3}$", "$2$"], r"The worst case is an angle of incidence of nearly $90^\circ$. Then $\sin r=\dfrac1n$, and the ray meets the side at $90^\circ-r$. Total reflection needs $\sin(90^\circ-r)=\cos r\ge\dfrac1n$. So $1-\dfrac1{n^2}\ge\dfrac1{n^2}$, which gives $n\ge\sqrt2$.",
  num(next(i for i in range(10000, 30000) if _guides(i / 10000)) / 10000, sqrt(2), 1.5, 2 / sqrt(3), 2, tol=1e-3), covers="2020-5")
_K = root(lambda k: (1.5 - 1) * k - 1 / 20, 0, 1)
_fl = 1 / ((1.5 / 1.6 - 1) * _K)
q("12-09.5", 2, r"A thin biconvex glass lens of refractive index $1.5$ has focal length $20\ \text{cm}$ in air. It is placed in a clear liquid of refractive index $1.6$. How does it behave in the liquid?",
  [r"As a diverging lens of focal length $160\ \text{cm}$", r"As a converging lens of focal length $160\ \text{cm}$", r"As a diverging lens of focal length $20\ \text{cm}$", r"As a converging lens of focal length $80\ \text{cm}$"],
  r"In air, $\dfrac1{20}=(1.5-1)K$, where $K$ depends only on the curvatures, so $K=\dfrac1{10}$. In the liquid, $\dfrac1f=\left(\dfrac{1.5}{1.6}-1\right)\dfrac1{10}=-\dfrac1{160}$. The lens has a lower index than its surroundings, so it diverges light, and a real object in front of it gives a virtual image on the same side.",
  num(_fl, -160, 160, -20, 80), covers="2022-13")
_u = lambda m, f=1: root(lambda u: f / (f - u) - m, *((1.0001, 9) if m < 0 else (0, .9999)))
n("12-09.5", 2, r"An object in front of a convex lens forms an image 3 times its own size. When the object is moved $12\ \text{cm}$ along the axis, the image is again 3 times its size, but it is now on the same side of the lens as the object. What is the focal length of the lens?", r"\text{cm}",
  [18, 12, 9, 36], r"For a real image ($m=-3$) the object distance is $\dfrac{4f}3$. For a virtual image ($m=+3$) it is $\dfrac{2f}3$. The difference is $\dfrac{2f}3=12\ \text{cm}$, so $f=18\ \text{cm}$.",
  12 / (_u(-3) - _u(3)), covers="2023-3")
_r1 = asin(sin(pi / 3) / sqrt(3))
q("12-09.3", 2, r"A ray of light in air falls at an angle of incidence of $60^\circ$ on a glass slab with parallel faces. The slab is $3\ \text{cm}$ thick and has refractive index $\sqrt3$. By what distance is the emergent ray shifted sideways from the line of the incident ray?",
  [r"$\sqrt3\ \text{cm}$", r"$1.5\ \text{cm}$", r"$2\sqrt3\ \text{cm}$", r"$1\ \text{cm}$"], r"$\sin r=\dfrac{\sin60^\circ}{\sqrt3}=\dfrac12$, so $r=30^\circ$. The path in the glass is $\dfrac t{\cos r}=\dfrac3{\cos30^\circ}=2\sqrt3\ \text{cm}$. The shift is $2\sqrt3\sin(60^\circ-30^\circ)=\sqrt3\ \text{cm}$.",
  num(abs((3 * tan(_r1) - 3 * tan(pi / 3)) * cos(pi / 3)), sqrt(3), 1.5, 2 * sqrt(3), 1), covers="2024-14")
_s = sqrt(2) * sin(pi / 6)
n("12-09.6", 2, r"A glass prism with refracting angle $30^\circ$ and refractive index $\sqrt2$ stands in air. A plate of clear plastic with parallel faces and refractive index $1.8$ is fixed flat against its second face. A ray enters the first face of the prism at right angles to it. At what angle to the normal does the ray leave the plastic into the air?", r"^\circ",
  [45, 30, 23, 15], r"The ray is not bent at the first face, so it meets the second face at $30^\circ$ to the normal. For parallel layers $n\sin\theta$ stays the same in every layer. So $\sqrt2\sin30^\circ=1\times\sin e$ and $e=45^\circ$. The plastic plate shifts the ray but does not change its final direction.",
  degrees(asin(1.8 * sin(asin(_s / 1.8)))), covers="2025-12")
def _retrace(sep):
    """Paraxial ray at height 1, parallel to the axis: lens f=20, then concave mirror f=10 at `sep`, and back."""
    y, a = 1, -1 / 20
    y += a * sep
    a2 = a - y / 10
    return abs(a2 + a) < 1e-9
q("12-09.2", 3, r"A beam of light parallel to the principal axis falls on a convex lens of focal length $20\ \text{cm}$ and then on a concave mirror of focal length $10\ \text{cm}$ that faces the lens on the same axis. How far apart must the lens and mirror be for every ray to go back along its own path?",
  [r"$40\ \text{cm}$", r"$20\ \text{cm}$", r"$30\ \text{cm}$", r"$10\ \text{cm}$"], r"A ray goes back along its own path only if it hits the mirror along the normal, that is, along a line through the centre of curvature. The lens brings the beam to a point $20\ \text{cm}$ away. This point must be the mirror's centre of curvature, which is $2\times10=20\ \text{cm}$ from the mirror. The separation is $20+20=40\ \text{cm}$.",
  only(*map(_retrace, (40, 20, 30, 10))), covers="2026-12")
_fo, _fe = linear([[1, -20], [1, 1]], [0, 105])
n("12-09.7", 1, r"An astronomical telescope in normal adjustment (final image at infinity) has magnifying power 20 and a tube $105\ \text{cm}$ long. What is the focal length of its objective?", r"\text{cm}",
  [100, 105, 5, 85], r"$\dfrac{f_o}{f_e}=20$ and $f_o+f_e=105\ \text{cm}$. So $21f_e=105$, $f_e=5\ \text{cm}$ and $f_o=100\ \text{cm}$.", _fo)
n("12-09.4", 2, r"A small lamp is $8\ \text{cm}$ below the surface of a liquid of refractive index $\dfrac53$. What is the radius of the circle on the surface through which light comes out into the air?", r"\text{cm}",
  [6, 4.8, 8, 10.7], r"Light escapes only if it meets the surface at less than the critical angle $C$, where $\sin C=\dfrac35$. Then $\tan C=\dfrac34$, and the radius is $8\tan C=6\ \text{cm}$.",
  max(i / 1000 for i in range(20000) if 5 / 3 * (i / 1000) / norm((i / 1000, 8)) <= 1), tol=1e-3)
# 10 Wave Optics
_int = lambda path: abs(1 + rect(1, 2 * pi * path)) ** 2
q("12-10.5", 2, r"In a Young's double slit experiment with light of wavelength $\lambda$, the path difference is $\dfrac\lambda4$ at a point P on the screen and $\dfrac\lambda3$ at a point Q. What is the ratio of the intensity at P to the intensity at Q?",
  ["$2:1$", "$4:3$", "$3:4$", r"$\sqrt2:1$"], r"$I=I_{max}\cos^2\dfrac\phi2$ with $\phi=\dfrac{2\pi}\lambda\times$ path difference. At P, $\phi=90^\circ$ and $I=\dfrac12I_{max}$. At Q, $\phi=120^\circ$ and $I=\dfrac14I_{max}$. The ratio is $2:1$.",
  num(_int(1 / 4) / _int(1 / 3), 2, 4 / 3, 3 / 4, sqrt(2)), covers="2021-12")
def _polaroids(*axes):
    """Unpolarised light: average over many starting directions, following the field through each sheet."""
    total = 0
    for i in range(360):
        amp, at = 1, radians(i)
        for deg in axes:
            amp, at = amp * cos(radians(deg) - at), radians(deg)
        total += amp ** 2
    return total / 360
q("12-10.7", 2, r"Unpolarised light of intensity $I_0$ passes through three polaroids in a row. The pass-axis of the second is at $30^\circ$ to that of the first, and the pass-axis of the third is at $90^\circ$ to that of the first. What intensity comes out?",
  [r"$\dfrac{3I_0}{32}$", r"$\dfrac{3I_0}{16}$", "$0$", r"$\dfrac{3I_0}8$"], r"The first polaroid passes $\dfrac{I_0}2$. The second passes a fraction $\cos^230^\circ=\dfrac34$. The third is at $60^\circ$ to the second, so it passes $\cos^260^\circ=\dfrac14$. The result is $\dfrac{I_0}2\times\dfrac34\times\dfrac14=\dfrac{3I_0}{32}$. The middle polaroid turns the direction of polarisation, so the result is not zero.",
  num(_polaroids(0, 30, 90), 3 / 32, 3 / 16, 0, 3 / 8), covers="2025-13")
def _fringe(lam, d, D):
    """Position of the first bright fringe from the exact path difference."""
    return root(lambda y: norm((D, y + d / 2)) - norm((D, y - d / 2)) - lam, 0, .1)
n("12-10.5", 1, r"In a double slit experiment in air, neighbouring bright fringes are $0.40\ \text{mm}$ apart. The whole apparatus is put in water of refractive index $\dfrac43$. What is the fringe spacing now?", r"\text{mm}",
  ["0.30", "0.40", "0.53", "0.23"], r"The wavelength in water is $\dfrac\lambda n$. The fringe spacing $\beta=\dfrac{\lambda D}d$ is reduced in the same ratio: $0.40\times\dfrac34=0.30\ \text{mm}$.",
  .4 * _fringe(450e-9, 1e-3, 1) / _fringe(600e-9, 1e-3, 1), tol=1e-3)
_both = next(m for m in range(1, 50) if m * 600 % 450 == 0)
n("12-10.5", 2, r"Light containing the two wavelengths $450\ \text{nm}$ and $600\ \text{nm}$ falls on two slits $0.6\ \text{mm}$ apart. The screen is $1.0\ \text{m}$ away. What is the least distance from the central bright fringe at which bright fringes of the two wavelengths fall at the same place?", r"\text{mm}",
  [3.0, 1.0, 0.75, 12], r"We need $n_1\times450=n_2\times600$. The smallest whole numbers are $n_1=4$ and $n_2=3$. The distance is $\dfrac{3\lambda D}d=\dfrac{3\times600\times10^{-9}\times1.0}{0.6\times10^{-3}}=3.0\ \text{mm}$.",
  _both * _fringe(600e-9, .6e-3, 1) * 1e3, tol=1e-3)
q("12-10.4", 2, r"Two coherent light waves with intensities in the ratio $9:1$ interfere. What is the ratio of the greatest intensity to the least intensity in the pattern?",
  ["$4:1$", "$9:1$", "$2:1$", "$5:4$"], r"The amplitudes are in the ratio $3:1$. The greatest amplitude is $3+1=4$ and the least is $3-1=2$. Intensity is proportional to amplitude squared: $16:4=4:1$.",
  num((lambda s: max(s) / min(s))([abs(3 + rect(1, i * pi / 500)) ** 2 for i in range(1000)]), 4, 9, 2, 5 / 4))
_slit = lambda sinus, width: abs(sum(rect(1, 2 * pi * width * (i + .5) / 400 * sinus) for i in range(400)))
_dark = lambda width: min((i / 1e6 for i in range(1500, 4500, 2)), key=lambda s: _slit(s, width / 600e-9))
n("12-10.6", 2, r"Light of wavelength $600\ \text{nm}$ falls normally on a single slit $0.2\ \text{mm}$ wide. A screen is $1.0\ \text{m}$ away. What is the width of the central bright band, measured between the first dark lines on its two sides?", r"\text{mm}",
  [6.0, 3.0, 1.5, 12], r"The first dark lines are at $\sin\theta\approx\theta=\dfrac\lambda a=\dfrac{600\times10^{-9}}{0.2\times10^{-3}}=3\times10^{-3}\ \text{rad}$ on each side. The full width is $2\times3\times10^{-3}\times1.0\ \text{m}=6.0\ \text{mm}$.",
  2 * _dark(.2e-3) * 1e3, tol=1e-3)
q("12-10.3", 2, r"A plane wavefront travels from medium 1 into medium 2. The angle of incidence is $45^\circ$ and the angle of refraction is $30^\circ$. The speed of light in medium 1 is $v$. What is it in medium 2?",
  [r"$\dfrac v{\sqrt2}$", r"$\sqrt2\,v$", r"$\dfrac v2$", r"$\dfrac{2v}3$"], r"While one end of the wavefront travels $v\tau$ in medium 1, the other end travels $v_2\tau$ in medium 2. This gives $\dfrac{\sin i}{\sin r}=\dfrac v{v_2}$. So $v_2=v\dfrac{\sin30^\circ}{\sin45^\circ}=\dfrac v{\sqrt2}$.",
  num(root(lambda w: asin(min(1, w * sin(pi / 4))) - pi / 6, .1, 1.4), 1 / sqrt(2), sqrt(2), 1 / 2, 2 / 3))
# 11 Dual Nature of Radiation and Matter
q("12-11.6", 1, r"Light of wavelength $400\ \text{nm}$ falls on a metal of work function $2.0\ \text{eV}$. What is the stopping potential? (Take $hc=1240\ \text{eV nm}$.)",
  [r"$1.1\ \text{V}$", r"$2.0\ \text{V}$", r"$3.1\ \text{V}$", r"$5.1\ \text{V}$"],
  r"Photon energy $=1240/400=3.1\ \text{eV}$. $K_{max}=3.1-2.0=1.1\ \text{eV}$, so the stopping potential is $1.1\ \text{V}$.",
  num(root(lambda V: 1240 / (2 + V) - 400, 0, 9), 1.1, 2, 3.1, 5.1))
_h, _c, _qe, _me = 6.626e-34, 2.998e8, 1.602e-19, 9.109e-31
q("12-11.7", 2, r"Two beams of light, of wavelengths $400\ \text{nm}$ and $600\ \text{nm}$, carry equal power. Both can eject electrons from a metal, and the same fraction of photons ejects electrons in each case. What is the ratio of the saturation current with the $400\ \text{nm}$ beam to that with the $600\ \text{nm}$ beam?",
  ["$2:3$", "$3:2$", "$1:1$", "$4:9$"], r"The saturation current is proportional to the number of photons arriving per second, $\dfrac P{hc/\lambda}\propto\lambda$. The $400\ \text{nm}$ photons carry more energy each, so there are fewer of them for the same power: $400:600=2:3$.",
  num((1 / (_h * _c / 400e-9)) / (1 / (_h * _c / 600e-9)), 2 / 3, 3 / 2, 1, 4 / 9), covers="2020-13")
_deb = lambda ev, mass=_me: _h / sqrt(2 * mass * ev * _qe)
q("12-11.8", 2, r"A metal has work function $\phi_0$. With photons of energy $2\phi_0$, the fastest photoelectrons have de Broglie wavelength $\lambda$. What is the de Broglie wavelength of the fastest photoelectrons if the photon energy is $5\phi_0$?",
  [r"$\dfrac\lambda2$", r"$\dfrac{2\lambda}5$", r"$\dfrac\lambda4$", r"$\sqrt{\dfrac25}\,\lambda$"], r"The greatest kinetic energies are $2\phi_0-\phi_0=\phi_0$ and $5\phi_0-\phi_0=4\phi_0$. $\lambda=\dfrac h{\sqrt{2mK}}$, so 4 times the kinetic energy gives half the wavelength.",
  num(_deb(5 * 2.2 - 2.2) / _deb(2 * 2.2 - 2.2), 1 / 2, 2 / 5, 1 / 4, sqrt(2 / 5)), covers="2021-10")
q("12-11.4", 2, "The graph shows how the photoelectric current from one metal plate depends on the collector potential for three beams of light, 1, 2 and 3. Curves 1 and 2 start from the same point on the potential axis. Which statement is correct?",
  ["Beams 1 and 2 have the same frequency, and beam 3 has a higher frequency", "Beams 1 and 2 have the same intensity, and beam 3 has a higher frequency", "Beams 1 and 2 have the same frequency, and beam 3 has a lower frequency", "Beams 2 and 3 have the same frequency, and beam 1 has a higher intensity than beam 2"],
  "The stopping potential depends only on the frequency of the light. Beams 1 and 2 have the same stopping potential, so they have the same frequency. Beam 1 gives a larger saturation current, so it is more intense than beam 2. Beam 3 needs a larger stopping potential, so its frequency is higher.",
  "NCERT 12-11.4: stopping potential is independent of its intensity", covers="2022-15",
  figure=("img/phy-photocurrent.svg", "Photoelectric current against collector potential. Curves 1 and 2 both start at the same negative potential, and curve 1 levels off at a higher current than curve 2. Curve 3 starts at a more negative potential and levels off between them"))
_phi, _hc = linear([[-1, 1], [-1, .5]], [3, 1])
q("12-11.6", 2, r"Light of wavelength $\lambda$ falls on a metal and the stopping potential is $3V_0$. With light of wavelength $2\lambda$ the stopping potential is $V_0$. What is the threshold wavelength of the metal?",
  [r"$4\lambda$", r"$3\lambda$", r"$6\lambda$", r"$\dfrac{8\lambda}3$"], r"$\dfrac{hc}\lambda=\phi_0+3eV_0$ and $\dfrac{hc}{2\lambda}=\phi_0+eV_0$. Subtracting twice the second from the first gives $0=-\phi_0+eV_0$, so $\phi_0=eV_0$. Then $\dfrac{hc}\lambda=4eV_0=4\phi_0$, and the threshold wavelength is $\dfrac{hc}{\phi_0}=4\lambda$.",
  num(_hc / _phi, 4, 3, 6, 8 / 3), covers="2024-15")
q("12-11.8", 2, "A proton and an alpha particle are accelerated from rest through the same potential difference. What is the ratio of the de Broglie wavelength of the proton to that of the alpha particle? (Take the mass of an alpha particle as 4 times the proton mass.)",
  [r"$2\sqrt2$", "$2$", "$8$", r"$\dfrac1{2\sqrt2}$"], r"$\lambda=\dfrac h{\sqrt{2mqV}}\propto\dfrac1{\sqrt{mq}}$. For the alpha particle $mq$ is $4\times2=8$ times as large. The ratio is $\sqrt8=2\sqrt2$.",
  num(_deb(100, 1.67e-27) / _deb(200, 4 * 1.67e-27), 2 * sqrt(2), 2, 8, 1 / (2 * sqrt(2))), covers="2025-15")
n("12-11.8", 3, r"A photon and an electron both have a wavelength of $1.24\ \text{nm}$. The photon's energy is $1000\ \text{eV}$. What is the approximate kinetic energy of the electron? (Rest energy of the electron $mc^2=0.51\ \text{MeV}$.)", r"\text{eV}",
  [0.98, 1000, 31, 0.031], r"Equal wavelengths mean equal momenta: $p=\dfrac h\lambda=\dfrac{E}{c}$, so $pc=1000\ \text{eV}$. The electron is slow, so $K=\dfrac{p^2}{2m}=\dfrac{(pc)^2}{2mc^2}=\dfrac{10^6}{1.02\times10^6}\approx0.98\ \text{eV}$. The photon has about 1000 times as much energy.",
  (_h / 1.24e-9) ** 2 / (2 * _me) / _qe, tol=.01, covers="2026-13")
_ki = (sin(pi / 3), -cos(pi / 3))
_kr = (sin(pi / 3), cos(pi / 3))
q("12-11.7", 2, r"A narrow laser beam of power $P$ falls on a perfectly reflecting mirror at an angle of incidence of $60^\circ$. What force does the beam exert on the mirror? ($c$ is the speed of light.)",
  [r"$\dfrac Pc$", r"$\dfrac{2P}c$", r"$\dfrac{\sqrt3P}c$", r"$\dfrac P{2c}$"], r"The photons bring momentum $\dfrac Pc$ each second. Only the component along the normal is reversed, so the momentum given to the mirror each second is $\dfrac{2P}c\cos60^\circ=\dfrac Pc$.",
  num(norm([a - b for a, b in zip(_ki, _kr)]), 1, 2, sqrt(3), 1 / 2), covers="2026-14")
# 12 Atoms
_n = root(lambda k: 1 / (137 * k) - 1 / 411, .5, 50)
q("12-12.4", 2, r"In the Bohr model, the electron in the first orbit of hydrogen has speed $\dfrac c{137}$, and the ground-state energy is $-13.6\ \text{eV}$. In a certain orbit its speed is $\dfrac c{411}$. How much energy is needed to remove the electron from this orbit?",
  [r"$1.51\ \text{eV}$", r"$4.53\ \text{eV}$", r"$3.40\ \text{eV}$", r"$12.1\ \text{eV}$"], r"The speed is $v_n=\dfrac{v_1}n$, so $n=\dfrac{411}{137}=3$. The energy of the orbit is $-\dfrac{13.6}{9}=-1.51\ \text{eV}$, so $1.51\ \text{eV}$ must be supplied.",
  num(.5 * .511e6 / 411 ** 2, 1.51, 4.53, 3.4, 12.1, tol=.01), covers="2020-12")
def _bohr(k, Z):
    """Radius where Coulomb attraction gives angular momentum k (in units of hbar, a0 = 1)."""
    return root(lambda r: sqrt(Z * r) - k, 1e-6, 1e3)
n("12-12.4", 2, r"In the Bohr model, which orbit of the ion $\text{Be}^{3+}$ (atomic number 4, one electron) has the same radius as the first orbit of the hydrogen atom? Give its principal quantum number.", "",
  [2, 4, 1, 3], r"$r_n=\dfrac{n^2a_0}Z$. With $Z=4$, $\dfrac{n^2}4=1$ gives $n=2$. The stronger pull of the nucleus shrinks every orbit by a factor of 4.",
  next(k for k in range(1, 20) if isclose(_bohr(k, 4), _bohr(1, 1), rel_tol=1e-6)), covers="2023-14")
_up = next(k for k in range(2, 20) if abs(13.6 * (1 - 1 / k ** 2) - 12.75) < .01)
n("12-12.5", 2, r"Hydrogen atoms in the ground state (energy $-13.6\ \text{eV}$) absorb photons of energy $12.75\ \text{eV}$. How many different wavelengths can then appear in the light they give out as they return to the ground state?", "",
  [6, 3, 4, 10], r"The new energy is $-13.6+12.75=-0.85\ \text{eV}=-\dfrac{13.6}{16}$, so $n=4$. From level 4, the possible jumps are $4\to3$, $4\to2$, $4\to1$, $3\to2$, $3\to1$ and $2\to1$: 6 wavelengths.",
  len({round(1 / a ** 2 - 1 / b ** 2, 9) for b in range(2, _up + 1) for a in range(1, b)}), covers="2025-14")
n("12-12.2", 2, r"An alpha particle of kinetic energy $7.9\ \text{MeV}$ moves straight towards the centre of a gold nucleus ($Z=79$), which stays at rest. How close does it get to the centre of the nucleus? (Take $\dfrac{e^2}{4\pi\epsilon_0}=1.44\ \text{MeV fm}$.)", r"\text{fm}",
  [28.8, 14.4, 57.6, 7.2], r"At the closest point all the kinetic energy has become electrostatic potential energy: $K=\dfrac{2Ze^2}{4\pi\epsilon_0d}$. $d=\dfrac{2\times79\times1.44}{7.9}=28.8\ \text{fm}$.",
  until(lambda t, y: [y[1], 2 * 79 * 1.44 / y[0] ** 2], [1e3, -sqrt(2 * (7.9 - 2 * 79 * 1.44 / 1e3))], lambda t, y: y[1] > 0, h=.1)[1][0], tol=1e-3)
q("12-12.5", 1, "For the hydrogen atom, what is the ratio of the longest wavelength of the Lyman series to the longest wavelength of the Balmer series?",
  [r"$\dfrac5{27}$", r"$\dfrac14$", r"$\dfrac{27}5$", r"$\dfrac49$"], r"The longest wavelength comes from the smallest energy jump. Lyman: $2\to1$, energy $\propto1-\dfrac14=\dfrac34$. Balmer: $3\to2$, energy $\propto\dfrac14-\dfrac19=\dfrac5{36}$. $\lambda\propto\dfrac1E$, so the ratio is $\dfrac{5/36}{3/4}=\dfrac5{27}$.",
  num(max(1 / (1 - 1 / k ** 2) for k in range(2, 50)) / max(1 / (1 / 4 - 1 / k ** 2) for k in range(3, 50)), 5 / 27, 1 / 4, 27 / 5, 4 / 9))
_tb = lambda k: 2 * pi * _bohr(k, 1) / sqrt(1 / _bohr(k, 1))
n("12-12.4", 2, r"In the Bohr model of hydrogen, how many times as long does the electron take to go once round the second orbit as to go once round the first orbit?", "",
  [8, 4, 2, 16], r"$r_n\propto n^2$ and $v_n\propto\dfrac1n$, so the period $\dfrac{2\pi r_n}{v_n}\propto n^3$. For $n=2$ it is $2^3=8$ times as long.",
  _tb(2) / _tb(1))
q("12-12.6", 2, r"The first Bohr orbit of hydrogen has radius $a_0$. What is the de Broglie wavelength of the electron in the third orbit?",
  [r"$6\pi a_0$", r"$2\pi a_0$", r"$18\pi a_0$", r"$3\pi a_0$"], r"The third orbit has radius $9a_0$, and its circumference holds exactly 3 de Broglie wavelengths: $3\lambda=2\pi(9a_0)$, so $\lambda=6\pi a_0$.",
  num(2 * pi / sqrt(1 / _bohr(3, 1)), 6 * pi, 2 * pi, 18 * pi, 3 * pi))
# 13 Nuclei
_decay = lambda t, half: solve(lambda s, y: [-log(2) / half * y[0]], [1], t, 500)[0]
_half = root(lambda T: _decay(30, T) - 1 / 8, 1, 40)
n("12-13.6", 2, r"In a radioactive sample, the number of nuclei that have not decayed halves in equal intervals of time. After $30$ days, $\dfrac18$ of the original nuclei are left. How long after the start will $\dfrac1{32}$ of them be left?", r"\text{days}",
  [50, 120, 40, 60], r"$\dfrac18=\left(\dfrac12\right)^3$, so three halvings take 30 days and each takes 10 days. $\dfrac1{32}=\left(\dfrac12\right)^5$ needs five halvings: $50$ days.",
  root(lambda t: _decay(t, _half) - 1 / 32, 1, 200), tol=1e-3, covers="2021-8")
n("12-13.7", 2, r"A nuclear reactor produces heat at a rate of $32\ \text{MW}$. Each fission of $\ce{^{235}U}$ releases $200\ \text{MeV}$. About how much $\ce{^{235}U}$ undergoes fission in one day? (Take $1\ \text{eV}=1.6\times10^{-19}\ \text{J}$ and $N_A=6.0\times10^{23}\ \text{mol}^{-1}$.)", r"\text{g}",
  [34, 1.4, 0.14, 340], r"One fission gives $200\times10^6\times1.6\times10^{-19}=3.2\times10^{-11}\ \text{J}$, so there are $\dfrac{3.2\times10^7}{3.2\times10^{-11}}=10^{18}$ fissions per second. In a day ($86400\ \text{s}$) this is $8.6\times10^{22}$ nuclei. The mass is $\dfrac{8.6\times10^{22}}{6.0\times10^{23}}\times235\approx34\ \text{g}$.",
  32e6 * 86400 / (6e23 / 235 * 200e6 * 1.6e-19), tol=.02, covers="2022-10")
n("12-13.4", 2, r"The binding energy per nucleon is $1.1\ \text{MeV}$ for deuterium $\ce{^2_1H}$ and $7.1\ \text{MeV}$ for helium $\ce{^4_2He}$. How much energy is released when two deuterium nuclei join to form one helium nucleus?", r"\text{MeV}",
  [24.0, 6.0, 26.2, 28.4], r"The total binding energy of the helium nucleus is $4\times7.1=28.4\ \text{MeV}$. The two deuterium nuclei have $2\times(2\times1.1)=4.4\ \text{MeV}$ in all. The increase, $24.0\ \text{MeV}$, is released.",
  (lambda p, nn: 2 * (p + nn - 2 * 1.1) - (2 * p + 2 * nn - 4 * 7.1))(938.272, 939.565), tol=1e-4, covers="2024-13")
n("12-13.3", 1, r"The radius of the $\ce{^{27}_{13}Al}$ nucleus is $3.6\ \text{fm}$. What is the mass number of a nucleus whose radius is $6.0\ \text{fm}$?", "",
  [125, 45, 75, 216], r"$R=R_0A^{1/3}$, so $\left(\dfrac{A}{27}\right)^{1/3}=\dfrac{6.0}{3.6}=\dfrac53$. Then $A=27\times\dfrac{125}{27}=125$.",
  root(lambda A: 3.6 / 27 ** (1 / 3) * A ** (1 / 3) - 6, 1, 300), covers="2026-15")
n("12-13.7", 1, r"A nucleus with mass number $240$ and binding energy $7.6\ \text{MeV}$ per nucleon splits into two equal fragments, each with binding energy $8.5\ \text{MeV}$ per nucleon. How much energy is released?", r"\text{MeV}",
  [216, 108, 0.9, 1824], r"All $240$ nucleons become more tightly bound, each by $8.5-7.6=0.9\ \text{MeV}$. The energy released is $240\times0.9=216\ \text{MeV}$.",
  sum(8.5 for _ in range(2) for _ in range(120)) - sum(7.6 for _ in range(240)))
q("12-13.5", 1, "Two nucleons are the same small distance apart inside a nucleus. How do the nuclear forces compare for a neutron-neutron pair, a proton-neutron pair and a proton-proton pair?",
  ["They are nearly equal for all three pairs", "It is strongest for the proton-neutron pair, because of the charge", "It is zero for the neutron-neutron pair", "It is repulsive for the proton-proton pair and attractive for the others"],
  "The nuclear force does not depend on electric charge, so it is approximately the same for all three pairs. Two protons also repel each other by the Coulomb force, but that is a separate and much weaker force.",
  "NCERT 12-13.5: The nuclear force between neutron-neutron, proton-neutron and")
_ab = [(a, b) for a in range(20) for b in range(20) if 238 - 4 * a == 206 and 92 - 2 * a + b == 82]
q("12-13.6", 2, r"In a series of decays, $\ce{^{238}_{92}U}$ changes into $\ce{^{206}_{82}Pb}$, giving out only alpha particles, electrons and gamma rays (and neutrinos). How many alpha particles and electrons are given out for each uranium nucleus?",
  ["8 alpha particles and 6 electrons", "8 alpha particles and 10 electrons", "6 alpha particles and 8 electrons", "8 alpha particles and 16 electrons"],
  r"Only alpha decay changes the mass number: $\dfrac{238-206}4=8$ alpha particles. These alone would lower the atomic number by 16, to 76. Each electron given out raises it by 1, and $82-76=6$, so there are 6 electrons.",
  only(*(_ab == [p] for p in ((8, 6), (8, 10), (6, 8), (8, 16)))))
# 14 Semiconductor Electronics
def _diodes(supply, branches, series):
    """Ideal diodes: branches are (resistance, forward?); returns the current in each branch."""
    parts = [("s", "x", 1 / series)] + [("x", "g", 1 / r) for r, forward in branches if forward]
    v = nodes(parts, {"s": supply, "g": 0})["x"]
    return [v / r if forward else 0 for r, forward in branches]
n("12-14.6", 2, r"The diodes in the circuit are ideal: they have no resistance when forward biased and do not conduct when reverse biased. The battery has negligible internal resistance. What current does the battery supply?", r"\text{A}",
  [2.0, 2.7, 1.5, 6.0], r"The arrow of $D_1$ points along the current driven by the battery, so $D_1$ is forward biased and acts as a plain wire. $D_2$ is reversed, so its branch carries no current. The circuit is $2\ \Omega$ and $4\ \Omega$ in series: $I=\dfrac{12}{2+4}=2.0\ \text{A}$.",
  sum(_diodes(12, [(4, True), (6, False)], 2)), covers="2020-3",
  figure=("img/phy-two-diodes.svg", "A 12 V battery in series with a 2 ohm resistor feeds two parallel branches. In one branch diode D1, with its arrow pointing away from the positive terminal, is in series with 4 ohm. In the other branch diode D2, with its arrow pointing towards the positive terminal, is in series with 6 ohm"))
_y = lambda a, b: max([0] + [v for v in (a, b) if v > 0])
n("12-14.6", 2, r"In the circuit, each input A and B can be held at either $0\ \text{V}$ or $5\ \text{V}$, which gives four possible combinations. The diodes are ideal. For how many of these combinations is the output Y at $5\ \text{V}$?", "",
  [3, 1, 2, 4], r"If A or B (or both) is at $5\ \text{V}$, its diode is forward biased and joins Y to $5\ \text{V}$. A diode whose input is at $0\ \text{V}$ is then reverse biased and does no harm. Y is at $0\ \text{V}$ only when both inputs are at $0\ \text{V}$. So the answer is 3 of the 4 combinations.",
  sum(1 for a in (0, 5) for b in (0, 5) if _y(a, b) == 5), covers="2021-9",
  figure=("img/phy-diode-inputs.svg", "Input A and input B are each joined through a diode, with its arrow pointing towards the output, to a common point Y. A resistor R connects Y to ground at 0 V"))
n("12-14.4", 2, r"Pure silicon at a certain temperature has $1.5\times10^{16}$ electrons per $\text{m}^3$ in its conduction band. It is doped with indium (valency 3), and the hole concentration becomes $4.5\times10^{22}\ \text{m}^{-3}$. What is the electron concentration now?", r"\text{m}^{-3}",
  [r"5.0\times10^{9}", r"1.5\times10^{16}", r"3.0\times10^{6}", r"4.5\times10^{22}"], r"$n_en_h=n_i^2$. $n_e=\dfrac{(1.5\times10^{16})^2}{4.5\times10^{22}}=5.0\times10^9\ \text{m}^{-3}$. Trivalent doping makes holes the majority carriers and pushes the electron concentration below its value in pure silicon.",
  root(lambda x: log(x) + log(4.5e22) - 2 * log(1.5e16), 1, 1e20), covers="2023-8")
_hump = lambda w: sum(1 for i in range(10000) if w(i / 10000) > w((i - 1) / 10000) and w(i / 10000) >= w((i + 1) / 10000))
q("12-14.7", 1, r"The input of a rectifier is an ac supply of frequency $50\ \text{Hz}$. What are the frequencies of the output ripple for a half-wave rectifier and for a full-wave rectifier?",
  [r"$50\ \text{Hz}$ and $100\ \text{Hz}$", r"$25\ \text{Hz}$ and $50\ \text{Hz}$", r"$50\ \text{Hz}$ and $50\ \text{Hz}$", r"$100\ \text{Hz}$ and $200\ \text{Hz}$"],
  "A half-wave rectifier passes one half of each cycle, so its output has one pulse per cycle: 50 per second. A full-wave rectifier gives a pulse for both halves of each cycle: 100 per second.",
  only(*((50 * _hump(lambda t: max(0, sin(2 * pi * t + .1))), 50 * _hump(lambda t: abs(sin(2 * pi * t + .1)))) == p for p in ((50, 100), (25, 50), (50, 50), (100, 200)))))
n("12-14.6", 1, r"A silicon diode has a steady drop of $0.7\ \text{V}$ when it conducts. It is connected in forward bias, in series with a resistor, to a $5.0\ \text{V}$ battery. What resistance limits the current to $10\ \text{mA}$?", r"\Omega",
  [430, 500, 570, 70], r"The resistor has $5.0-0.7=4.3\ \text{V}$ across it. $R=\dfrac{4.3}{0.010}=430\ \Omega$.",
  root(lambda R: (5 - .7) / R - .01, 1, 1e4))
q("12-14.3", 2, r"The energy gap of germanium is $0.7\ \text{eV}$. Which of these wavelengths of light can lift an electron from its valence band to its conduction band? (Take $hc=1240\ \text{eV nm}$.)",
  [r"$1500\ \text{nm}$", r"$1900\ \text{nm}$", r"$2500\ \text{nm}$", r"$3500\ \text{nm}$"], r"The photon energy must be at least $0.7\ \text{eV}$, so $\lambda\le\dfrac{1240}{0.7}\approx1770\ \text{nm}$. Only $1500\ \text{nm}$ is short enough.",
  only(*(_h * _c / (x * 1e-9) >= .7 * _qe for x in (1500, 1900, 2500, 3500))))
q("12-14.6", 1, "A p-n junction diode is connected in reverse bias. Compared with the unbiased junction, what happens to its depletion region and its barrier height?",
  ["The depletion region gets wider and the barrier gets higher", "The depletion region gets narrower and the barrier gets lower", "The depletion region gets wider and the barrier gets lower", "The depletion region gets narrower and the barrier gets higher"],
  "In reverse bias the applied voltage acts in the same direction as the barrier potential, so the barrier becomes higher. Charge carriers are pulled away from the junction, so the depletion region becomes wider. Very little current flows.",
  "NCERT 12-14.6: and the depletion region widens due to the change in the electric field")


bank.load_more("physics")

if __name__ == "__main__":
    sys.exit(bank.main())
