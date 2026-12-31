"""More Physics questions, Class 12: at least 3 for every topic. Rules: tools/question_bank.py.

Checks use a different route from the solution where they can: small sums, simulations or solved equations.
"""
from itertools import product
from math import atan2, cos, degrees, exp, hypot, isclose, pi, radians, sin, sqrt, tan

from question_bank import num, only

K, EPS0, MU0, QE, H, C = 9e9, 8.85e-12, 4e-7 * pi, 1.6e-19, 6.6e-34, 3e8  # rounded as in the questions


def value(text):
    return float(str(text).replace(r"\times10^{", "e").replace("}", ""))


def integral(f, a, b, steps=4000):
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


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def field(charges, x, y):
    """Electric field, in units with 1/(4 pi eps0) = 1, of charges [(q, x, y), ...] at (x, y)."""
    parts = [(q * (x - a) / hypot(x - a, y - b) ** 3, q * (y - b) / hypot(x - a, y - b) ** 3) for q, a, b in charges]
    return sum(p[0] for p in parts), sum(p[1] for p in parts)


def potential(charges, x, y):
    return sum(q / hypot(x - a, y - b) for q, a, b in charges)


def add(q):
    def n(section, difficulty, stem, unit, options, solution, computed, tol=1e-5, **rest):
        """A question whose options are numbers with one unit; the first must match `computed`."""
        tail = rf"\ {unit}" if unit else ""
        q(section, difficulty, stem, [f"${o}{tail}$" for o in options], solution,
          num(computed, *map(value, options), tol=tol), **rest)
    for chapter in CHAPTERS:
        chapter(q, n)


def electric_charges(q, n):
    q("12-01.2", 2, r"A glass rod is rubbed with silk and gets a charge of $+3.2\times10^{-7}\ \text{C}$. What happens to the mass of the rod? (Take $e=1.6\times10^{-19}\ \text{C}$, electron mass $9.1\times10^{-31}\ \text{kg}$ and proton mass $1.67\times10^{-27}\ \text{kg}$.)",
      [r"It falls by about $1.8\times10^{-18}\ \text{kg}$", r"It rises by about $1.8\times10^{-18}\ \text{kg}$", r"It rises by about $3.3\times10^{-15}\ \text{kg}$", "It does not change at all, because charge has no mass"],
      r"The rod becomes positive by losing electrons, not by gaining protons. The number lost is $\dfrac{3.2\times10^{-7}}{1.6\times10^{-19}}=2\times10^{12}$. Their mass is $2\times10^{12}\times9.1\times10^{-31}\approx1.8\times10^{-18}\ \text{kg}$, so the rod gets lighter by this tiny amount.",
      num(-9.1e-31 / QE * 3.2e-7, -1.8e-18, 1.8e-18, 3.3e-15, 0, tol=.02))
    signs = [(p, a, r) for p, a, r in product((-1, 0, 1), repeat=3) if p * a > 0
             and all(x * r < 0 or (x * r == 0 and (x or r)) for x in (p, a))]
    q("12-01.2", 2, "Three light metal-coated balls P, Q and R hang from insulating threads. P and Q repel each other. R is attracted by P and is also attracted by Q. What can be said about R?",
      ["R is either uncharged or has a charge opposite to that of P", "R must have a charge opposite to that of P", "R must be uncharged", "R has a charge of the same sign as that of P"],
      "Repulsion happens only between like charges, so P and Q have charges of the same sign. Attraction is weaker evidence: a charged body attracts an opposite charge, but it also attracts an uncharged body by pulling opposite charge to the near side. So both cases are possible for R.",
      only(all(r == 0 or r == -p for p, a, r in signs) and len({r * p for p, a, r in signs}) == 2,
           all(r == -p for p, a, r in signs), all(r == 0 for p, a, r in signs), all(r == p for p, a, r in signs)))
    q("12-01.2", 1, "A plastic rod is rubbed with fur. The rod becomes negatively charged. What is true of the fur after the rubbing?",
      ["It has a positive charge equal in size to the charge on the rod", "It has a negative charge equal in size to the charge on the rod", "It is still neutral, because only the rod was charged", "It has a positive charge about 1800 times that on the rod, because protons are heavier"],
      "Rubbing does not create charge. Electrons pass from the fur to the rod. The fur is left short of exactly as many electrons as the rod has gained, so the two charges are equal in size and opposite in sign.",
      "NCERT 12-01.4: When we rub two bodies, what one body gains in charge the other body loses")
    q("12-01.3", 1, "A brass rod held in the bare hand and rubbed with wool shows no sign of charge. The same rod with a plastic handle does become charged. Why is there a difference?",
      ["With the bare hand, the charge flows through the body to the earth", "Brass can be charged only when it is cold, and the hand warms it", "The plastic handle gives its own charge to the brass", "Metals have no electrons that can be moved by rubbing"],
      "Brass, the human body and the earth all conduct. Charge produced on the rod leaks away through the hand at once. A plastic handle is an insulator, so it breaks this path and the charge stays on the rod.",
      "NCERT 12-01.3: The charges on metal leak through our body to the ground as both are conductors of electricity")
    q("12-01.3", 1, "A small amount of charge is put at one corner of a plastic sheet, and an equal amount at one corner of an isolated metal sheet. Where is the charge a moment later?",
      ["Still at the corner of the plastic sheet, but spread over the surface of the metal sheet", "Spread over the surface of both sheets", "Still at the corner of both sheets", "Spread over the plastic sheet, but still at the corner of the metal sheet"],
      "Charges in a conductor are free to move, and they repel each other, so the charge spreads over the surface of the metal. In an insulator charges cannot move about, so the charge stays where it was put.",
      "NCERT 12-01.3: charge is put on an insulator, it stays at the same place")
    ball = [(8 - 2) / 2] * 2
    q("12-01.3", 2, r"Two identical metal balls, 1 and 2, stand on insulating stands and carry charges $+8\ \text{nC}$ and $-2\ \text{nC}$. They are joined for a while by a dry glass rod. The glass rod is removed and they are joined by a thin copper wire. What is the charge on ball 1 while the glass rod joins the balls, and then after the copper wire has joined them?",
      [r"$+8\ \text{nC}$, then $+3\ \text{nC}$", r"$+3\ \text{nC}$, then $+3\ \text{nC}$", r"$+8\ \text{nC}$, then $+6\ \text{nC}$", r"$+8\ \text{nC}$, then $+5\ \text{nC}$"],
      r"Glass is an insulator, so no charge passes and ball 1 keeps $+8\ \text{nC}$. Copper conducts. The total charge, $+8-2=+6\ \text{nC}$, is then shared equally by the identical balls: $+3\ \text{nC}$ each.",
      only(*(o == (8, ball[0]) for o in ((8, 3), (3, 3), (8, 6), (8, 5)))))
    q("12-01.4", 1, r"Which of these values cannot be the charge on a small drop of oil? (Take $e=1.6\times10^{-19}\ \text{C}$.)",
      [r"$2.4\times10^{-19}\ \text{C}$", r"$3.2\times10^{-19}\ \text{C}$", r"$-8.0\times10^{-19}\ \text{C}$", r"$1.6\times10^{-18}\ \text{C}$"],
      r"Charge is quantised: $q=ne$ with $n$ a whole number. $2.4\times10^{-19}\ \text{C}$ is $1.5e$, which is not possible. The others are $2e$, $-5e$ and $10e$.",
      only(*(abs(x / 1.6 - round(x / 1.6)) > .01 for x in (2.4, 3.2, -8, 16))))
    a, b, c = 6, -2, 0
    a = b = (a + b) / 2
    b = c = (b + c) / 2
    q("12-01.4", 2, r"Three identical metal spheres A, B and C stand far apart on insulating stands. Their charges are $+6\ \text{nC}$, $-2\ \text{nC}$ and $0$. A is touched to B and moved away. B is then touched to C and moved away. What are the final charges on A, B and C, in nC?",
      [r"$+2$, $+1$, $+1$", r"$+2$, $+2$, $+2$", r"$+4$, $+2$, $+2$", r"$+3$, $+1$, $+1$"],
      r"Charges add with their signs. After the first touch A and B have $\dfrac{6-2}2=+2$ each. After the second, B and C share $+2$, so each has $+1$. As a check, $2+1+1=4$ is the total we started with: charge is conserved.",
      only(*(o == (a, b, c) for o in ((2, 1, 1), (2, 2, 2), (4, 2, 2), (3, 1, 1)))))
    q("12-01.4", 2, "Near a heavy nucleus, a gamma ray photon, which has no charge, can disappear and leave an electron and one other particle. The nucleus is not changed. Which statement about this process is correct?",
      [r"It is allowed, and the other particle has charge $+e$", r"It is allowed, and the other particle has no charge", "It is not allowed, because charged particles can never be created", r"It is allowed, and the other particle has charge $-e$"],
      r"What is conserved is the net charge, not the number of charged particles. The net charge is zero before, so it must be zero after: the partner of the electron has charge $+e$. (It is called a positron.)",
      "NCERT 12-01.4: It is not possible to create or destroy net charge carried by any isolated")
    q("12-01.5", 2, r"Two identical small metal spheres have charges $+6q$ and $-2q$. At a distance $r$ they attract each other with a force of magnitude $F$. They are touched together and then placed at a distance $\dfrac r2$. What is the magnitude of the force between them now?",
      [r"$\dfrac{4F}3$", r"$\dfrac F3$", r"$\dfrac{2F}3$", r"$4F$"],
      r"At first $F=\dfrac{k(6q)(2q)}{r^2}=\dfrac{12kq^2}{r^2}$. After touching, each sphere has $\dfrac{6q-2q}2=2q$. The new force is $\dfrac{k(2q)^2}{(r/2)^2}=\dfrac{16kq^2}{r^2}=\dfrac43F$, and it is a repulsion.",
      num(abs(((6 - 2) / 2) ** 2 / .5 ** 2 / (6 * -2)), 4 / 3, 1 / 3, 2 / 3, 4))
    n("12-01.5", 2, r"Two small spheres, each of mass $1.0\ \text{kg}$, carry equal charges $q$. The electric repulsion between them exactly balances their gravitational attraction. What is $q$? (Take $G=6.7\times10^{-11}\ \text{N m}^2\text{kg}^{-2}$ and $\dfrac1{4\pi\epsilon_0}=9\times10^9\ \text{N m}^2\text{C}^{-2}$.)", r"\text{C}",
      [r"8.6\times10^{-11}", r"7.4\times10^{-21}", r"1.2\times10^{10}", r"7.8\times10^{-1}"],
      r"$\dfrac{q^2}{4\pi\epsilon_0r^2}=\dfrac{Gm^2}{r^2}$. The distance cancels, because both forces vary as $\dfrac1{r^2}$. $q=m\sqrt{4\pi\epsilon_0G}=\sqrt{\dfrac{6.7\times10^{-11}}{9\times10^9}}=8.6\times10^{-11}\ \text{C}$. This is tiny, which shows how strong the electric force is.",
      root(lambda x: K * x * x / 4 - 6.7e-11 / 4, 0, 1), tol=.01)
    def equilibrium(Q, x):
        return all(isclose(f, 0, abs_tol=1e-9) for f in (1 * 4 + Q / x ** 2, Q / x ** 2 - 4 * Q / (1 - x) ** 2, 4 + 4 * Q / (1 - x) ** 2))
    q("12-01.6", 3, r"Charges $+q$ and $+4q$ are free to move and are a distance $d$ apart. A third charge $Q$ is placed on the line between them so that all three charges are in equilibrium. What is $Q$?",
      [r"$-\dfrac{4q}9$", r"$+\dfrac{4q}9$", r"$-4q$", r"$-\dfrac{2q}3$"],
      r"For $Q$ to be in equilibrium at a distance $x$ from $+q$: $\dfrac1{x^2}=\dfrac4{(d-x)^2}$, so $x=\dfrac d3$. For $+q$ to be in equilibrium, $Q$ must pull it as hard as $+4q$ pushes it: $\dfrac{|Q|}{(d/3)^2}=\dfrac{4q}{d^2}$, so $|Q|=\dfrac{4q}9$. It must be negative.",
      only(*(equilibrium(Q, 1 / 3) for Q in (-4 / 9, 4 / 9, -4, -2 / 3))))
    five = [(1, cos(radians(60 * i)), sin(radians(60 * i))) for i in range(1, 6)]
    q("12-01.6", 2, r"Five equal positive charges $q$ are fixed at five corners of a regular hexagon of side $a$. The sixth corner is empty. What is the force on a positive charge $Q$ at the centre of the hexagon? ($k=\dfrac1{4\pi\epsilon_0}$.)",
      [r"$\dfrac{kqQ}{a^2}$, towards the empty corner", r"$\dfrac{kqQ}{a^2}$, away from the empty corner", r"$\dfrac{5kqQ}{a^2}$, towards the empty corner", "Zero"],
      r"The centre is at a distance $a$ from every corner. Four of the charges form two opposite pairs whose forces cancel. The one left over is opposite the empty corner, and it pushes $Q$ towards that corner with force $\dfrac{kqQ}{a^2}$.",
      only(*(isclose(field(five, 0, 0)[0], x, abs_tol=1e-9) for x in (1, -1, 5, 0))))
    two = [(4, 0, 0), (-1, 30, 0)]
    q("12-01.7", 2, r"A charge of $+4\ \mu\text{C}$ is fixed at the point A and a charge of $-1\ \mu\text{C}$ at the point B, $30\ \text{cm}$ from A. Where on the line through A and B is the electric field zero?",
      [r"$30\ \text{cm}$ from B, on the side away from A", r"$30\ \text{cm}$ from A, on the side away from B", r"Between them, $20\ \text{cm}$ from A", r"Between them, $10\ \text{cm}$ from A"],
      r"Between the charges both fields point the same way, from A to B, so they cannot cancel. Outside, the point must be nearer the smaller charge: $\dfrac4{(30+x)^2}=\dfrac1{x^2}$ gives $30+x=2x$, so $x=30\ \text{cm}$ beyond B.",
      only(*(isclose(field(two, x, 0)[0], 0, abs_tol=1e-9) for x in (60, -30, 20, 10))))
    q("12-01.8", 1, "In a drawing of the electric field lines of two small charged bodies A and B, 18 lines start from A. Of these, 6 end on B and the rest go off to infinity. No other line ends on B. If the charge on B is $-2\\ \\text{nC}$, what is the charge on A?",
      [r"$+6\ \text{nC}$", r"$+4\ \text{nC}$", r"$-6\ \text{nC}$", r"$+\dfrac23\ \text{nC}$"],
      r"The number of lines that start or end on a charge is proportional to the size of the charge. Lines start on positive charges and end on negative ones. A has $\dfrac{18}6=3$ times the charge of B, with the opposite sign: $+6\ \text{nC}$.",
      num(-2 * 18 / -6, 6, 4, -6, 2 / 3))
    q("12-01.8", 1, "Two electric field lines can never cross each other. What would be wrong if they did?",
      ["The electric field at the crossing point would have two different directions", "The electric field at the crossing point would be zero", "The charges that produce the lines would cancel each other", "A charge placed at the crossing point would feel no force"],
      "The tangent to a field line gives the direction of the field at that point. If two lines crossed, there would be two tangents and so two directions for one field, which is impossible. A charge placed there can be pushed only one way.",
      "NCERT 12-01.8: the field at the point of intersection will not have a unique direction")
    q("12-01.8", 2, "In a certain region the electric field lines are straight. They point to the right and get further apart towards the right. A proton is released from rest in this region. How does it move at first?",
      ["To the right, with decreasing acceleration", "To the right, with increasing acceleration", "To the right, with constant acceleration", "To the left, with increasing acceleration"],
      "The force on a positive charge is along the field, so the proton moves to the right. Where lines are further apart the field is weaker. The force, and so the acceleration, gets smaller as the proton moves, although its speed keeps increasing.",
      only(1 > 0 and field([(1, 0, 0)], 2, 0)[0] < field([(1, 0, 0)], 1, 0)[0], field([(1, 0, 0)], 2, 0)[0] > field([(1, 0, 0)], 1, 0)[0],
           isclose(field([(1, 0, 0)], 2, 0)[0], field([(1, 0, 0)], 1, 0)[0]), field([(1, 0, 0)], 1, 0)[0] < 0))
    n("12-01.9", 1, r"A uniform electric field is $\vec E=(300\,\hat i+400\,\hat k)\ \text{N C}^{-1}$. What is the magnitude of the electric flux through a flat square of side $0.1\ \text{m}$ that lies in the x-y plane?", r"\text{N m}^2\text{C}^{-1}",
      [4, 3, 5, 7], r"The area vector is perpendicular to the surface. A square in the x-y plane has its area vector along $\hat k$, so only the z component of the field counts: $\phi=400\times(0.1)^2=4\ \text{N m}^2\text{C}^{-1}$. The x component runs along the surface and gives no flux.",
      sum(x * y for x, y in zip((300, 0, 400), cross((.1, 0, 0), (0, .1, 0)))))
    q("12-01.9", 2, r"A hemispherical bowl of radius $R$ is placed in a uniform electric field $E$ that is parallel to the axis of the bowl. What is the magnitude of the electric flux through the curved surface of the bowl?",
      [r"$\pi R^2E$", r"$2\pi R^2E$", r"$4\pi R^2E$", r"$0$"],
      r"Every field line that passes through the curved surface also passes through the flat circular opening. So the flux is that through a circle of radius $R$ at right angles to the field: $\pi R^2E$. The curved area $2\pi R^2$ cannot be used directly, because the field is not perpendicular to it everywhere.",
      num(integral(lambda t: cos(t) * 2 * pi * sin(t), 0, pi / 2), pi, 2 * pi, 4 * pi, 0))
    n("12-01.9", 2, "A flat card is held in a uniform electric field. The flux through it is largest when the card is at right angles to the field. By turning the card, the flux is reduced to half of this largest value. What is now the angle between the surface of the card and the field?", r"{}^\circ",
      [30, 60, 45, 90], r"$\phi=EA\cos\theta$, where $\theta$ is the angle between the field and the normal to the card. $\cos\theta=\dfrac12$ gives $\theta=60^\circ$. The surface itself makes $90^\circ-60^\circ=30^\circ$ with the field.",
      degrees(root(lambda t: sin(t) - .5, 0, pi / 2)))
    d = [(1, 1, 0), (-1, -1, 0)]
    q("12-01.10", 2, r"An electric dipole consists of charges $+q$ at $x=+a$ and $-q$ at $x=-a$. What is the magnitude of the electric field at the point $x=3a$ on its axis? (This distance is too small for the short-dipole formula. $k=\dfrac1{4\pi\epsilon_0}$.)",
      [r"$\dfrac{3kq}{16a^2}$", r"$\dfrac{5kq}{16a^2}$", r"$\dfrac{4kq}{27a^2}$", r"$\dfrac{2kq}{27a^2}$"],
      r"The point is $2a$ from $+q$ and $4a$ from $-q$. The two fields are opposite: $E=\dfrac{kq}{4a^2}-\dfrac{kq}{16a^2}=\dfrac{3kq}{16a^2}$. The short-dipole formula $\dfrac{2kp}{r^3}$ would give $\dfrac{4kq}{27a^2}$, which is wrong this close.",
      num(field(d, 3, 0)[0], 3 / 16, 5 / 16, 4 / 27, 2 / 27))
    p = [5e-9 * .0 + -5e-9 * .04, 5e-9 * .03]
    q("12-01.10", 2, r"A charge of $+5\ \text{nC}$ is at the point $(0,\,3\ \text{cm})$ and a charge of $-5\ \text{nC}$ is at $(4\ \text{cm},\,0)$. What is the dipole moment of this pair, in units of $10^{-10}\ \text{C m}$?",
      [r"$-2.0\,\hat i+1.5\,\hat j$", r"$2.0\,\hat i-1.5\,\hat j$", r"$2.0\,\hat i+1.5\,\hat j$", r"$-1.0\,\hat i+0.75\,\hat j$"],
      r"The dipole moment is the charge times the vector from $-q$ to $+q$. That vector is $(0-4)\hat i+(3-0)\hat j$ cm. $\vec p=5\times10^{-9}\times(-0.04\,\hat i+0.03\,\hat j)=(-2.0\,\hat i+1.5\,\hat j)\times10^{-10}\ \text{C m}$.",
      only(*(isclose(p[0] * 1e10, x) and isclose(p[1] * 1e10, y) for x, y in ((-2, 1.5), (2, -1.5), (2, 1.5), (-1, .75)))))
    tri = [(1, -.5, 0), (1, .5, 0), (-2, 0, sqrt(3) / 2)]
    q("12-01.10", 2, r"Charges $+q$, $+q$ and $-2q$ are placed at the corners of an equilateral triangle of side $a$. What is the magnitude of the dipole moment of this arrangement?",
      [r"$\sqrt3\,qa$", r"$2qa$", r"$qa$", r"$0$"],
      r"Treat $-2q$ as two charges $-q$. The arrangement is then two dipoles, each of moment $qa$, pointing from the $-2q$ corner to the two $+q$ corners. The angle between them is $60^\circ$, so the total is $2qa\cos30^\circ=\sqrt3\,qa$. A system with zero net charge can still have a dipole moment.",
      num(hypot(sum(c * x for c, x, y in tri), sum(c * y for c, x, y in tri)), sqrt(3), 2, 1, 0))
    n("12-01.11", 1, r"Charges $+2\ \mu\text{C}$ and $-2\ \mu\text{C}$ are fixed at the ends of a light rod $3\ \text{cm}$ long. The rod is placed at $30^\circ$ to a uniform electric field of $2\times10^5\ \text{N C}^{-1}$. What is the torque on it?", r"\text{N m}",
      [r"6.0\times10^{-3}", r"1.2\times10^{-2}", r"1.0\times10^{-2}", r"3.0\times10^{-3}"],
      r"The dipole moment is $p=2\times10^{-6}\times0.03=6\times10^{-8}\ \text{C m}$. $\tau=pE\sin\theta=6\times10^{-8}\times2\times10^5\times\sin30^\circ=6.0\times10^{-3}\ \text{N m}$.",
      sum(abs(cross((s * .015 * cos(pi / 6), s * .015 * .5, 0), (s * 2e-6 * 2e5, 0, 0))[2]) for s in (1, -1)))
    turn = cross((cos(radians(170)), sin(radians(170)), 0), (1, 0, 0))[2]
    q("12-01.11", 2, r"An electric dipole is free to move and turn in a uniform electric field. It is released from rest with its dipole moment at $170^\circ$ to the field. What does it do at first?",
      ["It turns so that its dipole moment swings towards the field direction, and its centre stays at rest", r"It turns the last $10^\circ$ so that its dipole moment points opposite to the field, and its centre stays at rest", "It stays at rest, because the net force on it is zero", "It turns towards the field direction, and its centre speeds up along the field"],
      r"In a uniform field the forces $+q\vec E$ and $-q\vec E$ cancel, so the centre does not move. They still form a couple, which turns $\vec p$ towards $\vec E$. At $180^\circ$ the torque would be zero, but that equilibrium is unstable: from $170^\circ$ the dipole swings away from it.",
      only(turn < 0, turn > 0, turn == 0, 1 + -1 != 0))
    pull = lambda s: 1 * (s * (1 + .1) - s * (1 - .1))  # field s*(1 + x), charges +1 at x = .1 and -1 at x = -.1
    q("12-01.11", 2, "A small electric dipole is placed in a field that is not uniform. Its dipole moment points along the field, and the field gets stronger in that direction. What are the net force and the torque on the dipole?",
      ["A force towards the stronger field, and no torque", "A force towards the weaker field, and no torque", "No force and no torque", "No force, but a torque that turns the dipole round"],
      r"The end with $+q$ is where the field is stronger, so it is pushed forward more than the $-q$ end is pulled back. The net force is towards the stronger field. Both forces act along the line of the dipole, so there is no torque. In a uniform field the net force would be zero.",
      only(pull(1) > 0, pull(1) < 0, pull(1) == 0, False))
    q("12-01.12", 1, r"A thin rod of length $L$ lies along the x-axis from $x=0$ to $x=L$. Its linear charge density is $\lambda=\alpha x$, where $\alpha$ is a constant. What is the total charge on the rod?",
      [r"$\dfrac{\alpha L^2}2$", r"$\alpha L^2$", r"$\alpha L$", r"$\dfrac{\alpha L^3}3$"],
      r"A small length $dx$ carries charge $\lambda\,dx$. The total is $\displaystyle\int_0^L\alpha x\,dx=\dfrac{\alpha L^2}2$. Multiplying the density at the end by $L$ is wrong, because the density is smaller elsewhere.",
      num(integral(lambda x: x, 0, 1), 1 / 2, 1, 3, 1 / 3))
    q("12-01.12", 3, r"A thin rod is bent into a semicircle of radius $R$. A charge $Q$ is spread evenly along it. What is the magnitude of the electric field at the centre of the semicircle?",
      [r"$\dfrac Q{2\pi^2\epsilon_0R^2}$", r"$\dfrac Q{4\pi\epsilon_0R^2}$", r"$\dfrac Q{4\pi^2\epsilon_0R^2}$", r"$0$"],
      r"The charge density is $\lambda=\dfrac Q{\pi R}$. Each piece $\lambda R\,d\theta$ gives a field $\dfrac{\lambda\,d\theta}{4\pi\epsilon_0R}$. By symmetry only the component along the axis of the semicircle survives: $E=\dfrac\lambda{4\pi\epsilon_0R}\displaystyle\int_0^\pi\sin\theta\,d\theta=\dfrac{2\lambda}{4\pi\epsilon_0R}=\dfrac Q{2\pi^2\epsilon_0R^2}$.",
      num(integral(sin, 0, pi) / pi / (4 * pi), 1 / (2 * pi ** 2), 1 / (4 * pi), 1 / (4 * pi ** 2), 0))
    q("12-01.12", 2, r"A charge $Q$ is spread evenly along a thin rod of length $L$. What is the magnitude of the electric field at a point on the line of the rod, at a distance $L$ from its nearer end? ($k=\dfrac1{4\pi\epsilon_0}$.)",
      [r"$\dfrac{kQ}{2L^2}$", r"$\dfrac{4kQ}{9L^2}$", r"$\dfrac{kQ}{4L^2}$", r"$\dfrac{kQ}{L^2}$"],
      r"$E=\displaystyle\int_L^{2L}\dfrac{k(Q/L)\,dx}{x^2}=\dfrac{kQ}L\left(\dfrac1L-\dfrac1{2L}\right)=\dfrac{kQ}{2L^2}$. Putting all the charge at the middle of the rod would give $\dfrac{4kQ}{9L^2}$, which is too small: the nearer parts count for more.",
      num(integral(lambda x: 1 / x ** 2, 1, 2), 1 / 2, 4 / 9, 1 / 4, 1))
    n("12-01.13", 2, r"In a certain region the electric field is $\vec E=600x\,\hat i$, with $x$ in metres and $E$ in $\text{N C}^{-1}$. A cube of side $0.1\ \text{m}$ has its faces parallel to the coordinate planes, and its nearest face is at $x=0.1\ \text{m}$. What is the net charge inside the cube? (Take $\epsilon_0=8.85\times10^{-12}\ \text{C}^2\text{N}^{-1}\text{m}^{-2}$.)", r"\text{C}",
      [r"5.3\times10^{-12}", r"1.1\times10^{-11}", r"1.6\times10^{-11}", "0"],
      r"Only the two faces at right angles to $\hat i$ have flux. The flux out at $x=0.2$ is $120\times0.01=1.2$, and the flux in at $x=0.1$ is $60\times0.01=0.6$. The net outward flux is $0.6\ \text{N m}^2\text{C}^{-1}$, so $q=\epsilon_0\phi=5.3\times10^{-12}\ \text{C}$.",
      EPS0 * integral(lambda x: diff(lambda t: 600 * t, x) * .01, .1, .2, 100), tol=.01)
    def flux(q0, z0):
        """Flux through a unit sphere of a charge at height z0, divided by q0/eps0."""
        return integral(lambda u: q0 * (1 - z0 * u) / (1 + z0 * z0 - 2 * z0 * u) ** 1.5 / 2, -1, 1)
    q("12-01.13", 2, r"A closed surface has a charge $+q$ inside it and a charge $+Q$ outside it. The outside charge is moved closer to the surface but stays outside. What happens to the net flux through the closed surface and to the electric field at points on the surface?",
      ["The flux does not change, but the field does", "Both the flux and the field change", "Neither the flux nor the field changes", "The flux changes, but the field does not"],
      r"By Gauss's law the net flux is $\dfrac q{\epsilon_0}$, fixed by the charge inside. Lines from the outside charge that enter the surface also leave it. But the field at each point is due to all charges, inside and outside, so it changes when $Q$ moves.",
      only(isclose(flux(1, 3), flux(1, 2), abs_tol=1e-4) and field([(1, 3, 0)], 1, 0) != field([(1, 2, 0)], 1, 0), abs(flux(1, 3) - flux(1, 2)) > 1e-3,
           field([(1, 3, 0)], 1, 0) == field([(1, 2, 0)], 1, 0), abs(flux(1, 3) - flux(1, 2)) > 1e-3))


