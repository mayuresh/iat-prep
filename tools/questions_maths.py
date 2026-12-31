"""Maths questions. Format and rules: tools/question_bank.py.

Run `python tools/questions_maths.py` to check every answer and write site/bank/math-*.json.
"""
import sys
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import acos, asin, atan, comb, cos, degrees, e, gcd, isclose, log, pi, prod, sin, sqrt, tan

from question_bank import Bank, num, only

bank = Bank("math")
q = bank.q


def integral(f, a, b, n=20000):
    step = (b - a) / n
    return sum(f(a + (i + .5) * step) for i in range(n)) * step


def diff(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def diff2(f, x, h=1e-4):
    return (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2


def limit(f, x=0):
    return (f(x + 1e-4) + f(x - 1e-4)) / 2


def region(test, *claims, points=None):
    """only() for solution sets: which claimed set agrees with `test` at every sample point?"""
    points = points or [i / 4 for i in range(-60, 61)]
    return only(*(all(bool(test(x)) == bool(c(x)) for x in points) for c in claims))


def det(m):
    if len(m) == 1:
        return m[0][0]
    return sum((-1) ** j * m[0][j] * det([r[:j] + r[j + 1:] for r in m[1:]]) for j in range(len(m)))


def mul(a, b):
    return [[sum(x * y for x, y in zip(r, c)) for c in zip(*b)] for r in a]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    return sqrt(dot(a, a))


def chance(outcomes, event, given=lambda o: True):
    space = [o for o in outcomes if given(o)]
    return F(sum(1 for o in space if event(o)), len(space))


DICE = list(product(range(1, 7), repeat=2))
R3 = lambda a, b, c: rf"$({a},\,{b},\,{c})$"

# ---------------------------------------------------------------- Class 11
# 1 Sets
q("11-01.9", 1, "In a class of 60 students, 35 study Mathematics, 30 study Physics and 10 study neither. How many study both?",
  ["15", "5", "25", "20"], r"$60-10=50$ students study at least one. $n(M\cap P)=35+30-50=15$.",
  num(next(b for b in range(31) if 35 + 30 - b + 10 == 60), 15, 5, 25, 20))
q("11-01.6", 2, r"How many subsets of $\{1,2,3,\ldots,8\}$ contain 1 but do not contain 2?",
  ["64", "128", "32", "256"], r"The choices for 1 and 2 are fixed. Each of the other 6 elements can be in or out: $2^6=64$.",
  num(sum(1 for k in range(9) for s in combinations(range(1, 9), k) if 1 in s and 2 not in s), 64, 128, 32, 256))
q("11-01.9", 2, r"Let $A=\{x\in\mathbb{Z}:x^2<10\}$ and $B=\{x\in\mathbb{Z}:|x-1|\le2\}$. How many elements does $A\cap B$ have?",
  ["5", "7", "4", "6"], r"$A=\{-3,\ldots,3\}$ and $B=\{-1,0,1,2,3\}$. Every element of $B$ is in $A$, so $A\cap B$ has 5 elements.",
  num(sum(1 for x in range(-20, 21) if x * x < 10 and abs(x - 1) <= 2), 5, 7, 4, 6))
_sets = [tuple({i for i in range(8) if n >> i & 1 and i in range(8)} for n in t) for t in
         [(0b00001111, 0b00110011, 0b01010101), (0b11110000, 0b00000001, 0b10000000), (0b1, 0b1, 0b0)]]
q("11-01.9", 2, r"For all sets $A$, $B$ and $C$, which set is equal to $A-(B\cup C)$?",
  [r"$(A-B)\cap(A-C)$", r"$(A-B)\cup(A-C)$", r"$(A-B)-(C-A)$", r"$(A-B)\cup C$"],
  r"$x\in A-(B\cup C)$ means $x\in A$, $x\notin B$ and $x\notin C$. That is $x\in A-B$ and $x\in A-C$ together.",
  only(all(a - (b | c) == (a - b) & (a - c) for a, b, c in _sets), all(a - (b | c) == (a - b) | (a - c) for a, b, c in _sets),
       all(a - (b | c) == (a - b) - (c - a) for a, b, c in _sets), all(a - (b | c) == (a - b) | c for a, b, c in _sets)))
# 2 Relations and Functions
q("11-02.4", 2, r"What is the domain of the real function $f(x)=\dfrac{1}{\sqrt{x^2-5x+6}}$?",
  [r"$(-\infty,2)\cup(3,\infty)$", r"$(-\infty,2]\cup[3,\infty)$", r"$(2,3)$", r"$\mathbb{R}-\{2,3\}$"],
  r"We need $x^2-5x+6=(x-2)(x-3)>0$, strictly because it is in the denominator. This holds for $x<2$ or $x>3$.",
  region(lambda x: x * x - 5 * x + 6 > 0, lambda x: x < 2 or x > 3, lambda x: x <= 2 or x >= 3, lambda x: 2 < x < 3, lambda x: x not in (2, 3)))
q("11-02.3", 1, "Set A has 2 elements and set B has 3 elements. How many relations are there from A to B?",
  ["64", "6", "12", "36"], r"A relation is any subset of $A\times B$, which has 6 elements. There are $2^6=64$ subsets.",
  num(sum(1 for _ in product([0, 1], repeat=len(list(product("ab", "xyz"))))), 64, 6, 12, 36))
_f = lambda x: F(x * x, 1 + x * x)
q("11-02.4", 2, r"What is the range of $f(x)=\dfrac{x^2}{1+x^2}$, $x\in\mathbb{R}$?",
  [r"$[0,1)$", r"$(0,1)$", r"$[0,1]$", r"$[0,\infty)$"],
  r"$f(x)=1-\dfrac{1}{1+x^2}$. Its least value is 0, at $x=0$. It gets as close to 1 as we like for large $x$ but never reaches it.",
  only(_f(0) == 0 and _f(10 ** 6) > F(999, 1000) and all(_f(x) < 1 for x in range(1000)), _f(0) != 0, any(_f(x) == 1 for x in range(1000)), any(_f(x) > 1 for x in range(1000))))
q("11-02.4", 2, r"A function satisfies $f(x+1)=x^2-3x+2$ for all real $x$. What is $f(-1)$?",
  ["12", "6", "2", "20"], r"Put $x=-2$: $f(-1)=(-2)^2-3(-2)+2=4+6+2=12$.",
  num((lambda t: (t - 1) ** 2 - 3 * (t - 1) + 2)(-1), 12, 6, 2, 20))
# 3 Trigonometric Functions
q("11-03.4", 2, r"What is the value of $\cos20^\circ\cos40^\circ\cos80^\circ$?",
  [r"$\dfrac18$", r"$\dfrac14$", r"$\dfrac1{16}$", r"$\dfrac{\sqrt3}{8}$"],
  r"Multiply and divide by $8\sin20^\circ$ and use $2\sin\theta\cos\theta=\sin2\theta$ three times: $\dfrac{\sin160^\circ}{8\sin20^\circ}=\dfrac18$, since $\sin160^\circ=\sin20^\circ$.",
  num(cos(pi / 9) * cos(2 * pi / 9) * cos(4 * pi / 9), 1 / 8, 1 / 4, 1 / 16, sqrt(3) / 8))
_x = asin(1 / (2 * sqrt(2))) - pi / 4
q("11-03.4", 1, r"If $\sin x+\cos x=\dfrac12$, what is $\sin2x$?",
  [r"$-\dfrac34$", r"$\dfrac34$", r"$-\dfrac14$", r"$\dfrac14$"], r"Square both sides: $1+\sin2x=\dfrac14$, so $\sin2x=-\dfrac34$.",
  num(sin(2 * _x), -3 / 4, 3 / 4, -1 / 4, 1 / 4))
q("11-03.4", 2, r"What is the maximum value of $5\sin x+12\cos x+3$?",
  ["16", "13", "20", "10"], r"$5\sin x+12\cos x$ has maximum $\sqrt{5^2+12^2}=13$. Adding 3 gives 16.",
  num(max(5 * sin(i / 1e4) + 12 * cos(i / 1e4) + 3 for i in range(63000)), 16, 13, 20, 10))
_g = lambda x: 2 * cos(x) ** 2 + 3 * sin(x)
q("11-03.3", 2, r"How many solutions does $2\cos^2x+3\sin x=0$ have in $[0,2\pi]$?",
  ["2", "1", "3", "4"], r"Using $\cos^2x=1-\sin^2x$: $2\sin^2x-3\sin x-2=0$, so $(2\sin x+1)(\sin x-2)=0$. Only $\sin x=-\dfrac12$ is possible, giving $x=\dfrac{7\pi}6,\dfrac{11\pi}6$.",
  num(sum(1 for i in range(9999) if _g(i * 2 * pi / 9999) * _g((i + 1) * 2 * pi / 9999) < 0), 2, 1, 3, 4), "Trigonometric equations")
# 4 Complex Numbers and Quadratic Equations
q("11-04.3", 1, r"What is the value of $\left(\dfrac{1+i}{1-i}\right)^{2027}$?",
  ["$-i$", "$i$", "$1$", "$-1$"], r"$\dfrac{1+i}{1-i}=\dfrac{(1+i)^2}{2}=i$. As $2027=4\times506+3$, $i^{2027}=i^3=-i$.",
  only(*(abs(prod([(1 + 1j) / (1 - 1j)] * 2027) - o) < 1e-6 for o in (-1j, 1j, 1, -1))))
q("11-04.4", 1, r"What is $|z|$ if $z=\dfrac{(3+4i)(1-2i)}{2+i}$?",
  ["$5$", r"$\sqrt5$", "$25$", r"$5\sqrt5$"], r"$|z|=\dfrac{|3+4i|\,|1-2i|}{|2+i|}=\dfrac{5\sqrt5}{\sqrt5}=5$.",
  num(abs((3 + 4j) * (1 - 2j) / (2 + 1j)), 5, sqrt(5), 25, 5 * sqrt(5)))
q("11-04.1", 2, r"If $\alpha$ and $\beta$ are the roots of $x^2-4x+1=0$, what is $\alpha^3+\beta^3$?",
  ["52", "64", "76", "40"], r"$\alpha+\beta=4$ and $\alpha\beta=1$. $\alpha^3+\beta^3=(\alpha+\beta)^3-3\alpha\beta(\alpha+\beta)=64-12=52$.",
  num((2 + sqrt(3)) ** 3 + (2 - sqrt(3)) ** 3, 52, 64, 76, 40), "Relation between roots and coefficients of quadratic equations")
_z = [complex(a, b) for a in range(-5, 6) for b in range(-5, 6)]
_on = lambda z: abs(abs(z - 1) - abs(z + 1j)) < 1e-9
q("11-04.4", 2, r"The points $z=x+iy$ satisfying $|z-1|=|z+i|$ lie on which curve?",
  ["The line $y=-x$", "The line $y=x$", "The circle $x^2+y^2=1$", "The line $x=1$"],
  r"$(x-1)^2+y^2=x^2+(y+1)^2$ simplifies to $-2x=2y$, so $y=-x$. It is the perpendicular bisector of the segment joining $1$ and $-i$.",
  region(_on, lambda z: z.imag == -z.real, lambda z: z.imag == z.real, lambda z: abs(z) == 1, lambda z: z.real == 1, points=_z))
# 5 Linear Inequalities
q("11-05.3", 1, r"How many integers $x$ satisfy $-3<\dfrac{5-3x}{2}\le4$?",
  ["5", "4", "6", "3"], r"$-6<5-3x\le8$ gives $-11<-3x\le3$, so $-1\le x<\dfrac{11}3$. The integers are $-1,0,1,2,3$.",
  num(sum(1 for x in range(-50, 50) if -3 < F(5 - 3 * x, 2) <= 4), 5, 4, 6, 3))
q("11-05.3", 3, r"What is the solution set of $\dfrac{x-1}{x+2}\ge2$?",
  [r"$[-5,-2)$", r"$(-\infty,-5]$", r"$(-2,5]$", r"$(-\infty,-5]\cup(-2,\infty)$"],
  r"Do not multiply by $x+2$, because its sign is unknown. Subtract 2: $\dfrac{-(x+5)}{x+2}\ge0$, so $\dfrac{x+5}{x+2}\le0$. This gives $-5\le x<-2$.",
  region(lambda x: (x - 1) / (x + 2) >= 2, lambda x: -5 <= x < -2, lambda x: x <= -5, lambda x: -2 < x <= 5, lambda x: x <= -5 or x > -2,
         points=[i / 4 for i in range(-60, 61) if i != -8]))
q("11-05.3", 1, "A student scores 87, 92, 94 and 95 in four tests. What is the lowest score in a fifth test that makes the average at least 90?",
  ["82", "80", "85", "90"], r"$\dfrac{87+92+94+95+x}{5}\ge90$ gives $368+x\ge450$, so $x\ge82$.",
  num(min(x for x in range(101) if (87 + 92 + 94 + 95 + x) / 5 >= 90), 82, 80, 85, 90))
q("11-05.3", 1, r"What is the solution set of $|2x-3|<7$?",
  [r"$(-2,5)$", r"$(-5,2)$", r"$(-\infty,-2)\cup(5,\infty)$", r"$[-2,5]$"],
  r"$-7<2x-3<7$ gives $-4<2x<10$, so $-2<x<5$.",
  region(lambda x: abs(2 * x - 3) < 7, lambda x: -2 < x < 5, lambda x: -5 < x < 2, lambda x: x < -2 or x > 5, lambda x: -2 <= x <= 5))
# 6 Permutations and Combinations
q("11-06.4", 1, "In how many ways can a committee of 5 people with exactly 2 women be chosen from 6 men and 4 women?",
  ["120", "252", "60", "186"], r"$\binom42\times\binom63=6\times20=120$.",
  num(sum(1 for c in combinations("MMMMMMWWWW", 5) if c.count("W") == 2), 120, 252, 60, 186))
q("11-06.3", 2, "How many 4-digit even numbers with no repeated digit can be made from the digits 0, 1, 2, 3, 4, 5?",
  ["156", "180", "144", "120"], r"Ending in 0: $5\times4\times3=60$. Ending in 2 or 4: the first digit cannot be 0, so $2\times4\times4\times3=96$. The total is 156.",
  num(sum(1 for p in permutations(range(6), 4) if p[0] and p[3] % 2 == 0), 156, 180, 144, 120))
q("11-06.3", 2, "In how many arrangements of the letters of BANANA are the two N's not next to each other?",
  ["40", "60", "20", "30"], r"All arrangements: $\dfrac{6!}{3!\,2!}=60$. With NN as one block: $\dfrac{5!}{3!}=20$. So $60-20=40$.",
  num(sum(1 for w in set(permutations("BANANA")) if "NN" not in "".join(w)), 40, 60, 20, 30))
q("11-06.4", 1, "A polygon has 54 diagonals. How many sides does it have?",
  ["12", "9", "11", "13"], r"$\binom n2-n=\dfrac{n(n-3)}2=54$ gives $n(n-3)=108=12\times9$, so $n=12$.",
  num(next(n for n in range(3, 50) if comb(n, 2) - n == 54), 12, 9, 11, 13))
# 7 Binomial Theorem
def _poly(p, n):
    out = [1]
    for _ in range(n):
        out = [sum(out[i] * p[k - i] for i in range(len(out)) if 0 <= k - i < len(p)) for k in range(len(out) + len(p) - 1)]
    return out
q("11-07.2", 1, r"What is the coefficient of $x^3$ in the expansion of $(1+2x)^6$?",
  ["160", "20", "120", "240"], r"$\binom63(2x)^3=20\times8\,x^3=160x^3$.", num(_poly([1, 2], 6)[3], 160, 20, 120, 240))
q("11-07.2", 2, r"What is the term independent of $x$ in the expansion of $\left(x^2+\dfrac1x\right)^9$?",
  ["84", "126", "36", "9"], r"The general term is $\binom9r x^{18-2r}x^{-r}=\binom9r x^{18-3r}$. It is free of $x$ when $r=6$: $\binom96=84$.",
  num(_poly([1, 0, 0, 1], 9)[9], 84, 126, 36, 9), "General and middle term in binomial expansion")
q("11-07.2", 2, r"What is the remainder when $7^{100}$ is divided by 25?",
  ["1", "7", "24", "18"], r"$7^{100}=49^{50}=(50-1)^{50}$. Every term of the expansion except the last, $(-1)^{50}=1$, is a multiple of 50. The remainder is 1.",
  num(pow(7, 100, 25), 1, 7, 24, 18))
q("11-07.2", 2, r"What is the middle term in the expansion of $\left(x+\dfrac1{2x}\right)^8$?",
  [r"$\dfrac{35}8$", "$70$", r"$\dfrac{35}{16}$", r"$\dfrac74$"], r"There are 9 terms, so the middle one is the 5th: $\binom84x^4\left(\dfrac1{2x}\right)^4=\dfrac{70}{16}=\dfrac{35}8$.",
  num(_poly([F(1, 2), 0, 1], 8)[8], 35 / 8, 70, 35 / 16, 7 / 4), "General and middle term in binomial expansion")
# 8 Sequences and Series
q("11-08.4", 2, "The 3rd term of a G.P. is 12 and the 6th term is 96. What is the sum of its first 8 terms?",
  ["765", "768", "381", "1533"], r"$r^3=\dfrac{96}{12}=8$, so $r=2$ and $a=3$. $S_8=3(2^8-1)=765$.",
  num(next(sum(a * r ** k for k in range(8)) for a in range(1, 50) for r in range(1, 9) if a * r ** 2 == 12 and a * r ** 5 == 96), 765, 768, 381, 1533))
q("11-08.6", 1, "An infinite G.P. has first term 8 and sum 12. What is its common ratio?",
  [r"$\dfrac13$", r"$\dfrac23$", r"$\dfrac12$", r"$\dfrac14$"], r"$\dfrac8{1-r}=12$ gives $1-r=\dfrac23$, so $r=\dfrac13$.",
  only(*(isclose(sum(8 * r ** k for k in range(300)), 12) for r in (1 / 3, 2 / 3, 1 / 2, 1 / 4))))
q("11-08.5", 2, "Two positive numbers have arithmetic mean 10 and geometric mean 8. What is the larger number?",
  ["16", "12", "18", "14"], r"Their sum is 20 and product 64, so they are the roots of $t^2-20t+64=0$: 16 and 4.",
  num(max(x for x in range(1, 20) if x * (20 - x) == 64), 16, 12, 18, 14))
q("11-08.3", 2, r"What is the value of $1\cdot2+2\cdot3+3\cdot4+\cdots+10\cdot11$?",
  ["440", "385", "495", "550"], r"$\sum n(n+1)=\sum n^2+\sum n=\dfrac{10\cdot11\cdot21}6+\dfrac{10\cdot11}2=385+55=440$.",
  num(sum(n * (n + 1) for n in range(1, 11)), 440, 385, 495, 550), "Sums of special series (n, n², n³)")
# 9 Straight Lines
_perp = lambda a, b, c: a * 2 + b * 3 + c == 0 and a * 3 + b * 4 == 0
q("11-09.3", 1, r"Which line passes through $(2,3)$ and is perpendicular to $3x+4y=5$?",
  ["$4x-3y+1=0$", "$3x+4y-18=0$", "$4x-3y-1=0$", "$4x+3y-17=0$"], r"The given line has slope $-\dfrac34$, so the perpendicular has slope $\dfrac43$: $y-3=\dfrac43(x-2)$, which is $4x-3y+1=0$.",
  only(_perp(4, -3, 1), _perp(3, 4, -18), _perp(4, -3, -1), _perp(4, 3, -17)))
q("11-09.4", 2, r"What is the distance between the parallel lines $3x+4y=7$ and $6x+8y=-1$?",
  ["1.5", "1.6", "0.6", "3"], r"Write the second as $3x+4y=-\dfrac12$. The distance is $\dfrac{|7+\frac12|}{\sqrt{3^2+4^2}}=\dfrac{7.5}5=1.5$.",
  num(abs(6 * 1 + 8 * 1 + 1) / sqrt(100), 1.5, 1.6, .6, 3))
q("11-09.3", 1, r"What is the area of the triangle formed by the line $2x+3y=12$ and the coordinate axes?",
  ["12", "24", "6", "18"], r"The intercepts are 6 and 4, so the area is $\dfrac12\times6\times4=12$.", num(integral(lambda x: (12 - 2 * x) / 3, 0, 6), 12, 24, 6, 18))
_pts = [(1 + sqrt(5) * cos(t), -2 + sqrt(5) * sin(t)) for t in range(7)]
_all = lambda g: all(abs(g(x - 1, y + 2)) < 1e-9 for x, y in _pts)
q("11-09.1", 2, r"The origin is shifted to $(1,-2)$ without rotating the axes. What does $x^2+y^2-2x+4y=0$ become in the new coordinates?",
  ["$X^2+Y^2=5$", "$X^2+Y^2=0$", "$X^2+Y^2=1$", "$X^2+Y^2-2X+4Y=5$"], r"Put $x=X+1$, $y=Y-2$. The equation is $(x-1)^2+(y+2)^2=5$, which becomes $X^2+Y^2=5$.",
  only(all(abs(x * x + y * y - 2 * x + 4 * y) < 1e-9 for x, y in _pts) and _all(lambda X, Y: X * X + Y * Y - 5), _all(lambda X, Y: X * X + Y * Y),
       _all(lambda X, Y: X * X + Y * Y - 1), _all(lambda X, Y: X * X + Y * Y - 2 * X + 4 * Y - 5)), "Shifting of origin")
# 10 Conic Sections
q("11-10.3", 1, r"What is the radius of the circle $x^2+y^2-6x+8y-11=0$?",
  ["6", r"$\sqrt{14}$", "5", "36"], r"Completing squares: $(x-3)^2+(y+4)^2=9+16+11=36$, so the radius is 6.",
  num((lambda y: abs(y + 4))(-4 + sqrt(16 - (9 - 18 - 11))), 6, sqrt(14), 5, 36))
q("11-10.5", 1, r"What is the eccentricity of the ellipse $9x^2+25y^2=225$?",
  [r"$\dfrac45$", r"$\dfrac35$", r"$\dfrac34$", r"$\dfrac{16}{25}$"], r"$\dfrac{x^2}{25}+\dfrac{y^2}9=1$, so $a=5$, $b=3$, $c=\sqrt{25-9}=4$ and $e=\dfrac ca=\dfrac45$.",
  num(sqrt(1 - F(225, 25) / F(225, 9)), 4 / 5, 3 / 5, 3 / 4, 16 / 25))
_par = [(-t * t / 12, t) for t in range(-6, 7)]
_focus = lambda a, b: len({round(sqrt((x - a) ** 2 + (y - b) ** 2) + x, 6) for x, y in _par}) == 1
q("11-10.4", 1, r"What is the focus of the parabola $y^2=-12x$?",
  ["$(-3,0)$", "$(3,0)$", "$(0,-3)$", "$(-12,0)$"], r"Compare with $y^2=-4ax$: $a=3$. The parabola opens to the left, so the focus is $(-3,0)$.",
  only(_focus(-3, 0), _focus(3, 0), _focus(0, -3), _focus(-12, 0)))
_hyp = lambda a2, b2: a2 + b2 == 25 and 2 * sqrt(a2) == 6
q("11-10.6", 2, r"A hyperbola has foci $(\pm5,0)$ and a transverse axis of length 6. What is its equation?",
  [r"$\dfrac{x^2}9-\dfrac{y^2}{16}=1$", r"$\dfrac{x^2}{16}-\dfrac{y^2}9=1$", r"$\dfrac{x^2}9-\dfrac{y^2}{25}=1$", r"$\dfrac{x^2}{36}-\dfrac{y^2}{11}=1$"],
  r"$2a=6$ gives $a=3$, and $c=5$. $b^2=c^2-a^2=25-9=16$.", only(_hyp(9, 16), _hyp(16, 9), _hyp(9, 25), _hyp(36, 11)))
# 11 Introduction to Three Dimensional Geometry
_eq = lambda k: isclose(norm((3, 1 - k, 2)), norm((5, 5 - k, 2)))
q("11-11.4", 2, r"Which point on the y-axis is equidistant from $(3,1,2)$ and $(5,5,2)$?",
  [R3(0, 5, 0), R3(0, 4, 0), R3(0, 3, 0), R3(0, "-5", 0)], r"For $(0,y,0)$: $9+(y-1)^2+4=25+(y-5)^2+4$. This gives $8y=40$, so $y=5$.",
  only(_eq(5), _eq(4), _eq(3), _eq(-5)))
q("11-11.4", 2, r"What is the distance of the point $(3,-4,12)$ from the x-axis?",
  [r"$4\sqrt{10}$", "$13$", "$5$", r"$3\sqrt{17}$"], r"The nearest point on the x-axis is $(3,0,0)$, so the distance is $\sqrt{(-4)^2+12^2}=\sqrt{160}=4\sqrt{10}$.",
  num(min(norm((3 - t / 100, -4, 12)) for t in range(-1000, 1000)), 4 * sqrt(10), 13, 5, 3 * sqrt(17)))
_oct = [(1, 1, 1), (-1, 1, 1), (-1, -1, 1), (1, -1, 1), (1, 1, -1), (-1, 1, -1), (-1, -1, -1), (1, -1, -1)]
q("11-11.3", 1, r"In which octant does the point $(-2,3,-5)$ lie?",
  ["VI", "II", "VII", "V"], r"$x<0$ and $y>0$ is the second quadrant of the XY-plane, which is octant II above the plane and octant VI below it. Here $z<0$, so it is octant VI.",
  num(_oct.index((-1, 1, -1)) + 1, 6, 2, 7, 5))
_abc = [(2, -1, 3), (3, 0, 3), (3, -1, 4)]
_s = sorted(sum((a - b) ** 2 for a, b in zip(p, r)) for p, r in combinations(_abc, 2))
q("11-11.4", 1, r"The points $(2,-1,3)$, $(3,0,3)$ and $(3,-1,4)$ are the vertices of which kind of triangle?",
  ["Equilateral", "Right-angled", "Isosceles but not equilateral", "Scalene"], r"Each side has length $\sqrt2$, so the triangle is equilateral.",
  only(len(set(_s)) == 1, _s[0] + _s[1] == _s[2], len(set(_s)) == 2, len(set(_s)) == 3))
# 12 Limits and Derivatives
q("11-12.4", 2, r"What is $\displaystyle\lim_{x\to0}\frac{1-\cos4x}{x\sin2x}$?",
  ["4", "2", "8", "1"], r"$1-\cos4x=2\sin^22x$, so the expression is $\dfrac{2\sin2x}{x}\to2\times2=4$.",
  num(limit(lambda x: (1 - cos(4 * x)) / (x * sin(2 * x))), 4, 2, 8, 1))
q("11-12.3", 1, r"What is $\displaystyle\lim_{x\to2}\frac{x^3-8}{x^2-4}$?",
  ["3", "2", "6", "12"], r"Cancel $x-2$: $\dfrac{x^2+2x+4}{x+2}\to\dfrac{12}4=3$.", num(limit(lambda x: (x ** 3 - 8) / (x * x - 4), 2), 3, 2, 6, 12))
q("11-12.5", 1, r"If $f(x)=\dfrac{x^2+1}{x-1}$, what is $f'(2)$?",
  ["$-1$", "$1$", "$4$", "$9$"], r"$f'(x)=\dfrac{2x(x-1)-(x^2+1)}{(x-1)^2}$, so $f'(2)=\dfrac{4-5}1=-1$.", num(diff(lambda x: (x * x + 1) / (x - 1), 2), -1, 1, 4, 9))
q("11-12.6", 2, r"What is $\displaystyle\lim_{x\to0}\frac{e^{3x}-1}{\log_e(1+2x)}$?",
  [r"$\dfrac32$", r"$\dfrac23$", "$6$", "$1$"], r"Divide top and bottom by $x$: $\dfrac{e^{3x}-1}{x}\to3$ and $\dfrac{\log_e(1+2x)}{x}\to2$. The limit is $\dfrac32$.",
  num(limit(lambda x: (e ** (3 * x) - 1) / log(1 + 2 * x)), 3 / 2, 2 / 3, 6, 1))
# 13 Statistics
def _var(xs):
    m = F(sum(xs), len(xs))
    return sum((x - m) ** 2 for x in xs) / len(xs)
q("11-13.5", 1, "What is the variance of 2, 4, 6, 8, 10?",
  ["$8$", "$10$", r"$2\sqrt2$", "$6$"], r"The mean is 6. The squared deviations are 16, 4, 0, 4, 16, and $\dfrac{40}5=8$.", num(_var([2, 4, 6, 8, 10]), 8, 10, 2 * sqrt(2), 6))
q("11-13.5", 1, r"The variance of $x_1,x_2,\ldots,x_n$ is 5. What is the variance of $3x_1-2,\,3x_2-2,\ldots,3x_n-2$?",
  ["45", "15", "43", "13"], r"Subtracting a constant does not change the variance. Multiplying by 3 multiplies it by $3^2$: $9\times5=45$.",
  num(5 * _var([3 * x - 2 for x in (1, 4, 6, 9)]) / _var([1, 4, 6, 9]), 45, 15, 43, 13))
q("11-13.4", 1, "What is the mean deviation about the median of 4, 7, 1, 9, 14?",
  ["3.6", "7", "4.5", "3.2"], r"In order: 1, 4, 7, 9, 14, so the median is 7. The deviations are 6, 3, 0, 2, 7, and $\dfrac{18}5=3.6$.",
  num(sum(abs(x - sorted([4, 7, 1, 9, 14])[2]) for x in (4, 7, 1, 9, 14)) / 5, 3.6, 7, 4.5, 3.2))
q("11-13.5", 2, r"The variance of the first $n$ natural numbers is 10. What is $n$?",
  ["11", "10", "12", "21"], r"The variance is $\dfrac{n^2-1}{12}$. So $n^2=121$ and $n=11$.", num(next(n for n in range(2, 60) if _var(list(range(1, n + 1))) == 10), 11, 10, 12, 21))
# 14 Probability
q("11-14.2", 1, "Two fair dice are thrown. What is the probability that the sum is a prime number?",
  [r"$\dfrac5{12}$", r"$\dfrac12$", r"$\dfrac7{18}$", r"$\dfrac49$"], r"The prime sums 2, 3, 5, 7, 11 occur in $1+2+4+6+2=15$ ways out of 36, so the probability is $\dfrac{15}{36}=\dfrac5{12}$.",
  num(chance(DICE, lambda d: sum(d) in (2, 3, 5, 7, 11)), 5 / 12, 1 / 2, 7 / 18, 4 / 9))
q("11-14.2", 1, r"$P(A)=0.5$, $P(B)=0.4$ and $P(A\cap B)=0.2$. What is the probability that neither $A$ nor $B$ occurs?",
  ["0.3", "0.7", "0.1", "0.2"], r"$P(A\cup B)=0.5+0.4-0.2=0.7$, so the probability of neither is $0.3$.",
  num(chance(range(10), lambda i: i not in range(5) and i not in range(3, 7)), .3, .7, .1, .2))
q("11-14.2", 2, "Three balls are drawn together from a bag of 5 red and 4 blue balls. What is the probability that at least one is blue?",
  [r"$\dfrac{37}{42}$", r"$\dfrac5{42}$", r"$\dfrac5{14}$", r"$\dfrac{20}{21}$"], r"$P(\text{all red})=\dfrac{\binom53}{\binom93}=\dfrac{10}{84}=\dfrac5{42}$. So $1-\dfrac5{42}=\dfrac{37}{42}$.",
  num(chance(list(combinations("RRRRRBBBB", 3)), lambda c: "B" in c), 37 / 42, 5 / 42, 5 / 14, 20 / 21))
q("11-14.2", 2, "The digits 1, 2, 3, 4, 5 are arranged at random to form a 5-digit number. What is the probability that it is divisible by 4?",
  [r"$\dfrac15$", r"$\dfrac14$", r"$\dfrac25$", r"$\dfrac1{10}$"], r"The last two digits must be 12, 24, 32 or 52. That is 4 of the $5\times4=20$ equally likely endings, so $\dfrac15$.",
  num(chance(list(permutations(range(1, 6))), lambda p: (10 * p[3] + p[4]) % 4 == 0), 1 / 5, 1 / 4, 2 / 5, 1 / 10))

# ---------------------------------------------------------------- Class 12
# 1 Relations and Functions
_grid = [i / 2 for i in range(-6, 7)]
_R = lambda a, b: abs(a - b) <= 1
_ref, _sym = all(_R(a, a) for a in _grid), all(_R(b, a) for a in _grid for b in _grid if _R(a, b))
_tra = all(_R(a, c) for a in _grid for b in _grid for c in _grid if _R(a, b) and _R(b, c))
q("12-01.2", 2, r"A relation $R$ on $\mathbb{R}$ is defined by $a\,R\,b$ if $|a-b|\le1$. Which statement is true?",
  ["$R$ is reflexive and symmetric but not transitive", "$R$ is an equivalence relation", "$R$ is reflexive and transitive but not symmetric", "$R$ is symmetric and transitive but not reflexive"],
  r"$|a-a|=0\le1$, and $|a-b|=|b-a|$, so it is reflexive and symmetric. But $0\,R\,1$ and $1\,R\,2$ while $|0-2|=2>1$, so it is not transitive.",
  only(_ref and _sym and not _tra, _ref and _sym and _tra, _ref and _tra and not _sym, _sym and _tra and not _ref))
q("12-01.3", 3, r"How many onto functions are there from $\{1,2,3,4\}$ to $\{a,b,c\}$?",
  ["36", "81", "24", "64"], r"Two elements must share an image. Choose that pair in $\binom42=6$ ways, then assign the 3 groups to $a,b,c$ in $3!=6$ ways: 36.",
  num(sum(1 for f in product("abc", repeat=4) if len(set(f)) == 3), 36, 81, 24, 64))
_f = lambda x: F(3 * x + 2) / F(5 * x - 3)
q("12-01.4", 2, r"If $f(x)=\dfrac{3x+2}{5x-3}$, what is $f(f(7))$?",
  ["$7$", r"$\dfrac{23}{32}$", r"$\dfrac17$", "$-7$"], r"$f(f(x))=\dfrac{3(3x+2)+2(5x-3)}{5(3x+2)-3(5x-3)}=\dfrac{19x}{19}=x$, so $f(f(7))=7$.", num(_f(_f(F(7))), 7, 23 / 32, 1 / 7, -7))
q("12-01.4", 2, r"The function $f:[-2,\infty)\to[k,\infty)$ given by $f(x)=x^2+4x+7$ is invertible. What is $k$?",
  ["3", "7", "0", "$-2$"], r"$f(x)=(x+2)^2+3$ increases from 3 on $[-2,\infty)$, so its range is $[3,\infty)$. It is onto only if $k=3$.",
  num(min(x * x + 4 * x + 7 for x in (i / 100 - 2 for i in range(1000))), 3, 7, 0, -2))
# 2 Inverse Trigonometric Functions
q("12-02.2", 1, r"What is the principal value of $\sin^{-1}\left(\sin\dfrac{2\pi}3\right)$?",
  [r"$\dfrac\pi3$", r"$\dfrac{2\pi}3$", r"$-\dfrac\pi3$", r"$\dfrac{4\pi}3$"], r"The principal range is $\left[-\dfrac\pi2,\dfrac\pi2\right]$, which does not contain $\dfrac{2\pi}3$. Since $\sin\dfrac{2\pi}3=\sin\dfrac\pi3$, the value is $\dfrac\pi3$.",
  num(asin(sin(2 * pi / 3)), pi / 3, 2 * pi / 3, -pi / 3, 4 * pi / 3))
q("12-02.3", 1, r"What is the value of $\tan^{-1}\dfrac12+\tan^{-1}\dfrac13$?",
  [r"$\dfrac\pi4$", r"$\dfrac\pi2$", r"$\dfrac\pi3$", r"$\dfrac\pi6$"], r"$\tan$ of the sum is $\dfrac{\frac12+\frac13}{1-\frac16}=\dfrac{5/6}{5/6}=1$. Both angles are acute with sum below $\dfrac\pi2$, so it is $\dfrac\pi4$.",
  num(atan(1 / 2) + atan(1 / 3), pi / 4, pi / 2, pi / 3, pi / 6))
q("12-02.3", 2, r"What is the value of $\cos\left(2\sin^{-1}\dfrac13\right)$?",
  [r"$\dfrac79$", r"$\dfrac19$", r"$\dfrac89$", r"$-\dfrac79$"], r"With $\sin\theta=\dfrac13$, $\cos2\theta=1-2\sin^2\theta=1-\dfrac29=\dfrac79$.", num(cos(2 * asin(1 / 3)), 7 / 9, 1 / 9, 8 / 9, -7 / 9))
q("12-02.2", 1, r"What is the domain of $\cos^{-1}(2x-3)$?",
  ["$[1,2]$", "$[-1,1]$", r"$[0,\pi]$", "$[-5,-1]$"], r"$-1\le2x-3\le1$ gives $2\le2x\le4$, so $1\le x\le2$.",
  region(lambda x: -1 <= 2 * x - 3 <= 1, lambda x: 1 <= x <= 2, lambda x: -1 <= x <= 1, lambda x: 0 <= x <= pi, lambda x: -5 <= x <= -1))
# 3 Matrices
_m = [[1, 1], [0, 1]]
_p = [[1, 0], [0, 1]]
for _ in range(50):
    _p = mul(_p, _m)
q("12-03.4", 2, r"Let $A=\begin{bmatrix}1&1\\0&1\end{bmatrix}$. What is the sum of all the entries of $A^{50}$?",
  ["52", "51", "50", "100"], r"$A^n=\begin{bmatrix}1&n\\0&1\end{bmatrix}$, so the sum for $n=50$ is $1+50+0+1=52$.", num(sum(map(sum, _p)), 52, 51, 50, 100))
q("12-03.6", 1, r"How many symmetric $2\times2$ matrices have every entry equal to 0 or 1?",
  ["8", "16", "4", "12"], r"The two diagonal entries are free and the two off-diagonal entries are equal, so there are 3 free choices: $2^3=8$.",
  num(sum(1 for a, b, c, d in product([0, 1], repeat=4) if b == c), 8, 16, 4, 12))
_id = [[1, 0], [0, 1]]
_lin = lambda a, s, b, t: [[s * x + t * y for x, y in zip(r, u)] for r, u in zip(a, b)]
_idem = [[[1, 0], [0, 0]], [[2, -2], [1, -1]]]
_val = lambda A: (lambda B: _lin(mul(mul(B, B), B), 1, A, -7))(_lin(_id, 1, A, 1))
q("12-03.4", 2, r"$A$ is a square matrix with $A^2=A$. What is $(I+A)^3-7A$?",
  ["$I$", "$A$", "$I-A$", "$3A$"], r"$(I+A)^3=I+3A+3A^2+A^3=I+7A$, because $A^2=A^3=A$. Subtracting $7A$ leaves $I$.",
  only(all(_val(A) == _id for A in _idem), all(_val(A) == A for A in _idem), all(_val(A) == _lin(_id, 1, A, -1) for A in _idem), all(_val(A) == _lin(A, 3, A, 0) for A in _idem)))
_v = lambda a, b: rf"$\begin{{bmatrix}}{a}\\{b}\end{{bmatrix}}$"
_sol = lambda a, b: mul([[2, 1], [5, 3]], [[a], [b]]) == [[1], [4]]
q("12-03.7", 1, r"If $\begin{bmatrix}2&1\\5&3\end{bmatrix}X=\begin{bmatrix}1\\4\end{bmatrix}$, what is $X$?",
  [_v(-1, 3), _v(1, -3), _v(3, -1), _v(7, -13)], r"The determinant is 1, so the inverse is $\begin{bmatrix}3&-1\\-5&2\end{bmatrix}$ and $X=\begin{bmatrix}3-4\\-5+8\end{bmatrix}=\begin{bmatrix}-1\\3\end{bmatrix}$.",
  only(_sol(-1, 3), _sol(1, -3), _sol(3, -1), _sol(7, -13)))
# 4 Determinants
_A = [[2, 1, 0], [0, 2, 5], [0, 0, 1]]
_minor = lambda m, i, j: [r[:j] + r[j + 1:] for k, r in enumerate(m) if k != i]
q("12-04.5", 1, r"$A$ is a $3\times3$ matrix with $|A|=4$. What is $|\operatorname{adj}A|$?",
  ["16", "4", "64", "12"], r"For an $n\times n$ matrix, $|\operatorname{adj}A|=|A|^{n-1}$. Here that is $4^2=16$.",
  num(det([[(-1) ** (i + j) * det(_minor(_A, j, i)) for j in range(3)] for i in range(3)]), 16, 4, 64, 12))
_ar = lambda k: abs(det([[k, 0, 1], [4, 0, 1], [0, 2, 1]])) / 2 == 4
q("12-04.3", 1, r"The triangle with vertices $(k,0)$, $(4,0)$ and $(0,2)$ has area 4. What are the possible values of $k$?",
  ["0 or 8", "0 or 4", "$-4$ or 4", "4 or 8"], r"$\dfrac12\times|4-k|\times2=4$, so $|4-k|=4$ and $k=0$ or $8$.", only(_ar(0) and _ar(8), _ar(0) and _ar(4), _ar(-4) and _ar(4), _ar(4) and _ar(8)))
q("12-04.6", 2, r"For which value of $\lambda$ does the system $x+y+z=6$, $x+2y+3z=14$, $x+4y+\lambda z=30$ not have a unique solution?",
  ["7", "3", "5", "9"], r"The determinant of coefficients is $1(2\lambda-12)-1(\lambda-3)+1(4-2)=\lambda-7$. The solution is not unique when it is 0, at $\lambda=7$.",
  num(next(k for k in range(50) if det([[1, 1, 1], [1, 2, 3], [1, 4, k]]) == 0), 7, 3, 5, 9))
q("12-04.5", 2, r"$A$ is a $3\times3$ matrix with $|A|=-2$. What is $|3A^{-1}|$?",
  [r"$-\dfrac{27}2$", r"$-\dfrac32$", "$-54$", r"$\dfrac{27}2$"], r"$|3A^{-1}|=3^3|A^{-1}|=\dfrac{27}{|A|}=-\dfrac{27}2$.", num(det([[F(-3, 2), 0, 0], [0, 3, 0], [0, 0, 3]]), -27 / 2, -3 / 2, -54, 27 / 2))
_d = [(det([[1, a, b + c], [1, b, c + a], [1, c, a + b]]), a + b + c, (a + b + c) ** 2, a * b * c) for a, b, c in ((2, 3, 5), (1, 4, 6))]
q("12-04.2", 2, r"What is the value of $\begin{vmatrix}1&a&b+c\\1&b&c+a\\1&c&a+b\end{vmatrix}$?",
  ["$0$", "$a+b+c$", "$(a+b+c)^2$", "$abc$"], r"Add column 2 to column 3. Every entry of column 3 becomes $a+b+c$, which is a multiple of column 1, so the determinant is 0.",
  only(all(d[0] == 0 for d in _d), *(all(d[0] == d[k] for d in _d) for k in (1, 2, 3))), "Properties of determinants")
# 5 Continuity and Differentiability
_c = lambda k: isclose(limit(lambda x: (1 - cos(k * x)) / x ** 2), 8, rel_tol=1e-4)
q("12-05.2", 2, r"$f(x)=\dfrac{1-\cos kx}{x^2}$ for $x\ne0$ and $f(0)=8$. For which values of $k$ is $f$ continuous at 0?",
  [r"$\pm4$", r"$\pm2$", r"$\pm8$", r"$\pm16$"], r"$\dfrac{1-\cos kx}{x^2}\to\dfrac{k^2}2$. Setting $\dfrac{k^2}2=8$ gives $k=\pm4$.", only(*(_c(k) and _c(-k) for k in (4, 2, 8, 16))))
q("12-05.5", 2, r"If $y=x^x$ for $x>0$, what is $\dfrac{dy}{dx}$ at $x=e$?",
  ["$2e^e$", "$e^e$", "$e^{e+1}$", "$0$"], r"$\log y=x\log x$, so $\dfrac{dy}{dx}=x^x(1+\log x)$. At $x=e$ this is $2e^e$.", num(diff(lambda x: x ** x, e), 2 * e ** e, e ** e, e ** (e + 1), 0))
q("12-05.6", 1, r"If $x=a(\theta-\sin\theta)$ and $y=a(1-\cos\theta)$, what is $\dfrac{dy}{dx}$ at $\theta=\dfrac\pi2$?",
  ["$1$", "$0$", "$-1$", r"$\sqrt2$"], r"$\dfrac{dy}{dx}=\dfrac{a\sin\theta}{a(1-\cos\theta)}=\dfrac1{1-0}=1$.", num(diff(lambda t: 1 - cos(t), pi / 2) / diff(lambda t: t - sin(t), pi / 2), 1, 0, -1, sqrt(2)))
_h = lambda x: abs(x - 1) + abs(x * x - 4)
q("12-05.3", 2, r"At how many points is $f(x)=|x-1|+|x^2-4|$ not differentiable?",
  ["3", "1", "2", "0"], r"$|x-1|$ has a corner at $x=1$, and $|x^2-4|$ has corners at $x=\pm2$, where $x^2-4$ changes sign with non-zero slope. These are 3 different points.",
  num(sum(1 for i in range(-100, 101) if abs((_h(i / 10 + 1e-6) - _h(i / 10)) - (_h(i / 10) - _h(i / 10 - 1e-6))) > 1e-7), 3, 1, 2, 0))
_y = lambda x: sin(log(x))
_l = 4 * diff2(_y, 2) + 2 * diff(_y, 2)
q("12-05.7", 2, r"If $y=\sin(\log x)$, what is $x^2\dfrac{d^2y}{dx^2}+x\dfrac{dy}{dx}$?",
  ["$-y$", "$y$", "$0$", "$xy$"], r"$xy'=\cos(\log x)$. Differentiating again, $xy''+y'=-\dfrac{\sin(\log x)}x$. Multiply by $x$: $x^2y''+xy'=-y$.", num(_l, -_y(2), _y(2), 0, 2 * _y(2)))
# 6 Application of Derivatives
_dec = lambda a, b: all(6 * x * x - 18 * x + 12 < 0 for x in (a + (b - a) * i / 50 for i in range(1, 50)))
q("12-06.3", 1, r"On which interval is $f(x)=2x^3-9x^2+12x+4$ decreasing?",
  ["$(1,2)$", "$(-1,1)$", "$(2,3)$", "$(0,2)$"], r"$f'(x)=6(x-1)(x-2)$, which is negative only for $1<x<2$.", only(_dec(1, 2), _dec(-1, 1), _dec(2, 3), _dec(0, 2)))
q("12-06.2", 1, r"The radius of a circle increases at $3\ \text{cm/s}$. How fast is its area increasing when the radius is $10\ \text{cm}$?",
  [r"$60\pi\ \text{cm}^2/\text{s}$", r"$30\pi\ \text{cm}^2/\text{s}$", r"$20\pi\ \text{cm}^2/\text{s}$", r"$6\pi\ \text{cm}^2/\text{s}$"], r"$\dfrac{dA}{dt}=2\pi r\dfrac{dr}{dt}=2\pi\times10\times3=60\pi$.",
  num(diff(lambda t: pi * (10 + 3 * t) ** 2, 0), 60 * pi, 30 * pi, 20 * pi, 6 * pi))
q("12-06.4", 2, r"Positive numbers $x$ and $y$ satisfy $x+y=15$. What is the maximum value of $x^2y$?",
  ["500", "250", "432", "1000"], r"$P=x^2(15-x)$ and $P'=30x-3x^2=0$ gives $x=10$, $y=5$. $P=100\times5=500$, and $P''=30-6x<0$ there.",
  num(max((i / 100) ** 2 * (15 - i / 100) for i in range(1500)), 500, 250, 432, 1000))
_n = lambda a, b, c: a + b == c and a * 1 + b * 2 == 0
q("12-06.1", 1, r"What is the equation of the normal to the curve $y=x^2$ at $(1,1)$?",
  ["$x+2y=3$", "$2x-y=1$", "$x-2y=-1$", "$2x+y=3$"], r"The tangent has slope $2x=2$, so the normal has slope $-\dfrac12$: $y-1=-\dfrac12(x-1)$, which is $x+2y=3$.",
  only(*(a + b == c and -a / b * diff(lambda x: x * x, 1) < 0 and isclose(-a / b * diff(lambda x: x * x, 1), -1, rel_tol=1e-6) for a, b, c in ((1, 2, 3), (2, -1, 1), (1, -2, -1), (2, 1, 3)))), "Tangents and normals")
# 7 Integrals
q("12-07.10", 2, r"What is the value of $\displaystyle\int_0^{\pi/2}\frac{\sin^3x}{\sin^3x+\cos^3x}\,dx$?",
  [r"$\dfrac{\pi}{4}$", r"$\dfrac{\pi}{2}$", "$0$", "$1$"], r"Call the integral $I$. Replacing $x$ with $\tfrac{\pi}{2}-x$ gives $I=\displaystyle\int_0^{\pi/2}\frac{\cos^3x}{\sin^3x+\cos^3x}\,dx$. Adding the two, $2I=\tfrac{\pi}{2}$, so $I=\tfrac{\pi}{4}$.",
  num(integral(lambda x: sin(x) ** 3 / (sin(x) ** 3 + cos(x) ** 3), 0, pi / 2), pi / 4, pi / 2, 0, 1))
q("12-07.6", 1, r"What is $\displaystyle\int_0^1xe^x\,dx$?",
  ["$1$", "$e$", "$e-1$", r"$\dfrac1e$"], r"By parts, $\displaystyle\int xe^x\,dx=(x-1)e^x$. From 0 to 1 this is $0-(-1)=1$.", num(integral(lambda x: x * e ** x, 0, 1), 1, e, e - 1, 1 / e))
q("12-07.5", 1, r"What is $\displaystyle\int_1^2\frac{dx}{x(x+1)}$?",
  [r"$\log_e\dfrac43$", r"$\log_e\dfrac32$", r"$\log_e\dfrac34$", r"$\log_e3$"], r"$\dfrac1{x(x+1)}=\dfrac1x-\dfrac1{x+1}$, so the integral is $\left[\log_e\dfrac x{x+1}\right]_1^2=\log_e\dfrac23-\log_e\dfrac12=\log_e\dfrac43$.",
  num(integral(lambda x: 1 / (x * (x + 1)), 1, 2), log(4 / 3), log(3 / 2), log(3 / 4), log(3)))
q("12-07.10", 1, r"What is $\displaystyle\int_0^3|x-1|\,dx$?",
  [r"$\dfrac52$", r"$\dfrac32$", "$2$", r"$\dfrac92$"], r"Split at $x=1$. The two triangles have areas $\dfrac12$ and $2$, giving $\dfrac52$.", num(integral(lambda x: abs(x - 1), 0, 3), 5 / 2, 3 / 2, 2, 9 / 2))
q("12-07.4", 2, r"What is $\displaystyle\int_{-1}^1\frac{dx}{x^2+2x+5}$?",
  [r"$\dfrac\pi8$", r"$\dfrac\pi4$", r"$\dfrac\pi2$", r"$\dfrac\pi{16}$"], r"$x^2+2x+5=(x+1)^2+2^2$, so the integral is $\dfrac12\left[\tan^{-1}\dfrac{x+1}2\right]_{-1}^1=\dfrac12\cdot\dfrac\pi4=\dfrac\pi8$.",
  num(integral(lambda x: 1 / (x * x + 2 * x + 5), -1, 1), pi / 8, pi / 4, pi / 2, pi / 16))
# 8 Application of Integrals
q("12-08.2", 2, r"What is the area bounded by the parabola $y^2=4x$ and the line $x=3$?",
  [r"$8\sqrt3$", r"$4\sqrt3$", r"$16\sqrt3$", r"$6\sqrt3$"], r"By symmetry, the area is $2\displaystyle\int_0^32\sqrt x\,dx=4\cdot\dfrac23\cdot3\sqrt3=8\sqrt3$.",
  num(integral(lambda y: 3 - y * y / 4, -2 * sqrt(3), 2 * sqrt(3)), 8 * sqrt(3), 4 * sqrt(3), 16 * sqrt(3), 6 * sqrt(3)))
q("12-08.2", 1, r"What is the area enclosed by the ellipse $\dfrac{x^2}{16}+\dfrac{y^2}9=1$?",
  [r"$12\pi$", r"$7\pi$", r"$144\pi$", r"$24\pi$"], r"The area is $\pi ab=\pi\times4\times3=12\pi$.",
  num(integral(lambda t: 4 * sin(t) * 3 * sin(t), 0, 2 * pi), 12 * pi, 7 * pi, 144 * pi, 24 * pi))
q("12-08.2", 2, r"What is the area of the region between the curves $y=x^2$ and $y=x$?",
  [r"$\dfrac16$", r"$\dfrac13$", r"$\dfrac12$", r"$\dfrac14$"], r"They meet at $x=0$ and $x=1$, with $x\ge x^2$ in between: $\displaystyle\int_0^1(x-x^2)\,dx=\dfrac12-\dfrac13=\dfrac16$.",
  num(integral(lambda x: abs(x - x * x), 0, 1), 1 / 6, 1 / 3, 1 / 2, 1 / 4), "Area of the region between two curves")
q("12-08.2", 2, r"What is the total area between the curve $y=\cos x$ and the x-axis from $x=0$ to $x=2\pi$?",
  ["4", "0", "2", "1"], r"Area counts parts below the axis as positive: $\displaystyle\int_0^{2\pi}|\cos x|\,dx=1+2+1=4$. The plain integral is 0 because the parts cancel.", num(integral(lambda x: abs(cos(x)), 0, 2 * pi), 4, 0, 2, 1))
# 9 Differential Equations
q("12-09.2", 1, r"What is the sum of the order and the degree of $\left(\dfrac{d^2y}{dx^2}\right)^3+\left(\dfrac{dy}{dx}\right)^4+y=0$?",
  ["5", "6", "7", "4"], r"The highest derivative is the second, so the order is 2. Its power is 3, so the degree is 3. The sum is 5.",
  num(sum(max({2: 3, 1: 4}.items())), 5, 6, 7, 4))
def _ode(f, x, y, end, n=2000):
    s = (end - x) / n
    for _ in range(n):
        a = f(x, y); b = f(x + s / 2, y + s * a / 2); c = f(x + s / 2, y + s * b / 2); d = f(x + s, y + s * c)
        x, y = x + s, y + s * (a + 2 * b + 2 * c + d) / 6
    return y
q("12-09.4", 1, r"If $\dfrac{dy}{dx}=2xy$ and $y(0)=3$, what is $y(1)$?",
  ["$3e$", "$e^3$", "$3+e$", "$6$"], r"Separating variables, $\log y=x^2+c$, so $y=3e^{x^2}$ and $y(1)=3e$.", num(_ode(lambda x, y: 2 * x * y, 0, 3, 1), 3 * e, e ** 3, 3 + e, 6))
_if = lambda m: all(isclose(diff(m, x) / m(x), 2 / x, rel_tol=1e-6) for x in (1.5, 2, 3))
q("12-09.4", 1, r"What is an integrating factor of $x\dfrac{dy}{dx}+2y=x^2$ for $x>0$?",
  ["$x^2$", "$x$", "$e^{2x}$", r"$2\log x$"], r"Divide by $x$: $\dfrac{dy}{dx}+\dfrac2xy=x$. The integrating factor is $e^{\int 2/x\,dx}=e^{2\log x}=x^2$.",
  only(_if(lambda x: x * x), _if(lambda x: x), _if(lambda x: e ** (2 * x)), _if(lambda x: 2 * log(x))))
_w = lambda x: 2 * cos(x) + 5 * sin(x)
q("12-09.2", 1, r"Which differential equation has the general solution $y=a\cos x+b\sin x$?",
  [r"$\dfrac{d^2y}{dx^2}+y=0$", r"$\dfrac{d^2y}{dx^2}-y=0$", r"$\dfrac{d^2y}{dx^2}+\dfrac{dy}{dx}=0$", r"$\dfrac{dy}{dx}+y=0$"],
  r"Differentiate twice: $y''=-a\cos x-b\sin x=-y$, so $y''+y=0$. Two constants need a second-order equation.",
  only(*(abs(v) < 1e-5 for v in (diff2(_w, 1) + _w(1), diff2(_w, 1) - _w(1), diff2(_w, 1) + diff(_w, 1), diff(_w, 1) + _w(1)))), "Formation of a differential equation")
q("12-09.4", 2, r"If $\dfrac{dy}{dx}=\dfrac{x+y}x$ and $y(1)=0$, what is $y(e)$?",
  ["$e$", "$1$", "$e^2$", "$0$"], r"Put $y=vx$: $v+x\dfrac{dv}{dx}=1+v$, so $v=\log x+c$. $y(1)=0$ gives $c=0$, so $y=x\log x$ and $y(e)=e$.", num(_ode(lambda x, y: (x + y) / x, 1, 0, e), e, 1, e * e, 0))
# 10 Vector Algebra
q("12-10.6", 1, r"If $|\vec a|=3$, $|\vec b|=4$ and $|\vec a+\vec b|=5$, what is $|\vec a-\vec b|$?",
  ["$5$", "$7$", "$1$", r"$\sqrt7$"], r"$|\vec a+\vec b|^2+|\vec a-\vec b|^2=2(9+16)=50$, so $|\vec a-\vec b|^2=25$.", num(norm((3, -4, 0)) if norm((3, 4, 0)) == 5 else 0, 5, 7, 1, sqrt(7)))
q("12-10.6", 2, r"What is the area of the triangle with vertices $(1,0,0)$, $(0,1,0)$ and $(0,0,1)$?",
  [r"$\dfrac{\sqrt3}2$", r"$\sqrt3$", r"$\dfrac12$", r"$\dfrac{\sqrt3}4$"], r"$\overrightarrow{AB}\times\overrightarrow{AC}=(-1,1,0)\times(-1,0,1)=(1,1,1)$. Half its magnitude is $\dfrac{\sqrt3}2$.",
  num(norm(cross((-1, 1, 0), (-1, 0, 1))) / 2, sqrt(3) / 2, sqrt(3), 1 / 2, sqrt(3) / 4))
q("12-10.6", 1, r"What is the projection of $4\hat i+2\hat j-\hat k$ on $2\hat i+2\hat j+\hat k$?",
  [r"$\dfrac{11}3$", r"$\dfrac{11}9$", "$11$", r"$\dfrac{11}{\sqrt{21}}$"], r"$\dfrac{\vec a\cdot\vec b}{|\vec b|}=\dfrac{8+4-1}{3}=\dfrac{11}3$.", num(dot((4, 2, -1), (2, 2, 1)) / norm((2, 2, 1)), 11 / 3, 11 / 9, 11, 11 / sqrt(21)))
_u = [(1, 0, 0), (-1 / 2, sqrt(3) / 2, 0), (-1 / 2, -sqrt(3) / 2, 0)]
q("12-10.6", 2, r"$\vec a,\vec b,\vec c$ are unit vectors with $\vec a+\vec b+\vec c=\vec0$. What is $\vec a\cdot\vec b+\vec b\cdot\vec c+\vec c\cdot\vec a$?",
  [r"$-\dfrac32$", r"$\dfrac32$", "$0$", "$-1$"], r"$|\vec a+\vec b+\vec c|^2=3+2(\vec a\cdot\vec b+\vec b\cdot\vec c+\vec c\cdot\vec a)=0$, so the sum is $-\dfrac32$.", num(sum(dot(a, b) for a, b in combinations(_u, 2)), -3 / 2, 3 / 2, 0, -1))
# 11 Three Dimensional Geometry
q("12-11.2", 1, r"A line makes angles $60^\circ$ and $45^\circ$ with the positive x- and y-axes, and an acute angle with the positive z-axis. What is that angle?",
  [r"$60^\circ$", r"$45^\circ$", r"$30^\circ$", r"$75^\circ$"], r"$\cos^2\gamma=1-\dfrac14-\dfrac12=\dfrac14$, so $\cos\gamma=\dfrac12$ and $\gamma=60^\circ$.", num(degrees(acos(sqrt(1 - cos(pi / 3) ** 2 - cos(pi / 4) ** 2))), 60, 45, 30, 75))
q("12-11.4", 1, r"What is the angle between two lines with direction ratios $1,1,0$ and $0,1,1$?",
  [r"$60^\circ$", r"$45^\circ$", r"$90^\circ$", r"$30^\circ$"], r"$\cos\theta=\dfrac{0+1+0}{\sqrt2\sqrt2}=\dfrac12$, so $\theta=60^\circ$.", num(degrees(acos(dot((1, 1, 0), (0, 1, 1)) / 2)), 60, 45, 90, 30))
q("12-11.5", 2, r"What is the shortest distance between the x-axis and the line $\vec r=(\hat j+2\hat k)+\mu(\hat j+\hat k)$?",
  [r"$\dfrac1{\sqrt2}$", "$1$", r"$\sqrt5$", r"$\sqrt2$"], r"$\vec b_1\times\vec b_2=\hat i\times(\hat j+\hat k)=-\hat j+\hat k$. The distance is $\dfrac{|(\hat j+2\hat k)\cdot(-\hat j+\hat k)|}{\sqrt2}=\dfrac1{\sqrt2}$.",
  num(min(sqrt((1 + m / 1000) ** 2 + (2 + m / 1000) ** 2) for m in range(-5000, 5000)), 1 / sqrt(2), 1, sqrt(5), sqrt(2)))
q("12-11.1", 1, r"What is the distance of the point $(1,2,3)$ from the plane $2x-y+2z+3=0$?",
  ["3", "9", "1", "2"], r"$\dfrac{|2-2+6+3|}{\sqrt{4+1+4}}=\dfrac93=3$.", num(min(norm((x / 20 - 1, y / 20 - 2, (-3 - x / 10 + y / 20) / 2 - 3)) for x in range(-60, 61) for y in range(0, 121)), 3, 9, 1, 2), "Distance of a point from a plane")
# 12 Linear Programming
_pl = [(x / 4, y / 4) for x in range(60) for y in range(60)]
q("12-12.2", 2, r"What is the maximum of $Z=3x+2y$ subject to $x+2y\le8$, $3x+y\le9$, $x\ge0$, $y\ge0$?",
  ["12", "9", "8", "15"], r"The corner points are $(0,0)$, $(3,0)$, $(2,3)$ and $(0,4)$, where $Z=0,9,12,8$. The maximum is 12.",
  num(max(3 * x + 2 * y for x, y in _pl if x + 2 * y <= 8 and 3 * x + y <= 9), 12, 9, 8, 15))
_both = lambda p, r: 3 * p == p + r and 3 * p <= 3 * r
q("12-12.2", 2, r"A feasible region has corner points $(0,3)$, $(1,1)$ and $(3,0)$. For $p,q>0$, the minimum of $Z=px+qy$ occurs at both $(3,0)$ and $(1,1)$. Which condition holds?",
  [r"$p=\dfrac q2$", "$p=2q$", "$p=q$", "$p=3q$"], r"$Z$ is equal at both points: $3p=p+q$, so $q=2p$. At $(0,3)$, $Z=3q=6p$, which is larger, so this is a minimum.", only(_both(1, 2), _both(2, 1), _both(1, 1), _both(3, 1)))
_fe = [p for p in _pl if p[0] + p[1] <= 2 and p[0] + 3 * p[1] >= 12]
q("12-12.2", 1, r"What can be said about the maximum of $Z=x+y$ subject to $x+y\le2$, $x+3y\ge12$, $x\ge0$, $y\ge0$?",
  ["There is no feasible region, so no maximum", "The maximum is 2", "The maximum is 4", "The region is unbounded, so no maximum"],
  r"If $x+y\le2$ with $x,y\ge0$, then $x+3y\le3(x+y)\le6$, which contradicts $x+3y\ge12$. No point satisfies all the constraints.",
  only(not _fe, bool(_fe) and max(map(sum, _fe)) == 2, bool(_fe) and max(map(sum, _fe)) == 4, bool(_fe)))
_ln = [(1, 1, 6), (1, 0, 4), (0, 1, 4), (1, 0, 0), (0, 1, 0)]
_cor = set()
for (a, b, c), (d, f, g) in combinations(_ln, 2):
    if a * f - b * d:
        X, Y = F(c * f - b * g, a * f - b * d), F(a * g - c * d, a * f - b * d)
        if X >= 0 and Y >= 0 and X + Y <= 6 and X <= 4 and Y <= 4:
            _cor.add((X, Y))
q("12-12.2", 1, r"How many corner points does the region $x+y\le6$, $x\le4$, $y\le4$, $x\ge0$, $y\ge0$ have?",
  ["5", "4", "6", "3"], r"The corners are $(0,0)$, $(4,0)$, $(4,2)$, $(2,4)$ and $(0,4)$.", num(len(_cor), 5, 4, 6, 3))
# 13 Probability
_bags = [("I", c) for c in "RRRBB"] + [("II", c) for c in "RBBBB"]
q("12-13.5", 2, "Bag I has 3 red and 2 black balls. Bag II has 1 red and 4 black balls. A bag is chosen at random and a ball drawn from it is red. What is the probability that it came from Bag I?",
  [r"$\dfrac34$", r"$\dfrac35$", r"$\dfrac12$", r"$\dfrac25$"], r"By Bayes' theorem, $\dfrac{\frac12\cdot\frac35}{\frac12\cdot\frac35+\frac12\cdot\frac15}=\dfrac{3}{3+1}=\dfrac34$.",
  num(chance(_bags, lambda o: o[0] == "I", lambda o: o[1] == "R"), 3 / 4, 3 / 5, 1 / 2, 2 / 5))
q("12-13.4", 1, r"$A$ and $B$ are independent events with $P(A)=0.6$ and $P(B)=0.5$. What is $P(A\cup B)$?",
  ["0.8", "0.3", "0.9", "0.7"], r"$P(A\cap B)=0.6\times0.5=0.3$, so $P(A\cup B)=0.6+0.5-0.3=0.8$.", num(chance(list(product(range(10), repeat=2)), lambda o: o[0] < 6 or o[1] < 5), .8, .3, .9, .7))
q("12-13.2", 1, "Two dice are thrown. Given that the first shows an even number, what is the probability that the sum is 8?",
  [r"$\dfrac16$", r"$\dfrac5{36}$", r"$\dfrac1{12}$", r"$\dfrac13$"], r"There are 18 outcomes with an even first number. Of these, $(2,6)$, $(4,4)$ and $(6,2)$ have sum 8: $\dfrac3{18}=\dfrac16$.",
  num(chance(DICE, lambda d: sum(d) == 8, lambda d: d[0] % 2 == 0), 1 / 6, 5 / 36, 1 / 12, 1 / 3))
q("12-13.3", 1, "Two cards are drawn one after the other without replacement from a pack of 52. What is the probability that both are kings?",
  [r"$\dfrac1{221}$", r"$\dfrac1{169}$", r"$\dfrac1{13}$", r"$\dfrac4{663}$"], r"$\dfrac4{52}\times\dfrac3{51}=\dfrac1{13}\times\dfrac1{17}=\dfrac1{221}$.",
  num(chance(list(permutations(range(52), 2)), lambda c: max(c) < 4), 1 / 221, 1 / 169, 1 / 13, 4 / 663))
q("12-13.4", 2, r"Three students solve a problem independently with probabilities $\dfrac12$, $\dfrac13$ and $\dfrac14$. What is the probability that the problem is solved?",
  [r"$\dfrac34$", r"$\dfrac14$", r"$\dfrac1{24}$", r"$\dfrac{23}{24}$"], r"$P(\text{nobody solves it})=\dfrac12\cdot\dfrac23\cdot\dfrac34=\dfrac14$, so the answer is $\dfrac34$.",
  num(chance(list(product(range(2), range(3), range(4))), lambda o: 0 in o), 3 / 4, 1 / 4, 1 / 24, 23 / 24))
# ================================================================ Second set: variations of past papers, and more practice
# ---------------------------------------------------------------- Class 11
# 1 Sets
_people = ["TCM"] * 10 + ["TC"] * 20 + ["CM"] * 10 + ["TM"] * 15
for _k, _size in (("T", 60), ("C", 50), ("M", 40)):
    _people += [_k] * (_size - sum(_k in p for p in _people))
q("11-01.9", 2, "At a canteen, 60 students like tea, 50 like coffee and 40 like milk. 30 like tea and coffee, 20 like coffee and milk, 25 like tea and milk, and 10 like all three. How many students like exactly one of the three drinks?",
  ["30", "85", "45", "75"], r"The 10 who like all three are counted inside each pair. So tea only is $60-30-25+10=15$, coffee only is $50-30-20+10=10$, and milk only is $40-20-25+10=5$. The total is 30.",
  num(sum(len(p) == 1 for p in _people), 30, 85, 45, 75))
q("11-01.6", 3, r"In how many ways can we choose sets $A$ and $B$ so that $A\subseteq B\subseteq\{1,2,3,4\}$?",
  ["81", "256", "64", "16"], r"Each of the 4 elements has 3 possibilities: in both sets, in $B$ only, or in neither. It cannot be in $A$ only. So there are $3^4=81$ ways.",
  num(sum(1 for a in range(16) for b in range(16) if a & b == a), 81, 256, 64, 16))
_A = {1, frozenset({2, 3}), 4}
q("11-01.6", 2, r"Let $A=\{1,\{2,3\},4\}$. Which statement is TRUE?",
  [r"$\{\{2,3\}\}\subset A$", r"$\{2,3\}\subset A$", r"$2\in A$", r"$\{1,4\}\in A$"],
  r"$A$ has three elements: $1$, $\{2,3\}$ and $4$. The set $\{2,3\}$ is itself an element, so a set containing just that element is a subset of $A$. The numbers 2 and 3 are not elements of $A$. $\{1,4\}$ is a subset, not an element.",
  only({frozenset({2, 3})} < _A, {2, 3} < _A, 2 in _A, frozenset({1, 4}) in _A))
# 2 Relations and Functions
q("11-02.4", 3, r"Let $[t]$ denote the greatest integer less than or equal to $t$. How many positive integers $n$ satisfy $\left[\dfrac n2\right]=\left[\dfrac n3\right]+1$?",
  ["6", "5", "4", "7"], r"The gap between $\dfrac n2$ and $\dfrac n3$ is $\dfrac n6$, so $n$ must be small. Checking one by one, the difference $\left[\frac n2\right]-\left[\frac n3\right]$ is 1 for $n=2,4,5,6,7,9$. It is 2 for $n=8,10,11$, and from $n=10$ on it is always at least 2.",
  num(sum(1 for n in range(1, 2000) if n // 2 == n // 3 + 1), 6, 5, 4, 7), covers="2020-8")
_f = lambda x: x / (1 + x * x)
q("11-02.4", 2, r"What is the range of $f(x)=\dfrac{x}{1+x^2}$, $x\in\mathbb{R}$?",
  [r"$\left[-\dfrac12,\dfrac12\right]$", r"$[-1,1]$", r"$\left(-\dfrac12,\dfrac12\right)$", r"$\mathbb{R}$"],
  r"Put $y=\dfrac x{1+x^2}$. Then $yx^2-x+y=0$ needs a real $x$, so $1-4y^2\ge0$ and $-\dfrac12\le y\le\dfrac12$. Both ends are reached, at $x=\pm1$.",
  (lambda hi, lo: only(hi == .5 and lo == -.5, hi == 1, hi < .5, hi > 10))(max(_f(i / 100) for i in range(-9999, 9999)), min(_f(i / 100) for i in range(-9999, 9999))))
def _ok(x):
    try:
        return ((9 - x * x) ** .5 / (x // 1 - 1)).imag == 0
    except ZeroDivisionError:
        return False
q("11-02.4", 3, r"Let $[x]$ denote the greatest integer less than or equal to $x$. What is the domain of the real function $f(x)=\dfrac{\sqrt{9-x^2}}{[x]-1}$?",
  [r"$[-3,1)\cup[2,3]$", r"$[-3,3]-\{1\}$", r"$[-3,1)\cup(2,3]$", r"$[2,3]$"],
  r"The square root needs $-3\le x\le3$. The denominator is 0 when $[x]=1$, which happens for every $x$ with $1\le x<2$, not only at $x=1$. Removing these leaves $[-3,1)\cup[2,3]$.",
  region(_ok, lambda x: -3 <= x < 1 or 2 <= x <= 3, lambda x: -3 <= x <= 3 and x != 1, lambda x: -3 <= x < 1 or 2 < x <= 3, lambda x: 2 <= x <= 3))
# 3 Trigonometric Functions
_lat = [(a, b) for a in range(-14, 15) for b in range(-14, 15)]
_same = lambda p: isclose(cos(p[0] * pi / 6), cos(p[1] * pi / 6), abs_tol=1e-9)
_radii = {a * a + b * b for a, b in _lat if _same((a, b))}
q("11-03.4", 3, r"What does the set of all points $(x,y)$ with $\cos x=\cos y$ look like?",
  ["Infinitely many straight lines, in two perpendicular directions", "Just the two lines $y=x$ and $y=-x$", "Infinitely many straight lines, all parallel to $y=x$", "Infinitely many circles with centre at the origin"],
  r"$\cos x=\cos y$ exactly when $x=2n\pi+y$ or $x=2n\pi-y$ for some integer $n$. These are the lines $x-y=2n\pi$ (slope 1) and $x+y=2n\pi$ (slope $-1$), one of each for every integer $n$.",
  region(_same, lambda p: (p[0] - p[1]) % 12 == 0 or (p[0] + p[1]) % 12 == 0, lambda p: abs(p[0]) == abs(p[1]), lambda p: (p[0] - p[1]) % 12 == 0,
         lambda p: p[0] ** 2 + p[1] ** 2 in _radii, points=_lat), "Trigonometric equations", covers="2020-1")
q("11-03.4", 3, r"What is the maximum value of $\sin^2x+3\cos x$ for real $x$?",
  ["$3$", r"$\dfrac{13}4$", "$4$", "$1$"],
  r"With $c=\cos x$, the expression is $1+3c-c^2$. As a quadratic in $c$ it peaks at $c=\dfrac32$, which $\cos x$ can never reach. On $-1\le c\le1$ it keeps increasing, so the maximum is at $c=1$: $1+3-1=3$.",
  num(max(sin(i / 1000) ** 2 + 3 * cos(i / 1000) for i in range(6300)), 3, 13 / 4, 4, 1), covers="2021-1")
q("11-03.4", 3, r"A straight ramp starts at $O$ on level ground and ends at $B$, which is 12 m horizontally from $O$ and 5 m above the ground. A pole $BC$ of length 2 m is fixed at $B$ on the upper side of the ramp, perpendicular to the ramp. How high is $C$ above the ground?",
  [r"$\dfrac{89}{13}$ m", "$7$ m", r"$\dfrac{75}{13}$ m", r"$\dfrac{41}{13}$ m"],
  r"$OB=\sqrt{12^2+5^2}=13$, so the ramp makes an angle $\theta$ with the ground where $\cos\theta=\dfrac{12}{13}$. The pole is perpendicular to the ramp, so it makes the same angle $\theta$ with the vertical. It adds a height $2\cos\theta=\dfrac{24}{13}$. The total is $5+\dfrac{24}{13}=\dfrac{89}{13}$.",
  num((complex(12, 5) + 2j * complex(12, 5) / abs(complex(12, 5))).imag, 89 / 13, 7, 75 / 13, 41 / 13), covers="2024-15")
_f = lambda x: cos(3 * x) ** 2 - sin(x) ** 2
_xs = [i / 50 + .003 for i in range(-200, 200)]
q("11-03.4", 3, r"Let $f(x)=\cos^23x-\sin^2x$ for real $x$. Which statement is NOT true?",
  [r"$f\left(x+\dfrac\pi2\right)=f(x)$ for all $x$", r"$f(x)>0$ for all $x\in\left(0,\dfrac\pi8\right)$", r"$f\left(\dfrac\pi8\right)=0$", r"$f(-x)=f(x)$ for all $x$"],
  r"$\cos^2A-\sin^2B=\cos(A+B)\cos(A-B)$, so $f(x)=\cos4x\cos2x$. Adding $\dfrac\pi2$ to $x$ leaves $\cos4x$ unchanged but changes the sign of $\cos2x$, so $f\left(x+\dfrac\pi2\right)=-f(x)$. The other three follow directly from $\cos4x\cos2x$.",
  only(any(abs(_f(x + pi / 2) - _f(x)) > 1e-9 for x in _xs), any(_f(i * pi / 8000) <= 0 for i in range(1, 1000)), abs(_f(pi / 8)) > 1e-9, any(abs(_f(-x) - _f(x)) > 1e-9 for x in _xs)), covers="2026-11")
# 4 Complex Numbers and Quadratic Equations
def _coeffs(roots):
    out = [1]
    for r in roots:
        out = [a - r * b for a, b in zip(out + [0], [0] + out)]
    return out
_real5 = [w for w in (complex(a, b) for a in range(-4, 5) for b in range(-4, 5)) if all(abs(complex(c).imag) < 1e-9 for c in _coeffs([2 + 1j, 2 - 1j, 3j, -3j, w]))]
q("11-04.1", 2, r"A polynomial of degree 5 with real coefficients has $2+i$ and $3i$ among its roots. How many of its 5 roots are real?",
  ["Exactly 1", "Exactly 3", "None", "It depends on the polynomial"],
  r"When the coefficients are real, non-real roots come in conjugate pairs. So $2-i$ and $-3i$ are also roots, which makes four. The fifth root has no partner left, so it must be real.",
  only(all(w.imag == 0 for w in _real5) and len(_real5) == 9, len(_real5) == 0, any(w.imag for w in _real5), len({w.imag == 0 for w in _real5}) > 1),
  "Statement of the Fundamental Theorem of Algebra", covers="2020-5")
def _cubic_disc(a, b, c, d):
    return 18 * a * b * c * d - 4 * b ** 3 * d + b * b * c * c - 4 * a * c ** 3 - 27 * a * a * d * d
q("11-04.1", 3, r"For how many positive integers $k$ are all the roots of $x^3-7x^2+(k+6)x-k=0$ real?",
  ["9", "8", "36", "7"],
  r"$x=1$ is a root for every $k$, because $1-7+k+6-k=0$. Dividing by $x-1$ leaves $x^2-6x+k$, whose roots are real when $36-4k\ge0$. So $k\le9$, giving $k=1,2,\ldots,9$.",
  num(sum(1 for k in range(1, 500) if _cubic_disc(1, -7, k + 6, -k) >= 0), 9, 8, 36, 7), covers="2020-12")
_d = {F(t, 4): F(t, 1) ** 2 / (1 + F(t, 4) ** 2) ** 2 - 4 for t in range(-40, 41)}
q("11-04.1", 3, r"For each real number $t$, let $q_t(x)=x^2-\dfrac{4t}{1+t^2}\,x+1$. Which statement is TRUE?",
  [r"$q_t$ has a real root only when $t=1$ or $t=-1$", r"$q_t$ has a real root for every $t$", r"$q_t$ has no real root for any $t$", r"$q_t$ has a real root exactly when $-1\le t\le1$"],
  r"A real root needs $\left(\dfrac{4t}{1+t^2}\right)^2\ge4$, that is $2|t|\ge1+t^2$, or $(|t|-1)^2\le0$. This is possible only when $|t|=1$.",
  region(lambda t: _d[t] >= 0, lambda t: abs(t) == 1, lambda t: True, lambda t: False, lambda t: abs(t) <= 1, points=list(_d)), covers="2021-7")
_w = complex(-.5, sqrt(3) / 2)
q("11-04.3", 3, r"Let $\omega$ be a complex root of $x^2+x+1=0$. What is the value of $\displaystyle\sum_{k=1}^{20}\left(\omega^k+\frac1{\omega^k}\right)^2$?",
  ["38", "20", "24", "80"],
  r"$\omega^3=1$ and $\dfrac1\omega=\omega^2$. If $k$ is a multiple of 3, the bracket is $1+1=2$. Otherwise it is $\omega+\omega^2=-1$. From 1 to 20 there are 6 multiples of 3 and 14 other numbers, so the sum is $6\times4+14\times1=38$.",
  num(sum((_w ** k + _w ** -k) ** 2 for k in range(1, 21)).real, 38, 20, 24, 80), covers="2022-2")
q("11-04.1", 2, r"The polynomial $p(x)=x^2+bx+c$ satisfies $p(1)=p(5)=3$. What is the product of the roots of $p(x)=0$?",
  ["8", "5", "15", "3"],
  r"$p(x)-3$ is zero at $x=1$ and $x=5$, so $p(x)-3=(x-1)(x-5)$ and $p(x)=x^2-6x+8$. The product of the roots is the constant term, 8.",
  num(next(c for b in range(-30, 30) for c in range(-30, 30) if 1 + b + c == 3 and 25 + 5 * b + c == 3), 8, 5, 15, 3),
  "Relation between roots and coefficients of quadratic equations", covers="2023-12")
_w = [(1 + 1j * t / 4) ** 2 for t in range(-20, 21)]
_mid = lambda pts: len({(round((b - a).real, 9), round((b - a).imag, 9)) for a, b in zip(pts, pts[1:])}) == 1
_circ = lambda pts: any(max(abs(abs(p - c / 4) - abs(pts[0] - c / 4)) for p in pts) < 1e-6 for c in range(-400, 400))
q("11-04.5", 3, r"As $t$ takes all real values, the point representing $(1+it)^2$ in the Argand plane traces which curve?",
  ["A parabola", "A circle", "A straight line", "A hyperbola"],
  r"$(1+it)^2=(1-t^2)+2ti$, so $x=1-t^2$ and $y=2t$. Eliminating $t$ gives $x=1-\dfrac{y^2}4$, or $y^2=-4(x-1)$, which is a parabola.",
  only(len({round(w.real + w.imag ** 2 / 4, 9) for w in _w}) == 1, _circ(_w), _mid(_w), len({round(w.real ** 2 - w.imag ** 2, 9) for w in _w}) == 1), covers="2024-12")
_b = [2 * complex(cos(pi * d / 180), sin(pi * d / 180)) for d in range(360)]
q("11-04.4", 3, r"Complex numbers $a$ and $b$ satisfy $|a|=1$, $|b|=2$ and $\left|\dfrac1a+\dfrac4b\right|=\sqrt7$. What is $|a-b|$?",
  [r"$\sqrt3$", r"$\sqrt7$", "$3$", "$1$"],
  r"Since $a\bar a=1$ and $b\bar b=4$, we have $\dfrac1a=\bar a$ and $\dfrac4b=\bar b$. So $|\bar a+\bar b|=|a+b|=\sqrt7$. Then $|a+b|^2+|a-b|^2=2(|a|^2+|b|^2)=10$ gives $|a-b|^2=3$.",
  num(next(abs(1 - b) for b in _b if isclose(abs(1 + 4 / b), sqrt(7))), sqrt(3), sqrt(7), 3, 1), covers="2025-6")
q("11-04.1", 2, r"The quadratic $p(x)=2x^2+bx+c$ satisfies $p(3+t)=p(3-t)$ for every real $t$. What is $b$?",
  ["$-12$", "$-6$", "$12$", "$-3$"],
  r"The graph is symmetric about $x=3$, so $p(x)=2(x-3)^2+k$ for some $k$. Expanding, the coefficient of $x$ is $-12$. The value of $c$ does not matter.",
  num(next(b for b in range(-40, 41) if all(2 * (3 + t) ** 2 + b * (3 + t) == 2 * (3 - t) ** 2 + b * (3 - t) for t in range(9))), -12, -6, 12, -3), covers="2026-1")
_few = lambda a: len({(round(cos(n * a), 8), round(sin(n * a), 8)) for n in range(2000)}) < 200
q("11-04.5", 3, r"Let $z=\cos\theta+i\sin\theta$. For which value of $\theta$ (in radians) does the set $\{z^n:n\in\mathbb{Z}\}$ have only finitely many elements?",
  [r"$\theta=\dfrac{7\pi}9$", r"$\theta=1$", r"$\theta=\dfrac{22}7$", r"$\theta=\sqrt2\,\pi$"],
  r"$z^n=\cos n\theta+i\sin n\theta$, so the powers repeat only if some $n\theta$ with $n\ne0$ is a whole number of turns $2k\pi$. That needs $\theta$ to be a rational multiple of $\pi$. For $\dfrac{7\pi}9$ the powers repeat after $n=18$. Note that $\dfrac{22}7$ is only close to $\pi$, not equal to it.",
  only(_few(7 * pi / 9), _few(1), _few(22 / 7), _few(sqrt(2) * pi)), covers="2026-2")
# 5 Linear Inequalities
q("11-05.3", 3, r"What is the solution set of $|x-1|+|x-4|<5$?",
  [r"$(0,5)$", r"$(1,4)$", r"$(-\infty,5)$", r"$(-4,6)$"],
  r"$|x-1|+|x-4|$ is the sum of the distances from $x$ to 1 and to 4. Between 1 and 4 it is always 3. Outside, it grows by 2 for each unit moved, so it reaches 5 one unit beyond each end, at $x=0$ and $x=5$.",
  region(lambda x: abs(x - 1) + abs(x - 4) < 5, lambda x: 0 < x < 5, lambda x: 1 < x < 4, lambda x: x < 5, lambda x: -4 < x < 6))
q("11-05.3", 2, r"How many integers $x$ satisfy $3\le|x-2|<6$?",
  ["6", "3", "7", "8"],
  r"$|x-2|$ must be 3, 4 or 5. Each distance is reached on both sides of 2, so $x=5,6,7$ or $x=-1,-2,-3$. That is 6 integers.",
  num(sum(1 for x in range(-50, 50) if 3 <= abs(x - 2) < 6), 6, 3, 7, 8))
q("11-05.3", 2, r"A tank holds 40 litres of a 10% salt solution. How many litres $x$ of a 25% salt solution must be added so that the strength of the mixture is more than 15% but less than 20%?",
  ["$20<x<80$", "$20<x<40$", "$40<x<80$", r"$\dfrac{40}3<x<40$"],
  r"The mixture has $4+0.25x$ litres of salt in $40+x$ litres. $4+0.25x>0.15(40+x)$ gives $0.1x>2$, so $x>20$. $4+0.25x<0.2(40+x)$ gives $0.05x<4$, so $x<80$.",
  region(lambda x: .15 < (40 * .1 + x * .25) / (40 + x) < .2, lambda x: 20 < x < 80, lambda x: 20 < x < 40, lambda x: 40 < x < 80, lambda x: 40 / 3 < x < 40, points=[i + .5 for i in range(200)]))
# 6 Permutations and Combinations
_n = 2 ** 5 * 3 ** 4 * 5 ** 3
q("11-06.2", 3, r"How many positive divisors of $2^5\times3^4\times5^3$ are perfect squares (including 1)?",
  ["18", "120", "17", "8"],
  r"In a perfect square every prime has an even power. The power of 2 can be 0, 2 or 4. The power of 3 can be 0, 2 or 4. The power of 5 can be 0 or 2. So there are $3\times3\times2=18$.",
  num(sum(1 for k in range(1, 600) if _n % (k * k) == 0), 18, 120, 17, 8), covers="2023-6")
q("11-06.3", 3, "How many 4-digit numbers with all digits different are divisible by 25?",
  ["154", "168", "147", "126"],
  r"The number must end in 25, 50 or 75 (00 repeats a digit). Ending in 50: the first two digits come from the other 8, none of them 0, in $8\times7=56$ ways. Ending in 25 or 75: the first digit cannot be 0, so there are $7\times7=49$ ways each. The total is $56+49+49=154$.",
  num(sum(1 for n in range(1000, 10000) if n % 25 == 0 and len(set(str(n))) == 4), 154, 168, 147, 126), covers="2025-1")
q("11-06.4", 3, r"How many functions $f:\{1,2,3,4,5\}\to\{1,2,3,4,5\}$ satisfy $f(1)<f(2)<f(3)$?",
  ["250", "1500", "10", "60"],
  r"Choose 3 different values in $\binom53=10$ ways. Only one order of them is increasing, so $f(1),f(2),f(3)$ are then fixed. $f(4)$ and $f(5)$ are free, with $5\times5=25$ choices. The total is $10\times25=250$.",
  num(sum(1 for f in product(range(5), repeat=5) if f[0] < f[1] < f[2]), 250, 1500, 10, 60), covers="2026-3")
# 7 Binomial Theorem
q("11-07.2", 2, r"What is the value of $\binom{11}0+\binom{11}1+\binom{11}2+\binom{11}3+\binom{11}4+\binom{11}5$?",
  ["1024", "2048", "1023", "512"],
  r"All twelve coefficients $\binom{11}0,\ldots,\binom{11}{11}$ add to $2^{11}$. Since $\binom{11}r=\binom{11}{11-r}$, the first six have the same sum as the last six. So the sum is $\dfrac{2^{11}}2=1024$.",
  num(sum(_poly([1, 1], 11)[:6]), 1024, 2048, 1023, 512), covers="2024-9")
q("11-07.2", 3, r"If $\displaystyle\sum_{r=1}^{n}\binom nr2^r=2186$, what is $n$?",
  ["7", "8", "6", "11"],
  r"With the $r=0$ term included, the sum is the expansion of $(1+2)^n=3^n$. Here the sum starts at $r=1$, so the term $\binom n0=1$ is missing: $3^n-1=2186$. Then $3^n=2187$ and $n=7$.",
  num(next(n for n in range(1, 30) if sum(comb(n, r) * 2 ** r for r in range(1, n + 1)) == 2186), 7, 8, 6, 11), covers="2025-3")
q("11-07.2", 3, r"What is the remainder when $11^{2023}+99^{2023}$ is divided by 100?",
  ["30", "32", "10", "0"],
  r"Expand $(1+10)^{2023}$: every term from $10^2$ on is a multiple of 100, so it leaves the same remainder as $1+2023\times10=20231$, which is 31. Also $99^{2023}=(100-1)^{2023}$ leaves the same remainder as $(-1)^{2023}=-1$. The total is $31-1=30$.",
  num((pow(11, 2023, 100) + pow(99, 2023, 100)) % 100, 30, 32, 10, 0), covers="2026-5")
# 8 Sequences and Series
q("11-08.4", 2, "The number of bacteria in a dish grows by 20% every hour. After how many whole hours is the number first more than double the starting number?",
  ["4", "5", "6", "3"],
  r"Each hour multiplies the number by 1.2, so this is a G.P. with ratio 1.2. $1.2^2=1.44$, $1.2^3=1.728$ and $1.2^4=2.0736$. It first passes 2 after 4 hours. Adding 20% of the starting number each time would wrongly give more than 5 hours.",
  num(next(n for n in range(1, 50) if F(6, 5) ** n > 2), 4, 5, 6, 3), covers="2022-5")
_S = lambda n: n * n + n + 1
_a = [None, _S(1)] + [_S(n) - _S(n - 1) for n in range(2, 30)]
_ap = lambda s: len({y - x for x, y in zip(s, s[1:])}) == 1
_gp = lambda s: len({F(y, x) for x, y in zip(s, s[1:])}) == 1
q("11-08.3", 3, r"The sum of the first $n$ terms of a sequence $a_1,a_2,a_3,\ldots$ is $S_n=n^2+n+1$ for every $n\ge1$. Which statement is TRUE?",
  [r"$a_2,a_3,a_4,\ldots$ is an A.P., but $a_1,a_2,a_3,\ldots$ is not", r"$a_1,a_2,a_3,\ldots$ is an A.P.", r"$a_1,a_2,a_3,\ldots$ is a G.P.", r"$a_2,a_3,a_4,\ldots$ is a G.P., but $a_1,a_2,a_3,\ldots$ is not"],
  r"For $n\ge2$, $a_n=S_n-S_{n-1}=2n$, giving $4,6,8,\ldots$. But $a_1=S_1=3$, not 2. The sequence is $3,4,6,8,\ldots$, so it is an A.P. only from the second term on.",
  only(_ap(_a[2:]) and not _ap(_a[1:]), _ap(_a[1:]), _gp(_a[1:]), _gp(_a[2:])), covers="2024-4")
_a = [3]
while len(_a) < 20:
    _a.append(6 * len(_a) + 5 - _a[-1])
q("11-08.2", 3, r"A sequence satisfies $a_n+a_{n+1}=6n+5$ for every $n\ge1$. What is $a_{20}-a_{10}$?",
  ["30", "60", "6", "65"],
  r"Write the rule for $n+1$ and subtract: $(a_{n+1}+a_{n+2})-(a_n+a_{n+1})=6$, so $a_{n+2}-a_n=6$. Going from $a_{10}$ to $a_{20}$ takes 5 such steps of 2 places, so the difference is $5\times6=30$. The value of $a_1$ is not needed.",
  num(_a[19] - _a[9], 30, 60, 6, 65), covers="2025-11")
_r = [r for r in {F(p, d) for d in range(2, 13) for p in range(1, d)} if isclose(1, 2 * sum(float(r) ** k for k in range(1, 400)))]
q("11-08.6", 3, "In an infinite G.P. of positive terms, every term is twice the sum of all the terms that come after it. The first term is 6. What is the sum of the whole series?",
  ["9", "12", "18", "8"],
  r"The terms after $a$ add up to $\dfrac{ar}{1-r}$. So $a=\dfrac{2ar}{1-r}$, which gives $1-r=2r$ and $r=\dfrac13$. The sum is $\dfrac6{1-\frac13}=9$. (Quicker: the rest is half of 6, so $6+3=9$.)",
  num(sum(6 * float(_r[0]) ** k for k in range(400)), 9, 12, 18, 8), covers="2026-4")
# 9 Straight Lines
# numbers p + q*sqrt2 + r*sqrt3 as triples; y = m x + c with x rational is rational when the sqrt2 and sqrt3 parts vanish
_rat = [F(p, d) for d in range(1, 13) for p in range(-60, 61)]
_hits = lambda m, c: any(m[1] * x + c[1] == 0 and m[2] * x + c[2] == 0 for x in _rat)
q("11-09.3", 3, r"Which line does NOT pass through any point whose coordinates are both rational numbers?",
  [r"$y=\sqrt2\,x+\sqrt3$", r"$y=\sqrt2\,x+\sqrt2$", r"$y=\sqrt3\,x+5$", r"$y=\sqrt2\,x+1-3\sqrt2$"],
  r"An irrational slope does not rule out a rational point: the other lines pass through $(-1,0)$, $(0,5)$ and $(3,1)$. For the first line, suppose $x$ and $y$ are rational. Squaring $\sqrt3=y-\sqrt2\,x$ gives $3=y^2+2x^2-2\sqrt2\,xy$, so $xy=0$. Then $y=\sqrt3$ or $x^2=\dfrac32$, and neither is possible for rational numbers.",
  only(not _hits((0, 1, 0), (0, 0, 1)), not _hits((0, 1, 0), (0, 1, 0)), not _hits((0, 0, 1), (5, 0, 0)), not _hits((0, 1, 0), (1, -3, 0))), covers="2020-3")
_col = lambda t: det([[t, 0, 1], [0, t, 1], [t * t, t ** 3, 1]])
q("11-09.2", 3, r"For how many non-zero real values of $t$ do the points $(t,0)$, $(0,t)$ and $(t^2,t^3)$ lie on one straight line?",
  ["2", "3", "1", "0"],
  r"The line through $(t,0)$ and $(0,t)$ has slope $-1$, so it is $x+y=t$. The third point is on it when $t^2+t^3=t$. As $t\ne0$, this is $t^2+t-1=0$, which has discriminant 5 and so two real roots, neither of them 0.",
  num(sum(1 for i in range(-1000, 1000) if _col((i + .5) / 100) * _col((i + 1.5) / 100) < 0), 2, 3, 1, 0), covers="2021-3")
def _tri(k):
    ls = [(1, 2, 4), (2, -1, 3), (k, 1, 5)]
    return all(a[0] * b[1] != a[1] * b[0] for a, b in combinations(ls, 2)) and det([list(l) for l in ls]) != 0
q("11-09.3", 3, r"For how many real values of $k$ do the lines $x+2y=4$, $2x-y=3$ and $kx+y=5$ NOT form a triangle?",
  ["3", "1", "2", "0"],
  r"There is no triangle if the lines pass through one point or if two are parallel. The first two meet at $(2,1)$, and the third passes through it when $2k+1=5$, so $k=2$. The third is parallel to the first when $k=\dfrac12$ and to the second when $k=-2$. That is 3 values.",
  num(sum(1 for i in range(-80, 81) if not _tri(F(i, 8))), 3, 1, 2, 0), covers="2024-1")
# 10 Conic Sections
q("11-10.3", 3, r"A circle with its centre in the first quadrant touches the y-axis and passes through $(1,0)$ and $(9,0)$. At which point does it touch the y-axis?",
  ["$(0,3)$", "$(0,4)$", "$(0,5)$", r"$(0,\sqrt{10})$"],
  r"The centre is on the perpendicular bisector of the two points, so its x-coordinate is 5. Touching the y-axis makes the radius 5 as well. The centre is $(5,k)$ with $(5-1)^2+k^2=25$, so $k=3$. The circle touches the y-axis level with its centre, at $(0,3)$.",
  num(next(k for h in range(1, 40) for k in range(1, 40) if (h - 1) ** 2 + k * k == h * h == (h - 9) ** 2 + k * k), 3, 4, 5, sqrt(10)), covers="2020-11")
def _right(c):
    a = acos(3 / sqrt(c))
    p, s, t = (sqrt(c), 0), (3 * cos(a), 3 * sin(a)), (3 * cos(a), -3 * sin(a))
    return abs((s[0] - p[0]) * (t[0] - p[0]) + s[1] * t[1]) < 1e-9
q("11-10.3", 3, r"From a point $P$, two tangents are drawn to the circle $x^2+y^2=9$, and they are perpendicular to each other. On which curve must $P$ lie?",
  ["$x^2+y^2=18$", "$x^2+y^2=36$", "$x^2+y^2=27$", "$x^2+y^2=12$"],
  r"Let the tangents touch the circle at $A$ and $B$, and let $O$ be the centre. The radii $OA$ and $OB$ are perpendicular to the tangents, so $OAPB$ has right angles at $A$, $B$ and $P$, and $OA=OB=3$. It is a square of side 3, so $OP=3\sqrt2$ and $x^2+y^2=18$.",
  only(_right(18), _right(36), _right(27), _right(12)), covers="2022-12")
_locus = lambda pts: all(isclose(sqrt((x - 2) ** 2 + y * y), abs(x + 2), abs_tol=1e-9) for x, y in pts)
_ys = [i / 2 for i in range(-9, 10)]
q("11-10.4", 2, r"A circle passes through $(2,0)$ and touches the line $x=-2$. Which curve contains the centres of all such circles?",
  ["$y^2=8x$", "$y^2=4x$", "$y^2=-8x$", "$x^2=8y$"],
  r"The centre is at a distance equal to the radius from both the point $(2,0)$ and the line $x=-2$. Points equidistant from a fixed point and a fixed line form a parabola. Here the focus is $(2,0)$ and the directrix is $x=-2$, so $a=2$ and $y^2=4ax=8x$.",
  only(_locus([(y * y / 8, y) for y in _ys]), _locus([(y * y / 4, y) for y in _ys]), _locus([(-y * y / 8, y) for y in _ys]), _locus([(y, y * y / 8) for y in _ys])), covers="2023-3")
q("11-10.4", 2, r"The equation $y^2=4x^2$ represents a pair of lines. In how many points does this pair of lines meet the parabola $y=x^2+1$?",
  ["2", "4", "1", "0"],
  r"The lines are $y=2x$ and $y=-2x$. $x^2+1=2x$ gives $(x-1)^2=0$, one point $(1,2)$. In the same way $y=-2x$ gives only $(-1,2)$. Each line just touches the parabola, so there are 2 points.",
  num(sum(1 for i in range(-1000, 1001) if F(i, 100) ** 2 * 4 == (F(i, 100) ** 2 + 1) ** 2), 2, 4, 1, 0), covers="2023-4")
_g = lambda x: 2 * sqrt(x * x + 1) - 4
_lo, _hi = 0, 10
for _ in range(60):
    _md = (_lo + _hi) / 2
    _lo, _hi = (_md, _hi) if _g(_md) < 0 else (_lo, _md)
q("11-10.5", 3, r"A point moves so that its distance from $(0,1)$ is always half its distance from the line $y=4$. Where does its path meet the x-axis?",
  [r"$(\pm\sqrt3,0)$", r"$(\pm\sqrt{15},0)$", r"$(\pm2,0)$", r"$(\pm1,0)$"],
  r"$x^2+(y-1)^2=\dfrac{(y-4)^2}4$ simplifies to $4x^2+3y^2=12$, an ellipse. Putting $y=0$ gives $x^2=3$, so $x=\pm\sqrt3$.",
  num(_lo, sqrt(3), sqrt(15), 2, 1), covers="2024-2")
# 11 Introduction to Three Dimensional Geometry
q("11-11.3", 2, "How many points in space are at a distance of 2 units from each of the three coordinate planes?",
  ["8", "1", "4", "6"],
  r"The distances from the coordinate planes are $|x|$, $|y|$ and $|z|$. Each must be 2, so each coordinate is 2 or $-2$: $2\times2\times2=8$ points, one in every octant.",
  num(sum(1 for p in product(range(-5, 6), repeat=3) if {abs(c) for c in p} == {2}), 8, 1, 4, 6))
_eq = lambda a, b: a != b and all(isclose(norm((1, 2, 3 - z)), sqrt(21)) for z in (a, b))
q("11-11.4", 2, r"Which points on the z-axis are at a distance $\sqrt{21}$ from $(1,2,3)$?",
  [r"$(0,0,7)$ and $(0,0,-1)$", r"$(0,0,4)$ and $(0,0,-4)$", r"$(0,0,1)$ and $(0,0,-7)$", r"$(0,0,5)$ and $(0,0,1)$"],
  r"For $(0,0,z)$: $1+4+(z-3)^2=21$, so $(z-3)^2=16$ and $z-3=\pm4$. This gives $z=7$ or $z=-1$.",
  only(_eq(7, -1), _eq(4, -4), _eq(1, -7), _eq(5, 1)))
_pt = list(product(range(-6, 7), repeat=3))
_sq = lambda p, a: sum((x - y) ** 2 for x, y in zip(p, a))
q("11-11.4", 3, r"Which equation is satisfied by every point $(x,y,z)$ that is equidistant from $(2,0,1)$ and $(0,4,3)$?",
  ["$x-2y-z+5=0$", "$x-2y-z=0$", "$x+2y+z-5=0$", "$x-2y-z-5=0$"],
  r"$(x-2)^2+y^2+(z-1)^2=x^2+(y-4)^2+(z-3)^2$. The squares cancel, leaving $-4x-2z+5=-8y-6z+25$, so $-4x+8y+4z-20=0$. Dividing by $-4$ gives $x-2y-z+5=0$.",
  region(lambda p: _sq(p, (2, 0, 1)) == _sq(p, (0, 4, 3)), lambda p: p[0] - 2 * p[1] - p[2] + 5 == 0, lambda p: p[0] - 2 * p[1] - p[2] == 0,
         lambda p: p[0] + 2 * p[1] + p[2] - 5 == 0, lambda p: p[0] - 2 * p[1] - p[2] - 5 == 0, points=_pt))
_near = lambda P, D: min(range(-20, 21), key=lambda t: _sq(P, [t * d for d in D]))
_Q = (2, -3, 6)
_foot = [_near(_Q, (1, 0, 0)), _near(_Q, (0, 1, 0)), 0]
_im1 = [2 * f - c for f, c in zip(_foot, _Q)]
_im2 = [2 * f - c for f, c in zip((0, 0, _near(_Q, (0, 0, 1))), _Q)]
q("11-11.4", 3, r"The point $(2,-3,6)$ is reflected in the XY-plane to give $A$, and reflected in the z-axis to give $B$. What is the distance $AB$?",
  ["14", "7", "12", r"$2\sqrt{13}$"],
  r"Reflecting in the XY-plane changes only the sign of $z$: $A=(2,-3,-6)$. Reflecting in the z-axis keeps $z$ and changes the signs of $x$ and $y$: $B=(-2,3,6)$. So $B=-A$, and $AB=2\sqrt{4+9+36}=14$.",
  num(sqrt(_sq(_im1, _im2)), 14, 7, 12, 2 * sqrt(13)))
# 12 Limits and Derivatives
def _lagrange(pts, x):
    return sum(y * prod((x - u) / (v - u) for u, _ in pts if u != v) for v, y in pts)
_pf = lambda x: _lagrange([(F(1, n), F(2 * n * n - n + 5, n * n)) for n in range(1, 6)], F(x))
q("11-12.5", 3, r"$f$ is a polynomial with $f\left(\dfrac1n\right)=\dfrac{2n^2-n+5}{n^2}$ for every natural number $n$. What is $f'(1)$?",
  ["9", "6", "$-3$", "3"],
  r"Dividing by $n^2$: $f\left(\frac1n\right)=2-\dfrac1n+\dfrac5{n^2}$. So $f(x)=2-x+5x^2$ at infinitely many points $x=\frac1n$, and two polynomials that agree at infinitely many points are the same. Then $f'(x)=10x-1$ and $f'(1)=9$.",
  num(float((_pf(1 + F(1, 1000)) - _pf(1 - F(1, 1000))) * 500), 9, 6, -3, 3), covers="2020-13")
q("11-12.6", 3, r"What is $\displaystyle\lim_{x\to0}(\cos x+3\sin x)^{1/x}$?",
  ["$e^3$", "$1$", "$e$", "$e^4$"],
  r"The base tends to 1 and the power grows without limit, so take the logarithm. Near 0, $\cos x+3\sin x=1+u$ with $\dfrac ux=\dfrac{\cos x-1}x+\dfrac{3\sin x}x\to0+3=3$. As $\dfrac{\log(1+u)}u\to1$, the logarithm of the expression tends to 3, and the limit is $e^3$.",
  num(limit(lambda x: (cos(x) + 3 * sin(x)) ** (1 / x)), e ** 3, 1, e, e ** 4), covers="2021-5")
_co = [0] * 8
for _k in range(6, -1, -1):
    _co[_k] = (1 if _k == 2 else 0) + (_k + 1) * _co[_k + 1]
q("11-12.5", 3, r"$f$ is a polynomial with $f(x)-f'(x)=x^2$ for all real $x$. What is $f(3)$?",
  ["17", "9", "15", "5"],
  r"The derivative has lower degree than $f$, so $f$ must have degree 2 with leading coefficient 1. Let $f(x)=x^2+bx+c$. Then $f(x)-f'(x)=x^2+(b-2)x+(c-b)$, which gives $b=2$ and $c=2$. So $f(3)=9+6+2=17$.",
  num(sum(c * 3 ** k for k, c in enumerate(_co)), 17, 9, 15, 5), covers="2022-3")
# 13 Statistics
_x1 = [3, 7, 8, 12, 20, 25]
_y1 = [70 - 2 * x for x in _x1]
_mean = lambda xs: F(sum(xs), len(xs))
_sd = lambda xs: sqrt(_var(xs))
q("11-13.5", 2, r"The observations $x_1,x_2,\ldots,x_n$ have mean $m$ and standard deviation $s>0$. Each $x_i$ is replaced by $70-2x_i$. What are the mean and standard deviation of the new data?",
  [r"Mean $70-2m$, standard deviation $2s$", r"Mean $70-2m$, standard deviation $-2s$", r"Mean $70-2m$, standard deviation $70-2s$", r"Mean $70-2m$, standard deviation $4s$"],
  r"The mean changes in the same way as the observations. For the spread, adding 70 has no effect, and multiplying by $-2$ makes every distance from the mean 2 times as large. A standard deviation is never negative, so it is $2s$. (The variance becomes $4s^2$.)",
  only(*(_mean(_y1) == 70 - 2 * _mean(_x1) and isclose(_sd(_y1), v) for v in (2 * _sd(_x1), -2 * _sd(_x1), 70 - 2 * _sd(_x1), 4 * _sd(_x1)))), covers="2021-15")
_d8 = [2] * 4 + [8] * 4
q("11-13.5", 3, "Eight observations have mean 5 and variance 9. Two more observations, 2 and 8, are added. What is the variance of all ten observations?",
  ["9", "7.2", "10", "11.25"],
  r"The new values average 5, so the mean stays 5. The sum of squared deviations was $8\times9=72$. The new values add $(2-5)^2+(8-5)^2=18$, giving 90. The variance is $\dfrac{90}{10}=9$.",
  num(_var(_d8 + [2, 8]) if (_mean(_d8), _var(_d8)) == (5, 9) else -1, 9, 7.2, 10, 11.25), covers="2023-7")
_x1 = [F(x) for x in (10, 12, 15, 21, 40)]
_y1 = [x * F(11, 10) for x in _x1]
_md = lambda xs: sum(abs(x - sorted(xs)[2]) for x in xs) / 5
q("11-13.5", 2, "Every employee of a company gets a 10% rise in salary. The salaries are not all equal. Which statement about the salaries is TRUE?",
  ["The variance increases by 21%", "The variance increases by 10%", "The standard deviation does not change", "The mean deviation about the median increases by 21%"],
  r"Every salary is multiplied by 1.1. Measures in the same unit as the data (mean, mean deviation, standard deviation) are also multiplied by 1.1, a rise of 10%. The variance is in squared units, so it is multiplied by $1.1^2=1.21$, a rise of 21%. This differs from adding the same amount to everyone, which would not change the spread at all.",
  only(_var(_y1) / _var(_x1) == F(121, 100), _var(_y1) / _var(_x1) == F(11, 10), _var(_y1) == _var(_x1), _md(_y1) / _md(_x1) == F(121, 100)), covers="2026-6")
# 14 Probability
q("11-14.2", 2, "A box has 6 red and 4 blue pens. Three pens are taken out together at random. What is the probability that they are NOT all of the same colour?",
  [r"$\dfrac45$", r"$\dfrac15$", r"$\dfrac56$", r"$\dfrac{29}{30}$"],
  r"There are $\binom{10}3=120$ ways to choose. All red: $\binom63=20$. All blue: $\binom43=4$. So all of one colour has probability $\dfrac{24}{120}=\dfrac15$, and the answer is $1-\dfrac15=\dfrac45$.",
  num(chance(list(combinations("RRRRRRBBBB", 3)), lambda c: len(set(c)) == 2), 4 / 5, 1 / 5, 5 / 6, 29 / 30), covers="2020-14")
q("11-14.2", 3, "Six fair coins are tossed. What is the probability of getting more heads than tails?",
  [r"$\dfrac{11}{32}$", r"$\dfrac12$", r"$\dfrac{21}{32}$", r"$\dfrac5{16}$"],
  r"More heads and more tails are equally likely, but an equal split is also possible. It has probability $\dfrac{\binom63}{2^6}=\dfrac{20}{64}=\dfrac5{16}$. So more heads has probability $\dfrac12\left(1-\dfrac5{16}\right)=\dfrac{11}{32}$.",
  num(chance(list(product("HT", repeat=6)), lambda c: c.count("H") > c.count("T")), 11 / 32, 1 / 2, 21 / 32, 5 / 16), covers="2025-12")
q("11-14.2", 2, "Three different numbers are chosen at random from 1 to 10. What is the probability that their product is even?",
  [r"$\dfrac{11}{12}$", r"$\dfrac1{12}$", r"$\dfrac78$", r"$\dfrac56$"],
  r"The product is odd only when all three numbers are odd: $\binom53=10$ of the $\binom{10}3=120$ choices. So the probability of an even product is $1-\dfrac{10}{120}=\dfrac{11}{12}$.",
  num(chance(list(combinations(range(1, 11), 3)), lambda c: prod(c) % 2 == 0), 11 / 12, 1 / 12, 7 / 8, 5 / 6))
# ---------------------------------------------------------------- Class 12
# 1 Relations and Functions
_fab = lambda a: lambda x: a + x + a * x
_inv2 = lambda b: all(_fab(F(2))(_fab(b)(F(x))) == x for x in range(5))
q("12-01.4", 3, r"For a real number $a\ne-1$, let $f_a(x)=a+x+ax$ for all real $x$. For which $b$ is $f_2\circ f_b$ the identity function?",
  [r"$b=-\dfrac23$", "$b=-2$", r"$b=\dfrac12$", r"$b=-\dfrac13$"],
  r"Notice that $f_a(x)+1=(1+a)(1+x)$. So $f_2(f_b(x))+1=3(1+b)(1+x)$. For this to equal $x+1$ we need $3(1+b)=1$, so $b=-\dfrac23$.",
  only(_inv2(F(-2, 3)), _inv2(F(-2)), _inv2(F(1, 2)), _inv2(F(-1, 3))), covers="2020-7")
_fg = [(f, g) for f in product(range(3), repeat=3) for g in product(range(2), repeat=3) if {g[y] for y in f} == {0, 1}]
q("12-01.4", 3, r"$f:\mathbb{R}\to\mathbb{R}$ and $g:\mathbb{R}\to\mathbb{R}$ are functions with $g(f(x))=x^3-x$ for all real $x$. Which statement must be true?",
  ["$g$ is onto", "$f$ is onto", "$f$ is one-one", "$g$ is one-one"],
  r"$x^3-x$ takes every real value, so $g\circ f$ is onto. Every value of $g\circ f$ is a value of $g$, so $g$ must be onto. Nothing forces $f$ to be onto, as $g$ may reach all its values on just a part of $\mathbb{R}$. Since $x^3-x$ is 0 at $x=0$ and $x=1$, $f$ and $g$ cannot both be one-one, and neither one has to be.",
  only(all(set(g) == {0, 1} for f, g in _fg), all(set(f) == {0, 1, 2} for f, g in _fg), all(len(set(f)) == 3 for f, g in _fg), all(len(set(g)) == 3 for f, g in _fg)), covers="2020-9")
q("12-01.4", 3, r"How many functions $f:\{1,2,3,4\}\to\{1,2,3,4\}$ satisfy $f(f(x))=f(x)$ for every $x$?",
  ["41", "24", "10", "64"],
  r"The condition says that every number in the range is sent to itself. If the range has $k$ numbers, choose them in $\binom4k$ ways. Each of the other $4-k$ numbers can go to any of those $k$. The total is $\binom41 1^3+\binom42 2^2+\binom43 3^1+\binom44=4+24+12+1=41$.",
  num(sum(1 for f in product(range(4), repeat=4) if all(f[f[x]] == f[x] for x in range(4))), 41, 24, 10, 64), covers="2021-8")
def _kind(R, xs):
    xs = list(xs)
    to = {a: [b for b in xs if R(a, b)] for a in xs}
    return (all(R(a, a) for a in xs), all(R(b, a) for a in xs for b in to[a]), all(R(a, c) for a in xs for b in to[a] for c in to[b]))
_kinds = lambda R, xs, *claims: (lambda kind: only(*(kind == c for c in claims)))(_kind(R, xs))
q("12-01.2", 3, r"On the set of all $2\times2$ real matrices, define $A\,R\,B$ if $A-B$ is a symmetric matrix. Which statement is TRUE?",
  ["$R$ is an equivalence relation", "$R$ is reflexive and symmetric but not transitive", "$R$ is reflexive and transitive but not symmetric", "$R$ is symmetric and transitive but not reflexive"],
  r"$A-A=O$ is symmetric, so $R$ is reflexive. If $A-B$ is symmetric, so is $B-A=-(A-B)$. If $A-B$ and $B-C$ are symmetric, their sum $A-C$ is symmetric too. So all three properties hold.",
  _kinds(lambda a, b: a[1] - b[1] == a[2] - b[2], product(range(3), repeat=4), (1, 1, 1), (1, 1, 0), (1, 0, 1), (0, 1, 1)), covers="2022-6")
q("12-01.2", 3, r"A relation $R$ on $\mathbb{R}$ is defined by $x\,R\,y$ if $x-y$ is irrational. Which statement is TRUE?",
  ["$R$ is symmetric, but neither reflexive nor transitive", "$R$ is symmetric and transitive but not reflexive", "$R$ is an equivalence relation", "$R$ is transitive, but neither reflexive nor symmetric"],
  r"$x-x=0$ is rational, so $R$ is not reflexive. If $x-y$ is irrational, so is $y-x$, so $R$ is symmetric. For transitivity take $x=0$, $y=\sqrt2$, $z=0$ (or $z=1$): $x-y$ and $y-z$ are irrational but $x-z$ is rational, so it fails.",
  _kinds(lambda a, b: a[1] != b[1], product(range(3), repeat=2), (0, 1, 0), (0, 1, 1), (1, 1, 1), (0, 0, 1)), covers="2024-8")
q("12-01.3", 2, r"A function $f:\mathbb{Z}\to\mathbb{Z}$ satisfies $f(m+n)=f(m)+f(n)$ for all integers $m,n$, and $f(1)=3$. Which statement is TRUE?",
  ["$f$ is one-one but not onto", "$f$ is onto but not one-one", "$f$ is one-one and onto", "$f$ is neither one-one nor onto"],
  r"Adding 1 repeatedly gives $f(n)=3n$ for every integer $n$ (with $f(0)=0$ and $f(-n)=-f(n)$). Different integers have different images, so $f$ is one-one. Only multiples of 3 are images, so it is not onto. On the rational numbers the same rule would be onto as well.",
  (lambda vals: (lambda one, onto: only(one and not onto, onto and not one, one and onto, not one and not onto))(len(set(vals)) == len(vals), 1 in vals))([sum([3 if n > 0 else -3] * abs(n)) for n in range(-50, 51)]), covers="2024-10")
_pw = lambda x: x * x + 2 if x >= 0 else x + 1
_vals = [_pw(i / 100) for i in range(-3000, 3001)]
q("12-01.3", 2, r"$f:\mathbb{R}\to\mathbb{R}$ is defined by $f(x)=x^2+2$ for $x\ge0$ and $f(x)=x+1$ for $x<0$. Which statement is TRUE?",
  ["$f$ is one-one but not onto", "$f$ is onto but not one-one", "$f$ is one-one and onto", "$f$ is neither one-one nor onto"],
  r"For $x\ge0$ the values increase and fill $[2,\infty)$. For $x<0$ the values increase and fill $(-\infty,1)$. The two pieces are one-one and share no values, so $f$ is one-one. No $x$ gives a value in $[1,2)$, so $f$ is not onto.",
  (lambda one, onto: only(one and not onto, onto and not one, one and onto, not one and not onto))(all(a < b for a, b in zip(_vals, _vals[1:])), any(1 <= v < 2 for v in _vals)), covers="2025-13")
_disc = [(x, y, r) for x in range(4) for y in range(4) for r in range(1, 5)]
q("12-01.2", 2, r"On the set of all circular discs in a plane (each circle together with its inside), define $D_1\,R\,D_2$ if every point of $D_1$ is also a point of $D_2$. Which statement is TRUE?",
  ["$R$ is reflexive and transitive but not symmetric", "$R$ is reflexive and symmetric but not transitive", "$R$ is symmetric and transitive but not reflexive", "$R$ is an equivalence relation"],
  r"Every disc is contained in itself, so $R$ is reflexive. If $D_1$ is inside $D_2$ and $D_2$ is inside $D_3$, then $D_1$ is inside $D_3$, so it is transitive. A small disc can be inside a large one but not the other way round, so it is not symmetric.",
  _kinds(lambda a, b: a[2] <= b[2] and (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 <= (b[2] - a[2]) ** 2, _disc, (1, 0, 1), (1, 1, 0), (0, 1, 1), (1, 1, 1)), covers="2026-10")
# 2 Inverse Trigonometric Functions
_f = lambda x: sin(atan(x))
_xs = [i / 10 for i in range(-300, 301)]
_up = lambda f, xs: all(f(a) < f(b) for a, b in zip(xs, xs[1:]))
_down = lambda f, xs: all(f(a) > f(b) for a, b in zip(xs, xs[1:]))
q("12-02.3", 2, r"Let $f(x)=\sin(\tan^{-1}x)$ for all real $x$. Which statement is TRUE?",
  [r"$f$ is increasing on $\mathbb{R}$", r"$f$ is increasing for $x>0$ and decreasing for $x<0$", r"$f$ is decreasing on $\mathbb{R}$", r"$f(x)=1$ for some real $x$"],
  r"$\tan^{-1}x$ increases from $-\dfrac\pi2$ to $\dfrac\pi2$ without reaching either, and $\sin$ is increasing between these values. So $f$ is increasing on all of $\mathbb{R}$. In fact $f(x)=\dfrac x{\sqrt{1+x^2}}$, which is always less than 1.",
  only(_up(_f, _xs), _up(_f, _xs[301:]) and _down(_f, _xs[:300]), _down(_f, _xs), any(_f(x) >= 1 for x in _xs)), covers="2025-4")
_sum = lambda x: isclose(atan(x / 2) + atan(x / 3), pi / 4)
q("12-02.3", 3, r"Which real numbers $x$ satisfy $\tan^{-1}\dfrac x2+\tan^{-1}\dfrac x3=\dfrac\pi4$?",
  ["Only $x=1$", "Only $x=-6$", "$x=1$ and $x=-6$", "Only $x=6$"],
  r"Taking $\tan$ of both sides, $\dfrac{\frac x2+\frac x3}{1-\frac{x^2}6}=1$, so $x^2+5x-6=0$ and $x=1$ or $x=-6$. But $x=-6$ makes both angles negative, so their sum cannot be $\dfrac\pi4$. Only $x=1$ works.",
  only(_sum(1) and not _sum(-6), _sum(-6) and not _sum(1), _sum(1) and _sum(-6), _sum(6)))
q("12-02.2", 3, r"What is the value of $\sin^{-1}(\sin5)$, where 5 is in radians?",
  [r"$5-2\pi$", "$5$", r"$\pi-5$", r"$2\pi-5$"],
  r"The answer must lie between $-\dfrac\pi2$ and $\dfrac\pi2$ (about $\pm1.57$), so it is not 5. Going back one full turn, $\sin5=\sin(5-2\pi)$, and $5-2\pi\approx-1.28$ is in the range.",
  num(asin(sin(5)), 5 - 2 * pi, 5, pi - 5, 2 * pi - 5))
_vals = [asin(i / 1000) + 2 * acos(i / 1000) for i in range(-1000, 1001)]
_ends = lambda a, b: isclose(min(_vals), a, abs_tol=1e-9) and isclose(max(_vals), b)
q("12-02.3", 3, r"What is the range of $f(x)=\sin^{-1}x+2\cos^{-1}x$?",
  [r"$\left[\dfrac\pi2,\dfrac{3\pi}2\right]$", r"$\left[0,\pi\right]$", r"$\left[-\dfrac\pi2,\dfrac{5\pi}2\right]$", r"$\left[\dfrac\pi2,\pi\right]$"],
  r"$\sin^{-1}x+\cos^{-1}x=\dfrac\pi2$, so $f(x)=\dfrac\pi2+\cos^{-1}x$. As $\cos^{-1}x$ takes all values from 0 to $\pi$, the range is $\left[\dfrac\pi2,\dfrac{3\pi}2\right]$. Adding the separate ranges is wrong, because both terms depend on the same $x$.",
  only(_ends(pi / 2, 3 * pi / 2), _ends(0, pi), _ends(-pi / 2, 5 * pi / 2), _ends(pi / 2, pi)))
# 3 Matrices
q("12-03.6", 2, r"How many $3\times3$ skew-symmetric matrices have all entries from $\{-2,-1,0,1,2\}$ and no zero outside the main diagonal?",
  ["64", "4096", "125", "12"],
  r"The diagonal entries must be 0. The three entries above the diagonal are each $\pm1$ or $\pm2$, so 4 choices each. The entries below are then fixed as their negatives. That gives $4^3=64$.",
  num(sum(1 for a, b, c, d, g, h in product(range(-2, 3), repeat=6) if d == -a and g == -b and h == -c and 0 not in (a, b, c)), 64, 4096, 125, 12), covers="2020-6")
_M = [[0, 3], [1, -1]]
_is = lambda B: mul(_lin(_M, 1, _id, -1), B) == _id
q("12-03.7", 3, r"$A$ is a square matrix with $A^2+A=3I$. What is $(A-I)^{-1}$?",
  ["$A+2I$", "$A+I$", "$A-2I$", r"$\dfrac13(A+I)$"],
  r"We look for a factor $A-I$. $(A-I)(A+2I)=A^2+A-2I=3I-2I=I$. So $A+2I$ is the inverse of $A-I$. ($\dfrac13(A+I)$ is the inverse of $A$ itself.)",
  only(mul(_M, _M) == _lin(_id, 3, _M, -1) and _is(_lin(_M, 1, _id, 2)), _is(_lin(_M, 1, _id, 1)), _is(_lin(_M, 1, _id, -2)), _is(_lin(_M, F(1, 3), _id, F(1, 3)))), covers="2021-13")
_sk = lambda x: (lambda m: all(m[i][j] == -m[j][i] for i in range(3) for j in range(3)))([[x * x - 9, x * x - 3, 4], [-2 * x, 0, -x], [-4, x, 0]])
q("12-03.6", 2, r"For how many real values of $x$ is $\begin{bmatrix}x^2-9&x^2-3&4\\-2x&0&-x\\-4&x&0\end{bmatrix}$ a skew-symmetric matrix?",
  ["1", "2", "3", "0"],
  r"A skew-symmetric matrix has zeros on the diagonal, so $x^2=9$ and $x=\pm3$. Also $x^2-3=-(-2x)=2x$, so $x^2-2x-3=0$ and $x=3$ or $-1$. Only $x=3$ satisfies both, and the other pairs of entries match for every $x$.",
  num(sum(1 for i in range(-80, 81) if _sk(F(i, 8))), 1, 2, 3, 0), covers="2025-2")
_A = [[1, 2], [1, 0]]
_pwr = [_id]
for _ in range(10):
    _pwr.append(mul(_pwr[-1], _A))
q("12-03.4", 3, r"Let $A=\begin{bmatrix}1&2\\1&0\end{bmatrix}$. Which statement is TRUE for every integer $m\ge3$?",
  ["$A^m=A^{m-1}+2A^{m-2}$", "$A^m=2A^{m-1}+A^{m-2}$", "$|A^m|=2^m$", "$|A^m|=-2^m$"],
  r"$A^2=\begin{bmatrix}3&2\\1&2\end{bmatrix}=A+2I$. Multiplying both sides by $A^{m-2}$ gives $A^m=A^{m-1}+2A^{m-2}$. Also $|A|=-2$, so $|A^m|=(-2)^m$, whose sign changes with $m$.",
  only(*(all(t(m) for m in range(3, 11)) for t in (lambda m: _pwr[m] == _lin(_pwr[m - 1], 1, _pwr[m - 2], 2), lambda m: _pwr[m] == _lin(_pwr[m - 1], 2, _pwr[m - 2], 1),
       lambda m: det(_pwr[m]) == 2 ** m, lambda m: det(_pwr[m]) == -2 ** m))), covers="2026-7")
q("12-03.6", 3, r"How many $3\times3$ symmetric matrices have all entries from $\{-1,0,1\}$ and diagonal entries that add up to 0?",
  ["189", "162", "27", "729"],
  r"The three entries above the diagonal are free: $3^3=27$ choices, and those below copy them. The diagonal must be $0,0,0$ (1 way) or an arrangement of $1,0,-1$ ($3!=6$ ways), so 7 choices. The total is $27\times7=189$.",
  num(sum(1 for m in product((-1, 0, 1), repeat=9) if m[1] == m[3] and m[2] == m[6] and m[5] == m[7] and m[0] + m[4] + m[8] == 0), 189, 162, 27, 729))
# 4 Determinants
def _ip(A):
    B = mul(A, A)
    return det([[int(i == j) + A[i][j] + B[i][j] for j in range(3)] for i in range(3)])
_dets = {_ip([[1, a, b], [0, 2, c], [0, 0, -1]]) for a, b, c in product(range(-2, 3), repeat=3)}
q("12-04.2", 3, r"Let $A=\begin{bmatrix}1&a&b\\0&2&c\\0&0&-1\end{bmatrix}$, where $a,b,c$ are real numbers. What is the determinant of $I+A+A^2$?",
  ["21", "3", "7", "It depends on $a,b,c$"],
  r"Sums and products of upper triangular matrices are upper triangular, and their diagonal entries are found from the diagonal entries alone. So $I+A+A^2$ has diagonal entries $1+1+1=3$, $1+2+4=7$ and $1-1+1=1$. Its determinant is $3\times7\times1=21$, whatever $a,b,c$ are.",
  only(_dets == {21}, _dets == {3}, _dets == {7}, len(_dets) > 1), covers="2020-2")
_cyc = [(det([[b - d, b, b + d], [b, b + d, b - d], [b + d, b - d, b]]), 9 * b * d * d) for b in range(1, 6) for d in range(1, 6)]
q("12-04.2", 3, r"$a,b,c$ are in A.P. with common difference $d$. What is $\begin{vmatrix}a&b&c\\b&c&a\\c&a&b\end{vmatrix}$?",
  ["$-9bd^2$", "$9bd^2$", "$0$", "$-3bd^2$"],
  r"Add all rows to the first: each entry becomes $a+b+c=3b$. Take $3b$ out, leaving a first row of 1s. Subtracting the first column from the others gives $3b\begin{vmatrix}c-b&a-b\\a-c&b-c\end{vmatrix}=3b\begin{vmatrix}d&-d\\-2d&-d\end{vmatrix}=3b(-d^2-2d^2)=-9bd^2$.",
  only(*(all(x == k * y / 9 for x, y in _cyc) for k in (-9, 9, 0, -3))), "Properties of determinants", covers="2021-14")
def _d5(t):
    m, p = [[cos(t), 0, sin(t)], [0, 2, 0], [sin(t), 0, -cos(t)]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for _ in range(5):
        p = mul(p, m)
    return det(p)
q("12-04.2", 2, r"Let $A=\begin{bmatrix}\cos\theta&0&\sin\theta\\0&2&0\\\sin\theta&0&-\cos\theta\end{bmatrix}$. What is the determinant of $A^5$?",
  ["$-32$", "$32$", "$-10$", r"$32\cos^52\theta$"],
  r"Expanding along the second row, $|A|=2(-\cos^2\theta-\sin^2\theta)=-2$ for every $\theta$. Since $|AB|=|A||B|$, $|A^5|=(-2)^5=-32$.",
  num(_d5(.7), -32, 32, -10, 32 * cos(1.4) ** 5), covers="2022-10")
_nz = lambda k: any(all(x + b * y + c * z == 0 for b, c in ((1, 1), (2, 4), (k, k * k))) for x, y, z in product(range(-30, 31), repeat=3) if (x, y, z) != (0, 0, 0) and x + y + z == 0 and x + 2 * y + 4 * z == 0)
q("12-04.6", 3, r"For which values of $k$ is there a solution other than $x=y=z=0$ to the system $x+y+z=0$, $x+2y+4z=0$, $x+ky+k^2z=0$?",
  ["1 and 2", "2 and 4", "0 and 2", "$-1$ and $-2$"],
  r"A non-zero solution exists only when the determinant of the coefficients is 0. For this pattern it is $(2-1)(k-1)(k-2)$. So $k=1$ or $k=2$, which make the third equation the same as the first or the second.",
  only(*(_nz(a) and _nz(b) for a, b in ((1, 2), (2, 4), (0, 2), (-1, -2)))), covers="2022-11")
_rows = [r for r in product(range(-2, 3), repeat=3) if r[0] - r[1] + 2 * r[2] == 0]
_As = [[[r[j] + 3 * (i == j) for j in range(3)] for i, r in enumerate(rs)] for rs in product(_rows[::3], repeat=3)]
_shift = lambda A, k: [[A[i][j] + k * (i == j) for j in range(3)] for i in range(3)]
q("12-04.6", 3, r"$A$ is a $3\times3$ real matrix with $A\begin{bmatrix}1\\-1\\2\end{bmatrix}=\begin{bmatrix}3\\-3\\6\end{bmatrix}$. Which determinant must be 0?",
  ["$|A-3I|$", "$|A|$", "$|A+3I|$", "$|A-I|$"],
  r"Call the first column vector $X$. The equation says $AX=3X$, so $(A-3I)X=O$ with $X\ne O$. If $A-3I$ had an inverse, multiplying by it would give $X=O$. So $A-3I$ has no inverse and its determinant is 0.",
  only(*(all(det(_shift(A, k)) == 0 for A in _As) for k in (-3, 0, 3, -1))), covers="2023-2")
_dd = lambda x: -6 < det([[x - 1, 2], [3, x]]) <= 6
q("12-04.2", 3, r"Let $A=\left\{x\in\mathbb{R}:-6<\begin{vmatrix}x-1&2\\3&x\end{vmatrix}\le6\right\}$. Which statement is TRUE?",
  [r"$A=[-3,0)\cup(1,4]$", r"$A=[-3,4]$", r"$A=(0,1)$", r"$A=(-3,0]\cup[1,4)$"],
  r"The determinant is $x(x-1)-6=x^2-x-6$. The left part needs $x^2-x>0$, so $x<0$ or $x>1$. The right part needs $x^2-x-12\le0$, so $-3\le x\le4$. Both hold on $[-3,0)\cup(1,4]$.",
  region(_dd, lambda x: -3 <= x < 0 or 1 < x <= 4, lambda x: -3 <= x <= 4, lambda x: 0 < x < 1, lambda x: -3 < x <= 0 or 1 <= x < 4), covers="2025-5")
# 5 Continuity and Differentiability
def _smooth(f, a, h=1e-6):
    """(continuous at a, differentiable at a), judged from both sides"""
    left, right = (f(a) - f(a - h)) / h, (f(a + h) - f(a)) / h
    return abs(f(a + h) - f(a)) + abs(f(a) - f(a - h)) < 1e-2, abs(left - right) < 1e-2
_f = lambda x: x * abs(x) + x * x
_f1 = lambda x: diff(_f, x, 1e-9)
_s0, _s1 = _smooth(_f, 0), _smooth(_f1, 0, 1e-4)
q("12-05.7", 3, r"Let $f(x)=x^2+x|x|$ for all real $x$. Which statement is TRUE?",
  ["$f$ is differentiable, but $f'$ is not differentiable at 0", "$f$ is continuous, but not differentiable at 0", "$f'$ is differentiable, but $f''$ is not differentiable at 0", "$f$ is not continuous at 0"],
  r"$f(x)=2x^2$ for $x\ge0$ and $f(x)=0$ for $x<0$. At 0 both pieces have value 0 and slope 0, so $f$ is differentiable, with $f'(x)=4x$ for $x\ge0$ and $0$ for $x<0$. But $f'$ has slope 4 on the right of 0 and 0 on the left, so $f''(0)$ does not exist.",
  only(_s0 == (True, True) and not _s1[1], _s0 == (True, False), _s0 == (True, True) and _s1[1], not _s0[0]), covers="2021-12")
q("12-05.3", 2, r"Which of these functions is NOT differentiable at $x=0$?",
  [r"$|x|\cos x$", r"$|x|\sin x$", "$x|x|$", r"$|x|^{3/2}$"],
  r"For each function $f(0)=0$, so look at $\dfrac{f(x)}x$ as $x\to0$. For $|x|\cos x$ it tends to 1 from the right and $-1$ from the left, so there is no derivative. For the other three it tends to 0 from both sides: $|x|\dfrac{\sin x}x$, $|x|$ and $\pm|x|^{1/2}$.",
  only(*(not _smooth(f, 0)[1] for f in (lambda x: abs(x) * cos(x), lambda x: abs(x) * sin(x), lambda x: x * abs(x), lambda x: abs(x) ** 1.5))), covers="2023-15")
_tr = list(product((-1, 0, 1, 2), repeat=3))   # (left limit, value, right limit) at one point
_ct = lambda t: t[0] == t[1] == t[2]
_op = lambda h, f, g: tuple(h(a, b) for a, b in zip(f, g))
_forces = lambda *hs: all(_ct(f) for f in _tr for g in _tr if all(_ct(_op(h, f, g)) for h in hs))
q("12-05.2", 3, r"$f$ and $g$ are functions from $\mathbb{R}$ to $\mathbb{R}$. Which condition is enough to guarantee that $f$ is continuous?",
  ["$f+g$ and $f-g$ are both continuous", "$f+g$ is continuous", "$f^2$ and $g^2$ are both continuous", "$f+g$ and $fg$ are both continuous"],
  r"$f=\dfrac12\big[(f+g)+(f-g)\big]$, and a sum of continuous functions is continuous. For the others, take $f(x)=1$ for $x\ge0$ and $-1$ for $x<0$, with $g=-f$. Then $f+g=0$, $fg=-1$ and $f^2=g^2=1$ are all continuous, but $f$ is not.",
  only(_forces(lambda a, b: a + b, lambda a, b: a - b), _forces(lambda a, b: a + b), _forces(lambda a, b: a * a, lambda a, b: b * b), _forces(lambda a, b: a + b, lambda a, b: a * b)), covers="2024-6")
_f = lambda x: (x * x - x) * (x // 1)
_jump = {n for n in range(-6, 7) if abs(_f(n) - _f(n - 1e-7)) > 1e-3}
q("12-05.2", 3, r"Let $f(x)=(x^2-x)[x]$, where $[x]$ is the greatest integer less than or equal to $x$. Which statement is TRUE?",
  ["$f$ is discontinuous at every integer except 0 and 1", "$f$ is discontinuous at every integer except 0", "$f$ is discontinuous at every integer", r"$f$ is continuous at every real number"],
  r"$[x]$ jumps by 1 at each integer $n$, so $f$ jumps by $n^2-n$ there. This jump is 0 only when $n=0$ or $n=1$, where the factor $x^2-x$ is 0 and hides the jump of $[x]$. At all other integers $f$ is discontinuous.",
  region(lambda n: n in _jump, lambda n: n not in (0, 1), lambda n: n != 0, lambda n: True, lambda n: False, points=list(range(-6, 7))), covers="2025-7")
_dw = lambda x: diff(atan, x) / diff(lambda t: log(1 + t * t), x)
q("12-05.6", 3, r"If $u=\tan^{-1}x$ and $v=\log_e(1+x^2)$, what is $\dfrac{du}{dv}$ in terms of $x$, for $x\ne0$?",
  [r"$\dfrac1{2x}$", "$2x$", r"$\dfrac1{1+x^2}$", r"$\dfrac{2x}{(1+x^2)^2}$"],
  r"$\dfrac{du}{dx}=\dfrac1{1+x^2}$ and $\dfrac{dv}{dx}=\dfrac{2x}{1+x^2}$. Dividing, $\dfrac{du}{dv}=\dfrac1{2x}$.",
  num(_dw(1.7), 1 / 3.4, 3.4, 1 / 3.89, 3.4 / 3.89 ** 2), covers="2025-10")
_f = lambda x: abs(abs(x) - 2) + abs(x)
q("12-05.3", 3, r"At how many points is $f(x)=\big||x|-2\big|+|x|$ NOT differentiable?",
  ["2", "3", "1", "0"],
  r"For $|x|\le2$, $f(x)=2-|x|+|x|=2$, a constant, so the corners of the two parts at $x=0$ cancel. For $|x|>2$, $f(x)=2|x|-2$ with slope $\pm2$. The slope changes suddenly only at $x=2$ and $x=-2$.",
  num(sum(1 for i in range(-80, 81) if not _smooth(_f, i / 8)[1]), 2, 3, 1, 0), covers="2026-8")
_pairs = [(F(a, 4), F(b, 4)) for a in range(-40, 41) for b in range(-80, 81) if a + b == 4 and F(a, 4) ** 2 + F(b, 4) == 3]
q("12-05.2", 3, r"Let $f(x)=a\cos x+b$ for $x<0$, $f(x)=1+2x$ for $0\le x\le1$, and $f(x)=a^2x+b$ for $x>1$. For how many pairs $(a,b)$ of real numbers is $f$ continuous on $\mathbb{R}$?",
  ["2", "1", "0", "Infinitely many"],
  r"At $x=0$ we need $a+b=1$. At $x=1$ we need $a^2+b=3$. Subtracting, $a^2-a-2=0$, so $a=2$ or $a=-1$. The pairs are $(2,-1)$ and $(-1,2)$.",
  only(*(len(_pairs) == k for k in (2, 1, 0, -1))), covers="2026-9")
# 6 Application of Derivatives
_dfs = [lambda x: -x ** 3 - x, lambda x: -x, lambda x: -atan(x)]
_gs = [lambda x, f=f: f(x * x - 6 * x + 5) for f in _dfs]
_L, _Rt = [3 - i / 20 for i in range(60, -1, -1)], [3 + i / 20 for i in range(61)]
q("12-06.4", 3, r"$f:\mathbb{R}\to\mathbb{R}$ is differentiable with $f'(x)<0$ for all $x$. Let $g(x)=f(x^2-6x+5)$. Which statement is TRUE?",
  ["$g$ has a local maximum at $x=3$", "$g$ has a local minimum at $x=3$", r"$g$ is decreasing on $\mathbb{R}$", "$g$ has no local maximum or minimum"],
  r"$g'(x)=f'(x^2-6x+5)\cdot(2x-6)$. The first factor is always negative. So $g'>0$ for $x<3$ and $g'<0$ for $x>3$, which makes $x=3$ a local maximum. In words: $x^2-6x+5$ is smallest at 3, and a decreasing function turns the smallest input into the largest output.",
  only(all(_up(g, _L) and _down(g, _Rt) for g in _gs), all(_down(g, _L) and _up(g, _Rt) for g in _gs), all(_down(g, _L + _Rt[1:]) for g in _gs), all(_up(g, _L + _Rt[1:]) or _down(g, _L + _Rt[1:]) for g in _gs)), covers="2022-9")
_f = lambda x: x * x * e ** -x
_span = lambda a, b: [a + (b - a) * i / 200 for i in range(201)]
q("12-06.3", 2, r"Let $f(x)=x^2e^{-x}$ for all real $x$. Which statement is TRUE?",
  ["$f$ is increasing on $(0,2)$", "$f$ is increasing on $(-2,0)$", r"$f$ is increasing on $(2,\infty)$", "$f$ is decreasing on $(0,1)$"],
  r"$f'(x)=2xe^{-x}-x^2e^{-x}=x(2-x)e^{-x}$. As $e^{-x}>0$, the sign is that of $x(2-x)$. It is positive for $0<x<2$ and negative for $x<0$ and $x>2$.",
  only(_up(_f, _span(0, 2)), _up(_f, _span(-2, 0)), _up(_f, _span(2, 9)), _down(_f, _span(0, 1))), covers="2022-13")
_f = lambda x: cos(4 * x)
_I1, _I2 = _span(pi / 8, pi / 4), _span(pi / 4, 3 * pi / 8)
q("12-06.3", 3, r"Let $f(x)=\cos4x$. Which statement about $f$ on the interval $\left(\dfrac\pi8,\dfrac{3\pi}8\right)$ is TRUE?",
  [r"$f$ is decreasing on $\left(\dfrac\pi8,\dfrac\pi4\right)$ and increasing on $\left(\dfrac\pi4,\dfrac{3\pi}8\right)$", r"$f$ is increasing on $\left(\dfrac\pi8,\dfrac\pi4\right)$ and decreasing on $\left(\dfrac\pi4,\dfrac{3\pi}8\right)$", "$f$ is decreasing on the whole interval", "$f$ is increasing on the whole interval"],
  r"As $x$ goes from $\dfrac\pi8$ to $\dfrac{3\pi}8$, $4x$ goes from $\dfrac\pi2$ to $\dfrac{3\pi}2$. Cosine falls from 0 to $-1$ at $4x=\pi$, that is $x=\dfrac\pi4$, and then rises back to 0.",
  only(_down(_f, _I1) and _up(_f, _I2), _up(_f, _I1) and _down(_f, _I2), _down(_f, _I1 + _I2[1:]), _up(_f, _I1 + _I2[1:])), covers="2023-14")
_f = lambda x: pi / 2 + atan(x)
_g = lambda x: cos(_f(x))
_xs = [i / 10 for i in range(-200, 201)]
_half = [x for x in _xs if _f(x) <= pi / 2], [x for x in _xs if _f(x) >= pi / 2]
q("12-06.3", 2, r"$f$ is a strictly increasing function from $\mathbb{R}$ onto $(0,\pi)$, and $g(x)=\cos(f(x))$. Which statement is TRUE?",
  [r"$g$ is strictly decreasing on $\mathbb{R}$", r"$g$ is strictly increasing on $\mathbb{R}$", r"$g$ decreases while $f(x)<\dfrac\pi2$ and increases while $f(x)>\dfrac\pi2$", r"$g$ increases while $f(x)<\dfrac\pi2$ and decreases while $f(x)>\dfrac\pi2$"],
  r"If $x_1<x_2$ then $0<f(x_1)<f(x_2)<\pi$. Cosine is strictly decreasing on all of $(0,\pi)$, not just up to $\dfrac\pi2$, so $\cos f(x_1)>\cos f(x_2)$. So $g$ is strictly decreasing. No derivative is needed.",
  only(_down(_g, _xs), _up(_g, _xs), _down(_g, _half[0]) and _up(_g, _half[1]), _up(_g, _half[0]) and _down(_g, _half[1])), covers="2024-5")
q("12-06.4", 3, r"A rectangle has two sides along the positive x- and y-axes and the opposite corner on the curve $y=(3-x)^2$, where $0<x<3$. What is its largest possible area?",
  ["4", r"$\dfrac{27}8$", "9", r"$\dfrac94$"],
  r"The area is $A(x)=x(3-x)^2$. $A'(x)=(3-x)^2-2x(3-x)=(3-x)(3-3x)$, which is positive for $x<1$ and negative for $1<x<3$. So the maximum is at $x=1$, where $A=1\times4=4$.",
  num(max(i / 1000 * (3 - i / 1000) ** 2 for i in range(3000)), 4, 27 / 8, 9, 9 / 4), covers="2024-7")
_yy = lambda x: sqrt(3 * x * x - 3)
q("12-06.1", 3, r"The tangent to the curve $3x^2-y^2=3$ at $(2,3)$ meets the y-axis at which point?",
  ["$(0,-1)$", "$(0,4)$", "$(0,1)$", r"$\left(0,\dfrac53\right)$"],
  r"Differentiating, $6x-2y\dfrac{dy}{dx}=0$, so the slope is $\dfrac{3x}y=\dfrac63=2$ at $(2,3)$. The tangent is $y-3=2(x-2)$, or $y=2x-1$, which meets the y-axis at $(0,-1)$. The point $(0,4)$ is on the normal instead.",
  num(3 - 2 * diff(_yy, 2), -1, 4, 1, 5 / 3), "Tangents and normals", covers="2025-8")
# 7 Integrals
_P = lambda x: (1 + x) * (1 + 2 * x) * (1 + 3 * x) * (1 + 4 * x)
q("12-07.8", 3, r"Let $P(x)=(1+x)(1+2x)(1+3x)(1+4x)$. What is $\displaystyle\int_0^1P(x)\left(\frac1{1+x}+\frac2{1+2x}+\frac3{1+3x}+\frac4{1+4x}\right)dx$?",
  ["119", "120", "24", r"$\log_e120$"],
  r"The bracket is the derivative of $\log P(x)=\log(1+x)+\log(1+2x)+\log(1+3x)+\log(1+4x)$, so it equals $\dfrac{P'(x)}{P(x)}$. The integrand is just $P'(x)$. The integral is $P(1)-P(0)=2\cdot3\cdot4\cdot5-1=119$.",
  num(integral(lambda x: _P(x) * sum(k / (1 + k * x) for k in range(1, 5)), 0, 1), 119, 120, 24, log(120)), covers="2020-4")
_Fi = lambda x: integral(lambda t: t * t - 5 * t + 4, 0, x * x, 60)
_dF = [diff(_Fi, (i + .5) / 20, 1e-3) for i in range(-80, 80)]
q("12-07.8", 3, r"Let $F(x)=\displaystyle\int_0^{x^2}(t^2-5t+4)\,dt$. At how many values of $x$ does $F$ have a local minimum?",
  ["3", "2", "1", "5"],
  r"The upper limit is $x^2$, so the chain rule gives $F'(x)=(x^4-5x^2+4)\cdot2x=2x(x^2-1)(x^2-4)$, which is 0 at $x=0,\pm1,\pm2$. $F'$ changes sign at each of these. It goes from negative to positive at $-2$, $0$ and $2$, so these 3 are local minima. At $\pm1$ there are local maxima.",
  num(sum(1 for a, b in zip(_dF, _dF[1:]) if a < 0 < b), 3, 2, 1, 5), covers="2020-10")
q("12-07.10", 3, r"What is $\displaystyle\int_2^8\frac{\log_e(10-x)}{\log_ex+\log_e(10-x)}\,dx$?",
  ["3", "6", "5", "4"],
  r"Replace $x$ with $2+8-x=10-x$. The integral $I$ becomes the same one with $\log_ex$ on top. Adding the two forms, $2I=\displaystyle\int_2^81\,dx=6$, so $I=3$.",
  num(integral(lambda x: log(10 - x) / (log(x) + log(10 - x)), 2, 8), 3, 6, 5, 4), covers="2021-10")
q("12-07.9", 3, r"$f$ is a continuous function and $F$ is an antiderivative of $f$, with $F(1)=2$ and $F(4)=9$. What is $\displaystyle\int_1^2xf(x^2)\,dx$?",
  [r"$\dfrac72$", "$7$", "$14$", "It cannot be found without knowing $F(2)$"],
  r"Put $u=x^2$, so $x\,dx=\dfrac12du$ and the limits 1 and 2 become 1 and 4. The integral is $\dfrac12\displaystyle\int_1^4f(u)\,du=\dfrac12\big(F(4)-F(1)\big)=\dfrac72$.",
  only(*(all(isclose(integral(lambda x: x * f(x * x), 1, 2), v, rel_tol=1e-6) for f in (lambda u: 14 * u / 15, lambda u: 7 / 3, lambda u: u * u / 3)) for v in (3.5, 7, 14)), False), covers="2022-8")
q("12-07.8", 3, r"What is $\displaystyle\int_1^4\frac{[x]}{x^2}\,dx$, where $[x]$ is the greatest integer less than or equal to $x$?",
  [r"$\dfrac{13}{12}$", r"$\dfrac{11}6$", r"$\dfrac34$", r"$\log_e4$"],
  r"$[x]=n$ on $[n,n+1)$, so split at 2 and 3. Each part is $n\left(\dfrac1n-\dfrac1{n+1}\right)=\dfrac1{n+1}$. The total is $\dfrac12+\dfrac13+\dfrac14=\dfrac{13}{12}$.",
  num(integral(lambda x: x // 1 / x ** 2, 1, 4, 30000), 13 / 12, 11 / 6, 3 / 4, log(4)), covers="2022-14")
_v = [1, 2, 4, 8, 16]
_tot = lambda p: sum(a + (b - a) * integral(lambda u: u ** p, 0, 1, 4000) for a, b in zip(_v, _v[1:]))
_can = lambda v: _tot(900) - .1 < v < _tot(.001) + .1
q("12-07.7", 3, r"$f$ is a continuous increasing function on $[0,4]$ with $f(0)=1$, $f(1)=2$, $f(2)=4$, $f(3)=8$ and $f(4)=16$. Which of these can be the value of $\displaystyle\int_0^4f(x)\,dx$?",
  ["20", "12", "14", "32"],
  r"On each interval of length 1, an increasing $f$ stays between its values at the two ends. So the integral is at least $1+2+4+8=15$ and at most $2+4+8+16=30$. Only 20 is in this range.",
  only(_can(20), _can(12), _can(14), _can(32)), covers="2023-1")
_f1v = 2 + integral(lambda t: 1 / (1 + t ** 4), 0, 1)
q("12-07.8", 3, r"A curve $y=f(x)$ passes through $(0,2)$, and its slope at each point is $\dfrac1{1+x^4}$. Between which two values is its height at $x=1$?",
  ["2.5 and 3", "2 and 2.5", "3 and 3.5", "1 and 2"],
  r"$f(1)=f(0)+\displaystyle\int_0^1\frac{dx}{1+x^4}$. For $0<x<1$ the integrand is between $\dfrac12$ and 1, so the integral is too. That puts $f(1)$ between $2+\dfrac12$ and $2+1$. The exact integral is not needed.",
  only(2.5 < _f1v < 3, 2 < _f1v < 2.5, 3 < _f1v < 3.5, 1 < _f1v < 2), covers="2023-13")
q("12-07.6", 3, r"What is $\displaystyle\int_1^{e^{\pi/4}}\left(\tan(\log_ex)+\sec^2(\log_ex)\right)dx$?",
  [r"$e^{\pi/4}$", r"$e^{\pi/4}-1$", "$1$", r"$\dfrac\pi4e^{\pi/4}$"],
  r"Put $x=e^u$: the integral becomes $\displaystyle\int_0^{\pi/4}e^u(\tan u+\sec^2u)\,du$. This has the form $\displaystyle\int e^u\big(g(u)+g'(u)\big)du=e^ug(u)$ with $g(u)=\tan u$. The value is $e^{\pi/4}\cdot1-1\cdot0=e^{\pi/4}$.",
  num(integral(lambda x: tan(log(x)) + 1 / cos(log(x)) ** 2, 1, e ** (pi / 4)), e ** (pi / 4), e ** (pi / 4) - 1, 1, pi / 4 * e ** (pi / 4)), covers="2024-11")
q("12-07.10", 3, r"What is $\displaystyle\int_0^\pi x\sin^3x\,dx$?",
  [r"$\dfrac{2\pi}3$", r"$\dfrac{4\pi}3$", r"$\dfrac\pi3$", r"$\dfrac43$"],
  r"Replacing $x$ with $\pi-x$ gives $I=\displaystyle\int_0^\pi(\pi-x)\sin^3x\,dx$, so $2I=\pi\displaystyle\int_0^\pi\sin^3x\,dx$. With $\sin^3x=\sin x(1-\cos^2x)$ this integral is $2-\dfrac23=\dfrac43$. So $I=\dfrac\pi2\cdot\dfrac43=\dfrac{2\pi}3$.",
  num(integral(lambda x: x * sin(x) ** 3, 0, pi), 2 * pi / 3, 4 * pi / 3, pi / 3, 4 / 3), covers="2025-15")
q("12-07.10", 3, r"What is $\displaystyle\int_{-1}^2\max\{x,\,x^2\}\,dx$?",
  [r"$\dfrac{19}6$", "$3$", r"$\dfrac32$", r"$\dfrac{13}6$"],
  r"$x^2\ge x$ for $x\le0$ and for $x\ge1$, while $x\ge x^2$ on $[0,1]$. So the integral is $\displaystyle\int_{-1}^0x^2dx+\int_0^1x\,dx+\int_1^2x^2dx=\dfrac13+\dfrac12+\dfrac73=\dfrac{19}6$.",
  num(integral(lambda x: max(x, x * x), -1, 2), 19 / 6, 3, 3 / 2, 13 / 6), covers="2026-12")
# 8 Application of Integrals
q("12-08.2", 3, r"Let $f(x)=[x]\,(x-[x])$, where $[x]$ is the greatest integer less than or equal to $x$. What is the area between the graph of $f$ and the x-axis from $x=0$ to $x=6$?",
  [r"$\dfrac{15}2$", r"$\dfrac{21}2$", "$15$", "$3$"],
  r"On $[n,n+1)$ the graph is the line $y=n(x-n)$, which rises from 0 to $n$. With the x-axis it makes a right triangle of base 1 and height $n$, so its area is $\dfrac n2$. Adding for $n=0,1,\ldots,5$ gives $\dfrac{0+1+2+3+4+5}2=\dfrac{15}2$.",
  num(integral(lambda x: x // 1 * (x % 1), 0, 6, 30000), 15 / 2, 21 / 2, 15, 3), covers="2021-4")
q("12-08.2", 3, r"What is the area enclosed by the curve $y=x+|\cos x|$ and the lines $y=x-2$, $x=0$ and $x=2\pi$?",
  [r"$4+4\pi$", r"$4\pi$", r"$4\pi-4$", r"$2+4\pi$"],
  r"The curve is always above the line, and the height between them is $(x+|\cos x|)-(x-2)=|\cos x|+2$. The slanting part $x$ cancels. The area is $\displaystyle\int_0^{2\pi}|\cos x|\,dx+\int_0^{2\pi}2\,dx=4+4\pi$.",
  num(integral(lambda x: (x + abs(cos(x))) - (x - 2), 0, 2 * pi), 4 + 4 * pi, 4 * pi, 4 * pi - 4, 2 + 4 * pi), "Area of the region between two curves", covers="2021-11")
q("12-08.2", 3, r"For a natural number $n\ge2$, the curves $y=x^n$ and $y=x^{1/n}$ with $0\le x\le1$ enclose a region of area $\dfrac34$. What is $n$?",
  ["7", "4", "3", "8"],
  r"For $0<x<1$ the root is larger: $x^{1/n}>x^n$. The area is $\displaystyle\int_0^1\left(x^{1/n}-x^n\right)dx=\dfrac n{n+1}-\dfrac1{n+1}=\dfrac{n-1}{n+1}$. Setting this to $\dfrac34$ gives $4n-4=3n+3$, so $n=7$.",
  num(min(range(2, 20), key=lambda n: abs(integral(lambda x: x ** (1 / n) - x ** n, 0, 1, 4000) - .75)), 7, 4, 3, 8), "Area of the region between two curves", covers="2022-7")
q("12-08.2", 2, r"What is the area of the region bounded by the curve $y=\dfrac{\log_ex}x$, the x-axis and the line $x=e^2$?",
  ["$2$", "$1$", "$4$", r"$2-\dfrac1{e^2}$"],
  r"The curve meets the x-axis at $x=1$ and is above it after that. With $u=\log_ex$ and $du=\dfrac{dx}x$, the area is $\displaystyle\int_1^{e^2}\frac{\log_ex}x\,dx=\int_0^2u\,du=2$.",
  num(integral(lambda x: log(x) / x, 1, e ** 2), 2, 1, 4, 2 - e ** -2), covers="2023-10")
# 9 Differential Equations
_y = lambda x: x * e ** (-2 * x)
def _pq(x1, x2):
    a1, b1, c1, a2, b2, c2 = diff(_y, x1), _y(x1), -diff2(_y, x1), diff(_y, x2), _y(x2), -diff2(_y, x2)
    dd = a1 * b2 - a2 * b1
    return (c1 * b2 - c2 * b1) / dd + (a1 * c2 - a2 * c1) / dd
q("12-09.3", 3, r"$y=xe^{-2x}$ is a solution of $\dfrac{d^2y}{dx^2}+p\dfrac{dy}{dx}+qy=0$, where $p$ and $q$ are constants. What is $p+q$?",
  ["8", "0", "$-4$", "4"],
  r"$y'=(1-2x)e^{-2x}$ and $y''=(4x-4)e^{-2x}$. Substituting and dividing by $e^{-2x}$: $(4-2p+q)x+(p-4)=0$ for all $x$. The constant part gives $p=4$, then the $x$ part gives $q=2p-4=4$. So $p+q=8$.",
  num(_pq(.3, 1.2), 8, 0, -4, 4), covers="2020-15")
_n = 4000
_h = log(5) / _n
_acc, _val = 0, 0
for _i in range(1, _n + 1):   # trapezium rule on the integral equation itself
    _new = (_i * _h + _acc + _h * _val / 2) / (1 - _h / 2)
    _acc, _val = _acc + _h * (_val + _new) / 2, _new
q("12-09.4", 3, r"A continuous function $f$ satisfies $f(x)=x+\displaystyle\int_0^xf(t)\,dt$ for all real $x$. What is $f(\log_e5)$?",
  ["4", "5", "6", r"$\log_e5$"],
  r"Putting $x=0$ gives $f(0)=0$. Differentiating gives $f'(x)=1+f(x)$. Separating variables, $\log(1+f)=x+c$, and $f(0)=0$ gives $c=0$. So $f(x)=e^x-1$ and $f(\log_e5)=5-1=4$.",
  num(_val, 4, 5, 6, log(5)), covers="2021-6")
_ys = [lambda x, a=a, b=b: e ** x * (a * cos(x) + b * sin(x)) for a, b in ((1, 0), (0, 1), (2, -3))]
_de = lambda p, r: all(abs(diff2(y, x) + p * diff(y, x) + r * y(x)) < 1e-4 for y in _ys for x in (.3, 1, 1.7))
q("12-09.3", 3, r"Which differential equation do we get by eliminating the constants $a$ and $b$ from $y=e^x(a\cos x+b\sin x)$?",
  ["$y''-2y'+2y=0$", "$y''+2y'+2y=0$", "$y''-2y'+y=0$", "$y''+y=0$"],
  r"$y'=y+e^x(-a\sin x+b\cos x)$. Differentiating again, $y''=y'+e^x(-a\sin x+b\cos x)-e^x(a\cos x+b\sin x)$. The middle term is $y'-y$ and the last is $y$. So $y''=y'+(y'-y)-y$, that is $y''-2y'+2y=0$.",
  only(_de(-2, 2), _de(2, 2), _de(-2, 1), _de(0, 1)), "Formation of a differential equation", covers="2022-15")
_so = lambda y: all(abs(x * x * diff2(y, x) + x * diff(y, x) - 4 * y(x)) < 1e-4 for x in (.7, 1, 2))
q("12-09.3", 2, r"Which function is a solution of $x^2\dfrac{d^2y}{dx^2}+x\dfrac{dy}{dx}-4y=0$ for $x>0$?",
  [r"$y=\dfrac1{x^2}$", "$y=x^2+1$", "$y=x^4$", "$y=e^{2x}$"],
  r"For $y=x^{-2}$, $y'=-2x^{-3}$ and $y''=6x^{-4}$. The left side is $6x^{-2}-2x^{-2}-4x^{-2}=0$. For $x^2+1$ it is $2x^2+2x^2-4x^2-4=-4$, and for $x^4$ it is $12x^4+4x^4-4x^4=12x^4$. For $e^{2x}$ it is $(4x^2+2x-4)e^{2x}$, which is not 0 for all $x$.",
  only(_so(lambda x: x ** -2), _so(lambda x: x * x + 1), _so(lambda x: x ** 4), _so(lambda x: e ** (2 * x))), covers="2023-9")
q("12-09.4", 3, r"$y$ satisfies $e^y\dfrac{dy}{dx}+\dfrac{e^y}x=3x$ for $x>0$, and $y=\log_e2$ when $x=1$. What is $y$ when $x=2$?",
  [r"$\log_e\dfrac92$", r"$\log_e9$", r"$\log_e\dfrac72$", r"$\log_e4$"],
  r"Put $u=e^y$, so $\dfrac{du}{dx}=e^y\dfrac{dy}{dx}$ and the equation becomes $\dfrac{du}{dx}+\dfrac ux=3x$. The integrating factor is $x$: $\dfrac{d}{dx}(xu)=3x^2$, so $xu=x^3+c$. At $x=1$, $u=2$, so $c=1$. At $x=2$, $2u=9$, so $u=\dfrac92$ and $y=\log_e\dfrac92$.",
  num(_ode(lambda x, y: 3 * x * e ** -y - 1 / x, 1, log(2), 2), log(9 / 2), log(9), log(7 / 2), log(4)), covers="2024-14")
q("12-09.4", 3, r"$y$ satisfies $\cos x\,\dfrac{dy}{dx}+y\sin x=1$ for $-\dfrac\pi2<x<\dfrac\pi2$, and $y=2$ when $x=0$. What is $y$ when $x=\dfrac\pi4$?",
  [r"$\dfrac3{\sqrt2}$", r"$3\sqrt2$", r"$\dfrac1{\sqrt2}$", r"$1+2\sqrt2$"],
  r"Divide by $\cos x$: $\dfrac{dy}{dx}+y\tan x=\sec x$. The integrating factor is $e^{\int\tan x\,dx}=\sec x$, so $\dfrac{d}{dx}(y\sec x)=\sec^2x$ and $y\sec x=\tan x+c$. $y(0)=2$ gives $c=2$, so $y=\sin x+2\cos x$. At $\dfrac\pi4$ this is $\dfrac3{\sqrt2}$.",
  num(_ode(lambda x, y: (1 - y * sin(x)) / cos(x), 0, 2, pi / 4), 3 / sqrt(2), 3 * sqrt(2), 1 / sqrt(2), 1 + 2 * sqrt(2)), covers="2025-14")
# 10 Vector Algebra
_dots = [dot((cos((i + .5) * pi / 500), sin((i + .5) * pi / 500), 0), (1, 2, 3)) for i in range(1001)]
q("12-10.6", 2, r"How many unit vectors in the XY-plane are perpendicular to $\hat i+2\hat j+3\hat k$?",
  ["Exactly 2", "Exactly 1", "Infinitely many", "None"],
  r"A vector in the XY-plane is $a\hat i+b\hat j$. Being perpendicular needs $a+2b=0$, which fixes a line of directions. Unit length leaves two opposite vectors, $\pm\dfrac1{\sqrt5}(2\hat i-\hat j)$. In space, without the XY-plane condition, there would be infinitely many.",
  only(*(sum(1 for a, b in zip(_dots, _dots[1:]) if a * b < 0) == k for k in (2, 1, -1, 0))), covers="2022-4")
_a, _b = (1, 1, 0), (2, 0, -1)
_rs = [r for r in product(range(-6, 7), repeat=3) if cross(r, _a) == cross(_b, _a) and cross(r, _b) == cross(_a, _b)]
q("12-10.6", 3, r"Let $\vec a=\hat i+\hat j$ and $\vec b=2\hat i-\hat k$. A vector $\vec r$ satisfies $\vec r\times\vec a=\vec b\times\vec a$ and $\vec r\times\vec b=\vec a\times\vec b$. What is $|\vec r|$?",
  [r"$\sqrt{11}$", r"$\sqrt3$", r"$\sqrt7$", r"$\sqrt2+\sqrt5$"],
  r"The first condition is $(\vec r-\vec b)\times\vec a=\vec0$, so $\vec r=\vec b+\lambda\vec a$. The second gives $\vec r=\vec a+\mu\vec b$. As $\vec a$ and $\vec b$ are not parallel, $\lambda=\mu=1$ and $\vec r=\vec a+\vec b=3\hat i+\hat j-\hat k$. Its length is $\sqrt{9+1+1}=\sqrt{11}$.",
  num(norm(_rs[0]) if len(_rs) == 1 else 0, sqrt(11), sqrt(3), sqrt(7), sqrt(2) + sqrt(5)), covers="2025-9")
_pA, _pB, _pC = (1, 2, 3), (3, 3, 5), (2, 4, 1)
_ab, _bc, _ca = sorted([(_sq(_pA, _pB), "AB"), (_sq(_pB, _pC), "BC"), (_sq(_pC, _pA), "CA")], key=lambda s: s[1])
q("12-10.6", 2, r"Points $A$, $B$ and $C$ have position vectors $\hat i+2\hat j+3\hat k$, $3\hat i+3\hat j+5\hat k$ and $2\hat i+4\hat j+\hat k$. Which statement is TRUE?",
  [r"$\overrightarrow{AB}$ and $\overrightarrow{AC}$ are perpendicular and have equal length", r"$A$, $B$ and $C$ are collinear", r"$ABC$ is an equilateral triangle", r"$\overrightarrow{AB}$ and $\overrightarrow{BC}$ are perpendicular"],
  r"$\overrightarrow{AB}=2\hat i+\hat j+2\hat k$ and $\overrightarrow{AC}=\hat i+2\hat j-2\hat k$. Both have length 3, and $\overrightarrow{AB}\cdot\overrightarrow{AC}=2+2-4=0$. So there is a right angle at $A$ and $AB=AC$.",
  only(_ab[0] == _ca[0] and _ab[0] + _ca[0] == _bc[0], any(isclose(sqrt(x) + sqrt(y), sqrt(z)) for x, y, z in permutations((_ab[0], _bc[0], _ca[0]))), _ab[0] == _bc[0] == _ca[0], _ab[0] + _bc[0] == _ca[0]), covers="2026-13")
# 11 Three Dimensional Geometry
_pln = lambda n, d=0: d == 0 and dot(n, (1, 2, -1)) == 0 and dot(n, (3, -1, 1)) == 0
q("12-11.1", 3, r"Which plane passes through the origin and is perpendicular to both of the planes $x+2y-z=4$ and $3x-y+z=2$?",
  ["$x-4y-7z=0$", "$x+4y-7z=0$", "$4x+y=0$", "$2x-3y+2z=0$"],
  r"The required normal is perpendicular to both given normals, so take their cross product: $(1,2,-1)\times(3,-1,1)=(1,-4,-7)$. Through the origin, the plane is $x-4y-7z=0$. Adding or subtracting the two normals does not give a perpendicular direction.",
  only(_pln((1, -4, -7)), _pln((1, 4, -7)), _pln((4, 1, 0)), _pln((2, -3, 2))), "Equation of a plane (Cartesian and vector)", covers="2021-9")
_ang = [acos(c / 3) for c in (1, 2, -2)]
q("12-11.2", 2, r"A line makes angles $\alpha$, $\beta$ and $\gamma$ with the positive x-, y- and z-axes. What is the value of $\dfrac{\sin^2\alpha+\sin^2\beta+\sin^2\gamma}{\cos2\alpha+\cos2\beta+\cos2\gamma}$?",
  ["$-2$", "$2$", "$-1$", r"$-\dfrac12$"],
  r"For any line $\cos^2\alpha+\cos^2\beta+\cos^2\gamma=1$. The numerator is $3-1=2$. Since $\cos2\theta=2\cos^2\theta-1$, the denominator is $2(1)-3=-1$. The ratio is $-2$ for every line.",
  num(sum(sin(a) ** 2 for a in _ang) / sum(cos(2 * a) for a in _ang), -2, 2, -1, -1 / 2), covers="2023-5")
_best = min(product(range(-8, 9), repeat=2), key=lambda s: _sq((s[0], 1 + s[0], 0), (3, 1 + s[1], 3 + s[1])))
q("12-11.5", 3, r"Line $L_1$ is $x=\lambda,\ y=1+\lambda,\ z=0$ and line $L_2$ is $x=3,\ y=1+\mu,\ z=3+\mu$. Which point of $L_1$ is closest to $L_2$?",
  [R3(1, 2, 0), R3(0, 1, 0), R3(3, 4, 0), R3(-1, 0, 0)],
  r"At the closest points, the joining vector is perpendicular to both lines. It is $(3-\lambda,\ \mu-\lambda,\ 3+\mu)$, and the directions are $(1,1,0)$ and $(0,1,1)$. So $3+\mu-2\lambda=0$ and $3+2\mu-\lambda=0$, which give $\lambda=1$, $\mu=-1$. The point of $L_1$ is $(1,2,0)$.",
  only(*(_best[0] == k for k in (1, 0, 3, -1))), covers="2024-3")
_O, _G, _H = (0, 0, 0), (1, 1, 1), (1, 1, 0)
q("12-11.4", 3, "In a cube, one line joins a vertex to the opposite corner of the cube. Another line starts at the same vertex and is a diagonal of a face. What is the cosine of the angle between the two lines?",
  [r"$\sqrt{\dfrac23}$", r"$\dfrac1{\sqrt3}$", r"$\dfrac13$", r"$\dfrac1{\sqrt2}$"],
  r"Put the vertex at the origin with edges of length 1 along the axes. The two directions are $(1,1,1)$ and $(1,1,0)$. So $\cos\theta=\dfrac{1+1+0}{\sqrt3\,\sqrt2}=\dfrac2{\sqrt6}=\sqrt{\dfrac23}$. ($\dfrac1{\sqrt3}$ is for the cube's diagonal and an edge.)",
  num((_sq(_O, _G) + _sq(_O, _H) - _sq(_G, _H)) / (2 * sqrt(_sq(_O, _G) * _sq(_O, _H))), sqrt(2 / 3), 1 / sqrt(3), 1 / 3, 1 / sqrt(2)), covers="2026-14")
# 12 Linear Programming
q("12-12.2", 2, r"What is the minimum value of $Z=3x-2y$ subject to $x+y\ge3$, $2x+y\le10$, $y\le4$, $x\ge0$, $y\ge0$?",
  ["$-8$", "$-6$", "$-20$", "$1$"],
  r"The corner points are $(3,0)$, $(5,0)$, $(3,4)$, $(0,4)$ and $(0,3)$. There $Z=9,\ 15,\ 1,\ -8,\ -6$. The minimum is $-8$ at $(0,4)$. Ignoring $y\le4$ would wrongly allow $(0,10)$ and $-20$.",
  num(min(3 * x - 2 * y for x, y in _pl if x + y >= 3 and 2 * x + y <= 10 and y <= 4), -8, -6, -20, 1), covers="2023-11")
q("12-12.2", 2, "A workshop makes chairs and tables. A chair needs 2 hours of carpentry and 1 hour of painting. A table needs 3 hours of carpentry and 3 hours of painting. Each day there are at most 24 hours of carpentry and 18 hours of painting. The profit is ₹50 on a chair and ₹90 on a table. What is the largest possible profit in a day?",
  ["₹660", "₹600", "₹540", "₹700"],
  r"With $x$ chairs and $y$ tables, maximise $Z=50x+90y$ subject to $2x+3y\le24$, $x+3y\le18$, $x,y\ge0$. The corner points $(0,0)$, $(12,0)$, $(6,4)$ and $(0,6)$ give $0,\ 600,\ 660,\ 540$. The best is 6 chairs and 4 tables, for ₹660.",
  num(max(50 * x + 90 * y for x in range(30) for y in range(30) if 2 * x + 3 * y <= 24 and x + 3 * y <= 18), 660, 600, 540, 700))
_zs = lambda size: [4 * x + 3 * y for x in range(size) for y in range(size) if x + y >= 5 and x + 2 * y >= 6]
q("12-12.2", 2, r"Consider $Z=4x+3y$ subject to $x+y\ge5$, $x+2y\ge6$, $x\ge0$, $y\ge0$. Which statement is TRUE?",
  ["$Z$ has minimum value 15 and no maximum value", "$Z$ has minimum value 19 and no maximum value", "$Z$ has minimum value 15 and maximum value 24", "$Z$ has neither a minimum nor a maximum value"],
  r"The corner points are $(0,5)$, $(4,1)$ and $(6,0)$, where $Z=15,\ 19,\ 24$. The region is unbounded: $x$ and $y$ can be as large as we like, so $Z$ has no maximum. Since $4x+3y<15$ has no point in common with the region ($4x+3y\ge3(x+y)\ge15$), the minimum is 15.",
  only(min(_zs(40)) == 15 and max(_zs(80)) > max(_zs(40)), min(_zs(40)) == 19, max(_zs(40)) == 24, min(_zs(80)) < min(_zs(40))))
# 13 Probability
q("12-13.2", 2, "Asha and Bina each throw a fair die. Asha's score is a prime number. What is the probability that Bina's score is higher than Asha's?",
  [r"$\dfrac49$", r"$\dfrac5{12}$", r"$\dfrac12$", r"$\dfrac29$"],
  r"Asha's score is 2, 3 or 5, equally likely, which gives $3\times6=18$ possible outcomes. Bina's score is higher in 4, 3 and 1 of them. The probability is $\dfrac{4+3+1}{18}=\dfrac49$.",
  num(chance(DICE, lambda d: d[1] > d[0], lambda d: d[0] in (2, 3, 5)), 4 / 9, 5 / 12, 1 / 2, 2 / 9), covers="2021-2")
_deck = [(r, s) for r in range(1, 14) for s in "SHDC"]
q("12-13.2", 2, "One card is drawn from a well-shuffled pack of 52 cards. It is known to be a heart or a king. What is the probability that it is a red card?",
  [r"$\dfrac78$", r"$\dfrac{13}{16}$", r"$\dfrac{14}{17}$", r"$\dfrac12$"],
  r"There are 13 hearts and 3 other kings, so 16 possible cards (the king of hearts is counted once). The red ones are the 13 hearts and the king of diamonds: 14. The probability is $\dfrac{14}{16}=\dfrac78$.",
  num(chance(_deck, lambda c: c[1] in "HD", lambda c: c[1] == "H" or c[0] == 13), 7 / 8, 13 / 16, 14 / 17, 1 / 2), covers="2022-1")
q("12-13.2", 3, r"A biased coin shows heads with probability $\dfrac23$. It is tossed three times. Given that at least one toss shows tails, what is the probability that exactly two tosses show heads?",
  [r"$\dfrac{12}{19}$", r"$\dfrac49$", r"$\dfrac37$", r"$\dfrac4{19}$"],
  r"$P(\text{exactly two heads})=3\cdot\left(\dfrac23\right)^2\cdot\dfrac13=\dfrac{12}{27}$. $P(\text{at least one tail})=1-\dfrac8{27}=\dfrac{19}{27}$. Exactly two heads already means one tail, so the answer is $\dfrac{12/27}{19/27}=\dfrac{12}{19}$.",
  num(chance(list(product("HHT", repeat=3)), lambda c: c.count("H") == 2, lambda c: "T" in c), 12 / 19, 4 / 9, 3 / 7, 4 / 19), covers="2023-8")
q("12-13.4", 2, "A burglar alarm has a battery and two sensors, which work independently. It rings only if the battery works and at least one sensor works. The battery works with probability 0.9, and the sensors work with probabilities 0.8 and 0.7. What is the probability that the alarm rings?",
  ["0.846", "0.504", "0.94", "0.756"],
  r"$P(\text{both sensors fail})=0.2\times0.3=0.06$, so at least one works with probability $0.94$. The battery must work too: $0.9\times0.94=0.846$.",
  num(chance(list(product(range(10), repeat=3)), lambda o: o[0] < 9 and (o[1] < 8 or o[2] < 7)), .846, .504, .94, .756), covers="2024-13")
_moves = [(m, d) for m in "WWBBB" for d in ["W"] * 4 + ["B"] + [m]]
q("12-13.5", 3, "Box I has 2 white and 3 black balls. Box II has 4 white and 1 black ball. A ball is taken at random from Box I and put into Box II without looking at it. A ball is then drawn at random from Box II and is white. What is the probability that the ball moved from Box I was white?",
  [r"$\dfrac5{11}$", r"$\dfrac25$", r"$\dfrac13$", r"$\dfrac{11}{15}$"],
  r"If a white ball is moved (probability $\frac25$), Box II has 5 white out of 6. If a black ball is moved (probability $\frac35$), it has 4 white out of 6. By Bayes' theorem, $\dfrac{\frac25\cdot\frac56}{\frac25\cdot\frac56+\frac35\cdot\frac46}=\dfrac{10}{10+12}=\dfrac5{11}$.",
  num(chance(_moves, lambda o: o[0] == "W", lambda o: o[1] == "W"), 5 / 11, 2 / 5, 1 / 3, 11 / 15), covers="2026-15")


bank.load_more("maths")

if __name__ == "__main__":
    sys.exit(bank.main())
