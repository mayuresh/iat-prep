"""Maths question bank: questions, solutions and an independent check of every answer.

Run `python tools/questions_maths.py` to check everything and write site/bank/math-*.json.
Nothing is written if a check fails.

q(section, difficulty, stem, options, solution, check, extra)
  The first option is the right answer (the app shuffles them).
  check  num(value, a, b, c, d): `value` is computed separately from the solution and must
         equal a and none of b, c, d.  only(p, q, r, s): p is true and the others are false.
  extra  a topic from the chapter's syllabusExtras, for topics NCERT no longer teaches.
Ids come from the position within a chapter, and saved results refer to them:
add new questions at the end of a chapter, and never reorder or delete.
"""
import json
import random
import sys
from cmath import exp as cexp
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import acos, asin, atan, comb, cos, degrees, e, gcd, isclose, log, pi, prod, sin, sqrt, tan
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK, PROBLEMS = {}, []


def num(value, *options):
    same = [isclose(value, o, rel_tol=1e-5, abs_tol=1e-5) for o in options]
    return same == [True, False, False, False], f"computed {value}, options {options}"


def only(*truths):
    return [bool(t) for t in truths] == [True, False, False, False], f"truth of options {truths}"


def q(section, difficulty, stem, options, solution, check, extra=None):
    chapter = "math-" + section.split(".")[0]
    items = BANK.setdefault(chapter, [])
    item = {"id": f"{chapter}-q{len(items) + 1:03d}", "section": "math-" + section,
            "difficulty": difficulty, "source": "authored", "stem": stem}
    if extra:
        item["extraTopic"] = extra
    items.append({**item, "options": options, "answer": 0, "solution": solution})
    if not check[0]:
        PROBLEMS.append(f"{item['id']}: {check[1]}")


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


def main():
    if PROBLEMS:
        print(f"{len(PROBLEMS)} answer check(s) failed, nothing written:", *PROBLEMS, sep="\n  ")
        return 1
    folder = ROOT / "site" / "bank"
    index = json.loads((folder / "index.json").read_text(encoding="utf-8"))
    for chapter, items in BANK.items():
        (folder / f"{chapter}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        index[chapter] = len(items)
    (folder / "index.json").write_text(json.dumps(dict(sorted(index.items())), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{sum(map(len, BANK.values()))} questions in {len(BANK)} chapters checked and written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