def potential_and_capacitance(q, n):
    n("12-02.2", 1, r"The electric potential is $20\ \text{V}$ at a point R and $80\ \text{V}$ at a point P. How much work must an external force do to move a charge of $-2\ \mu\text{C}$ slowly from R to P?", r"\mu\text{J}",
      [-120, 120, -200, 30], r"$W_{ext}=q(V_P-V_R)=(-2\ \mu\text{C})(80-20)=-120\ \mu\text{J}$. The minus sign means that the external force must hold the charge back: a negative charge is pulled towards higher potential by the field.",
      -2 * 80 - -2 * 20)
    n("12-02.2", 2, r"As a charge of $-2\ \mu\text{C}$ moves from A to B, the electric field does $+6\ \mu\text{J}$ of work on it. What is $V_B-V_A$?", r"\text{V}",
      [3, -3, 12, -12], r"The work done by the field is $q(V_A-V_B)$. So $V_A-V_B=\dfrac{+6}{-2}=-3\ \text{V}$ and $V_B-V_A=+3\ \text{V}$. The field moves negative charges to higher potential.",
      root(lambda v: -2 * (0 - v) - 6, -50, 50))
    loop = [(cos(t * pi / 500) * 2 + 3, sin(t * pi / 500)) for t in range(1001)]
    trip = sum(field([(1, 0, 0)], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)[0] * (b[0] - a[0]) + field([(1, 0, 0)], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)[1] * (b[1] - a[1]) for a, b in zip(loop, loop[1:]))
    q("12-02.2", 2, r"The electrostatic field of some fixed charges does work $W$ on a charge as it is moved from A to B along a short path. The charge is then brought back to A along a path 3 times as long. How much work does the field do on the return trip?",
      [r"$-W$", r"$-3W$", r"$3W$", r"$W$"],
      r"The work done by an electrostatic field depends only on the end points, not on the path. So the work from B back to A is $-W$ along any path, and the total for the round trip is zero. This is why a potential can be defined.",
      only(abs(trip) < 1e-4, abs(trip) > .01, abs(trip) > .01, abs(trip) > .01))
    n("12-02.3", 2, r"At a certain distance from a point charge the electric potential is $600\ \text{V}$ and the electric field has magnitude $200\ \text{V m}^{-1}$. What is the charge? (Take $\dfrac1{4\pi\epsilon_0}=9\times10^9\ \text{N m}^2\text{C}^{-2}$.)", r"\text{C}",
      [r"2.0\times10^{-7}", r"6.7\times10^{-8}", r"6.0\times10^{-7}", r"2.2\times10^{-8}"],
      r"$V=\dfrac{kq}r$ and $E=\dfrac{kq}{r^2}$, so $\dfrac VE=r=3\ \text{m}$. Then $q=\dfrac{Vr}k=\dfrac{600\times3}{9\times10^9}=2.0\times10^{-7}\ \text{C}$.",
      600 ** 2 / 200 / K)
    q("12-02.3", 1, r"The electric potential at a distance $r$ from an isolated positive point charge is $60\ \text{V}$. How much further from the charge must one go to reach a point where the potential is $20\ \text{V}$?",
      [r"$2r$", r"$3r$", r"$(\sqrt3-1)r$", r"$\dfrac r3$"],
      r"$V\propto\dfrac1r$. One third of the potential is found at 3 times the distance, $3r$ from the charge. That is $2r$ further on. The square root would be right for the field, which varies as $\dfrac1{r^2}$.",
      num(root(lambda x: 60 / (1 + x) - 20, 0, 50), 2, 3, sqrt(3) - 1, 1 / 3))
    vs = [potential([(-1, 0, 0)], x, 0) for x in (1, 2, 4, 1e6)]
    q("12-02.3", 2, "Take the potential at infinity as zero. How does the electric potential change as one moves away from an isolated negative point charge?",
      ["It rises towards zero", "It falls towards zero", "It falls without limit", "It stays the same, because the charge does not change"],
      r"$V=\dfrac{kq}r$ is negative when $q$ is negative. Close to the charge it is very negative. As $r$ grows it gets closer to zero, which means that it rises. The field points towards the charge, from higher to lower potential.",
      only(vs[0] < vs[1] < vs[2] < vs[3] < 0, vs[0] > vs[1], vs[2] < vs[1], vs[0] == vs[1]))
    dip = lambda r, t, h=1e-6: sum(s / hypot(r * cos(t) - s * h / 2, r * sin(t)) for s in (1, -1)) / h
    n("12-02.4", 2, r"A small electric dipole has dipole moment $2\times10^{-9}\ \text{C m}$. What is the potential at a point $0.3\ \text{m}$ from it, on a line that makes $60^\circ$ with the dipole moment? (Take $\dfrac1{4\pi\epsilon_0}=9\times10^9\ \text{N m}^2\text{C}^{-2}$.)", r"\text{V}",
      [100, 200, 30, 173], r"$V=\dfrac{kp\cos\theta}{r^2}=\dfrac{9\times10^9\times2\times10^{-9}\times0.5}{0.09}=100\ \text{V}$. The potential of a dipole falls as $\dfrac1{r^2}$, not as $\dfrac1r$.",
      K * 2e-9 * dip(.3, pi / 3, 1e-4), tol=1e-3)
    eq = field([(1, .001, 0), (-1, -.001, 0)], 0, 1), potential([(1, .001, 0), (-1, -.001, 0)], 0, 1)
    q("12-02.4", 1, "A point lies on the perpendicular bisector of the line joining the two charges of an electric dipole. What are the electric potential (zero at infinity) and the electric field at this point?",
      ["The potential is zero, but the field is not zero", "The field is zero, but the potential is not zero", "Both are zero", "Neither is zero"],
      r"The point is equally far from $+q$ and $-q$, so their potentials cancel. The fields are vectors: they are equal in size but not opposite, and they add up to a field antiparallel to the dipole moment. Zero potential at a point does not mean zero field.",
      only(eq[1] == 0 and eq[0][0] != 0, eq[0][0] == 0, eq[1] == 0 == eq[0][0], eq[1] != 0))
    v = dip(1, .5, 1e-3) / dip(2, .5, 1e-3)
    big = lambda r: hypot(*field([(1, .001, 0), (-1, -.001, 0)], r * cos(.5), r * sin(.5)))
    w = big(1) / big(2)
    q("12-02.4", 2, "One moves straight away from a small electric dipole to twice the original distance, along a line not at right angles to the dipole moment. By what factors do the magnitudes of the potential and the electric field fall?",
      ["The potential by 4 and the field by 8", "The potential by 2 and the field by 4", "The potential by 4 and the field by 4", "The potential by 8 and the field by 16"],
      r"For a dipole, $V\propto\dfrac1{r^2}$ and $E\propto\dfrac1{r^3}$ along a fixed direction. Doubling $r$ gives factors of $2^2=4$ and $2^3=8$. For a single point charge they would be 2 and 4.",
      only(*(isclose(v, a, rel_tol=.01) and isclose(w, b, rel_tol=.01) for a, b in ((4, 8), (2, 4), (4, 4), (8, 16)))))
    V = lambda x: 3 / x - 1 / abs(12 - x)
    n("12-02.5", 2, r"A charge $+3q$ is fixed at $x=0$ and a charge $-q$ at $x=12\ \text{cm}$. On the x-axis there are two points, not at infinity, where the electric potential is zero. How far apart are these two points?", r"\text{cm}",
      [9, 6, 12, 18], r"The point must be 3 times as far from $+3q$ as from $-q$. Between the charges: $\dfrac3x=\dfrac1{12-x}$ gives $x=9\ \text{cm}$. Beyond $-q$: $\dfrac3x=\dfrac1{x-12}$ gives $x=18\ \text{cm}$. They are $9\ \text{cm}$ apart.",
      root(V, 12.5, 100) - root(V, 1, 11.9))
    q("12-02.5", 2, r"A charge $Q$ is spread along a thin ring of radius $R$, but not evenly. What is the electric potential at the point on the axis of the ring at a distance $\sqrt3R$ from its centre? ($k=\dfrac1{4\pi\epsilon_0}$.)",
      [r"$\dfrac{kQ}{2R}$", r"$\dfrac{kQ}{\sqrt3R}$", r"$\dfrac{\sqrt3kQ}{4R}$", "It cannot be found unless the spread of the charge is known"],
      r"Every part of the ring is at the same distance $\sqrt{R^2+3R^2}=2R$ from the point. Potential is a scalar, so the parts simply add up to $\dfrac{kQ}{2R}$, however the charge is spread. The field would depend on the spread, because it is a vector.",
      num(integral(lambda t: (1 + .7 * cos(t)) / (2 * pi) / sqrt((cos(t)) ** 2 + sin(t) ** 2 + 3), 0, 2 * pi), 1 / 2, 1 / sqrt(3), sqrt(3) / 4, -1))
    gaps = [100 / v for v in (40, 30, 20, 10)]
    q("12-02.6", 1, r"Equipotential surfaces for $40\ \text{V}$, $30\ \text{V}$, $20\ \text{V}$ and $10\ \text{V}$ are drawn around an isolated positive point charge. How does the spacing between neighbouring surfaces change as one goes outwards?",
      ["It increases", "It decreases", "It stays the same", "It increases at first and then decreases"],
      r"$r=\dfrac{kq}V$, so the radii are in the ratio $\dfrac14:\dfrac13:\dfrac12:1$ and the gaps get larger. Equal steps of potential take more distance where the field is weaker. Closely spaced equipotential surfaces mean a strong field.",
      only(gaps[1] - gaps[0] < gaps[2] - gaps[1] < gaps[3] - gaps[2], gaps[1] - gaps[0] > gaps[2] - gaps[1], isclose(gaps[1] - gaps[0], gaps[2] - gaps[1]), gaps[3] - gaps[2] < gaps[2] - gaps[1]))
    q("12-02.6", 2, r"A uniform electric field of $200\ \text{V m}^{-1}$ points along the x-axis. Equipotential surfaces are drawn at steps of $10\ \text{V}$. What do they look like?",
      [r"Planes at right angles to the x-axis, $5\ \text{cm}$ apart", r"Planes parallel to the x-axis, $5\ \text{cm}$ apart", r"Planes at right angles to the x-axis, $20\ \text{cm}$ apart", r"Spheres whose radii differ by $5\ \text{cm}$"],
      r"No work is done in moving a charge at right angles to the field, so the equipotential surfaces are planes perpendicular to the field. Their spacing is $\Delta x=\dfrac{\Delta V}E=\dfrac{10}{200}=0.05\ \text{m}=5\ \text{cm}$.",
      only(*(perp and isclose(200 * gap, 10) for perp, gap in ((True, .05), (False, .05), (True, .2), (False, .05)))))
    n("12-02.7", 2, r"Charges $+q$, $+q$ and $-2q$ are brought from far away to the corners of an equilateral triangle of side $a$. How much work does the external agent do, in units of $\dfrac{q^2}{4\pi\epsilon_0a}$?", "",
      [-3, 3, 5, -4], r"Add the energy of each pair: $(q)(q)=+1$, $(q)(-2q)=-2$ and $(q)(-2q)=-2$. The total is $-3$ units. It is negative because the attractions win, so the agent has to hold the charges back.",
      1 * 0 + potential([(1, 0, 0)], 1, 0) * 1 + potential([(1, 0, 0), (1, 1, 0)], .5, sqrt(3) / 2) * -2)
    # relative motion with reduced mass 1/2, unit k, q, m, d; substitution u = 1/r
    rel = sqrt(2 * integral(lambda u: 2, 0, 1))
    q("12-02.7", 2, r"Two identical particles, each of mass $m$ and charge $q$, are held at rest a distance $d$ apart and then released together. What is the speed of each particle when they are very far apart? ($k=\dfrac1{4\pi\epsilon_0}$; ignore gravity.)",
      [r"$q\sqrt{\dfrac k{md}}$", r"$q\sqrt{\dfrac{2k}{md}}$", r"$2q\sqrt{\dfrac k{md}}$", r"$q\sqrt{\dfrac k{2md}}$"],
      r"The system has one potential energy, $\dfrac{kq^2}d$, shared equally by the two particles as kinetic energy: $\dfrac{kq^2}d=2\times\dfrac12mv^2$. So $v=q\sqrt{\dfrac k{md}}$. Giving each particle the whole energy would count it twice.",
      num(rel / 2, 1, sqrt(2), 2, sqrt(.5)))
    n("12-02.8", 1, r"An electron leaves a plate at a potential of $-20\ \text{V}$ with negligible speed and reaches a plate at $+30\ \text{V}$. What is its kinetic energy on arrival?", r"\text{eV}",
      [50, 10, 30, 20], r"The potential difference is $30-(-20)=50\ \text{V}$. An electron moving to a higher potential loses potential energy $e\Delta V=50\ \text{eV}$, and this becomes kinetic energy.",
      (-1) * (-20) - (-1) * 30)
    n("12-02.8", 3, r"In an external electric field the potential is $30\ \text{kV}$ at a point A and $10\ \text{kV}$ at a point B, $0.9\ \text{m}$ away. Charges of $+2\ \mu\text{C}$ and $-3\ \mu\text{C}$ are placed at A and B. What is the electrostatic potential energy of the two charges in this field? (Take $\dfrac1{4\pi\epsilon_0}=9\times10^9\ \text{N m}^2\text{C}^{-2}$.)", r"\text{J}",
      [-0.03, 0.03, -0.06, 0.15], r"$U=q_1V_A+q_2V_B+\dfrac{kq_1q_2}r$. This is $(2\times10^{-6})(3\times10^4)+(-3\times10^{-6})(10^4)+\dfrac{9\times10^9(2)(-3)\times10^{-12}}{0.9}=0.06-0.03-0.06=-0.03\ \text{J}$. Leaving out the last term, the energy of the charges due to each other, gives $+0.03\ \text{J}$.",
      2e-6 * 3e4 + -3e-6 * (1e4 + K * 2e-6 / .9))
    q("12-02.8", 2, r"An electric dipole of moment $p$ is in a uniform electric field $E$, with its dipole moment at $60^\circ$ to the field. How much work must be done to turn it slowly until the angle is $120^\circ$?",
      [r"$pE$", r"$\dfrac{pE}2$", r"$0$", r"$\sqrt3\,pE$"],
      r"$U=-pE\cos\theta$. The work is $-pE\cos120^\circ+pE\cos60^\circ=\dfrac{pE}2+\dfrac{pE}2=pE$. The torque has the same size at $60^\circ$ and $120^\circ$, but it opposes the turning all the way, so the work is not zero.",
      num(integral(sin, pi / 3, 2 * pi / 3), 1, 1 / 2, 0, sqrt(3)))
    n("12-02.9", 2, r"A hollow conductor stands on an insulating support and has a total charge of $+3\ \text{nC}$. A small body with charge $-1\ \text{nC}$ is held inside the cavity without touching the walls. What is the charge on the outer surface of the conductor?", r"\text{nC}",
      [2, 3, 4, 1], r"The field inside the metal is zero, so by Gauss's law the wall of the cavity must carry $+1\ \text{nC}$ to cancel the $-1\ \text{nC}$ inside. The conductor's total is $+3\ \text{nC}$, so $3-1=+2\ \text{nC}$ is left for the outer surface.",
      root(lambda s: (3 - s) + -1, -9, 9))
    n("12-02.9", 2, r"A large flat metal plate is charged so that each of its two faces has a surface charge density of $1.77\times10^{-8}\ \text{C m}^{-2}$. What is the electric field just outside one face? (Take $\epsilon_0=8.85\times10^{-12}\ \text{C}^2\text{N}^{-1}\text{m}^{-2}$.)", r"\text{V m}^{-1}",
      [2000, 1000, 4000, 0], r"Just outside a conductor $E=\dfrac\sigma{\epsilon_0}=\dfrac{1.77\times10^{-8}}{8.85\times10^{-12}}=2000\ \text{V m}^{-1}$. The formula $\dfrac\sigma{2\epsilon_0}$ is for a single thin sheet of charge. Here each face gives half of the field, and the two add up.",
      2 * 1.77e-8 / (2 * EPS0))
    q("12-02.9", 2, r"Two metal spheres of radii $R$ and $3R$ are far apart and are joined by a long thin wire. The pair is given some charge. What is the ratio of the electric field at the surface of the small sphere to that at the surface of the large sphere?",
      ["$3:1$", "$1:3$", "$1:1$", "$9:1$"],
      r"Joined conductors have the same potential: $\dfrac{kq_1}R=\dfrac{kq_2}{3R}$. At the surface of a sphere $E=\dfrac VR$. The potentials are equal, so the field is 3 times as large at the smaller sphere. The charge density is highest where the surface is most curved.",
      num((1 / 1 ** 2) / (3 / 3 ** 2), 3, 1 / 3, 1, 9))
    q("12-02.10", 1, "Water molecules have permanent dipole moments. Why does a volume of water have no net dipole moment when there is no external electric field?",
      ["Thermal motion makes the molecular dipoles point in random directions", "The dipole moment of each molecule vanishes when there is no field", "The free electrons in water cancel the dipole moments", "All the dipoles line up in one direction, and this makes the total zero"],
      "The dipoles are there all the time, but heat keeps them pointing in all directions, so their vector sum is zero. An external field lines them up partly, and then there is a net dipole moment.",
      "NCERT 12-02.10: randomly due to thermal agitation; so the total dipole moment is zero")
    n("12-02.10", 2, r"A slab of dielectric constant $4$ is placed in a uniform electric field of $1200\ \text{V m}^{-1}$, with its faces at right angles to the field. What is the magnitude of the field produced inside the slab by its own induced surface charges?", r"\text{V m}^{-1}",
      [900, 300, 1200, 1600], r"The net field in the slab is $\dfrac{1200}4=300\ \text{V m}^{-1}$. It is the external field minus the opposing field of the induced charges, so the induced charges give $1200-300=900\ \text{V m}^{-1}$. In a metal slab the opposing field would be the full $1200$.",
      root(lambda f: (1200 - f) * 4 - 1200, 0, 1200))
    q("12-02.10", 2, "A dielectric made of polar molecules is in a steady electric field. The dielectric is warmed. What happens to its polarisation, and why?",
      ["It gets smaller, because stronger thermal motion disturbs the lining up of the dipoles", "It gets larger, because faster molecules line up more quickly", "It does not change, because it depends only on the field", "It becomes zero as soon as the temperature rises above room temperature"],
      "The field tends to line up the molecular dipoles, and thermal motion tends to disturb this order. A higher temperature gives thermal motion a greater share, so the net dipole moment per unit volume falls.",
      "NCERT 12-02.10: thermal energy tending to disrupt the alignment")
    n("12-02.11", 1, r"The potential difference across a $4\ \mu\text{F}$ capacitor is raised from $10\ \text{V}$ to $25\ \text{V}$. How much extra charge is stored on its plates?", r"\mu\text{C}",
      [60, 100, 3.75, 140], r"$Q=CV$, and $C$ does not depend on $Q$ or $V$. $\Delta Q=C\,\Delta V=4\times(25-10)=60\ \mu\text{C}$.", 4 * 25 - 4 * 10)
    n("12-02.11", 2, r"A single isolated metal sphere can be treated as a capacitor whose other plate is at infinity. What is the capacitance of a sphere of radius $9\ \text{cm}$ in air? (Take $\dfrac1{4\pi\epsilon_0}=9\times10^9\ \text{N m}^2\text{C}^{-2}$.)", r"\text{pF}",
      [10, 1, 90, 100], r"With charge $Q$ the potential of the sphere is $V=\dfrac{kQ}R$, so $C=\dfrac QV=\dfrac Rk=\dfrac{0.09}{9\times10^9}=10^{-11}\ \text{F}=10\ \text{pF}$. One farad would need a sphere larger than the sun.",
      1e-9 / (K * 1e-9 / .09) * 1e12)
    n("12-02.11", 2, r"Air breaks down and conducts when the electric field in it goes above about $3\times10^6\ \text{V m}^{-1}$. Two parallel plates in air are $0.5\ \text{mm}$ apart. What is the greatest potential difference that can be kept between them?", r"\text{V}",
      [1500, 6000, 3000, 150], r"The field between the plates is $E=\dfrac Vd$. The greatest voltage is $V=Ed=3\times10^6\times0.5\times10^{-3}=1500\ \text{V}$. This is why real capacitors are marked with a voltage limit as well as a capacitance.",
      integral(lambda x: 3e6, 0, 5e-4, 100))
    n("12-02.12", 2, r"Each plate of an air capacitor has area $50\ \text{cm}^2$, and the plates are $0.885\ \text{mm}$ apart. The capacitor is connected to a $100\ \text{V}$ battery. What is the charge on its plates? (Take $\epsilon_0=8.85\times10^{-12}\ \text{F m}^{-1}$.)", r"\text{nC}",
      ["5.0", "0.50", "50", "2.5"], r"$C=\dfrac{\epsilon_0A}d=\dfrac{8.85\times10^{-12}\times50\times10^{-4}}{0.885\times10^{-3}}=5\times10^{-11}\ \text{F}$. $Q=CV=5\times10^{-11}\times100=5\times10^{-9}\ \text{C}=5.0\ \text{nC}$.",
      EPS0 * (100 / .885e-3) * 50e-4 * 1e9)
    q("12-02.12", 2, "A parallel plate capacitor stays connected to a battery while the distance between its plates is doubled. What happens to the charge on the plates and to the electric field between them?",
      ["Both become half as large", "The charge becomes half as large and the field stays the same", "The charge stays the same and the field becomes half as large", "Both become twice as large"],
      r"The battery keeps $V$ fixed. $C=\dfrac{\epsilon_0A}d$ halves, so $Q=CV$ halves. The field $E=\dfrac Vd$ also halves. This fits $E=\dfrac\sigma{\epsilon_0}$, because the charge density has halved. If the battery had been removed first, $Q$ and $E$ would have stayed the same.",
      only(*(isclose(EPS0 / .002 * 9 / (EPS0 / .001 * 9), a) and isclose(integral(lambda x: 9, 0, 1, 10) / .002 / (9 / .001), b) for a, b in ((.5, .5), (.5, 1), (1, .5), (2, 2)))))
    n("12-02.13", 1, r"A charged air capacitor with $120\ \text{V}$ across it is disconnected from its battery. The gap is then completely filled with a material of dielectric constant $4$. What is the voltage across the capacitor now?", r"\text{V}",
      [30, 480, 120, 60], r"The charge cannot change, because the capacitor is isolated. The capacitance becomes 4 times as large, so $V=\dfrac QC$ falls to $\dfrac{120}4=30\ \text{V}$.",
      root(lambda v: 4 * v - 1 * 120, 0, 1000))
    n("12-02.13", 2, r"An air capacitor of $2\ \mu\text{F}$ is connected to a $12\ \text{V}$ battery. With the battery still connected, the gap is completely filled with a material of dielectric constant $5$. How much extra charge does the battery send to the plates?", r"\mu\text{C}",
      [96, 120, 24, 0], r"The voltage stays at $12\ \text{V}$. The charge rises from $2\times12=24\ \mu\text{C}$ to $5\times2\times12=120\ \mu\text{C}$. The battery supplies the difference, $96\ \mu\text{C}$.",
      integral(lambda k: 2 * 12, 1, 5, 100))
    va = root(lambda v: 4 * (12 - v) - (1 + 3) * v, 0, 12)
    n("12-02.14", 2, r"Capacitors of $1\ \mu\text{F}$ and $3\ \mu\text{F}$ are connected in parallel with each other. This pair is connected in series with a $4\ \mu\text{F}$ capacitor across a $12\ \text{V}$ battery. What is the charge on the $3\ \mu\text{F}$ capacitor?", r"\mu\text{C}",
      [18, 24, 36, 6], r"The parallel pair is $1+3=4\ \mu\text{F}$. It is in series with an equal $4\ \mu\text{F}$, so each has $6\ \text{V}$ across it. The charge on the $3\ \mu\text{F}$ capacitor is $3\times6=18\ \mu\text{C}$. The $24\ \mu\text{C}$ on the pair is shared as $6$ and $18$.",
      3 * va)
    n("12-02.14", 3, r"You have many capacitors of $2\ \mu\text{F}$, and none of them may have more than $400\ \text{V}$ across it. What is the smallest number of them that can be joined to act as a $4\ \mu\text{F}$ capacitor across $1000\ \text{V}$?", "",
      [18, 6, 12, 15], r"To stand $1000\ \text{V}$, each row needs $3$ in series (2 would have $500\ \text{V}$ each). Such a row has capacitance $\dfrac23\ \mu\text{F}$. To get $4\ \mu\text{F}$ we need $6$ such rows in parallel. The number is $3\times6=18$.",
      min(s * r for s in range(1, 20) for r in range(1, 60) if 1000 / s <= 400 and isclose(2 / s * r, 4)))
    n("12-02.15", 2, r"The electric field between the plates of an air capacitor is $2\times10^5\ \text{V m}^{-1}$. How much energy is stored in each cubic metre of the space between the plates? (Take $\epsilon_0=8.85\times10^{-12}\ \text{F m}^{-1}$.)", r"\text{J m}^{-3}",
      [0.177, 0.354, r"8.85\times10^{-7}", r"1.77\times10^{-6}"], r"The energy per unit volume of an electric field is $\dfrac12\epsilon_0E^2=\dfrac12\times8.85\times10^{-12}\times4\times10^{10}=0.177\ \text{J m}^{-3}$.",
      .5 * (EPS0 * 1 / .001) * (2e5 * .001) ** 2 / (1 * .001))


