"""More Maths questions, Class 12: at least 3 for every topic. Rules: tools/question_bank.py."""
from fractions import Fraction as F
from itertools import permutations, product
from math import asin, atan, cos, e, exp, isclose, log, pi, sin, sqrt, tan

from question_bank import num, only

R3 = lambda a, b, c: rf"$({a},\,{b},\,{c})$"
M = lambda *rows: r"$\begin{bmatrix}" + r"\\".join("&".join(map(str, r)) for r in rows) + r"\end{bmatrix}$"


def slope(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def area(f, a, b, n=20000):
    step = (b - a) / n
    return sum(f(a + (i + .5) * step) for i in range(n)) * step


def anti(f, *claims, points=(.4, .9, 1.3)):
    """only() for integrals: which claim has derivative f at every sample point?"""
    return only(*(all(isclose(slope(c, x), f(x), abs_tol=1e-6, rel_tol=1e-6) for x in points) for c in claims))


def mul(a, b):
    return [[sum(x * y for x, y in zip(r, c)) for c in zip(*b)] for r in a]


def turn(a):
    return [list(r) for r in zip(*a)]


def det(m):
    n = len(m)
    return sum((-1) ** sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n)) * _prod(m[i][p[i]] for i in range(n)) for p in permutations(range(n)))


def _prod(xs):
    out = 1
    for x in xs:
        out *= x
    return out


def lin(*terms):
    """Sum of number * vector."""
    return tuple(sum(k * v[i] for k, v in terms) for i in range(3))


def size(v):
    return sqrt(sum(x * x for x in v))


def gap(p, d, q, s, reach=6, rounds=40):
    """Shortest distance between two lines, by narrowing a search over both parameters."""
    f = lambda t: size(lin((1, p), (t[0], d), (-1, q), (-t[1], s)))
    best, step = (0, 0), reach
    for _ in range(rounds):
        best = min(((best[0] + i * step / 4, best[1] + j * step / 4) for i in range(-4, 5) for j in range(-4, 5)), key=f)
        step /= 2
    return f(best)


