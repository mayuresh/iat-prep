"""More Maths questions, Class 11: at least 3 for every topic. Rules: tools/question_bank.py."""
from cmath import phase
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import asin, atan, cos, degrees, e, inf, isqrt, log, pi, radians, sin, sqrt, tan
from statistics import mean, median, pstdev

from question_bank import num, only

R3 = lambda a, b, c: rf"$({a},\,{b},\,{c})$"


def two_sided(f, a=0, h=1e-5):
    return (f(a + h) + f(a - h)) / 2


def conic(alpha, beta, vertex=False):
    """Section of a cone (half-angle alpha) by a plane at angle beta to the axis, from the
    coefficients of u^2 + (sin^2 b - cos^2 b tan^2 a) v^2 + ... in the cutting plane."""
    c = sin(radians(beta)) ** 2 - (cos(radians(beta)) * tan(radians(alpha))) ** 2
    if abs(c) < 1e-9:
        return "line" if vertex else "parabola"
    if c < 0:
        return "pair of lines" if vertex else "hyperbola"
    return "point" if vertex else "circle" if abs(c - 1) < 1e-9 else "ellipse"


def mean_dev(data, a):
    return sum(abs(x - a) for x in data) / len(data)


def add(q):
    # ------------------------------------------------------------ 1 Sets
    q("11-01.2", 1, "Which of these collections is a set?",
      ["All natural numbers whose square ends in the digit 6", "All interesting numbers less than 100", "The ten best books in a library", "All natural numbers that are very large"],
      r"A set must be well-defined: for any object, we can say for certain whether it belongs or not. We can check whether $n^2$ ends in 6 for every $n$ (4, 6, 14, 16, ... belong). Words like 'interesting', 'best' and 'very large' depend on opinion.",
      "NCERT 11-01.2: a set is a well-defined collection of objects")
    q("11-01.2", 2, r"The set $\{x^2:x\in\mathbb{Z},\ -3\le x\le4\}$ is written in roster form. How many elements does it have?",
      ["5", "8", "7", "4"],
      r"The values of $x$ are $-3,-2,\ldots,4$, and their squares are $9,4,1,0,1,4,9,16$. An element is listed only once, so the set is $\{0,1,4,9,16\}$, with 5 elements.",
      num(sum(1 for y in range(100) if isqrt(y) ** 2 == y and isqrt(y) <= 4), 5, 8, 7, 4))
    _want = {F(1, 2), F(2, 5), F(3, 10), F(4, 17)}
    _g = lambda ns, f: {f(n) for n in ns} == _want
    q("11-01.2", 2, r"Which is the set-builder form of $\left\{\dfrac12,\dfrac25,\dfrac3{10},\dfrac4{17}\right\}$?",
      [r"$\left\{x:x=\dfrac n{n^2+1},\ n\in\mathbb{N},\ n\le4\right\}$", r"$\left\{x:x=\dfrac n{n^2+1},\ n\in\mathbb{Z},\ n\le4\right\}$",
       r"$\left\{x:x=\dfrac n{3n-1},\ n\in\mathbb{N},\ n\le4\right\}$", r"$\left\{x:x=\dfrac n{n^2+1},\ n\in\mathbb{N}\right\}$"],
      r"The numerators are $1,2,3,4$ and each denominator is one more than the square of the numerator. We must also say which $n$ are allowed. With $n\in\mathbb{Z}$ we would also get 0 and negative numbers, and without $n\le4$ the set never ends. $\dfrac n{3n-1}$ fits only the first two elements.",
      only(_g(range(1, 5), lambda n: F(n, n * n + 1)), _g(range(-50, 5), lambda n: F(n, n * n + 1)), _g(range(1, 5), lambda n: F(n, 3 * n - 1)), _g(range(1, 50), lambda n: F(n, n * n + 1))))
    _Z = range(-200, 201)
    q("11-01.3", 1, "Which of these is the empty set?",
      [r"$\{x\in\mathbb{Z}:4<3x<6\}$", r"$\{x\in\mathbb{Z}:x^2=0\}$", r"$\{x\in\mathbb{Z}:x^3=-8\}$", r"$\{x\in\mathbb{Z}:x\text{ is an even prime number}\}$"],
      r"$4<3x<6$ means $\dfrac43<x<2$, and no integer lies there. The other sets are $\{0\}$, $\{-2\}$ and $\{2\}$. Each has one element, so none of them is empty.",
      only(*(not any(t(x) for x in _Z) for t in (lambda x: 4 < 3 * x < 6, lambda x: x * x == 0, lambda x: x ** 3 == -8, lambda x: x % 2 == 0 and x > 1 and all(x % d for d in range(2, x))))))
    _phi = frozenset()
    q("11-01.3", 2, r"$\phi$ is the empty set. Which statement is TRUE?",
      [r"$\{\phi\}$ has exactly one element", r"$\phi=\{0\}$", r"$0\in\phi$", r"$\phi=\{\phi\}$"],
      r"$\phi$ has no elements at all, so 0 is not in it and it cannot equal $\{0\}$. But $\{\phi\}$ is a set that contains one thing, namely the empty set. It is like a box with an empty box inside: the outer box is not empty.",
      only(len({_phi}) == 1, _phi == {0}, 0 in _phi, _phi == {_phi}))
    q("11-01.3", 2, r"For how many integers $k$ is $\{x\in\mathbb{R}:x^2+kx+4=0\}$ the empty set?",
      ["7", "9", "8", "3"],
      r"The set is empty when the equation has no real root, that is when $k^2-16<0$. This gives $-4<k<4$, so $k=-3,-2,\ldots,3$: 7 integers. For $k=\pm4$ there is one root, so the set is not empty.",
      num(sum(1 for k in range(-50, 51) if min(x * x + k * x * 2 + 16 for x in range(-200, 201)) > 0), 7, 9, 8, 3))
    _size = [lambda n: len({F(p, d) for d in range(1, n) for p in range(1, d)}), lambda n: sum(1 for x in range(-n, n + 1) if x * x < 1000),
             lambda n: sum(1 for x in range(1, n + 1) if 720 % x == 0), lambda n: sum(1 for x in range(-n, n + 1) if x ** 3 == x)]
    q("11-01.4", 1, "Which of these sets is infinite?",
      [r"$\{x\in\mathbb{Q}:0<x<1\}$", r"$\{x\in\mathbb{Z}:x^2<1000\}$", r"$\{x\in\mathbb{N}:x\text{ divides }720\}$", r"$\{x\in\mathbb{R}:x^3=x\}$"],
      r"There are endlessly many fractions between 0 and 1, for example $\dfrac12,\dfrac13,\dfrac14,\ldots$. A set can be infinite even if it lies in a short interval. The others are finite: $x^2<1000$ allows only $-31$ to $31$, 720 has a fixed number of divisors, and $x^3=x$ has the 3 solutions $-1,0,1$.",
      only(*(f(120) > f(60) if i == 0 else f(3000) > f(1500) for i, f in enumerate(_size))))
    _pts = lambda n, t: sum(1 for x in range(-n, n + 1) for y in range(-n, n + 1) if t(x, y))
    q("11-01.4", 2, "Which of these sets of points is finite?",
      [r"$\{(x,y):x,y\in\mathbb{Z},\ x^2+y^2=25\}$", r"$\{(x,y):x,y\in\mathbb{R},\ x^2+y^2=25\}$", r"$\{(x,y):x,y\in\mathbb{Z},\ x+y=25\}$", r"$\{(x,y):x,y\in\mathbb{Z},\ x^2=y^2\}$"],
      r"If $x$ and $y$ are integers with $x^2+y^2=25$, both lie between $-5$ and $5$, so there are only a few points, such as $(3,4)$ and $(0,5)$. With real numbers we get every point of a circle. $x+y=25$ and $x^2=y^2$ have integer points such as $(n,25-n)$ and $(n,n)$ for every integer $n$.",
      only(_pts(20, lambda x, y: x * x + y * y == 25) == _pts(40, lambda x, y: x * x + y * y == 25), len({(round(5 * cos(t), 9), round(5 * sin(t), 9)) for t in range(500)}) < 500,
           _pts(20, lambda x, y: x + y == 25) == _pts(40, lambda x, y: x + y == 25), _pts(20, lambda x, y: x * x == y * y) == _pts(40, lambda x, y: x * x == y * y)))
    q("11-01.4", 2, r"$S$ is the set of all remainders we can get when the square of a natural number is divided by 8. How many elements does $S$ have?",
      ["3", "8", "4", "Infinitely many"],
      r"If $n$ is odd, $n^2$ leaves remainder 1. If $n=4k$, the remainder is 0, and if $n=4k+2$, it is 4. So $S=\{0,1,4\}$. There are infinitely many natural numbers $n$, but the set of remainders is finite, because repeated values count once.",
      num(len({n * n % 8 for n in range(1, 500)}), 3, 8, 4, inf))
    _B = {-1, 0, 1}
    q("11-01.5", 1, r"Which set is equal to $\{x\in\mathbb{Z}:|x|<2\}$?",
      [r"$\{x\in\mathbb{R}:x^3=x\}$", r"$\{x\in\mathbb{R}:-1\le x\le1\}$", r"$\{x\in\mathbb{Z}:x^2=1\}$", r"$\{x\in\mathbb{N}:x\le1\}$"],
      r"The given set is $\{-1,0,1\}$. $x^3=x$ gives $x(x-1)(x+1)=0$, so it has exactly the same elements. The interval has many other real numbers such as $\frac12$. The other two sets are $\{-1,1\}$ and $\{1\}$.",
      only(*({F(i, 4) for i in range(-40, 41) if t(F(i, 4))} == _B for t in (lambda x: x ** 3 == x, lambda x: -1 <= x <= 1, lambda x: x == int(x) and x * x == 1, lambda x: x == int(x) and 1 <= x <= 1))))
    _eq = {a for a in [F(i, 2) for i in range(-20, 21)] + [sqrt(2), -sqrt(2)] if {1, 2, a * a} == {4, 1, a}}
    q("11-01.5", 2, r"$A=\{1,\,2,\,a^2\}$ and $B=\{4,\,1,\,a\}$. For which real values of $a$ is $A=B$?",
      ["$a=2$ only", "$a=2$ or $a=-2$", "$a=-2$ only", "$a=4$ only"],
      r"$B$ contains 4, so $A$ must contain it too: $a^2=4$, giving $a=2$ or $a=-2$. $A$ contains 2, so $B$ must contain it: $a=2$. For $a=-2$, $B$ has $-2$, which is not in $A$. Every element of each set must be in the other.",
      only(_eq == {2}, _eq == {2, -2}, _eq == {-2}, _eq == {4}))
    _mul = lambda k: {n for n in range(1, 2000) if n % k == 0}
    q("11-01.5", 2, r"Which set is equal to $\{n\in\mathbb{N}:n\text{ is divisible by both 4 and 6}\}$?",
      ["The set of all natural multiples of 12", "The set of all natural multiples of 24", "The set of all natural multiples of 2", "The set of all natural multiples of 10"],
      r"A number divisible by 4 and by 6 is divisible by their L.C.M., 12, and every multiple of 12 is divisible by both. So the two sets have the same elements. The multiples of 24 miss numbers like 12 and 36, so that set is not equal, although it is contained in the given set.",
      only(*(_mul(4) & _mul(6) == _mul(k) for k in (12, 24, 2, 10))))
    _need = {2, 3, 5} | {0, 4, 8} | {-1, 6}
    q("11-01.7", 1, r"Let $A=\{2,3,5\}$, $B=\{0,4,8\}$ and $C=\{-1,6\}$. Which set can be taken as a universal set for $A$, $B$ and $C$ together?",
      [r"$\{x\in\mathbb{Z}:-2\le x\le8\}$", r"$\mathbb{N}$", r"$\{0,1,2,3,4,5,6,7,8\}$", r"$\{x\in\mathbb{Z}:-1<x<10\}$"],
      r"A universal set must contain every element of all the sets being studied, here $-1,0,2,3,4,5,6,8$. It may contain more. $\mathbb{N}$ misses $0$ and $-1$, and the other two sets miss $-1$.",
      only(*(_need <= u for u in (set(range(-2, 9)), set(range(1, 100)), set(range(9)), set(range(0, 10))))))
    _roots = [sqrt(2), -sqrt(2), F(1, 2), -3]
    q("11-01.7", 2, r"The universal set is $\mathbb{Q}$, the set of rational numbers. How many elements does the solution set of $(x^2-2)(2x-1)(x+3)=0$ have?",
      ["2", "4", "1", "3"],
      r"The real solutions are $\sqrt2,\,-\sqrt2,\,\dfrac12$ and $-3$. Only elements of the universal set count, and $\pm\sqrt2$ are irrational. The solution set is $\left\{\dfrac12,-3\right\}$. With $\mathbb{R}$ as the universal set it would have 4 elements.",
      num(len({F(p, d) for d in range(1, 30) for p in range(-120, 121) if (F(p, d) ** 2 - 2) * (2 * F(p, d) - 1) * (F(p, d) + 3) == 0}), 2, 4, 1, 3))
    _cnt = [sum(1 for x in u if x * x < 10) for u in ([F(i) for i in range(50)], range(1, 50), range(-50, 50), [F(i, 100) for i in range(-1000, 1000)])]
    q("11-01.7", 2, r"With which universal set does $\{x:x^2<10\}$ have exactly 4 elements?",
      [r"$\{0,1,2,3,\ldots\}$", r"$\{1,2,3,\ldots\}$", r"$\{\ldots,-2,-1,0,1,2,\ldots\}$", r"The set of all real numbers"],
      r"The same rule can give different sets, depending on the universal set. Among whole numbers, $x^2<10$ gives $\{0,1,2,3\}$: 4 elements. Among natural numbers it gives 3 elements, among integers 7 ($-3$ to $3$), and among real numbers infinitely many.",
      only(*(c == 4 for c in _cnt)))
    _pairs = [(set(a), set(b)) for n in range(5) for b in combinations(range(4), n) for m in range(n + 1) for a in combinations(b, m) if 0 < m < n]
    _U = set(range(4))
    q("11-01.8", 1, "In a Venn diagram, the circle for a non-empty set $A$ is drawn completely inside the circle for a set $B$, and there are elements of $B$ outside the circle for $A$. Which statement is TRUE?",
      ["Every element outside $B$ is also outside $A$", "Every element outside $A$ is also outside $B$", "$A$ and $B$ have no element in common", "Some element of $A$ is not in $B$"],
      r"Since $A$ lies inside $B$, anything outside the bigger circle is certainly outside the smaller one. The reverse fails: the elements of $B$ outside the circle for $A$ are outside $A$ but inside $B$. All elements of $A$ are common to both sets.",
      only(all(_U - b <= _U - a for a, b in _pairs), all(_U - a <= _U - b for a, b in _pairs), all(not a & b for a, b in _pairs), all(a - b for a, b in _pairs)))
    q("11-01.8", 2, "In a Venn diagram, the circles for $A$ and $B$ do not meet, and neither lies inside another circle. The circle for $C$ partly overlaps each of them. Into how many regions is the rectangle for the universal set divided, counting the region outside all the circles?",
      ["6", "8", "7", "5"],
      r"The regions are: only $A$, only $B$, only $C$, $A$ and $C$, $B$ and $C$, and outside all three. That is 6. Three circles that all overlap give 8 regions, but here the two regions inside both $A$ and $B$ do not exist.",
      num(len({((x + 3) ** 2 + y * y < 4, (x - 3) ** 2 + y * y < 4, x * x + y * y < 4) for x in [i / 10 for i in range(-80, 81)] for y in [j / 10 for j in range(-60, 61)]}), 6, 8, 7, 5))
    q("11-01.8", 2, r"The universal set is $\{1,2,3,\ldots,30\}$. A Venn diagram has three circles, for the multiples of 2, of 3 and of 5. How many numbers lie inside exactly two of the circles?",
      ["7", "10", "8", "1"],
      r"There are 5 multiples of 6, 3 multiples of 10 and 2 multiples of 15. The number 30 is in all three lists, because it lies in the central region inside all three circles, so we leave it out of each: $4+2+1=7$.",
      num(sum(1 for n in range(1, 31) if sum(n % p == 0 for p in (2, 3, 5)) == 2), 7, 10, 8, 1))
    _c = [n for n in range(1, 11) if not (n in (2, 3, 5, 7)) and n % 2]
    q("11-01.10", 1, r"Let $U=\{1,2,3,\ldots,10\}$, $A$ be the set of prime numbers in $U$ and $B$ be the set of even numbers in $U$. What is $(A\cup B)'$?",
      [r"$\{1,9\}$", r"$\{1,4,6,8,9,10\}$", r"$\{1,3,5,7,9\}$", r"$\{1,3,4,5,6,7,8,9,10\}$"],
      r"$A=\{2,3,5,7\}$ and $B=\{2,4,6,8,10\}$, so $A\cup B=\{2,3,4,5,6,7,8,10\}$. The complement is what is left in $U$: $\{1,9\}$. The other options are $A'$, $B'$ and $(A\cap B)'$.",
      only(_c == [1, 9], _c == [1, 4, 6, 8, 9, 10], _c == [1, 3, 5, 7, 9], _c == [1, 3, 4, 5, 6, 7, 8, 9, 10]))
    _tf = list(product([True, False], repeat=2))
    q("11-01.10", 2, r"For all subsets $A$ and $B$ of a universal set, which set is equal to $(A'\cap B)'$?",
      [r"$A\cup B'$", r"$A\cap B'$", r"$A'\cup B$", r"$A\cup B$"],
      r"By De Morgan's law, the complement of an intersection is the union of the complements: $(A'\cap B)'=(A')'\cup B'=A\cup B'$. Both the sets and the sign $\cap$ change.",
      only(*(all((not ((not a) and b)) == t(a, b) for a, b in _tf) for t in (lambda a, b: a or not b, lambda a, b: a and not b, lambda a, b: not a or b, lambda a, b: a or b))))
    q("11-01.10", 2, r"A universal set has 50 elements. $n(A')=28$, $n(B')=30$ and $n(A'\cap B')=15$. What is $n(A\cap B)$?",
      ["7", "35", "43", "13"],
      r"$A'\cup B'$ has $28+30-15=43$ elements. By De Morgan's law it is $(A\cap B)'$, so $n(A\cap B)=50-43=7$. (35 is $n(A\cup B)$, because $A'\cap B'=(A\cup B)'$.)",
      num(next(x for x in range(51) if (50 - 28 - x) + (50 - 30 - x) + x + 15 == 50), 7, 35, 43, 13))

    # ------------------------------------------------------------ 2 Relations and Functions
    q("11-02.2", 1, r"The ordered pairs $(2x+y,\ x-y)$ and $(8,\ 1)$ are equal. What is $xy$?",
      ["6", "5", "8", "2"],
      r"Two ordered pairs are equal only if their first entries are equal and their second entries are equal: $2x+y=8$ and $x-y=1$. Adding, $3x=9$, so $x=3$, $y=2$ and $xy=6$.",
      num(next(x * y for x in range(-20, 21) for y in range(-20, 21) if (2 * x + y, x - y) == (8, 1)), 6, 5, 8, 2))
    q("11-02.2", 2, r"$(1,p)$, $(2,q)$ and $(3,r)$ are three elements of $A\times B$, where $p$, $q$ and $r$ are all different. If $A\times B$ has fewer than 12 elements, how many elements does it have?",
      ["9", "3", "6", "10"],
      r"$A$ contains 1, 2, 3 and $B$ contains $p$, $q$, $r$, so each has at least 3 elements. If either had 4 or more, $n(A\times B)=n(A)\,n(B)$ would be at least 12. So both have exactly 3 elements and $A\times B$ has 9. It pairs every element of $A$ with every element of $B$, not just 1 with $p$, 2 with $q$ and 3 with $r$.",
      only(*({m * n for m in range(3, 20) for n in range(3, 20) if m * n < 12} == {k} for k in (9, 3, 6, 10))))
    q("11-02.2", 3, r"$A$ has 5 elements, $B$ has 6 elements, and $A\cap B$ has 2 elements. How many elements does $(A\times B)\cap(B\times A)$ have?",
      ["4", "2", "30", "60"],
      r"If $(x,y)$ is in both products, then $x\in A$ and $x\in B$, and also $y\in B$ and $y\in A$. So both $x$ and $y$ are in $A\cap B$. There are 2 choices for each, giving $2\times2=4$ pairs.",
      num(len(set(product(range(5), range(3, 9))) & set(product(range(3, 9), range(5)))), 4, 2, 30, 60))
    _dom = {x for x in range(1, 100) for y in range(1, 100) if x + 3 * y == 12}
    q("11-02.3", 2, r"A relation $R$ on $\mathbb{N}=\{1,2,3,\ldots\}$ is $R=\{(x,y):x+3y=12\}$. What is the domain of $R$?",
      [r"$\{3,6,9\}$", r"$\{1,2,3\}$", r"$\{3,6,9,12\}$", r"$\{0,3,6,9,12\}$"],
      r"Put $y=1,2,3$ to get $x=9,6,3$. $y=4$ gives $x=0$, which is not a natural number. So $R=\{(9,1),(6,2),(3,3)\}$. The domain is the set of first entries, $\{3,6,9\}$. $\{1,2,3\}$ is the range.",
      only(_dom == {3, 6, 9}, _dom == {1, 2, 3}, _dom == {3, 6, 9, 12}, _dom == {0, 3, 6, 9, 12}))
    q("11-02.3", 2, r"There are exactly 1024 relations from a set $A$ to a set $B$. $B$ has more than one element, and $A$ has more elements than $B$. How many elements does $A$ have?",
      ["5", "10", "32", "2"],
      r"There are $2^{mn}$ relations from a set with $m$ elements to a set with $n$ elements. $1024=2^{10}$, so $mn=10$. With $n>1$ and $m>n$, we get $m=5$ and $n=2$.",
      num(next(m for m in range(1, 20) for n in range(2, m) if 2 ** (m * n) == 1024), 5, 10, 32, 2))

    # ------------------------------------------------------------ 3 Trigonometric Functions
    q("11-03.2", 2, "What is the smaller angle, in radians, between the hour hand and the minute hand of a clock at 3:40?",
      [r"$\dfrac{13\pi}{18}$", r"$\dfrac{5\pi}6$", r"$\dfrac{2\pi}3$", r"$\dfrac{11\pi}{18}$"],
      r"Measured from 12, the minute hand is at $40\times6^\circ=240^\circ$. The hour hand has moved $3\frac23$ hours, so it is at $3\frac23\times30^\circ=110^\circ$. The angle is $130^\circ=130\times\dfrac\pi{180}=\dfrac{13\pi}{18}$. ($\dfrac{5\pi}6$ comes from leaving the hour hand at 3.)",
      num(abs((220 * 2 * pi / 60) % (2 * pi) - 220 * 2 * pi / 720), 13 * pi / 18, 5 * pi / 6, 2 * pi / 3, 11 * pi / 18))
    q("11-03.2", 2, "A wire of length 20 cm is bent to form the complete boundary of a sector of a circle of radius 4 cm. What is the angle of the sector at the centre?",
      ["3 radians", "5 radians", "2.5 radians", "3 degrees"],
      r"The boundary is two radii and the arc, so the arc is $20-2\times4=12$ cm. The angle is $\theta=\dfrac lr=\dfrac{12}4=3$ radians, which is about $172^\circ$. The formula $l=r\theta$ gives radians, not degrees.",
      only(*(abs(2 * 4 + 2 * pi * 4 * t / (2 * pi) - 20) < 1e-9 for t in (3, 5, 2.5, pi / 60))))
    q("11-03.2", 1, r"An angle of $-1000^\circ$ has the same terminal side as which angle?",
      [r"$\dfrac{4\pi}9$", r"$\dfrac{5\pi}9$", r"$\dfrac{14\pi}9$", r"$\dfrac{8\pi}9$"],
      r"Adding full turns does not change the terminal side: $-1000^\circ+3\times360^\circ=80^\circ$. In radians, $80\times\dfrac\pi{180}=\dfrac{4\pi}9$. The minus sign means a clockwise turn, so $1000^\circ-720^\circ=280^\circ=\dfrac{14\pi}9$ is not the same direction.",
      only(*(abs(cos(radians(-1000)) - cos(k * pi / 9)) + abs(sin(radians(-1000)) - sin(k * pi / 9)) < 1e-9 for k in (4, 5, 14, 8))))
    _t = pi + asin(3 / 5)
    q("11-03.3", 2, r"$\sin x=-\dfrac35$ and $x$ lies in the third quadrant. What is $\sec x+\tan x$?",
      [r"$-\dfrac12$", r"$\dfrac12$", r"$2$", r"$-2$"],
      r"$\cos^2x=1-\dfrac9{25}=\dfrac{16}{25}$, and cosine is negative in the third quadrant, so $\cos x=-\dfrac45$. Then $\sec x=-\dfrac54$ and $\tan x=\dfrac34$. The sum is $-\dfrac12$. (Taking $\cos x=\dfrac45$ would wrongly give $\dfrac12$.)",
      num(1 / cos(_t) + tan(_t), -1 / 2, 1 / 2, 2, -2))
    _s = {k: sin(k) for k in (1, 2, 3, 4)}
    q("11-03.3", 2, "The angles are in radians. Which of these is the largest?",
      [r"$\sin2$", r"$\sin1$", r"$\sin3$", r"$\sin4$"],
      r"Sine is largest at $\dfrac\pi2\approx1.57$, and equal at equal distances on both sides of it. 2 is about 0.43 away and 1 is about 0.57 away, so $\sin2>\sin1$. 3 is close to $\pi$, so $\sin3$ is small. 4 is between $\pi$ and $\dfrac{3\pi}2$, so $\sin4$ is negative.",
      only(*(_s[k] == max(_s.values()) for k in (2, 1, 3, 4))))
    q("11-03.3", 2, r"For how many integers $k$ is there a real number $x$ with $5\sin x=2k-1$?",
      ["6", "5", "4", "11"],
      r"$\sin x$ takes every value from $-1$ to $1$ and no others. So we need $-5\le2k-1\le5$, that is $-2\le k\le3$. The 6 integers are $-2,-1,0,1,2,3$. The end values count, because $\sin x=1$ and $\sin x=-1$ are possible.",
      num(sum(1 for k in range(-50, 51) if min(5 * sin(i * pi / 1000) for i in range(2000)) - 1e-9 <= 2 * k - 1 <= max(5 * sin(i * pi / 1000) for i in range(2000)) + 1e-9), 6, 5, 4, 11))

    # ------------------------------------------------------------ 4 Complex Numbers
    q("11-04.2", 1, r"$x$ and $y$ are real numbers with $(x+2y)+(2x-y)i=4+3i$. What is $x^2+y^2$?",
      ["5", "3", "25", "7"],
      r"Two complex numbers are equal only if their real parts are equal and their imaginary parts are equal: $x+2y=4$ and $2x-y=3$. So $x=2$, $y=1$ and $x^2+y^2=5$.",
      num(next(x * x + y * y for x in range(-20, 21) for y in range(-20, 21) if complex(x + 2 * y, 2 * x - y) == 4 + 3j), 5, 3, 25, 7))
    _z = 7 - (-9) ** .5
    q("11-04.2", 1, r"Let $z=7-\sqrt{-9}$. Which statement is TRUE?",
      [r"$\operatorname{Re}z=7$ and $\operatorname{Im}z=-3$", r"$\operatorname{Re}z=7$ and $\operatorname{Im}z=-3i$", r"$\operatorname{Re}z=7$ and $\operatorname{Im}z=3$", r"$\operatorname{Re}z=10$ and $\operatorname{Im}z=0$"],
      r"$\sqrt{-9}=3i$, so $z=7-3i=7+(-3)i$. In $a+ib$, the imaginary part is the real number $b$, without the $i$. Here $b=-3$.",
      only(*(abs(_z.real - a) + abs(_z.imag - b) < 1e-9 for a, b in ((7, -3), (7, -3j), (7, 3), (10, 0)))))
    _ks = [k for k in range(-50, 51) if k * k - 4 == 0 and k * k - 5 * k + 6 != 0]
    q("11-04.2", 2, r"For which real values of $k$ is $(k^2-5k+6)+(k^2-4)i$ a real number different from 0?",
      ["$k=-2$ only", "$k=2$ only", "$k=2$ or $k=-2$", "$k=3$ only"],
      r"The number is real when its imaginary part is 0: $k^2-4=0$, so $k=\pm2$. At $k=2$ the real part $4-10+6$ is also 0, so the number is 0. At $k=-2$ it is $4+10+6=20$. ($k=3$ makes the real part 0, not the imaginary part.)",
      only(_ks == [-2], _ks == [2], _ks == [-2, 2], _ks == [3]))
    q("11-04.3", 1, r"What is the value of $\sqrt{-4}\times\sqrt{-9}$?",
      ["$-6$", "$6$", "$6i$", "$-6i$"],
      r"$\sqrt{-4}=2i$ and $\sqrt{-9}=3i$, so the product is $6i^2=-6$. The rule $\sqrt a\,\sqrt b=\sqrt{ab}$ cannot be used when both $a$ and $b$ are negative. It would wrongly give $\sqrt{36}=6$.",
      only(*(abs((-4) ** .5 * (-9) ** .5 - o) < 1e-9 for o in (-6, 6, 6j, -6j))))
    q("11-04.5", 1, r"The point $P$ represents $-\sqrt3+i$ in the Argand plane, and $O$ is the origin. What angle does $OP$ make with the positive real axis, measured anticlockwise?",
      [r"$\dfrac{5\pi}6$", r"$\dfrac{2\pi}3$", r"$\dfrac\pi6$", r"$\dfrac{11\pi}6$"],
      r"$P=(-\sqrt3,1)$ is in the second quadrant. $r=\sqrt{3+1}=2$, so $\cos\theta=-\dfrac{\sqrt3}2$ and $\sin\theta=\dfrac12$, which gives $\theta=\pi-\dfrac\pi6=\dfrac{5\pi}6$. From $\tan\theta=-\dfrac1{\sqrt3}$ alone we could wrongly choose $\dfrac{11\pi}6$, which is in the fourth quadrant.",
      num(phase(-sqrt(3) + 1j), 5 * pi / 6, 2 * pi / 3, pi / 6, 11 * pi / 6))

    # ------------------------------------------------------------ 5 Linear Inequalities
    q("11-05.2", 1, "Which of these is a strict linear inequality in two variables?",
      ["$3x-5y<7$", r"$3x-5y\le7$", "$xy>7$", "$3x-5<7$"],
      r"'Strict' means that equality is not allowed: the sign is $<$ or $>$. 'Linear in two variables' means the form $ax+by$ with $a$ and $b$ both non-zero. $xy>7$ is strict but has the product $xy$, so it is not linear. $3x-5<7$ has only one variable.",
      "NCERT 11-05.2: Inequalities (5), (6), (9), (10) and (14) are strict inequalities while inequalities (7), (8)")
    _buy = {(x, y) for x in range(40) for y in range(60) if 500 - 35 * x - 12 * y >= 60}
    _same = lambda t: {(x, y) for x in range(40) for y in range(60) if t(35 * x + 12 * y)} == _buy
    q("11-05.2", 1, "Meera has ₹500. She buys $x$ notebooks at ₹35 each and $y$ pens at ₹12 each, and she must have at least ₹60 left for the bus. Which inequality describes this?",
      [r"$35x+12y\le440$", r"$35x+12y<440$", r"$35x+12y\ge440$", r"$35x+12y\le560$"],
      r"She can spend at most $500-60=440$ rupees, so $35x+12y\le440$. Equality is allowed: having exactly ₹60 left is fine, for example with 4 notebooks and 25 pens.",
      only(_same(lambda s: s <= 440), _same(lambda s: s < 440), _same(lambda s: s >= 440), _same(lambda s: s <= 560)))
    _xs, _ys = [2 + F(i, 20) for i in range(60)], [-1 + F(i, 20) for i in range(1, 81)]
    _d = [x - y for x in _xs for y in _ys]
    _lo, _hi = min(_d) == -1, max(_d) < 6 and max(_d) >= 6 - F(1, 10)
    q("11-05.2", 3, r"$x$ and $y$ are real numbers with $2\le x<5$ and $-1<y\le3$. Which inequality describes exactly the possible values of $x-y$?",
      [r"$-1\le x-y<6$", r"$-1<x-y\le6$", r"$-1\le x-y\le6$", r"$1<x-y<8$"],
      r"$-1<y\le3$ gives $-3\le-y<1$, because multiplying by $-1$ reverses the signs. Adding $2\le x<5$ gives $-1\le x-y<6$. The value $-1$ is reached at $x=2$, $y=3$. The value 6 would need $x=5$ or $y=-1$, which are not allowed. ($1<x-y<8$ comes from adding instead of subtracting.)",
      only(_lo and _hi, not _lo, _lo and max(_d) == 6, min(_d) > 1))

    # ------------------------------------------------------------ 6 Permutations and Combinations
    q("11-06.2", 2, "A code has 4 letters, each chosen from A, B, C, D, E. A letter may be used more than once, but two letters next to each other must be different. How many such codes are there?",
      ["320", "625", "120", "500"],
      r"The first letter can be any of 5. Each later letter can be anything except the one just before it: 4 choices each. By the multiplication principle, there are $5\times4\times4\times4=320$ codes. (120 would mean that no letter is ever repeated.)",
      num(sum(1 for c in product("ABCDE", repeat=4) if all(a != b for a, b in zip(c, c[1:]))), 320, 625, 120, 500))
    q("11-06.2", 2, "There are 4 roads from town P to town Q and 3 roads from Q to town R. In how many ways can Arun go from P to R through Q and come back to P through Q without using any road twice?",
      ["72", "144", "24", "12"],
      r"Going: $4\times3=12$ ways. Coming back, one road between R and Q is already used, leaving 2, and one road between Q and P is used, leaving 3: $2\times3=6$ ways. The total is $12\times6=72$. ($144$ would allow the same roads again.)",
      num(len(list(permutations(range(4), 2))) * len(list(permutations(range(3), 2))), 72, 144, 24, 12))

    # ------------------------------------------------------------ 8 Sequences and Series
    _a = [3, 5]
    while len(_a) < 100:
        _a.append(_a[-1] - _a[-2])
    q("11-08.2", 2, r"A sequence has $a_1=3$, $a_2=5$ and $a_n=a_{n-1}-a_{n-2}$ for $n>2$. What is $a_{100}$?",
      ["$-3$", "$3$", "$-5$", "$2$"],
      r"Write a few terms: $3,5,2,-3,-5,-2,3,5,\ldots$. The sequence repeats every 6 terms. As $100=6\times16+4$, $a_{100}=a_4=-3$.",
      num(_a[99], -3, 3, -5, 2))
    q("11-08.2", 1, r"The $n$th term of a sequence is $a_n=n^2-12n+20$. How many terms of the sequence are negative?",
      ["7", "9", "8", "5"],
      r"$a_n=(n-2)(n-10)$, which is negative for $2<n<10$. So $n=3,4,\ldots,9$: 7 terms. $a_2$ and $a_{10}$ are zero, so they are not negative.",
      num(sum(1 for n in range(1, 500) if n * n - 12 * n + 20 < 0), 7, 9, 8, 5))
    q("11-08.3", 2, r"What is the sum of the series $\displaystyle\sum_{k=1}^{99}\frac1{\sqrt k+\sqrt{k+1}}$?",
      ["9", "10", "99", r"$\sqrt{99}-1$"],
      r"Multiply the top and bottom of each term by $\sqrt{k+1}-\sqrt k$: the term becomes $\sqrt{k+1}-\sqrt k$. In the sum $(\sqrt2-\sqrt1)+(\sqrt3-\sqrt2)+\cdots+(\sqrt{100}-\sqrt{99})$ everything cancels except $\sqrt{100}-\sqrt1=9$.",
      num(sum(1 / (sqrt(k) + sqrt(k + 1)) for k in range(1, 100)), 9, 10, 99, sqrt(99) - 1))
    q("11-08.3", 2, r"What is the sum of the series $-1^2+2^2-3^2+4^2-\cdots-19^2+20^2$?",
      ["210", "$-210$", "190", "2870"],
      r"Take the terms in pairs: $(2^2-1^2)+(4^2-3^2)+\cdots+(20^2-19^2)$. Since $a^2-b^2=(a-b)(a+b)$ and $a-b=1$ in each pair, this is $(2+1)+(4+3)+\cdots+(20+19)=1+2+\cdots+20=210$.",
      num(sum((-1) ** k * k * k for k in range(1, 21)), 210, -210, 190, 2870))
    q("11-08.4", 2, "Three numbers in G.P. have sum 26 and product 216. What is the largest of them?",
      ["18", "12", "6", "54"],
      r"Call them $\dfrac ar,\,a,\,ar$. The product is $a^3=216$, so $a=6$. Then $\dfrac6r+6r=20$, or $3r^2-10r+3=0$, so $r=3$ or $\dfrac13$. The numbers are 2, 6 and 18.",
      num(next(c for a in range(1, 27) for b in range(a, 27) for c in range(b, 27) if a + b + c == 26 and a * b * c == 216 and b * b == a * c), 18, 12, 6, 54))
    q("11-08.5", 2, r"$a$ and $b$ are positive numbers with $ab=36$. What is the smallest possible value of $4a+b$?",
      ["24", "30", "12", "20"],
      r"The arithmetic mean is at least the geometric mean, so $\dfrac{4a+b}2\ge\sqrt{4a\cdot b}=\sqrt{144}=12$ and $4a+b\ge24$. Equality holds when $4a=b$, that is $a=3$, $b=12$. Taking $a=b=6$ gives only 30.",
      num(min(4 * i / 1000 + 36000 / i for i in range(1, 40000)), 24, 30, 12, 20))
    q("11-08.5", 2, "One positive number is 9 times another. Their arithmetic mean is 6 more than their geometric mean. What is the larger number?",
      ["27", "15", "9", "18"],
      r"Let the numbers be $x$ and $9x$. The A.M. is $5x$ and the G.M. is $\sqrt{9x^2}=3x$. So $5x-3x=6$, $x=3$, and the larger number is 27. (15 is the A.M. and 9 is the G.M.)",
      num(next(9 * x for x in range(1, 100) if (x + 9 * x) / 2 - sqrt(x * 9 * x) == 6), 27, 15, 9, 18))
    _h, _tot = 10., 10.
    for _ in range(200):
        _h *= .6
        _tot += 2 * _h
    q("11-08.6", 2, r"A ball is dropped from a height of 10 m. After each bounce it rises to $\dfrac35$ of the height it fell from. What is the total distance it travels before coming to rest?",
      ["40 m", "25 m", "50 m", "30 m"],
      r"It first falls 10 m. Then it goes up and down 6 m, up and down 3.6 m, and so on: $10+2(6+3.6+2.16+\cdots)$. The infinite G.P. has sum $\dfrac6{1-\frac35}=15$, so the total is $10+30=40$ m. ($25$ counts each height once, and $50$ counts the first drop twice.)",
      num(_tot, 40, 25, 50, 30))

    # ------------------------------------------------------------ 9 Straight Lines
    q("11-09.2", 2, "Two lines have slopes $2$ and $-3$. What is the acute angle between them?",
      [r"$45^\circ$", r"$30^\circ$", r"$60^\circ$", r"$75^\circ$"],
      r"$\tan\theta=\left|\dfrac{m_2-m_1}{1+m_1m_2}\right|=\left|\dfrac{-3-2}{1-6}\right|=1$, so the acute angle is $45^\circ$.",
      num(180 - (degrees(atan(2)) + degrees(atan(3))), 45, 30, 60, 75))
    _perp = lambda k: 3 * 4 + (1 - k) * (1 - 3) == 0
    q("11-09.2", 2, r"The line through $(2,k)$ and $(5,1)$ is perpendicular to the line through $(0,3)$ and $(4,1)$. What is $k$?",
      ["$-5$", "$7$", r"$\dfrac52$", "$5$"],
      r"The second line has slope $\dfrac{1-3}{4-0}=-\dfrac12$. A perpendicular line has slope $2$, since the product must be $-1$. So $\dfrac{1-k}{5-2}=2$, which gives $k=-5$. ($k=\dfrac52$ makes the lines parallel.)",
      only(*(_perp(k) for k in (-5, 7, F(5, 2), 5))))
    q("11-09.4", 1, r"What is the distance of the point $(-1,1)$ from the line $\dfrac x3+\dfrac y4=1$?",
      ["2.6", "2.2", "13", "1.4"],
      r"First write the line as $4x+3y-12=0$. The distance is $\dfrac{|4(-1)+3(1)-12|}{\sqrt{4^2+3^2}}=\dfrac{13}5=2.6$. (2.2 comes from using $+12$, and 13 from not dividing by 5.)",
      num(min(sqrt((3 - 3 * t / 1e4 + 1) ** 2 + (4 * t / 1e4 - 1) ** 2) for t in range(-20000, 20001)), 2.6, 2.2, 13, 1.4))
    _on = {F(i, 2) for i in range(-60, 61) if (3 * F(i, 2) + 6) ** 2 == 9 * 25}
    q("11-09.4", 2, r"Which points on the x-axis are at a distance of 3 units from the line $3x-4y+6=0$?",
      ["$(3,0)$ and $(-7,0)$", "$(3,0)$ only", "$(1,0)$ and $(-5,0)$", "$(7,0)$ and $(-3,0)$"],
      r"For a point $(a,0)$, $\dfrac{|3a+6|}5=3$, so $|3a+6|=15$. Then $3a+6=15$ gives $a=3$, and $3a+6=-15$ gives $a=-7$. There is one point on each side of the line.",
      only(_on == {3, -7}, _on == {3}, _on == {1, -5}, _on == {7, -3}))

    # ------------------------------------------------------------ 10 Conic Sections
    q("11-10.2", 2, r"Every line on the surface of a double cone makes an angle of $40^\circ$ with the axis. A plane that does not pass through the vertex makes an angle of $65^\circ$ with the axis. In which curve does it cut the cone?",
      ["An ellipse", "A parabola", "A hyperbola", "A circle"],
      r"Compare the angle $\beta=65^\circ$ of the plane with the angle $\alpha=40^\circ$ of the cone. When $\alpha<\beta<90^\circ$, the plane cuts right across one half of the cone in a closed curve, an ellipse. It is a circle only when $\beta=90^\circ$.",
      only(*(conic(40, 65) == s for s in ("ellipse", "parabola", "hyperbola", "circle"))))
    q("11-10.2", 2, r"Every line on the surface of a double cone makes an angle of $35^\circ$ with the axis. A plane that does not pass through the vertex makes an angle $\beta$ with the axis, and it cuts both halves (nappes) of the cone. Which value of $\beta$ is possible?",
      [r"$20^\circ$", r"$35^\circ$", r"$50^\circ$", r"$90^\circ$"],
      r"The plane meets both nappes only when it is steeper than the sides of the cone, that is $\beta<35^\circ$. The curve is then a hyperbola, with one branch on each nappe. $35^\circ$ gives a parabola, $50^\circ$ an ellipse and $90^\circ$ a circle, each on one nappe only.",
      only(*(conic(35, b) == "hyperbola" for b in (20, 35, 50, 90))))
    q("11-10.2", 2, r"Every line on the surface of a double cone makes an angle of $50^\circ$ with the axis. A plane passes through the vertex and makes an angle of $30^\circ$ with the axis. What does the plane have in common with the cone?",
      ["A pair of intersecting lines", "One point", "One straight line", "A hyperbola"],
      r"The plane goes through the vertex, so the section is a special (degenerate) one. Since $30^\circ<50^\circ$, the plane passes inside the cone and cuts its surface along two lines that meet at the vertex. If the angle were $50^\circ$ it would touch the cone along one line, and if it were more, it would meet the cone at the vertex only.",
      only(*(conic(50, 30, True) == s for s in ("pair of lines", "point", "line", "hyperbola"))))
    q("11-10.5", 2, "$A$ is $(-3,0)$ and $B$ is $(3,0)$. A point $P$ moves so that $PA+PB=10$. What is the largest possible area of triangle $PAB$?",
      ["12", "15", "24", "6"],
      r"$P$ moves on an ellipse with foci $A$ and $B$. $2a=10$ and $c=3$, so $a=5$ and $b=\sqrt{25-9}=4$. The base $AB$ is 6, and the greatest height is $b=4$, at the end of the minor axis. The area is $\dfrac12\times6\times4=12$.",
      num(max(sqrt(max(0, 8 * (8 - 6) * (8 - i / 1000) * (8 - 10 + i / 1000))) for i in range(2000, 8001)), 12, 15, 24, 6))
    _dif = lambda f: [abs(sqrt((x - f[0]) ** 2 + (y - f[1]) ** 2) - sqrt((x + f[0]) ** 2 + (y + f[1]) ** 2)) for x, y in [(t, 3 * sqrt(1 + t * t / 16)) for t in range(9)]]
    _foc = lambda f: max(_dif(f)) - min(_dif(f)) < 1e-9
    q("11-10.6", 1, r"Which points are the foci of the hyperbola $\dfrac{y^2}9-\dfrac{x^2}{16}=1$?",
      [r"$(0,\pm5)$", r"$(\pm5,0)$", r"$(0,\pm\sqrt7)$", r"$(0,\pm4)$"],
      r"The $y^2$ term is positive, so the transverse axis and the foci are on the y-axis. Here $a^2=9$, $b^2=16$ and $c^2=a^2+b^2=25$, so the foci are $(0,\pm5)$. ($c^2=a^2-b^2$ is for the ellipse, not the hyperbola.)",
      only(_foc((0, 5)), _foc((5, 0)), _foc((0, sqrt(7))), _foc((0, 4))))
    q("11-10.6", 2, r"A hyperbola has foci $(\pm6,0)$ and eccentricity 2. What is the length of its latus rectum?",
      ["18", "9", r"$6\sqrt3$", "54"],
      r"$c=6$ and $e=\dfrac ca=2$, so $a=3$ and $b^2=c^2-a^2=27$. The latus rectum is $\dfrac{2b^2}a=\dfrac{54}3=18$. (9 is only half of it, and $6\sqrt3$ is the conjugate axis $2b$.)",
      num(2 * next(y / 1000 for y in range(1, 100000) if sqrt(12 ** 2 + (y / 1000) ** 2) - y / 1000 <= 6), 18, 9, 6 * sqrt(3), 54))

    # ------------------------------------------------------------ 11 Three Dimensional Geometry
    _pl = {"XY": lambda p: p[2] == 0, "YZ": lambda p: p[0] == 0, "ZX": lambda p: p[1] == 0}
    _yaxis = lambda *n: all((all(_pl[k](p) for k in n)) == (p[0] == p[2] == 0) for p in product(range(-2, 3), repeat=3))
    q("11-11.2", 1, "Which two coordinate planes meet in the y-axis?",
      ["The XY-plane and the YZ-plane", "The YZ-plane and the ZX-plane", "The XY-plane and the ZX-plane", "No two of them: the coordinate planes meet only at the origin"],
      r"A plane contains the two axes in its name. The y-axis is in both the XY-plane and the YZ-plane, so they meet along it. The ZX-plane cuts the y-axis only at the origin. Any two coordinate planes meet along a whole line, not at one point.",
      only(_yaxis("XY", "YZ"), _yaxis("YZ", "ZX"), _yaxis("XY", "ZX"), not any(_yaxis(*n) for n in combinations(_pl, 2))))
    q("11-11.2", 2, "Take away the ZX-plane and keep only the XY-plane and the YZ-plane. Into how many parts do these two planes divide space?",
      ["4", "8", "6", "3"],
      r"The three coordinate planes divide space into 8 octants. The ZX-plane separates the octants with $y>0$ from those with $y<0$. Without it they join in pairs, leaving $8\div2=4$ parts, decided only by the signs of $x$ and $z$.",
      num(len({(x > 0, z > 0) for x, y, z in product((-1, 1), repeat=3)}), 4, 8, 6, 3))
    _seg = {tuple(c > 0 for c in p) for p in [(1 - 4 * t, 2 - 4 * t, 3 + 2 * t) for t in [i / 1000 for i in range(1001)]] if all(p)}
    q("11-11.2", 3, "A straight path goes from $(1,2,3)$ to $(-3,-2,5)$. Through how many octants does it pass?",
      ["3", "2", "4", "1"],
      r"The path enters a new octant each time it crosses a coordinate plane. $z$ stays positive, $x$ changes sign once and $y$ changes sign once. $x$ becomes 0 a quarter of the way along ($1$ to $-3$), and $y$ becomes 0 half-way ($2$ to $-2$). These are different moments, so there are 2 crossings and 3 octants. If it crossed both planes together, it would pass through only 2.",
      num(len(_seg), 3, 2, 4, 1))
    q("11-11.3", 2, "Planes parallel to the coordinate planes are drawn through the points $(2,-3,5)$ and $(6,1,-1)$. They form a rectangular box. What is its volume?",
      ["96", "64", "32", "14"],
      r"The planes are $x=2$ and $x=6$, $y=-3$ and $y=1$, $z=5$ and $z=-1$. Coordinates are distances from the coordinate planes with a sign, so the edges are $4$, $1-(-3)=4$ and $5-(-1)=6$. The volume is $4\times4\times6=96$.",
      num(sum(1 for x in range(-10, 10) for y in range(-10, 10) for z in range(-10, 10) if 2 < x + .5 < 6 and -3 < y + .5 < 1 and -1 < z + .5 < 5), 96, 64, 32, 14))

    # ------------------------------------------------------------ 12 Limits and Derivatives
    _v = lambda t: (5 * (t + 1e-6) ** 2 - 5 * (t - 1e-6) ** 2) / 2e-6
    q("11-12.2", 2, r"A stone falls $5t^2$ metres in the first $t$ seconds. Its average velocity between $t=1$ and $t=4$ is equal to its velocity at which instant?",
      ["$t=2.5$ s", "$t=2$ s", "$t=3$ s", "$t=1.5$ s"],
      r"The average velocity is $\dfrac{5\cdot4^2-5\cdot1^2}{4-1}=\dfrac{75}3=25$ m/s. The velocity at time $t$ is the limit of $\dfrac{5(t+h)^2-5t^2}h=10t+5h$ as $h\to0$, which is $10t$. So $10t=25$ and $t=2.5$ s.",
      only(*(abs(_v(t) - 25) < 1e-3 for t in (2.5, 2, 3, 1.5))))
    _s = lambda t: 3 * t * t
    q("11-12.2", 1, "The average velocity of a car was measured over shorter and shorter intervals ending or starting at $t=3$ s:\nfrom 2.9 s to 3 s: 17.7 m/s\nfrom 2.99 s to 3 s: 17.97 m/s\nfrom 3 s to 3.01 s: 18.03 m/s\nfrom 3 s to 3.1 s: 18.3 m/s\nWhich value do these measurements suggest for the velocity at $t=3$ s?",
      ["18 m/s", "17.97 m/s", "18.03 m/s", "18.3 m/s"],
      r"The velocity at an instant is the value that the average velocities approach as the interval shrinks to zero. From the left they rise ($17.7,\ 17.97,\ldots$) and from the right they fall ($18.3,\ 18.03,\ldots$), both towards 18. The numbers 17.97 and 18.03 are still averages over intervals of 0.01 s.",
      only(*(all(abs((_s(3 + h) - _s(3)) / h - m) < 1e-6 for h, m in ((-.1, 17.7), (-.01, 17.97), (.01, 18.03), (.1, 18.3))) and abs((_s(3 + 1e-7) - _s(3)) / 1e-7 - v) < 1e-4 for v in (18, 17.97, 18.03, 18.3))))
    _hs = [F(1, 3), F(2), F(-1, 2), F(5)]
    _chord = lambda f: all(((1 + h) ** 3 - 1) / h == f(h) for h in _hs)
    q("11-12.2", 2, r"$P(1,1)$ and $Q(1+h,\,(1+h)^3)$ are two points on the curve $y=x^3$, with $h\ne0$. What is the slope of the line $PQ$?",
      ["$3+3h+h^2$", "$3$", "$3h+3h^2+h^3$", "$3+h^2$"],
      r"Slope $=\dfrac{(1+h)^3-1}{(1+h)-1}=\dfrac{3h+3h^2+h^3}h=3+3h+h^2$. As $h\to0$, $Q$ moves towards $P$ and this approaches 3, which is the slope of the tangent at $P$, that is, the derivative at $x=1$. The line $PQ$ itself does not have slope 3 in general.",
      only(_chord(lambda h: 3 + 3 * h + h * h), _chord(lambda h: 3), _chord(lambda h: 3 * h + 3 * h * h + h ** 3), _chord(lambda h: 3 + h * h)))
    q("11-12.3", 2, r"$f(x)=kx+1$ for $x<2$, $f(2)=7$, and $f(x)=x^2-k$ for $x>2$. For which value of $k$ does $\displaystyle\lim_{x\to2}f(x)$ exist?",
      ["$1$", "$3$", "$-3$", "No value of $k$"],
      r"The left limit is $2k+1$ and the right limit is $4-k$. They must be equal: $2k+1=4-k$, so $k=1$ and the limit is 3. The value $f(2)=7$ does not matter, because a limit depends only on values near 2, not at 2. ($k=3$ comes from making the left limit equal to $f(2)$.)",
      only(*(k is not None and abs((k * (2 - 1e-9) + 1) - ((2 + 1e-9) ** 2 - k)) < 1e-6 for k in (1, 3, -3, None))))
    q("11-12.3", 2, r"What is $\displaystyle\lim_{x\to0}\frac{\sqrt{1+3x}-\sqrt{1-x}}x$?",
      ["2", "4", "1", "0"],
      r"Multiply the top and bottom by $\sqrt{1+3x}+\sqrt{1-x}$. The top becomes $(1+3x)-(1-x)=4x$, so the expression is $\dfrac4{\sqrt{1+3x}+\sqrt{1-x}}$. As $x\to0$ this tends to $\dfrac4{1+1}=2$.",
      num(two_sided(lambda x: (sqrt(1 + 3 * x) - sqrt(1 - x)) / x), 2, 4, 1, 0))
    q("11-12.4", 2, r"$x^\circ$ means $x$ degrees. What is $\displaystyle\lim_{x\to0}\frac{\sin x^\circ}x$?",
      [r"$\dfrac\pi{180}$", r"$1$", r"$\dfrac{180}\pi$", r"$0$"],
      r"The result $\displaystyle\lim_{\theta\to0}\frac{\sin\theta}\theta=1$ is true only when $\theta$ is in radians. Here $x^\circ=\dfrac{\pi x}{180}$ radians, so $\dfrac{\sin x^\circ}x=\dfrac\pi{180}\cdot\dfrac{\sin(\pi x/180)}{\pi x/180}\to\dfrac\pi{180}$.",
      num(two_sided(lambda x: sin(radians(x)) / x, h=1e-3), pi / 180, 1, 180 / pi, 0))
    q("11-12.4", 2, r"What is $\displaystyle\lim_{x\to\pi}\frac{\sin x}{\pi^2-x^2}$?",
      [r"$\dfrac1{2\pi}$", r"$-\dfrac1{2\pi}$", "$1$", r"$\dfrac1\pi$"],
      r"Put $t=\pi-x$, so $t\to0$. Then $\sin x=\sin(\pi-t)=\sin t$ and $\pi^2-x^2=(\pi-x)(\pi+x)=t(2\pi-t)$. The limit is $\displaystyle\lim_{t\to0}\frac{\sin t}t\cdot\frac1{2\pi-t}=\frac1{2\pi}$.",
      num(two_sided(lambda x: sin(x) / (pi ** 2 - x * x), pi), 1 / (2 * pi), -1 / (2 * pi), 1, 1 / pi))
    q("11-12.6", 2, r"What is $\displaystyle\lim_{x\to e}\frac{\log_ex-1}{x-e}$?",
      [r"$\dfrac1e$", "$1$", "$e$", "$0$"],
      r"Put $x=e+h$. Then $\log_ex-1=\log_e(e+h)-\log_ee=\log_e\left(1+\dfrac he\right)$. So the expression is $\dfrac1e\cdot\dfrac{\log_e(1+h/e)}{h/e}$, and since $\displaystyle\lim_{t\to0}\frac{\log_e(1+t)}t=1$, the limit is $\dfrac1e$.",
      num(two_sided(lambda x: (log(x) - 1) / (x - e), e), 1 / e, 1, e, 0))

    # ------------------------------------------------------------ 13 Statistics
    q("11-13.2", 1, "Which of these is NOT a measure of dispersion?",
      ["Median", "Range", "Mean deviation", "Standard deviation"],
      r"A measure of dispersion tells how spread out the data are. Range, quartile deviation, mean deviation and standard deviation do this. The median is a measure of central tendency: it tells where the middle of the data is, not how scattered they are.",
      "NCERT 11-13.2: (i) Range, (ii) Quartile deviation, (iii) Mean deviation, (iv) Standard deviation.")
    _A, _B2 = [48, 50, 50, 52], [10, 50, 50, 90]
    q("11-13.2", 1, "Two students scored these marks in four tests:\nAnil: 48, 50, 50, 52\nBela: 10, 50, 50, 90\nWhich statement is TRUE?",
      ["Their means are equal and their medians are equal, but Bela's marks have the greater dispersion", "Bela's marks have the greater mean and the greater dispersion", "Their means are equal, but Bela has the greater median", "All their measures of dispersion are equal, because their means are equal"],
      r"Both have mean $\dfrac{200}4=50$ and median 50. These do not show that Bela's marks go from 10 to 90 while Anil's stay close to 50. That is why we need a measure of dispersion as well as a measure of central tendency.",
      only(mean(_A) == mean(_B2) and median(_A) == median(_B2) and pstdev(_B2) > pstdev(_A), mean(_B2) > mean(_A), median(_B2) > median(_A), pstdev(_A) == pstdev(_B2)))
    _disp = lambda d: max(d) == min(d) and mean_dev(d, mean(d)) == 0 and pstdev(d) == 0
    q("11-13.2", 2, "For which data is every measure of dispersion equal to 0?",
      ["$7,\\ 7,\\ 7,\\ 7$", "$-2,\\ -1,\\ 1,\\ 2$", "$0,\\ 0,\\ 0,\\ 1$", "$3,\\ -3,\\ 3,\\ -3$"],
      r"Dispersion measures how much the observations differ, so it is 0 only when they are all equal. The data $-2,-1,1,2$ and $3,-3,3,-3$ have mean 0, but the observations are not at the mean, so they do have dispersion.",
      only(_disp([7] * 4), _disp([-2, -1, 1, 2]), _disp([0, 0, 0, 1]), _disp([3, -3, 3, -3])))
    _x = {x for x in range(-50, 80) if max(7, 12, x, 15, 9) - min(7, 12, x, 15, 9) == 11}
    q("11-13.3", 1, "The range of the data 7, 12, $x$, 15, 9 is 11. What are the possible values of $x$?",
      ["4 or 18", "18 only", "4 only", "11 or 26"],
      r"Without $x$ the range is $15-7=8$, so $x$ must be the new maximum or the new minimum. If it is the maximum, $x-7=11$ and $x=18$. If it is the minimum, $15-x=11$ and $x=4$.",
      only(_x == {4, 18}, _x == {18}, _x == {4}, _x == {11, 26}))
    q("11-13.3", 2, "In group P the lowest mark is 35 and the range is 20. In group Q the highest mark is 62 and the range is 15. What is the range of the marks of both groups taken together?",
      ["27", "35", "20", "7"],
      r"In P the highest mark is $35+20=55$. In Q the lowest mark is $62-15=47$. Taken together, the lowest is 35 and the highest is 62, so the range is $62-35=27$. Ranges cannot simply be added.",
      num((lambda d: max(d) - min(d))([35, 35 + 20, 62, 62 - 15]), 27, 35, 20, 7))
    q("11-13.3", 2, r"The range of $x_1,x_2,\ldots,x_n$ is 12. What is the range of $5-3x_1,\ 5-3x_2,\ \ldots,\ 5-3x_n$?",
      ["36", "$-36$", "$-31$", "41"],
      r"The largest new value comes from the smallest $x$, and the smallest new value from the largest $x$. The range is $(5-3x_{\min})-(5-3x_{\max})=3(x_{\max}-x_{\min})=3\times12=36$. Adding 5 moves all values together and does not change the range, and a range is never negative.",
      num((lambda d: max(d) - min(d))([5 - 3 * x for x in (4, 9, 10, 16)]), 36, -36, -31, 41))
    _fd = [1] * 2 + [3] * 3 + [5] * 3 + [7] * 2
    q("11-13.4", 2, "The value 1 occurs 2 times, 3 occurs 3 times, 5 occurs 3 times and 7 occurs 2 times. What is the mean deviation about the mean?",
      ["1.8", "2", "0", "4.5"],
      r"The mean is $\dfrac{2+9+15+14}{10}=4$. The distances from 4 are $3,1,1,3$, with frequencies $2,3,3,2$. So the mean deviation is $\dfrac{6+3+3+6}{10}=1.8$. (2 ignores the frequencies, and 0 comes from keeping the minus signs.)",
      num(mean_dev(_fd, sum(_fd) / 10), 1.8, 2, 0, 4.5))
    _obs = [1, 2, 3, 10, 14]
    _best = min((i / 10 for i in range(200)), key=lambda a: mean_dev(_obs, a))
    q("11-13.4", 3, r"The mean deviation about a number $a$ is found for the data 1, 2, 3, 10, 14. For which value of $a$ is it smallest?",
      ["3", "6", "7.5", "10"],
      r"The sum of the distances $|x_i-a|$ is smallest when $a$ is the median, here 3. Try moving $a$ a little to the right of 3: it gets closer to 2 observations but farther from 3, so the sum increases. The sum is $2+1+0+7+11=21$ at $a=3$ and $5+4+3+4+8=24$ at the mean, $a=6$.",
      num(_best, 3, 6, 7.5, 10))

    # ------------------------------------------------------------ 14 Probability
    _S = set(range(1, 7))
    _ev = lambda a, b: not a & b and a | b != _S
    q("11-14.1", 2, "A die is thrown once. Which two events are mutually exclusive but not exhaustive?",
      ["'A prime number' and 'a multiple of 4'", "'An odd number' and 'an even number'", "'A prime number' and 'an odd number'", "'A number less than 5' and 'a number greater than 3'"],
      r"Mutually exclusive events cannot happen together, and exhaustive events cover all outcomes. $\{2,3,5\}$ and $\{4\}$ have nothing in common, but 1 and 6 are in neither. Odd and even are both exclusive and exhaustive. Prime and odd share 3 and 5. $\{1,2,3,4\}$ and $\{4,5,6\}$ share 4.",
      only(_ev({2, 3, 5}, {4}), _ev({1, 3, 5}, {2, 4, 6}), _ev({2, 3, 5}, {1, 3, 5}), _ev({1, 2, 3, 4}, {4, 5, 6})))
    _D = list(product(range(1, 7), repeat=2))
    _not = lambda t: all((not (a % 2 == 0 and b % 2 == 0)) == bool(t(a, b)) for a, b in _D)
    q("11-14.1", 2, "Two dice are thrown. $E$ is the event 'both numbers are even'. Which event is 'not $E$'?",
      ["At least one number is odd", "Both numbers are odd", "Exactly one number is odd", "The sum of the numbers is odd"],
      r"'Not $E$' contains every outcome that is not in $E$. If it is false that both are even, then one or both of them are odd. 'Both odd' leaves out outcomes like $(2,3)$. 'Exactly one odd', which is the same as an odd sum, leaves out outcomes like $(3,5)$.",
      only(_not(lambda a, b: a % 2 or b % 2), _not(lambda a, b: a % 2 and b % 2), _not(lambda a, b: a % 2 + b % 2 == 1), _not(lambda a, b: (a + b) % 2)))
    q("11-14.1", 3, "A coin is tossed twice, and the sample space is $\\{HH,HT,TH,TT\\}$. An event with more than one sample point is a compound event. How many different compound events are there?",
      ["11", "12", "16", "4"],
      r"Every subset of the sample space is an event, so there are $2^4=16$ events. The empty set (the impossible event) and the 4 simple events, with one sample point each, are not compound. That leaves $16-1-4=11$.",
      num(sum(1 for r in range(2, 5) for _ in combinations(["HH", "HT", "TH", "TT"], r)), 11, 12, 16, 4))