def current_electricity(q, n):
    n("12-03.2", 1, r"The current in a wire is $i=3t^2$, with $i$ in amperes and $t$ in seconds. How much charge passes through a cross-section of the wire between $t=1\ \text{s}$ and $t=3\ \text{s}$?", r"\text{C}",
      [26, 24, 12, 30], r"Current is the rate of flow of charge, so $q=\displaystyle\int_1^3 3t^2\,dt=3^3-1^3=26\ \text{C}$. Multiplying the average of the first and last currents, $15\ \text{A}$, by $2\ \text{s}$ gives $30\ \text{C}$. That is wrong, because the current does not rise evenly.",
      integral(lambda t: 3 * t * t, 1, 3))
    q("12-03.2", 2, r"In a salt solution, $2\times10^{16}$ positive ions pass to the right through a cross-section each second, and $3\times10^{16}$ negative ions pass to the left. Each ion has a charge of size $1.6\times10^{-19}\ \text{C}$. What is the electric current?",
      [r"$8\ \text{mA}$ to the right", r"$1.6\ \text{mA}$ to the left", r"$8\ \text{mA}$ to the left", r"$1.6\ \text{mA}$ to the right"],
      r"Negative charge moving to the left has the same effect as positive charge moving to the right. So the two flows add: $(2+3)\times10^{16}\times1.6\times10^{-19}=8\times10^{-3}\ \text{A}$, to the right.",
      num(sum(num_ * s * QE * d for num_, s, d in ((2e16, 1, 1), (3e16, -1, -1))) * 1e3, 8, -1.6, -8, 1.6))
    n("12-03.2", 2, r"An electron moves round a circle of radius $5\times10^{-11}\ \text{m}$ at $2.2\times10^6\ \text{m s}^{-1}$. What is the average current at a point on the circle? (Take $e=1.6\times10^{-19}\ \text{C}$.)", r"\text{mA}",
      ["1.1", "7.0", "0.18", "2.2"], r"The electron passes the point once in each period $T=\dfrac{2\pi r}v=\dfrac{2\pi\times5\times10^{-11}}{2.2\times10^6}=1.43\times10^{-16}\ \text{s}$. The current is $\dfrac eT=\dfrac{1.6\times10^{-19}}{1.43\times10^{-16}}\approx1.1\times10^{-3}\ \text{A}$.",
      QE * 1e3 / integral(lambda t: 5e-11 / 2.2e6, 0, 2 * pi, 100), tol=.03)
    q("12-03.3", 1, "The free electrons in a copper wire move fast at room temperature even when the wire is not connected to a battery. Why is there no current in it?",
      ["As many electrons cross any section in one direction as in the opposite direction", "The electrons move only at the surface of the wire", "The positive ions move along with the electrons and cancel the current", "The electrons stop each time they meet an ion and do not move again"],
      "The thermal velocities of the electrons point in all directions at random. On average the flows in opposite directions are equal, so no net charge is carried. An electric field adds a small drift in one direction, and that is the current.",
      "NCERT 12-03.3: number of electrons travelling in any direction will be equal to the number of electrons travelling in the opposite direction")
    q("12-03.3", 2, r"Two thin discs with fixed charges $+Q$ and $-Q$ are attached to the two ends of a neutral metal cylinder. Nothing else is connected. What current flows in the cylinder?",
      ["A current that lasts for a very short time and then stops", "A steady current that goes on for ever", "No current at any time, because the cylinder is neutral", "A current that slowly grows, because the electrons keep speeding up"],
      r"The field of the discs drives the free electrons towards the $+Q$ end. They collect there and cancel the field inside the metal, and then the current stops. A steady current needs a device such as a cell that keeps replacing the charges at the ends.",
      "NCERT 12-03.3: there will be a current for a very short while and no current thereafter")
    q("12-03.3", 1, "Which charged particles carry the electric current in a copper wire, and which carry it in a solution of salt in water?",
      ["Electrons in the wire, and both positive and negative ions in the solution", "Electrons in both", "Both positive and negative ions in both", "Positive copper ions in the wire, and electrons in the solution"],
      "In a solid metal the positive ions are held in fixed positions, and only the free electrons move. In an electrolyte there are no free electrons, but the ions of both signs can move through the liquid, in opposite directions.",
      "NCERT 12-03.3: electrolytic solutions where positive and negative charges both can move")
    n("12-03.4", 2, r"A wire of resistance $8\ \Omega$ is stretched evenly until it is $1.5$ times as long. Its volume does not change. What is its resistance now?", r"\Omega",
      [18, 12, 8, 5.3], r"$R=\dfrac{\rho l}A$. The length becomes $1.5$ times as large. The volume $lA$ is fixed, so the area is divided by $1.5$. The resistance is multiplied by $1.5^2=2.25$: $8\times2.25=18\ \Omega$.",
      8 * integral(lambda x: 1 / (1 / 1.5), 0, 1.5, 100))
    dims = (1, 2, 4)
    res = [dims[i] / (8 / dims[i]) for i in range(3)]
    q("12-03.4", 2, r"A solid metal block measures $a\times2a\times4a$. Its resistance can be measured between any pair of opposite faces. What is the ratio of the largest resistance to the smallest?",
      ["$16:1$", "$4:1$", "$8:1$", "$2:1$"],
      r"$R=\dfrac{\rho l}A$. The largest is along $4a$, where the area is $a\times2a$: $R=\dfrac{4a\rho}{2a^2}=\dfrac{2\rho}a$. The smallest is along $a$, where the area is $2a\times4a$: $R=\dfrac{a\rho}{8a^2}=\dfrac\rho{8a}$. The ratio is $16$, because both length and area change.",
      num(max(res) / min(res), 16, 4, 8, 2))
    n("12-03.4", 2, r"A current of $2\ \text{A}$ flows in a copper wire with a cross-section of $1\ \text{mm}^2$. The resistivity of copper is $1.7\times10^{-8}\ \Omega\,\text{m}$. What is the electric field inside the wire?", r"\text{V m}^{-1}",
      [r"3.4\times10^{-2}", r"8.5\times10^{-9}", r"3.4\times10^{-8}", r"1.2\times10^{8}"], r"The current density is $j=\dfrac IA=\dfrac2{10^{-6}}=2\times10^6\ \text{A m}^{-2}$. Ohm's law in the form $E=\rho j$ gives $1.7\times10^{-8}\times2\times10^6=3.4\times10^{-2}\ \text{V m}^{-1}$. The length of the wire is not needed.",
      2 * (1.7e-8 * 5 / 1e-6) / 5)
    n("12-03.5", 2, r"A copper wire with a cross-section of $1.0\ \text{mm}^2$ carries a current of $1.36\ \text{A}$. There are $8.5\times10^{28}$ free electrons in each cubic metre. What is the drift speed of the electrons? (Take $e=1.6\times10^{-19}\ \text{C}$.)", r"\text{mm s}^{-1}",
      ["0.10", "1.0", "10", r"1.0\times10^{5}"], r"$v_d=\dfrac I{neA}=\dfrac{1.36}{8.5\times10^{28}\times1.6\times10^{-19}\times10^{-6}}=1.0\times10^{-4}\ \text{m s}^{-1}=0.10\ \text{mm s}^{-1}$. The drift is very slow. A lamp still lights at once, because the electric field is set up along the whole circuit almost immediately.",
      root(lambda v: 8.5e28 * QE * 1e-6 * v - 1.36, 0, 1) * 1e3)
    q("12-03.5", 2, r"A potential difference $V$ is applied across a copper wire of length $L$ and diameter $d$. In a second experiment the potential difference is $2V$ and the wire is of copper with length $2L$ and diameter $\dfrac d2$, at the same temperature. How does the drift speed of the electrons compare with that in the first experiment?",
      ["It is the same", "It is 2 times as large", "It is 4 times as large", "It is one quarter as large"],
      r"$v_d=\dfrac{eE\tau}m$ with $E=\dfrac VL$. The field $\dfrac{2V}{2L}$ is unchanged, and so is $\tau$, so the drift speed is the same. The diameter affects the current, which falls to one quarter, but not the drift speed.",
      num((2 / (2 / .5 ** 2)) / .5 ** 2 / 1, 1, 2, 4, 1 / 4))
    q("12-03.6", 1, "A certain device carries a current of 10 mA when 1 V is applied across it. When the 1 V is applied the other way round, the current is less than 0.001 mA. In what way does this device fail to obey Ohm's law?",
      ["Its current depends on the sign of the voltage, not only on its size", "Its current is proportional to the voltage in both directions", "It has several voltages for the same current", "Its current is zero for every voltage"],
      "An ohmic conductor would carry 10 mA in the opposite direction. In this device the size of the current depends on the direction of the voltage. A semiconductor diode behaves like this.",
      "NCERT 12-03.6: does not produce a current of the same magnitude as I in the opposite direction")
    lamp = [(1, .2), (4, .5)]
    q("12-03.6", 1, r"The current in a filament lamp is $0.20\ \text{A}$ at $1\ \text{V}$ and $0.50\ \text{A}$ at $4\ \text{V}$. Which statement is correct?",
      [r"The lamp does not obey Ohm's law, because its resistance rises from $5\ \Omega$ to $8\ \Omega$", r"The lamp obeys Ohm's law, because the current rises with the voltage", r"The lamp does not obey Ohm's law, because its resistance falls from $8\ \Omega$ to $5\ \Omega$", r"The lamp obeys Ohm's law, with a resistance of $10\ \Omega$"],
      r"$\dfrac VI$ is $\dfrac1{0.20}=5\ \Omega$ and then $\dfrac4{0.50}=8\ \Omega$. Ohm's law needs $V$ to be proportional to $I$, so that $\dfrac VI$ is constant. It is not enough that the current rises. The filament gets hot, and this raises its resistance.",
      only(*(r == tuple(v / i for v, i in lamp) for r in ((5, 8), (5, 5), (8, 5), (10, 10)))))
    q("12-03.6", 2, "The graph of current against voltage for a piece of GaAs rises, then falls for a range of voltages, and then rises again. Which statement about this material is correct?",
      ["The same current can flow at more than one voltage", "The same voltage always gives more than one current", "It obeys Ohm's law in the range where the current falls", "Its resistance is zero in the range where the current falls"],
      "A horizontal line (one value of current) can cut a graph that rises, falls and rises again at more than one point. So there is more than one voltage for the same current. In the falling part more voltage gives less current, which is the opposite of what Ohm's law says.",
      "NCERT 12-03.6: there is more than one value of V for the same current I")
    q("12-03.7", 1, "Which list gives copper, silicon and glass in order of increasing resistivity at room temperature?",
      ["Copper, silicon, glass", "Glass, silicon, copper", "Silicon, copper, glass", "Copper, glass, silicon"],
      r"Metals such as copper have the lowest resistivity, about $10^{-8}\ \Omega\,\text{m}$. Insulators such as glass have resistivities more than $10^{18}$ times as large. Semiconductors such as silicon lie in between.",
      "NCERT 12-03.7: conductors, semiconductors and insulators")
    rho = 5e7 * 1e-6 / .1
    q("12-03.7", 2, r"A rod $10\ \text{cm}$ long with a cross-section of $1\ \text{mm}^2$ has a resistance of $5\times10^7\ \Omega$. Which kind of material is it most likely to be?",
      ["A semiconductor", "A metal", "An insulator such as rubber", "A superconductor"],
      r"$\rho=\dfrac{RA}l=\dfrac{5\times10^7\times10^{-6}}{0.1}=500\ \Omega\,\text{m}$. Metals have resistivities of $10^{-8}$ to $10^{-6}\ \Omega\,\text{m}$, and insulators above about $10^{10}\ \Omega\,\text{m}$. This value lies in between. The large resistance is due mostly to the thin shape.",
      only(1e-5 < rho < 1e6, rho <= 1e-6, rho >= 1e10, rho == 0))
    q("12-03.7", 1, "A very small amount of a suitable impurity is mixed into a pure semiconductor. What happens to its resistivity, and why is this useful?",
      ["It falls by a large factor, so the material can be given the properties needed for electronic devices", "It rises by a large factor, so the material becomes a good insulator", "It does not change, so the material makes good standard resistors", "It falls to zero, so the material becomes a superconductor"],
      "Suitable impurities add charge carriers. A pure semiconductor has few carriers, so even a few impurity atoms in a million lower the resistivity a great deal. Diodes and transistors are made in this way.",
      "NCERT 12-03.7: semiconductors can be decreased by adding small amount of suitable impurities")
    q("12-03.8", 1, "A copper wire and a germanium rod, both at room temperature, are cooled in liquid nitrogen. What happens to their resistances?",
      ["The resistance of the copper falls and that of the germanium rises", "Both resistances fall", "Both resistances rise", "The resistance of the copper rises and that of the germanium falls"],
      "In copper the number of free electrons hardly changes. When it is cold the electrons collide less often, so the resistance falls. In germanium cooling greatly reduces the number of free electrons, and this effect wins: the resistance rises.",
      "NCERT 12-03.8: Unlike metals, the resistivities of semiconductors decrease with increasing temperatures")
    n("12-03.8", 2, r"A metal wire has resistance $20\ \Omega$ at $20^\circ\text{C}$. Its temperature coefficient of resistance, referred to $20^\circ\text{C}$, is $4\times10^{-3}\ {}^\circ\text{C}^{-1}$. At what temperature is its resistance $26\ \Omega$?", r"{}^\circ\text{C}",
      [95, 75, 325, 55], r"$26=20\left[1+4\times10^{-3}(T-20)\right]$ gives $T-20=\dfrac{0.3}{4\times10^{-3}}=75$. So $T=95^\circ\text{C}$. The formula gives the rise above the reference temperature, so the $20^\circ$ must be added.",
      root(lambda t: 20 * (1 + 4e-3 * (t - 20)) - 26, 0, 500))
    n("12-03.8", 3, r"A metal wire of resistance $10\ \Omega$ has temperature coefficient $+4\times10^{-3}\ {}^\circ\text{C}^{-1}$. It is to be joined in series with a carbon resistor of temperature coefficient $-5\times10^{-4}\ {}^\circ\text{C}^{-1}$, so that the total resistance does not change with temperature. What must the resistance of the carbon resistor be? (All values are at the same reference temperature.)", r"\Omega",
      [80, 10, 1.25, 20], r"The rise of one must equal the fall of the other: $R_1\alpha_1\Delta T=R_2|\alpha_2|\Delta T$. $R_2=\dfrac{10\times4\times10^{-3}}{5\times10^{-4}}=80\ \Omega$. The carbon has the smaller coefficient, so its resistance must be larger.",
      root(lambda r: 10 * (1 + 4e-3 * 50) + r * (1 - 5e-4 * 50) - 10 - r, 0, 1000))
    n("12-03.9", 2, r"Two lamps are marked $220\ \text{V}, 100\ \text{W}$ and $220\ \text{V}, 25\ \text{W}$. They are connected in series across a $220\ \text{V}$ supply. What total power do they use? (Take their resistances as constant.)", r"\text{W}",
      [20, 125, 62.5, 5], r"$R=\dfrac{V^2}P$, so the $25\ \text{W}$ lamp has 4 times the resistance of the other. In series $\dfrac1P=\dfrac1{100}+\dfrac1{25}$, so $P=20\ \text{W}$. The $25\ \text{W}$ lamp has the larger resistance and is the brighter of the two here.",
      220 ** 2 / (220 ** 2 / 100 + 220 ** 2 / 25))
    q("12-03.9", 2, r"A power station sends a fixed power to a town through cables of fixed resistance. The voltage of the supply is raised from $11\ \text{kV}$ to $110\ \text{kV}$. How does the power lost as heat in the cables change?",
      ["It becomes 100 times smaller", "It becomes 10 times smaller", "It becomes 100 times larger", "It does not change, because the power sent is the same"],
      r"The current is $I=\dfrac PV$, so 10 times the voltage needs one tenth of the current. The loss in the cables is $I^2R_c$, which falls by a factor of $10^2=100$. Using $\dfrac{V^2}{R_c}$ is wrong, because $V$ is not the voltage across the cables.",
      num((1e6 / 11e3) ** 2 / (1e6 / 110e3) ** 2, 100, 10, 1 / 100, 1))
    n("12-03.10", 2, r"A battery of emf $8.0\ \text{V}$ and internal resistance $0.5\ \Omega$ is being charged with a current of $3.0\ \text{A}$. What is the potential difference between its terminals?", r"\text{V}",
      [9.5, 6.5, 8.0, 1.5], r"While charging, the current is pushed into the positive terminal, against the emf. The terminal voltage must supply both the emf and the drop in the internal resistance: $V=\varepsilon+Ir=8.0+1.5=9.5\ \text{V}$. It would be $6.5\ \text{V}$ if the battery were delivering $3.0\ \text{A}$.",
      root(lambda v: (v - 8) / .5 - 3, 0, 50))
    n("12-03.10", 1, r"A voltmeter of very high resistance reads $1.50\ \text{V}$ across a cell on open circuit. When a $4.0\ \Omega$ resistor is connected across the cell, the reading falls to $1.20\ \text{V}$. What is the internal resistance of the cell?", r"\Omega",
      ["1.0", "0.30", "5.0", "0.80"], r"On open circuit the reading is the emf. With the resistor the current is $\dfrac{1.20}{4.0}=0.30\ \text{A}$. The missing $0.30\ \text{V}$ is dropped inside the cell: $r=\dfrac{0.30}{0.30}=1.0\ \Omega$.",
      root(lambda r: 1.5 * 4 / (4 + r) - 1.2, 0, 50))
    n("12-03.11", 2, r"Five cells, each of emf $1.5\ \text{V}$ and internal resistance $0.2\ \Omega$, are connected in series to an $8\ \Omega$ resistor. By mistake one cell is put in the wrong way round. What current flows?", r"\text{A}",
      ["0.50", "0.83", "0.67", "0.56"], r"The reversed cell cancels one of the others, so the net emf is $4\times1.5-1.5=4.5\ \text{V}$. Its internal resistance still counts, so the total resistance is $8+5\times0.2=9\ \Omega$. The current is $\dfrac{4.5}9=0.50\ \text{A}$.",
      root(lambda i: sum(s * 1.5 - .2 * i for s in (1, 1, 1, 1, -1)) - 8 * i, 0, 5))
    n("12-03.11", 2, r"A cell of emf $2\ \text{V}$ and internal resistance $1\ \Omega$ and a cell of emf $5\ \text{V}$ and internal resistance $2\ \Omega$ are connected in parallel, positive terminal to positive terminal. What is the emf of the combination?", r"\text{V}",
      [3.0, 3.5, 7.0, 4.0], r"$\varepsilon_{eq}=\dfrac{\varepsilon_1/r_1+\varepsilon_2/r_2}{1/r_1+1/r_2}=\dfrac{2+2.5}{1.5}=3.0\ \text{V}$. As a check, a current of $\dfrac{5-2}{3}=1\ \text{A}$ goes round the two cells, so the terminal voltage is $5-2=3\ \text{V}$. It is not the plain average of the emfs.",
      root(lambda v: (2 - v) / 1 + (5 - v) / 2, 0, 10))
    q("12-03.11", 2, r"Four identical cells, each of internal resistance $r$, send the same current through a resistor $R$ whether they are joined in series or in parallel. What is $R$?",
      [r"$r$", r"$4r$", r"$\dfrac r4$", r"$2r$"],
      r"In series $I=\dfrac{4\varepsilon}{R+4r}$. In parallel the emf is $\varepsilon$ and the internal resistance $\dfrac r4$, so $I=\dfrac\varepsilon{R+r/4}$. Setting these equal: $4R+r=R+4r$, so $R=r$. For a larger $R$ the series arrangement gives more current.",
      num(root(lambda R: 4 / (R + 4) - 1 / (R + .25), .01, 50), 1, 4, 1 / 4, 2))
    vn = root(lambda v: (12 - v) + (6 - v) - v / 4, 0, 12)
    q("12-03.12", 2, r"A $12\ \text{V}$ battery and a $6\ \text{V}$ battery, each with internal resistance $1\ \Omega$, are connected in parallel, positive terminal to positive terminal. A $4\ \Omega$ resistor is connected across them. What is the current in the $6\ \text{V}$ battery?",
      [r"$2\ \text{A}$, and the battery is being charged", r"$2\ \text{A}$, and the battery is delivering current", r"$4\ \text{A}$, and the battery is delivering current", "Zero"],
      r"Let the common terminal voltage be $V$. By the junction rule $\dfrac{12-V}1+\dfrac{6-V}1=\dfrac V4$, so $V=8\ \text{V}$. For the $6\ \text{V}$ battery, $\dfrac{6-8}1=-2\ \text{A}$: the current goes into its positive terminal and charges it. The $12\ \text{V}$ battery gives $4\ \text{A}$ and the resistor takes $2\ \text{A}$.",
      num(6 - vn, -2, 2, 4, 0))


