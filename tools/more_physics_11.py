"""More Physics questions, Class 11: at least 3 for every topic. Rules: tools/question_bank.py."""
from itertools import product
from math import acos, asin, atan2, cos, degrees, e, exp, hypot, isclose, log, pi, radians, sin, sqrt, tan

from question_bank import num, only

MS, MS2 = r"\text{m s}^{-1}", r"\text{m s}^{-2}"
G10 = r"(Take $g=10\ \text{m s}^{-2}$.)"
R = 8.31


def value(text):
    return float(str(text).replace(r"\times10^{", "e").replace("}", ""))


def integral(f, a, b, steps=4000):
    h = (b - a) / steps
    return sum(f(a + (i + .5) * h) for i in range(steps)) * h


def diff(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def root(f, a, b):
    """Bisection for a sign change of f between a and b."""
    up = f(a) > 0
    for _ in range(80):
        m = (a + b) / 2
        if (f(m) > 0) == up:
            a = m
        else:
            b = m
    return (a + b) / 2


def run(acc, x, v, stop, h=1e-4):
    """Motion on a line with acceleration acc(t, x, v) until stop(t, x, v); returns t, x, v (midpoint method)."""
    t = 0
    while not stop(t, x, v):
        a = acc(t, x, v)
        xm, vm = x + h / 2 * v, v + h / 2 * a
        x, v, t = x + h * vm, v + h * acc(t + h / 2, xm, vm), t + h
    return t, x, v


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


class Dim(tuple):
    """Powers of (mass, length, time, current)."""
    def __mul__(self, o):
        return Dim(a + b for a, b in zip(self, o))

    def __truediv__(self, o):
        return Dim(a - b for a, b in zip(self, o))

    def __pow__(self, k):
        return Dim(a * k for a in self)


KG, M, S, A = (Dim(int(i == j) for j in range(4)) for i in range(4))
FORCE = KG * M / S ** 2
JOULE = FORCE * M


def add(q):
    def n(section, difficulty, stem, unit, options, solution, computed, tol=1e-5):
        """A question whose options are numbers with one unit; the first must match `computed`."""
        tail = rf"\ {unit}" if unit else ""
        q(section, difficulty, stem, [f"${o}{tail}$" for o in options], solution, num(computed, *map(value, options), tol=tol))

    # ------------------------------------------------------------ 1 Units and Measurements
    n("11-01.2", 2, r"A small patch on the surface of a sphere of radius $10\ \text{cm}$ has an area of $4\ \text{cm}^2$. What solid angle does the patch make at the centre of the sphere?", r"\text{sr}",
      [0.04, 0.4, 0.16, 0.0032], r"A solid angle is the area of the patch divided by the square of the radius: $\dfrac{4}{10^2}=0.04\ \text{sr}$. The steradian has no dimensions, because it is an area divided by an area.",
      (4 / (4 * pi * 10 ** 2)) * 4 * pi)
    base = {"metre", "kilogram", "second", "ampere", "kelvin", "mole", "candela"}
    sets = ("ampere, kelvin, mole", "coulomb, kelvin, mole", "ampere, newton, candela", "volt, metre, second")
    q("11-01.2", 1, "Which list contains only base units of the SI?", list(sets),
      "The SI has seven base units: metre, kilogram, second, ampere, kelvin, mole and candela. The coulomb is an ampere second. The newton and the volt are also built from base units, so all three are derived units.",
      only(*(set(s.split(", ")) <= base for s in sets)))
    volt = JOULE / (A * S)
    q("11-01.2", 2, "Which combination of SI base units is equal to one volt?",
      [r"$\text{kg m}^2\,\text{s}^{-3}\,\text{A}^{-1}$", r"$\text{kg m}^2\,\text{s}^{-2}\,\text{A}^{-1}$", r"$\text{kg m}^2\,\text{s}^{-3}\,\text{A}^{-2}$", r"$\text{kg m}\,\text{s}^{-3}\,\text{A}^{-1}$"],
      r"A volt is a joule per coulomb. $1\ \text{J}=1\ \text{kg m}^2\,\text{s}^{-2}$ and $1\ \text{C}=1\ \text{A s}$. Dividing gives $\text{kg m}^2\,\text{s}^{-3}\,\text{A}^{-1}$.",
      only(*(volt == KG * M ** a * S ** b * A ** c for a, b, c in ((2, -3, -1), (2, -2, -1), (2, -3, -2), (1, -3, -1)))))
    q("11-01.3", 1, r"A pebble has a mass of $8.24\ \text{g}$ and a volume of $3.1\ \text{cm}^3$. How should its density be reported?",
      [r"$2.7\ \text{g cm}^{-3}$", r"$2.66\ \text{g cm}^{-3}$", r"$2.658\ \text{g cm}^{-3}$", r"$3\ \text{g cm}^{-3}$"],
      r"In a division, the result keeps as many significant figures as the least precise number. The volume has two, so $\dfrac{8.24}{3.1}=2.658\ldots$ is reported as $2.7\ \text{g cm}^{-3}$.",
      only(*(s == f"{8.24 / 3.1:.{min(len('824'), len('31'))}g}" for s in ("2.7", "2.66", "2.658", "3"))))
    torque, power = M * FORCE, JOULE / S
    q("11-01.4", 2, "Which pair of quantities does NOT have the same dimensions?",
      ["Power and torque", "Impulse and momentum", "Pressure and energy per unit volume", "Work and torque"],
      r"Power is energy per unit time, $[ML^2T^{-3}]$. Torque is force times distance, $[ML^2T^{-2}]$, the same as work. Impulse equals a change of momentum. Energy per unit volume is $\dfrac{[ML^2T^{-2}]}{[L^3]}=[ML^{-1}T^{-2}]$, the same as pressure.",
      only(power != torque, FORCE * S != KG * M / S, FORCE / M ** 2 != JOULE / M ** 3, JOULE != torque))
    q("11-01.4", 2, "For which of these quantities is the dimension in mass equal to zero?",
      ["Gravitational potential (potential energy per unit mass)", "Universal gravitational constant $G$", "Surface tension (force per unit length)", "Moment of inertia"],
      r"Energy per unit mass is $\dfrac{[ML^2T^{-2}]}{[M]}=[L^2T^{-2}]$, with no mass in it. $G$ is $[M^{-1}L^3T^{-2}]$, surface tension is $[MT^{-2}]$ and moment of inertia is $[ML^2]$.",
      only(*(d[0] == 0 for d in (JOULE / KG, FORCE * M ** 2 / KG ** 2, FORCE / M, KG * M ** 2))))
    eta = FORCE / (M * M / S)
    q("11-01.4", 2, r"The drag force on a small ball of radius $r$ moving slowly at speed $v$ through a liquid is $F=6\pi\eta rv$. What are the dimensions of $\eta$ in mass, length and time respectively?",
      ["$1,\\ -1,\\ -1$", "$1,\\ 1,\\ -1$", "$1,\\ -1,\\ -2$", "$1,\\ 0,\\ -1$"],
      r"$6\pi$ is a pure number. $[\eta]=\dfrac{[MLT^{-2}]}{[L][LT^{-1}]}=[ML^{-1}T^{-1}]$, so the dimensions are $1$, $-1$ and $-1$.",
      only(*(eta == KG ** a * M ** b * S ** c for a, b, c in ((1, -1, -1), (1, 1, -1), (1, -1, -2), (1, 0, -1)))))
    q("11-01.5", 2, r"For one mole of a real gas, the pressure $P$, volume $V$ and temperature $T$ are related by $\left(P+\dfrac{a}{V^2}\right)(V-b)=RT$. What is the dimensional formula of $\dfrac ab$? (Treat the volume of one mole as a volume.)",
      ["$[ML^2T^{-2}]$", "$[ML^5T^{-2}]$", "$[ML^{-1}T^{-2}]$", "$[ML^8T^{-2}]$"],
      r"Only quantities with the same dimensions can be added. So $[a]=[P][V^2]=[ML^{-1}T^{-2}][L^6]=[ML^5T^{-2}]$ and $[b]=[L^3]$. Dividing gives $[ML^2T^{-2}]$, the dimensions of energy.",
      only(*(FORCE / M ** 2 * M ** 6 / M ** 3 == KG * M ** k / S ** 2 for k in (2, 5, -1, 8))))

    # ------------------------------------------------------------ 2 Motion in a Straight Line
    xx = lambda t: 8 * t - t * t
    n("11-02.2", 2, r"The position of a body on a straight line is $x=8t-t^2$, with $x$ in metres and $t$ in seconds. At what instant is its velocity equal to its average velocity between $t=1\ \text{s}$ and $t=4\ \text{s}$?", r"\text{s}",
      [2.5, 2, 3, 4], r"The average velocity is $\dfrac{x(4)-x(1)}{4-1}=\dfrac{16-7}{3}=3\ \text{m s}^{-1}$. The velocity at an instant is $\dfrac{dx}{dt}=8-2t$. This is 3 when $t=2.5\ \text{s}$.",
      root(lambda t: diff(xx, t) - (xx(4) - xx(1)) / 3, 1, 4))
    v = lambda t: -20 + 3 * t
    facts = (v(1) < 0, diff(v, 1) > 0)
    q("11-02.3", 1, "The positive x-direction points east. A car is moving west and its driver is braking, so the car is slowing down. What are the signs of its velocity and its acceleration?",
      ["Velocity negative, acceleration positive", "Velocity negative, acceleration negative", "Velocity positive, acceleration negative", "Velocity positive, acceleration positive"],
      r"Moving west means the velocity is negative, for example $-20\ \text{m s}^{-1}$. After braking it is, say, $-14\ \text{m s}^{-1}$. The change is $+6\ \text{m s}^{-1}$, so the acceleration is positive (towards the east). A body slows down when its acceleration is opposite to its velocity, whatever the signs.",
      only(facts == (True, True), facts == (True, False), facts == (False, False), facts == (False, True)))

    # ------------------------------------------------------------ 3 Motion in a Plane
    vectors = {"displacement", "acceleration", "momentum", "force", "velocity"}
    lists = ("displacement, momentum, force", "velocity, work, force", "acceleration, speed, momentum", "displacement, temperature, velocity")
    q("11-03.2", 1, "In which list is every quantity a vector?", [s.capitalize() for s in lists],
      "Displacement, momentum, force, velocity and acceleration all need a direction and add by the triangle law. Work, speed and temperature are scalars: a number with a unit describes them completely.",
      only(*(set(s.split(", ")) <= vectors for s in lists)))
    n("11-03.2", 1, r"A runner starts at a point on a circular track of radius $50\ \text{m}$ and runs three quarters of the way round it. What is the magnitude of her displacement, to the nearest metre?", r"\text{m}",
      [71, 236, 100, 150], r"Displacement is the straight line from the start to the finish. After three quarters of a circle, the radii to these two points are at right angles, so its magnitude is $\sqrt{50^2+50^2}\approx71\ \text{m}$. The path length is $\dfrac34\times2\pi\times50\approx236\ \text{m}$.",
      hypot(50 * cos(1.5 * pi) - 50, 50 * sin(1.5 * pi)), tol=5e-3)
    q("11-03.2", 1, "A displacement vector is drawn as an arrow on a sheet of paper. Which change gives an arrow that still represents an equal vector?",
      ["Sliding the arrow to another place without turning it", "Turning the arrow through $90^\\circ$ about its tail", "Exchanging the head and the tail", "Doubling the length of the arrow in the same direction"],
      "Two vectors are equal when they have the same magnitude and the same direction. Sliding an arrow parallel to itself changes neither. Turning it or exchanging its ends changes the direction, and stretching it changes the magnitude.",
      "NCERT 11-03.2: displacing a vector parallel to itself leaves the vector unchanged")
    q("11-03.3", 1, r"A velocity $\vec v$ is $4\ \text{m s}^{-1}$ towards the east. What is the vector $-1.5\,\vec v$?",
      [r"$6\ \text{m s}^{-1}$ towards the west", r"$6\ \text{m s}^{-1}$ towards the east", r"$2.5\ \text{m s}^{-1}$ towards the east", r"$5.5\ \text{m s}^{-1}$ towards the west"],
      r"Multiplying by a number multiplies the magnitude by its size: $1.5\times4=6\ \text{m s}^{-1}$. The minus sign reverses the direction, so the vector points west.",
      num(-1.5 * 4, -6, 6, 2.5, -5.5))
    q("11-03.3", 2, r"A constant velocity of $15\ \text{m s}^{-1}$ due north is multiplied by a time of $20\ \text{s}$. What does the product represent?",
      [r"A displacement of $300\ \text{m}$ due north", r"A distance of $300\ \text{m}$ with no direction", r"A velocity of $300\ \text{m s}^{-1}$ due north", r"An acceleration of $0.75\ \text{m s}^{-2}$ due north"],
      r"The multiplier of a vector may have its own dimensions. The product then has the product of the dimensions: $\text{m s}^{-1}\times\text{s}=\text{m}$. Time is a positive scalar, so the direction stays the same. The result is a displacement of $300\ \text{m}$ due north.",
      "NCERT 11-03.3: if we multiply a constant velocity vector")
    opts = ((-6, 8), (6, -8), (-3, 4), (-8, 6))
    good = lambda b: isclose(hypot(*b), 10) and isclose(dot((3, -4), b), -5 * hypot(*b))
    q("11-03.3", 2, r"$\vec A=3\hat i-4\hat j$. Which vector has magnitude 10 and points opposite to $\vec A$?",
      [r"$-6\hat i+8\hat j$", r"$6\hat i-8\hat j$", r"$-3\hat i+4\hat j$", r"$-8\hat i+6\hat j$"],
      r"$|\vec A|=\sqrt{3^2+4^2}=5$. To get magnitude 10 in the opposite direction, multiply $\vec A$ by $-2$: $-6\hat i+8\hat j$. The vector $-8\hat i+6\hat j$ has magnitude 10 but a different direction.",
      only(*map(good, opts)))
    span = [abs(5 + 9 * complex(cos(t), sin(t))) for t in (i * pi / 500 for i in range(501))]
    q("11-03.4", 1, r"Two forces of $5\ \text{N}$ and $9\ \text{N}$ act at a point. The angle between them can have any value. Which of these can NOT be the magnitude of their resultant?",
      [r"$3\ \text{N}$", r"$5\ \text{N}$", r"$11\ \text{N}$", r"$14\ \text{N}$"],
      r"In the triangle law, the two vectors and their resultant are the sides of a triangle. The resultant is largest, $9+5=14\ \text{N}$, when the forces are parallel, and smallest, $9-5=4\ \text{N}$, when they are opposite. It cannot be $3\ \text{N}$.",
      only(*(not min(span) - 1e-9 <= r <= max(span) + 1e-9 for r in (3, 5, 11, 14))))
    a, b = (4, 1), (1, 3)
    side = (a[0] - b[0], a[1] - b[1])  # from the tip of B to the tip of A
    q("11-03.4", 2, r"$\vec A$ and $\vec B$ are drawn from the same point $O$ as two adjacent sides of a parallelogram. Which vector is represented by the diagonal drawn from the tip of $\vec B$ to the tip of $\vec A$?",
      [r"$\vec A-\vec B$", r"$\vec B-\vec A$", r"$\vec A+\vec B$", r"$-(\vec A+\vec B)$"],
      r"Go from the tip of $\vec B$ to the tip of $\vec A$ through $O$: first back along $\vec B$, which is $-\vec B$, and then along $\vec A$. The sum is $\vec A-\vec B$. The other diagonal, starting at $O$, is $\vec A+\vec B$.",
      only(side == (3, -2), side == (-3, 2), side == (5, 4), side == (-5, -4)))
    dv = complex(10, 0) - complex(0, 10)
    q("11-03.4", 2, r"A car moving north at $10\ \text{m s}^{-1}$ turns and then moves east at $10\ \text{m s}^{-1}$. What is the change in its velocity?",
      [r"$14.1\ \text{m s}^{-1}$ towards the south-east", r"$14.1\ \text{m s}^{-1}$ towards the north-east", r"Zero", r"$20\ \text{m s}^{-1}$ towards the east"],
      r"The change is $\vec v_2-\vec v_1=\vec v_2+(-\vec v_1)$. Add $10\ \text{m s}^{-1}$ east and $10\ \text{m s}^{-1}$ south head to tail. The result has magnitude $10\sqrt2\approx14.1\ \text{m s}^{-1}$ and points south-east. The speed is unchanged, but the velocity is not.",
      only(*(abs(dv - w) < .1 for w in (complex(10, -10), complex(10, 10), 0, 20))))
    n("11-03.5", 1, r"A vector of magnitude $20$ units lies in the x-y plane and makes an angle of $30^\circ$ with the y-axis, on the side of the positive x-axis. What is its x-component?", r"\text{units}",
      [10, 17.3, 20, 11.5], r"The angle with the x-axis is $90^\circ-30^\circ=60^\circ$. So $A_x=20\cos60^\circ=10$ units. $20\cos30^\circ=17.3$ units is the y-component. Always check from which axis the angle is measured.",
      (20 * complex(0, 1) * complex(cos(radians(-30)), sin(radians(-30)))).real)
    q("11-03.5", 2, r"The x- and y-components of a vector are $-6\ \text{m}$ and $+8\ \text{m}$. What angle does the vector make with the positive x-axis, measured anticlockwise?",
      [r"$127^\circ$", r"$53^\circ$", r"$143^\circ$", r"$307^\circ$"],
      r"A negative x-component with a positive y-component puts the vector in the second quadrant. $\tan^{-1}\dfrac86=53^\circ$ is the angle with the negative x-axis, so the angle with the positive x-axis is $180^\circ-53^\circ=127^\circ$.",
      num(degrees(atan2(8, -6)), 127, 53, 143, 307, tol=2e-3))
    found = [(l, m) for l, m in product(range(-10, 11), repeat=2) if (l + m, l - 2 * m) == (7, 4)]
    q("11-03.5", 2, r"The vector $7\hat i+4\hat j$ is to be written as $\lambda\vec a+\mu\vec b$, with $\vec a=\hat i+\hat j$ and $\vec b=\hat i-2\hat j$. What are $\lambda$ and $\mu$?",
      [r"$\lambda=6,\ \mu=1$", r"$\lambda=1,\ \mu=6$", r"$\lambda=7,\ \mu=4$", r"$\lambda=5,\ \mu=2$"],
      r"A vector can be resolved along any two directions in its plane that are not parallel. Compare the components: $\lambda+\mu=7$ and $\lambda-2\mu=4$. Subtracting gives $3\mu=3$, so $\mu=1$ and $\lambda=6$.",
      only(*(found == [p] for p in ((6, 1), (1, 6), (7, 4), (5, 2)))))
    f = sum(r * complex(cos(radians(t)), sin(radians(t))) for r, t in ((10, 0), (10, 120), (5, 180)))
    q("11-03.6", 2, r"Three forces act on a particle in the x-y plane: $10\ \text{N}$ along the positive x-axis, $10\ \text{N}$ at $120^\circ$ to the positive x-axis (measured anticlockwise), and $5\ \text{N}$ along the negative x-axis. What is the resultant force?",
      [r"$8.7\ \text{N}$ along the positive y-axis", r"$5\ \text{N}$ along the positive x-axis", r"$10\ \text{N}$ along the positive y-axis", r"Zero"],
      r"Add the components. Along x: $10+10\cos120^\circ-5=10-5-5=0$. Along y: $10\sin120^\circ=8.7\ \text{N}$. The resultant is $8.7\ \text{N}$ along the positive y-axis.",
      only(*(abs(f - w) < .05 for w in (8.7j, 5, 10j, 0))))
    n("11-03.7", 2, r"The position of a particle is $\vec r=t^2\,\hat i+(6t-2t^2)\,\hat j$ in SI units. At what time is it moving at $45^\circ$ to the positive x-axis, with both components of its velocity positive?", r"\text{s}",
      [1, 1.5, 2, 3], r"Differentiate each component: $\vec v=2t\,\hat i+(6-4t)\,\hat j$. The direction is $45^\circ$ when the components are equal: $2t=6-4t$, so $t=1\ \text{s}$. (The position vector itself is at $45^\circ$ at $t=2\ \text{s}$, but the direction of motion is that of the velocity.)",
      root(lambda t: diff(lambda s: s * s, t) - diff(lambda s: 6 * s - 2 * s * s, t), .1, 1.4))
    n("11-03.7", 1, r"The velocity of a ball changes from $6\hat i\ \text{m s}^{-1}$ to $8\hat j\ \text{m s}^{-1}$ in $2\ \text{s}$. What is the magnitude of its average acceleration?", MS2,
      [5, 1, 7, 10], r"$\Delta\vec v=8\hat j-6\hat i$, with magnitude $\sqrt{8^2+6^2}=10\ \text{m s}^{-1}$. Dividing by $2\ \text{s}$ gives $5\ \text{m s}^{-2}$. Subtracting only the speeds would give $1\ \text{m s}^{-2}$, which is wrong because the direction changes too.",
      abs(8j - 6) / 2)
    t, _, _ = run(lambda t, x, v: -2, 0, 10, lambda t, x, v: v <= 0)
    n("11-03.8", 2, r"A particle leaves the origin with velocity $10\hat i\ \text{m s}^{-1}$ and has a constant acceleration $(-2\hat i+4\hat j)\ \text{m s}^{-2}$. What is its y-coordinate when its x-coordinate is greatest?", r"\text{m}",
      [50, 25, 20, 100], r"The x and y motions are independent. $x$ is greatest when $v_x=10-2t=0$, at $t=5\ \text{s}$. In that time $y=\dfrac12\times4\times5^2=50\ \text{m}$. (The x-coordinate there is $25\ \text{m}$.)",
      integral(lambda s: 4 * s, 0, t), tol=1e-3)
    vel = [3, 0]
    for _ in range(2000):
        vel = [vel[0] + .001 * 1, vel[1] + .001 * 6]
    n("11-03.8", 1, r"A particle has velocity $3\hat i\ \text{m s}^{-1}$ at $t=0$ and a constant acceleration $(\hat i+6\hat j)\ \text{m s}^{-2}$. What is its speed at $t=2\ \text{s}$?", MS,
      [13, 17, 15.2, 12], r"$\vec v=\vec v_0+\vec at=3\hat i+2(\hat i+6\hat j)=5\hat i+12\hat j$. The speed is $\sqrt{5^2+12^2}=13\ \text{m s}^{-1}$. The components cannot simply be added.",
      hypot(*vel))
    y0 = lambda t: 8 * t - 2 * t * t
    t = root(y0, .5, 9)
    n("11-03.8", 2, r"A particle starts from the origin with velocity $(3\hat i+8\hat j)\ \text{m s}^{-1}$ and has a constant acceleration $(2\hat i-4\hat j)\ \text{m s}^{-2}$. How far from the origin is it when it crosses the x-axis again?", r"\text{m}",
      [28, 12, 20, 10], r"It is on the x-axis when $y=8t-2t^2=0$, so $t=4\ \text{s}$. Then $x=3t+\dfrac12\times2t^2=12+16=28\ \text{m}$. The acceleration along x must be included; without it the answer would be $12\ \text{m}$.",
      integral(lambda s: 3 + 2 * s, 0, t))
    P = lambda t: .5 * complex(cos(10 * pi * t), sin(10 * pi * t))
    n("11-03.10", 1, r"The tip of a fan blade is $0.5\ \text{m}$ from the axis. The fan turns at a steady 300 revolutions per minute. What is the magnitude of the acceleration of the tip? (Take $\pi^2=9.87$.)", MS2,
      ["494", "15.7", "98.7", "0"], r"300 revolutions per minute is 5 per second, so $\omega=2\pi\times5=10\pi\ \text{rad s}^{-1}$. $a=\omega^2r=100\pi^2\times0.5=494\ \text{m s}^{-2}$, towards the axis. The speed is steady, but the direction of the velocity keeps changing, so the acceleration is not zero.",
      abs(P(1e-4) - 2 * P(0) + P(-1e-4)) / 1e-8, tol=2e-3)
    speed = lambda r: 2 * pi * r / 1.0
    q("11-03.10", 2, "Two points on a wheel that turns steadily are at distances $r$ and $3r$ from its axis. What is the ratio of the acceleration of the inner point to that of the outer point?",
      ["$1:3$", "$3:1$", "$1:9$", "$1:1$"],
      r"Both points turn through equal angles in equal times, so they share the same $\omega$. With $a=\omega^2r$, the ratio is $r:3r=1:3$. The form $a=\dfrac{v^2}{r}$ would suggest $3:1$ only if the speeds were equal, but the outer point moves 3 times as fast.",
      num((speed(1) ** 2 / 1) / (speed(3) ** 2 / 3), 1 / 3, 3, 1 / 9, 1))

    # ------------------------------------------------------------ 4 Laws of Motion
    speed2 = 2 * 10 * sin(radians(30)) * 1.0
    n("11-04.3", 2, r"Two frictionless planes face each other and join smoothly at the bottom. A small block is released from rest $1.0\ \text{m}$ up the first plane, measured along it. This plane is inclined at $30^\circ$. The second plane has inclination $\theta$ with $\sin\theta=0.1$. How far along the second plane does the block travel before it stops for a moment?", r"\text{m}",
      ["5.0", "1.0", "0.5", "10"], r"This is Galileo's thought experiment. Without friction the block rises to the height from which it started: $1.0\times\sin30^\circ=0.5\ \text{m}$. On the gentler plane this needs a distance $\dfrac{0.5}{0.1}=5.0\ \text{m}$. The flatter the second plane, the farther the block goes. On a level plane it would never stop.",
      run(lambda t, x, v: -1.0, 0, sqrt(speed2), lambda t, x, v: v <= 0)[1], tol=1e-3)
    q("11-04.3", 1, "A child pulls a toy car across a floor with a string. When she lets go of the string, the car soon stops. What is the correct reason?",
      ["The force of friction from the floor opposes its motion", "A body can move only while a force acts in the direction of its motion", "The force given by the string is gradually used up", "The inertia of the car brings it to rest"],
      "A body does not need a force to keep moving at constant velocity. The car stops because friction, an external force, acts against its motion. Without friction it would go on moving. Inertia is the tendency to keep moving, not to stop.",
      "NCERT 11-04.3: comes to rest because the external force of friction on the car")
    gain = {m: 6 / m for m in (1, 2, 3, 6)}
    q("11-04.3", 1, "Four boxes are at rest on a frictionless floor. The same horizontal force acts on each of them for the same time. Their final speeds are given below. Which box has the greatest inertia?",
      [r"The box that reaches $1\ \text{m s}^{-1}$", r"The box that reaches $2\ \text{m s}^{-1}$", r"The box that reaches $3\ \text{m s}^{-1}$", r"The box that reaches $6\ \text{m s}^{-1}$"],
      "Inertia is resistance to a change of the state of rest or of motion. For the same force and the same time, the box whose velocity changes least has the greatest inertia. It is also the box with the largest mass.",
      only(*(max(gain, key=lambda m: m) == [m for m in gain if gain[m] == u][0] for u in (1, 2, 3, 6))))
    n("11-04.4", 1, r"A parachutist and her equipment have a total mass of $80\ \text{kg}$. She falls vertically at a constant $5\ \text{m s}^{-1}$. What is the total upward force on her due to the air? " + G10, r"\text{N}",
      [800, 0, 400, 1200], r"Her velocity is constant, so her acceleration is zero, and by the first law the net force on her is zero. The upward force must be equal to her weight: $80\times10=800\ \text{N}$. A steady speed does not need an extra downward force.",
      80 * 10 * integral(lambda t: 5, 0, 2) / integral(lambda t: 5, 0, 2))  # constant kinetic energy: drag work = mgh
    n("11-04.4", 2, r"A passenger in a train throws a ball straight up, as she sees it, and it comes down to the height of her hand $1\ \text{s}$ later. While the ball is in the air, the train gains speed at a constant $2\ \text{m s}^{-2}$ on a straight track. How far behind her hand does the ball come down? (Her hand does not move relative to the train. Ignore air resistance.)", r"\text{m}",
      [1, 0, 2, 0.5], r"Once the ball leaves her hand, no horizontal force acts on it, so by the first law it keeps the horizontal velocity that the train had at that moment. The train moves ahead by an extra $\dfrac12\times2\times1^2=1\ \text{m}$. The ball falls $1\ \text{m}$ behind her hand.",
      (lambda m: m[1] - 15 * m[0])(run(lambda t, x, v: 2, 0, 15, lambda t, x, v: t >= 1)), tol=1e-3)
    net = (0.0, 8 ** 2 / 20, 10.0, 10 * sin(radians(20)))
    q("11-04.4", 1, "On which of these bodies is the net external force equal to zero?",
      ["A car moving along a straight level road at constant speed", "A car moving round a level bend at constant speed", "A stone at the highest point of its flight, thrown straight up", "The bob of a swinging pendulum at one end of its swing"],
      "The net force is zero only when the velocity is constant in size and direction. On the bend the direction changes. The stone and the bob are at rest for an instant, but their velocities are changing, so they have an acceleration and a net force acts on them.",
      only(*(isclose(f, 0) for f in net)))
    n("11-04.5", 2, r"A $3\ \text{kg}$ body is at rest on a frictionless floor. A horizontal force on it starts at $12\ \text{N}$ and falls steadily to zero in $4\ \text{s}$. The direction of the force does not change. What is the final speed of the body?", MS,
      [8, 16, 4, 2], r"The change in momentum is the area under the force-time graph: $\dfrac12\times12\times4=24\ \text{N s}$. So $v=\dfrac{24}{3}=8\ \text{m s}^{-1}$. Using $12\ \text{N}$ for the whole time would give twice this value.",
      run(lambda t, x, v: (12 - 3 * t) / 3, 0, 0, lambda t, x, v: t >= 4 - 1e-9, h=1e-3)[2])
    q("11-04.6", 1, "A book rests on a table. Earth pulls the book down with a force equal to its weight. By Newton's third law, what is the reaction to this force?",
      ["The upward pull of the book on Earth", "The upward push of the table on the book", "The downward push of the book on the table", "The upward push of the floor on the table"],
      "The two forces of a third-law pair act on two different bodies and are of the same kind. If Earth pulls the book by gravity, the book pulls Earth by gravity. The push of the table on the book happens to be equal to the weight here, but both of these act on the book, so they are not a third-law pair.",
      "NCERT 11-04.6: the stone does exert an equal and opposite force")
    q("11-04.6", 2, r"Two people hold the two ends of a light spring balance and pull in opposite directions, each with a force of $50\ \text{N}$. The balance stays at rest. What does it read?",
      [r"$50\ \text{N}$", r"$100\ \text{N}$", "$0$", r"$25\ \text{N}$"],
      r"The reading is the force with which the spring pulls on its hook. By the third law this is equal to the force with which one person pulls the hook: $50\ \text{N}$. The other person only keeps the balance from accelerating. A wall holding the other end would do the same.",
      "NCERT 11-04.6: Force on a body A by B is equal and opposite")
    push = 120.0
    q("11-04.6", 2, r"Two skaters, a man of $80\ \text{kg}$ and a girl of $40\ \text{kg}$, stand on frictionless ice. The man pushes the girl. During the push, how do the forces on them and their accelerations compare?",
      ["The forces are equal in size, and the girl's acceleration is twice the man's", "The force on the girl is larger, and so is her acceleration", "The forces are equal in size, and so are the accelerations", "Only the girl feels a force, so only she accelerates"],
      r"The forces they exert on each other are equal in size and opposite, whoever does the pushing. The effects differ because $a=\dfrac Fm$: half the mass gives twice the acceleration.",
      only((push / 40) / (push / 80) == 2, (push / 40) / (push / 80) > 2, push / 40 == push / 80, push / 80 == 0))
    p3 = abs(1 + 1j)
    q("11-04.7", 2, "A body at rest explodes into three pieces of masses $m$, $m$ and $2m$. The two equal pieces fly off at right angles to each other, each with speed $v$. What is the speed of the third piece?",
      [r"$\dfrac{v}{\sqrt2}$", r"$\sqrt2\,v$", "$v$", r"$\dfrac v2$"],
      r"The total momentum stays zero. The two equal pieces together carry $\sqrt{(mv)^2+(mv)^2}=\sqrt2\,mv$. The third piece must have the same momentum in the opposite direction: $2mV=\sqrt2\,mv$, so $V=\dfrac{v}{\sqrt2}$.",
      num(p3 / 2, 1 / sqrt(2), sqrt(2), 1, 1 / 2))
    n("11-04.7", 1, r"A $60\ \text{kg}$ boy runs at $4\ \text{m s}^{-1}$ and jumps onto a $20\ \text{kg}$ trolley that is rolling freely towards him at $2\ \text{m s}^{-1}$. What is the velocity of the boy and the trolley together, in the boy's original direction?", MS,
      [2.5, 3.5, 1, 3], r"Momentum along the track is conserved. Take the boy's direction as positive: $60\times4-20\times2=80V$, so $V=\dfrac{200}{80}=2.5\ \text{m s}^{-1}$. The trolley's momentum is negative because it moves the other way.",
      root(lambda V: 60 * (4 - V) - 20 * (V + 2), -5, 5))
    n("11-04.8", 1, r"A lamp of weight $24\ \text{N}$ hangs from a light string. A steady horizontal force of $10\ \text{N}$ pushes the lamp to one side, and it stays at rest there. What is the tension in the string?", r"\text{N}",
      [26, 34, 24, 14], r"Three forces balance. The vertical component of the tension supports the weight, $24\ \text{N}$, and its horizontal component balances the push, $10\ \text{N}$. So $T=\sqrt{24^2+10^2}=26\ \text{N}$.",
      (lambda th: 24 / cos(th))(root(lambda th: 24 * tan(th) - 10, 0, 1.5)))
    q("11-04.8", 2, "A picture of weight $W$ hangs at rest from two light strings of equal length. Each string makes an angle of $60^\\circ$ with the vertical. What is the tension in each string?",
      ["$W$", r"$\dfrac W2$", r"$\dfrac{W}{\sqrt3}$", "$2W$"],
      r"The horizontal components cancel. The vertical components support the weight: $2T\cos60^\circ=W$, so $T=W$. Only if the strings were vertical would each carry $\dfrac W2$. The flatter the strings, the greater the tension.",
      num(root(lambda T: (T * complex(sin(pi / 3), cos(pi / 3)) + T * complex(-sin(pi / 3), cos(pi / 3))).imag - 1, 0, 10), 1, .5, 1 / sqrt(3), 2))
    triples = ((2, 5, 9), (4, 4, 7), (5, 12, 13), (6, 6, 6))
    q("11-04.8", 2, r"Three forces act on a particle, and their directions can be chosen freely. Which set of magnitudes can NOT keep the particle in equilibrium?",
      [rf"${a}\ \text{{N}},\ {b}\ \text{{N}},\ {c}\ \text{{N}}$" for a, b, c in triples],
      r"For equilibrium the three forces, drawn head to tail, must form a closed triangle. So no force can be larger than the sum of the other two. $9>2+5$, so the first two of these forces can never balance the third. The other sets do form triangles.",
      only(*(min(abs(abs(a + b * complex(cos(t), sin(t))) - c) for t in (i * pi / 20000 for i in range(20001))) > .01 for a, b, c in triples)))
    n("11-04.9", 2, r"A $2\ \text{kg}$ block is held at rest against a vertical wall by a horizontal force. The coefficient of static friction between the block and the wall is $0.4$. What is the smallest horizontal force that can hold the block? " + G10, r"\text{N}",
      [50, 20, 8, 28], r"The horizontal force presses the block against the wall, so the normal force $N$ equals this force. Friction must support the weight: $\mu N\ge mg$. The smallest value is $N=\dfrac{2\times10}{0.4}=50\ \text{N}$.",
      next(i / 100 for i in range(100000) if .4 * i / 100 >= 2 * 10 - 1e-9))
    n("11-04.10", 2, r"A curve of radius $160\ \text{m}$ on a road is banked at an angle $\theta$ with $\tan\theta=0.25$. At what speed can a car go round the curve without needing any sideways friction from the road? " + G10, MS,
      [20, 40, 10, 80], r"Without friction, the horizontal component of the normal force supplies the centripetal force: $N\sin\theta=\dfrac{mv^2}{R}$ and $N\cos\theta=mg$. Dividing gives $v^2=Rg\tan\theta=160\times10\times0.25=400$, so $v=20\ \text{m s}^{-1}$. The mass of the car does not matter.",
      root(lambda v: (v * v / 160) * cos(atan2(1, 4)) - 10 * sin(atan2(1, 4)), 1, 100))

    # ------------------------------------------------------------ 5 Work, Energy and Power
    halt = lambda u: run(lambda t, x, v: -5, 0, u, lambda t, x, v: v <= 0, h=1e-3)[1]
    q("11-05.2", 1, r"A car moving at $v$ is stopped by a constant braking force in a distance $d$. What distance does the same car need to stop from a speed $2v$ with the same braking force?",
      ["$4d$", "$2d$", r"$\sqrt2\,d$", "$8d$"],
      r"By the work-energy theorem, the work done by the brakes equals the loss of kinetic energy: $Fd=\dfrac12mv^2$. At twice the speed the kinetic energy is 4 times as large, so the distance is $4d$.",
      num(halt(20) / halt(10), 4, 2, sqrt(2), 8, tol=2e-3))
    n("11-05.2", 2, r"A $0.5\ \text{kg}$ ball is dropped from rest and hits the ground $10\ \text{m}$ below at $12\ \text{m s}^{-1}$. How much work does air resistance do on the ball? " + G10, r"\text{J}",
      [-14, -50, -36, 14], r"The net work equals the change in kinetic energy: $W_g+W_{air}=\dfrac12(0.5)(12)^2=36\ \text{J}$. Gravity does $mgh=50\ \text{J}$, so $W_{air}=36-50=-14\ \text{J}$. It is negative because the force is opposite to the motion. We do not need to know how the force changes during the fall.",
      integral(lambda v: .5 * v, 0, 12) - integral(lambda y: 5, 0, 10))
    n("11-05.2", 2, r"A $4\ \text{kg}$ box is pulled from rest along a level floor by a horizontal force of $20\ \text{N}$. A constant friction force of $12\ \text{N}$ acts on it. What is its speed after it has moved $4\ \text{m}$?", MS,
      [4, 6.3, 5.7, 16], r"The change in kinetic energy equals the work of the net force: $(20-12)\times4=32\ \text{J}$. $\dfrac12\times4v^2=32$ gives $v=4\ \text{m s}^{-1}$. Leaving out friction would give $6.3\ \text{m s}^{-1}$.",
      run(lambda t, x, v: 2, 0, 0, lambda t, x, v: x >= 4)[2], tol=1e-3)
    n("11-05.3", 1, r"A constant force $\vec F=(3\hat i+4\hat j-2\hat k)\ \text{N}$ acts on a body while it moves through $\vec d=(2\hat i-\hat j+5\hat k)\ \text{m}$. How much work does the force do?", r"\text{J}",
      [-8, 20, 0, 8], r"$W=\vec F\cdot\vec d=3\times2+4\times(-1)+(-2)\times5=6-4-10=-8\ \text{J}$. The negative sign means that the angle between force and displacement is more than $90^\circ$.",
      (29 + 30 - ((3 - 2) ** 2 + (4 + 1) ** 2 + (-2 - 5) ** 2)) / 2)  # from |F|, |d| and |F - d|
    n("11-05.3", 1, r"A porter carries a $20\ \text{kg}$ box on his head and walks $10\ \text{m}$ along a level platform at constant velocity. How much work does he do on the box during this walk? " + G10, r"\text{J}",
      [0, 2000, 200, -2000], r"At constant velocity the only force he exerts on the box is $200\ \text{N}$ upwards. The displacement is horizontal, so the angle between them is $90^\circ$ and $W=Fd\cos90^\circ=0$. He gets tired because his muscles use energy, but the box gains none.",
      round(200 * 10 * cos(pi / 2), 9))
    n("11-05.3", 1, r"A child pulls a sledge $5\ \text{m}$ along level snow with a rope. The rope makes $60^\circ$ with the ground, and the tension in it is $40\ \text{N}$. How much work does the tension do on the sledge?", r"\text{J}",
      [100, 200, 173, 80], r"Only the component of the force along the displacement does work: $W=Fd\cos\theta=40\times5\times\cos60^\circ=100\ \text{J}$.",
      dot((40 * sin(pi / 6), 40 * cos(pi / 6)), (5, 0)))
    q("11-05.4", 2, "Two bodies of masses $m$ and $4m$ have equal kinetic energies. What is the ratio of the magnitudes of their momenta?",
      ["$1:2$", "$1:4$", "$2:1$", "$1:1$"],
      r"$K=\dfrac{p^2}{2m}$, so $p=\sqrt{2mK}$. For equal $K$, $p\propto\sqrt m$ and the ratio is $\sqrt1:\sqrt4=1:2$. The heavier body has more momentum although it moves more slowly.",
      num((lambda v1, v2: 1 * v1 / (4 * v2))(sqrt(2 / 1), sqrt(2 / 4)), 1 / 2, 1 / 4, 2, 1))
    n("11-05.4", 2, r"The momentum of a body increases by $50\%$. Its mass does not change. By what percentage does its kinetic energy increase?", r"\%",
      [125, 50, 100, 225], r"$K=\dfrac{p^2}{2m}$. With momentum $1.5p$, the kinetic energy is $1.5^2=2.25$ times the old value. The increase is $125\%$.",
      100 * integral(lambda p: p, 1, 1.5) / integral(lambda p: p, 0, 1))
    q("11-05.4", 1, r"A bullet loses $36\%$ of its kinetic energy while passing through a board. What is its speed after the board, if its speed before was $v$?",
      ["$0.8v$", "$0.64v$", "$0.6v$", "$0.36v$"],
      r"It keeps $64\%$ of its kinetic energy. $K\propto v^2$, so the speed becomes $\sqrt{0.64}\,v=0.8v$. A loss of $36\%$ in energy is a loss of only $20\%$ in speed.",
      num(root(lambda v: v * v - (1 - .36), 0, 1), .8, .64, .6, .36))
    n("11-05.5", 2, r"A force along the x-axis acts on a body. It falls uniformly with distance, from $+10\ \text{N}$ at $x=0$ through zero at $x=4\ \text{m}$ to $-5\ \text{N}$ at $x=6\ \text{m}$. How much work does it do as the body moves from $x=0$ to $x=6\ \text{m}$?", r"\text{J}",
      [15, 25, 20, 30], r"Work is the area between the force-displacement graph and the x-axis, counted as negative below the axis. From 0 to $4\ \text{m}$ it is $\dfrac12\times4\times10=20\ \text{J}$. From 4 to $6\ \text{m}$ it is $-\dfrac12\times2\times5=-5\ \text{J}$. The total is $15\ \text{J}$.",
      integral(lambda x: 10 - 2.5 * x, 0, 6))
    n("11-05.5", 2, r"A leaking bucket is raised slowly from a well $12\ \text{m}$ deep. The total weight of the bucket and its water is $100\ \text{N}$ at the bottom and falls uniformly with height to $60\ \text{N}$ at the top. How much work is done in raising it?", r"\text{J}",
      [960, 1200, 720, 480], r"The upward force changes uniformly with height, so the work is the area of a trapezium: the average force times the distance, $\dfrac{100+60}{2}\times12=960\ \text{J}$.",
      integral(lambda y: 100 - 40 * y / 12, 0, 12))
    n("11-05.6", 2, r"A $1\ \text{kg}$ block sliding at $4\ \text{m s}^{-1}$ on a smooth floor enters a rough region at $x=0$. There the retarding force is $3x^2$ newtons, with $x$ in metres. How far does the block go into the region before it stops?", r"\text{m}",
      ["2.0", "1.6", "2.8", "4.0"], r"The force is not constant, so use the work-energy theorem. All the kinetic energy, $\dfrac12\times1\times4^2=8\ \text{J}$, is removed: $\displaystyle\int_0^d3x^2\,dx=d^3=8$, so $d=2.0\ \text{m}$.",
      run(lambda t, x, v: -3 * x * x, 0, 4, lambda t, x, v: v <= 0)[1], tol=1e-3)
    n("11-05.6", 2, r"A $6\ \text{kg}$ body starts from rest at $x=0$. The net force on it is $F=6x$ newtons along the x-axis, with $x$ in metres. What is its speed at $x=3\ \text{m}$?", MS,
      [3, 4.2, 9, 2.1], r"$\Delta K=\displaystyle\int_0^36x\,dx=27\ \text{J}$. $\dfrac12\times6v^2=27$ gives $v=3\ \text{m s}^{-1}$. Using the final force of $18\ \text{N}$ over the whole distance would give twice the energy and $4.2\ \text{m s}^{-1}$.",
      sqrt(2 / 6 * sum(6 * (i + .5) * .001 * .001 for i in range(3000))))
    n("11-05.6", 2, r"The kinetic energy of a body moving along the x-axis changes with position as $K=5+4x^2$, with $K$ in joules and $x$ in metres. What is the net force on the body at $x=2\ \text{m}$?", r"\text{N}",
      [16, 21, 8, 10.5], r"The work-energy theorem for a small displacement is $dK=F\,dx$. So $F=\dfrac{dK}{dx}=8x=16\ \text{N}$ at $x=2\ \text{m}$. The force depends on how fast $K$ changes, not on the value of $K$, which is $21\ \text{J}$ there.",
      diff(lambda x: 5 + 4 * x * x, 2))
    V = lambda x: x ** 3 - 12 * x
    stable = lambda x: abs(diff(V, x)) < 1e-4 and V(x + .01) > V(x) < V(x - .01)
    q("11-05.7", 3, r"The potential energy of a particle on the x-axis is $V=x^3-12x$, in SI units. At which position is the force on it zero and the particle in stable equilibrium?",
      [r"$x=2\ \text{m}$", r"$x=-2\ \text{m}$", r"$x=0$", r"$x=\sqrt{12}\ \text{m}$"],
      r"$F=-\dfrac{dV}{dx}=-(3x^2-12)$, which is zero at $x=\pm2\ \text{m}$. At $x=2\ \text{m}$ the potential energy is a minimum. On either side of it the force points back to $x=2\ \text{m}$, so the equilibrium is stable. At $x=-2\ \text{m}$ it is a maximum: unstable. At $x=\sqrt{12}\ \text{m}$, $V=0$ but the force is not.",
      only(*map(stable, (2, -2, 0, sqrt(12)))))
    slide = lambda s: complex(8 * s, 3 * (1 - s) + .8 * sin(6 * pi * s))
    n("11-05.7", 1, r"A $2\ \text{kg}$ toy goes down a curved slide $8\ \text{m}$ long, from a point $3\ \text{m}$ above the ground to the ground. How much work does gravity do on it? " + G10, r"\text{J}",
      [60, 160, -60, 220], r"Gravity is a conservative force, so its work depends only on the starting and end points, not on the path. The potential energy falls by $mgh=2\times10\times3=60\ \text{J}$, and this is the work done by gravity. The length of the slide does not matter.",
      sum(-20 * (slide((i + 1) / 5000) - slide(i / 5000)).imag for i in range(5000)))
    n("11-05.7", 2, r"A box is pushed slowly $2\ \text{m}$ across a rough level floor and then back to where it started. The friction force has a constant size of $5\ \text{N}$. What is the total work done by friction on the box?", r"\text{J}",
      [-20, 0, -10, 20], r"Friction always acts against the motion, so it does $-5\times2=-10\ \text{J}$ on each part of the trip, $-20\ \text{J}$ in all. A conservative force would do zero work over a closed path. Friction does not, so no potential energy can be defined for it.",
      sum(-5 * abs(s) for s in [.01] * 200 + [-.01] * 200))
    low = run(lambda t, x, v: 10 - (400 * x / 2 if x > 0 else 0), -2, 0, lambda t, x, v: x > 0 and v <= 0)[1]
    n("11-05.9", 3, r"A light spring with force constant $400\ \text{N m}^{-1}$ stands upright on the floor. A $2\ \text{kg}$ block is dropped from rest $2.0\ \text{m}$ above its upper end. What is the greatest compression of the spring? " + G10, r"\text{m}",
      ["0.50", "0.45", "0.40", "0.05"], r"The block falls $2.0+x$ in all, so $mg(2.0+x)=\dfrac12kx^2$: $20(2.0+x)=200x^2$, or $x^2-0.1x-0.2=0$. This gives $x=0.50\ \text{m}$. Leaving out the extra fall $x$ gives $0.45\ \text{m}$, and $0.05\ \text{m}$ is only where the net force is zero.",
      low, tol=1e-3)
    n("11-05.10", 2, r"A pump raises $600\ \text{kg}$ of water per minute from a well to a height of $15\ \text{m}$. Its efficiency is $60\%$. The kinetic energy of the water is negligible. What power does the pump take in? " + G10, r"\text{kW}",
      [2.5, 1.5, 0.9, 150], r"Each second it raises $10\ \text{kg}$, which needs $10\times10\times15=1500\ \text{J}$. The useful power is $1.5\ \text{kW}$. This is $60\%$ of the input, so the input is $\dfrac{1.5}{0.6}=2.5\ \text{kW}$.",
      root(lambda P: .6 * P * 60 - 600 * 10 * 15 / 1000, 0, 100))
    n("11-05.10", 2, r"A $1000\ \text{kg}$ car climbs a hill that rises $1\ \text{m}$ for every $20\ \text{m}$ along the road, at a steady $20\ \text{m s}^{-1}$. Air resistance and friction total $600\ \text{N}$. What power must reach the wheels? " + G10, r"\text{kW}",
      [22, 12, 10, 212], r"The component of the weight along the road is $\dfrac{1000\times10}{20}=500\ \text{N}$. The driving force is $600+500=1100\ \text{N}$, and $P=Fv=1100\times20=22\ \text{kW}$.",
      (600 * 20 + 1000 * 10 * (20 / 20)) / 1000)
    vf = root(lambda v: 1 * 1 - (1 + 4) * v, 0, 1)
    q("11-05.11", 2, "A lump of clay of mass $m$ hits a block of mass $4m$ that is at rest on a frictionless floor, and sticks to it. What fraction of the initial kinetic energy is lost?",
      [r"$\dfrac45$", r"$\dfrac15$", r"$\dfrac{24}{25}$", r"$\dfrac34$"],
      r"Momentum is conserved: $mu=5mV$, so $V=\dfrac u5$. The final kinetic energy is $\dfrac12(5m)\dfrac{u^2}{25}=\dfrac15\cdot\dfrac12mu^2$. The fraction lost is $\dfrac45$.",
      num(1 - 5 * vf ** 2, 4 / 5, 1 / 5, 24 / 25, 3 / 4))
    # after an elastic hit in the centre-of-mass frame every velocity is reversed
    vcm = 1 / 4
    q("11-05.11", 3, "A particle of mass $m$ makes a head-on elastic collision with a particle of mass $3m$ that is at rest. What fraction of its kinetic energy does the first particle lose?",
      [r"$\dfrac34$", r"$\dfrac14$", r"$\dfrac12$", r"$\dfrac13$"],
      r"In a head-on elastic collision $v_1=\dfrac{m_1-m_2}{m_1+m_2}u=\dfrac{m-3m}{4m}u=-\dfrac u2$. The particle bounces back at half speed and keeps $\dfrac14$ of its kinetic energy. The fraction lost, $\dfrac34$, goes to the heavier particle.",
      num(3 * (2 * vcm) ** 2, 3 / 4, 1 / 4, 1 / 2, 1 / 3))

    # ------------------------------------------------------------ 6 System of Particles and Rotational Motion
    parts = ((1, 0, 0), (2, 3, 0), (3, 0, 4))
    balance = lambda p: all(isclose(sum(m * (r[i] - p[i]) for m, *r in parts), 0, abs_tol=1e-9) for i in (0, 1))
    q("11-06.2", 1, r"Particles of $1\ \text{kg}$, $2\ \text{kg}$ and $3\ \text{kg}$ are at the points $(0,0)$, $(3,0)$ and $(0,4)$, with distances in metres. Where is their centre of mass?",
      ["$(1,\\ 2)$", "$(1,\\ 1.33)$", "$(2,\\ 1)$", "$(1.5,\\ 2)$"],
      r"$X=\dfrac{1\times0+2\times3+3\times0}{6}=1\ \text{m}$ and $Y=\dfrac{3\times4}{6}=2\ \text{m}$. The point $(1,1.33)$ is the centroid, which would be right only for equal masses.",
      only(*map(balance, ((1, 2), (1, 4 / 3), (2, 1), (1.5, 2)))))
    wire = [((i + .5) / 1000, 0) for i in range(1000)] + [(0, (i + .5) / 1000) for i in range(1000)]
    cm = [sum(p[i] for p in wire) / len(wire) for i in (0, 1)]
    q("11-06.2", 2, "A uniform wire of length $2L$ is bent at its midpoint into an L shape with two perpendicular arms of length $L$. How far from the corner is its centre of mass?",
      [r"$\dfrac{L}{2\sqrt2}$", r"$\dfrac{L}{\sqrt2}$", r"$\dfrac L4$", r"$\dfrac L2$"],
      r"Replace each arm by a particle at its middle, at $\left(\dfrac L2,0\right)$ and $\left(0,\dfrac L2\right)$. The centre of mass is halfway between them, at $\left(\dfrac L4,\dfrac L4\right)$. Its distance from the corner is $\dfrac{\sqrt2L}4=\dfrac{L}{2\sqrt2}$. This point is not on the wire at all.",
      num(hypot(*cm), 1 / (2 * sqrt(2)), 1 / sqrt(2), 1 / 4, 1 / 2))
    top = 1 / 2  # position of the highest point when the range is 1; the piece that moves on has twice the speed
    q("11-06.3", 2, "A shell is fired over level ground and would land at a distance $R$ from the gun. At its highest point it breaks into two equal pieces. One piece loses all its velocity and falls straight down. Where does the other piece land? (Ignore air resistance.)",
      [r"At $\dfrac{3R}2$ from the gun", "At $R$ from the gun", "At $2R$ from the gun", r"At $\dfrac{5R}4$ from the gun"],
      r"The explosion involves only internal forces, so the centre of mass still lands at $R$. The first piece lands at $\dfrac R2$. For equal masses $\dfrac12\left(\dfrac R2+x\right)=R$, so $x=\dfrac{3R}2$. Both pieces reach the ground together, because neither has a vertical velocity at the top.",
      num(top + 2 * (1 - top), 3 / 2, 1, 2, 5 / 4))
    n("11-06.3", 2, r"Two blocks of $2\ \text{kg}$ and $3\ \text{kg}$ on a frictionless table are joined by a light spring. A constant horizontal force of $10\ \text{N}$ pulls the $3\ \text{kg}$ block away from the other. What is the acceleration of the centre of mass of the two blocks while the spring is stretching?", MS2,
      ["2.0", "3.3", "5.0", "0"], r"The spring forces are internal and cancel in pairs. The centre of mass moves as if the whole mass were there and the external force acted on it: $\dfrac{10}{2+3}=2.0\ \text{m s}^{-2}$. This holds at every moment, even though each block has a changing acceleration.",
      (lambda s: (2 * (s / 2) + 3 * ((10 - s) / 3)) / 5)(3.7))
    n("11-06.4", 1, r"A $3\ \text{kg}$ particle moves at $4\ \text{m s}^{-1}$ along the x-axis and a $4\ \text{kg}$ particle moves at $4\ \text{m s}^{-1}$ along the y-axis. What is the magnitude of the total momentum of the system?", r"\text{kg m s}^{-1}",
      [20, 28, 4, 14], r"The momenta are vectors: $12\hat i$ and $16\hat j$. The total is $12\hat i+16\hat j$, with magnitude $\sqrt{12^2+16^2}=20\ \text{kg m s}^{-1}$.",
      7 * abs((3 * 4 + 4 * 4j) / 7))
    q("11-06.4", 2, "A body moving through empty space, far from any other body, breaks into several pieces because of an explosion inside it. Which of these changes?",
      ["The total kinetic energy of the pieces", "The total linear momentum of the pieces", "The velocity of the centre of mass", "The path of the centre of mass"],
      "There is no external force, so the total momentum $M\\vec V$ stays constant. The centre of mass keeps its velocity and its straight path. The kinetic energy increases, because chemical energy released in the explosion becomes kinetic energy of the pieces.",
      (lambda m, v: only(sum(a * b * b for a, b in zip(m, v)) != 5 * 2 ** 2, sum(a * b for a, b in zip(m, v)) != 5 * 2, sum(a * b for a, b in zip(m, v)) / 5 != 2, sum(a * b for a, b in zip(m, v)) / 5 * 7 != 14))((2, 3), (5, 0)))
    n("11-06.4", 2, r"Two particles attract each other and are released from rest. No other force acts on them. At some moment one moves at $6\ \text{m s}^{-1}$ and the other at $2\ \text{m s}^{-1}$. What is the speed of their centre of mass at this moment?", MS,
      [0, 4, 3, 8], r"The attraction is an internal force, so the total momentum stays at its starting value, zero. $M\vec V=\vec P=0$, so the centre of mass stays at rest. The masses must be in the ratio $1:3$, so that the two momenta are equal and opposite.",
      (1 * 6 - 3 * 2) / 4)
    c = cross((2, 1, 0), (1, -3, 0))
    q("11-06.5", 1, r"$\vec A=2\hat i+\hat j$ and $\vec B=\hat i-3\hat j$. What is $\vec A\times\vec B$?",
      [r"$-7\hat k$", r"$7\hat k$", r"$-5\hat k$", r"$-\hat k$"],
      r"$\hat i\times\hat j=\hat k$, $\hat j\times\hat i=-\hat k$ and $\hat i\times\hat i=\hat j\times\hat j=0$. So $\vec A\times\vec B=2(-3)\hat k-(1)(1)\hat k=-7\hat k$. The value $-1$ is the scalar product.",
      only(*(c == (0, 0, k) for k in (-7, 7, -5, -1))))
    n("11-06.5", 2, r"Two adjacent sides of a parallelogram are $\hat i+2\hat j+2\hat k$ and $2\hat i+\hat j-2\hat k$, with lengths in metres. What is its area?", r"\text{m}^2",
      [9, 0, 4.5, 6], r"The area is $|\vec A\times\vec B|$. Here $\vec A\times\vec B=-6\hat i+6\hat j-3\hat k$, with magnitude $\sqrt{36+36+9}=9$. Check: $\vec A\cdot\vec B=2+2-4=0$, so this is a square of side 3.",
      sqrt(dot((1, 2, 2), (1, 2, 2)) * dot((2, 1, -2), (2, 1, -2)) - dot((1, 2, 2), (2, 1, -2)) ** 2))
    ok = lambda d: isclose(sin(radians(d)), sqrt(3) * cos(radians(d)))
    q("11-06.5", 2, r"For two non-zero vectors, $|\vec A\times\vec B|=\sqrt3\,(\vec A\cdot\vec B)$. What is the angle between them?",
      [r"$60^\circ$", r"$30^\circ$", r"$45^\circ$", r"$120^\circ$"],
      r"$AB\sin\theta=\sqrt3AB\cos\theta$, so $\tan\theta=\sqrt3$ and $\theta=60^\circ$. At $120^\circ$ the scalar product would be negative, but the magnitude on the left cannot be.",
      only(*map(ok, (60, 30, 45, 120))))
    c = cross((0, 0, 3), (2, 4, 0))
    q("11-06.6", 2, r"A rigid body turns about the z-axis with angular velocity $3\hat k\ \text{rad s}^{-1}$. What is the velocity of the point of the body at $\vec r=(2\hat i+4\hat j)\ \text{m}$?",
      [r"$(-12\hat i+6\hat j)\ \text{m s}^{-1}$", r"$(12\hat i-6\hat j)\ \text{m s}^{-1}$", r"$(6\hat i+12\hat j)\ \text{m s}^{-1}$", r"$(6\hat i-12\hat j)\ \text{m s}^{-1}$"],
      r"$\vec v=\vec\omega\times\vec r=3\hat k\times(2\hat i+4\hat j)=6\hat j-12\hat i$. The velocity is at right angles to $\vec r$. $6\hat i+12\hat j$ is along $\vec r$, which is impossible for a body that turns about this axis.",
      only(*(c == w for w in ((-12, 6, 0), (12, -6, 0), (6, 12, 0), (6, -12, 0)))))
    q("11-06.6", 2, "The minute hand of a clock is 1.5 times as long as the hour hand. What is the ratio of the speed of the tip of the minute hand to that of the hour hand?",
      ["18", "12", "8", "90"],
      r"The minute hand turns once in 1 hour and the hour hand once in 12 hours, so the ratio of angular speeds is 12. With $v=\omega r$, the ratio of speeds is $12\times1.5=18$.",
      num((2 * pi * 1.5 / 3600) / (2 * pi * 1 / (12 * 3600)), 18, 12, 8, 90))
    q("11-06.6", 1, r"A door is being opened. Its handle is $80\ \text{cm}$ from the line of the hinges, and a nail in the door is $20\ \text{cm}$ from this line. How do the motions of the handle and the nail compare at any moment?",
      ["They have the same angular velocity, and the handle has 4 times the speed", "They have the same speed, and the nail has 4 times the angular velocity", "They have the same angular velocity and the same speed", "The handle has 4 times the angular velocity and 4 times the speed"],
      r"In a rigid body that turns about a fixed axis, every point turns through the same angle in the same time. So the angular velocity is the same for the whole door. The linear speed $v=\omega r$ is proportional to the distance from the axis: $80:20=4:1$.",
      (lambda w, v: only(w == 1 and isclose(v, 4), isclose(v, 1), w == 1 and isclose(v, 1), w == 4))(1, (2 * pi * 80) / (2 * pi * 20)))
    c = cross((1, 2, 0), (4, -1, 0))
    q("11-06.7", 1, r"A force $\vec F=(4\hat i-\hat j)\ \text{N}$ acts at the point $\vec r=(\hat i+2\hat j)\ \text{m}$. What is its torque about the origin?",
      [r"$-9\hat k\ \text{N m}$", r"$9\hat k\ \text{N m}$", r"$7\hat k\ \text{N m}$", r"$2\hat k\ \text{N m}$"],
      r"$\vec\tau=\vec r\times\vec F=[(1)(-1)-(2)(4)]\hat k=-9\hat k\ \text{N m}$. The order matters: $\vec F\times\vec r$ would give $+9\hat k$.",
      only(*(c == (0, 0, k) for k in (-9, 9, 7, 2))))
    Lz = lambda t: 2 * cross((3 * t, 4, 0), (3, 0, 0))[2]
    q("11-06.7", 2, r"A $2\ \text{kg}$ particle moves at a constant $3\ \text{m s}^{-1}$ along the line $y=4\ \text{m}$ in the x-y plane. What happens to the magnitude of its angular momentum about the origin as it moves?",
      [r"It stays constant at $24\ \text{kg m}^2\,\text{s}^{-1}$", r"It stays constant at zero, because the path is straight", r"It increases, because the distance from the origin increases", r"It decreases, because the angle between $\vec r$ and $\vec p$ changes"],
      r"$L=rp\sin\theta$, and $r\sin\theta$ is the perpendicular distance from the origin to the line, always $4\ \text{m}$. So $L=4\times2\times3=24\ \text{kg m}^2\,\text{s}^{-1}$ at all times. This fits $\vec\tau=\dfrac{d\vec L}{dt}$, since no force acts on the particle. A particle need not move in a circle to have angular momentum.",
      only(abs(Lz(5)) == abs(Lz(9)) == 24, Lz(5) == 0, abs(Lz(9)) > abs(Lz(5)), abs(Lz(9)) < abs(Lz(5))))
    n("11-06.8", 2, r"A uniform metre scale balances at the $40\ \text{cm}$ mark when a mass of $50\ \text{g}$ is hung at the $10\ \text{cm}$ mark. What is the mass of the scale?", r"\text{g}",
      [150, 75, 50, 37.5], r"The weight of the uniform scale acts at its centre, the $50\ \text{cm}$ mark, $10\ \text{cm}$ from the support. The $50\ \text{g}$ mass is $30\ \text{cm}$ from the support on the other side. Equal moments: $50\times30=m\times10$, so $m=150\ \text{g}$.",
      root(lambda m: sum(m / 1000 * ((i + .5) / 10 - 40) for i in range(1000)) + 50 * (10 - 40), 0, 1000))
    n("11-06.8", 2, r"A uniform plank $4\ \text{m}$ long and of mass $20\ \text{kg}$ rests on supports at its two ends. A $60\ \text{kg}$ person stands $1\ \text{m}$ from the left end. What force does the left support exert on the plank? " + G10, r"\text{N}",
      [550, 250, 400, 450], r"Take moments about the right end. The left support acts $4\ \text{m}$ away, the person $3\ \text{m}$ away and the centre of the plank $2\ \text{m}$ away. $N\times4=600\times3+200\times2=2200$, so $N=550\ \text{N}$. The right support carries the other $250\ \text{N}$.",
      800 - root(lambda N: 4 * N - 600 * 1 - 200 * 2, 0, 800))
    disc = integral(lambda r: 2 * r * r * r, 0, 1)  # unit mass and radius
    q("11-06.9", 2, "A uniform disc and a thin ring have the same mass and the same moment of inertia, each about the axis through its centre and perpendicular to its plane. What is the ratio of the radius of the disc to the radius of the ring?",
      [r"$\sqrt2:1$", "$1:1$", "$2:1$", r"$1:\sqrt2$"],
      r"For the disc $I=\dfrac12MR_d^2$, and for the ring $I=MR_r^2$. Setting them equal gives $R_d^2=2R_r^2$, so the ratio is $\sqrt2:1$. The disc must be larger because much of its mass is close to the axis.",
      num(1 / sqrt(disc), sqrt(2), 1, 2, 1 / sqrt(2)))
    pts = [(0, 0), (1, 0), (.5, sqrt(3) / 2)]
    q("11-06.9", 1, "Three particles, each of mass $m$, are at the corners of an equilateral triangle of side $a$. What is the moment of inertia of the system about an axis through one corner, perpendicular to the plane of the triangle?",
      ["$2ma^2$", "$3ma^2$", "$ma^2$", r"$\dfrac32ma^2$"],
      r"$I=\sum m_ir_i^2$, where $r_i$ is the distance from the axis. The particle on the axis contributes nothing. The other two are at distance $a$, so $I=ma^2+ma^2=2ma^2$.",
      num(sum(x * x + y * y for x, y in pts), 2, 3, 1, 3 / 2))
    q("11-06.9", 2, "A thin uniform rod of length $L$ turns about an axis through its centre, perpendicular to its length. What is its radius of gyration about this axis?",
      [r"$\dfrac{L}{2\sqrt3}$", r"$\dfrac{L}{\sqrt3}$", r"$\dfrac L4$", r"$\dfrac L{12}$"],
      r"$I=\dfrac{ML^2}{12}=Mk^2$, so $k=\dfrac{L}{\sqrt{12}}=\dfrac{L}{2\sqrt3}$. It is the distance from the axis at which a single particle of mass $M$ would have the same moment of inertia. It is not the average distance of the mass from the axis, which is $\dfrac L4$.",
      num(sqrt(integral(lambda x: x * x, -.5, .5)), 1 / sqrt(12), 1 / sqrt(3), 1 / 4, 1 / 12, tol=1e-4))
    n("11-06.10", 1, r"A wheel turning at $6\ \text{rad s}^{-1}$ is given a constant angular acceleration of $2\ \text{rad s}^{-2}$. What is its angular speed after it has turned through $40\ \text{rad}$?", r"\text{rad s}^{-1}",
      [14, 12.6, 86, 11], r"The equations have the same form as for motion in a straight line: $\omega^2=\omega_0^2+2\alpha\theta=36+2\times2\times40=196$, so $\omega=14\ \text{rad s}^{-1}$.",
      run(lambda t, x, v: 2, 0, 6, lambda t, x, v: x >= 40)[2], tol=1e-3)
    n("11-06.10", 2, r"A fan turning at 600 revolutions per minute is switched off. It slows down uniformly and stops in $20\ \text{s}$. How many revolutions does it make while it is slowing down?", "",
      [100, 200, 628, 6000], r"The average rate is half the initial rate: $300$ revolutions per minute, which is 5 per second. In $20\ \text{s}$ it makes $5\times20=100$ revolutions. ($628$ is the angle in radians.)",
      integral(lambda t: 10 * (1 - t / 20), 0, 20))
    n("11-06.10", 2, r"A wheel starts from rest with a constant angular acceleration of $4\ \text{rad s}^{-2}$. Through what angle does it turn during the third second, that is, from $t=2\ \text{s}$ to $t=3\ \text{s}$?", r"\text{rad}",
      [10, 18, 12, 4], r"$\theta=\dfrac12\alpha t^2=2t^2$. The angle turned in the third second is $2(3^2-2^2)=10\ \text{rad}$. $18\ \text{rad}$ is the total angle in $3\ \text{s}$.",
      integral(lambda t: 4 * t, 2, 3))
    n("11-06.11", 2, r"A flywheel with moment of inertia $2\ \text{kg m}^2$ is at rest. A constant torque of $10\ \text{N m}$ acts on it for $4\ \text{s}$. How much work does the torque do in this time?", r"\text{J}",
      [400, 40, 800, 200], r"$\alpha=\dfrac\tau I=5\ \text{rad s}^{-2}$, so after $4\ \text{s}$, $\omega=20\ \text{rad s}^{-1}$. The work done equals the rotational kinetic energy, $\dfrac12I\omega^2=\dfrac12\times2\times20^2=400\ \text{J}$. The product of torque and time, $40$, is the angular momentum, not the work.",
      integral(lambda t: 10 * 5 * t, 0, 4))
    n("11-06.12", 2, r"A turntable with moment of inertia $0.6\ \text{kg m}^2$ turns freely about a vertical axis at 40 revolutions per minute. A disc that is not turning, with moment of inertia $0.2\ \text{kg m}^2$, is dropped gently on it so that both have the same axis. At what rate do they turn together, in revolutions per minute?", "",
      [30, 34.6, 40, 13.3], r"The friction between them is internal and there is no external torque about the axis, so angular momentum is conserved: $0.6\times40=(0.6+0.2)N$, and $N=30$. Kinetic energy is not conserved, because friction acts until both turn at the same rate. (Assuming that it is conserved would give 34.6.)",
      (lambda s: 40 - s / .6)(root(lambda s: (40 - s / .6) - s / .2, 0, 24)))

    # ------------------------------------------------------------ 7 Gravitation
    n("11-07.2", 1, r"The distance of a planet from the Sun is $2r$ when it is nearest and $3r$ when it is farthest. Its speed at the nearest point is $45\ \text{km s}^{-1}$. What is its speed at the farthest point?", r"\text{km s}^{-1}",
      [30, 67.5, 20, 45], r"The line from the Sun to the planet sweeps out equal areas in equal times. At the nearest and farthest points the velocity is at right angles to this line, so $r_1v_1=r_2v_2$. $v=\dfrac{2r\times45}{3r}=30\ \text{km s}^{-1}$.",
      # energy and orbit equation: v^2 = GM(2/r - 1/a), with a = 2.5
      45 * sqrt((2 / 3 - 1 / 2.5) / (2 / 2 - 1 / 2.5)))
    z, w, ang, spd, pull = 1 + 0j, 1.2j, [], [], []  # an elliptical orbit, followed step by step
    for _ in range(20000):
        w -= .0005 * z / abs(z) ** 3
        z += .0005 * w
        ang.append((z.conjugate() * w).imag)
        spd.append(abs(w))
        pull.append(1 / abs(z) ** 2)
    q("11-07.2", 2, "Kepler's law of areas follows from the conservation of a quantity for the planet. Which quantity is it, and why is it conserved?",
      ["Angular momentum about the Sun, because the Sun's pull on the planet acts along the line joining them", "Linear momentum, because no external force acts on the planet", "Kinetic energy, because the Sun's pull is always at right angles to the planet's velocity", "Angular momentum about the Sun, because the Sun's pull on the planet has a constant size"],
      r"The gravitational force points along the line to the Sun, so its torque about the Sun is zero and the angular momentum $\vec L$ is constant. The area swept per unit time is $\dfrac{L}{2m}$, so it is constant too. On an ellipse the planet's momentum and its kinetic energy do change, and so does the size of the force.",
      only(max(ang) - min(ang) < 1e-6 and max(pull) > 1.5 * min(pull), max(spd) - min(spd) < .01, max(spd) - min(spd) < .01, max(pull) - min(pull) < .01))
    q("11-07.3", 2, "Two particles of masses $m$ and $4m$ are fixed at a distance $d$ from each other. At what distance from the mass $m$, on the line between them, is the net gravitational force on a third particle zero?",
      [r"$\dfrac d3$", r"$\dfrac{2d}3$", r"$\dfrac d5$", r"$\dfrac d2$"],
      r"The two pulls are opposite and must be equal: $\dfrac{Gm}{x^2}=\dfrac{4Gm}{(d-x)^2}$. Taking square roots, $d-x=2x$, so $x=\dfrac d3$. The point is closer to the lighter mass.",
      num(root(lambda x: 1 / x ** 2 - 4 / (1 - x) ** 2, .01, .99), 1 / 3, 2 / 3, 1 / 5, 1 / 2))
    def ring(z, shell=1, radius=1, rings=4000):  # pull at distance z from the centre of a thin shell
        f = 0
        for i in range(rings):
            th = (i + .5) * pi / rings
            dz = z - radius * cos(th)
            f += shell * sin(th) / 2 * (pi / rings) * dz / (radius ** 2 * sin(th) ** 2 + dz * dz) ** 1.5
        return f
    q("11-07.3", 2, "A thin uniform spherical shell has mass $M$ and radius $R$. A particle of mass $M$ is fixed at its centre. What is the gravitational force on a particle of mass $m$ placed inside, at distance $\\dfrac R2$ from the centre?",
      [r"$\dfrac{4GMm}{R^2}$", r"$\dfrac{8GMm}{R^2}$", r"$\dfrac{GMm}{4R^2}$", "Zero"],
      r"A uniform shell exerts no force on a particle inside it. Only the central mass acts: $\dfrac{GMm}{(R/2)^2}=\dfrac{4GMm}{R^2}$. Counting the shell as well would give the wrong value $\dfrac{8GMm}{R^2}$, which treats the shell as if the point were outside it.",
      num(ring(.5) + 1 / .5 ** 2, 4, 8, 1 / 4, 0, tol=1e-3))
    pull = sum((p / abs(p)) / abs(p) ** 2 for p in (complex(1, 0), complex(.5, sqrt(3) / 2)))
    q("11-07.3", 2, "Three particles, each of mass $m$, are at the corners of an equilateral triangle of side $a$. What is the magnitude of the gravitational force on one of them due to the other two?",
      [r"$\dfrac{\sqrt3Gm^2}{a^2}$", r"$\dfrac{2Gm^2}{a^2}$", r"$\dfrac{Gm^2}{a^2}$", r"$\dfrac{\sqrt2Gm^2}{a^2}$"],
      r"Each of the other two pulls with $F=\dfrac{Gm^2}{a^2}$, and the angle between these pulls is $60^\circ$. The resultant is $2F\cos30^\circ=\sqrt3F$, pointing to the middle of the opposite side.",
      num(abs(pull), sqrt(3), 2, 1, sqrt(2)))
    n("11-07.4", 1, r"In an experiment to measure $G$, a large lead ball of mass $100\ \text{kg}$ is placed with its centre $0.20\ \text{m}$ from the centre of a small ball of mass $0.50\ \text{kg}$. What is the gravitational force between them? ($G=6.67\times10^{-11}\ \text{N m}^2\,\text{kg}^{-2}$.)", r"\text{N}",
      [r"8.3\times10^{-8}", r"1.7\times10^{-8}", r"3.3\times10^{-9}", r"8.3\times10^{-6}"],
      r"$F=\dfrac{GMm}{d^2}=\dfrac{6.67\times10^{-11}\times100\times0.50}{0.20^2}=8.3\times10^{-8}\ \text{N}$. The force is tiny, which is why a very sensitive method, the twist of a thin wire, is needed to measure $G$.",
      exp(log(6.67) - 11 * log(10) + log(50) - 2 * log(.2)), tol=6e-3)
    q("11-07.4", 2, r"In Cavendish's experiment, two large spheres attract two small spheres fixed at the ends of a light bar that hangs from a thin wire. The bar settles at a small angle of twist $\theta$. If the masses of all four spheres are doubled and nothing else is changed, what will the angle of twist be? (Treat the distance between each large and small sphere as unchanged.)",
      [r"$4\theta$", r"$2\theta$", r"$\theta$", r"$\dfrac\theta4$"],
      r"In equilibrium the restoring torque of the wire, proportional to $\theta$, balances the gravitational torque $\dfrac{GMm}{d^2}L$, where $L$ is the length of the bar. Doubling both $M$ and $m$ makes the gravitational torque 4 times as large, and so the twist.",
      num(root(lambda th: th - 2 * 2 * .1, 0, 1) / root(lambda th: th - .1, 0, 1), 4, 2, 1, 1 / 4))
    gdim = FORCE * M ** 2 / KG ** 2
    q("11-07.4", 2, r"A student obtains $G=6.67\times10^{-11}$ in SI units. In terms of base units, what is the unit of this number?",
      [r"$\text{m}^3\,\text{kg}^{-1}\,\text{s}^{-2}$", r"$\text{m}^2\,\text{kg}^{-1}\,\text{s}^{-2}$", r"$\text{m}^3\,\text{kg}^{-2}\,\text{s}^{-2}$", r"$\text{m}\,\text{s}^{-2}$"],
      r"From $F=\dfrac{Gm_1m_2}{r^2}$, the unit of $G$ is $\text{N m}^2\,\text{kg}^{-2}$. Put $1\ \text{N}=1\ \text{kg m s}^{-2}$ to get $\text{m}^3\,\text{kg}^{-1}\,\text{s}^{-2}$. The unit $\text{m s}^{-2}$ belongs to $g$, which is a different quantity.",
      only(*(gdim == M ** a * KG ** b * S ** -2 for a, b in ((3, -1), (2, -1), (3, -2), (1, 0)))))
    q("11-07.5", 1, "A planet has 8 times the mass of Earth and twice its radius. What is the acceleration due to gravity on its surface, if $g$ is the value on Earth?",
      ["$2g$", "$4g$", "$g$", "$32g$"], r"$g=\dfrac{GM}{R^2}$, so the new value is $\dfrac{8}{2^2}g=2g$.",
      num(ring(2.2, shell=8, radius=2) / ring(1.1), 2, 4, 1, 32, tol=1e-3))
    n("11-07.5", 2, r"The radius of Earth is $6.4\times10^6\ \text{m}$, $g=9.8\ \text{m s}^{-2}$ at its surface and $G=6.67\times10^{-11}\ \text{N m}^2\,\text{kg}^{-2}$. What mass of Earth do these values give?", r"\text{kg}",
      [r"6.0\times10^{24}", r"9.4\times10^{17}", r"3.9\times10^{31}", r"6.0\times10^{21}"],
      r"$g=\dfrac{GM}{R^2}$, so $M=\dfrac{gR^2}{G}=\dfrac{9.8\times(6.4\times10^6)^2}{6.67\times10^{-11}}=6.0\times10^{24}\ \text{kg}$. This is why the measurement of $G$ is often called weighing the Earth.",
      root(lambda m: 6.67e-11 * m / 6.4e6 ** 2 - 9.8, 1e20, 1e30), tol=6e-3)
    mass = lambda r: integral(lambda x: 4 * pi * x * x, 0, r)
    q("11-07.5", 2, "Two uniform planets are made of the same material. The radius of the second is 3 times the radius of the first. What is the ratio of the acceleration due to gravity at the surface of the second to that of the first?",
      ["3", "9", r"$\dfrac19$", "27"],
      r"For equal density, $M=\dfrac43\pi R^3\rho$, so $g=\dfrac{GM}{R^2}=\dfrac43\pi G\rho R$, which is proportional to $R$. The ratio is 3. Although $R^2$ is in the denominator, the mass grows as $R^3$.",
      num((mass(3) / 9) / mass(1), 3, 9, 1 / 9, 27))
    n("11-07.6", 2, r"By about what percentage is the acceleration due to gravity at a height of $32\ \text{km}$ smaller than at the surface of Earth? (Radius of Earth $=6400\ \text{km}$.)", r"\%",
      ["1.0", "0.5", "2.0", "0.1"], r"For $h\ll R$, $g(h)\approx g\left(1-\dfrac{2h}R\right)$. The decrease is $\dfrac{2\times32}{6400}=0.01$, about $1.0\%$. At a depth of $32\ \text{km}$ the decrease would be half as much, $0.5\%$.",
      100 * (1 - (6400 / 6432) ** 2), tol=.02)
    n("11-07.6", 1, r"A body weighs $800\ \text{N}$ at the surface of Earth. What would it weigh at the bottom of a shaft whose depth is one quarter of the radius of Earth? (Treat Earth as a sphere of uniform density.)", r"\text{N}",
      [600, 200, 450, 512], r"Only the sphere of radius $r$ below the body pulls it, and its mass is proportional to $r^3$. So $g\propto\dfrac{r^3}{r^2}=r$. At $r=\dfrac34R$ the weight is $\dfrac34\times800=600\ \text{N}$.",
      800 * (mass(.75) / .75 ** 2) / mass(1))
    q("11-07.7", 2, "What is the least energy needed to raise a body of mass $m$ from the surface of Earth to a height equal to the radius $R$ of Earth? ($g$ is the acceleration due to gravity at the surface.)",
      [r"$\dfrac{mgR}2$", "$mgR$", r"$\dfrac{mgR}4$", "$2mgR$"],
      r"The change in potential energy is $-\dfrac{GMm}{2R}+\dfrac{GMm}{R}=\dfrac{GMm}{2R}=\dfrac{mgR}2$, using $GM=gR^2$. The formula $mgh$ is not valid here, because the force becomes weaker as the body rises.",
      num(integral(lambda r: 1 / r ** 2, 1, 2), 1 / 2, 1, 1 / 4, 2))
    q("11-07.7", 2, "Three particles, each of mass $m$, are at the corners of an equilateral triangle of side $a$. How much work must an external agent do to move them very far from each other?",
      [r"$\dfrac{3Gm^2}{a}$", r"$\dfrac{6Gm^2}{a}$", r"$\dfrac{2Gm^2}{a}$", r"$-\dfrac{3Gm^2}{a}$"],
      r"There are three pairs, each with potential energy $-\dfrac{Gm^2}a$, so the system has $-\dfrac{3Gm^2}a$. Very far apart it is zero. The work needed is the increase, $+\dfrac{3Gm^2}a$. Each pair must be counted only once.",
      num(integral(lambda u: 1, 0, 1) + integral(lambda u: 2, 0, 1), 3, 6, 2, -3))
    n("11-07.8", 2, r"A planet has the same acceleration due to gravity at its surface as Earth, but twice the radius. The escape speed from Earth is $11.2\ \text{km s}^{-1}$. What is the escape speed from the planet?", r"\text{km s}^{-1}",
      [15.8, 22.4, 11.2, 7.9], r"$v_e=\sqrt{\dfrac{2GM}R}=\sqrt{2gR}$. With the same $g$ and twice the radius, $v_e=\sqrt2\times11.2=15.8\ \text{km s}^{-1}$.",
      11.2 * sqrt(integral(lambda u: 2 ** 2, 0, 1 / 2) / integral(lambda u: 1, 0, 1)), tol=5e-3)
    q("11-07.9", 1, "A satellite moves in a circular orbit at a height $3R$ above the surface of a planet of radius $R$. A second satellite moves in a circular orbit just above the surface. What is the ratio of the speed of the first to the speed of the second?",
      [r"$\dfrac12$", r"$\dfrac1{\sqrt3}$", r"$\dfrac14$", "$2$"],
      r"Gravity supplies the centripetal force: $\dfrac{GMm}{r^2}=\dfrac{mv^2}r$, so $v=\sqrt{\dfrac{GM}r}$. The distance from the centre is $R+3R=4R$, so the ratio is $\sqrt{\dfrac14}=\dfrac12$. Using the height $3R$ in place of $r$ gives the wrong answer $\dfrac1{\sqrt3}$.",
      num(root(lambda v: v * v / 4 - 1 / 16, 0, 5), 1 / 2, 1 / sqrt(3), 1 / 4, 2))
    n("11-07.9", 2, r"A small moon moves round a planet in a circle of radius $1.0\times10^7\ \text{m}$ with a period of $1.0\times10^4\ \text{s}$. What is the mass of the planet? ($G=6.67\times10^{-11}\ \text{N m}^2\,\text{kg}^{-2}$.)", r"\text{kg}",
      [r"5.9\times10^{24}", r"1.5\times10^{23}", r"5.9\times10^{17}", r"9.4\times10^{23}"],
      r"$\dfrac{GMm}{r^2}=m\left(\dfrac{2\pi}T\right)^2r$ gives $M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{39.5\times10^{21}}{6.67\times10^{-11}\times10^8}=5.9\times10^{24}\ \text{kg}$. The mass of the moon cancels, so it cannot be found in this way.",
      root(lambda m: 2 * pi * 1e7 / sqrt(6.67e-11 * m / 1e7) - 1e4, 1e20, 1e27), tol=6e-3)
    q("11-07.10", 1, r"A satellite in a circular orbit has kinetic energy $4\times10^9\ \text{J}$. What are its potential energy and its total energy? (The potential energy is zero at infinity.)",
      [r"$-8\times10^9\ \text{J}$ and $-4\times10^9\ \text{J}$", r"$-4\times10^9\ \text{J}$ and $0$", r"$8\times10^9\ \text{J}$ and $12\times10^9\ \text{J}$", r"$-2\times10^9\ \text{J}$ and $2\times10^9\ \text{J}$"],
      r"$K=\dfrac{GMm}{2r}$ and $U=-\dfrac{GMm}r=-2K=-8\times10^9\ \text{J}$. The total is $K+U=-K=-4\times10^9\ \text{J}$. It is negative because the satellite is bound to Earth.",
      (lambda k, u: only(*(isclose(u / k, a / 4) and isclose((u + k) / k, b / 4, abs_tol=1e-9) for a, b in ((-8, -4), (-4, 0), (8, 12), (-2, 2)))))(.5 * sqrt(1 / 3) ** 2, -1 / 3))
    k, u = lambda r: 1 / (2 * r), lambda r: -1 / r
    q("11-07.10", 2, "Thin air slowly removes energy from a satellite in a nearly circular low orbit, and the satellite moves gradually to smaller orbits. How do its speed and its potential energy change?",
      ["The speed increases and the potential energy decreases", "The speed decreases and the potential energy decreases", "The speed decreases and the potential energy increases", "The speed increases and the potential energy increases"],
      r"The total energy $-\dfrac{GMm}{2r}$ falls, so $r$ becomes smaller. Then $K=\dfrac{GMm}{2r}$ increases, and the satellite moves faster. The potential energy $-\dfrac{GMm}r$ falls by twice the rise in kinetic energy. The difference is the energy lost to the air.",
      only(k(.9) > k(1) and u(.9) < u(1), k(.9) < k(1) and u(.9) < u(1), k(.9) < k(1) and u(.9) > u(1), k(.9) > k(1) and u(.9) > u(1)))

    # ------------------------------------------------------------ 8 Mechanical Properties of Solids
    n("11-08.2", 1, r"Two round rods hang from a ceiling, and equal loads are attached to their lower ends. The first rod has a diameter of $2\ \text{mm}$ and the second $6\ \text{mm}$. The weights of the rods are negligible. What is the ratio of the tensile stress in the first rod to that in the second?", "",
      [9, 3, 1, 0.33], r"Stress is force divided by the area of cross-section. The force is the same, and the area is proportional to the square of the diameter. The ratio is $\left(\dfrac62\right)^2=9$.",
      (1 / integral(lambda r: 2 * pi * r, 0, 1)) / (1 / integral(lambda r: 2 * pi * r, 0, 3)))
    q("11-08.2", 2, r"Three deformations are made: (P) a $2\ \text{m}$ wire becomes $1\ \text{mm}$ longer; (Q) a block $10\ \text{cm}$ high has its top face pushed $0.1\ \text{mm}$ sideways relative to its fixed bottom face; (R) the volume of a $500\ \text{cm}^3$ ball decreases by $1\ \text{cm}^3$. Which list gives these in order of increasing strain?",
      ["P, Q, R", "R, Q, P", "Q, P, R", "P, R, Q"],
      r"Every strain is a change divided by the original value. P: $\dfrac{1\ \text{mm}}{2000\ \text{mm}}=0.5\times10^{-3}$ (longitudinal). Q: $\dfrac{0.1\ \text{mm}}{100\ \text{mm}}=1\times10^{-3}$ (shearing). R: $\dfrac{1}{500}=2\times10^{-3}$ (volume). None of them has a unit.",
      (lambda s: only(*("".join(sorted(s, key=s.get)) == o for o in ("PQR", "RQP", "QPR", "PRQ"))))({"P": 1e-3 / 2, "Q": tan(asin(1e-4 / .1)), "R": 1 - 499 / 500}))
    n("11-08.3", 1, r"A wire obeys Hooke's law. A load of $40\ \text{N}$ stretches it by $2.0\ \text{mm}$. What total stretch does a load of $65\ \text{N}$ produce, if the limit of proportionality is not passed?", r"\text{mm}",
      ["3.25", "1.25", "5.25", "2.50"], r"Within the limit, stress is proportional to strain, so for the same wire the stretch is proportional to the load: $\dfrac{65}{40}\times2.0=3.25\ \text{mm}$.",
      sum(2 / 40 for _ in range(65)))
    data = {10: 1.0, 20: 2.0, 30: 3.0, 40: 4.6, 50: 7.5}
    limit = max(w for w in data if all(isclose(data[k] / k, .1) for k in data if k <= w))
    q("11-08.3", 1, r"Loads of 10, 20, 30, 40 and 50 N stretch a wire by 1.0, 2.0, 3.0, 4.6 and 7.5 mm respectively. Up to which of these loads do the readings follow Hooke's law?",
      [r"$30\ \text{N}$", r"$10\ \text{N}$", r"$40\ \text{N}$", r"$50\ \text{N}$"],
      r"Hooke's law needs a constant ratio of stretch to load. The ratio is $0.10\ \text{mm N}^{-1}$ for 10, 20 and 30 N. It is $0.115$ at 40 N and $0.15$ at 50 N, so the law has failed there. An increase of stretch with load is not enough; the increase must be in proportion.",
      only(*(limit == w for w in (30, 10, 40, 50))))
    q("11-08.3", 2, "Which statement about Hooke's law is correct?",
      ["It is an experimental law that holds for small deformations of many, but not all, materials", "It is a universal law, like conservation of energy, and holds for every solid at every strain", "It says that the stress in a body equals its strain", "It holds for a solid as long as the solid returns to its original shape"],
      r"Hooke's law, stress $\propto$ strain, was found by experiment and holds for small strains of most materials. The constant of proportionality, the modulus of elasticity, has the unit of stress. A body can return to its original shape and still not obey the law: rubber does this over a large range of strain.",
      "NCERT 11-08.3: Hooke’s law is an empirical law")
    q("11-08.4", 1, "A metal wire is stretched beyond its yield point, but it does not break. The load is then removed completely. What is the state of the wire?",
      ["The stress is zero, but some strain remains", "Both the stress and the strain are zero", "The strain is zero, but some stress remains", "Both the stress and the strain keep the values they had under the load"],
      "Up to the yield point (elastic limit) the wire returns to its original length. Beyond it, the deformation is partly plastic. With the load removed the stress is zero, but the wire stays a little longer than before. This is called a permanent set.",
      "NCERT 11-08.4: The material is said to have a permanent set")
    curve = {"P": (200, .002, .30), "Q": (100, .002, .004)}  # modulus in GPa, strain at yield, strain at fracture
    stiff, duct = max(curve, key=lambda c: curve[c][0]), max(curve, key=lambda c: curve[c][2])
    q("11-08.4", 2, "The stress-strain curve of metal P has a steeper straight part than that of metal Q. The curve of P goes on for a long way after the yield point before fracture, but Q breaks soon after its yield point. Which conclusion is correct?",
      ["P has the larger Young's modulus and is more ductile", "P has the larger Young's modulus and is more brittle", "Q has the larger Young's modulus and is more ductile", "Q has the larger Young's modulus and is more brittle"],
      "Young's modulus is the slope of the straight part, stress divided by strain, so P has the larger value. A long plastic region before fracture means that a material can be drawn out a lot, so P is ductile. A material that breaks soon after yielding is brittle.",
      only(*((stiff, duct) == x for x in (("P", "P"), ("P", "Q"), ("Q", "Q"), ("Q", "P")))))
    q("11-08.4", 2, "A rubber band can be stretched to several times its length and still returns to its original shape. What does its stress-strain curve look like, compared with that of a metal?",
      ["It has a very large elastic region, most of which is not a straight line", "It has a very large elastic region, which is a straight line throughout", "It has a very small elastic region followed by a long plastic region", "It is a straight line that is steeper than that of the metal"],
      "Materials such as rubber are called elastomers. They return to their original shape even after very large strains, so their elastic region is large. In most of it, stress is not proportional to strain, so Hooke's law is not obeyed. A steeper line would mean that rubber is harder to stretch than a metal.",
      "NCERT 11-08.4: does not obey Hooke’s law over most of the region")
    n("11-08.6", 2, r"A crane must lift loads of up to $6000\ \text{kg}$. The yield strength of the steel of its rope is $3.0\times10^8\ \text{Pa}$, and for safety the stress must not be more than one tenth of this. What is the smallest area of cross-section the rope can have? " + G10, r"\text{cm}^2",
      [20, 2, 200, 6.7], r"The allowed stress is $3.0\times10^7\ \text{Pa}$. The area is $\dfrac{6000\times10}{3.0\times10^7}=2.0\times10^{-3}\ \text{m}^2=20\ \text{cm}^2$. Such a rope is made of many thin wires braided together, because a single rod this thick would not bend.",
      root(lambda A: 60000 / (A * 1e-4) - 3e7, .1, 1e4))
    n("11-08.6", 2, r"At the base of a mountain, the shearing stress in the rock is about $h\rho g$, where $h$ is the height of the mountain. The rock begins to flow when this exceeds $3.0\times10^8\ \text{Pa}$. On a planet with $g=4.0\ \text{m s}^{-2}$ and rock of density $3.0\times10^3\ \text{kg m}^{-3}$, about how high can a mountain be?", r"\text{km}",
      [25, 10, 100, 2.5], r"$h=\dfrac{3.0\times10^8}{3.0\times10^3\times4.0}=2.5\times10^4\ \text{m}=25\ \text{km}$. On Earth, with $g\approx10\ \text{m s}^{-2}$, the same rock allows only about $10\ \text{km}$. Weaker gravity allows higher mountains.",
      root(lambda h: 3e3 * 4 * h * 1000 - 3e8, 0, 1000))

    # ------------------------------------------------------------ 9 Mechanical Properties of Fluids
    q("11-09.3", 1, "Why can two streamlines never cross in a steady flow?",
      ["A fluid particle arriving at the crossing point would have two possible directions of velocity", "The pressure would be zero at the crossing point", "Fluid particles on different streamlines repel each other", "The speed of the fluid must be the same at every point of a steady flow"],
      "The tangent to a streamline gives the direction of the velocity at that point. At a crossing there would be two directions, so a particle could go either way, and the flow would not be steady. In a steady flow the speed may differ from point to point; it only stays constant in time at each point.",
      "NCERT 11-09.3: No two streamlines can cross")
    n("11-09.3", 2, r"Water comes out of a tap vertically downwards at $1.0\ \text{m s}^{-1}$ in a smooth stream. The area of cross-section of the stream at the tap is $2.0\ \text{cm}^2$. What is its area $15\ \text{cm}$ below the tap? " + G10, r"\text{cm}^2",
      ["1.0", "2.0", "0.50", "1.4"], r"The falling water speeds up: $v^2=1.0^2+2\times10\times0.15=4.0$, so $v=2.0\ \text{m s}^{-1}$. The volume passing each second is the same, $A_1v_1=A_2v_2$, so $A_2=\dfrac{2.0\times1.0}{2.0}=1.0\ \text{cm}^2$.",
      2 / run(lambda t, x, v: 10, 0, 1, lambda t, x, v: x >= .15, h=1e-5)[2], tol=1e-3)
    n("11-09.3", 2, r"Water flows at $3\ \text{m s}^{-1}$ through a pipe of cross-section $8\ \text{cm}^2$. The pipe divides into two branches, each with a cross-section of $3\ \text{cm}^2$. The flow is the same in both branches. What is the speed of the water in each branch?", MS,
      [4, 8, 3, 2.25], r"The volume flowing per second is conserved: $8\times3=2\times3\times v$, so $v=4\ \text{m s}^{-1}$. The total cross-section of the branches, $6\ \text{cm}^2$, is smaller than that of the main pipe, so the water speeds up.",
      root(lambda v: 8 * 3 - (3 * v + 3 * v), 0, 100))
    n("11-09.4", 2, r"Water flows steadily through a horizontal pipe. At a wide part its speed is $2\ \text{m s}^{-1}$, and at a narrow part $4\ \text{m s}^{-1}$. By how much is the pressure at the narrow part lower than at the wide part? (Ignore viscosity. Density of water $=1000\ \text{kg m}^{-3}$.)", r"\text{Pa}",
      [6000, 2000, 12000, 8000], r"At equal heights, $P+\dfrac12\rho v^2$ is constant. $P_1-P_2=\dfrac12\times1000\times(4^2-2^2)=6000\ \text{Pa}$. The squares are subtracted, not the speeds: $\dfrac12\rho(4-2)^2$ would give the wrong value $2000\ \text{Pa}$.",
      integral(lambda v: 1000 * v, 2, 4))
    n("11-09.4", 2, r"A storm wind blows horizontally at $30\ \text{m s}^{-1}$ over a flat roof of area $200\ \text{m}^2$. The air inside the house is still and at the outside atmospheric pressure. Density of air $=1.2\ \text{kg m}^{-3}$. What is the net upward force on the roof due to the air?", r"\text{N}",
      [r"1.08\times10^{5}", r"2.16\times10^{5}", r"5.4\times10^{2}", r"3.6\times10^{3}"],
      r"Fast air has a lower pressure. The pressure above the roof is lower by $\dfrac12\rho v^2=\dfrac12\times1.2\times30^2=540\ \text{Pa}$. The larger pressure inside pushes the roof upwards with $540\times200=1.08\times10^5\ \text{N}$.",
      200 * integral(lambda v: 1.2 * v, 0, 30))
    n("11-09.5", 2, r"A flat plate of area $0.020\ \text{m}^2$ lies on an oil film $1.0\ \text{mm}$ thick that covers a level table. The oil has viscosity $1.5\ \text{Pa s}$. What horizontal force keeps the plate moving at a steady $0.050\ \text{m s}^{-1}$?", r"\text{N}",
      ["1.5", "0.0015", "0.030", "15"], r"The oil touching the table is at rest, and the oil touching the plate moves with it, so the velocity gradient is $\dfrac{0.050}{1.0\times10^{-3}}=50\ \text{s}^{-1}$. $F=\eta A\dfrac vl=1.5\times0.020\times50=1.5\ \text{N}$. At steady speed this balances the pull.",
      root(lambda F: F / .02 - 1.5 * diff(lambda y: .05 * y / 1e-3, 5e-4), 0, 100))
    q("11-09.5", 1, "Honey and air are both warmed. What happens to their viscosities?",
      ["That of honey decreases and that of air increases", "Both decrease", "Both increase", "That of honey increases and that of air decreases"],
      "Warming a liquid weakens the hold of the molecules on their neighbours, so its layers slide more easily: warm honey flows faster. In a gas, viscosity comes from molecules carrying momentum between layers. They move faster when the gas is warmer, so the viscosity increases.",
      "NCERT 11-09.5: The viscosity of liquids decreases with")
    n("11-09.6", 2, r"The surface tension of a soap solution is $0.030\ \text{N m}^{-1}$. By how much is the pressure inside a soap bubble of radius $2.0\ \text{cm}$ greater than the pressure outside?", r"\text{Pa}",
      ["6.0", "3.0", "12", "0.060"], r"A soap bubble has two surfaces, one inside and one outside. The excess pressure is $\dfrac{4S}r=\dfrac{4\times0.030}{0.020}=6.0\ \text{Pa}$. The formula $\dfrac{2S}r$ is for a drop, or for an air bubble in a liquid, which has only one surface.",
      diff(lambda r: 2 * .03 * 4 * pi * r * r, .02) / (4 * pi * .02 ** 2))

    # ------------------------------------------------------------ 10 Thermal Properties of Matter
    q("11-10.2", 1, r"A $1\ \text{kg}$ iron ball at $60^\circ\text{C}$ is put in contact with a $10\ \text{kg}$ iron block at $40^\circ\text{C}$. Which way does heat flow, and why?",
      ["From the ball to the block, because the ball is at the higher temperature", "From the block to the ball, because the block has more internal energy", "There is no flow, because both are made of iron", "From the block to the ball, because the block has the larger mass"],
      "The direction of heat flow depends only on temperature: from the hotter body to the colder one. The larger block may contain more internal energy in all, but this does not decide the direction. The flow stops when the temperatures are equal.",
      "NCERT 11-10.2: by virtue of temperature difference")
    q("11-10.2", 1, "In which of these is the body warmed by a transfer of heat to it?",
      ["A cold spoon becomes warm in a cup of hot tea", "Your hands become warm when you rub them together", "The air in a bicycle pump becomes warm when it is compressed quickly", "A nail becomes warm when it is hammered"],
      "Heat is energy that passes from one body to another because of a difference in temperature. This happens between the tea and the spoon. In the other three cases the temperature rises because work is done on the body: against friction, by the piston, or by the hammer.",
      "NCERT 11-10.2: by virtue of temperature difference")
    room, bodies = 30, {"tea": 80, "water": 5}
    gains = {b: room - t for b, t in bodies.items()}
    q("11-10.2", 1, r"A cup of tea at $80^\circ\text{C}$ and a glass of water at $5^\circ\text{C}$ stand on a table in a large room at $30^\circ\text{C}$. What happens in the next few hours?",
      [r"The tea gives heat to the room, the water takes heat from it, and both reach $30^\circ\text{C}$", r"Both give heat to the room, and both reach a temperature below $30^\circ\text{C}$", r"The tea gives heat to the room, but the water stays at $5^\circ\text{C}$", r"Both reach the average of their temperatures, $42.5^\circ\text{C}$"],
      r"Each body exchanges heat with its surroundings until the temperatures are equal. The tea is hotter than the room, so it loses heat. The water is colder, so it gains heat. The room is so large that its own temperature hardly changes, and both end at $30^\circ\text{C}$.",
      only(gains["tea"] < 0 < gains["water"], gains["tea"] < 0 and gains["water"] < 0, gains["water"] == 0, room == 42.5))
    n("11-10.3", 2, "At what temperature do a Celsius thermometer and a Fahrenheit thermometer show the same number?", r"^\circ",
      [-40, 0, 32, -32], r"The scales are related by $\dfrac{t_F-32}{180}=\dfrac{t_C}{100}$. Put $t_F=t_C=t$: $100t-3200=180t$, so $t=-40^\circ$.",
      root(lambda c: 32 + (212 - 32) * c / 100 - c, -300, 100))
    n("11-10.3", 1, r"During a day the temperature rises by $15\ ^\circ\text{C}$. What is this rise on the Fahrenheit scale?", r"^\circ\text{F}",
      [27, 59, 15, 8.3], r"The interval between the ice point and the steam point is 100 degrees on the Celsius scale and 180 on the Fahrenheit scale. A rise of $15\ ^\circ\text{C}$ is $15\times\dfrac{180}{100}=27\ ^\circ\text{F}$. For a difference in temperature, 32 is not added; $59\ ^\circ\text{F}$ is the reading that corresponds to $15\ ^\circ\text{C}$.",
      (lambda f: f(35) - f(20))(lambda c: 32 + 1.8 * c))
    n("11-10.4", 1, r"The pressure in a constant-volume gas thermometer is $6.0\times10^4\ \text{Pa}$ when its bulb is in melting ice (273 K). In a warm liquid the pressure is $7.5\times10^4\ \text{Pa}$. What is the temperature of the liquid, to the nearest kelvin?", r"\text{K}",
      [341, 218, 288, 298], r"At constant volume, the pressure of a gas is proportional to its absolute temperature: $T=273\times\dfrac{7.5}{6.0}=341\ \text{K}$, which is $68^\circ\text{C}$.",
      root(lambda T: 6e4 / 273 * T - 7.5e4, 100, 1000), tol=2e-3)
    q("11-10.4", 1, "Two accurate liquid-in-glass thermometers with different liquids can differ slightly at some temperatures between the fixed points. Constant-volume thermometers with different gases at low density agree with each other. Why?",
      ["All gases at low density expand with temperature in the same way, but liquids do not", "Gases have no mass, so they do not affect the reading", "The volume of a gas does not depend on temperature, but the volume of a liquid does", "Gas thermometers are not affected by the pressure of the gas"],
      r"Different liquids expand in slightly different ways between the ice point and the steam point. All low-density gases follow the same relation, $PV=\mu RT$. So the reading does not depend on which gas is used, and gas thermometers are a good basis for the absolute scale.",
      "NCERT 11-10.4: the same readings regardless of which gas is")
    q("11-10.4", 2, r"A fixed amount of an ideal gas has volume $V$ at $27^\circ\text{C}$. It is heated to $127^\circ\text{C}$ and its pressure is doubled. What is its new volume?",
      [r"$\dfrac{2V}3$", r"$\dfrac{8V}3$", r"$\dfrac{3V}8$", "$2.35V$"],
      r"$\dfrac{PV}T$ is constant. The absolute temperatures are $300\ \text{K}$ and $400\ \text{K}$, so $V'=V\times\dfrac{400}{300}\times\dfrac12=\dfrac{2V}3$. Celsius values must not be used in the gas equation; they would give $2.35V$.",
      num((1 * R * 400 / 2e5) / (1 * R * 300 / 1e5), 2 / 3, 8 / 3, 3 / 8, 127 / 27 / 2))
    n("11-10.5", 2, r"A steel rod is held between two rigid walls so that it cannot expand. It has no stress at $20^\circ\text{C}$. What is the stress in it at $45^\circ\text{C}$? (Coefficient of linear expansion $=1.2\times10^{-5}\ \text{K}^{-1}$, Young's modulus $=2.0\times10^{11}\ \text{Pa}$.)", r"\text{Pa}",
      [r"6.0\times10^{7}", r"1.1\times10^{8}", r"2.4\times10^{6}", r"3.0\times10^{8}"],
      r"The walls stop a fractional expansion of $\alpha\Delta T=1.2\times10^{-5}\times25=3.0\times10^{-4}$, so the rod has a compressive strain of this size. The stress is $Y\times$ strain $=2.0\times10^{11}\times3.0\times10^{-4}=6.0\times10^7\ \text{Pa}$. The length of the rod does not matter.",
      root(lambda s: 3 * (1 + 1.2e-5 * 25) - 3 * s / 2e11 - 3, 0, 1e9), tol=1e-3)
    q("11-10.5", 2, r"A strong flask is filled to the brim with water at $4^\circ\text{C}$. Ignore the change in the volume of the flask itself. What happens if the flask is warmed to $10^\circ\text{C}$, and what happens if instead it is cooled to $1^\circ\text{C}$?",
      ["Water overflows in both cases", "Water overflows on warming, and the level falls on cooling", "The level falls on warming, and water overflows on cooling", "The level falls in both cases"],
      r"Water has its greatest density at $4^\circ\text{C}$, so a given mass has its least volume there. Whether it is warmed or cooled from $4^\circ\text{C}$, it expands and overflows. This is why lakes freeze from the top: water colder than $4^\circ\text{C}$ is less dense and stays at the surface.",
      "NCERT 11-10.5: water has the maximum density at 4 °C")
    n("11-10.6", 2, r"A heater of power $200\ \text{W}$ warms $0.50\ \text{kg}$ of a liquid from $25^\circ\text{C}$ to $45^\circ\text{C}$ in $100\ \text{s}$. Heat losses and the heat capacity of the container are negligible. What is the specific heat capacity of the liquid?", r"\text{J kg}^{-1}\,\text{K}^{-1}",
      [2000, 1000, 500, 889], r"The heat supplied is $200\times100=2.0\times10^4\ \text{J}$. $s=\dfrac{\Delta Q}{m\Delta T}=\dfrac{2.0\times10^4}{0.50\times20}=2000\ \text{J kg}^{-1}\,\text{K}^{-1}$. The rise in temperature is $20\ \text{K}$; the final temperature itself is not used.",
      root(lambda s: .5 * s * 20 / 200 - 100, 1, 1e5))
    q("11-10.6", 1, "Which property of water makes it a good coolant for a car engine, and also makes the sea warm up more slowly than the land?",
      ["Its high specific heat capacity", "Its low density compared with metals", "Its large latent heat of fusion", "Its low viscosity"],
      "Water has a very high specific heat capacity, about 4200 J for each kilogram and kelvin. So a given mass of water can take in a lot of heat with only a small rise in temperature. The latent heat of fusion matters only when ice melts.",
      "NCERT 11-10.6: highest specific heat capacity compared")
    n("11-10.6", 2, r"The specific heat capacity of copper is $390\ \text{J kg}^{-1}\,\text{K}^{-1}$ and its molar mass is $64\ \text{g mol}^{-1}$. How much heat is needed to raise the temperature of $2$ moles of copper by $10\ \text{K}$, to the nearest joule?", r"\text{J}",
      [499, 250, 7800, 61], r"The mass is $2\times0.064=0.128\ \text{kg}$. $\Delta Q=ms\Delta T=0.128\times390\times10=499\ \text{J}$. In terms of moles, the molar specific heat capacity is $0.064\times390=25\ \text{J mol}^{-1}\,\text{K}^{-1}$.",
      sum(.390 * 64 for _ in range(20)), tol=2e-3)
    n("11-10.7", 2, r"A $0.50\ \text{kg}$ piece of metal at $100^\circ\text{C}$ is dropped into $0.30\ \text{kg}$ of water at $20^\circ\text{C}$ in a calorimeter of heat capacity $140\ \text{J K}^{-1}$. The final temperature is $30^\circ\text{C}$. No heat is lost. What is the specific heat capacity of the metal? (For water it is $4200\ \text{J kg}^{-1}\,\text{K}^{-1}$.)", r"\text{J kg}^{-1}\,\text{K}^{-1}",
      [400, 360, 280, 800], r"Heat lost by the metal = heat gained by the water and the calorimeter. $0.50\times s\times70=(0.30\times4200+140)\times10=14000$, so $s=400\ \text{J kg}^{-1}\,\text{K}^{-1}$. Leaving out the calorimeter would give 360.",
      root(lambda s: (.5 * s * 100 + (.3 * 4200 + 140) * 20) / (.5 * s + .3 * 4200 + 140) - 30, 1, 5000))
    mix = lambda sa, a, sb, b: (sa * a + sb * b) / (sa + sb)
    sb = root(lambda s: mix(1, 12, s, 20) - 16, .01, 100)
    sc = root(lambda s: mix(sb, 20, s, 28) - 23, .01, 100)
    n("11-10.7", 3, r"Three liquids A, B and C are at $12^\circ\text{C}$, $20^\circ\text{C}$ and $28^\circ\text{C}$. Equal masses of A and B mixed together reach $16^\circ\text{C}$. Equal masses of B and C mixed together reach $23^\circ\text{C}$. What temperature do equal masses of A and C reach? (No heat is lost and there are no reactions.)", r"^\circ\text{C}",
      [18, 20, 19.5, 22], r"A and B: $s_A(16-12)=s_B(20-16)$, so $s_A=s_B$. B and C: $s_B(23-20)=s_C(28-23)$, so $s_C=\dfrac35s_B$. A and C: $s_A(T-12)=\dfrac35s_A(28-T)$, so $5T-60=84-3T$ and $T=18^\circ\text{C}$.",
      mix(1, 12, sc, 28))
    q("11-10.8", 2, r"Ice at $0^\circ\text{C}$ is heated by a heater of constant power. It melts, and the water then warms to $100^\circ\text{C}$. What is the ratio of the time taken for melting to the time taken for warming the water? (Latent heat of fusion $=80\ \text{cal g}^{-1}$, specific heat capacity of water $=1\ \text{cal g}^{-1}\,^\circ\text{C}^{-1}$. No heat is lost.)",
      ["$4:5$", "$5:4$", "$1:1$", "$1:80$"],
      r"For each gram, melting needs $80\ \text{cal}$ and warming needs $1\times100=100\ \text{cal}$. At constant power the times are in the same ratio: $80:100=4:5$. While the ice melts the temperature stays at $0^\circ\text{C}$, although heat is being supplied all the time.",
      num((50 * 80 / 7) / sum(50 * 1 / 7 for _ in range(100)), 4 / 5, 5 / 4, 1, 1 / 80))
    q("11-10.8", 1, "Why does food take longer to cook in an open pan of boiling water high in the mountains than at sea level?",
      ["The air pressure is lower, so water boils at a lower temperature", "The air pressure is lower, so water boils at a higher temperature", "The air is colder, so the water never boils", "The latent heat of vaporisation of water is zero at high altitude"],
      r"Water boils at the temperature at which its vapour pressure equals the pressure of the air above it. In the mountains this pressure is lower, so water boils below $100^\circ\text{C}$ and cannot get hotter than this in an open pan. A pressure cooker does the opposite: it raises the pressure and so the boiling point.",
      "NCERT 11-10.8: explains why cooking is difficult on hills")
    q("11-10.9", 1, "On a sunny afternoon at the coast, a breeze usually blows from the sea towards the land. What is the cause?",
      ["The land becomes hotter than the sea, the air above it rises, and cooler air from the sea takes its place", "The sea becomes hotter than the land, the air above it rises, and pushes air towards the land", "Heat is conducted through the air from the sea to the land and carries the air with it", "Radiation from the Sun pushes the air towards the land"],
      "This is natural convection. The land has a smaller specific heat capacity than water, so it warms up faster in sunlight. The air above it expands, becomes less dense and rises. Cooler, denser air from above the sea flows in. Conduction and radiation transfer heat without moving air as a whole.",
      "NCERT 11-10.9: creating a sea breeze near a large body of water")
    rate = lambda T: diff(lambda t: 20 + (T - 20) * exp(-.05 * t), 0)
    n("11-10.10", 1, r"A body in a room at $20^\circ\text{C}$ cools according to Newton's law of cooling. At $80^\circ\text{C}$ it cools at $3.0\ ^\circ\text{C}$ per minute. At what rate does it cool when its temperature is $50^\circ\text{C}$?", r"^\circ\text{C min}^{-1}",
      ["1.5", "1.9", "3.0", "0.75"], r"The rate of cooling is proportional to the difference from the surroundings. This is $60\ ^\circ\text{C}$ at first and $30\ ^\circ\text{C}$ later, so the rate falls to half: $1.5\ ^\circ\text{C}$ per minute. Using the ratio of the temperatures, $\dfrac{50}{80}$, would be wrong.",
      3 * rate(50) / rate(80))
    n("11-10.10", 2, r"In a room at $20^\circ\text{C}$, a pan of soup cools from $62^\circ\text{C}$ to $58^\circ\text{C}$ in 4 minutes. About how long does it take to cool from $42^\circ\text{C}$ to $38^\circ\text{C}$?", r"\text{minutes}",
      [8, 4, 6, 16], r"The average temperature is $60^\circ\text{C}$ in the first case, $40\ ^\circ\text{C}$ above the room. In the second it is $40^\circ\text{C}$, only $20\ ^\circ\text{C}$ above the room. The rate is half as large, so the same fall of $4\ ^\circ\text{C}$ takes about twice as long: 8 minutes.",
      4 * log(22 / 18) / log(42 / 38), tol=5e-3)

    # ------------------------------------------------------------ 11 Thermodynamics
    q("11-11.2", 1, "Two gases are in rigid vessels of different sizes. The vessels are separated only by a wall that conducts heat, and are insulated from everything else. After a long time, which quantity must have the same value for both gases?",
      ["Temperature", "Pressure", "Internal energy", "Number of molecules per unit volume"],
      "A conducting (diathermic) wall lets energy flow until the two systems are in thermal equilibrium. Thermal equilibrium means equal temperatures. The wall cannot move, so the pressures can stay different, and the internal energies depend also on the amounts of gas.",
      "NCERT 11-11.2: equilibrium, the temperatures of the two systems")
    q("11-11.2", 1, r"Gas A at $300\ \text{K}$ and gas B at $500\ \text{K}$ are in rigid vessels on the two sides of an adiabatic wall. The vessels are also insulated from the surroundings. What happens?",
      ["Neither gas changes: each keeps its own pressure and temperature", r"Both gases reach $400\ \text{K}$", "The pressures become equal, but the temperatures do not", "Heat flows slowly from B to A until the temperatures are equal"],
      "An adiabatic wall does not let heat pass. The vessels are rigid, so no work is done either. The energy of each gas is unchanged, and any pair of states can exist side by side. Only if a conducting wall takes its place do the gases move towards thermal equilibrium.",
      "NCERT 11-11.2: any possible pair of values")
    n("11-11.2", 2, r"Two rigid vessels hold helium: 1 mole at $300\ \text{K}$ in the first and 3 moles at $500\ \text{K}$ in the second. They are placed in contact through a conducting wall and are insulated from the surroundings. What is the temperature when they reach thermal equilibrium?", r"\text{K}",
      [450, 400, 350, 500], r"No work is done, and no energy leaves the system, so the total internal energy is unchanged. $1\times C_V(T-300)=3\times C_V(500-T)$ gives $4T=1800$, so $T=450\ \text{K}$. The simple average, $400\ \text{K}$, would be right only for equal amounts.",
      root(lambda T: 1.5 * R * (4 * T) - 1.5 * R * (300 + 3 * 500), 100, 900))
    q("11-11.3", 1, "Body P is in thermal equilibrium with body R. Body Q is also in thermal equilibrium with R. P and Q have never touched. What does the zeroth law of thermodynamics say?",
      ["If P and Q are brought into contact, no net heat will flow between them", "P and Q contain equal amounts of internal energy", "P and Q must be made of the same material", "Nothing can be said about P and Q until they are brought into contact"],
      "Two systems that are each in thermal equilibrium with a third system are in thermal equilibrium with each other. So P and Q have the same temperature, and no net heat flows on contact. Their internal energies depend on mass and material as well, so these need not be equal.",
      "NCERT 11-11.3: are in thermal equilibrium with each other")
    q("11-11.3", 1, "Which physical quantity gets its formal definition from the zeroth law of thermodynamics?",
      ["Temperature", "Heat", "Internal energy", "Entropy"],
      "The zeroth law tells us that systems in thermal equilibrium with each other share the value of one physical quantity. This quantity is called temperature. Internal energy is the quantity connected with the first law.",
      "NCERT 11-11.3: formally via the Zeroth Law")
    T = {"A": 310.0, "B": 310.0, "C": 295.0}
    q("11-11.3", 2, r"The same thermometer is placed in turn in three liquids A, B and C until its reading is steady. It reads $37^\circ\text{C}$ in A, $37^\circ\text{C}$ in B and $22^\circ\text{C}$ in C. There is 10 times as much of liquid A as of liquid B. Which statement is correct?",
      ["No net heat flows between A and B on contact, but heat flows from B to C on contact", "Heat flows from A to B on contact, because there is more of A", "No net heat flows between any two of the liquids on contact", "Heat flows from C to B on contact, because C has to warm up the thermometer less"],
      "The thermometer plays the part of the third system in the zeroth law. It is in equilibrium with A and with B at the same reading, so A and B are in equilibrium with each other, whatever their amounts. C has a lower temperature, so it takes heat from B on contact.",
      only(T["A"] == T["B"] and T["B"] > T["C"], T["A"] > T["B"], T["A"] == T["B"] == T["C"], T["C"] > T["B"]))
    q("11-11.4", 1, r"A closed, insulated box of gas is at rest. The box is then carried in a train that moves at a steady $100\ \text{km h}^{-1}$. The state of the gas inside (pressure, volume and temperature) is the same as before. What can be said about the internal energy of the gas?",
      ["It is the same as before", "It is greater, because the molecules now also move with the train", "It is smaller, because part of it has become kinetic energy of the box", "It is zero while the box is moving"],
      "Internal energy is the energy of the molecules in the frame in which the centre of mass of the gas is at rest. It covers their disordered motion and the energy of the forces between them. The kinetic energy of the box as a whole is not included, so the internal energy has not changed.",
      "NCERT 11-11.4: the kinetic energy of the box is not to be included in U")
    q("11-11.4", 1, "Which of these phrases has NO meaning in thermodynamics?",
      ["The heat contained in a gas", "The internal energy of a gas", "The heat supplied to a gas", "The work done by a gas"],
      "Heat is energy on the way from one body to another because of a temperature difference. It can be supplied or given out, but a body does not contain heat. What a gas in a given state has is internal energy, which is a state variable. Work, like heat, describes a process.",
      "NCERT 11-11.4: thermodynamics are not state variables")
    n("11-11.4", 2, r"A $5\ \text{kg}$ weight falls slowly through $2\ \text{m}$ and turns a paddle in water inside a well-insulated vessel. This is repeated 10 times. The kinetic energy of the weight is negligible. How much does the internal energy of the water increase? (Take $g=10\ \text{m s}^{-2}$ and ignore the vessel.)", r"\text{J}",
      [1000, 0, 100, 238], r"No heat enters, but work is done on the water: $10\times mgh=10\times5\times10\times2=1000\ \text{J}$. All of it becomes internal energy. Work can raise the internal energy just as heat can, so an insulated system need not have constant internal energy.",
      sum(5 * 10 * .02 for _ in range(1000)))
    n("11-11.5", 1, r"A gas in a cylinder gives out $150\ \text{J}$ of heat while a piston does $400\ \text{J}$ of work on it. By how much does the internal energy of the gas change?", r"\text{J}",
      [250, -250, 550, -550], r"$\Delta Q=-150\ \text{J}$, since heat leaves the gas. $\Delta W$ is the work done by the gas, $-400\ \text{J}$. $\Delta U=\Delta Q-\Delta W=-150+400=+250\ \text{J}$.",
      sum((+400, -150)))
    n("11-11.5", 2, r"A gas goes from state 1 to state 2 along one path, taking in $80\ \text{J}$ of heat and doing $30\ \text{J}$ of work. Along another path between the same states it does $10\ \text{J}$ of work. How much heat does it take in along the second path?", r"\text{J}",
      [60, 100, 80, 40], r"Internal energy is a state variable, so $\Delta U$ is the same for both paths: $80-30=50\ \text{J}$. Along the second path $\Delta Q=\Delta U+\Delta W=50+10=60\ \text{J}$. Heat and work depend on the path, but their difference does not.",
      root(lambda Q: (80 - 30) - (Q - 10), -500, 500))
    n("11-11.5", 2, r"$10\ \text{g}$ of a liquid boils away completely at a constant pressure of $1.0\times10^5\ \text{Pa}$. The latent heat of vaporisation is $8.0\times10^5\ \text{J kg}^{-1}$. The volume increases by $5.0\times10^{-3}\ \text{m}^3$. What is the increase in internal energy?", r"\text{J}",
      [7500, 8000, 8500, 500], r"The heat supplied is $\Delta Q=0.010\times8.0\times10^5=8000\ \text{J}$. The vapour pushes back the atmosphere and does work $P\Delta V=500\ \text{J}$. So $\Delta U=8000-500=7500\ \text{J}$. Although the temperature does not change, the internal energy increases, because the molecules are pulled apart.",
      .01 * 8e5 - integral(lambda V: 1e5, 0, 5e-3))
    n("11-11.6", 2, r"$2$ moles of an ideal gas need $1000\ \text{J}$ of heat for a rise in temperature of $25\ \text{K}$ at constant volume. How much heat is needed for the same rise at constant pressure? (Take $R=8.3\ \text{J mol}^{-1}\,\text{K}^{-1}$.)", r"\text{J}",
      [1415, 585, 1208, 1000], r"The internal energy rises by the same $1000\ \text{J}$, because it depends only on temperature. At constant pressure the gas also does work $P\Delta V=\mu R\Delta T=2\times8.3\times25=415\ \text{J}$. The total is $1415\ \text{J}$. This is the meaning of $C_P-C_V=R$.",
      1000 + integral(lambda V: 1e5, 2 * 8.3 * 300 / 1e5, 2 * 8.3 * 325 / 1e5))
    n("11-11.6", 2, r"The molar mass of silver is $108\ \text{g mol}^{-1}$. Use the law of equipartition of energy to estimate its specific heat capacity at ordinary temperatures. (Take $R=8.31\ \text{J mol}^{-1}\,\text{K}^{-1}$.)", r"\text{J kg}^{-1}\,\text{K}^{-1}",
      [231, 115, 77, 24.9], r"Each atom of a solid vibrates in three dimensions, with average energy $3k_BT$ (kinetic and potential). For a mole $U=3RT$, so $C=3R=24.9\ \text{J mol}^{-1}\,\text{K}^{-1}$. Per kilogram this is $\dfrac{24.9}{0.108}=231\ \text{J kg}^{-1}\,\text{K}^{-1}$. The measured value is about 236.",
      6 * .5 * 1.38e-23 * 6.02e23 / .108, tol=5e-3)
    halves = {"internal energy": True, "volume": True, "mass": True, "temperature": False, "pressure": False, "density": False}
    lists = ("internal energy, volume, mass", "internal energy, temperature, mass", "pressure, volume, density", "pressure, temperature, density")
    q("11-11.7", 1, "A box of gas in equilibrium is imagined to be divided into two equal parts. For which set does each quantity have half its earlier value in each part?",
      [s.capitalize() for s in lists],
      "Quantities that depend on the size of the system are called extensive: internal energy, volume and mass are halved. Pressure, temperature and density are intensive. They have the same value in each part as in the whole gas.",
      only(*(all(halves[k] for k in s.split(", ")) for s in lists)))
    q("11-11.7", 2, "A gas is rushing into an evacuated space just after a partition has been removed. Why can the gas not be shown by a point on a P-V diagram at this moment?",
      ["It is not in equilibrium, so it has no single value of pressure", "Its temperature is too low for the ideal gas equation to hold", "Its volume is zero until it fills the whole space", "It does no work, and a P-V diagram shows only gases that do work"],
      "State variables such as pressure and temperature describe equilibrium states, in which they have one value for the whole gas. During the rush the pressure differs from place to place. Once the gas has settled, it can again be shown by a point.",
      "NCERT 11-11.7: cannot be described by state variables")
    q("11-11.7", 2, r"For a fixed amount of an ideal gas in equilibrium, which pair of statements describes a possible new equilibrium state, compared with the present state ($P$, $V$, $T$)?",
      [r"Pressure $2P$, volume $V$, temperature $2T$", r"Pressure $2P$, volume $V$, temperature $T$", r"Pressure $2P$, volume $2V$, temperature $2T$", r"Pressure $\dfrac P2$, volume $V$, temperature $2T$"],
      r"The state variables are not independent. They are connected by the equation of state $PV=\mu RT$, so $\dfrac{PV}T$ must keep its value for a fixed amount of gas. Only for $2P,V,2T$ is it unchanged. Once two of the variables are chosen, the third is fixed.",
      only(*(isclose(p * v / t, 1) for p, v, t in ((2, 1, 2), (2, 1, 1), (2, 2, 2), (.5, 1, 2)))))
    engines = ((1000, 1000, 0), (1000, 400, 600), (1000, 700, 500), (1000, 100, 900))
    first = [isclose(a, w + b) for a, w, b in engines]
    second = [b > 0 for _, _, b in engines]
    q("11-11.9", 2, r"Four claims are made for an engine that works in a cycle. In each cycle it takes heat $Q_1$ from one hot body, does work $W$ and gives heat $Q_2$ to a colder body. Which claim satisfies the first law of thermodynamics but breaks the second law, whatever the temperatures are?",
      [rf"$Q_1={a}\ \text{{J}}$, $W={w}\ \text{{J}}$, $Q_2={b}\ \text{{J}}$" for a, w, b in engines],
      r"The first law needs $Q_1=W+Q_2$. This fails only for the engine with $W=700\ \text{J}$ and $Q_2=500\ \text{J}$. The second law (Kelvin-Planck statement) says that a cyclic engine cannot turn all the heat from a reservoir into work, so $Q_2=0$ is impossible. The other two are allowed if the temperature difference is large enough.",
      only(*(f and not s for f, s in zip(first, second))))
    q("11-11.9", 1, "A refrigerator moves heat from its cold inside to a warmer kitchen. Why does this not contradict the second law of thermodynamics?",
      ["The transfer is not the sole result, because work is also supplied from outside", "The second law applies only to engines, not to refrigerators", "The heat given to the kitchen is less than the heat taken from the inside", "The inside of the refrigerator is really warmer than the kitchen"],
      "The Clausius statement forbids a process whose sole result is a transfer of heat from a colder to a hotter body. In a refrigerator, a compressor does work. This work also ends up as heat, so the kitchen receives more heat than was taken from the inside.",
      "NCERT 11-11.9: transfer of heat from a colder object to a hotter object")
    q("11-11.9", 2, "A ship takes heat from sea water, turns all of it into work to drive its propellers, and leaves the sea slightly cooler. There is no other effect. What is wrong with this plan?",
      ["It obeys conservation of energy but breaks the second law of thermodynamics", "It breaks conservation of energy but obeys the second law of thermodynamics", "It breaks both laws", "It breaks neither law; it is only a problem of building good machines"],
      "The energy balance is correct: the work equals the heat taken in. But the sole result would be that heat from a single reservoir turns completely into work, and the Kelvin-Planck statement of the second law forbids this. An engine must also give some heat to a colder body.",
      "NCERT 11-11.9: No process is possible whose sole result is the absorption of heat from a reservoir")
    q("11-11.10", 1, "Which process is the closest to a reversible process?",
      ["A gas in a cylinder with a frictionless piston is compressed very slowly while it stays at the temperature of its surroundings", "A gas expands into an empty vessel when a valve is opened", "A hot stone cools in a bucket of cold water", "A block sliding on a rough floor comes to rest slowly"],
      "A reversible process has to pass through equilibrium states (quasi-static) and must have no friction or other losses. The slow compression meets both conditions. The free expansion passes through states that are not in equilibrium. The stone loses heat across a large temperature difference. In the last case friction turns mechanical energy into internal energy.",
      "NCERT 11-11.10: The free expansion of a gas is irreversible")
    up, down = 100 * 10 - 5 * 10, 100 * 10 + 5 * 10
    q("11-11.10", 2, "A gas expands extremely slowly at constant temperature by pushing a piston, and there is friction between the piston and the cylinder. The gas is then compressed just as slowly back to its first state. Was the whole process reversible?",
      ["No, because work was lost against friction and the surroundings are not back in their first state", "Yes, because the process was extremely slow at every stage", "Yes, because the gas is back in its first state", "No, because the internal energy of the gas is greater at the end"],
      "Being quasi-static is necessary but not enough. Friction takes work in both directions and turns it into heat, so the surroundings end up having supplied work and received heat. For a reversible process both the system and the surroundings must return to their first states. The gas itself does return, so its internal energy is unchanged.",
      only(down > up, down == up, down == up, 300.0 > 300.0))
    n("11-11.10", 3, r"One mole of an ideal gas at $300\ \text{K}$ expands freely into a vacuum until its volume is doubled. It is then compressed slowly at $300\ \text{K}$ back to its first volume. The gas is now in its first state. How much heat have the surroundings gained in all? (Take $R=8.31\ \text{J mol}^{-1}\,\text{K}^{-1}$ and $\ln2=0.693$.)", r"\text{J}",
      [1728, 0, -1728, 3740], r"In the free expansion no heat and no work are exchanged. In the slow compression, work $RT\ln2=8.31\times300\times0.693=1728\ \text{J}$ is done on the gas, and the same amount of heat passes to the surroundings. So work has been turned into heat in the surroundings. This cannot be undone completely, which is why free expansion is irreversible.",
      integral(lambda V: 8.31 * 300 / V, 1, 2), tol=1e-3)
    n("11-11.11", 2, r"A Carnot engine works between a source at $400\ \text{K}$ and a sink at $300\ \text{K}$. The temperature of the sink stays the same. To what temperature must the source be raised to double the efficiency?", r"\text{K}",
      [600, 800, 500, 700], r"At first $\eta=1-\dfrac{300}{400}=0.25$. For $\eta=0.50$, $\dfrac{300}{T_1}=0.50$, so $T_1=600\ \text{K}$. Doubling the source temperature is not needed.",
      root(lambda T: (1 - 300 / T) - 2 * (1 - 300 / 400), 301, 5000))

    # ------------------------------------------------------------ 12 Kinetic Theory
    q("11-12.2", 1, "According to the atomic hypothesis, how does the force between two atoms depend on the distance between them?",
      ["They attract when they are a little distance apart and repel when they are pushed very close together", "They repel when they are a little distance apart and attract when they are pushed very close together", "They attract at all distances, however close they are", "They exert no force on each other at any distance"],
      "The attraction at small distances holds solids and liquids together. The strong repulsion at still smaller distances is the reason why solids and liquids are so hard to compress. At large distances, as in a gas, the force is negligible.",
      "NCERT 11-12.2: repelling upon being squeezed into one another")
    q("11-12.2", 2, r"Equal volumes of oxygen (molar mass $32\ \text{g mol}^{-1}$) and helium (molar mass $4\ \text{g mol}^{-1}$) are at the same temperature and pressure. What are the ratios of the number of molecules and of the mass, oxygen to helium?",
      ["$1:1$ and $8:1$", "$8:1$ and $8:1$", "$1:8$ and $1:1$", "$1:1$ and $1:1$"],
      r"By Avogadro's law, equal volumes of all gases at the same temperature and pressure contain equal numbers of molecules. Each oxygen molecule has $\dfrac{32}4=8$ times the mass of a helium atom, so the masses are in the ratio $8:1$.",
      (lambda N: only(*(isclose(N, a) and isclose(N * 32 / 4, b) for a, b in ((1, 8), (8, 8), (1 / 8, 1), (1, 1)))))((1e5 / (1.38e-23 * 300)) / (1e5 / (1.38e-23 * 300))))
    q("11-12.2", 2, "When a liquid boils away at ordinary pressure, its volume increases about 1000 times. By about what factor does the average distance between neighbouring molecules increase?",
      ["10", "1000", "32", "100"],
      r"The number of molecules does not change, so each molecule has 1000 times as much space. Volume is proportional to the cube of a length, so the distance between neighbours increases by $\sqrt[3]{1000}=10$. In liquids the molecules are a few angstroms apart; in gases, tens of angstroms.",
      num(root(lambda d: d ** 3 - 1000, 0, 100), 10, 1000, 32, 100))
    q("11-12.3", 1, "Under which conditions does a real gas behave most nearly like an ideal gas?",
      ["Low pressure and high temperature", "High pressure and low temperature", "High pressure and high temperature", "Low pressure and low temperature"],
      r"The ideal gas equation ignores the forces between molecules. This is a good approximation when the molecules are far apart (low pressure) and move fast (high temperature, far above that at which the gas becomes liquid).",
      "NCERT 11-12.3: approach the ideal gas behaviour for low pressures")
    q("11-12.4", 2, "In a vessel of fixed volume, half of the molecules of an ideal gas are let out, and the rms speed of the remaining molecules is doubled by heating. How does the pressure change?",
      ["It becomes 2 times as large", "It stays the same", "It becomes 4 times as large", "It becomes half as large"],
      r"$P=\dfrac13nm\overline{v^2}$. The number density $n$ is halved, and the mean square speed becomes 4 times as large. So the pressure changes by the factor $\dfrac12\times4=2$. Molecules hit the wall harder and also more often when they are faster, which gives the square of the speed.",
      # momentum given to a wall per second by single molecules bouncing between two walls 1 m apart
      num(sum(2 * 2 * u * (2 * u / 2) for u in (1, 2, 3)) / sum(2 * u * (u / 2) for u in (1, 1, 2, 2, 3, 3)), 2, 1, 4, 1 / 2))
    dof = lambda tr, ro, vib=0: tr + ro + 2 * vib
    q("11-12.5", 1, "The molecules of a gas are rigid and diatomic. What fraction of the internal energy of the gas is energy of rotation?",
      [r"$\dfrac25$", r"$\dfrac35$", r"$\dfrac12$", r"$\dfrac13$"],
      r"By the law of equipartition, each degree of freedom has average energy $\dfrac12k_BT$. A rigid diatomic molecule has 3 translational and 2 rotational degrees of freedom (rotation about the line joining the atoms does not count). The fraction is $\dfrac25$.",
      num(1 - 3 / dof(3, 2), 2 / 5, 3 / 5, 1 / 2, 1 / 3))
    q("11-12.5", 2, "At high temperature the atoms of a diatomic molecule also vibrate along the line joining them. What is then the average energy of the molecule at temperature $T$, by the law of equipartition?",
      [r"$\dfrac72k_BT$", r"$3k_BT$", r"$\dfrac52k_BT$", r"$\dfrac92k_BT$"],
      r"Translation gives $\dfrac32k_BT$ and rotation $k_BT$. A vibrational mode has both kinetic and potential energy, each with an average of $\dfrac12k_BT$, so it gives $k_BT$, not $\dfrac12k_BT$. The total is $\dfrac72k_BT$.",
      num(dof(3, 2, 1) / 2, 7 / 2, 3, 5 / 2, 9 / 2))
    q("11-12.5", 2, "A vessel contains a mixture of helium and nitrogen in equilibrium. Treat nitrogen as a rigid diatomic gas. How do the average energies of a helium atom and a nitrogen molecule compare?",
      ["Their translational energies are equal, but the total energy of a nitrogen molecule is greater", "Both their translational energies and their total energies are equal", "The translational energy of a nitrogen molecule is greater, because it is heavier", "The translational energy of a helium atom is greater, because it is faster"],
      r"At one temperature every degree of freedom has the same average energy, $\dfrac12k_BT$, whatever the mass. Both particles have 3 translational degrees of freedom, so their translational energies are equal: $\dfrac32k_BT$. Nitrogen also rotates, which adds $k_BT$. Helium atoms are faster, but lighter in just the right proportion.",
      (lambda tr, tot: only(tr[0] == tr[1] and tot[1] > tot[0], tr[0] == tr[1] and tot[0] == tot[1], tr[1] > tr[0], tr[0] > tr[1]))((3, 3), (dof(3, 0), dof(3, 2))))
    cv = dof(3, 3) / 2
    q("11-12.6", 2, r"The molecules of a gas have three atoms that are not in a straight line. The molecules are rigid. What is $\gamma=\dfrac{C_P}{C_V}$ for the gas?",
      [r"$\dfrac43$", r"$\dfrac75$", r"$\dfrac53$", r"$\dfrac76$"],
      r"Such a molecule can rotate about three axes, so it has $3+3=6$ degrees of freedom. $C_V=\dfrac62R=3R$ and $C_P=C_V+R=4R$. So $\gamma=\dfrac43$.",
      num((cv + 1) / cv, 4 / 3, 7 / 5, 5 / 3, 7 / 6))
    f = root(lambda f: (f / 2 + 1) / (f / 2) - 1.4, 1, 20)
    n("11-12.6", 2, r"For a certain ideal gas $\gamma=1.40$. How much heat is needed to raise the temperature of $2$ moles of it by $10\ \text{K}$ at constant volume? (Take $R=8.3\ \text{J mol}^{-1}\,\text{K}^{-1}$.)", r"\text{J}",
      [415, 581, 249, 166], r"$C_P=C_V+R$ and $C_P=1.40C_V$ give $C_V=\dfrac{R}{0.40}=2.5R$. The heat is $2\times2.5\times8.3\times10=415\ \text{J}$. The gas is one with rigid diatomic molecules. At constant pressure $581\ \text{J}$ would be needed.",
      2 * f / 2 * 8.3 * 10)
    q("11-12.7", 2, "The absolute temperature of an ideal gas is doubled at constant pressure. What happens to the mean free path of its molecules?",
      ["It is doubled", "It is unchanged", "It is halved", r"It becomes $\sqrt2$ times as long"],
      r"$l=\dfrac{1}{\sqrt2\,n\pi d^2}$. At constant pressure $n=\dfrac{P}{k_BT}$ is halved when $T$ is doubled, so $l$ is doubled. The speed of the molecules increases by $\sqrt2$, but the mean free path depends only on how closely the molecules are packed and on their size.",
      num((lambda l: l(1e5 / 1.38e-23 / 600) / l(1e5 / 1.38e-23 / 300))(lambda n_: 1 / (sqrt(2) * n_ * pi * 9e-20)), 2, 1, 1 / 2, sqrt(2)))

    # ------------------------------------------------------------ 13 Oscillations
    q("11-13.2", 1, "Which motion is periodic but NOT oscillatory?",
      ["The motion of a satellite in a circular orbit", "The motion of a swinging pendulum", "The motion of a loaded spring that was pulled down and released", "The motion of a ball rolling to and fro in a bowl without friction"],
      "A periodic motion repeats itself after equal intervals of time. An oscillatory motion is also to and fro about an equilibrium position. The satellite repeats its motion, but it goes round and round and not to and fro. The other three are both periodic and oscillatory.",
      "NCERT 11-13.2: periodic motion need not be oscillatory")
    n("11-13.2", 1, r"The wings of a bird beat 3000 times in one minute. What is the period of this motion?", r"\text{s}",
      [0.02, 50, 0.05, 0.33], r"The frequency is $\dfrac{3000}{60}=50\ \text{Hz}$. The period is the time for one beat: $T=\dfrac1\nu=\dfrac1{50}=0.02\ \text{s}$. The value 50 is the frequency.",
      60 / 3000)
    x = lambda t: 4 * cos(pi * t + pi / 3)
    n("11-13.3", 1, r"The displacement of a particle in simple harmonic motion is $x=4\cos\left(\pi t+\dfrac\pi3\right)$, with $x$ in cm and $t$ in seconds. What is its displacement at $t=1\ \text{s}$?", r"\text{cm}",
      [-2, 2, -4, -3.46], r"The phase at $t=1\ \text{s}$ is $\pi+\dfrac\pi3$. $\cos\left(\pi+\dfrac\pi3\right)=-\cos\dfrac\pi3=-\dfrac12$, so $x=-2\ \text{cm}$. The period is $2\ \text{s}$, and half a period after any moment the displacement has the opposite sign.",
      4 * complex(e ** (1j * (pi + pi / 3))).real)
    phases = (pi / 2, -pi / 2, 0, pi)
    q("11-13.3", 2, r"A particle in simple harmonic motion has $x=A\cos(\omega t+\phi)$. At $t=0$ it passes through the mean position, moving in the negative x-direction. What is $\phi$?",
      [r"$\dfrac\pi2$", r"$-\dfrac\pi2$", "$0$", r"$\pi$"],
      r"At $t=0$, $x=A\cos\phi=0$, so $\phi=\pm\dfrac\pi2$. The velocity is $-\omega A\sin\phi$. It is negative only when $\sin\phi$ is positive, so $\phi=\dfrac\pi2$. The position alone does not fix the phase constant; the direction of motion is needed too.",
      only(*(abs(cos(p)) < 1e-9 and cos(.01 + p) < cos(-.01 + p) for p in phases)))
    n("11-13.3", 2, r"The displacement of a particle is $x=3\sin\omega t+4\cos\omega t$, in centimetres. What is the amplitude of its motion?", r"\text{cm}",
      [5, 7, 4, 3.5], r"The sum of a sine and a cosine of the same angular frequency is again a simple harmonic motion: $x=D\sin(\omega t+\phi)$ with $D=\sqrt{3^2+4^2}=5\ \text{cm}$. The two parts do not reach their greatest values together, so the amplitude is less than $7\ \text{cm}$.",
      max(3 * sin(i / 1000) + 4 * cos(i / 1000) for i in range(6284)), tol=1e-4)
    n("11-13.4", 2, r"A particle in simple harmonic motion has amplitude $A$ and period $12\ \text{s}$. What is the shortest time it takes to move from $x=A$ to $x=\dfrac A2$?", r"\text{s}",
      ["2.0", "1.5", "1.0", "3.0"], r"Think of a point moving round a circle of radius $A$. Its projection moves from $A$ to $\dfrac A2$ while the radius turns through $\theta$ with $\cos\theta=\dfrac12$, so $\theta=60^\circ$. This is $\dfrac16$ of a turn: $\dfrac{12}6=2.0\ \text{s}$. It is not half of the quarter period, because the particle is slow near the end of its path.",
      run(lambda t, x, v: -(2 * pi / 12) ** 2 * x, 1, 0, lambda t, x, v: x <= .5)[0], tol=1e-3)
    th0, w0 = pi / 4, 2 * pi / 8
    shadow = lambda t: (5 * complex(cos(th0), sin(th0)) * complex(cos(w0 * t), sin(w0 * t))).real
    forms = (lambda t: 5 * cos(pi * t / 4 + pi / 4), lambda t: 5 * cos(pi * t / 4 - pi / 4), lambda t: 5 * sin(pi * t / 4 + pi / 4), lambda t: 5 * cos(8 * t + pi / 4))
    q("11-13.4", 2, r"A point moves anticlockwise round a circle of radius $5\ \text{cm}$ centred at the origin, once in $8\ \text{s}$. At $t=0$ its radius makes $45^\circ$ with the positive x-axis, measured anticlockwise. Which equation gives the x-coordinate of the point, in cm?",
      [r"$x=5\cos\left(\dfrac{\pi t}4+\dfrac\pi4\right)$", r"$x=5\cos\left(\dfrac{\pi t}4-\dfrac\pi4\right)$", r"$x=5\sin\left(\dfrac{\pi t}4+\dfrac\pi4\right)$", r"$x=5\cos\left(8t+\dfrac\pi4\right)$"],
      r"$\omega=\dfrac{2\pi}8=\dfrac\pi4\ \text{rad s}^{-1}$. After time $t$ the radius makes the angle $\omega t+\dfrac\pi4$ with the x-axis, and its projection is $5\cos\left(\dfrac{\pi t}4+\dfrac\pi4\right)$. The sine of this angle gives the y-coordinate. A minus sign would mean a start at $45^\circ$ below the axis.",
      only(*(all(isclose(f(t), shadow(t), abs_tol=1e-9) for t in (.3, 1, 2.7)) for f in forms)))
    angles = [a for a in range(-180, 180) if isclose(cos(radians(a)), .5)]
    n("11-13.4", 3, r"Two particles move in simple harmonic motion along the same line about the same mean position, with the same amplitude $A$ and the same period. They pass each other in opposite directions at $x=\dfrac A2$. What is the phase difference between them?", r"^\circ",
      [120, 60, 90, 180], r"On the reference circle, $x=\dfrac A2$ corresponds to radii at $+60^\circ$ and $-60^\circ$. One of these projections moves inwards and the other outwards, so the particles are at these two positions. The angle between the radii is $120^\circ$, and this is the phase difference.",
      max(angles) - min(angles))
    n("11-13.5", 2, r"In a simple harmonic motion the greatest speed is $0.60\ \text{m s}^{-1}$ and the greatest acceleration is $3.0\ \text{m s}^{-2}$. What is the amplitude?", r"\text{m}",
      ["0.12", "0.20", "5.0", "0.36"], r"$v_m=\omega A$ and $a_m=\omega^2A$. So $\omega=\dfrac{a_m}{v_m}=5.0\ \text{rad s}^{-1}$ and $A=\dfrac{v_m}\omega=\dfrac{v_m^2}{a_m}=0.12\ \text{m}$.",
      run(lambda t, x, v: -25 * x, 0, .6, lambda t, x, v: v <= 0)[1], tol=1e-3)
    n("11-13.5", 1, r"A particle in simple harmonic motion has acceleration $-6\ \text{cm s}^{-2}$ when its displacement is $+3\ \text{cm}$. What is its acceleration when its displacement is $-5\ \text{cm}$?", r"\text{cm s}^{-2}",
      [10, -10, 6, 3.6], r"In simple harmonic motion $a=-\omega^2x$. From the first values $\omega^2=2\ \text{s}^{-2}$. At $x=-5\ \text{cm}$, $a=-2\times(-5)=+10\ \text{cm s}^{-2}$. The acceleration always points to the mean position.",
      diff(lambda t: diff(lambda s: 5 * cos(sqrt(2) * s + pi), t, 1e-3), 0, 1e-3), tol=1e-3)
    q("11-13.7", 1, "A particle in simple harmonic motion is at half its amplitude from the mean position. What is the ratio of its kinetic energy to its potential energy at this point? (The potential energy is zero at the mean position.)",
      ["$3:1$", "$1:1$", "$1:3$", "$4:1$"],
      r"$U=\dfrac12kx^2=\dfrac14\cdot\dfrac12kA^2$, one quarter of the total energy. The other three quarters are kinetic, so $K:U=3:1$.",
      num((lambda t: sin(t) ** 2 / cos(t) ** 2)(pi / 3), 3, 1, 1 / 3, 4))
    U = [cos(2 * pi * i / 4000) ** 2 for i in range(4001)]
    n("11-13.7", 2, r"A block on a spring oscillates with a period of $4\ \text{s}$. With what period does its potential energy vary?", r"\text{s}",
      [2, 4, 8, 1], r"The potential energy $\dfrac12kx^2$ is the same at $+x$ and $-x$. So it goes through its values twice in each full oscillation: it is greatest at both ends of the path. Its period is $\dfrac42=2\ \text{s}$. In the same way, the kinetic energy also has a period of $2\ \text{s}$.",
      next(i for i in range(100, 4001) if all(abs(U[j] - U[j + i]) < 1e-9 for j in range(0, 4001 - i, 50))) * 4 / 4000)

    # ------------------------------------------------------------ 14 Waves
    q("11-14.2", 1, "Why can transverse mechanical waves not travel through the inside of a gas?",
      ["A gas has no resistance to a change of shape, so there is no force to bring a sideways-displaced layer back", "The density of a gas is too low to carry any mechanical wave", "The molecules of a gas move at random, so a gas cannot carry a regular wave", "A gas cannot be compressed, and a transverse wave needs compression"],
      "In a transverse wave, neighbouring layers move sideways relative to each other, which is a shearing strain. Solids resist shearing, but gases and liquids do not, so there is no restoring force. A gas does resist compression, so it can carry longitudinal waves such as sound.",
      "NCERT 11-14.2: sustain shearing stress, such as solids and not in fluids")
    n("11-14.2", 2, r"An earthquake sends out longitudinal waves at $8\ \text{km s}^{-1}$ and transverse waves at $5\ \text{km s}^{-1}$ through rock. A station records the transverse waves $60\ \text{s}$ after the longitudinal waves. How far from the station did the earthquake occur?", r"\text{km}",
      [800, 180, 300, 480], r"In a solid the two kinds of wave travel at different speeds. $\dfrac d5-\dfrac d8=60$, so $\dfrac{3d}{40}=60$ and $d=800\ \text{km}$.",
      root(lambda d: d / 5 - d / 8 - 60, 0, 1e5))
    q("11-14.2", 1, "A steady sound wave travels to the right through the air in a long pipe. How does a small volume of air in the pipe move?",
      ["It oscillates to the left and to the right about a fixed position", "It travels to the right at the speed of sound", "It oscillates at right angles to the length of the pipe", "It moves slowly to the right without oscillating"],
      "Sound in air is a longitudinal wave. Each part of the air moves to and fro along the direction of travel, about its own mean position. The disturbance and its energy travel along the pipe, but the air as a whole does not.",
      "NCERT 11-14.2: If they oscillate along the direction of wave")
    y = lambda x, t: .05 * sin(10 * pi * x - 40 * pi * t)
    crests = lambda f, step: [i * step for i in range(1, 2000) if f((i - 1) * step) < f(i * step) >= f((i + 1) * step)]
    gap = lambda c: c[1] - c[0]
    lam, per = gap(crests(lambda x: y(x, 0), .001)), gap(crests(lambda t: y(0, t), .00025))
    q("11-14.3", 1, r"A wave on a string is $y=0.05\sin(10\pi x-40\pi t)$ in SI units. What are its wavelength and its period?",
      [r"$0.20\ \text{m}$ and $0.050\ \text{s}$", r"$0.20\ \text{m}$ and $0.025\ \text{s}$", r"$0.10\ \text{m}$ and $0.050\ \text{s}$", r"$5.0\ \text{m}$ and $20\ \text{s}$"],
      r"Compare with $y=a\sin(kx-\omega t)$. $\lambda=\dfrac{2\pi}k=\dfrac{2\pi}{10\pi}=0.20\ \text{m}$ and $T=\dfrac{2\pi}\omega=\dfrac{2\pi}{40\pi}=0.050\ \text{s}$.",
      only(*(isclose(lam, l, rel_tol=.01) and isclose(per, p, rel_tol=.01) for l, p in ((.2, .05), (.2, .025), (.1, .05), (5, 20)))))
    q("11-14.3", 2, r"A sinusoidal wave of wavelength $0.80\ \text{m}$ travels along a rope. What is the phase difference, at any one moment, between two points of the rope that are $0.20\ \text{m}$ apart along the direction of travel?",
      [r"$\dfrac\pi2$", r"$\dfrac\pi4$", r"$\pi$", r"$\dfrac\pi8$"],
      r"A distance of one wavelength corresponds to a phase difference of $2\pi$. So $\Delta\phi=\dfrac{2\pi}\lambda\Delta x=2\pi\times\dfrac{0.20}{0.80}=\dfrac\pi2$. When one point is at a crest, the other passes through its mean position.",
      num(acos(integral(lambda x: 2 * sin(2 * pi * x / .8) * sin(2 * pi * (x + .2) / .8), 0, .8) / .8), pi / 2, pi / 4, pi, pi / 8, tol=1e-4))
    forms = (lambda x, t: sin(pi * x + 10 * pi * t), lambda x, t: sin(pi * x - 10 * pi * t), lambda x, t: sin(2 * x + 5 * t), lambda x, t: sin(2 * pi * x + 5 * pi * t))
    def fits(f):  # frequency 5 Hz, wavelength 2 m, moving towards negative x at 10 m/s
        grid = [(x, t) for x in (.1, .37, .9) for t in (.01, .033)]
        return all(isclose(f(x, t), f(x - 10 * .013, t + .013), abs_tol=1e-9) and isclose(f(x, t), f(x + 2, t), abs_tol=1e-9) for x, t in grid)
    q("11-14.3", 2, r"A wave of amplitude $a$, wavelength $2\ \text{m}$ and frequency $5\ \text{Hz}$ travels in the negative x-direction. Which equation can describe it, with $x$ in metres and $t$ in seconds?",
      [r"$y=a\sin(\pi x+10\pi t)$", r"$y=a\sin(\pi x-10\pi t)$", r"$y=a\sin(2x+5t)$", r"$y=a\sin(2\pi x+5\pi t)$"],
      r"$k=\dfrac{2\pi}\lambda=\pi\ \text{rad m}^{-1}$ and $\omega=2\pi\nu=10\pi\ \text{rad s}^{-1}$. For a wave that moves towards negative $x$, $x$ must decrease as $t$ increases to keep the phase constant, so the two terms have the same sign: $\sin(kx+\omega t)$.",
      only(*map(fits, forms)))
    pulse = lambda x: exp(-x * x)
    line = lambda x, t: pulse(x - t) - pulse(x + t)
    flat = all(abs(line(i / 10, 0)) < 1e-12 for i in range(-50, 51))
    apart = max(line(i / 10, 5) for i in range(-100, 101))
    q("11-14.5", 2, "Two pulses of equal size and shape travel towards each other along a stretched string. One is a crest and the other is a trough. What is seen when they completely overlap, and afterwards?",
      ["The string is straight for an instant, and then the two pulses move on unchanged", "The string is straight, and the pulses have disappeared for good", "The two pulses bounce back from each other", "There is one pulse of double height, and then the two pulses move on unchanged"],
      "By the principle of superposition, the displacement at each point is the sum of the displacements due to the two pulses. For equal and opposite pulses this is zero when they overlap completely. The energy is then in the motion of the string, which is not at rest. Each pulse moves on as if the other were not there.",
      only(flat and isclose(apart, 1, rel_tol=1e-3), flat and apart < .01, line(5, 5) < 0, not flat))
    n("11-14.5", 1, r"Two waves of the same frequency travel in the same direction. Their amplitudes are $3\ \text{mm}$ and $4\ \text{mm}$, and the phase difference between them is $\dfrac\pi2$. What is the amplitude of the resultant wave?", r"\text{mm}",
      [5, 7, 1, 3.5], r"The displacements add at each point, but the two waves do not reach their greatest values together. For a phase difference of $\dfrac\pi2$, $A=\sqrt{3^2+4^2}=5\ \text{mm}$. The amplitude would be $7\ \text{mm}$ for waves in phase and $1\ \text{mm}$ for waves in opposite phase.",
      max(3 * sin(i / 1000) + 4 * sin(i / 1000 + pi / 2) for i in range(6284)), tol=1e-4)
    # loudness follows the square of the slowly varying factor 2 cos((w1 - w2)t / 2)
    env = [abs(cos(2 * pi * i / 10000)) for i in range(10000)]
    n("11-14.7", 2, r"The displacements at a point due to two sound waves are $y_1=a\cos(500\pi t)$ and $y_2=a\cos(504\pi t)$, with $t$ in seconds. How many beats per second are heard at this point?", "",
      [2, 4, 1, 251], r"$\omega=2\pi\nu$, so the frequencies are $250\ \text{Hz}$ and $252\ \text{Hz}$. The beat frequency is the difference, 2 per second. The value 4 comes from forgetting the factor $2\pi$. The tone itself is heard at about $251\ \text{Hz}$.",
      sum(env[i] >= env[i - 1] and env[i] > env[(i + 1) % 10000] for i in range(10000)))
    n("11-14.7", 2, r"Two identical wires under equal tension both have a fundamental frequency of $300\ \text{Hz}$. The tension in one wire is increased by $2\%$. How many beats per second are heard when they sound together?", "",
      [3, 6, 12, 2], r"$\nu\propto\sqrt T$, so for a small change $\dfrac{\Delta\nu}\nu=\dfrac12\dfrac{\Delta T}T=1\%$. The frequency becomes about $303\ \text{Hz}$, and 3 beats per second are heard.",
      300 * sqrt(1.02) - 300, tol=6e-3)