def add(q):
    # ------------------------------------------------------------ 3 Matrices
    q("12-03.2", 1, "A matrix has 36 elements. How many different orders can it have?",
      ["9", "5", "36", "18"],
      r"A matrix of order $m\times n$ has $mn$ elements, so $m$ can be any divisor of 36: 1, 2, 3, 4, 6, 9, 12, 18, 36. That gives 9 orders. $4\times9$ and $9\times4$ are different orders, so each counts separately (5 counts such pairs once).",
      num(sum(1 for m in range(1, 37) for n in range(1, 37) if m * n == 36), 9, 5, 36, 18))
    _a = [[i * i - 2 * j for j in range(1, 4)] for i in range(1, 4)]
    q("12-03.2", 1, r"$A=[a_{ij}]$ is a $3\times3$ matrix with $a_{ij}=i^2-2j$. What is $a_{23}-a_{32}$?",
      ["$-7$", "$7$", "$3$", "$0$"],
      r"In $a_{ij}$, $i$ is the row number and $j$ is the column number. $a_{23}=2^2-2(3)=-2$ and $a_{32}=3^2-2(2)=5$. The difference is $-2-5=-7$. Mixing up rows and columns gives $+7$.",
      num(_a[1][2] - _a[2][1], -7, 7, 3, 0))
    _sold = [[100 * i + 7 * j * j for j in range(1, 5)] for i in range(1, 4)]
    _sum = sum(_sold[i][1] for i in range(3))
    q("12-03.2", 2, r"In a $3\times4$ matrix $A=[a_{ij}]$, $a_{ij}$ is the number of books sold by shop $i$ on day $j$. What does $a_{12}+a_{22}+a_{32}$ give?",
      ["The books sold by all three shops together on day 2", "The books sold by shop 2 on the first three days", "The books sold by shop 2 on all four days", "The books sold by all three shops together on days 1 to 3"],
      r"The matrix has 3 rows, one for each shop, and 4 columns, one for each day. In $a_{12}$, $a_{22}$ and $a_{32}$ the column number is always 2, while the row number goes through all the shops. So we are adding column 2: the total for day 2.",
      only(_sum == sum(r[1] for r in _sold), _sum == sum(_sold[1][:3]), _sum == sum(_sold[1]), _sum == sum(sum(r[:3]) for r in _sold)))
    _diag = lambda m: len(m) == len(m[0]) and all(m[i][j] == 0 for i in range(len(m)) for j in range(len(m)) if i != j)
    _scal = lambda m: _diag(m) and len({m[i][i] for i in range(len(m))}) == 1
    _unit = lambda m: _scal(m) and m[0][0] == 1
    q("12-03.3", 1, "Which matrix is a scalar matrix but NOT an identity matrix?",
      [M((3, 0), (0, 3)), M((3, 0), (0, -3)), M((3, 3), (3, 3)), M((1, 0), (0, 1))],
      r"A scalar matrix has zeros outside the main diagonal and equal numbers on it. $\begin{bmatrix}3&0\\0&3\end{bmatrix}$ fits. With 3 and $-3$ on the diagonal the matrix is only diagonal. With 3 everywhere it is not even diagonal. The last matrix is a scalar matrix, but it is the identity.",
      only(*(_scal(m) and not _unit(m) for m in ([[3, 0], [0, 3]], [[3, 0], [0, -3]], [[3, 3], [3, 3]], [[1, 0], [0, 1]]))))
    _mats = [[list(t[:2]), list(t[2:])] for t in product((0, 1, 2), repeat=4)] + [[[0, 0, 0], [0, 0, 0]]]
    _zero = lambda m: not any(any(r) for r in m)
    _sq = lambda m: len(m) == len(m[0])
    q("12-03.3", 1, "Which statement is TRUE?",
      ["Every scalar matrix is a diagonal matrix", "Every diagonal matrix is a scalar matrix", "Every zero matrix is a square matrix", "Every square matrix with only 1s on its main diagonal is an identity matrix"],
      r"A scalar matrix is a diagonal matrix whose diagonal elements are equal, so it is always diagonal. The reverse fails for $\begin{bmatrix}1&0\\0&2\end{bmatrix}$. A zero matrix can have any order, such as $2\times3$. $\begin{bmatrix}1&5\\0&1\end{bmatrix}$ has 1s on its diagonal but is not an identity matrix.",
      only(all(_diag(m) for m in _mats if _scal(m)), all(_scal(m) for m in _mats if _diag(m)), all(_sq(m) for m in _mats if _zero(m)), all(_unit(m) for m in _mats if _sq(m) and m[0][0] == m[1][1] == 1)))
    _good = [x for x in range(-50, 51) if _diag([[x - 1, x * x - x - 6], [x * x + x - 12, 5]])]
    q("12-03.3", 2, r"For which real values of $x$ is $\begin{bmatrix}x-1&x^2-x-6\\x^2+x-12&5\end{bmatrix}$ a diagonal matrix?",
      ["$x=3$ only", "$x=3$ or $x=-2$", "$x=3$, $x=-2$ or $x=-4$", "$x=6$ only"],
      r"Both elements outside the main diagonal must be 0. $x^2-x-6=(x-3)(x+2)=0$ gives $x=3$ or $-2$. $x^2+x-12=(x-3)(x+4)=0$ gives $x=3$ or $-4$. Only $x=3$ makes both zero. ($x=6$ makes the diagonal elements equal, which is not needed.)",
      only(_good == [3], _good == [-2, 3], _good == [-4, -2, 3], _good == [6]))
    _ord = {"A": (3, 2), "B": (3, 4), "A'": (2, 3), "B'": (4, 3)}
    _ok = lambda x, y: _ord[x][1] == _ord[y][0]
    q("12-03.5", 1, r"$A$ is a $3\times2$ matrix and $B$ is a $3\times4$ matrix. Which product is defined?",
      ["$A'B$", "$AB$", "$AB'$", "$BA$"],
      r"A product is defined when the number of columns of the first matrix equals the number of rows of the second. $A'$ has order $2\times3$ and $B$ has 3 rows, so $A'B$ is defined, with order $2\times4$. In $AB$ and $AB'$, $A$ has 2 columns but $B$ has 3 rows and $B'$ has 4. In $BA$, $B$ has 4 columns but $A$ has 3 rows.",
      only(_ok("A'", "B"), _ok("A", "B"), _ok("A", "B'"), _ok("B", "A")))
    _A, _B = [[1, 2], [3, 5]], [[0, 1], [4, -2]]
    _lhs = turn(mul(turn(_A), _B))
    q("12-03.5", 2, r"$A$ and $B$ are any two square matrices of the same order. Which matrix is always equal to $(A'B)'$?",
      ["$B'A$", "$AB'$", "$BA'$", "$A'B'$"],
      r"The transpose of a product is the product of the transposes in the reverse order: $(A'B)'=B'(A')'=B'A$, because $(A')'=A$. Forgetting to reverse the order gives $AB'$, which is different in general.",
      only(_lhs == mul(turn(_B), _A), _lhs == mul(_A, turn(_B)), _lhs == mul(_B, turn(_A)), _lhs == mul(turn(_A), turn(_B))))
    _r = [[1, -2, 3]]
    q("12-03.5", 1, r"If $A=\begin{bmatrix}1&-2&3\end{bmatrix}$, what is $AA'$?",
      ["$[14]$", "$[6]$", M((1, 4, 9)), M((1, -2, 3), (-2, 4, -6), (3, -6, 9))],
      r"$A$ is $1\times3$ and $A'$ is $3\times1$, so $AA'$ is a $1\times1$ matrix: $[1\cdot1+(-2)(-2)+3\cdot3]=[14]$. The $3\times3$ matrix is $A'A$. The order of multiplication matters.",
      only(*(mul(_r, turn(_r)) == m for m in ([[14]], [[6]], [[1, 4, 9]], [[1, -2, 3], [-2, 4, -6], [3, -6, 9]]))))
    _Ai, _Bi, _I = [[1, 2], [0, 1]], [[1, 0], [3, 1]], [[1, 0], [0, 1]]
    _AA, _BB = [[1, -2], [0, 1]], [[1, 0], [-3, 1]]
    _ab = mul(_AA, _BB)
    q("12-03.7", 2, r"$A^{-1}=\begin{bmatrix}1&2\\0&1\end{bmatrix}$ and $B^{-1}=\begin{bmatrix}1&0\\3&1\end{bmatrix}$. What is $(AB)^{-1}$?",
      [M((1, 2), (3, 7)), M((7, 2), (3, 1)), M((7, -2), (-3, 1)), M((1, 0), (0, 1))],
      r"$(AB)^{-1}=B^{-1}A^{-1}$, in the reverse order: $\begin{bmatrix}1&0\\3&1\end{bmatrix}\begin{bmatrix}1&2\\0&1\end{bmatrix}=\begin{bmatrix}1&2\\3&7\end{bmatrix}$. The product $A^{-1}B^{-1}=\begin{bmatrix}7&2\\3&1\end{bmatrix}$ is $(BA)^{-1}$, which is different.",
      only(*(mul(_ab, m) == _I and mul(_AA, _Ai) == mul(_BB, _Bi) == _I for m in ([[1, 2], [3, 7]], [[7, 2], [3, 1]], [[7, -2], [-3, 1]], _I))))

    # ------------------------------------------------------------ 4 Determinants
    _sides = [size((3, 5, 0)), size((-6, 2, 0)), size((3, -7, 0))]
    _p = sum(_sides) / 2
    q("12-04.3", 1, "What is the area of the triangle with vertices $(1,-2)$, $(4,3)$ and $(-2,5)$?",
      ["18", "36", "9", "8"],
      r"Area $=\dfrac12\left|\,1(3-5)+4(5-(-2))+(-2)(-2-3)\,\right|=\dfrac12\,|-2+28+10|=18$. (36 forgets the factor $\dfrac12$.)",
      num(sqrt(_p * (_p - _sides[0]) * (_p - _sides[1]) * (_p - _sides[2])), 18, 36, 9, 8))
    _ks = [k for k in range(-60, 61) if (k - 1) * (k - 1) == 4]
    q("12-04.3", 2, "For which values of $k$ do the points $(1,0)$, $(k,4)$ and $(2,k-1)$ lie on one straight line?",
      ["$3$ or $-1$", "$3$ only", "$-3$ or $1$", "$5$ only"],
      r"Three points are collinear when the triangle they form has area 0: $\begin{vmatrix}1&0&1\\k&4&1\\2&k-1&1\end{vmatrix}=0$. Expanding along the first row, $1(4-(k-1))+(k(k-1)-8)=0$, which simplifies to $k^2-2k-3=0$. So $(k-3)(k+1)=0$ and $k=3$ or $-1$.",
      only(_ks == [-1, 3], _ks == [3], _ks == [-3, 1], _ks == [5]))
    _m = [[2, -1, 3], [0, 4, 1], [5, -2, 1]]
    _bump = [r[:] for r in _m]
    _bump[0][1] += 1
    q("12-04.4", 1, r"What is the cofactor of the element $-1$ in $\begin{vmatrix}2&-1&3\\0&4&1\\5&-2&1\end{vmatrix}$?",
      ["$5$", "$-5$", "$9$", "$-9$"],
      r"$-1$ is in row 1 and column 2. Delete that row and column: the minor is $\begin{vmatrix}0&1\\5&1\end{vmatrix}=0-5=-5$. The cofactor is $(-1)^{1+2}\times(-5)=5$.",
      num(det(_bump) - det(_m), 5, -5, 9, -9))
    _r1 = _m[0]
    q("12-04.4", 2, r"$A=[a_{ij}]$ is a $3\times3$ matrix with $|A|=7$, and $A_{ij}$ is the cofactor of $a_{ij}$. What is $a_{11}A_{21}+a_{12}A_{22}+a_{13}A_{23}$?",
      ["$0$", "$7$", "$-7$", "$49$"],
      r"The elements are from row 1 but the cofactors are from row 2. This sum is the determinant of the matrix we get by writing row 1 in place of row 2. That matrix has two equal rows, so the value is 0. We get $|A|=7$ only when the elements and cofactors come from the same row.",
      num(det([[2, 1, 1], [2, 1, 1], [5, -2, 1]]) + det([_r1, _r1, _m[2]]), 0, 7, -7, 49))
    q("12-04.4", 2, r"The second column of a $3\times3$ determinant is $2,\,-1,\,3$ (from top to bottom), and the minors of these elements are $4,\,5,\,-2$. What is the value of the determinant?",
      ["$-7$", "$7$", "$-3$", "$3$"],
      r"The cofactor signs in the second column are $-,+,-$. So the value is $2(-4)+(-1)(5)+3(-(-2))=-8-5+6=-7$. (Using the minors without signs gives $8-5-6=-3$.)",
      num(det([[1, 2, 0], [0, -1, -2], [2, 3, 5]]), -7, 7, -3, 3))
    _kk = lambda k: mul([[k, 3], [1, 4]], [[4, -3], [-1, k]]) == [[5, 0], [0, 5]]
    q("12-04.5", 2, r"$A=\begin{bmatrix}k&3\\1&4\end{bmatrix}$ and $A(\operatorname{adj}A)=\begin{bmatrix}5&0\\0&5\end{bmatrix}$. What is $k$?",
      ["$2$", r"$\dfrac12$", "$5$", "$7$"],
      r"For every square matrix, $A(\operatorname{adj}A)=|A|\,I$. So $|A|=5$. Here $|A|=4k-3$, which gives $4k=8$ and $k=2$.",
      only(*(_kk(k) for k in (2, F(1, 2), 5, 7))))

    # ------------------------------------------------------------ 5 Continuity and Differentiability
    _f = lambda x: log(x + sqrt(x * x + 1))
    _same = lambda f, *gs: only(*(all(isclose(slope(f, x), g(x), rel_tol=1e-6) for x in (.3, 1.1, 2.4)) for g in gs))
    q("12-05.4", 2, r"What is $\dfrac{d}{dx}\left[\log_e\left(x+\sqrt{x^2+1}\right)\right]$?",
      [r"$\dfrac1{\sqrt{x^2+1}}$", r"$\dfrac1{x+\sqrt{x^2+1}}$", r"$\dfrac x{\sqrt{x^2+1}}$", r"$\dfrac{2x}{x+\sqrt{x^2+1}}$"],
      r"By the chain rule it is $\dfrac1{x+\sqrt{x^2+1}}\left(1+\dfrac x{\sqrt{x^2+1}}\right)$. The bracket equals $\dfrac{\sqrt{x^2+1}+x}{\sqrt{x^2+1}}$, so the factor $x+\sqrt{x^2+1}$ cancels and we get $\dfrac1{\sqrt{x^2+1}}$.",
      _same(_f, lambda x: 1 / sqrt(x * x + 1), lambda x: 1 / (x + sqrt(x * x + 1)), lambda x: x / sqrt(x * x + 1), lambda x: 2 * x / (x + sqrt(x * x + 1))))
    q("12-05.4", 2, r"If $f(x)=e^{\,2\log_ex+3x}$ for $x>0$, what is $f'(1)$?",
      ["$5e^3$", "$6e^3$", "$e^3$", "$3e^3$"],
      r"Since $e^{2\log_ex}=e^{\log_ex^2}=x^2$, $f(x)=x^2e^{3x}$. Then $f'(x)=2xe^{3x}+3x^2e^{3x}$, and $f'(1)=2e^3+3e^3=5e^3$.",
      num(slope(lambda x: exp(2 * log(x) + 3 * x), 1), 5 * e ** 3, 6 * e ** 3, e ** 3, 3 * e ** 3))
    q("12-05.4", 2, r"If $y=\log_2(x^2+4)$, what is $\dfrac{dy}{dx}$ at $x=2$?",
      [r"$\dfrac1{2\log_e2}$", r"$\dfrac12$", r"$\dfrac{\log_e2}2$", r"$\dfrac1{8\log_e2}$"],
      r"Change to base $e$ first: $y=\dfrac{\log_e(x^2+4)}{\log_e2}$. So $\dfrac{dy}{dx}=\dfrac{2x}{(x^2+4)\log_e2}$, which is $\dfrac4{8\log_e2}=\dfrac1{2\log_e2}$ at $x=2$. (Leaving out the base gives $\dfrac12$.)",
      num(slope(lambda x: log(x * x + 4, 2), 2), 1 / (2 * log(2)), 1 / 2, log(2) / 2, 1 / (8 * log(2))))
    _y = lambda x: (x + 1) ** 2 * (x + 2) ** 3 / (x + 3) ** 4
    q("12-05.5", 2, r"If $y=\dfrac{(x+1)^2(x+2)^3}{(x+3)^4}$, what is the value of $\dfrac1y\dfrac{dy}{dx}$ at $x=0$?",
      [r"$\dfrac{13}6$", r"$\dfrac{29}6$", r"$\dfrac72$", r"$\dfrac{52}{243}$"],
      r"Take logarithms: $\log y=2\log(x+1)+3\log(x+2)-4\log(x+3)$. Differentiating, $\dfrac1y\dfrac{dy}{dx}=\dfrac2{x+1}+\dfrac3{x+2}-\dfrac4{x+3}$. At $x=0$ this is $2+\dfrac32-\dfrac43=\dfrac{13}6$. ($\dfrac{52}{243}$ is $\dfrac{dy}{dx}$ itself.)",
      num(slope(_y, 0) / _y(0), 13 / 6, 29 / 6, 7 / 2, 52 / 243))
    q("12-05.5", 2, r"If $y=(1+x^2)^x$, what is $\dfrac{dy}{dx}$ at $x=1$?",
      [r"$2+2\log_e2$", r"$2\log_e2$", "$2$", r"$1+\log_e2$"],
      r"Both the base and the power contain $x$, so take logarithms: $\log y=x\log(1+x^2)$. Then $\dfrac1y\dfrac{dy}{dx}=\log(1+x^2)+\dfrac{2x^2}{1+x^2}$. At $x=1$, $y=2$ and the right side is $\log_e2+1$, so $\dfrac{dy}{dx}=2(1+\log_e2)$. The rule for $a^x$ alone gives $2\log_e2$ and the rule for $x^n$ alone gives 2. We need both parts.",
      num(slope(lambda x: (1 + x * x) ** x, 1), 2 + 2 * log(2), 2 * log(2), 2, 1 + log(2)))
    q("12-05.6", 2, r"If $x=t+\dfrac1t$ and $y=t-\dfrac1t$, what is $\dfrac{dy}{dx}$ at $t=2$?",
      [r"$\dfrac53$", r"$\dfrac35$", r"$\dfrac54$", r"$1$"],
      r"$\dfrac{dx}{dt}=1-\dfrac1{t^2}=\dfrac34$ and $\dfrac{dy}{dt}=1+\dfrac1{t^2}=\dfrac54$ at $t=2$. So $\dfrac{dy}{dx}=\dfrac{dy/dt}{dx/dt}=\dfrac{5/4}{3/4}=\dfrac53$.",
      num(slope(lambda x: sqrt(x * x - 4), 2.5), 5 / 3, 3 / 5, 5 / 4, 1))
    q("12-05.7", 2, r"If $y=x^3\log_ex$, what is $\dfrac{d^2y}{dx^2}$ at $x=1$?",
      ["$5$", "$1$", "$6$", "$3$"],
      r"$\dfrac{dy}{dx}=3x^2\log_ex+x^2$. Differentiate again: $\dfrac{d^2y}{dx^2}=6x\log_ex+3x+2x=6x\log_ex+5x$. At $x=1$, $\log_e1=0$, so the value is 5.",
      num(slope(lambda x: slope(lambda t: t ** 3 * log(t), x, 1e-3), 1, 1e-3), 5, 1, 6, 3, tol=1e-4))

    # ------------------------------------------------------------ 6 Application of Derivatives
    _rad = lambda t: (3 / (4 * pi) * (4 / 3 * pi * 125 + 100 * pi * t)) ** (1 / 3)
    q("12-06.2", 2, r"Gas is pumped into a spherical balloon at $100\pi\ \text{cm}^3/\text{s}$. How fast is its surface area increasing when its radius is 5 cm?",
      [r"$40\pi\ \text{cm}^2/\text{s}$", r"$20\pi\ \text{cm}^2/\text{s}$", r"$100\pi\ \text{cm}^2/\text{s}$", r"$80\pi\ \text{cm}^2/\text{s}$"],
      r"$V=\dfrac43\pi r^3$, so $\dfrac{dV}{dt}=4\pi r^2\dfrac{dr}{dt}$: $100\pi=100\pi\,\dfrac{dr}{dt}$ and $\dfrac{dr}{dt}=1$ cm/s. $S=4\pi r^2$, so $\dfrac{dS}{dt}=8\pi r\dfrac{dr}{dt}=40\pi$.",
      num(slope(lambda t: 4 * pi * _rad(t) ** 2, 0), 40 * pi, 20 * pi, 100 * pi, 80 * pi))
    q("12-06.2", 2, "A kite stays at a constant height of 30 m and moves away horizontally at 4 m/s from the boy who holds the string. The string is straight. How fast must he let out string when 50 m of it is out? (Take the string from ground level.)",
      ["3.2 m/s", "4 m/s", "5 m/s", "2.4 m/s"],
      r"Let $x$ be the horizontal distance and $s$ the length of the string: $s^2=x^2+30^2$. Differentiating, $2s\dfrac{ds}{dt}=2x\dfrac{dx}{dt}$. When $s=50$, $x=40$, so $\dfrac{ds}{dt}=\dfrac{40}{50}\times4=3.2$ m/s.",
      num(slope(lambda t: sqrt((40 + 4 * t) ** 2 + 900), 0), 3.2, 4, 5, 2.4))

    # ------------------------------------------------------------ 7 Integrals
    q("12-07.2", 1, r"What is $\displaystyle\int\left(\sqrt x+\frac1{\sqrt x}\right)^2dx$ for $x>0$?",
      [r"$\dfrac{x^2}2+2x+\log_ex+C$", r"$\dfrac{x^2}2+\log_ex+C$", r"$\dfrac13\left(\sqrt x+\dfrac1{\sqrt x}\right)^3+C$", r"$1-\dfrac1{x^2}+C$"],
      r"Expand first: $\left(\sqrt x+\dfrac1{\sqrt x}\right)^2=x+2+\dfrac1x$. Then integrate each term: $\dfrac{x^2}2+2x+\log_ex+C$. The rule $\displaystyle\int x^n\,dx=\frac{x^{n+1}}{n+1}$ is for powers of $x$, not for powers of another expression.",
      anti(lambda x: (sqrt(x) + 1 / sqrt(x)) ** 2, lambda x: x * x / 2 + 2 * x + log(x), lambda x: x * x / 2 + log(x), lambda x: (sqrt(x) + 1 / sqrt(x)) ** 3 / 3, lambda x: 1 - 1 / x ** 2))
    q("12-07.2", 1, r"What is $\displaystyle\int\frac{1-\sin x}{\cos^2x}\,dx$?",
      [r"$\tan x-\sec x+C$", r"$\tan x+\sec x+C$", r"$\sec x-\tan x+C$", r"$\tan x-\sin x+C$"],
      r"Split the fraction: $\dfrac1{\cos^2x}-\dfrac{\sin x}{\cos^2x}=\sec^2x-\sec x\tan x$. Since $\dfrac d{dx}\tan x=\sec^2x$ and $\dfrac d{dx}\sec x=\sec x\tan x$, the integral is $\tan x-\sec x+C$.",
      anti(lambda x: (1 - sin(x)) / cos(x) ** 2, lambda x: tan(x) - 1 / cos(x), lambda x: tan(x) + 1 / cos(x), lambda x: 1 / cos(x) - tan(x), lambda x: tan(x) - sin(x)))
    _G = lambda x: x ** 3 / 3 + 1
    _FF = lambda x: area(lambda t: t * t, 1, x) + _G(1) + 3
    q("12-07.2", 2, r"$F$ and $G$ are antiderivatives of the same function on $\mathbb{R}$. If $F(1)=G(1)+3$, what is $F(5)-G(5)$?",
      ["$3$", "$15$", "$0$", "It depends on the function"],
      r"$F'(x)-G'(x)=0$ for every $x$, so $F-G$ is a constant. That is why we write $+C$ in an indefinite integral. The constant is $F(1)-G(1)=3$, so $F(5)-G(5)$ is also 3.",
      only(abs(_FF(5) - _G(5) - 3) < 1e-4, abs(_FF(5) - _G(5) - 15) < 1e-4, abs(_FF(5) - _G(5)) < 1e-4, abs((_FF(5) - _G(5)) - (_FF(2) - _G(2))) > 1e-4))
    q("12-07.3", 2, r"What is $\displaystyle\int\frac{dx}{x(1+\log_ex)^2}$ for $x>1$?",
      [r"$-\dfrac1{1+\log_ex}+C$", r"$\dfrac1{1+\log_ex}+C$", r"$\log_e(1+\log_ex)+C$", r"$-\dfrac1{x(1+\log_ex)}+C$"],
      r"Substitute $t=1+\log_ex$, so $dt=\dfrac{dx}x$. The integral becomes $\displaystyle\int\frac{dt}{t^2}=-\frac1t+C=-\frac1{1+\log_ex}+C$.",
      anti(lambda x: 1 / (x * (1 + log(x)) ** 2), lambda x: -1 / (1 + log(x)), lambda x: 1 / (1 + log(x)), lambda x: log(1 + log(x)), lambda x: -1 / (x * (1 + log(x))), points=(1.2, 2, 3.5)))
    q("12-07.3", 2, r"What is $\displaystyle\int\cos^3x\,dx$?",
      [r"$\sin x-\dfrac{\sin^3x}3+C$", r"$\sin x+\dfrac{\sin^3x}3+C$", r"$\dfrac{\cos^4x}4+C$", r"$-\dfrac{\cos^4x}{4\sin x}+C$"],
      r"Write $\cos^3x=(1-\sin^2x)\cos x$ and put $t=\sin x$, so $dt=\cos x\,dx$. Then $\displaystyle\int(1-t^2)\,dt=t-\frac{t^3}3+C=\sin x-\frac{\sin^3x}3+C$. We cannot just raise the power of $\cos x$, because there is no $\sin x$ in the integrand to make $dt$.",
      anti(lambda x: cos(x) ** 3, lambda x: sin(x) - sin(x) ** 3 / 3, lambda x: sin(x) + sin(x) ** 3 / 3, lambda x: cos(x) ** 4 / 4, lambda x: -cos(x) ** 4 / (4 * sin(x))))
    q("12-07.3", 2, r"What is $\displaystyle\int\frac{dx}{1+e^x}$?",
      [r"$x-\log_e(1+e^x)+C$", r"$\log_e(1+e^x)+C$", r"$x+\log_e(1+e^x)+C$", r"$e^{-x}\log_e(1+e^x)+C$"],
      r"Write $\dfrac1{1+e^x}=\dfrac{(1+e^x)-e^x}{1+e^x}=1-\dfrac{e^x}{1+e^x}$. In the second part, $e^x$ is the derivative of $1+e^x$, so with $t=1+e^x$ it gives $\log_e(1+e^x)$. The integral is $x-\log_e(1+e^x)+C$.",
      anti(lambda x: 1 / (1 + exp(x)), lambda x: x - log(1 + exp(x)), lambda x: log(1 + exp(x)), lambda x: x + log(1 + exp(x)), lambda x: exp(-x) * log(1 + exp(x))))
    q("12-07.4", 2, r"What is $\displaystyle\int\frac{dx}{\sqrt{6x-x^2-5}}$ for $1<x<5$?",
      [r"$\sin^{-1}\dfrac{x-3}2+C$", r"$\dfrac12\sin^{-1}\dfrac{x-3}2+C$", r"$\sin^{-1}\dfrac{x-3}4+C$", r"$2\sqrt{6x-x^2-5}+C$"],
      r"Complete the square: $6x-x^2-5=4-(x-3)^2$. This is the form $\displaystyle\int\frac{dt}{\sqrt{a^2-t^2}}=\sin^{-1}\frac ta+C$ with $t=x-3$ and $a=2$. The extra factor $\dfrac1a$ appears in the $\tan^{-1}$ formula, not in this one.",
      anti(lambda x: 1 / sqrt(6 * x - x * x - 5), lambda x: asin((x - 3) / 2), lambda x: asin((x - 3) / 2) / 2, lambda x: asin((x - 3) / 4), lambda x: 2 * sqrt(6 * x - x * x - 5), points=(1.7, 2.6, 4.1)))
    q("12-07.4", 1, r"What is $\displaystyle\int\frac{dx}{x^2-9}$ for $x>3$?",
      [r"$\dfrac16\log_e\dfrac{x-3}{x+3}+C$", r"$\dfrac16\log_e\dfrac{x+3}{x-3}+C$", r"$\dfrac13\tan^{-1}\dfrac x3+C$", r"$\log_e(x^2-9)+C$"],
      r"$\displaystyle\int\frac{dx}{x^2-a^2}=\frac1{2a}\log\left|\frac{x-a}{x+a}\right|+C$, with $a=3$. The $\tan^{-1}$ formula is for $x^2+9$, and $\log(x^2-9)$ needs $2x$ on top.",
      anti(lambda x: 1 / (x * x - 9), lambda x: log((x - 3) / (x + 3)) / 6, lambda x: log((x + 3) / (x - 3)) / 6, lambda x: atan(x / 3) / 3, lambda x: log(x * x - 9), points=(3.5, 4.4, 6)))
    q("12-07.5", 2, r"What is $\displaystyle\int\frac{3x+1}{(x-1)(x+3)}\,dx$ for $x>1$?",
      [r"$\log_e(x-1)+2\log_e(x+3)+C$", r"$2\log_e(x-1)+\log_e(x+3)+C$", r"$\log_e(x-1)-2\log_e(x+3)+C$", r"$3\log_e\left((x-1)(x+3)\right)+C$"],
      r"Let $\dfrac{3x+1}{(x-1)(x+3)}=\dfrac A{x-1}+\dfrac B{x+3}$, so $3x+1=A(x+3)+B(x-1)$. Put $x=1$: $4=4A$, $A=1$. Put $x=-3$: $-8=-4B$, $B=2$. Now integrate each part.",
      anti(lambda x: (3 * x + 1) / ((x - 1) * (x + 3)), lambda x: log(x - 1) + 2 * log(x + 3), lambda x: 2 * log(x - 1) + log(x + 3), lambda x: log(x - 1) - 2 * log(x + 3), lambda x: 3 * log((x - 1) * (x + 3)), points=(1.5, 2.2, 4)))
    q("12-07.5", 2, r"What is $\displaystyle\int\frac{x^2}{x^2-1}\,dx$ for $x>1$?",
      [r"$x+\dfrac12\log_e\dfrac{x-1}{x+1}+C$", r"$\dfrac12\log_e\dfrac{x-1}{x+1}+C$", r"$x-\dfrac12\log_e\dfrac{x-1}{x+1}+C$", r"$x+\log_e(x^2-1)+C$"],
      r"The top has the same degree as the bottom, so divide first: $\dfrac{x^2}{x^2-1}=1+\dfrac1{(x-1)(x+1)}$. Partial fractions give $\dfrac1{(x-1)(x+1)}=\dfrac12\left(\dfrac1{x-1}-\dfrac1{x+1}\right)$. Integrating gives $x+\dfrac12\log_e\dfrac{x-1}{x+1}+C$. Forgetting to divide first loses the term $x$.",
      anti(lambda x: x * x / (x * x - 1), lambda x: x + log((x - 1) / (x + 1)) / 2, lambda x: log((x - 1) / (x + 1)) / 2, lambda x: x - log((x - 1) / (x + 1)) / 2, lambda x: x + log(x * x - 1), points=(1.5, 2.2, 4)))
    q("12-07.6", 1, r"What is $\displaystyle\int x\sin x\,dx$?",
      [r"$\sin x-x\cos x+C$", r"$-\sin x-x\cos x+C$", r"$x\cos x-\sin x+C$", r"$-\dfrac{x^2}2\cos x+C$"],
      r"Integrate by parts with $x$ as the first function: $\displaystyle\int x\sin x\,dx=x(-\cos x)-\int1\cdot(-\cos x)\,dx=-x\cos x+\sin x+C$. We cannot integrate $x$ and $\sin x$ separately and multiply the results.",
      anti(lambda x: x * sin(x), lambda x: sin(x) - x * cos(x), lambda x: -sin(x) - x * cos(x), lambda x: x * cos(x) - sin(x), lambda x: -x * x / 2 * cos(x)))
    q("12-07.7", 1, r"What is $\displaystyle\int_{-4}^4\sqrt{16-x^2}\,dx$?",
      [r"$8\pi$", r"$16\pi$", r"$4\pi$", r"$32$"],
      r"$y=\sqrt{16-x^2}$ means $x^2+y^2=16$ with $y\ge0$: the upper half of a circle of radius 4. The definite integral is the area under it, $\dfrac12\pi(4)^2=8\pi$. (The full circle has area $16\pi$.)",
      num(area(lambda x: sqrt(max(0, 16 - x * x)), -4, 4, 60000), 8 * pi, 16 * pi, 4 * pi, 32))
    _big = 200000
    q("12-07.7", 3, r"A definite integral is the limit of a sum: $\displaystyle\lim_{n\to\infty}\frac1n\sum_{k=1}^nf\left(\frac kn\right)=\int_0^1f(x)\,dx$. Using this, what is $\displaystyle\lim_{n\to\infty}\left(\frac n{n^2+1^2}+\frac n{n^2+2^2}+\cdots+\frac n{n^2+n^2}\right)$?",
      [r"$\dfrac\pi4$", r"$\dfrac12\log_e2$", "$0$", r"$\dfrac\pi2$"],
      r"Write each term as $\dfrac1n\cdot\dfrac1{1+(k/n)^2}$. This is the total area of $n$ thin rectangles of width $\dfrac1n$ under the curve $y=\dfrac1{1+x^2}$ from 0 to 1. As $n\to\infty$ it tends to $\displaystyle\int_0^1\frac{dx}{1+x^2}=\tan^{-1}1=\frac\pi4$. Each term tends to 0, but the number of terms grows, so the sum does not tend to 0.",
      num(sum(_big / (_big ** 2 + k * k) for k in range(1, _big + 1)), pi / 4, log(2) / 2, 0, pi / 2, tol=1e-4))
    q("12-07.9", 2, r"What is $\displaystyle\int_0^4\frac{x}{\sqrt{2x+1}}\,dx$?",
      [r"$\dfrac{10}3$", r"$\dfrac{20}3$", r"$\dfrac{26}3$", r"$\dfrac{16}3$"],
      r"Put $t=\sqrt{2x+1}$, so $x=\dfrac{t^2-1}2$ and $dx=t\,dt$. When $x=0$, $t=1$, and when $x=4$, $t=3$. The integral becomes $\displaystyle\int_1^3\frac{t^2-1}2\,dt=\frac12\left[\frac{t^3}3-t\right]_1^3=\frac12\left(6+\frac23\right)=\frac{10}3$.",
      num(area(lambda x: x / sqrt(2 * x + 1), 0, 4), 10 / 3, 20 / 3, 26 / 3, 16 / 3))
    _want = area(lambda x: sin(x) / (1 + cos(x) ** 2), 0, pi / 2)
    q("12-07.9", 2, r"We put $t=\cos x$ in $\displaystyle\int_0^{\pi/2}\frac{\sin x}{1+\cos^2x}\,dx$. Which integral do we get?",
      [r"$\displaystyle\int_0^1\frac{dt}{1+t^2}$", r"$\displaystyle\int_1^0\frac{dt}{1+t^2}$", r"$\displaystyle\int_0^{\pi/2}\frac{dt}{1+t^2}$", r"$\displaystyle\int_0^1\frac{t\,dt}{1+t^2}$"],
      r"$dt=-\sin x\,dx$. The limits change too: $x=0$ gives $t=1$ and $x=\dfrac\pi2$ gives $t=0$. So we get $\displaystyle-\int_1^0\frac{dt}{1+t^2}=\int_0^1\frac{dt}{1+t^2}$. The minus sign swaps the limits. Keeping the old limits $0$ and $\dfrac\pi2$ for $t$ is a common mistake.",
      num(_want, area(lambda t: 1 / (1 + t * t), 0, 1), -area(lambda t: 1 / (1 + t * t), 0, 1), area(lambda t: 1 / (1 + t * t), 0, pi / 2), area(lambda t: t / (1 + t * t), 0, 1)))

    # ------------------------------------------------------------ 9 Differential Equations
    q("12-09.2", 2, "For which differential equation is the degree NOT defined?",
      [r"$\dfrac{d^2y}{dx^2}+\sin\left(\dfrac{dy}{dx}\right)=0$", r"$\dfrac{d^2y}{dx^2}+\sin y=0$", r"$\left(\dfrac{d^2y}{dx^2}\right)^3+\dfrac{dy}{dx}=\sin x$", r"$\left(\dfrac{dy}{dx}\right)^2-e^y=0$"],
      r"The degree is defined only when the equation is a polynomial in the derivatives. $\sin\left(\dfrac{dy}{dx}\right)$ is not a polynomial in $\dfrac{dy}{dx}$. In the other equations the sine or exponential contains only $x$ or $y$, not a derivative. Their degrees are 1, 3 and 2.",
      "NCERT 12-09.2: But equation (11) is not a polynomial equation in y")
    _P = lambda v: (1 + F(1, 2) ** 2) ** 3 - 25 * v * v  # both sides squared, at dy/dx = 1/2
    def _degree(f):
        row, n = [f(v) for v in range(8)], -1
        while any(row):
            row, n = [b - a for a, b in zip(row, row[1:])], n + 1
        return n
    q("12-09.2", 2, r"What are the order and the degree of $\left[1+\left(\dfrac{dy}{dx}\right)^2\right]^{3/2}=5\,\dfrac{d^2y}{dx^2}$?",
      ["Order 2, degree 2", "Order 2, degree 1", "Order 2, degree 3", "Order 1, degree 3"],
      r"The highest derivative is $\dfrac{d^2y}{dx^2}$, so the order is 2. To find the degree, first remove the fractional power by squaring: $\left[1+\left(\dfrac{dy}{dx}\right)^2\right]^3=25\left(\dfrac{d^2y}{dx^2}\right)^2$. The degree is the power of the highest derivative, 2.",
      only(*(o == 2 and d == _degree(_P) for o, d in ((2, 2), (2, 1), (2, 3), (1, 3)))))
    _sol = lambda a, b: abs(a + b - 3) < 1e-9 and abs(slope(lambda x: a * exp(2 * x) + b * exp(-x), 0)) < 1e-6
    q("12-09.3", 2, r"The general solution of a differential equation is $y=ae^{2x}+be^{-x}$. Which particular solution satisfies $y=3$ and $\dfrac{dy}{dx}=0$ at $x=0$?",
      [r"$y=e^{2x}+2e^{-x}$", r"$y=2e^{2x}+e^{-x}$", r"$y=3e^{2x}$", r"$y=6e^{2x}-3e^{-x}$"],
      r"A particular solution comes from giving values to the arbitrary constants. $y(0)=a+b=3$. $\dfrac{dy}{dx}=2ae^{2x}-be^{-x}$, so at $x=0$, $2a-b=0$. Adding the two equations, $3a=3$, so $a=1$ and $b=2$.",
      only(_sol(1, 2), _sol(2, 1), _sol(3, 0), _sol(6, -3)))

    # ------------------------------------------------------------ 10 Vector Algebra
    _i, _j, _k = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    q("12-10.2", 1, r"$P$ is the point $(2,-3,6)$ and $O$ is the origin. What is the cosine of the angle between $\overrightarrow{OP}$ and the positive y-axis?",
      [r"$-\dfrac37$", r"$\dfrac37$", "$-3$", r"$-\dfrac3{49}$"],
      r"$|\overrightarrow{OP}|=\sqrt{4+9+36}=7$. The direction cosine for the y-axis is $\dfrac yr=-\dfrac37$. It is negative because the angle with the positive y-axis is more than $90^\circ$. ($-3$ is a direction ratio. A cosine cannot be less than $-1$.)",
      num((49 + 1 - size(lin((1, (2, -3, 6)), (-1, _j))) ** 2) / (2 * 7), -3 / 7, 3 / 7, -3, -3 / 49))
    _dc = lambda p: abs(size(p) - 12) < 1e-9 and all(abs(c / size(p) - d) < 1e-9 for c, d in zip(p, (1 / 3, -2 / 3, 2 / 3)))
    q("12-10.2", 2, r"The position vector of a point $P$ has magnitude 12 and direction cosines $\dfrac13,\,-\dfrac23,\,\dfrac23$. What are the coordinates of $P$?",
      [R3(4, -8, 8), R3(12, -24, 24), R3(1, -2, 2), R3(4, 8, 8)],
      r"If the magnitude is $r$ and the direction cosines are $l,m,n$, then $P=(lr,\,mr,\,nr)=(4,-8,8)$. Check: $\sqrt{16+64+64}=12$.",
      only(_dc((4, -8, 8)), _dc((12, -24, 24)), _dc((1, -2, 2)), _dc((4, 8, 8))))
    _dir = lambda a, b, c: abs(cos(a * pi / 180) ** 2 + cos(b * pi / 180) ** 2 + cos(c * pi / 180) ** 2 - 1) < 1e-9
    q("12-10.2", 2, "Which angles can be the angles that a vector makes with the positive x-, y- and z-axes?",
      [r"$60^\circ,\ 60^\circ,\ 45^\circ$", r"$45^\circ,\ 45^\circ,\ 45^\circ$", r"$60^\circ,\ 60^\circ,\ 60^\circ$", r"$30^\circ,\ 45^\circ,\ 90^\circ$"],
      r"Direction cosines satisfy $l^2+m^2+n^2=1$. For $60^\circ,60^\circ,45^\circ$: $\dfrac14+\dfrac14+\dfrac12=1$. The other sets give $\dfrac32$, $\dfrac34$ and $\dfrac34+\dfrac12+0=\dfrac54$, so no vector makes those angles.",
      only(_dir(60, 60, 45), _dir(45, 45, 45), _dir(60, 60, 60), _dir(30, 45, 90)))
    _hex = {c: (cos(n * pi / 3), sin(n * pi / 3), 0) for n, c in enumerate("ABCDEF")}
    _w = lambda s: lin((1, _hex[s[1]]), (-1, _hex[s[0]]))
    _eqv = lambda u, v: size(lin((1, u), (-1, v))) < 1e-9
    q("12-10.3", 1, r"$ABCDEF$ is a regular hexagon, with its vertices named in order. Which vector is equal to $\overrightarrow{AB}$?",
      [r"$\overrightarrow{ED}$", r"$\overrightarrow{DE}$", r"$\overrightarrow{BC}$", r"$\overrightarrow{FC}$"],
      r"Equal vectors have the same magnitude and the same direction. The side opposite to $AB$ is $DE$, and going from $E$ to $D$ is in the same direction as from $A$ to $B$. $\overrightarrow{DE}$ is the negative of $\overrightarrow{AB}$. $\overrightarrow{BC}$ has the same length but another direction. $\overrightarrow{FC}$ has the same direction but is twice as long.",
      only(*(_eqv(_w("AB"), _w(s)) for s in ("ED", "DE", "BC", "FC"))))
    _vs = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (3, 0, 0), (0, -2, 0), (0, 2, 0)]
    _col = lambda u, v: abs(sum(a * b for a, b in zip(u, v))) == size(u) * size(v)
    _vp = list(product(_vs, repeat=2))
    q("12-10.3", 2, "Which statement about non-zero vectors is TRUE?",
      ["Two equal vectors are always collinear", "Two collinear vectors with the same magnitude are always equal", "Two vectors with the same magnitude are always collinear", "Two unit vectors are always equal"],
      r"Equal vectors have the same direction, so they are parallel to the same line and hence collinear. The second statement fails for $\vec a$ and $-\vec a$, which have opposite directions. $\hat i$ and $\hat j$ have the same magnitude but are neither collinear nor equal, so the last two statements fail.",
      only(all(_col(u, v) for u, v in _vp if u == v), all(u == v for u, v in _vp if _col(u, v) and size(u) == size(v)), all(_col(u, v) for u, v in _vp if size(u) == size(v)), all(u == v for u, v in _vp if size(u) == size(v) == 1)))
    _opp = lambda v: abs(size(v) - 1) < 1e-9 and size(lin((1, v), (F(1, 3), (2, -1, 2)))) < 1e-9
    _legs = ((3, 0), (0, 4), (-3, -4))
    _net = sum(x for x, _ in _legs) ** 2 + sum(y for _, y in _legs) ** 2
    q("12-10.3", 1, "A boat sails 3 km east, then 4 km north, then straight back to where it started. Which describes its total displacement vector?",
      ["The zero vector, which has no definite direction", "A vector of magnitude 12 km", "A vector of magnitude 5 km", "A unit vector pointing back to the start"],
      "The boat ends where it began, so the initial and terminal points of the total displacement are the same. That is the zero vector: its magnitude is 0 and it cannot be given a definite direction. The boat sails $3+4+5=12$ km, but that is the distance, not the displacement.",
      only(_net == 0, _net == 144, _net == 25, _net == 1))
    _tot = lin(*((1, _w("A" + c)) for c in "BCDEF"))
    q("12-10.4", 2, r"$ABCDEF$ is a regular hexagon. $\overrightarrow{AB}+\overrightarrow{AC}+\overrightarrow{AD}+\overrightarrow{AE}+\overrightarrow{AF}=\lambda\,\overrightarrow{AD}$. What is $\lambda$?",
      ["3", "2", "5", "4"],
      r"Opposite sides are equal vectors: $\overrightarrow{AB}=\overrightarrow{ED}$ and $\overrightarrow{AF}=\overrightarrow{CD}$. So $\overrightarrow{AB}+\overrightarrow{AE}=\overrightarrow{AE}+\overrightarrow{ED}=\overrightarrow{AD}$ and $\overrightarrow{AC}+\overrightarrow{AF}=\overrightarrow{AC}+\overrightarrow{CD}=\overrightarrow{AD}$. With $\overrightarrow{AD}$ itself, the sum is $3\,\overrightarrow{AD}$.",
      num(size(_tot) / size(_w("AD")), 3, 2, 5, 4))
    _pt = dict(A=(1, 2, 0), B=(4, -1, 3), C=(0, 5, 7), D=(-2, 6, 1))
    _go = lambda s: lin((1, _pt[s[1]]), (-1, _pt[s[0]]))
    _res = lin((1, _go("AB")), (1, _go("BC")), (-1, _go("DC")))
    q("12-10.4", 2, r"$A$, $B$, $C$ and $D$ are any four points. What is $\overrightarrow{AB}+\overrightarrow{BC}-\overrightarrow{DC}$?",
      [r"$\overrightarrow{AD}$", r"$\overrightarrow{DA}$", r"$\overrightarrow{AC}$", r"$\overrightarrow{BD}$"],
      r"By the triangle law, $\overrightarrow{AB}+\overrightarrow{BC}=\overrightarrow{AC}$. Also $-\overrightarrow{DC}=\overrightarrow{CD}$. So the sum is $\overrightarrow{AC}+\overrightarrow{CD}=\overrightarrow{AD}$: going from $A$ to $B$ to $C$ to $D$ gives the same displacement as going straight from $A$ to $D$.",
      only(*(_res == _go(s) for s in ("AD", "DA", "AC", "BD"))))
    _mag = [size((5 + 3 * cos(t * pi / 1000), 3 * sin(t * pi / 1000), 0)) for t in range(1001)]
    _can = lambda m: min(_mag) - 1e-9 <= m <= max(_mag) + 1e-9
    q("12-10.4", 1, r"$|\vec a|=5$ and $|\vec b|=3$. Which value can $|\vec a+\vec b|$ NOT have?",
      ["1", "2", "5", "8"],
      r"The sum is longest, $5+3=8$, when the vectors have the same direction, and shortest, $5-3=2$, when they have opposite directions. For other angles it takes the values in between, including 5. It can never be 1, because in a triangle one side cannot be less than the difference of the other two.",
      only(not _can(1), not _can(2), not _can(5), not _can(8)))
    q("12-10.5", 1, r"The vectors $2\hat i-3\hat j+4\hat k$ and $-4\hat i+m\hat j+n\hat k$ are collinear. What is $m+n$?",
      ["$-2$", "$2$", "$14$", "$-14$"],
      r"One vector must be a scalar multiple of the other. Comparing the $\hat i$ components, the scalar is $-2$. So $m=(-2)(-3)=6$ and $n=(-2)(4)=-8$, and $m+n=-2$.",
      num(next(m + n for m in range(-20, 21) for n in range(-20, 21) if 2 * m == 12 and 2 * n == -16 and -3 * n == 4 * m), -2, 2, 14, -14))
    _Aa, _Bb = (1, 2, -1), (4, -1, 5)
    _div = lambda p: isclose(size(lin((1, p), (-1, _Aa))), 2 * size(lin((1, p), (-1, _Bb)))) and isclose(size(lin((1, p), (-1, _Aa))) + size(lin((1, p), (-1, _Bb))), size(lin((1, _Aa), (-1, _Bb))))
    q("12-10.5", 2, r"$A$ and $B$ have position vectors $\hat i+2\hat j-\hat k$ and $4\hat i-\hat j+5\hat k$. $P$ divides $AB$ internally in the ratio $2:1$, with $AP$ longer than $PB$. What is the position vector of $P$?",
      [r"$3\hat i+3\hat k$", r"$2\hat i+\hat j+\hat k$", r"$7\hat i-4\hat j+11\hat k$", r"$\dfrac52\hat i+\dfrac12\hat j+2\hat k$"],
      r"$P$ is nearer to $B$, so $B$ gets the larger weight: $\dfrac{2\vec b+1\vec a}{2+1}=\dfrac{(8+1)\hat i+(-2+2)\hat j+(10-1)\hat k}3=3\hat i+3\hat k$. $2\hat i+\hat j+\hat k$ has the weights the wrong way round, and $7\hat i-4\hat j+11\hat k$ divides $AB$ externally.",
      only(_div((3, 0, 3)), _div((2, 1, 1)), _div((7, -4, 11)), _div((2.5, .5, 2))))
    _s6 = lambda v: abs(size(v) - 6) < 1e-9 and size(lin((1, v), (-2, (1, 2, 2)))) < 1e-9
    q("12-10.5", 2, r"$\vec a=3\hat i-\hat j+\hat k$ and $\vec b=-2\hat i+3\hat j+\hat k$. Which vector has magnitude 6 and the same direction as $\vec a+\vec b$?",
      [r"$2\hat i+4\hat j+4\hat k$", r"$6\hat i+12\hat j+12\hat k$", r"$\hat i+2\hat j+2\hat k$", r"$-2\hat i-4\hat j-4\hat k$"],
      r"$\vec a+\vec b=\hat i+2\hat j+2\hat k$, which has magnitude $\sqrt{1+4+4}=3$. Multiply it by $\dfrac63=2$. (Multiplying by 6 gives magnitude 18, because $\hat i+2\hat j+2\hat k$ is not a unit vector.)",
      only(_s6((2, 4, 4)), _s6((6, 12, 12)), _s6((1, 2, 2)), _s6((-2, -4, -4))))

    # ------------------------------------------------------------ 11 Three Dimensional Geometry
    _d = (3, 4, 0)
    _par = lambda v: abs(size(v) - 1) < 1e-9 and abs(sum(a * b for a, b in zip(v, _d)) ** 2 - 25) < 1e-9
    q("12-11.2", 1, "Which are the direction cosines of the line through the points $(2,-1,4)$ and $(5,3,4)$?",
      [r"$\dfrac35,\ \dfrac45,\ 0$", "$3,\\ 4,\\ 0$", r"$\dfrac37,\ \dfrac47,\ 0$", r"$\dfrac35,\ \dfrac45,\ 1$"],
      r"The differences of the coordinates, $3,4,0$, are direction ratios. Divide them by the distance between the points, $\sqrt{9+16+0}=5$, to get direction cosines. Their squares must add up to 1: $\dfrac9{25}+\dfrac{16}{25}+0=1$.",
      only(_par((3 / 5, 4 / 5, 0)), _par((3, 4, 0)), _par((3 / 7, 4 / 7, 0)), _par((3 / 5, 4 / 5, 1))))
    _p2 = [(3 - 2 * t, -1 + 4 * t, 3 + F(5, 2) * t) for t in (0, 1, 3)]
    _dr = lambda v: all(a[0] * v[1] == a[1] * v[0] and a[1] * v[2] == a[2] * v[1] and a[0] * v[2] == a[2] * v[0] for a in (lin((1, _p2[1]), (-1, _p2[0])), lin((1, _p2[2]), (-1, _p2[0]))))
    q("12-11.3", 2, r"What are direction ratios of the line $\dfrac{3-x}2=\dfrac{y+1}4=\dfrac{2z-6}5$?",
      ["$-4,\\ 8,\\ 5$", "$2,\\ 4,\\ 5$", "$-2,\\ 4,\\ 5$", "$4,\\ 8,\\ 5$"],
      r"Direction ratios can be read off only when $x$, $y$ and $z$ have coefficient $+1$. Rewrite the line as $\dfrac{x-3}{-2}=\dfrac{y+1}4=\dfrac{z-3}{5/2}$. The direction ratios are $-2,\,4,\,\dfrac52$, or, multiplying by 2, $-4,\,8,\,5$.",
      only(_dr((-4, 8, 5)), _dr((2, 4, 5)), _dr((-2, 4, 5)), _dr((4, 8, 5))))
    _P0, _Q0 = (1, 0, 2), (3, 1, -1)
    _hit = lambda p: p[2] == 0 and abs(size(lin((1, p), (-1, _P0))) + size(lin((1, p), (-1, _Q0))) - size(lin((1, _P0), (-1, _Q0)))) < 1e-9
    q("12-11.3", 2, "At which point does the line through $(1,0,2)$ and $(3,1,-1)$ meet the XY-plane?",
      [r"$\left(\dfrac73,\ \dfrac23,\ 0\right)$", r"$\left(\dfrac53,\ \dfrac13,\ 0\right)$", r"$(2,\ 1,\ 0)$", r"$\left(\dfrac43,\ \dfrac23,\ 0\right)$"],
      r"The direction is $(2,1,-3)$, so points of the line are $(1+2\lambda,\ \lambda,\ 2-3\lambda)$. In the XY-plane $z=0$, so $\lambda=\dfrac23$. The point is $\left(1+\dfrac43,\ \dfrac23,\ 0\right)=\left(\dfrac73,\ \dfrac23,\ 0\right)$.",
      only(_hit((F(7, 3), F(2, 3), 0)), _hit((F(5, 3), F(1, 3), 0)), _hit((2, 1, 0)), _hit((F(4, 3), F(2, 3), 0))))
    _on = lambda p: F(p[0] - 5, 3) == F(p[1], 2) == F(4 - p[2], 1)
    _para = lambda a, b: a == (2, -1, 3) and _on(lin((1, (5, 0, 4)), (1, b))) and _on(lin((1, (5, 0, 4)), (-2, b)))
    q("12-11.3", 2, r"Which is the vector equation of the line that passes through $(2,-1,3)$ and is parallel to $\dfrac{x-5}3=\dfrac y2=\dfrac{4-z}1$?",
      [r"$\vec r=(2\hat i-\hat j+3\hat k)+\lambda(3\hat i+2\hat j-\hat k)$", r"$\vec r=(2\hat i-\hat j+3\hat k)+\lambda(3\hat i+2\hat j+\hat k)$",
       r"$\vec r=(3\hat i+2\hat j-\hat k)+\lambda(2\hat i-\hat j+3\hat k)$", r"$\vec r=(2\hat i-\hat j+3\hat k)+\lambda(5\hat i+4\hat k)$"],
      r"A line through the point $\vec a$ parallel to $\vec b$ is $\vec r=\vec a+\lambda\vec b$. Here $\dfrac{4-z}1=\dfrac{z-4}{-1}$, so $\vec b=3\hat i+2\hat j-\hat k$. $5\hat i+4\hat k$ is a point on the given line, not its direction.",
      only(_para((2, -1, 3), (3, 2, -1)), _para((2, -1, 3), (3, 2, 1)), _para((3, 2, -1), (2, -1, 3)), _para((2, -1, 3), (5, 0, 4))))
    _right = lambda k: abs(size((-2, -2 - k, k + 1)) ** 2 - size((1, -2, k)) ** 2 - size((3, k, -1)) ** 2) < 1e-9
    q("12-11.4", 2, r"For which value of $k$ are the lines $\dfrac{x-1}1=\dfrac{2-y}2=\dfrac zk$ and $\dfrac{x+3}3=\dfrac yk=\dfrac{z-5}{-1}$ perpendicular?",
      ["$1$", "$-3$", "$-1$", "$3$"],
      r"Write $\dfrac{2-y}2$ as $\dfrac{y-2}{-2}$. The direction ratios are $1,-2,k$ and $3,k,-1$. For perpendicular lines $1\cdot3+(-2)k+k(-1)=0$, so $3-3k=0$ and $k=1$. (Using $+2$ instead of $-2$ gives $k=-3$.)",
      only(_right(1), _right(-3), _right(-1), _right(3)))
    q("12-11.5", 2, r"What is the distance between the parallel lines $\vec r=(\hat i+2\hat j)+\lambda(2\hat i+\hat j+2\hat k)$ and $\vec r=(\hat i+5\hat j+3\hat k)+\mu(2\hat i+\hat j+2\hat k)$?",
      ["$3$", r"$3\sqrt2$", "$9$", "$1$"],
      r"For parallel lines with direction $\vec b$, the distance is $\dfrac{|\vec b\times(\vec a_2-\vec a_1)|}{|\vec b|}$. Here $\vec a_2-\vec a_1=3\hat j+3\hat k$, and $\vec b\times(3\hat j+3\hat k)=-3\hat i-6\hat j+6\hat k$, of magnitude 9. With $|\vec b|=3$, the distance is $\dfrac93=3$. ($3\sqrt2$ is the distance between the two given points, which is not along the common perpendicular.)",
      num(gap((1, 2, 0), (2, 1, 2), (1, 5, 3), (2, 1, 2)), 3, 3 * sqrt(2), 9, 1))

    # ------------------------------------------------------------ 13 Probability
    _orders = list(permutations("GGGGDDD", 3))
    q("12-13.3", 2, "A box has 4 good bulbs and 3 defective bulbs. Bulbs are taken out one at a time at random and not put back. What is the probability that the first defective bulb is the third one taken out?",
      [r"$\dfrac6{35}$", r"$\dfrac{48}{343}$", r"$\dfrac37$", r"$\dfrac{18}{35}$"],
      r"The order must be good, good, defective. By the multiplication theorem, $P=\dfrac47\times\dfrac36\times\dfrac35=\dfrac{36}{210}=\dfrac6{35}$. Each factor is a conditional probability, given what was already taken out. ($\dfrac{48}{343}$ is the answer if the bulbs are put back.)",
      num(sum(o == ("G", "G", "D") for o in _orders) / len(_orders), 6 / 35, 48 / 343, 3 / 7, 18 / 35))
    # 100 equally likely outcomes: 60 in A, 30 of those also in B, and 40 in B altogether
    _om = [(True, True)] * 30 + [(True, False)] * 30 + [(False, True)] * 10 + [(False, False)] * 30
    _have = sum(a for a, b in _om) == 60 and sum(b for a, b in _om) == 40 and sum(b for a, b in _om if a) * 2 == 60
    q("12-13.3", 2, r"$P(A)=0.6$, $P(B)=0.4$ and $P(B|A)=0.5$. What is $P(A|B)$?",
      ["0.75", "0.5", "0.3", "0.6"],
      r"By the multiplication theorem, $P(A\cap B)=P(A)\,P(B|A)=0.6\times0.5=0.3$. The same product can be written $P(B)\,P(A|B)$, so $P(A|B)=\dfrac{0.3}{0.4}=0.75$. $P(A|B)$ and $P(B|A)$ are different in general.",
      num(_have * sum(a for a, b in _om if b) / sum(b for a, b in _om), .75, .5, .3, .6))
    q("12-13.5", 2, "A disease affects 1% of the people in a city. A test is positive for 90% of the people who have the disease and for 5% of those who do not. A person chosen at random tests positive. What is the probability that this person has the disease?",
      [r"$\dfrac2{13}$", r"$\dfrac9{10}$", r"$\dfrac1{100}$", r"$\dfrac{18}{19}$"],
      r"By Bayes' theorem, $\dfrac{0.01\times0.90}{0.01\times0.90+0.99\times0.05}=\dfrac{0.0090}{0.0090+0.0495}=\dfrac{90}{585}=\dfrac2{13}$. Think of 10,000 people: 100 have the disease and 90 of them test positive, while 495 of the 9,900 healthy people also test positive. So most positive results come from healthy people.",
      num(F(sum(1 for n in range(10000) if n < 90), sum(1 for n in range(10000) if n < 90 or 100 <= n < 100 + 9900 // 20)), 2 / 13, 9 / 10, 1 / 100, 18 / 19))