def moving_charges(q, n):
    q("12-04.2", 2, r"A wire is bent into a semicircle of radius $R$ and carries a current $I$. It lies in a plane at right angles to a uniform magnetic field $B$. What is the magnitude of the magnetic force on the semicircular wire?",
      [r"$2BIR$", r"$\pi BIR$", r"$BIR$", r"$0$"],
      r"In a uniform field the force on a wire of any shape is $I\vec L\times\vec B$, where $\vec L$ joins its ends directly. Here $L=2R$, so $F=2BIR$. The forces on the pieces are not all parallel, so the full length $\pi R$ cannot be used.",
      num(hypot(integral(lambda t: cos(t), 0, pi), integral(sin, 0, pi)), 2, pi, 1, 0))
    n("12-04.2", 1, r"A straight horizontal rod of mass $50\ \text{g}$ and length $0.5\ \text{m}$ is held up in the air by a horizontal magnetic field of $0.25\ \text{T}$ at right angles to it. What current does the rod carry? (Take $g=10\ \text{m s}^{-2}$.)", r"\text{A}",
      [4, 0.4, 2, 40], r"The magnetic force balances the weight: $BIl=mg$. $I=\dfrac{0.05\times10}{0.25\times0.5}=4\ \text{A}$.",
      root(lambda i: .25 * i * .5 - .05 * 10, 0, 100))
    def half_turn(v, dt=1e-3):
        """Time and radius of half a circle for unit charge, mass and field."""
        x, y, vx, vy, t = 0, 0, v, 0, 0
        while y >= 0 and t < 10 or t < .1:
            a = atan2(vy, vx) + dt
            x, y, vx, vy, t = x + cos(a - dt / 2) * v * dt, y + sin(a - dt / 2) * v * dt, v * cos(a), v * sin(a), t + dt
        return t
    turned = [2 * half_turn(v) / (2 * pi) for v in (1, 2)]
    q("12-04.3", 1, r"Two protons enter a uniform magnetic field together, at the same point and at right angles to the field. Their speeds are $v$ and $2v$. Which one comes back to the starting point first? (Ignore the force between the protons.)",
      ["Both come back at the same time", r"The one with speed $2v$, in half the time of the other", r"The one with speed $v$, in half the time of the other", r"The one with speed $2v$, in one quarter of the time of the other"],
      r"The radius is $r=\dfrac{mv}{qB}$, so the faster proton has a circle twice as large. The time for one turn is $\dfrac{2\pi r}v=\dfrac{2\pi m}{qB}$, which does not contain the speed. Both take the same time. The cyclotron is based on this fact.",
      num(turned[0] / turned[1], 1, 2, 1 / 2, 4, tol=.01))
    n("12-04.4", 2, r"A piece of wire $2\ \text{cm}$ long carries a current of $5\ \text{A}$. What is the magnetic field due to this piece alone at a point $20\ \text{cm}$ from it, on a line that makes $30^\circ$ with the current? (Take $\dfrac{\mu_0}{4\pi}=10^{-7}\ \text{T m A}^{-1}$ and treat the piece as very short.)", r"\text{T}",
      [r"1.25\times10^{-7}", r"2.2\times10^{-7}", r"2.5\times10^{-7}", r"2.5\times10^{-8}"], r"By the Biot-Savart law $dB=\dfrac{\mu_0}{4\pi}\dfrac{I\,dl\sin\theta}{r^2}=10^{-7}\times\dfrac{5\times0.02\times0.5}{0.04}=1.25\times10^{-7}\ \text{T}$.",
      1e-7 * 5 * abs(cross((.02, 0, 0), (.2 * cos(pi / 6), .1, 0))[2]) / .2 ** 3)
    b = cross((1, 0, 0), (0, 0, 1))
    q("12-04.4", 2, r"A short piece of wire at the origin carries a current in the $+x$ direction. In which direction is its magnetic field at a point on the positive z-axis?",
      [r"$-y$", r"$+y$", r"$+x$", r"$-z$"],
      r"By the Biot-Savart law $d\vec B$ is along $d\vec l\times\vec r$. Here this is $\hat i\times\hat k=-\hat j$. The right-hand rule gives the same result: with the thumb along $+x$, the fingers above the wire point along $-y$.",
      only(*(o == b for o in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (0, 0, -1)))))
    loop = lambda x, R=1, I=1: integral(lambda t: I * R * cross((0, -sin(t), cos(t)), (x, -R * cos(t), -R * sin(t)))[0] / (x * x + R * R) ** 1.5, 0, 2 * pi, 400)
    q("12-04.5", 2, r"A circular loop of radius $R$ carries a steady current. What is the ratio of the magnetic field at its centre to the field at a point on its axis at a distance $\sqrt3R$ from the centre?",
      ["$8:1$", "$4:1$", "$2:1$", r"$3\sqrt3:1$"],
      r"On the axis $B=\dfrac{\mu_0IR^2}{2(x^2+R^2)^{3/2}}$. At the centre $(x^2+R^2)^{3/2}=R^3$. At $x=\sqrt3R$ it is $(4R^2)^{3/2}=8R^3$. The ratio is $8:1$.",
      num(loop(0) / loop(sqrt(3)), 8, 4, 2, 3 * sqrt(3)))
    q("12-04.5", 2, r"A wire of fixed length is bent into a single circular loop. With a current $I$, the magnetic field at its centre is $B$. The same wire is now wound into a flat circular coil of 3 turns and carries the same current. What is the field at the centre of the coil?",
      ["$9B$", "$3B$", "$B$", r"$\dfrac B3$"],
      r"The radius of the 3-turn coil is one third of that of the single loop. $B=\dfrac{\mu_0NI}{2R}$: $N$ is 3 times as large and $R$ is 3 times as small, so the field is 9 times as large.",
      num(3 * loop(0, 1 / 3) / loop(0), 9, 3, 1, 1 / 3))
    q("12-04.5", 2, r"Two circular loops have the same centre, and their planes are at right angles to each other. One has radius $R$ and carries $3\ \text{A}$. The other has radius $2R$ and carries $8\ \text{A}$. What is the magnitude of the magnetic field at the centre, in SI units?",
      [r"$\dfrac{5\mu_0}{2R}$", r"$\dfrac{7\mu_0}{2R}$", r"$\dfrac{\mu_0}{2R}$", r"$\dfrac{11\mu_0}{2R}$"],
      r"The fields are $\dfrac{3\mu_0}{2R}$ and $\dfrac{8\mu_0}{2(2R)}=\dfrac{4\mu_0}{2R}$. Each is along the axis of its own loop, so they are at right angles to each other. The resultant is $\sqrt{3^2+4^2}\,\dfrac{\mu_0}{2R}=\dfrac{5\mu_0}{2R}$.",
      num(hypot(loop(0, 1, 3), loop(0, 2, 8)) / loop(0), 5, 7, 1, 11))
    def circulation(wires, steps=2000):
        """Line integral of B, in units of mu0, round a unit circle for long wires (I, x, y)."""
        total = 0
        for i in range(steps):
            t = 2 * pi * (i + .5) / steps
            for I, x, y in wires:
                dx, dy = cos(t) - x, sin(t) - y
                total += I / (2 * pi) * (dy * sin(t) + dx * cos(t)) / (dx * dx + dy * dy) * 2 * pi / steps
        return total
    q("12-04.6", 1, r"A closed loop is drawn in the plane of the page. A wire carrying $3\ \text{A}$ out of the page and a wire carrying $5\ \text{A}$ into the page pass through the area inside the loop. A wire carrying $4\ \text{A}$ out of the page passes outside the loop. What is the magnitude of $\displaystyle\oint\vec B\cdot d\vec l$ round the loop?",
      [r"$\mu_0\times2\ \text{A}$", r"$\mu_0\times8\ \text{A}$", r"$\mu_0\times6\ \text{A}$", r"$\mu_0\times12\ \text{A}$"],
      r"Ampere's law counts only the currents that pass through the loop, with their signs: $3-5=-2\ \text{A}$. The magnitude is $\mu_0\times2\ \text{A}$. The outside wire changes $\vec B$ at points on the loop, but it adds nothing to the closed line integral.",
      num(abs(circulation([(3, .3, .1), (-5, -.4, .2), (4, 2, 1)])), 2, 8, 6, 12))
    shell = [(1 / 720, cos(2 * pi * i / 720), sin(2 * pi * i / 720)) for i in range(720)]
    by = lambda x: sum(I * (x - a) / ((x - a) ** 2 + b_ ** 2) for I, a, b_ in shell) / (2 * pi)
    q("12-04.6", 2, r"A long thin-walled metal pipe of radius $a$ carries a steady current $I$ spread evenly round its wall. What is the magnetic field at a distance $\dfrac a2$ from the axis, and at a distance $2a$ from the axis?",
      [r"$0$ and $\dfrac{\mu_0I}{4\pi a}$", r"$\dfrac{\mu_0I}{4\pi a}$ and $\dfrac{\mu_0I}{4\pi a}$", r"$\dfrac{\mu_0I}{\pi a}$ and $\dfrac{\mu_0I}{4\pi a}$", r"$0$ and $\dfrac{\mu_0I}{2\pi a}$"],
      r"A circle of radius $\dfrac a2$ encloses no current, so $B=0$ inside the pipe. A circle of radius $2a$ encloses the whole current: $B(2\pi\cdot2a)=\mu_0I$, so $B=\dfrac{\mu_0I}{4\pi a}$, as if the current were along the axis.",
      only(*(isclose(by(.5), x, abs_tol=1e-6) and isclose(by(2), y, rel_tol=1e-4) for x, y in ((0, 1 / 4 / pi), (1 / 4 / pi, 1 / 4 / pi), (1 / pi, 1 / 4 / pi), (0, 1 / 2 / pi)))))
    axis = lambda per_metre, L: integral(lambda x: MU0 * per_metre * .01 ** 2 / (2 * (x * x + .01 ** 2) ** 1.5), -L / 2, L / 2)
    n("12-04.7", 1, r"A solenoid $40\ \text{cm}$ long has $800$ turns wound evenly on a tube of radius $1\ \text{cm}$. It carries a current of $2.5\ \text{A}$. What is the magnetic field near its middle? (Take $\mu_0=4\pi\times10^{-7}\ \text{T m A}^{-1}$.)", r"\text{T}",
      [r"6.3\times10^{-3}", r"2.5\times10^{-3}", r"6.3\times10^{-5}", r"1.0\times10^{-3}"], r"$n=\dfrac{800}{0.40}=2000$ turns per metre. $B=\mu_0nI=4\pi\times10^{-7}\times2000\times2.5=6.3\times10^{-3}\ \text{T}$. The formula needs the turns per metre, not the total number of turns.",
      axis(2000 * 2.5, .4), tol=.01)
    q("12-04.7", 1, "An electron is fired along the axis of a long solenoid that carries a steady current. What path does it follow well inside the solenoid?",
      ["It moves straight along the axis at constant speed", "It moves along the axis and speeds up", "It moves in a circle round the axis", "It moves in a helix round the axis"],
      r"Inside a long solenoid the field is parallel to the axis, and so is the velocity. $\vec F=q\vec v\times\vec B=0$ when $\vec v$ is parallel to $\vec B$. A helix needs a component of velocity at right angles to the axis.",
      only(cross((3, 0, 0), (2, 0, 0)) == (0, 0, 0), *[cross((3, 0, 0), (2, 0, 0)) != (0, 0, 0)] * 3))
    q("12-04.7", 2, r"Two long solenoids have the same axis. The inner one has $1000$ turns per metre and carries $2\ \text{A}$. The outer one has $1500$ turns per metre and carries $1\ \text{A}$ in the opposite sense. What is the magnetic field at a point outside the inner solenoid but inside the outer one? (Take $\mu_0=4\pi\times10^{-7}\ \text{T m A}^{-1}$.)",
      [r"$1.9\ \text{mT}$", r"$0.63\ \text{mT}$", r"$4.4\ \text{mT}$", r"$2.5\ \text{mT}$"],
      r"A long solenoid has almost no field outside it, so the inner one does not matter at this point. The outer one gives $\mu_0nI=4\pi\times10^{-7}\times1500\times1=1.9\times10^{-3}\ \text{T}$. Inside the inner solenoid the net field would be $0.63\ \text{mT}$.",
      num(axis(1500, 2) * 1e3, 1.9, .63, 4.4, 2.5, tol=.02))
    q("12-04.8", 2, r"Three long straight parallel wires lie in one plane, each a distance $d$ from the next. All three carry the same current $I$ in the same direction. What is the magnitude of the magnetic force per unit length on one of the outer wires?",
      [r"$\dfrac{3\mu_0I^2}{4\pi d}$", r"$\dfrac{\mu_0I^2}{2\pi d}$", r"$\dfrac{\mu_0I^2}{\pi d}$", r"$\dfrac{\mu_0I^2}{4\pi d}$"],
      r"Parallel currents attract, so both other wires pull the outer wire the same way. The wire at $d$ gives $\dfrac{\mu_0I^2}{2\pi d}$ and the wire at $2d$ gives half as much. The total is $\dfrac32\times\dfrac{\mu_0I^2}{2\pi d}=\dfrac{3\mu_0I^2}{4\pi d}$. The force on the middle wire is zero.",
      num(sum(1 / (2 * pi * x) for x in (1, 2)), 3 / 4 / pi, 1 / 2 / pi, 1 / pi, 1 / 4 / pi))
    n("12-04.8", 2, r"A long straight wire carries $20\ \text{A}$. A rectangular loop carrying $10\ \text{A}$ lies in the same plane, with its two $30\ \text{cm}$ sides parallel to the wire, at distances of $2\ \text{cm}$ and $8\ \text{cm}$ from it. What is the net magnetic force on the loop? (Take $\dfrac{\mu_0}{2\pi}=2\times10^{-7}\ \text{T m A}^{-1}$.)", r"\text{N}",
      [r"4.5\times10^{-4}", r"6.0\times10^{-4}", r"7.5\times10^{-4}", r"1.5\times10^{-4}"], r"The near side feels $2\times10^{-7}\times\dfrac{20\times10}{0.02}\times0.3=6.0\times10^{-4}\ \text{N}$. The far side feels $1.5\times10^{-4}\ \text{N}$ in the opposite direction, because its current is reversed. The forces on the two short sides cancel. The net force is $4.5\times10^{-4}\ \text{N}$.",
      -10 * .3 * integral(lambda x: diff(lambda s: 2e-7 * 20 / s, x, 1e-6), .02, .08))
    q("12-04.9", 2, r"A particle of mass $m$ and charge $q$ moves at constant speed in a circle. What is the ratio of its magnetic moment to its angular momentum about the centre?",
      [r"$\dfrac q{2m}$", r"$\dfrac qm$", r"$\dfrac{2q}m$", "It depends on the speed and the radius"],
      r"The moving charge is a current $\dfrac{qv}{2\pi r}$ round an area $\pi r^2$, so its magnetic moment is $\dfrac{qvr}2$. Its angular momentum is $mvr$. The ratio is $\dfrac q{2m}$: both $v$ and $r$ cancel.",
      only(*(all(isclose((v / (2 * pi * r)) * pi * r * r / (v * r), k) for v, r in ((1, 1), (2, 3))) for k in (.5, 1, 2)), False))
    n("12-04.9", 2, r"A rectangular coil of 50 turns measures $4\ \text{cm}\times5\ \text{cm}$ and carries $2\ \text{A}$. It is in a uniform magnetic field of $0.3\ \text{T}$, and the plane of the coil makes $60^\circ$ with the field. What is the torque on the coil?", r"\text{N m}",
      ["0.030", "0.052", "0.060", r"6.0\times10^{-4}"], r"$\tau=NIAB\sin\theta$, where $\theta$ is the angle between the field and the normal to the coil: $\theta=90^\circ-60^\circ=30^\circ$. $\tau=50\times2\times20\times10^{-4}\times0.3\times0.5=0.030\ \text{N m}$. Using $60^\circ$ itself gives the wrong value $0.052$.",
      abs(cross((50 * 2 * 20e-4, 0, 0), (.3 * sin(radians(60)), .3 * cos(radians(60)), 0))[2]))
    n("12-04.10", 2, r"A galvanometer of resistance $99\ \Omega$ gives full-scale deflection for $1\ \text{mA}$. What shunt resistance turns it into an ammeter that reads up to $100\ \text{mA}$?", r"\Omega",
      ["1.0", "0.99", "9.9", "0.010"], r"At full scale $1\ \text{mA}$ goes through the galvanometer and the other $99\ \text{mA}$ through the shunt, which is in parallel. The voltages are equal: $99\,S=1\times99$, so $S=1.0\ \Omega$.",
      root(lambda s: 100 * s / (s + 99) - 1, 0, 100))
    turn = lambda N, I=1: root(lambda angle: 3 * angle - N * I * .2, 0, 10)  # spring torque equals coil torque
    q("12-04.10", 2, "The number of turns in the coil of a galvanometer is doubled, using the same kind of wire and the same size of coil, so that the resistance of the coil also doubles. What happens to its current sensitivity and its voltage sensitivity?",
      ["The current sensitivity doubles and the voltage sensitivity stays the same", "Both double", "The current sensitivity stays the same and the voltage sensitivity doubles", "The current sensitivity doubles and the voltage sensitivity halves"],
      r"The deflection per unit current is $\dfrac{NAB}k$, which doubles with $N$. The deflection per unit voltage is $\dfrac{NAB}{kR}$. Both $N$ and $R$ double, so it does not change.",
      only(*(isclose(turn(2) / turn(1), a) and isclose(turn(2, 1 / 2) / turn(1, 1), b) for a, b in ((2, 1), (2, 2), (1, 2), (2, .5)))))


def magnetism_and_matter(q, n):
    q("12-05.2", 2, r"A thin bar magnet of magnetic moment $m$ is cut into two equal halves, each with half the length. The two halves are then joined end to end at a right angle, with the south pole of one touching the north pole of the other. What is the magnetic moment of this arrangement?",
      [r"$\dfrac m{\sqrt2}$", r"$m$", r"$\dfrac m2$", r"$\sqrt2\,m$"],
      r"Each half is a complete magnet with moment $\dfrac m2$, because the pole strength is the same and the length is halved. The two moments are at right angles, so they add as vectors: $\sqrt{\left(\dfrac m2\right)^2+\left(\dfrac m2\right)^2}=\dfrac m{\sqrt2}$.",
      num(hypot(.5, .5), 1 / sqrt(2), 1, 1 / 2, sqrt(2)))
    q("12-05.3", 1, "A closed surface is drawn so that the north pole of a bar magnet is inside it and the south pole is outside. What is the net magnetic flux through this surface?",
      ["Zero, because the lines that leave outside the magnet return through its inside", "Positive, because field lines start from the north pole", "Negative, because the south pole is outside", "It depends on how close the surface is to the north pole"],
      "Magnetic field lines are closed loops. Inside the magnet they run from the south end to the north end, so they enter the surface through the magnet itself. As many lines enter as leave, and the net flux is zero. There is no isolated north pole that could act as a source.",
      "NCERT 12-05.3: The net magnetic flux through any closed surface is zero")
    def cube_flux(f):
        """Net flux of f(x, y, z) out of the cube from 1 to 2 on each axis, by sampling the faces."""
        s = [1.1, 1.3, 1.5, 1.7, 1.9]
        return sum(f(2, a, b)[0] - f(1, a, b)[0] + f(a, 2, b)[1] - f(a, 1, b)[1] + f(a, b, 2)[2] - f(a, b, 1)[2] for a in s for b in s)
    q("12-05.3", 3, r"Which of these cannot be a magnetic field in any region? ($B_0$ and $a$ are constants.)",
      [r"$\vec B=\dfrac{B_0}a\left(x\,\hat i+y\,\hat j\right)$", r"$\vec B=\dfrac{B_0}a\left(x\,\hat i-y\,\hat j\right)$", r"$\vec B=\dfrac{B_0}a\left(-y\,\hat i+x\,\hat j\right)$", r"$\vec B=B_0\,\hat k$"],
      r"The net magnetic flux out of any closed surface must be zero. The field $x\,\hat i+y\,\hat j$ points away from the z-axis everywhere, so a closed cylinder round this axis has flux only outwards. This is impossible without isolated poles. In $x\,\hat i-y\,\hat j$ the outflow along x is balanced by the inflow along y, and the other two have no net outflow.",
      only(*(abs(cube_flux(f)) > 1e-9 for f in (lambda x, y, z: (x, y, 0), lambda x, y, z: (x, -y, 0), lambda x, y, z: (-y, x, 0), lambda x, y, z: (0, 0, 1)))))
    n("12-05.4", 1, r"A uniformly magnetised rod has a volume of $2\times10^{-4}\ \text{m}^3$ and a magnetic moment of $10\ \text{A m}^2$. What is its magnetisation?", r"\text{A m}^{-1}",
      [r"5\times10^{4}", r"2\times10^{-3}", r"2\times10^{-5}", r"5\times10^{3}"], r"Magnetisation is the magnetic moment per unit volume: $M=\dfrac{10}{2\times10^{-4}}=5\times10^4\ \text{A m}^{-1}$. The unit fits: $\dfrac{\text{A m}^2}{\text{m}^3}=\text{A m}^{-1}$.",
      root(lambda m: m * 2e-4 - 10, 0, 1e6))
    n("12-05.4", 2, r"An iron rod fills a long solenoid. The current in the solenoid gives a magnetic intensity $H=1000\ \text{A m}^{-1}$, and the magnetic field in the iron is $B=1.0\ \text{T}$. What is the magnetisation of the iron? (Take $\mu_0=4\pi\times10^{-7}\ \text{T m A}^{-1}$.)", r"\text{A m}^{-1}",
      [r"7.9\times10^{5}", r"1.0\times10^{3}", r"1.0\times10^{-3}", r"8.0\times10^{8}"], r"$B=\mu_0(H+M)$, so $M=\dfrac B{\mu_0}-H=7.96\times10^5-0.01\times10^5\approx7.9\times10^5\ \text{A m}^{-1}$. Nearly all the field comes from the iron. The current alone would give only $\mu_0H=1.3\ \text{mT}$.",
      root(lambda m: MU0 * (1000 + m) - 1, 0, 1e7), tol=.01)


def induction(q, n):
    q("12-06.2", 1, "A coil is connected to a galvanometer, and a bar magnet points along the axis of the coil. In which of these cases does the galvanometer show no deflection?",
      ["The coil and the magnet move in the same direction with the same velocity", "The magnet moves towards the coil, which is at rest", "The coil moves towards the magnet, which is at rest", "The magnet and the coil move away from each other"],
      "What matters is the motion of the magnet relative to the coil. If they move together, the field through the coil does not change and no current is induced. In the other three cases the distance between them changes.",
      "NCERT 12-06.2: relative motion between the magnet and the coil that is responsible for generation")
    q("12-06.2", 1, "Two coils are at rest next to each other. One is connected to a galvanometer. The other is connected to a battery through a key. The key is pressed, held down for some time and then released. What does the galvanometer show?",
      ["A short deflection when the key is pressed and an opposite one when it is released, with none in between", "A steady deflection as long as the key is held down", "A short deflection only when the key is pressed", "No deflection at all, because neither coil moves"],
      "A current is induced only while the magnetic field through the first coil is changing. That happens when the current in the other coil starts and when it stops, and the two changes are opposite. A steady current gives a steady field and no induction. No motion is needed.",
      "NCERT 12-06.2: If the key is held pressed continuously, there is no deflection in the galvanometer")
    q("12-06.2", 2, "When the north pole of a magnet is pushed towards a coil, the galvanometer in the coil's circuit deflects to the right. Which of these actions also gives a deflection to the right?",
      ["Pulling the south pole away from the same side of the coil", "Pulling the north pole away from the same side of the coil", "Pushing the south pole towards the same side of the coil", "Holding the north pole at rest close to the coil"],
      "Changing the pole reverses the deflection, and so does changing the direction of motion. Changing both reverses it twice, which gives the original direction. A magnet at rest gives no deflection.",
      only(*(pole * way == 1 for pole, way in ((-1, -1), (1, -1), (-1, 1), (1, 0)))))
    n("12-06.3", 2, r"A long solenoid of radius $3\ \text{cm}$ has a uniform field of $0.02\ \text{T}$ inside it and practically none outside. A circular wire loop of radius $5\ \text{cm}$ surrounds the solenoid, with the same axis. What is the magnetic flux through the loop?", r"\text{Wb}",
      [r"5.7\times10^{-5}", r"1.6\times10^{-4}", r"1.0\times10^{-4}", "0"], r"There is a field only over the cross-section of the solenoid, so $\Phi=B\pi r^2=0.02\times\pi\times(0.03)^2=5.7\times10^{-5}\ \text{Wb}$. The area of the loop itself does not matter as long as it surrounds the solenoid.",
      integral(lambda r: (.02 if r < .03 else 0) * 2 * pi * r, 0, .05, 5000), tol=.01)
    n("12-06.3", 1, r"A flat square coil of one turn and side $0.2\ \text{m}$ is in a uniform magnetic field of $0.5\ \text{T}$. The plane of the coil makes $30^\circ$ with the field. What is the magnetic flux through the coil?", r"\text{Wb}",
      ["0.010", "0.017", "0.020", "0.10"], r"$\Phi=BA\cos\theta$, where $\theta$ is measured from the normal to the coil. Here $\theta=90^\circ-30^\circ=60^\circ$. $\Phi=0.5\times0.04\times\cos60^\circ=0.010\ \text{Wb}$.",
      abs(sum(x * y for x, y in zip((.5, 0, 0), cross((.2 * cos(pi / 6), .2 * sin(pi / 6), 0), (0, 0, .2))))))
    n("12-06.3", 1, r"A flat loop of area $0.05\ \text{m}^2$ is at right angles to a uniform magnetic field of $0.2\ \text{T}$. It is turned over through $180^\circ$ about a diameter. What is the magnitude of the change in the magnetic flux through the loop?", r"\text{Wb}",
      ["0.02", "0.01", "0", "0.04"], r"Flux has a sign, which depends on the direction of the field relative to the area vector of the loop. It changes from $+BA$ to $-BA$. The change is $2BA=2\times0.2\times0.05=0.02\ \text{Wb}$. The loop looks the same at the end, but the field now passes through it the other way.",
      integral(lambda t: .2 * .05 * sin(t), 0, pi))
    n("12-06.4", 2, r"A coil of 200 turns, each of area $10\ \text{cm}^2$, is in a magnetic field of $0.3\ \text{T}$ parallel to its axis. The total resistance of its circuit is $6\ \Omega$. The field is reduced to zero. How much charge flows round the circuit?", r"\text{C}",
      ["0.010", "0.060", r"5.0\times10^{-5}", "0.36"], r"$i=\dfrac NR\left|\dfrac{d\Phi}{dt}\right|$, so the charge is $\dfrac{N\,\Delta\Phi}R=\dfrac{200\times0.3\times10^{-3}}6=0.010\ \text{C}$. It does not depend on how fast the field falls: a quicker change gives a larger current for a shorter time.",
      integral(lambda t: 200 * 1e-3 * .3 * exp(-t) / 6, 0, 40, 20000))
    q("12-06.5", 1, "A bar magnet falls, north pole first, through a fixed horizontal copper ring that forms a closed circuit. Compared with free fall, how does the magnet accelerate as it approaches the ring and as it leaves it? (Ignore the air.)",
      [r"Its acceleration is less than $g$ in both cases", r"Its acceleration is less than $g$ as it approaches and more than $g$ as it leaves", r"Its acceleration is more than $g$ as it approaches and less than $g$ as it leaves", r"Its acceleration is $g$ in both cases, because copper is not magnetic"],
      "By Lenz's law the induced current always opposes the change that causes it. As the magnet approaches, the ring repels it. As it leaves, the ring attracts it and holds it back. The force is upwards both times. The energy of the current comes from the motion of the magnet.",
      "NCERT 12-06.5: opposes the change in magnetic flux that produced it")
    into = cross((0, 1, 0), (1, 0, 0))[2]
    q("12-06.5", 2, "A long straight wire in the plane of the page carries a current up the page. A closed wire loop lies in the same plane, to the right of the wire. The current is increasing. What is the direction of the induced current in the loop, and what is the net force on the loop?",
      ["Anticlockwise, and the loop is pushed away from the wire", "Clockwise, and the loop is pulled towards the wire", "Anticlockwise, and the loop is pulled towards the wire", "Clockwise, and the loop is pushed away from the wire"],
      "To the right of the wire its field points into the page. This field is growing, so the induced current must give a field out of the page inside the loop: it is anticlockwise. In the side of the loop near the wire the current then flows down, opposite to the current in the wire. Opposite currents repel, and this side is in the strongest field, so the loop is pushed away. This also opposes the growth of the flux.",
      only(*((s == (1 if into < 0 else -1)) and (f == (1 if cross((0, -s, 0), (0, 0, into))[0] > 0 else -1)) for s, f in ((1, 1), (-1, -1), (1, -1), (-1, 1)))))
    n("12-06.6", 2, r"A train runs at $72\ \text{km h}^{-1}$ on level rails $1.5\ \text{m}$ apart. The vertical component of the earth's magnetic field is $4.0\times10^{-5}\ \text{T}$. What is the emf between the two ends of an axle that joins the rails?", r"\text{mV}",
      ["1.2", "4.3", "0.80", "12"], r"The speed is $72\ \text{km h}^{-1}=20\ \text{m s}^{-1}$. The axle cuts the vertical field: $\varepsilon=Blv=4.0\times10^{-5}\times1.5\times20=1.2\times10^{-3}\ \text{V}=1.2\ \text{mV}$. The horizontal component gives no emf along the axle, because the axle and the velocity are both horizontal.",
      diff(lambda t: 4e-5 * 1.5 * 72000 / 3600 * t, 1) * 1e3)
    q("12-06.7", 2, r"A very small loop of radius $r$ is at the centre of a large loop of radius $R$, in the same plane ($r\ll R$). What is the mutual inductance of the two loops?",
      [r"$\dfrac{\mu_0\pi r^2}{2R}$", r"$\dfrac{\mu_0\pi R^2}{2r}$", r"$\dfrac{\mu_0r^2}{2R}$", r"$\dfrac{\mu_0\pi r^2}R$"],
      r"Let the large loop carry a current $I$. The field at its centre is $\dfrac{\mu_0I}{2R}$, almost uniform over the small loop. The flux through the small loop is $\dfrac{\mu_0I}{2R}\pi r^2$, so $M=\dfrac{\mu_0\pi r^2}{2R}$. The result is the same if the small loop carries the current, but that way it is much harder to calculate.",
      num(integral(lambda t: 1 / (4 * pi * 2), 0, 2 * pi, 100) * pi * .01 ** 2, pi * .01 ** 2 / 4, pi * 4 / .02, .01 ** 2 / 4, pi * .01 ** 2 / 2))
    n("12-06.8", 2, r"The coil of an ac generator has 50 turns, each of area $0.04\ \text{m}^2$. It turns at $300$ revolutions per minute in a uniform field of $0.5\ \text{T}$ at right angles to its axis of rotation. What is the greatest emf?", r"\text{V}",
      [31, 5.0, 300, 1900], r"$\omega=2\pi\times\dfrac{300}{60}=10\pi\ \text{rad s}^{-1}$. $\varepsilon_0=NBA\omega=50\times0.5\times0.04\times10\pi\approx31\ \text{V}$. The speed of rotation must be changed to radians per second first.",
      max(abs(diff(lambda t: 50 * .5 * .04 * cos(2 * pi * 5 * t), i / 1000)) for i in range(200)), tol=.02)
    q("12-06.8", 1, "The coil of an ac generator turns in a uniform magnetic field. At the moment when the emf has its greatest size, how is the plane of the coil placed, and what is the magnetic flux through it?",
      ["The plane is parallel to the field, and the flux is zero", "The plane is perpendicular to the field, and the flux is greatest", "The plane is parallel to the field, and the flux is greatest", "The plane is perpendicular to the field, and the flux is zero"],
      r"The flux is $\Phi=BA\cos\omega t$ and the emf is $NBA\omega\sin\omega t$. The emf depends on how fast the flux is changing, not on how large it is. The flux changes fastest as it passes through zero, when the plane of the coil is parallel to the field.",
      only(*((max((k for k in range(91)), key=lambda k: sin(radians(k))) == angle) and (cos(radians(angle)) < .5) == zero for angle, zero in ((90, True), (0, False), (90, False), (0, True)))))
    peak = lambda w: (max(abs(diff(lambda t: cos(w * t), i / 500)) for i in range(4000)), w)
    q("12-06.8", 1, "The coil of an ac generator is turned 2 times as fast in the same magnetic field. What happens to the peak value and the frequency of the emf?",
      ["Both become 2 times as large", "The peak value becomes 2 times as large and the frequency stays the same", "The peak value stays the same and the frequency becomes 2 times as large", "The peak value becomes 4 times as large and the frequency 2 times as large"],
      r"$\varepsilon=NBA\omega\sin\omega t$. The angular speed $\omega$ appears twice: it sets the frequency, and it also multiplies the peak value $NBA\omega$, because the flux changes faster. Both double.",
      only(*(isclose(peak(4)[0] / peak(2)[0], a, rel_tol=1e-3) and peak(4)[1] / peak(2)[1] == b_ for a, b_ in ((2, 2), (2, 1), (1, 2), (4, 2)))))


def alternating_current(q, n):
    n("12-07.2", 1, r"The voltage across a $110\ \Omega$ resistor is $v=311\sin(314t)$, in volts. What average power does the resistor use?", r"\text{W}",
      [440, 880, 220, 0], r"The rms voltage is $\dfrac{311}{\sqrt2}=220\ \text{V}$. $P=\dfrac{V^2}R=\dfrac{220^2}{110}=440\ \text{W}$. The average voltage over a cycle is zero, but the power $\dfrac{v^2}R$ is never negative. With the peak voltage in the formula the result would be twice as large.",
      integral(lambda t: (311 * sin(t)) ** 2 / 110, 0, 2 * pi) / (2 * pi), tol=.01)
    n("12-07.2", 2, r"A resistor is connected to a sinusoidal ac supply of frequency $50\ \text{Hz}$. How long does the current take to rise from zero to its rms value?", r"\text{ms}",
      [2.5, 5.0, 3.5, 10], r"$i=i_m\sin\omega t$ and the rms value is $\dfrac{i_m}{\sqrt2}$. $\sin\omega t=\dfrac1{\sqrt2}$ at $\omega t=\dfrac\pi4$, which is one eighth of a period. The period is $20\ \text{ms}$, so the time is $2.5\ \text{ms}$.",
      1e3 * root(lambda t: sin(100 * pi * t) - sqrt(integral(lambda x: sin(x) ** 2, 0, 1 * pi) / pi), 0, .005))
    n("12-07.3", 1, r"In a phasor diagram, the phasor for an ac voltage has a length of $10\ \text{V}$ and turns anticlockwise. At a certain moment it makes $30^\circ$ with the horizontal axis. The voltage is represented by $v=v_m\sin\omega t$. What is the voltage at this moment?", r"\text{V}",
      ["5.0", "8.7", "7.1", "10"], r"The length of the phasor is the peak value, $10\ \text{V}$. The value at any moment is its projection on the vertical axis: $10\sin30^\circ=5.0\ \text{V}$. The angle with the horizontal is the phase $\omega t$.",
      hypot(10, 0) * cos(pi / 2 - pi / 6))
    n("12-07.3", 2, r"Two ac sources of the same frequency are connected in series. Each has a peak voltage of $5\ \text{V}$, and the phase difference between them is $120^\circ$. What is the peak value of the total voltage?", r"\text{V}",
      ["5.0", "10", "0", "8.7"], r"Add the phasors as vectors. Two vectors of length 5 at $120^\circ$ to each other have a resultant of length $\sqrt{25+25+2\times25\cos120^\circ}=5\ \text{V}$. The peak values can be added directly only when the phases are the same.",
      max(5 * sin(i / 1000) + 5 * sin(i / 1000 + 2 * pi / 3) for i in range(6300)))
    lead = lambda ph: max(range(360), key=lambda k: sin(radians(k + ph)))  # angle at which the peak comes
    q("12-07.3", 1, r"In a phasor diagram that turns anticlockwise, the current phasor is $90^\circ$ ahead of the voltage phasor. Which statement is correct?",
      ["The current reaches its peak a quarter of a cycle before the voltage", "The current reaches its peak a quarter of a cycle after the voltage", "The current and the voltage reach their peaks together, but the current has a larger peak", "The current is zero at all times"],
      r"The angle between the phasors is the phase difference. The phasor that is ahead reaches the vertical first, so its quantity peaks first. An angle of $90^\circ$ is one quarter of a turn, or a quarter of a cycle. The lengths of the phasors, not the angle, show the peak values.",
      only(lead(0) - lead(90) == 90, lead(0) - lead(90) == -90, lead(0) == lead(90), False))
    n("12-07.4", 1, r"An ideal inductor of $0.20\ \text{H}$ is connected to a $220\ \text{V}$ (rms), $50\ \text{Hz}$ supply. What is the rms current?", r"\text{A}",
      [3.5, 22, 1100, 5.0], r"$X_L=2\pi fL=2\pi\times50\times0.20=62.8\ \Omega$. $I=\dfrac V{X_L}=\dfrac{220}{62.8}=3.5\ \text{A}$. The factor $2\pi$ is needed: $\omega$ is in radians per second.",
      sqrt(integral(lambda t: (220 * sqrt(2) / .2 * (-cos(100 * pi * t)) / (100 * pi)) ** 2, 0, .02) / .02), tol=.01)
    n("12-07.4", 2, r"An ideal inductor of $0.10\ \text{H}$ is connected to an ac source, and the rms current is $2.0\ \text{A}$. What is the greatest energy stored in the inductor during a cycle?", r"\text{J}",
      ["0.40", "0.20", "0.10", "0"], r"The energy at any moment is $\dfrac12Li^2$. It is greatest when the current has its peak value, $\sqrt2\times2.0\ \text{A}$: $\dfrac12\times0.10\times8.0=0.40\ \text{J}$. This energy goes back to the source in the next quarter cycle, so the average power is zero.",
      integral(lambda i: .1 * i, 0, root(lambda im: sqrt(integral(lambda t: (im * sin(t)) ** 2, 0, pi, 200) / pi) - 2, 0, 10)))
    q("12-07.4", 1, r"An ideal inductor is connected to an ac source of voltage $v=v_m\sin\omega t$. What is the current at the moments when the voltage has its peak value?",
      ["Zero", r"$\dfrac{v_m}{\omega L}$", r"$\dfrac{v_m}{\sqrt2\,\omega L}$", "Half of its peak value"],
      r"In an inductor the current lags the voltage by a quarter of a cycle, so it is zero when the voltage is at its peak. This fits $v=L\dfrac{di}{dt}$: the voltage is largest when the current is changing fastest, and that is when it passes through zero.",
      num(-cos(pi / 2) if abs(cos(pi / 2)) > 1e-9 else 0, 0, 1, 1 / sqrt(2), 1 / 2))
    n("12-07.5", 1, r"A $50\ \mu\text{F}$ capacitor is connected to an ac source of rms voltage $100\ \text{V}$ and angular frequency $400\ \text{rad s}^{-1}$. What is the rms current?", r"\text{A}",
      ["2.0", "0.50", "13", "2.8"], r"$X_C=\dfrac1{\omega C}=\dfrac1{400\times50\times10^{-6}}=50\ \Omega$. $I=\dfrac{100}{50}=2.0\ \text{A}$. The value given is the angular frequency, so it must not be multiplied by $2\pi$ again.",
      max(diff(lambda t: 50e-6 * 100 * sin(400 * t), i / 100000) for i in range(2000)))
    bright = lambda R, X: (1 / hypot(R, X)) ** 2 * R
    q("12-07.5", 2, "A lamp and an air capacitor are connected in series to an ac supply. A dielectric slab is slowly pushed into the capacitor. What happens to the brightness of the lamp? What would the lamp do on a steady dc supply of the same voltage, long after switching on?",
      ["It gets brighter; on dc it would not glow", "It gets dimmer; on dc it would not glow", "It gets brighter; on dc it would glow steadily", "It does not change; on dc it would glow steadily"],
      r"The dielectric makes $C$ larger, so $X_C=\dfrac1{\omega C}$ gets smaller. The total opposition to the current falls and the lamp gets brighter. On dc, no current flows once the capacitor is charged, so the lamp stays dark.",
      only(bright(1, 2 / 3) > bright(1, 2) and exp(-100) < 1e-9, bright(1, 2 / 3) < bright(1, 2), exp(-100) > .5, bright(1, 2 / 3) == bright(1, 2)))
    n("12-07.7", 2, r"A coil draws $5\ \text{A}$ (rms) from a $100\ \text{V}$ (rms) ac supply and uses $400\ \text{W}$. What is its inductive reactance?", r"\Omega",
      [12, 20, 16, 4], r"The impedance is $Z=\dfrac{100}5=20\ \Omega$. Only the resistance uses power: $400=5^2R$ gives $R=16\ \Omega$. $X_L=\sqrt{20^2-16^2}=12\ \Omega$. The power factor is $\dfrac RZ=0.8$.",
      root(lambda x: 100 ** 2 * 16 / (16 ** 2 + x ** 2) - 400, 0, 100))
    n("12-07.7", 2, r"In an ac circuit $v=200\sin\omega t$ and $i=4\sin\left(\omega t+\dfrac\pi3\right)$, in volts and amperes. What is the average power used by the circuit?", r"\text{W}",
      [200, 400, 800, 346], r"The rms values are $\dfrac{200}{\sqrt2}$ and $\dfrac4{\sqrt2}$, and the phase difference is $60^\circ$. $P=VI\cos\phi=\dfrac{200\times4}2\times\dfrac12=200\ \text{W}$. The sign of the phase difference does not matter.",
      integral(lambda t: 200 * sin(t) * 4 * sin(t + pi / 3), 0, 2 * pi) / (2 * pi))
    n("12-07.8", 2, r"An ideal transformer has its primary connected to a $1100\ \text{V}$ ac supply. Its secondary gives $220\ \text{V}$ to a $22\ \Omega$ resistor. What is the current in the primary?", r"\text{A}",
      [2, 10, 50, 0.4], r"The secondary current is $\dfrac{220}{22}=10\ \text{A}$, so the output power is $2200\ \text{W}$. An ideal transformer takes in the same power: $I_p=\dfrac{2200}{1100}=2\ \text{A}$. The voltage is stepped down 5 times, so the current is stepped up 5 times.",
      10 * root(lambda r: r * 1100 - 220, 0, 5))
    q("12-07.8", 1, "Why is the iron core of a transformer made of thin insulated sheets and not of one solid block?",
      ["To reduce the heating caused by eddy currents in the core", "To reduce the resistance of the windings", "To make the core easier to magnetise permanently", "To let the transformer work with steady direct current"],
      "The changing flux induces currents inside the iron itself, and these heat it. Thin sheets with insulation between them break up the paths of these eddy currents, so less energy is lost.",
      "NCERT 12-07.8: in the iron core and causes heating. The effect is reduced by using a laminated core")


def electromagnetic_waves(q, n):
    q("12-08.2", 2, r"A capacitor is being charged, and at a certain moment the current in its connecting wires is $2\ \text{A}$. What are the conduction current $i_c$ and the displacement current $i_d$ in the space between the plates at this moment?",
      [r"$i_c=0$ and $i_d=2\ \text{A}$", r"$i_c=2\ \text{A}$ and $i_d=0$", r"$i_c=1\ \text{A}$ and $i_d=1\ \text{A}$", r"$i_c=0$ and $i_d=0$"],
      r"No charge crosses the gap, so $i_c=0$. The charge on the plates grows at $2\ \text{C s}^{-1}$, so the electric flux grows and $\epsilon_0\dfrac{d\Phi_E}{dt}=\dfrac{dQ}{dt}=2\ \text{A}$. In the wires it is the other way round. The total current is the same everywhere in the circuit.",
      "NCERT 12-08.2: no conduction current, i.e., ic = 0, and there is only displacement")
    n("12-08.2", 3, r"A capacitor with circular plates of radius $10\ \text{cm}$ is being charged by a current of $2\ \text{A}$. The electric field between the plates is uniform. What is the magnetic field between the plates at a distance of $5\ \text{cm}$ from the axis? (Take $\mu_0=4\pi\times10^{-7}\ \text{T m A}^{-1}$.)", r"\text{T}",
      [r"2.0\times10^{-6}", r"8.0\times10^{-6}", r"4.0\times10^{-6}", "0"], r"The displacement current through the whole gap is $2\ \text{A}$. A circle of radius $5\ \text{cm}$ holds one quarter of the plate area, so $0.5\ \text{A}$ passes through it. $B=\dfrac{\mu_0\times0.5}{2\pi\times0.05}=2.0\times10^{-6}\ \text{T}$.",
      MU0 * integral(lambda r: 2 / (pi * .01) * 2 * pi * r, 0, .05) / (2 * pi * .05))
    lam = {"gamma": 1e-12, "uv": 2e-7, "ir": 1e-5, "micro": 1e-2}
    rising = lambda *names: [lam[x] for x in names] == sorted(lam[x] for x in names)
    q("12-08.4", 1, "Which list gives electromagnetic waves in order of increasing wavelength?",
      ["Gamma rays, ultraviolet, infrared, microwaves", "Microwaves, infrared, ultraviolet, gamma rays", "Gamma rays, infrared, ultraviolet, microwaves", "Ultraviolet, gamma rays, microwaves, infrared"],
      "In order of increasing wavelength the spectrum is gamma rays, X-rays, ultraviolet, visible light, infrared, microwaves, radio waves. In vacuum all of them have the same speed, so the frequency falls along this list.",
      only(rising("gamma", "uv", "ir", "micro"), rising("micro", "ir", "uv", "gamma"), rising("gamma", "ir", "uv", "micro"), rising("uv", "gamma", "micro", "ir")))
    q("12-08.4", 1, "A person sits in bright sunlight behind a closed window of ordinary glass. The person feels warm but does not get a sun tan. Why?",
      ["Ordinary glass absorbs ultraviolet rays, which cause tanning", "Ordinary glass absorbs all visible light", "Ordinary glass turns infrared rays into ultraviolet rays", "Ultraviolet rays are absorbed only by the ozone layer, so none reach the ground"],
      "Tanning is caused by ultraviolet rays, which make the skin produce more melanin. Ordinary glass absorbs these rays but lets visible light through, so the person sees the light and is warmed by it but is not tanned.",
      "NCERT 12-08.4: absorbed by ordinary glass. Hence, one cannot get tanned or sunburn through glass windows")


def ray_optics(q, n):
    image = lambda f, u: 1 / (1 / f - 1 / u)  # mirror formula, with signs
    n("12-09.2", 2, r"A concave mirror has a focal length of $15\ \text{cm}$. How far from the mirror must an object be placed to give an upright image 3 times its size?", r"\text{cm}",
      [10, 20, 30, 5], r"An upright image in a concave mirror is virtual, with $m=-\dfrac vu=+3$, so $v=-3u$. $\dfrac1v+\dfrac1u=\dfrac1f$ becomes $\dfrac2{3u}=-\dfrac1{15}$, so $u=-10\ \text{cm}$. At $20\ \text{cm}$ the image is also 3 times as large, but there it is real and inverted.",
      root(lambda d: -image(-15, -d) / -d - 3, 1, 14))
    v_ = image(20, -20)
    q("12-09.2", 1, r"An object is $20\ \text{cm}$ in front of a convex mirror of focal length $20\ \text{cm}$. What is its image like?",
      [r"Virtual, $10\ \text{cm}$ behind the mirror and half the size of the object", r"Virtual, $20\ \text{cm}$ behind the mirror and the same size as the object", r"Real, $10\ \text{cm}$ in front of the mirror and half the size of the object", "There is no image, because the object is at the focus"],
      r"For a convex mirror $f=+20\ \text{cm}$, and $u=-20\ \text{cm}$. $\dfrac1v=\dfrac1{20}+\dfrac1{20}$ gives $v=+10\ \text{cm}$, behind the mirror. $m=-\dfrac vu=+\dfrac12$: upright and half the size. The focus of a convex mirror is behind it, so an object in front can never be at the focus.",
      only(*(isclose(v_, v) and isclose(-v_ / -20, m) for v, m in ((10, .5), (20, 1), (-10, .5), (float("inf"), 1)))))
    n("12-09.3", 2, r"A layer of oil $7\ \text{cm}$ deep, of refractive index $1.4$, floats on water $12\ \text{cm}$ deep, of refractive index $\dfrac43$. A coin lies at the bottom. At what depth below the oil surface does the coin seem to be when seen from straight above?", r"\text{cm}",
      [14, 19, 5, 13.9], r"Each layer seems shallower by the factor $n$. The apparent depth is $\dfrac7{1.4}+\dfrac{12}{4/3}=5+9=14\ \text{cm}$. The coin seems to be raised by $5\ \text{cm}$.",
      (lambda s: (7 * tan(asin_(s / 1.4)) + 12 * tan(asin_(s / (4 / 3)))) / tan(asin_(s)))(1e-4))
    q("12-09.3", 2, r"A ray of light in air falls on a glass surface. The reflected ray and the refracted ray are at right angles to each other. The refractive index of the glass is $\sqrt3$. What is the angle of incidence?",
      [r"$60^\circ$", r"$30^\circ$", r"$45^\circ$", r"$35^\circ$"],
      r"The angle of reflection is $i$, and the angles on the glass side add up to a straight line: $i+90^\circ+r=180^\circ$, so $r=90^\circ-i$. Snell's law gives $\sin i=\sqrt3\cos i$, so $\tan i=\sqrt3$ and $i=60^\circ$.",
      num(degrees(root(lambda i: i + asin_(sin(i) / sqrt(3)) - pi / 2, 0, pi / 2)), 60, 30, 45, 35))
    n("12-09.4", 1, r"Light travels at $1.5\times10^8\ \text{m s}^{-1}$ in a certain transparent solid. What is the critical angle for light going from this solid into air? (Take $c=3\times10^8\ \text{m s}^{-1}$.)", r"{}^\circ",
      [30, 60, 45, 42], r"The refractive index is $n=\dfrac{3\times10^8}{1.5\times10^8}=2$. $\sin C=\dfrac1n=\dfrac12$, so $C=30^\circ$. Rays that meet the surface at more than $30^\circ$ to the normal are totally reflected.",
      degrees(root(lambda c: 2 * sin(c) - 1, 0, pi / 2)))
    n("12-09.5", 2, r"Two thin lenses, of power $+5\ \text{D}$ and $-3\ \text{D}$, are placed in contact. An object is $1\ \text{m}$ in front of the pair. How far behind the pair is the image?", r"\text{cm}",
      [100, 50, 33, 25], r"The powers add: $P=+5-3=+2\ \text{D}$, so $f=0.5\ \text{m}$. $\dfrac1v=\dfrac1f+\dfrac1u=2-1=1\ \text{m}^{-1}$, so $v=1\ \text{m}=100\ \text{cm}$. The object is at $2f$, so the image is at $2f$ on the other side.",
      100 / ((1 / -1 + 5) - 3))
    q("12-09.6", 1, r"The refracting angle of a prism is $60^\circ$. The smallest deviation of a ray of light that passes through it in air is $30^\circ$. What is the refractive index of the prism?",
      [r"$\sqrt2$", r"$1.5$", r"$\sqrt3$", r"$\dfrac{\sqrt3}2$"],
      r"$n=\dfrac{\sin\frac{A+D_m}2}{\sin\frac A2}=\dfrac{\sin45^\circ}{\sin30^\circ}=\sqrt2$. At minimum deviation the ray passes through the prism symmetrically, with $r=30^\circ$ at each face.",
      num(root(lambda m: min(i + asin_(min(1, m * sin(pi / 3 - asin_(sin(i) / m)))) for i in [radians(35 + k / 20) for k in range(400)]) - pi / 2, 1.2, 1.6), sqrt(2), 1.5, sqrt(3), sqrt(3) / 2, tol=1e-3))
    n("12-09.6", 1, r"A thin prism has a refracting angle of $5^\circ$ and is made of glass of refractive index $1.6$. By what angle does it turn a ray that passes through it nearly at right angles to its faces?", r"{}^\circ",
      [3, 8, 5, 3.1], r"For a thin prism $D=(n-1)A=0.6\times5^\circ=3^\circ$. The deviation hardly depends on the angle of incidence as long as this is small.",
      degrees((lambda i, A: i + asin_(1.6 * sin(A - asin_(sin(i) / 1.6))) - A)(radians(4), radians(5))), tol=.01)
    n("12-09.7", 2, r"A compound microscope has an objective of focal length $1.0\ \text{cm}$, an eyepiece of focal length $2.5\ \text{cm}$ and a tube length of $16\ \text{cm}$. The final image is at infinity. What is its approximate magnifying power? (Take the near point as $25\ \text{cm}$.)", "",
      [160, 26, 40, 400], r"The objective magnifies about $\dfrac L{f_o}=\dfrac{16}{1.0}=16$ times. The eyepiece, used as a simple magnifier with the image at infinity, gives $\dfrac D{f_e}=\dfrac{25}{2.5}=10$. The two are multiplied: $160$.",
      ((1 + 16) / (1 * (1 + 16) / 16)) * (1 / 2.5) / (1 / 25))
    n("12-09.7", 1, r"A convex lens of focal length $5\ \text{cm}$ is held close to the eye and used as a magnifying glass. The image is formed at the near point, $25\ \text{cm}$ from the eye. What is the magnification?", "",
      [6, 5, 4, 7], r"With the image at the near point $m=1+\dfrac Df=1+\dfrac{25}5=6$. If the image is at infinity, which is more restful for the eye, $m=\dfrac Df=5$.",
      25 / root(lambda d: 1 / (1 / 5 - 1 / d) + 25, 1, 4.99))


def asin_(x):
    return atan2(x, sqrt(max(0, 1 - x * x)))


def wave_optics(q, n):
    q("12-10.2", 1, "Light from a very distant star reaches the earth. What is the shape of the part of the wavefront that enters a telescope, and why?",
      ["Practically plane, because it is a tiny part of a very large sphere", "Spherical with a small radius, because the star is a point source", "Cylindrical, because the tube of the telescope is a cylinder", "Practically plane, because a star gives out light in one direction only"],
      "A point source sends out spherical wavefronts. After a very long distance the radius of the sphere is so large that a small part of it is as good as flat. This is why starlight can be treated as a parallel beam.",
      "NCERT 12-10.2: a small portion of the sphere can be considered as a plane")
    n("12-10.2", 2, r"A point source of light is inside a large block of glass of refractive index $1.5$. At one moment a certain wavefront is a sphere of radius $2.0\ \text{m}$. What is the radius of this wavefront $10\ \text{ns}$ later, by Huygens' construction? (Take $c=3\times10^8\ \text{m s}^{-1}$.)", r"\text{m}",
      ["4.0", "5.0", "6.5", "2.0"], r"In Huygens' construction each point of the wavefront sends out wavelets of radius $vt$. Here $v=\dfrac{3\times10^8}{1.5}=2\times10^8\ \text{m s}^{-1}$, so $vt=2.0\ \text{m}$. The common tangent to all the wavelets is a sphere of radius $2.0+2.0=4.0\ \text{m}$.",
      max(hypot(2 * cos(a) + 2 * cos(b_), 2 * sin(a) + 2 * sin(b_)) for a in (0, .5, 1) for b_ in [k * .5 for k in range(-12, 13)]))
    q("12-10.2", 1, r"Circular ripples of wavelength $4\ \text{cm}$ spread out from a point on a pond. P and Q are at opposite ends of a diameter of one ripple, $18\ \text{cm}$ apart. What is the phase difference between the oscillations of the water at P and at Q?",
      ["Zero", r"$9\pi$", r"$\dfrac\pi2$", r"$\dfrac{3\pi}2$"],
      r"P and Q are both $9\ \text{cm}$ from the source, so the wave takes the same time to reach them. They are on the same wavefront, and all points of a wavefront oscillate in phase. The distance between P and Q does not matter, because the wave does not travel from one to the other.",
      num(2 * pi / 4 * (hypot(9, 0) - hypot(-9, 0)), 0, 9 * pi, pi / 2, 3 * pi / 2))
    q("12-10.3", 2, "A convex lens brings a parallel beam to a focus F. Compare a ray through the middle of the lens with a ray near its edge. Which statement about the time from the same incident plane wavefront to F is correct?",
      ["Both rays take the same time", "The middle ray takes less time, because its path is shorter", "The middle ray takes more time, because it goes through more glass", "The edge ray takes less time, because it goes through less glass"],
      "The middle ray has the shorter path but goes through more glass, where light is slower. The edge ray has a longer path, mostly in air. The two effects cancel exactly. This is why all parts of the wavefront arrive at F in phase.",
      "NCERT 12-10.3: is the same as for rays travelling near the edge of the lens")
    q("12-10.3", 1, r"Light of wavelength $600\ \text{nm}$ in air enters glass of refractive index $1.5$. What are its frequency and wavelength in the glass? (Take $c=3\times10^8\ \text{m s}^{-1}$.)",
      [r"$5\times10^{14}\ \text{Hz}$ and $400\ \text{nm}$", r"$5\times10^{14}\ \text{Hz}$ and $900\ \text{nm}$", r"$7.5\times10^{14}\ \text{Hz}$ and $400\ \text{nm}$", r"$3.3\times10^{14}\ \text{Hz}$ and $600\ \text{nm}$"],
      r"The number of crests arriving at the surface each second equals the number leaving it, so the frequency does not change: $\dfrac{3\times10^8}{600\times10^{-9}}=5\times10^{14}\ \text{Hz}$. The speed falls to $\dfrac c{1.5}$, so the wavelength falls to $\dfrac{600}{1.5}=400\ \text{nm}$.",
      only(*(isclose(f, 3e8 / 6e-7) and isclose(f * l, 2e8, rel_tol=.01) for f, l in ((5e14, 4e-7), (5e14, 9e-7), (7.5e14, 4e-7), (3.3e14, 6e-7)))))
    wave_sum = lambda phases: abs(sum(complex(cos(p), sin(p)) for p in phases)) ** 2
    q("12-10.4", 2, r"Four equal light waves, each of intensity $I_0$, reach a point. In case 1 the four sources are coherent and all the waves arrive in phase. In case 2 the sources are independent lamps. What are the intensities in the two cases?",
      [r"$16I_0$ and $4I_0$", r"$4I_0$ and $4I_0$", r"$16I_0$ and $0$", r"$8I_0$ and $4I_0$"],
      r"In phase, the amplitudes add: the amplitude is 4 times as large and the intensity $4^2=16$ times $I_0$. For independent sources the phase differences change rapidly and at random, so on average the intensities simply add up: $4I_0$.",
      only(*(isclose(wave_sum([0] * 4), a) and isclose(sum(wave_sum(ph) for ph in product([k * pi / 2 for k in range(4)], repeat=4)) / 256, b_, abs_tol=1e-9) for a, b_ in ((16, 4), (4, 4), (16, 0), (8, 4)))))
    q("12-10.4", 1, r"Two needles $S_1$ and $S_2$ move up and down in phase in a water tank and make waves of wavelength $2\ \text{cm}$. At which of these points is there constructive interference?",
      [r"$S_1P=16\ \text{cm}$, $S_2P=10\ \text{cm}$", r"$S_1P=16\ \text{cm}$, $S_2P=11\ \text{cm}$", r"$S_1P=13\ \text{cm}$, $S_2P=10\ \text{cm}$", r"$S_1P=11\ \text{cm}$, $S_2P=10\ \text{cm}$"],
      r"The path difference must be a whole number of wavelengths. $16-10=6\ \text{cm}=3\lambda$ is constructive. The others are $5\ \text{cm}=2.5\lambda$, $3\ \text{cm}=1.5\lambda$ and $1\ \text{cm}=0.5\lambda$, which are all destructive.",
      only(*(wave_sum((pi * a, pi * b_)) > 3.99 for a, b_ in ((16, 10), (16, 11), (13, 10), (11, 10)))))
    slit = lambda s, a=1: abs(sum(complex(cos(2 * pi * a * s * (k + .5) / 500), sin(2 * pi * a * s * (k + .5) / 500)) for k in range(500)) / 500)
    q("12-10.6", 2, "In the diffraction pattern of a single narrow slit on a distant screen, how does the central bright band compare with the other bright bands?",
      ["It is twice as wide as the others and much brighter", "It has the same width and brightness as the others", "It is half as wide as the others and much brighter", "It has the same width as the others and is much brighter"],
      r"The dark lines are at $\sin\theta=\pm\dfrac\lambda a,\pm\dfrac{2\lambda}a,\dots$ with none at the centre. So the central band stretches from $-\dfrac\lambda a$ to $+\dfrac\lambda a$, twice the width of the others. The brightness falls quickly on both sides. In double slit interference the fringes have equal widths.",
      only(*((max(abs(slit(1)), abs(slit(-1)), slit(2)) < 1e-9 and w == (1 - -1) / (2 - 1)) and (slit(0) > 3 * slit(1.5)) == br for w, br in ((2, True), (1, False), (.5, True), (1, True)))))
    n("12-10.6", 1, r"Light of wavelength $650\ \text{nm}$ falls normally on a single slit. The first dark line of the diffraction pattern is at an angle of $30^\circ$ to the straight-on direction. What is the width of the slit?", r"\mu\text{m}",
      [1.3, 0.33, 0.65, 2.6], r"The first dark line is at $a\sin\theta=\lambda$. $a=\dfrac{650\ \text{nm}}{\sin30^\circ}=1300\ \text{nm}=1.3\ \mu\text{m}$. In a single slit $a\sin\theta=\lambda$ gives darkness, not brightness: the light from the two halves of the slit cancels in pairs.",
      root(lambda a: a * sin(pi / 6) / .65 - 1, .1, 10))
    q("12-10.7", 2, r"Unpolarised light of intensity $I_0$ passes through two polaroids one after the other. The light that comes out has intensity $\dfrac{3I_0}8$. What is the angle between the pass-axes of the two polaroids?",
      [r"$30^\circ$", r"$60^\circ$", r"$45^\circ$", r"$52^\circ$"],
      r"The first polaroid passes $\dfrac{I_0}2$, whatever way it is turned. The second passes $\dfrac{I_0}2\cos^2\theta=\dfrac{3I_0}8$, so $\cos^2\theta=\dfrac34$ and $\theta=30^\circ$. Forgetting the first factor of $\dfrac12$ would give $52^\circ$.",
      num(degrees(root(lambda t: integral(lambda p: cos(p) ** 2, 0, 2 * pi, 200) / (2 * pi) * cos(t) ** 2 - 3 / 8, 0, pi / 2)), 30, 60, 45, 52))
    turns = [round(cos(radians(k)) ** 2, 12) for k in range(360)]
    q("12-10.7", 2, "Light from a source is viewed through one polaroid. As the polaroid is turned through one full turn about the direction of the light, the brightness falls to zero twice and is greatest twice. What can be said about the light from the source?",
      ["It is linearly polarised", "It is unpolarised", "It is a mixture of unpolarised and polarised light", "It is made of two different colours"],
      r"For linearly polarised light the intensity passed is $I_0\cos^2\theta$, which is zero at two positions in a full turn. Unpolarised light would keep the same brightness, $\dfrac{I_0}2$, at all positions. A mixture would vary in brightness but never fall to zero.",
      only(turns.count(0) == 2 and turns.count(1) == 2, len(set([.5] * 360)) > 1, min(.5 + t for t in turns) == 0, False))


def dual_nature(q, n):
    q("12-11.2", 1, "A very strong electric field pulls electrons out of a cold metal, as happens in a spark plug. What is this kind of electron emission called?",
      ["Field emission", "Thermionic emission", "Photoelectric emission", "Beta emission"],
      r"Electrons need energy to leave a metal. A field of about $10^8\ \text{V m}^{-1}$ at the surface can pull them out: this is field emission. In thermionic emission the energy comes from heat, and in photoelectric emission it comes from light. Beta emission comes from the nucleus.",
      "NCERT 12-11.2: By applying a very strong electric field")
    q("12-11.2", 1, "Free electrons move about easily inside a metal. Why do they not leave its surface at room temperature?",
      ["An electron that starts to leave is pulled back by the metal, which is left with a positive charge", "The electrons are at rest at room temperature", "The air pressure pushes the electrons back into the metal", "Each free electron is bound to one particular ion"],
      "If an electron starts to come out, the metal is left with a positive charge and attracts it back. To escape, the electron needs at least a certain extra energy, the work function. At room temperature almost no electrons have this much. The explanation holds in a vacuum too, so air pressure is not the reason.",
      "NCERT 12-11.2: metal, the metal surface acquires a positive charge and pulls the electron back to the metal")
    work = {"Cs": 2.14, "Na": 2.75, "Al": 4.28, "Pt": 5.65}
    out = {m for m, w in work.items() if 4.8e-19 / QE >= w}
    q("12-11.2", 2, r"The work functions of caesium, sodium, aluminium and platinum are $2.14$, $2.75$, $4.28$ and $5.65\ \text{eV}$. An electron at the surface of each metal is given an energy of $4.8\times10^{-19}\ \text{J}$. From which metals can it escape? (Take $1\ \text{eV}=1.6\times10^{-19}\ \text{J}$.)",
      ["Caesium and sodium only", "Caesium only", "Caesium, sodium and aluminium only", "Platinum only"],
      r"The energy is $\dfrac{4.8\times10^{-19}}{1.6\times10^{-19}}=3.0\ \text{eV}$. The electron can escape if this is at least equal to the work function. That is so for caesium and sodium, but not for aluminium and platinum.",
      only(*(out == s for s in ({"Cs", "Na"}, {"Cs"}, {"Cs", "Na", "Al"}, {"Pt"}))))
    q("12-11.3", 1, "An uncharged zinc plate stands on an insulating support in a vacuum. Ultraviolet light falls on it. What happens to its charge?",
      ["It becomes positive, because the plate loses electrons", "It becomes negative, because light carries negative charge to the plate", "It stays zero, because light has no charge", "It becomes positive, because the plate gains protons"],
      "The ultraviolet light frees electrons from the zinc. They carry negative charge away, so the plate is left positive. As it becomes more positive it holds its electrons more strongly, and in the end the emission stops.",
      "NCERT 12-11.3: the uncharged zinc plate became positively charged when it was")
    q("12-11.3", 2, "Visible light can free electrons from sodium and potassium, but for zinc and cadmium ultraviolet light is needed. What does this show?",
      ["Zinc and cadmium have higher threshold frequencies than sodium and potassium", "Zinc and cadmium have longer threshold wavelengths than sodium and potassium", "Zinc and cadmium have no free electrons", "Visible light has a higher frequency than ultraviolet light"],
      "Each metal has a lowest frequency, the threshold frequency, below which light frees no electrons. Ultraviolet light has a higher frequency than visible light. Zinc and cadmium need it, so their threshold frequencies are higher, and their threshold wavelengths are shorter.",
      "NCERT 12-11.3: responded only to ultraviolet light, having short wavelength, to cause")
    q("12-11.3", 1, "Light with a frequency below the threshold frequency falls on a metal plate, and no electrons come out. The light is now made 100 times as intense, with the same frequency. What happens?",
      ["Still no electrons come out", "A few electrons come out, with very little energy", "100 times as many electrons come out", "Electrons come out, but only after a long delay"],
      "Below the threshold frequency no single photon has enough energy to free an electron. A more intense beam has more photons, but each still has too little energy. So no electrons come out, however strong the light is or however long it shines.",
      "NCERT 12-11.3: when the frequency of the incident light was smaller than a certain minimum value, called the threshold frequency")
    share = lambda d, r=.01: (1 - d / hypot(d, r)) / 2  # part of the lamp's light that falls on the plate
    stop = lambda d: H * 1e15 / QE - 2  # one photon frees one electron, wherever the lamp is
    q("12-11.4", 2, "A small lamp shines on the emitter plate of a photocell from a distance of 1 m. It is moved back to 2 m from the plate. What happens to the stopping potential and to the saturation current?",
      ["The stopping potential stays the same and the saturation current falls to one quarter", "Both fall to one quarter", "The stopping potential falls to one half and the saturation current stays the same", "The stopping potential stays the same and the saturation current falls to one half"],
      r"The intensity of light from a small lamp falls as $\dfrac1{r^2}$, so it becomes one quarter. The number of electrons freed each second, and so the saturation current, is proportional to the intensity. The stopping potential depends only on the frequency and on the metal.",
      only(*(stop(2) / stop(1) == a and isclose(share(2) / share(1), b_, rel_tol=1e-3) for a, b_ in ((1, .25), (.25, .25), (.5, 1), (1, .5)))))
    n("12-11.4", 2, r"In a photoelectric experiment the current just becomes zero when the collector is at $-1.5\ \text{V}$ with respect to the emitter. What is the speed of the fastest photoelectrons? (Take $e=1.6\times10^{-19}\ \text{C}$ and electron mass $9.1\times10^{-31}\ \text{kg}$.)", r"\text{m s}^{-1}",
      [r"7.3\times10^{5}", r"5.1\times10^{5}", r"5.3\times10^{11}", r"1.8\times10^{15}"], r"The retarding voltage just stops the fastest electrons: $\dfrac12mv^2=eV_0=2.4\times10^{-19}\ \text{J}$. $v=\sqrt{\dfrac{2\times2.4\times10^{-19}}{9.1\times10^{-31}}}=7.3\times10^5\ \text{m s}^{-1}$.",
      root(lambda v: .5 * 9.1e-31 * v * v / QE - 1.5, 0, 1e8), tol=.01)
    q("12-11.5", 1, "According to the wave picture of light, what should happen to the greatest kinetic energy of photoelectrons when light of the same frequency is made more intense? What is actually observed?",
      ["It should increase, but it is observed to stay the same", "It should stay the same, but it is observed to increase", "It should increase, and this is what is observed", "It should decrease, but it is observed to stay the same"],
      "In the wave picture a more intense wave has larger fields and gives more energy to each electron. Experiments show that more electrons come out, but their greatest kinetic energy does not change. This is one of the facts that the wave picture cannot explain.",
      "NCERT 12-11.5: is then expected to increase with increase in intensity")
    n("12-11.5", 2, r"Suppose that light behaves as a continuous wave. Light of intensity $0.010\ \text{W m}^{-2}$ falls on a metal, and one electron collects all the energy that falls on an area of $1.0\times10^{-20}\ \text{m}^2$. How long would the electron need to collect $2.0\ \text{eV}$? (Take $1\ \text{eV}=1.6\times10^{-19}\ \text{J}$.)", r"\text{s}",
      [r"3.2\times10^{3}", r"3.2\times10^{-3}", r"1.0\times10^{-9}", r"2.0\times10^{22}"], r"The energy arrives at $0.010\times1.0\times10^{-20}=1.0\times10^{-22}\ \text{W}$. The time is $\dfrac{3.2\times10^{-19}}{1.0\times10^{-22}}=3200\ \text{s}$, almost an hour. In fact electrons appear within about $10^{-9}\ \text{s}$, so the wave picture fails here.",
      root(lambda t: .01 * t * 1e-20 / QE - 2, 0, 1e5))
    q("12-11.5", 2, "A weak beam of violet light frees electrons from a metal, but a very strong beam of red light does not. Why does this contradict the wave picture of light?",
      ["In the wave picture, any light should free electrons if it is strong enough and shines long enough", "In the wave picture, light can never free electrons from a metal", "In the wave picture, red light carries no energy", "In the wave picture, only the frequency of the light decides the energy given to an electron"],
      "In the wave picture electrons absorb energy continuously, and the rate depends on the intensity. Strong red light should succeed sooner or later, so there should be no threshold frequency. The fact that there is one shows that energy arrives in packets whose size depends on the frequency.",
      "NCERT 12-11.5: radiation (over sufficient time) should be able to impart enough energy")
    n("12-11.6", 2, r"For a certain metal the stopping potential is $0.50\ \text{V}$ for light of frequency $7.0\times10^{14}\ \text{Hz}$ and $2.15\ \text{V}$ for $1.1\times10^{15}\ \text{Hz}$. What value of Planck's constant do these results give? (Take $e=1.6\times10^{-19}\ \text{C}$.)", r"\text{J s}",
      [r"6.6\times10^{-34}", r"4.1\times10^{-15}", r"3.1\times10^{-34}", r"1.1\times10^{-34}"], r"$eV_0=h\nu-\phi_0$, so the graph of $V_0$ against $\nu$ has slope $\dfrac he$. $h=e\,\dfrac{2.15-0.50}{(11-7)\times10^{14}}=1.6\times10^{-19}\times4.125\times10^{-15}=6.6\times10^{-34}\ \text{J s}$. One reading alone is not enough, because $\phi_0$ is not known.",
      root(lambda h: (h * 7e14 - QE * .5) - (h * 1.1e15 - QE * 2.15), 0, 1e-32), tol=.01)
    n("12-11.7", 1, r"A laser gives out light of wavelength $660\ \text{nm}$ with a power of $6.0\ \text{mW}$. How many photons does it give out each second? (Take $h=6.6\times10^{-34}\ \text{J s}$ and $c=3\times10^8\ \text{m s}^{-1}$.)", "",
      [r"2.0\times10^{16}", r"2.0\times10^{19}", r"1.8\times10^{-21}", r"6.0\times10^{16}"], r"One photon has energy $\dfrac{hc}\lambda=\dfrac{6.6\times10^{-34}\times3\times10^8}{660\times10^{-9}}=3.0\times10^{-19}\ \text{J}$. The number per second is $\dfrac{6.0\times10^{-3}}{3.0\times10^{-19}}=2.0\times10^{16}$.",
      (6e-3 / C) / (H / 660e-9))


def atoms(q, n):
    q("12-12.2", 1, "Alpha particles with the same energy move towards a gold nucleus. How does the scattering angle depend on the impact parameter?",
      [r"It is close to $180^\circ$ for a very small impact parameter and gets smaller as the impact parameter grows", r"It is close to $0^\circ$ for a very small impact parameter and gets larger as the impact parameter grows", "It is the same for all impact parameters", r"It is $90^\circ$ for a very small impact parameter and gets larger as the impact parameter grows"],
      "The impact parameter is the distance by which the particle would miss the centre of the nucleus if it went straight on. A particle aimed almost at the centre comes very close, feels a huge repulsion and bounces back. One that would pass far away is hardly turned.",
      "NCERT 12-12.2: parameter) suffers large scattering")
    n("12-12.2", 2, r"In the nuclear model of the hydrogen atom, an electron moves round the proton in a circle with kinetic energy $3.4\ \text{eV}$. What is the electrostatic potential energy of the atom? (Take it as zero when the two are far apart.)", r"\text{eV}",
      ["-6.8", "-3.4", "6.8", "-1.7"], r"The attraction provides the centripetal force: $\dfrac{ke^2}{r^2}=\dfrac{mv^2}r$, so $mv^2=\dfrac{ke^2}r$. The potential energy is $-\dfrac{ke^2}r=-mv^2=-2K=-6.8\ \text{eV}$. The total energy is $3.4-6.8=-3.4\ \text{eV}$. It is negative because the electron is bound.",
      -1.44 / root(lambda r: 1.44 / r ** 2 - 2 * 3.4 / r, .01, 10))
    q("12-12.3", 1, "White light passes through a cool gas and is then studied with a spectrometer. The spectrum has dark lines on a bright background. How are these dark lines related to the light that the same gas gives out when it glows in a discharge tube?",
      ["They are at the same wavelengths as bright lines of the glowing gas", "They are at all wavelengths that are missing from the light of the glowing gas", "They are at half the wavelengths of the bright lines of the glowing gas", "They have no relation to the light of the glowing gas"],
      "An atom absorbs only photons whose energy fits a jump between two of its energy levels. When it jumps back it gives out a photon of the same energy. So the gas takes out of white light wavelengths that it can also give out.",
      "NCERT 12-12.3: precisely to those wavelengths which were found in the emission line spectrum of the gas")
    lines = {"P": {420, 500, 610}, "Q": {450, 500, 680}, "R": {470, 560, 610}, "S": {420, 560, 680}}
    fits = [set(c) for k in range(1, 5) for c in [tuple(x for x, on in zip("PQRS", bits) if on) for bits in product((0, 1), repeat=4) if sum(bits) == k] if set().union(*(lines[x] for x in c)) == {420, 450, 500, 610, 680}]
    q("12-12.3", 2, "The emission spectra of four gases have lines at these wavelengths, in nm. P: 420, 500, 610. Q: 450, 500, 680. R: 470, 560, 610. S: 420, 560, 680. A glowing mixture shows lines at 420, 450, 500, 610 and 680 nm only. Which gases are in the mixture?",
      ["P and Q", "P and S", "Q and R", "P, Q and S"],
      "Every line of a gas that is present must appear. R would give 470 nm and 560 nm, and S would give 560 nm. These lines are missing, so R and S are absent. The lines of P and Q together are exactly the five observed. Line spectra act like fingerprints of the elements.",
      only(*(fits == [s] for s in ({"P", "Q"}, {"P", "S"}, {"Q", "R"}, {"P", "Q", "S"}))))
    q("12-12.3", 2, "The light of a hot lamp filament contains all visible wavelengths, but a glowing gas at low pressure gives only certain wavelengths. What is the reason for this difference?",
      ["In the gas the atoms are far apart, so the light comes from single atoms with their own energy levels", "The gas is always colder than the filament", "The filament contains atoms of every element", "The gas absorbs most of the wavelengths that it gives out"],
      "In a solid the atoms are packed closely and affect one another strongly, so light of all wavelengths can be given out. In a gas at low pressure the atoms are far apart. Each atom emits on its own, and only at the wavelengths fixed by its energy levels.",
      "NCERT 12-12.1: average spacing between atoms is large. Hence, the radiation emitted can be considered due to individual atoms")
    ry = lambda Z, hi, lo: 13.6 * Z * Z * (1 / lo ** 2 - 1 / hi ** 2)
    q("12-12.5", 2, r"The energy levels of a one-electron ion of atomic number $Z$ are $Z^2$ times those of hydrogen. Which transition in the helium ion $\ce{He+}$ gives light of the same wavelength as the $n=2$ to $n=1$ transition in hydrogen?",
      [r"$n=4$ to $n=2$", r"$n=2$ to $n=1$", r"$n=3$ to $n=2$", r"$n=4$ to $n=1$"],
      r"For $\ce{He+}$ the photon energy is $13.6\times4\left(\dfrac1{n_f^2}-\dfrac1{n_i^2}\right)$. We need this to equal $13.6\left(1-\dfrac14\right)$. With $n_f=2$ and $n_i=4$: $4\left(\dfrac14-\dfrac1{16}\right)=1-\dfrac14$. Doubling both quantum numbers cancels the factor $Z^2=4$.",
      only(*(isclose(ry(2, a, b_), ry(1, 2, 1)) for a, b_ in ((4, 2), (2, 1), (3, 2), (4, 1)))))
    ring = lambda k: abs(sum(complex(cos(2 * pi * k * m), sin(2 * pi * k * m)) for m in range(200))) / 200
    q("12-12.6", 2, r"Imagine a circular orbit of an electron whose circumference is $2.5$ times the de Broglie wavelength of the electron. What does de Broglie's picture say about this orbit?",
      ["It is not allowed, because the wave cancels itself after going round again and again", "It is allowed, because any orbit is possible for a wave", r"It is allowed, with angular momentum $\dfrac{2.5h}{2\pi}$", "It is not allowed, because the circumference must equal exactly one wavelength"],
      r"The electron wave must fit into the orbit a whole number of times: $2\pi r=n\lambda$. Then it forms a standing wave. With $2.5$ wavelengths the wave comes back out of step after each turn, and the parts cancel. Any whole number is allowed, not only 1.",
      only(ring(2.5) < 1e-9 and ring(2) > .99, ring(2.5) > .5, ring(2.5) > .5, ring(3) < .5))
    bohr = lambda k: (2 * pi * k * k) / k  # circumference over number of waves, unit a0
    n("12-12.6", 1, r"In the Bohr model of hydrogen, the electron in a certain orbit has angular momentum $\dfrac{2h}\pi$, where $h$ is Planck's constant. How many de Broglie wavelengths fit into the circumference of this orbit?", "",
      [4, 2, 1, 8], r"Bohr's condition is $L=\dfrac{nh}{2\pi}$. $\dfrac{2h}\pi=\dfrac{4h}{2\pi}$, so $n=4$. The same number follows from $\lambda=\dfrac h{mv}$: $\dfrac{2\pi r}\lambda=\dfrac{2\pi mvr}h=\dfrac{2\pi L}h=4$.",
      root(lambda k: k ** 2 * (1 / k) - 4, .5, 20) * bohr(1) / (2 * pi))


def nuclei(q, n):
    n("12-13.2", 2, r"Boron has two natural isotopes, with atomic masses $10.013\ \text{u}$ and $11.009\ \text{u}$. The average atomic mass of boron is $10.811\ \text{u}$. What percentage of boron atoms are of the lighter isotope?", "",
      [19.9, 80.1, 50, 24.8], r"Let $x$ be the fraction of the lighter isotope: $10.013x+11.009(1-x)=10.811$. So $x=\dfrac{11.009-10.811}{11.009-10.013}=\dfrac{0.198}{0.996}=0.199$, about $19.9\%$. The average is nearer to $11$, so the heavier isotope must be the common one.",
      100 * root(lambda x: 10.013 * x + 11.009 * (1 - x) - 10.811, 0, 1), tol=.01)
    pairs = {"C14O16": ((6, 14), (8, 16)), "C12C14": ((6, 12), (6, 14)), "C14N14": ((6, 14), (7, 14)), "C12O16": ((6, 12), (8, 16))}
    q("12-13.2", 1, "Isotones are nuclides with the same number of neutrons. Which of these pairs are isotones?",
      [r"$\ce{^{14}_6C}$ and $\ce{^{16}_8O}$", r"$\ce{^{12}_6C}$ and $\ce{^{14}_6C}$", r"$\ce{^{14}_6C}$ and $\ce{^{14}_7N}$", r"$\ce{^{12}_6C}$ and $\ce{^{16}_8O}$"],
      r"The number of neutrons is $N=A-Z$. For $\ce{^{14}_6C}$ it is $14-6=8$ and for $\ce{^{16}_8O}$ it is $16-8=8$. The pair with equal $Z$ are isotopes, and the pair with equal $A$ are isobars.",
      only(*(a[1] - a[0] == b_[1] - b_[0] for a, b_ in pairs.values())))
    n("12-13.2", 2, r"How many neutrons are there in $7\ \text{g}$ of $\ce{^{14}_6C}$? (Take $N_A=6.0\times10^{23}\ \text{mol}^{-1}$.)", "",
      [r"2.4\times10^{24}", r"1.8\times10^{24}", r"4.2\times10^{24}", r"4.8\times10^{24}"], r"$7\ \text{g}$ is $0.5\ \text{mol}$, or $3.0\times10^{23}$ atoms. Each nucleus has $14-6=8$ neutrons. The total is $8\times3.0\times10^{23}=2.4\times10^{24}$.",
      7 * 6e23 * (14 - 6) / 14)
    dens = lambda A: A / (4 / 3 * pi * (1.2 * A ** (1 / 3)) ** 3)
    q("12-13.3", 1, r"One nucleus has mass number $216$ and another has mass number $8$. What are the ratios of their radii and of their densities, in this order?",
      [r"$3:1$ and $1:1$", r"$27:1$ and $1:1$", r"$3:1$ and $27:1$", r"$3:1$ and $9:1$"],
      r"$R=R_0A^{1/3}$, so the radii are in the ratio $\left(\dfrac{216}8\right)^{1/3}=27^{1/3}=3$. The volume is proportional to $A$, and so is the mass. So the density is the same for all nuclei.",
      only(*(isclose(root(lambda x: x ** 3 - 216 / 8, 0, 30), a) and isclose(dens(216) / dens(8), b_) for a, b_ in ((3, 1), (27, 1), (3, 27), (3, 9)))))
    n("12-13.3", 2, r"The density of nuclear matter is about $2.3\times10^{17}\ \text{kg m}^{-3}$. If the earth, of mass $6.0\times10^{24}\ \text{kg}$, could be squeezed to this density, about what would its radius be?", r"\text{m}",
      [180, 1800, r"1.8\times10^{4}", 300], r"The volume is $\dfrac{6.0\times10^{24}}{2.3\times10^{17}}=2.6\times10^7\ \text{m}^3$. $R=\left(\dfrac{3V}{4\pi}\right)^{1/3}=\left(6.2\times10^6\right)^{1/3}\approx180\ \text{m}$. Matter in neutron stars has about this density.",
      root(lambda r: integral(lambda x: 4 * pi * x * x, 0, r, 200) * 2.3e17 - 6e24, 1, 1e4), tol=.03)
    n("12-13.4", 2, r"The atomic mass of $\ce{^7_3Li}$ is $7.01600\ \text{u}$. A hydrogen atom has mass $1.00783\ \text{u}$ and a neutron $1.00866\ \text{u}$. What is the binding energy of the $\ce{^7_3Li}$ nucleus? (Take $1\ \text{u}=931.5\ \text{MeV}/c^2$.)", r"\text{MeV}",
      [39.2, 5.6, 40.8, 37.7], r"The parts have mass $3(1.00783)+4(1.00866)=7.05813\ \text{u}$. The mass defect is $7.05813-7.01600=0.04213\ \text{u}$, so $E_b=0.04213\times931.5=39.2\ \text{MeV}$. This is $5.6\ \text{MeV}$ per nucleon. Using atomic masses throughout is correct, because the 3 electron masses cancel.",
      sum((1.00783 - 7.016 / 7,) * 3 + (1.00866 - 7.016 / 7,) * 4) * 931.5, tol=.002)
    n("12-13.4", 2, r"The total binding energy is $127.6\ \text{MeV}$ for $\ce{^{16}_8O}$ and $131.8\ \text{MeV}$ for $\ce{^{17}_8O}$. How much energy is needed to remove one neutron from a $\ce{^{17}_8O}$ nucleus?", r"\text{MeV}",
      [4.2, 7.8, 8.0, 259.4], r"Removing a neutron leaves $\ce{^{16}_8O}$ and a free neutron, which has no binding energy. The energy needed is the difference of the total binding energies: $131.8-127.6=4.2\ \text{MeV}$. The average binding energy per nucleon, $7.8\ \text{MeV}$, is not the energy needed for this last neutron.",
      root(lambda s: 131.8 - s - 127.6, 0, 300))
    q("12-13.5", 1, r"The potential energy of two nucleons has its lowest value when they are about $0.8\ \text{fm}$ apart. What is the nuclear force between them when they are $0.5\ \text{fm}$ apart and when they are $1.5\ \text{fm}$ apart?",
      [r"Repulsive at $0.5\ \text{fm}$ and attractive at $1.5\ \text{fm}$", r"Attractive at $0.5\ \text{fm}$ and repulsive at $1.5\ \text{fm}$", "Attractive at both distances", "Repulsive at both distances"],
      r"A force always acts towards lower potential energy. At $0.5\ \text{fm}$ that means moving apart, so the force is repulsive. At $1.5\ \text{fm}$ it means moving closer, so the force is attractive. The repulsion at short distance keeps the nucleus from collapsing.",
      "NCERT 12-13.5: This means that the force is attractive for distances larger")
    q("12-13.5", 2, "For nuclei that are neither very light nor very heavy, the binding energy per nucleon is almost the same, about 8 MeV. What property of the nuclear force explains this?",
      ["It has a short range, so each nucleon is bound only to its near neighbours", "It has a long range, so each nucleon is bound to all the others", "It acts only between protons and neutrons", "It gets stronger as the distance between the nucleons grows"],
      r"A nucleon in a large nucleus feels only the few nucleons within a few femtometres. Adding more nucleons far away does not bind it any more tightly. If every nucleon attracted all the others, the binding energy per nucleon would grow in proportion to $A$.",
      "NCERT 12-13.5: leads to saturation of forces in a medium or a large-sized")
    def decay(*steps, Z=92, A=238):
        for s in steps:
            Z, A = (Z - 2, A - 4) if s == "a" else (Z + 1, A) if s == "b" else (Z, A)
        return Z, A
    end = decay("a", "b", "b", "g")
    q("12-13.6", 1, r"A radioactive nucleus gives out one alpha particle, then two electrons ($\beta^-$ decay) one after the other, and then a gamma ray. How is the final nucleus related to the original one?",
      ["It is an isotope of the original, with mass number smaller by 4", "It is an isobar of the original, with the same mass number", "It has an atomic number smaller by 2 and a mass number smaller by 4", "It is the same as the original"],
      r"The alpha particle takes away 2 protons and 2 neutrons: $Z-2$, $A-4$. Each $\beta^-$ decay raises $Z$ by 1 and leaves $A$ unchanged. The gamma ray changes neither. The result is $Z$ and $A-4$: the same element with a smaller mass number.",
      only(end[0] == 92 and end[1] == 234, end[1] == 238, end == (90, 234), end == (92, 238)))
    n("12-13.7", 2, r"The sun gives out energy at a rate of $3.9\times10^{26}\ \text{W}$. The energy comes from fusion in which 4 protons form one helium nucleus and $26.7\ \text{MeV}$ is released. About how many protons are used up each second? (Take $1\ \text{MeV}=1.6\times10^{-13}\ \text{J}$.)", "",
      [r"3.7\times10^{38}", r"9.1\times10^{37}", r"2.3\times10^{37}", r"5.8\times10^{25}"], r"Each fusion releases $26.7\times1.6\times10^{-13}=4.27\times10^{-12}\ \text{J}$. The number of fusions per second is $\dfrac{3.9\times10^{26}}{4.27\times10^{-12}}=9.1\times10^{37}$. Each uses 4 protons, which gives $3.7\times10^{38}$.",
      3.9e26 / (26.7 / 4 * 1.6e-13), tol=.02)


def semiconductors(q, n):
    kind = lambda gap: "metal" if gap <= 0 else "semi" if gap < 3 else "ins"
    q("12-14.2", 1, r"Three solids X, Y and Z have energy gaps of $5.4\ \text{eV}$, $1.1\ \text{eV}$ and zero (the bands overlap) between their valence and conduction bands. What kinds of solid are they?",
      ["X is an insulator, Y a semiconductor and Z a metal", "X is a metal, Y a semiconductor and Z an insulator", "X is a semiconductor, Y an insulator and Z a metal", "X is an insulator, Y a metal and Z a semiconductor"],
      r"A gap of more than about $3\ \text{eV}$ is too large for thermal energy to lift electrons across it, so X is an insulator. A small gap such as $1.1\ \text{eV}$ (silicon) can be crossed by a few electrons at room temperature. Overlapping bands have electrons free to move at once, as in a metal.",
      only(*([kind(g) for g in (5.4, 1.1, 0)] == o for o in (["ins", "semi", "metal"], ["metal", "semi", "ins"], ["semi", "ins", "metal"], ["ins", "metal", "semi"]))))
    q("12-14.2", 2, r"A pure silicon crystal contains $N$ atoms. How many energy states are there in its valence band, and how many of them are filled at absolute zero?",
      [r"$4N$ states, all filled", r"$8N$ states, half of them filled", r"$4N$ states, half of them filled", r"$8N$ states, all filled"],
      r"Each silicon atom has 4 outer electrons, so there are $4N$. The outer orbits offer $8N$ states, but in the crystal these split into two bands of $4N$ states each. At absolute zero the $4N$ electrons fill the lower band, the valence band, and the upper band is empty.",
      "NCERT 12-14.2: The other band consisting of 4N energy states")
    q("12-14.2", 2, "Four pure solids are cooled close to absolute zero. In one of them the conduction band overlaps the valence band. The other three have energy gaps of 0.3 eV, 1.1 eV and 5.4 eV. Which of the four solids still conducts electricity well?",
      ["Only the one with overlapping bands", "The one with overlapping bands and the one with the 0.3 eV gap", "All except the one with the 5.4 eV gap", "None of them"],
      "Near absolute zero there is no thermal energy to lift electrons across a gap, even a small one. So every pure solid with a gap has an empty conduction band and acts as an insulator. With overlapping bands electrons can always move into empty states, as in a metal.",
      only(*(tuple(exp(-g / (2 * 8.6e-5 * 1)) > .5 for g in (0, .3, 1.1, 5.4)) == o for o in ((True, False, False, False), (True, True, False, False), (True, True, True, False), (False,) * 4))))
    q("12-14.3", 2, "In a pure silicon crystal a hole seems to move to the right. What is really moving?",
      ["Bound electrons jump one after another to the left, each filling the empty place next to it", "A positive silicon ion moves to the right", "A free conduction electron moves to the right", "A proton jumps from atom to atom to the right"],
      "A hole is an empty place in a bond. When an electron from the bond on its right jumps into it, the empty place appears on the right. So the hole moves to the right while bound electrons move to the left. The silicon ions stay where they are, and the conduction electrons are not involved.",
      "NCERT 12-14.3: the motion of hole is only a convenient way of")
    current = lambda q_, field_=1: q_ * (1 if q_ * field_ > 0 else -1)
    q("12-14.3", 2, r"A voltage is applied to a pure semiconductor. The conduction electrons and the holes drift in opposite directions. The electron current is $5\ \text{mA}$ and the hole current is $2\ \text{mA}$ in size. What is the total current, and how do the numbers of conduction electrons and holes compare?",
      [r"$7\ \text{mA}$, and the numbers are equal", r"$3\ \text{mA}$, and the numbers are equal", r"$7\ \text{mA}$, and there are more conduction electrons", r"$3\ \text{mA}$, and there are more holes"],
      r"Electrons and holes have opposite charges and move in opposite directions, so both carry current in the same direction: $I=I_e+I_h=7\ \text{mA}$. In a pure semiconductor each freed electron leaves one hole, so the numbers are equal. The electron current is larger only because conduction electrons move more easily.",
      only(*(5 * current(-1) + 2 * current(1) == total and equal for total, equal in ((7, True), (3, True), (7, False), (3, False)))))
    n("12-14.4", 2, r"Pure silicon has $1.5\times10^{16}$ conduction electrons and the same number of holes in each cubic metre. It is doped with $3\times10^{22}$ arsenic atoms per cubic metre, and each gives one electron. What is the number of holes per cubic metre now?", r"\text{m}^{-3}",
      [r"7.5\times10^{9}", r"1.5\times10^{16}", r"3.0\times10^{22}", r"2.0\times10^{6}"], r"$n_en_h=n_i^2$, and $n_e\approx3\times10^{22}$. $n_h=\dfrac{(1.5\times10^{16})^2}{3\times10^{22}}=7.5\times10^9\ \text{m}^{-3}$. The number of holes falls far below the value in pure silicon, because holes meet electrons more often and recombine.",
      root(lambda h: h * (3e22 + h) - 1.5e16 ** 2, 0, 1e16))
    q("12-14.4", 1, "A piece of n-type silicon has far more conduction electrons than holes. What is its total electric charge?",
      ["Zero, because each donor atom that gives an electron becomes a fixed positive ion", "Negative, because electrons are the majority carriers", "Positive, because the donor atoms are positive ions", "Negative at room temperature and zero at absolute zero"],
      "Silicon atoms and donor atoms are both neutral, so the crystal is neutral. When a donor gives up its extra electron, it is left as a positive ion fixed in the lattice. The extra electrons and the positive ions balance. The letter n tells us the kind of carrier, not the charge of the crystal.",
      "NCERT 12-14.4: the crystal maintains an overall charge neutrality")
    q("12-14.5", 2, "What are the fixed charges in the depletion region of a p-n junction, and which way does the electric field there point?",
      ["Positive ions on the n-side and negative ions on the p-side; the field points from n to p", "Negative ions on the n-side and positive ions on the p-side; the field points from p to n", "Electrons on the n-side and holes on the p-side; the field points from p to n", "Positive ions on both sides; there is no field"],
      "Electrons leave the n-side near the junction and leave positive donor ions behind. Holes leave the p-side and leave negative acceptor ions behind. The field points from positive to negative charge, that is, from n to p. It opposes any further diffusion of the majority carriers.",
      "NCERT 12-14.5: a layer of positive charge (or positive space-charge region) on n-side of the junction is developed")
    q("12-14.5", 2, "In a p-n junction with no external voltage, electrons and holes keep crossing the junction. Why is the net current zero?",
      ["The diffusion current and the drift current are equal and in opposite directions", "The diffusion current of electrons cancels the diffusion current of holes", "The depletion region stops all charge carriers completely", "The drift current stops as soon as the depletion region has formed"],
      "Majority carriers diffuse across because of the difference in concentration. The field in the depletion region makes minority carriers drift the opposite way. The field grows until the two currents are equal. The diffusion currents of electrons and holes cannot cancel each other, because both are directed from p to n.",
      "NCERT 12-14.5: until the diffusion current equals the drift current")
    q("12-14.5", 1, "Two slabs, one of p-type and one of n-type silicon, are polished very flat and pressed together. Why does this not make a good p-n junction?",
      ["Even very flat surfaces are rough compared with the distance between atoms, so the crystal is not continuous", "The slabs repel each other, because one is positively charged and the other is negatively charged", "The majority carriers in both slabs are electrons, so nothing can diffuse", "The slabs become insulators when they are pressed"],
      r"For a p-n junction the crystal lattice must be continuous from the p-side to the n-side. The roughness of the best polished surface is much larger than the $2$ to $3$ Å between atoms, so there are gaps that carriers cannot cross freely. Junctions are made by adding impurities to parts of a single crystal.",
      "NCERT 12-14.5: continuous contact at the atomic level will not be possible")
    full = [abs(sin(2 * pi * 50 * t / 1e5)) for t in range(4001)]
    peaks = [t for t in range(1, 4000) if full[t - 1] < full[t] >= full[t + 1]]
    n("12-14.7", 1, r"The ac input to a full-wave rectifier has a frequency of $50\ \text{Hz}$. There is no filter. What is the time between one peak of the output voltage and the next?", r"\text{ms}",
      [10, 20, 5, 40], r"The input has a period of $20\ \text{ms}$. A full-wave rectifier turns the negative half of each cycle into a positive pulse, so the output has two equal pulses per cycle, $10\ \text{ms}$ apart. A half-wave rectifier would give one pulse every $20\ \text{ms}$.",
      (peaks[1] - peaks[0]) / 100, tol=.01)
    def ripple(RC, T=.01, dt=1e-5):
        """Variation of a full-wave rectified voltage of peak 1 with a capacitor across the load."""
        v, seen = 0, []
        for i in range(6000):
            v = max(v * exp(-dt / RC), abs(sin(pi * i * dt / T)))
            seen.append(v)
        return max(seen[3000:]) - min(seen[3000:])
    q("12-14.7", 2, "A large capacitor is connected across the load of a full-wave rectifier. What does it do, and how does the output change if a much larger capacitor is used?",
      ["It charges near each peak and feeds the load in between; a larger capacitor makes the output steadier", "It charges near each peak and feeds the load in between; a larger capacitor makes the output less steady", "It blocks the negative half cycles; a larger capacitor makes no difference", "It raises the output to twice the peak voltage; a larger capacitor raises it further"],
      r"The voltage of the capacitor rises with the rectified voltage up to its peak. After the peak the capacitor discharges slowly through the load and holds the voltage up until the next pulse. A larger $C$ gives a larger time constant $R_LC$, so the voltage falls less between the peaks. The diodes do the rectifying.",
      only(ripple(.1) < ripple(.01), ripple(.1) > ripple(.01), isclose(ripple(.1), ripple(.01)), False))


CHAPTERS = [electric_charges, potential_and_capacitance, current_electricity, moving_charges, magnetism_and_matter, induction,
            alternating_current, electromagnetic_waves, ray_optics, wave_optics, dual_nature, atoms, nuclei, semiconductors]
