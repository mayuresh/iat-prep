"""Chemistry questions. Format and rules: tools/question_bank.py.

Run `python tools/questions_chemistry.py` to check every answer and write site/bank/chem-*.json.
"""
import re
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import acos, cos, degrees, dist, exp, isclose, log, log10, pi, radians, sin, sqrt

from question_bank import Bank, num, only

bank = Bank("chem")

# ---------------------------------------------------------------- Molecules from SMILES
VALENCE = {"C": 4, "N": 3, "O": 2, "S": 2, "P": 3, "F": 1, "Cl": 1, "Br": 1, "I": 1, "B": 3}
ORDER = {"-": 1, "=": 2, "#": 3, "/": 1, "\\": 1}
TOKEN = re.compile(r"\[(\d*)([A-Za-z][a-z]?)(@*)(H?)(\d*)([+-]?)(\d*)\]|(Cl|Br|[BCNOSPFI]|[cnos])|([-=#/\\])|([()])|(\d)|(\.)")


class Mol:
    """A small molecule graph. Hydrogens are implicit, so editing bonds keeps every valence right."""

    def __init__(self, smiles=""):
        self.atoms, self.bonds = [], []  # atom: [symbol, aromatic, charge, fixed H count or None, isotope]
        last, order, stack, rings, at = None, None, [], {}, 0
        while at < len(smiles):
            t = TOKEN.match(smiles, at)
            if not t:
                raise ValueError(f"cannot read SMILES {smiles} at {at}")
            at = t.end()
            iso, sym, _, h, hs, sign, size, plain, bond, paren, ring, dot = t.groups()
            if sym or plain:
                s = sym or plain
                fixed = (int(hs or 1) if h else 0) if sym else None
                charge = int(size or 1) * (1 if sign == "+" else -1) if sign else 0
                i = self.add(s.capitalize(), s.islower(), charge, fixed, iso or "")
                if last is not None:
                    self.join(last, i, order or (1.5 if self.atoms[last][1] and s.islower() else 1))
                last, order = i, None
            elif bond:
                order = ORDER[bond]
            elif paren == "(":
                stack.append(last)
            elif paren:
                last = stack.pop()
            elif dot:
                last = None
            elif ring in rings:
                j, o = rings.pop(ring)
                self.join(last, j, order or o or (1.5 if self.atoms[last][1] and self.atoms[j][1] else 1))
                order = None
            else:
                rings[ring], order = (last, order), None
        if rings or stack:
            raise ValueError(f"unfinished SMILES {smiles}")
        for i in range(len(self.atoms)):
            self.h(i)

    def add(self, sym, aromatic=False, charge=0, fixed=None, iso=""):
        self.atoms.append([sym, aromatic, charge, fixed, iso])
        self.bonds.append({})
        return len(self.atoms) - 1

    def join(self, i, j, order=1):
        self.bonds[i][j] = self.bonds[j][i] = order

    def cut(self, i, j):
        del self.bonds[i][j], self.bonds[j][i]

    def h(self, i):
        sym, aromatic, charge, fixed, _ = self.atoms[i]
        if fixed is not None:
            return fixed
        free = VALENCE[sym] + charge - sum(self.bonds[i].values())
        if free < 0 and not aromatic:
            raise ValueError(f"too many bonds on {sym}")
        return max(0, int(free))

    def classes(self):
        """Atoms that are equivalent by symmetry get the same label."""
        label = {i: hash((*map(str, a), self.h(i))) for i, a in enumerate(self.atoms)}
        for _ in range(16):  # the same number of rounds for every molecule, so labels can be compared
            label = {i: hash((label[i], tuple(sorted((label[j], o) for j, o in self.bonds[i].items())))) for i in label}
        return label

    def parts(self):
        """One identity key per separate molecule: equal keys mean the same constitution."""
        label, seen, keys = self.classes(), set(), []
        for start in label:
            if start in seen:
                continue
            group, todo = set(), [start]
            while todo:
                i = todo.pop()
                if i not in group:
                    group.add(i)
                    todo += self.bonds[i]
            seen |= group
            keys.append(tuple(sorted(label[i] for i in group)))
        return sorted(keys)

    def formula(self):
        count = Counter(a[0] for a in self.atoms)
        count["H"] += sum(map(self.h, range(len(self.atoms))))
        return count

    def pairs(self, a, b, order):
        """Bonded atom pairs (a, b) of the given bond order."""
        return [(i, j) for i, x in enumerate(self.atoms) for j, o in self.bonds[i].items()
                if x[0] == a and self.atoms[j][0] == b and o == order]

    def carbons(self, i):
        return [j for j in self.bonds[i] if self.atoms[j][0] == "C"]

    def centres(self):
        """Carbon atoms with four different groups."""
        label = self.classes()
        return [i for i, a in enumerate(self.atoms) if a[0] == "C" and not a[1] and self.h(i) <= 1
                and len(self.bonds[i]) + self.h(i) == 4 and len({label[j] for j in self.bonds[i]}) == len(self.bonds[i])]

    def alpha_h(self):
        """Hydrogens on the carbons next to a C=O carbon of an aldehyde or ketone."""
        found = {a for c, _ in self.carbonyls() for a in self.carbons(c)}
        return sum(self.h(a) for a in found if not self.atoms[a][1])

    def carbonyls(self):
        return [(c, o) for c, o in self.pairs("C", "O", 2) if all(self.atoms[j][0] == "C" or j == o for j in self.bonds[c])]

    def aldehydes(self):
        return [c for c, _ in self.carbonyls() if self.h(c)]


def same(a, b):
    return Mol(a).parts() == Mol(b).parts() if isinstance(a, str) else a.parts() == Mol(b).parts()


def gives(product_mol, *options):
    """only() for structures: the worked-out product is the first option and no other."""
    return only(*(same(product_mol, o) for o in options))


def alkenes(m):
    return [(i, j) for i, j in m.pairs("C", "C", 2) if i < j]


def ozonolysis(smiles):
    m = Mol(smiles)
    for i, j in alkenes(m):
        m.cut(i, j)
        for c in (i, j):
            m.join(c, m.add("O"), 2)
    return m


def add_hx(smiles, x, anti=False):
    """H and X added over the C=C bond: X goes to the carbon with fewer H (or more H, if anti)."""
    m = Mol(smiles)
    (i, j), = alkenes(m)
    few, many = sorted((i, j), key=m.h)
    assert m.h(few) != m.h(many)
    m.join(i, j, 1)
    m.join(many if anti else few, m.add(x))
    return m


def grignard(smiles, group="C"):
    """RMgX, then water: the group (its first atom bonds) adds to each aldehyde or ketone C=O."""
    m = Mol(smiles)
    for c, o in m.carbonyls():
        extra = Mol(group)
        shift = len(m.atoms)
        m.atoms += [list(a) for a in extra.atoms]
        m.bonds += [{j + shift: k for j, k in b.items()} for b in extra.bonds]
        m.join(c, o, 1)
        m.join(c, shift)
    return m


def aldol(a, b):
    """Crossed aldol condensation: CH2 or CH3 carbon next to C=O in a, joined by C=C to the C=O carbon of b."""
    m = Mol(a + "." + b)
    first = len(Mol(a).atoms)
    alpha = max((x for c, _ in m.carbonyls() if c < first for x in m.carbons(c)), key=m.h)
    c, o = next((c, o) for c, o in m.carbonyls() if c >= first)
    m.cut(c, o)
    m.join(alpha, c, 2)
    return m


def sigma_pi(smiles):
    m = Mol(smiles)
    heavy = sum(map(len, m.bonds)) // 2
    return heavy + m.formula()["H"], sum(o - 1 for b in m.bonds for o in b.values()) // 2


def huckel(electrons):
    return electrons % 4 == 2


# ---------------------------------------------------------------- Formulae, atoms and ions
WEIGHT = dict(H=1, C=12, N=14, O=16, F=19, Na=23, Mg=24, Al=27, S=32, Cl=35.5, K=39, Ca=40, Mn=55, Fe=56, Cu=63.5, Br=80, Ag=108, I=127, Ba=137)


def parse(formula):
    formula = re.sub(r"\(([A-Za-z0-9]+)\)(\d+)", lambda m: m[1] * int(m[2]), formula)
    count = Counter()
    for sym, n in re.findall(r"([A-Z][a-z]?)(\d*)", formula):
        count[sym] += int(n or 1)
    return count


def mass(formula):
    return sum(WEIGHT[s] * n for s, n in parse(formula).items())


def ox(formula, atom, charge=0, **known):
    """Average oxidation number of one element from the charge balance."""
    known = {"H": 1, "O": -2, "K": 1, "Na": 1, "F": -1, "Cl": -1, "Fe": 2, **known}
    count = parse(formula)
    return F(charge - sum(known[s] * n for s, n in count.items() if s != atom), count[atom])


def aufbau(z):
    """[(n, l, electrons), ...] in order of filling (n + l rule)."""
    shells = []
    for n, l in sorted(((n, l) for n in range(1, 10) for l in range(min(n, 4))), key=lambda s: (sum(s), s[0])):
        if z <= 0:
            break
        shells.append((n, l, min(z, 4 * l + 2)))
        z -= 4 * l + 2
    return shells


def mo(electrons):
    """(bond order, unpaired electrons) of a second-row diatomic species."""
    order, unpaired = F(0), 0
    for size, sign in ((2, 1), (2, -1), (2, 1), (2, -1), (4, 1), (2, 1), (4, -1), (2, -1)):
        n = max(0, min(size, electrons))
        electrons -= n
        order += F(sign * n, 2)
        unpaired += min(n, size - n)
    return order, unpaired


def pairs(valence, single=0, double=0, charge=0):
    """(atoms joined, lone pairs) on a central atom, for VSEPR."""
    return single + double, F(valence - charge - single - 2 * double, 2)


SHAPE = {(2, 0): "linear", (3, 0): "trigonal planar", (2, 1): "bent", (4, 0): "tetrahedral", (3, 1): "trigonal pyramidal",
         (2, 2): "bent", (5, 0): "trigonal bipyramidal", (4, 1): "see-saw", (3, 2): "T-shaped", (2, 3): "linear",
         (6, 0): "octahedral", (5, 1): "square pyramidal", (4, 2): "square planar"}
GROUP = {m: i for i, m in enumerate("Sc Ti V Cr Mn Fe Co Ni Cu Zn".split(), 3)}


def d_count(metal, state):
    return GROUP[metal] - state


def unpaired(d, field="high"):
    """Unpaired d electrons: "high" spin (any geometry), octahedral "low" spin, or "square" planar."""
    levels = {"high": (5,), "low": (3, 2), "square": (4, 1)}[field]
    total = 0
    for size in levels:
        n = min(d, 2 * size)
        d -= n
        total += min(n, 2 * size - n)
    return total


def moment(n):
    return sqrt(n * (n + 2))


def ordered(data, *claims):
    """only() for claimed orders, each a string of names from smallest to largest."""
    return only(*(c.split() == sorted(c.split(), key=data.get) for c in claims))


def q(section, difficulty, stem, options, solution, check, **more):
    """bank.q, plus: every structure must be readable and no two options may show the same molecule."""
    find = re.compile(r"\[\[smiles:(.+?)\]\](?!\])")
    try:
        for text in (stem, solution):
            [Mol(s) for s in find.findall(text)]
        drawn = [find.findall(o) for o in options]
        keys = [(str([Mol(s).parts() for s in d]), find.sub("", o) + "".join(re.findall(r"[@/\\]+", o))) for d, o in zip(drawn, options) if d]
        if len(set(keys)) != len(keys):
            bank.problems.append(f"two options show the same molecule: {stem}")
    except ValueError as problem:
        bank.problems.append(f"{problem}: {stem}")
    bank.q(section, difficulty, stem, options, solution, check, **more)


S = lambda smiles: f"[[smiles:{smiles}]]"
R, H, C, ME, NA, FARADAY = 8.314, 6.626e-34, 2.998e8, 9.109e-31, 6.022e23, 96500

# ---------------------------------------------------------------- Class 11
# 1 Some Basic Concepts of Chemistry
q("11-01.10", 2, "250 mL of 0.40 M glucose solution is boiled until its volume is 100 mL. Then 40 mL of this hot solution is mixed with 60 mL of 0.25 M glucose solution. What is the final concentration, if volumes simply add?",
  ["0.55 M", "0.31 M", "0.63 M", "0.40 M"],
  r"Boiling removes only water: $0.40\times\dfrac{250}{100}=1.0$ M. After mixing, the moles add: $\dfrac{40\times1.0+60\times0.25}{100}=0.55$ M.",
  num((0.250 * 0.40 * 40 / 100 + 0.060 * 0.25) / 0.100, 0.55, 0.31, 0.63, 0.40), covers="2026-14")
q("11-01.3", 2, r"At low pressure, one mole of a real gas follows $PV=RT+BP$, where $B$ depends only on the temperature. Which quantity has the same dimensions as the product $BP$?",
  ["Energy", "Force", "Power", "Momentum"],
  r"Every term in the equation has the same dimensions, so $BP$ has the dimensions of $PV$. Pressure $\times$ volume $=\dfrac{\text{force}}{\text{area}}\times\text{volume}=\text{force}\times\text{length}$, which is energy.",
  only(*(d == tuple(a + b for a, b in zip((1, -1, -2), (0, 3, 0))) for d in ((1, 2, -2), (1, 1, -2), (1, 2, -3), (1, 1, -1)))), covers="2022-10")
q("11-01.2", 1, "A crystal of iodine keeps its shape, but iodine vapour spreads out to fill any container. What is the reason?",
  ["In the crystal the particles are held close together in an orderly way; in the vapour they are far apart and move freely",
   "The iodine molecules in the vapour are much larger than those in the crystal",
   "The molecules break up into single electrons and nuclei when iodine becomes a vapour",
   "The particles in the crystal have no energy, and those in the vapour do"],
  "Melting or vaporising does not change the molecules themselves. What changes is their spacing and freedom to move. The large empty spaces are also why a gas is easy to compress and a solid is not.",
  "NCERT 11-01.2: Particles are held very close to each other", covers="2023-11")
q("11-01.8", 2, r"Copper has a density of $8.96\ \text{g cm}^{-3}$ and a molar mass of $63.5\ \text{g mol}^{-1}$. How many copper atoms are there, on average, in a cube of the metal with edge $361\ \text{pm}$? ($N_A=6.02\times10^{23}\ \text{mol}^{-1}$)",
  ["4", "2", "6", "8"],
  r"Volume $=(3.61\times10^{-8}\ \text{cm})^3=4.70\times10^{-23}\ \text{cm}^3$. Mass $=8.96\times4.70\times10^{-23}=4.22\times10^{-22}$ g. Number of atoms $=\dfrac{4.22\times10^{-22}}{63.5}\times6.02\times10^{23}\approx4$.",
  num(8960 * (361e-12) ** 3 / (0.0635 / 6.022e23), 4, 2, 6, 8, tol=0.01), covers="2020-1")
_fe = lambda f: parse(f)["Fe"] * 56 / mass(f)
q("11-01.9", 1, "Which of these iron minerals has the highest percentage of iron by mass? (Fe = 56, O = 16, C = 12, S = 32)",
  [r"Magnetite, $\ce{Fe3O4}$", r"Haematite, $\ce{Fe2O3}$", r"Siderite, $\ce{FeCO3}$", r"Iron pyrites, $\ce{FeS2}$"],
  r"$\ce{Fe3O4}$: $\dfrac{168}{232}=72.4\%$. $\ce{Fe2O3}$: $\dfrac{112}{160}=70\%$. $\ce{FeCO3}$: $\dfrac{56}{116}=48.3\%$. $\ce{FeS2}$: $\dfrac{56}{120}=46.7\%$.",
  only(*(_fe(f) == max(map(_fe, ("Fe3O4", "Fe2O3", "FeCO3", "FeS2"))) for f in ("Fe3O4", "Fe2O3", "FeCO3", "FeS2"))), covers="2023-4")
q("11-01.10", 2, r"5.4 g of aluminium is heated with 14.2 g of chlorine: $\ce{2Al + 3Cl2 -> 2AlCl3}$. What is the greatest mass of $\ce{AlCl3}$ that can form? (Al = 27, Cl = 35.5)",
  ["17.8 g", "26.7 g", "19.6 g", "13.4 g"],
  r"Both are 0.20 mol. But 0.20 mol of Al would need 0.30 mol of $\ce{Cl2}$, so chlorine runs out first. $0.20\ \text{mol}\ \ce{Cl2}$ gives $0.20\times\dfrac23=0.133$ mol of $\ce{AlCl3}$, which is $0.133\times133.5=17.8$ g.",
  num(min(5.4 / 27, 14.2 / 35.5 * 1 / 3) * mass("AlCl3"), 17.8, 26.7, 19.6, 13.4, tol=0.003))
q("11-01.9", 2, r"On strong heating, crystals of $\ce{MgSO4.xH2O}$ lose 51.2% of their mass as water. What is $x$? (Mg = 24, S = 32, O = 16, H = 1)",
  ["7", "5", "6", "10"], r"100 g of crystals contains 51.2 g of water (2.84 mol) and 48.8 g of $\ce{MgSO4}$ ($\dfrac{48.8}{120}=0.407$ mol). The ratio is $\dfrac{2.84}{0.407}=7$.",
  num(min(range(1, 13), key=lambda x: abs(18 * x / (mass("MgSO4") + 18 * x) - 0.512)), 7, 5, 6, 10))
q("11-01.10", 2, r"A 5.0 M solution of KOH has a density of $1.23\ \text{g mL}^{-1}$. What is its molality? (molar mass of KOH = $56\ \text{g mol}^{-1}$)",
  ["5.3 m", "4.1 m", "5.0 m", "6.2 m"], r"1 L of solution has a mass of 1230 g and contains $5.0\times56=280$ g of KOH, so there is 950 g of water. Molality $=\dfrac{5.0}{0.950}=5.3$ m.",
  num(5 / (1.23 - 5 * 0.056), 5.3, 4.1, 5.0, 6.2, tol=0.01))
q("11-01.7", 1, r"Gallium has two isotopes, $\ce{^{69}Ga}$ (mass 68.93 u) and $\ce{^{71}Ga}$ (mass 70.92 u). Its average atomic mass is 69.72 u. What percentage of gallium atoms are $\ce{^{69}Ga}$?",
  ["60%", "40%", "50%", "70%"], r"Let the fraction be $x$: $68.93x+70.92(1-x)=69.72$. So $x=\dfrac{70.92-69.72}{70.92-68.93}=0.60$.",
  num(min(range(101), key=lambda p: abs(p * 68.93 + (100 - p) * 70.92 - 6972)), 60, 40, 50, 70))
q("11-01.5", 1, r"What is the ratio of the masses of oxygen that combine with 14 g of nitrogen in $\ce{N2O}$, $\ce{NO}$ and $\ce{NO2}$, in that order?",
  ["1 : 2 : 4", "1 : 1 : 2", "2 : 1 : 2", "1 : 2 : 3"], r"14 g of nitrogen is 1 mol of N atoms. It combines with 0.5, 1 and 2 mol of O atoms: 8 g, 16 g and 32 g. The ratio 1 : 2 : 4 has small whole numbers, as the law of multiple proportions says.",
  only(*([16 * parse(f)["O"] / parse(f)["N"] * r[0] / 8 for f in ("N2O", "NO", "NO2")] == list(r) for r in ((1, 2, 4), (1, 1, 2), (2, 1, 2), (1, 2, 3)))))
_atoms = lambda f, g: g / mass(f) * sum(parse(f).values()) if f != "He" else g / 4
_n = [_atoms("CH4", 8), _atoms("H2O", 9), _atoms("O2", 16), _atoms("He", 4)]
q("11-01.8", 1, "Which sample contains the greatest number of atoms? (H = 1, He = 4, C = 12, O = 16)",
  [r"8 g of $\ce{CH4}$", r"9 g of $\ce{H2O}$", r"16 g of $\ce{O2}$", r"4 g of $\ce{He}$"],
  r"Count moles of atoms, not molecules. $\ce{CH4}$: $0.5\times5=2.5$ mol. $\ce{H2O}$: $0.5\times3=1.5$ mol. $\ce{O2}$: $0.5\times2=1$ mol. He: 1 mol.",
  only(*(n == max(_n) for n in _n)))
q("11-01.10", 2, r"5.0 g of impure limestone reacts with excess hydrochloric acid and gives 1.76 g of $\ce{CO2}$. The impurities do not react. What percentage of the limestone is $\ce{CaCO3}$? (Ca = 40, C = 12, O = 16)",
  ["80%", "35%", "88%", "64%"], r"$\ce{CaCO3 + 2HCl -> CaCl2 + H2O + CO2}$. $\dfrac{1.76}{44}=0.040$ mol of $\ce{CO2}$ came from 0.040 mol of $\ce{CaCO3}$, which is 4.0 g. $\dfrac{4.0}{5.0}=80\%$.",
  num(1.76 * mass("CaCO3") / mass("CO2") / 5 * 100, 80, 35, 88, 64))

# 2 Structure of Atom
_nodes = lambda n, l: (l, n - l - 1)
q("11-02.6", 2, "An atomic orbital has two angular nodes and one radial node. Which orbital is it?",
  ["4d", "3d", "4f", "3p"], r"The number of angular nodes is $l$, so $l=2$: a d orbital. The number of radial nodes is $n-l-1=1$, so $n=4$.",
  only(*(_nodes(n, l) == (2, 1) for n, l in ((4, 2), (3, 2), (4, 3), (3, 1)))), covers="2020-8")
_top = max(aufbau(35), key=lambda s: (s[0] + s[1], s[0]))
q("11-02.6", 2, "How many radial nodes does the highest-energy occupied orbital of a bromine atom ($Z=35$) have in the ground state?",
  ["2", "1", "3", "0"], r"The configuration ends in $4s^2\,3d^{10}\,4p^5$, so the orbital is 4p. Radial nodes $=n-l-1=4-1-1=2$.",
  num(_nodes(*_top[:2])[1], 2, 1, 3, 0), covers="2023-1")
_peak = max((i / 1000 for i in range(5000)), key=lambda r: r * r * exp(-2 * 2 * r))
q("11-02.6", 2, r"At what distance from the nucleus is the 1s electron of $\ce{He+}$ most likely to be found? ($a_0$ is the Bohr radius)",
  [r"$a_0/2$", r"$a_0$", r"$2a_0$", "Zero (at the nucleus)"],
  r"The chance of finding the electron at distance $r$ depends on $4\pi r^2\psi^2$, with $\psi\propto e^{-Zr/a_0}$. This is greatest at $r=a_0/Z=a_0/2$. The density $\psi^2$ itself is largest at the nucleus, but the shell there has no volume.",
  num(_peak, 0.5, 1, 2, 0), covers="2021-12")
_psi = lambda r: r * (6 - r) * exp(-r / 3)
q("11-02.6", 3, r"With $r$ measured in units of the Bohr radius, the radial part of a hydrogen wave function is proportional to $r(6-r)\,e^{-r/3}$. Which orbital is this?",
  ["3p", "3s", "2p", "3d"],
  r"The factor $e^{-r/n}$ gives $n=3$. The function is zero at $r=6$, which is one radial node: $n-l-1=1$, so $l=1$. It is also zero at the nucleus, which is true of every orbital except s.",
  only(*(n == 3 and n - l - 1 == sum(1 for i in range(1, 400) if _psi(i / 10 - .05) * _psi(i / 10 + .05) < 0) and (l > 0) == (_psi(0) == 0) for n, l in ((3, 1), (3, 0), (2, 1), (3, 2)))), covers="2022-5")
_photons = 60 / (H * C / 310e-9)
q("11-02.3", 3, "All the light from a 60 W source of wavelength 310 nm falls on a metal, and every photon ejects one electron. The electrons carry away a total of 15 J of kinetic energy each second. What is the threshold wavelength of the metal?",
  ["413 nm", "388 nm", "233 nm", "1240 nm"],
  r"The other 45 J per second is used to free the electrons, so the work function is $\dfrac{45}{60}=0.75$ of the photon energy. As $E\propto\dfrac1\lambda$, $\lambda_0=\dfrac{310}{0.75}=413$ nm.",
  num(H * C / (H * C / 310e-9 - 15 / _photons) * 1e9, 413, 388, 233, 1240, tol=0.003), covers="2024-12")


def orbit(z, n):
    """(radius, speed) in a Bohr orbit, from the quantised angular momentum and the Coulomb force."""
    k, e2 = 8.988e9, (1.602e-19) ** 2
    r = (n * H / (2 * pi)) ** 2 / (ME * k * z * e2)
    return r, n * H / (2 * pi * ME * r)


_time = lambda z, n: orbit(z, n)[0] / orbit(z, n)[1]
q("11-02.4", 3, r"In the Bohr model, what is the ratio of the time for one revolution of the electron in the third orbit of $\ce{Li^2+}$ to that in the second orbit of $\ce{H}$?",
  ["3 : 8", "9 : 8", "27 : 8", "3 : 4"],
  r"$r\propto\dfrac{n^2}{Z}$ and $v\propto\dfrac Zn$, so the period $\dfrac{2\pi r}{v}\propto\dfrac{n^3}{Z^2}$. For $\ce{Li^2+}$: $\dfrac{27}{9}=3$. For H: $\dfrac81=8$.",
  num(_time(3, 3) / _time(1, 2), 3 / 8, 9 / 8, 27 / 8, 3 / 4), covers="2025-13")
q("11-02.4", 2, r"In which Bohr orbit of $\ce{Li^2+}$ does the electron move at half the speed of the electron in the first orbit of hydrogen?",
  ["6th", "3rd", "2nd", "12th"], r"$v\propto\dfrac Zn$. For hydrogen in $n=1$ this is 1. We need $\dfrac3n=\dfrac12$, so $n=6$.",
  num(min(range(1, 20), key=lambda n: abs(orbit(3, n)[1] - orbit(1, 1)[1] / 2)), 6, 3, 2, 12), covers="2026-1")
_wave = lambda a, b: 1 / (1.097e7 * (1 / a ** 2 - 1 / b ** 2)) * 1e9
q("11-02.4", 2, r"Hydrogen atoms are excited to the level $n=5$ and return to the ground state by all possible routes. How many of the spectral lines are in the visible region?",
  ["3", "10", "4", "1"], r"Ten different transitions are possible, but only those ending at $n=2$ (Balmer series) give visible light: $5\to2$, $4\to2$ and $3\to2$, at 434, 486 and 656 nm.",
  num(sum(1 for a, b in combinations(range(1, 6), 2) if 380 < _wave(a, b) < 760), 3, 10, 4, 1))
q("11-02.5", 2, r"A proton and an alpha particle ($\ce{He^2+}$ nucleus) have the same kinetic energy. What is the ratio of the de Broglie wavelength of the proton to that of the alpha particle?",
  ["2 : 1", "1 : 2", "4 : 1", "1 : 1"], r"$\lambda=\dfrac{h}{\sqrt{2mK}}$. For the same $K$, $\lambda\propto\dfrac1{\sqrt m}$. The alpha particle is 4 times as heavy, so its wavelength is half as long.",
  num((H / sqrt(2 * 1.6726e-27 * 1e-16)) / (H / sqrt(2 * 6.6447e-27 * 1e-16)), 2, 0.5, 4, 1, tol=0.01))
_allowed = lambda n, l, m: 0 <= l < n and abs(m) <= l
q("11-02.6", 1, "Which set of quantum numbers is NOT possible for an electron in an atom?",
  [r"$n=3,\ l=3,\ m_l=-2,\ m_s=+\frac12$", r"$n=4,\ l=2,\ m_l=0,\ m_s=-\frac12$", r"$n=2,\ l=1,\ m_l=-1,\ m_s=+\frac12$", r"$n=5,\ l=0,\ m_l=0,\ m_s=-\frac12$"],
  r"$l$ can only go from 0 to $n-1$. For $n=3$ the largest value is 2, so $l=3$ is impossible.",
  only(*(not _allowed(*s) for s in ((3, 3, -2), (4, 2, 0), (2, 1, -1), (5, 0, 0)))))
q("11-02.5", 2, r"The position of an electron is known to within $0.10\ \text{nm}$. What is the smallest possible uncertainty in its speed? ($h=6.63\times10^{-34}\ \text{J s}$, $m_e=9.11\times10^{-31}\ \text{kg}$)",
  [r"$5.8\times10^{5}\ \text{m s}^{-1}$", r"$1.2\times10^{6}\ \text{m s}^{-1}$", r"$7.3\times10^{6}\ \text{m s}^{-1}$", r"$5.8\times10^{4}\ \text{m s}^{-1}$"],
  r"$\Delta x\,\Delta p\ge\dfrac{h}{4\pi}$, so $\Delta v=\dfrac{6.63\times10^{-34}}{4\pi\times9.11\times10^{-31}\times1.0\times10^{-10}}=5.8\times10^5\ \text{m s}^{-1}$.",
  num(1.0546e-34 / 2 / 1e-10 / ME, 5.8e5, 1.2e6, 7.3e6, 5.8e4, tol=0.01))
_ion = lambda z, n: 13.6 * z * z / n ** 2
q("11-02.4", 2, r"The energy needed to remove the electron from the $n=2$ level of $\ce{Be^3+}$ is the same as the energy needed to remove it from",
  [r"the ground state of $\ce{He+}$", r"the ground state of $\ce{H}$", r"the ground state of $\ce{Li^2+}$", r"the $n=2$ level of $\ce{Li^2+}$"],
  r"The energy is $13.6\,\dfrac{Z^2}{n^2}$ eV. For $\ce{Be^3+}$ in $n=2$, $\dfrac{16}{4}=4$. $\ce{He+}$ in $n=1$ also gives $\dfrac41=4$. The others give 1, 9 and $\dfrac94$.",
  only(*(isclose(_ion(4, 2), _ion(*s)) for s in ((2, 1), (1, 1), (3, 1), (3, 2)))))

# 3 Classification of Elements and Periodicity in Properties
q("11-03.7", 2, "Which order of first ionisation enthalpies is correct?",
  ["B < Be < C < O < N", "Be < B < C < N < O", "B < Be < C < N < O", "Be < B < C < O < N"],
  "The general trend is upward from Be to O, with two exceptions. B loses a 2p electron, which is easier to remove than a 2s electron of Be. In O the electron removed shares a 2p orbital with another and is repelled by it, so O is below N.",
  ordered(dict(Be=9.32, B=8.30, C=11.26, N=14.53, O=13.62), *(s.replace("<", "") for s in ("B < Be < C < O < N", "Be < B < C < N < O", "B < Be < C < N < O", "Be < B < C < O < N"))), covers="2020-10")
_ie = [577, 1816, 2745, 11578, 14842]
q("11-03.7", 2, r"The first five ionisation enthalpies of an element M are 577, 1816, 2745, 11578 and 14842 $\text{kJ mol}^{-1}$. What is the formula of its chloride?",
  [r"$\ce{MCl3}$", r"$\ce{MCl}$", r"$\ce{MCl2}$", r"$\ce{MCl4}$"],
  "The big jump comes between the third and fourth values, so the fourth electron is in an inner shell. M has three valence electrons and forms a 3+ ion. (It is aluminium.)",
  num(max(range(1, 5), key=lambda i: _ie[i] / _ie[i - 1]), 3, 1, 2, 4), covers="2022-4")
_last = aufbau(119)[-1]
q("11-03.4", 2, "Elements up to $Z=118$ are known. What would you expect of the element with $Z=119$?",
  [r"A reactive metal that forms $\ce{M+}$ ions, with outer configuration $8s^1$", r"An unreactive gas with outer configuration $7s^2\,7p^6$",
   r"A reactive metal that forms $\ce{M^2+}$ ions, with outer configuration $8s^2$", r"A halogen with outer configuration $7s^2\,7p^5$"],
  r"The seventh period ends at $Z=118$ with $7s^2\,7p^6$. The next electron starts the 8s subshell, so element 119 would lie below francium in group 1.",
  only(_last == (8, 0, 1), _last == (7, 1, 6), _last == (8, 0, 2), _last == (7, 1, 5)), covers="2024-1")
q("11-03.7", 1, "Which oxide reacts both with hydrochloric acid and with aqueous sodium hydroxide?",
  [r"$\ce{Al2O3}$", r"$\ce{Na2O}$", r"$\ce{Cl2O7}$", r"$\ce{N2O}$"],
  r"An oxide that reacts with both acids and bases is amphoteric. $\ce{Na2O}$ is basic, $\ce{Cl2O7}$ is acidic and $\ce{N2O}$ is neutral.",
  "NCERT 11-03.7: are amphoteric (e.g., Al2O3, As2O3)", covers="2025-1")
q("11-03.7", 2, "When one mole of gaseous atoms gains one mole of electrons, energy is released. Which order of the energy released is correct?",
  ["O < S < F < Cl", "S < O < Cl < F", "O < S < Cl < F", "S < O < F < Cl"],
  "The halogens release more than the group 16 elements. Within each group, the second-period atom releases less than the one below it, because the added electron enters a small, crowded 2p subshell.",
  ordered(dict(F=328, Cl=349, O=141, S=200), *(s.replace("<", "") for s in ("O < S < F < Cl", "S < O < Cl < F", "O < S < Cl < F", "S < O < F < Cl"))))
_z = {"S": 16, "Cl": 17, "K": 19, "Ca": 20}
q("11-03.7", 1, r"Which order of ionic radii is correct?",
  [r"$\ce{Ca^2+} < \ce{K+} < \ce{Cl-} < \ce{S^2-}$", r"$\ce{S^2-} < \ce{Cl-} < \ce{K+} < \ce{Ca^2+}$", r"$\ce{K+} < \ce{Ca^2+} < \ce{S^2-} < \ce{Cl-}$", r"$\ce{Cl-} < \ce{S^2-} < \ce{K+} < \ce{Ca^2+}$"],
  "All four ions have 18 electrons. The more protons there are in the nucleus, the more tightly the same electrons are held, so the radius falls as the atomic number rises.",
  ordered({k: -v for k, v in _z.items()}, "Ca K Cl S", "S Cl K Ca", "K Ca S Cl", "Cl S K Ca"))
q("11-03.7", 2, r"Aluminium forms $\ce{AlF6^3-}$ but boron forms only $\ce{BF4-}$. Why?",
  ["Boron has only four valence orbitals (2s and 2p), but aluminium can also use its 3d orbitals", "Boron has fewer valence electrons than aluminium",
   "Fluorine is less electronegative than boron", r"The $\ce{B-F}$ bond is weaker than the $\ce{Al-F}$ bond"],
  "Both elements are in group 13 with three valence electrons. A second-period atom has only one 2s and three 2p orbitals, so its covalency cannot be more than 4. The larger third-period atom can go beyond this.",
  "NCERT 11-03.7: valence shell to accommodate more than")
_se = aufbau(34)
q("11-03.5", 1, r"In which period and group is the element with the electronic configuration $[\ce{Ar}]\,3d^{10}\,4s^2\,4p^4$?",
  ["Period 4, group 16", "Period 4, group 14", "Period 3, group 16", "Period 4, group 6"],
  "The highest value of $n$ gives the period: 4. For a p-block element the group is 10 + the number of valence electrons: $10+2+4=16$. The element is selenium.",
  only(*((p, g) == (max(s[0] for s in _se), 10 + sum(s[2] for s in _se if s[0] == 4)) for p, g in ((4, 16), (4, 14), (3, 16), (4, 6)))))
_ie2 = dict(Na=47.29, Mg=15.04, Al=18.83, Si=16.35)
q("11-03.7", 2, "Which of these elements has the largest second ionisation enthalpy?",
  ["Na", "Mg", "Al", "Si"], r"The second electron of sodium must come from $\ce{Na+}$, which has the stable neon configuration $2s^2\,2p^6$. In the other three it still comes from the third shell.",
  only(*(_ie2[e] == max(_ie2.values()) for e in _ie2)))


# 4 Chemical Bonding and Molecular Structure
_shape = lambda *a, **k: SHAPE[pairs(*a, **k)]
q("11-04.4", 2, r"What is the shape of the $\ce{ClF3}$ molecule according to VSEPR theory?",
  ["T-shaped", "Trigonal planar", "Trigonal pyramidal", "Tetrahedral"],
  "Cl has 7 valence electrons: 3 form bonds and 4 make two lone pairs. Five electron pairs are arranged as a trigonal bipyramid, with both lone pairs in equatorial positions, which leaves a T-shape.",
  only(*(_shape(7, 3) == s for s in ("T-shaped", "trigonal planar", "trigonal pyramidal", "tetrahedral"))))
_fc = lambda valence, lone, bonds: valence - lone - bonds
_nitro = (_fc(5, 0, 4), _fc(6, 4, 2), _fc(6, 6, 1))
q("11-04.1", 2, r"In the best Lewis structure of nitromethane, $\ce{CH3NO2}$, nitrogen has one double bond and one single bond to oxygen. What are the formal charges on N, on the double-bonded O and on the single-bonded O, in that order?",
  ["+1, 0, −1", "0, 0, 0", "+1, −1, 0", "−1, 0, +1"],
  r"Formal charge = valence electrons − lone-pair electrons − bonds. N: $5-0-4=+1$. Double-bonded O: $6-4-2=0$. Single-bonded O: $6-6-1=-1$. The sum is 0, as it must be for a neutral molecule.",
  only(*(_nitro == t for t in ((1, 0, -1), (0, 0, 0), (1, -1, 0), (-1, 0, 1)))), covers="2020-3")
_tbp = [(0, 0, 1), (0, 0, -1)] + [(cos(a), sin(a), 0) for a in (0, 2 * pi / 3, 4 * pi / 3)]
_angles = Counter(round(degrees(acos(max(-1, min(1, sum(x * y for x, y in zip(_tbp[0], v))))))) for v in _tbp[1:])
q("11-04.4", 2, r"In the most stable structure of $\ce{PCl4F}$, the most electronegative atom takes an axial position. What are the ideal $\ce{F-P-Cl}$ angles?",
  ["Three of 90° and one of 180°", "Two of 90° and two of 120°", "Four of 90°", "One of 90° and three of 120°"],
  "Phosphorus has five bond pairs: a trigonal bipyramid. The axial F is at 90° to the three equatorial Cl atoms and at 180° to the Cl at the other end of the axis. (An equatorial F would give two angles of 90° and two of 120°.)",
  only(*(_angles == Counter(a) for a in ({90: 3, 180: 1}, {90: 2, 120: 2}, {90: 4}, {90: 1, 120: 3}))), covers="2021-1")
_hyb = lambda s: degrees(acos(s / (s - 1)))  # angle between hybrids with s-character s
q("11-04.4", 2, r"$\ce{BF3}$ reacts with ammonia to give $\ce{H3N-BF3}$. How do the $\ce{F-B-F}$ angle and the $\ce{B-F}$ bond length change?",
  ["The angle becomes smaller and the bonds become longer", "The angle becomes larger and the bonds become longer",
   "The angle becomes smaller and the bonds become shorter", "The angle stays the same and the bonds become shorter"],
  r"In $\ce{BF3}$, boron is $sp^2$ (120°) and has an empty p orbital that accepts electron density from fluorine, which gives the $\ce{B-F}$ bonds some double-bond character. The lone pair of $\ce{NH3}$ fills this orbital. Boron becomes $sp^3$ (about 109°) and the extra $\ce{B-F}$ bonding is lost.",
  only(*(small == (_hyb(1 / 4) < _hyb(1 / 3) - 1) and longer == (1 < 4 / 3) for small, longer in ((True, True), (False, True), (True, False), (False, False)))), covers="2021-2")
_edges = (12 * 5 + 20 * 6) // 2
q("11-04.6", 2, r"In the $\ce{C60}$ molecule every carbon atom is joined to three others and all four valence electrons are used in bonding. How many $\sigma$ bonds and $\pi$ bonds does the molecule have?",
  [r"90 $\sigma$ and 30 $\pi$", r"60 $\sigma$ and 60 $\pi$", r"180 $\sigma$ and 60 $\pi$", r"90 $\sigma$ and 60 $\pi$"],
  r"Each $\sigma$ bond is shared by two atoms: $\dfrac{60\times3}{2}=90$. The fourth electron of each atom is in a p orbital, and two atoms share a $\pi$ bond: $\dfrac{60}{2}=30$. Each carbon is $sp^2$ hybridised.",
  only(*((_edges, (60 * 4 - 2 * _edges) // 2) == t for t in ((90, 30), (60, 60), (180, 60), (90, 60)))), covers="2022-3")
q("11-04.1", 2, r"In white phosphorus, $\ce{P4}$, each atom is bonded to the other three and has an octet. How many $\ce{P-P}$ single bonds and how many lone pairs does the molecule have?",
  ["6 bonds and 4 lone pairs", "4 bonds and 6 lone pairs", "6 bonds and 8 lone pairs", "4 bonds and 4 lone pairs"],
  "The four atoms are at the corners of a tetrahedron, which has 6 edges: 6 bonds. These use 12 of the 20 valence electrons. The other 8 make one lone pair on each atom. The faces are triangles, so the P–P–P angle is only 60°. This strain makes white phosphorus very reactive.",
  only(*((len(list(combinations("PPPP", 2))), (4 * 5 - 2 * len(list(combinations("PPPP", 2)))) // 2) == t for t in ((6, 4), (4, 6), (6, 8), (4, 4)))), covers="2023-3")
q("11-04.4", 2, r"What are the shapes of $\ce{BrF5}$ and $\ce{ICl4-}$, in that order?",
  ["Square pyramidal and square planar", "Trigonal bipyramidal and tetrahedral", "Square pyramidal and tetrahedral", "Trigonal bipyramidal and see-saw"],
  r"Br in $\ce{BrF5}$ has 5 bond pairs and 1 lone pair. I in $\ce{ICl4-}$ has 4 bond pairs and 2 lone pairs, which sit opposite each other. Both are octahedral arrangements of six pairs.",
  only(*((_shape(7, 5), _shape(7, 4, charge=-1)) == t for t in (("square pyramidal", "square planar"), ("trigonal bipyramidal", "tetrahedral"), ("square pyramidal", "tetrahedral"), ("trigonal bipyramidal", "see-saw")))), covers="2024-4")
q("11-04.8", 2, "Which of these species is attracted by a magnet?",
  [r"$\ce{N2+}$", r"$\ce{C2}$", r"$\ce{O2^2-}$", r"$\ce{F2}$"],
  r"A paramagnetic species has unpaired electrons. $\ce{N2+}$ has 13 electrons, so one must be unpaired. In $\ce{C2}$ (12), $\ce{O2^2-}$ (18) and $\ce{F2}$ (18) all the molecular orbitals that are occupied are full.",
  only(*(mo(n)[1] > 0 for n in (13, 12, 18, 18))), covers="2023-2")
q("11-04.8", 2, "In which pair do both species have the same number of electrons and the same bond order?",
  [r"$\ce{CN-}$ and $\ce{O2^2+}$", r"$\ce{N2}$ and $\ce{O2}$", r"$\ce{NO}$ and $\ce{N2+}$", r"$\ce{O2-}$ and $\ce{F2}$"],
  r"$\ce{CN-}$ has $6+7+1=14$ electrons and $\ce{O2^2+}$ has $16-2=14$. Both have bond order 3, like $\ce{N2}$. $\ce{NO}$ (15) and $\ce{N2+}$ (13) both have bond order 2.5 but different numbers of electrons.",
  only(*(a == b and mo(a)[0] == mo(b)[0] for a, b in ((14, 14), (14, 16), (15, 13), (17, 18)))), covers="2024-2")
_change = lambda a, b: mo(b)[0] < mo(a)[0] and mo(a)[1] == 0 and mo(b)[1] > 0
q("11-04.8", 2, "Which change lowers the bond order and also turns a diamagnetic species into a paramagnetic one?",
  [r"$\ce{N2 -> N2+ + e-}$", r"$\ce{O2 -> O2+ + e-}$", r"$\ce{NO -> NO+ + e-}$", r"$\ce{O2 + e- -> O2-}$"],
  r"$\ce{N2}$ is diamagnetic with bond order 3. Losing a bonding electron leaves bond order 2.5 and one unpaired electron. $\ce{O2}$ is already paramagnetic, and $\ce{NO}$ becomes diamagnetic with a higher bond order.",
  only(_change(14, 13), _change(16, 15), _change(15, 14), _change(16, 17)), covers="2025-2")
q("11-04.8", 2, "Which of these molecules has a higher bond order after it gains one electron?",
  [r"$\ce{C2}$", r"$\ce{N2}$", r"$\ce{O2}$", r"$\ce{F2}$"],
  r"The bond order rises if the added electron goes into a bonding orbital. In $\ce{C2}$ the bonding $\sigma2p_z$ orbital is empty, so the bond order goes from 2 to 2.5. In the other three the next electron must enter an antibonding orbital.",
  only(*(mo(n + 1)[0] > mo(n)[0] for n in (12, 14, 16, 18))), covers="2026-3")
_en = dict(H=2.1, N=3.0, F=4.0)
q("11-04.3", 2, r"The dipole moment of $\ce{NH3}$ is 1.47 D but that of $\ce{NF3}$ is only 0.23 D. Why?",
  [r"In $\ce{NF3}$ the effect of the lone pair opposes that of the $\ce{N-F}$ bonds; in $\ce{NH3}$ the two effects add up",
   r"The $\ce{N-F}$ bond has a much smaller electronegativity difference than the $\ce{N-H}$ bond",
   r"$\ce{NF3}$ is planar, so its bond dipoles almost cancel", r"Nitrogen has no lone pair in $\ce{NF3}$"],
  r"Both molecules are pyramidal with a lone pair on N. In $\ce{NH3}$ the bond dipoles point towards N, the same way as the lone pair. In $\ce{NF3}$ they point towards F, away from the lone pair, so most of the effect cancels.",
  only((_en["N"] - _en["H"]) * (_en["N"] - _en["F"]) < 0, _en["F"] - _en["N"] < 0.8 * (_en["N"] - _en["H"]), _shape(5, 3) == "trigonal planar", pairs(5, 3)[1] == 0), covers="2025-14")
_dip = lambda deg: round(dist((0, 0), (1 + cos(radians(deg)), sin(radians(deg)))), 3)
q("11-04.3", 2, r"Suppose each $\ce{C-Cl}$ bond in a dichlorobenzene has a bond moment $\mu$ and the ring stays a regular hexagon. What are the dipole moments of 1,2-, 1,3- and 1,4-dichlorobenzene, in that order?",
  [r"$\sqrt3\,\mu,\ \mu,\ 0$", r"$2\mu,\ \mu,\ 0$", r"$\mu,\ \sqrt3\,\mu,\ 0$", r"$\sqrt3\,\mu,\ \mu,\ 2\mu$"],
  r"The two bond moments are at 60°, 120° and 180° to each other. Their resultant is $2\mu\cos\dfrac\theta2$: $\sqrt3\,\mu$, $\mu$ and 0. The para isomer is non-polar because its two moments cancel.",
  only(*([_dip(60), _dip(120), _dip(180)] == [round(x, 3) for x in t] for t in ((sqrt(3), 1, 0), (2, 1, 0), (1, sqrt(3), 0), (sqrt(3), 1, 2)))), covers="2022-15")
_be = dict(CO=745, CS=577, Br=193, F=159)
q("11-04.3", 2, r"Which comparison of bond enthalpies is correct for both pairs?",
  [r"$\ce{C=O} > \ce{C=S}$ and $\ce{Br-Br} > \ce{F-F}$", r"$\ce{C=O} > \ce{C=S}$ and $\ce{F-F} > \ce{Br-Br}$",
   r"$\ce{C=S} > \ce{C=O}$ and $\ce{Br-Br} > \ce{F-F}$", r"$\ce{C=S} > \ce{C=O}$ and $\ce{F-F} > \ce{Br-Br}$"],
  r"Bonds usually get weaker as the atoms get larger, because the orbitals overlap less: $\ce{C=O}$ is stronger than $\ce{C=S}$. $\ce{F2}$ is an exception. Its atoms are so small that the lone pairs on them repel each other strongly, which weakens the bond (159 against 193 $\text{kJ mol}^{-1}$).",
  only(*((_be["CO"] > _be["CS"]) == a and (_be["Br"] > _be["F"]) == b for a, b in ((True, True), (True, False), (False, True), (False, False)))), covers="2026-2")


def hybrid(smiles):
    """Hybridisation of each carbon from the number of atoms attached to it."""
    m = Mol(smiles)
    return [{2: "sp", 3: "sp2", 4: "sp3"}[len(m.bonds[i]) + m.h(i)] for i, a in enumerate(m.atoms) if a[0] == "C"]


q("11-04.6", 2, r"What is the hybridisation of the three carbon atoms in propa-1,2-diene, $\ce{CH2=C=CH2}$, from left to right?",
  [r"$sp^2,\ sp,\ sp^2$", r"$sp^2,\ sp^2,\ sp^2$", r"$sp,\ sp^2,\ sp$", r"$sp^2,\ sp^3,\ sp^2$"],
  r"Count the atoms attached. The end carbons have three (two H and one C), so they are $sp^2$. The middle carbon has only two, so it is $sp$ and uses its two p orbitals for the two $\pi$ bonds.",
  only(*(hybrid("C=C=C") == t.split() for t in ("sp2 sp sp2", "sp2 sp2 sp2", "sp sp2 sp", "sp2 sp3 sp2"))))
q("11-04.4", 1, r"Which order of $\ce{H-N-H}$ bond angles is correct?",
  [r"$\ce{NH2-} < \ce{NH3} < \ce{NH4+}$", r"$\ce{NH4+} < \ce{NH3} < \ce{NH2-}$", r"$\ce{NH3} < \ce{NH2-} < \ce{NH4+}$", r"$\ce{NH3} < \ce{NH4+} < \ce{NH2-}$"],
  r"All have four electron pairs around N. $\ce{NH4+}$ has no lone pair (109.5°), $\ce{NH3}$ has one (107°) and $\ce{NH2-}$ has two. Lone pairs repel more strongly than bond pairs and squeeze the bonds together.",
  ordered({"amide": -pairs(5, 2, charge=-1)[1], "ammonia": -pairs(5, 3)[1], "ammonium": -pairs(5, 4, charge=1)[1]},
          "amide ammonia ammonium", "ammonium ammonia amide", "ammonia amide ammonium", "ammonia ammonium amide"))
q("11-04.5", 1, r"How many $\sigma$ and $\pi$ bonds are there in acrylonitrile, $\ce{CH2=CH-C#N}$?",
  [r"6 $\sigma$ and 3 $\pi$", r"6 $\sigma$ and 2 $\pi$", r"3 $\sigma$ and 3 $\pi$", r"9 $\sigma$ and 3 $\pi$"],
  r"$\sigma$: three C–H, one in C=C, one C–C and one in C≡N, which is 6. $\pi$: one in C=C and two in C≡N, which is 3.",
  only(*(sigma_pi("C=CC#N") == t for t in ((6, 3), (6, 2), (3, 3), (9, 3)))))
_co = {"CO": F(3), "CO2": F(4, 2), "CO3": F(4, 3)}
q("11-04.3", 2, r"Which order of carbon–oxygen bond lengths is correct?",
  [r"$\ce{CO} < \ce{CO2} < \ce{CO3^2-}$", r"$\ce{CO3^2-} < \ce{CO2} < \ce{CO}$", r"$\ce{CO2} < \ce{CO} < \ce{CO3^2-}$", r"$\ce{CO} < \ce{CO3^2-} < \ce{CO2}$"],
  r"The bond order is 3 in $\ce{CO}$, 2 in $\ce{CO2}$ and $\dfrac43$ in $\ce{CO3^2-}$, where one double bond is spread over three positions by resonance. A higher bond order means a shorter bond.",
  ordered({k: -v for k, v in _co.items()}, "CO CO2 CO3", "CO3 CO2 CO", "CO2 CO CO3", "CO CO3 CO2"))
_donor = lambda s: any(m.atoms[i][0] in "NO" and m.h(i) for m in [Mol(s)] for i in range(len(m.atoms)))
q("11-04.9", 2, "Which compound can form hydrogen bonds with water but not between its own molecules?",
  ["Propanone", "Ethanol", "Ethanoic acid", "Ethanamide"],
  "A hydrogen bond needs a hydrogen atom attached to N, O or F, and a lone pair on another such atom. Propanone has the lone pairs on its oxygen, but all its hydrogen atoms are on carbon. So it can only accept hydrogen bonds from water.",
  only(*(not _donor(s) for s in ("CC(C)=O", "CCO", "CC(=O)O", "CC(N)=O"))))

# 5 Thermodynamics
q("11-05.3", 2, r"3.0 mol of an ideal gas is warmed by 20 K, once at constant volume and once at constant pressure. How much more heat is needed at constant pressure? ($R=8.314\ \text{J K}^{-1}\,\text{mol}^{-1}$)",
  ["499 J", "166 J", "748 J", "Depends on the gas"],
  r"$\Delta U$ is the same both times. At constant pressure the gas also expands and does work $p\,\Delta V=nR\,\Delta T=3.0\times8.314\times20=499$ J. This is what $C_p-C_V=R$ means for one mole, whatever the ideal gas.",
  only(isclose(1e5 * 3 * R * (320 / 1e5 - 300 / 1e5), 499, rel_tol=.002), isclose(R * 20, 499, rel_tol=.002), isclose(1.5 * 3 * R * 20, 499, rel_tol=.002), False), covers="2020-12")
_rt = R * 500 / 1000
_dn = next(n for n in range(-4, 5) if isclose((R * 500) ** n, (R * 500) ** -2))
q("11-05.3", 2, r"For a reaction between ideal gases, $K_p=K_c(RT)^{-2}$ and $\Delta H=-92.4\ \text{kJ mol}^{-1}$ at 500 K. What is $\Delta U$ at this temperature? ($R=8.314\ \text{J K}^{-1}\,\text{mol}^{-1}$)",
  [r"$-84.1\ \text{kJ mol}^{-1}$", r"$-100.7\ \text{kJ mol}^{-1}$", r"$-88.2\ \text{kJ mol}^{-1}$", r"$-96.6\ \text{kJ mol}^{-1}$"],
  r"The exponent of $RT$ is $\Delta n_g$, so $\Delta n_g=-2$. $\Delta U=\Delta H-\Delta n_gRT=-92.4+2\times8.314\times10^{-3}\times500=-92.4+8.3=-84.1\ \text{kJ mol}^{-1}$.",
  num(-92.4 - _dn * _rt, -84.1, -100.7, -88.2, -96.6, tol=0.002), covers="2021-11")
_oxide = lambda t: -221 - t * 0.179  # kJ, 2C + O2 -> 2CO
q("11-05.7", 2, r"$\Delta_rG^\circ$ for $\ce{2C(s) + O2(g) -> 2CO(g)}$ is plotted against temperature. $\Delta_rH^\circ$ and $\Delta_rS^\circ$ hardly change with temperature. What does the plot look like?",
  ["A straight line that slopes downwards, because the entropy increases", "A straight line that slopes upwards, because the entropy decreases",
   "A straight line that slopes downwards, because the reaction is exothermic", "A horizontal line, because the number of moles of gas does not change"],
  r"$\Delta G^\circ=\Delta H^\circ-T\Delta S^\circ$ is the equation of a line with slope $-\Delta S^\circ$ and intercept $\Delta H^\circ$. One mole of gas becomes two, so $\Delta S^\circ>0$ and the slope is negative. $\Delta H^\circ$ does not affect the slope.",
  only((_oxide(1000) - _oxide(500)) / 500 < 0 and 2 > 1, 2 < 1, isclose((_oxide(1000) - _oxide(500)) / 500, -221), 2 == 1), covers="2023-5")
q("11-05.5", 2, r"The mean $\ce{O-H}$ bond enthalpy in water is $464.5\ \text{kJ mol}^{-1}$. Breaking the first $\ce{O-H}$ bond, $\ce{H2O(g) -> H(g) + OH(g)}$, needs $502\ \text{kJ mol}^{-1}$. How much is needed for $\ce{OH(g) -> H(g) + O(g)}$?",
  [r"$427\ \text{kJ mol}^{-1}$", r"$464.5\ \text{kJ mol}^{-1}$", r"$502\ \text{kJ mol}^{-1}$", r"$929\ \text{kJ mol}^{-1}$"],
  r"The mean value is the average over both bonds, so the two steps add up to $2\times464.5=929\ \text{kJ mol}^{-1}$. The second step needs $929-502=427\ \text{kJ mol}^{-1}$. The two steps differ because the second bond is in $\ce{OH}$, not in $\ce{H2O}$.",
  only(*((502 + x) / 2 == 464.5 for x in (427, 464.5, 502, 929))), covers="2023-13")
_sp = [(-100 + t * 0.2) < 0 for t in range(1, 2000)]
q("11-05.6", 2, r"The reaction $\ce{2A(g) + B(g) -> C(s)}$ is exothermic. $\Delta H$ and $\Delta S$ do not change with temperature. When is the reaction spontaneous at constant pressure?",
  ["Only below a certain temperature", "Only above a certain temperature", "At every temperature", "At no temperature"],
  r"Three moles of gas become a solid, so $\Delta S<0$ and the term $-T\Delta S$ is positive. $\Delta G=\Delta H-T\Delta S$ is negative only while $T$ is small enough: $T<\dfrac{\Delta H}{\Delta S}$.",
  only(_sp[0] and not _sp[-1], not _sp[0] and _sp[-1], all(_sp), not any(_sp)), covers="2024-11")


def squeeze(volumes):
    """Work on 1 mol of gas in units of RT, each step against the final pressure of that step."""
    return sum(F(1) / b * (a - b) for a, b in zip(volumes, volumes[1:]))


q("11-05.1", 3, r"One mole of an ideal gas is compressed at constant temperature $T$ from volume $2V$ to $V$ in two steps. Each step reduces the volume by $V/2$, against a constant external pressure equal to the gas pressure at the end of that step. How much work is done on the gas?",
  [r"$\dfrac56RT$", r"$\dfrac7{12}RT$", r"$RT\ln2$", r"$RT$"],
  r"Step 1 ends at $1.5V$, where $p=\dfrac{RT}{1.5V}$: $w_1=\dfrac{RT}{1.5V}\times\dfrac V2=\dfrac{RT}3$. Step 2 ends at $V$, where $p=\dfrac{RT}V$: $w_2=\dfrac{RT}2$. Total $\dfrac56RT$. This lies between the reversible work $RT\ln2$ (the least possible) and $RT$ for a single step.",
  num(float(squeeze([F(2), F(3, 2), F(1)])), 5 / 6, 7 / 12, log(2), 1), covers="2025-11")
_final = lambda gamma: 3.0 * (1 / 3) ** gamma * 3  # pV at the end, starting from p = 3, V = 1
q("11-05.1", 2, "The same sample of an ideal gas expands reversibly from state A to the same final volume in two ways, X and Y. One is isothermal and the other is adiabatic. Which statement is correct?",
  ["Y is adiabatic, and the gas ends up cooler in Y than in X", "X is adiabatic, and the gas ends up hotter in X than in Y",
   "Y is adiabatic, and the gas ends at the same temperature in X and Y", "X is adiabatic, and the gas does less work in X than in Y"],
  "In an adiabatic expansion no heat enters, so the work is paid for by the internal energy and the gas cools. Its pressure then falls faster than in the isothermal expansion: the lower curve, Y, is adiabatic. At the same final volume the lower pressure means the lower temperature.",
  only(_final(1.4) < _final(1), _final(1.4) > _final(1), isclose(_final(1.4), _final(1)), _final(1.4) > _final(1)),
  covers="2026-4", figure=("img/chem-expansion.svg", "Pressure against volume. Two curves, X and Y, start at the same point A and fall as the volume grows. Curve Y lies below curve X and both end at the same volume."))
q("11-05.4", 2, r"The standard enthalpies of combustion of $\ce{C2H2(g)}$, $\ce{C(graphite)}$ and $\ce{H2(g)}$ are $-1300$, $-394$ and $-286\ \text{kJ mol}^{-1}$. What is the standard enthalpy of formation of $\ce{C2H2(g)}$?",
  [r"$+226\ \text{kJ mol}^{-1}$", r"$-226\ \text{kJ mol}^{-1}$", r"$+620\ \text{kJ mol}^{-1}$", r"$-1074\ \text{kJ mol}^{-1}$"],
  r"$\ce{2C + H2 -> C2H2}$. $\Delta_fH=2(-394)+(-286)-(-1300)=+226\ \text{kJ mol}^{-1}$. For combustion data it is reactants minus products.",
  only(*(isclose(2 * -394 - 286 - x, -1300) for x in (226, -226, 620, -1074))))
q("11-05.5", 1, r"The bond enthalpies of $\ce{H-H}$, $\ce{Cl-Cl}$ and $\ce{H-Cl}$ are 436, 242 and $431\ \text{kJ mol}^{-1}$. What is $\Delta H$ for $\ce{H2(g) + Cl2(g) -> 2HCl(g)}$?",
  [r"$-184\ \text{kJ}$", r"$+184\ \text{kJ}$", r"$+247\ \text{kJ}$", r"$-92\ \text{kJ}$"],
  r"Breaking bonds takes in $436+242=678$ kJ. Making two $\ce{H-Cl}$ bonds gives out $2\times431=862$ kJ. $\Delta H=678-862=-184$ kJ.",
  num(sum((436, 242)) - sum((431, 431)), -184, 184, 247, -92))
q("11-05.7", 2, r"For a reaction $\Delta_rG^\circ=-11.4\ \text{kJ mol}^{-1}$ at 298 K. What is its equilibrium constant? ($R=8.314\ \text{J K}^{-1}\,\text{mol}^{-1}$)",
  ["100", "0.01", "10", "4.6"], r"$\Delta_rG^\circ=-RT\ln K$, so $\ln K=\dfrac{11400}{8.314\times298}=4.60$ and $K=e^{4.60}\approx100$.",
  num(exp(11400 / R / 298), 100, 0.01, 10, 4.6, tol=0.01))
q("11-05.6", 1, r"The enthalpy of vaporisation of a liquid is $30.8\ \text{kJ mol}^{-1}$ and the entropy of vaporisation is $87.2\ \text{J K}^{-1}\,\text{mol}^{-1}$. What is its normal boiling point?",
  ["353 K", "283 K", "373 K", "298 K"], r"At the boiling point the liquid and vapour are in equilibrium: $\Delta G=0$, so $T=\dfrac{\Delta H}{\Delta S}=\dfrac{30800}{87.2}=353$ K. (The liquid is benzene.)",
  num(min(range(200, 500), key=lambda t: abs(30800 - 87.2 * t)), 353, 283, 373, 298))
_sys = lambda n: dict(T=300, d=n * 18 / (n * 18), Cm=n * 75 / n, U=n * 5, S=n * 70, p=1, V=n * 18, H=n * 6)
_int = lambda names: all(_sys(2)[k] == _sys(1)[k] for k in names.split())
q("11-05.1", 1, "In which set are all the properties intensive (independent of the amount of substance)?",
  ["Temperature, density, molar heat capacity", "Temperature, density, internal energy", "Pressure, volume, molar heat capacity", "Pressure, enthalpy, entropy"],
  "Join two identical samples. Temperature, pressure, density and all molar quantities stay the same. Volume, internal energy, enthalpy and entropy double, so they are extensive.",
  only(*map(_int, ("T d Cm", "T d U", "p V Cm", "p H S"))))
q("11-05.2", 3, r"0.64 g of methane is burned completely in a bomb calorimeter with heat capacity $10.0\ \text{kJ K}^{-1}$, and the temperature rises from 298.00 K to 301.54 K. What is the enthalpy of combustion of methane (to form liquid water)? (C = 12, H = 1, $R=8.314\ \text{J K}^{-1}\,\text{mol}^{-1}$)",
  [r"$-890\ \text{kJ mol}^{-1}$", r"$-885\ \text{kJ mol}^{-1}$", r"$-880\ \text{kJ mol}^{-1}$", r"$-35.4\ \text{kJ mol}^{-1}$"],
  r"0.040 mol gives out $10.0\times3.54=35.4$ kJ at constant volume, so $\Delta U=-885\ \text{kJ mol}^{-1}$. In $\ce{CH4 + 2O2 -> CO2 + 2H2O(l)}$, $\Delta n_g=1-3=-2$, so $\Delta H=\Delta U+\Delta n_gRT=-885-5=-890\ \text{kJ mol}^{-1}$.",
  num(-10 * (301.54 - 298) / (0.64 / 16) + (1 - 3) * R * 0.298, -890, -885, -880, -35.4, tol=0.0005))

# 6 Equilibrium
_slope = (log10((R * 800) ** -2) - log10((R * 400) ** -2)) / (log10(800) - log10(400))
q("11-06.4", 2, r"For $\ce{N2(g) + 3H2(g) <=> 2NH3(g)}$, a graph of $\log(K_p/K_c)$ against $\log T$ is drawn. What is its shape?",
  [r"A straight line with slope $-2$", r"A straight line with slope $+2$", "A horizontal straight line", r"A straight line with slope $-1$"],
  r"$K_p=K_c(RT)^{\Delta n}$ with $\Delta n=2-4=-2$. So $\log\dfrac{K_p}{K_c}=-2\log R-2\log T$: a straight line with slope $-2$.",
  num(_slope, -2, 2, 0, -1), covers="2022-14")
q("11-06.11", 1, r"In water, $\ce{H+}$ exists in hydrated forms such as $\ce{H9O4+}$. How many water molecules are hydrogen-bonded to the central $\ce{H3O+}$ ion in $\ce{H9O4+}$?",
  ["3", "4", "2", "1"], r"$\ce{H9O4+}$ is $\ce{H3O+}$ plus $\ce{H6O3}$, which is three water molecules. Each of the three H atoms of $\ce{H3O+}$ holds one of them by a hydrogen bond.",
  num(next(n for n in range(9) if (3 + 2 * n, 1 + n) == (9, 4)), 3, 4, 2, 1), covers="2023-15")
_h3po3 = Mol("O[PH](=O)O")
_oh = sum(_h3po3.h(o) for o in range(4) if _h3po3.atoms[o][0] == "O")
q("11-06.10", 2, r"In phosphorous acid, $\ce{H3PO3}$, one hydrogen atom is bonded directly to phosphorus. What volume of 0.10 M NaOH neutralises 50 mL of 0.10 M $\ce{H3PO3}$ completely?",
  ["100 mL", "150 mL", "50 mL", "25 mL"], r"Only hydrogen atoms attached to oxygen are acidic. The structure $\ce{HP(=O)(OH)2}$ has two $\ce{OH}$ groups, so the acid is dibasic: $\ce{H3PO3 + 2NaOH -> Na2HPO3 + 2H2O}$. Twice the moles need twice the volume.",
  num(50 * 0.10 * _oh / 0.10, 100, 150, 50, 25), covers="2020-9")


def solve(f, lo, hi):
    """Root of an increasing or decreasing function by bisection."""
    up = f(hi) > f(lo)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if (f(mid) > 0) == up else (mid, hi)
    return lo


q("11-06.7", 2, r"1.0 mol of $\ce{H2}$ and 1.0 mol of $\ce{I2}$ are heated in a closed vessel until $\ce{H2 + I2 <=> 2HI}$ reaches equilibrium, with $K_c=49$. How many moles of $\ce{HI}$ are present?",
  ["1.56", "0.78", "1.75", "0.88"], r"If $x$ mol of each reacts, $\dfrac{(2x)^2}{(1-x)^2}=49$, so $\dfrac{2x}{1-x}=7$ and $x=\dfrac79$. $\ce{HI}$: $2x=1.56$ mol. The volume cancels.",
  num(2 * solve(lambda x: (2 * x) ** 2 - 49 * (1 - x) ** 2, 0, 1), 1.56, 0.78, 1.75, 0.88, tol=0.005))
_kp = lambda a, p: (a / (1 + a) * p) ** 2 / ((1 - a) / (1 + a) * p)
q("11-06.4", 2, r"$\ce{PCl5(g) <=> PCl3(g) + Cl2(g)}$. Starting from pure $\ce{PCl5}$, half of it has dissociated at equilibrium, when the total pressure is 1.5 bar. What is $K_p$?",
  ["0.50 bar", "0.75 bar", "0.25 bar", "1.5 bar"], r"From 1 mol: 0.5 mol of each gas, 1.5 mol in total. Each partial pressure is $\dfrac{0.5}{1.5}\times1.5=0.50$ bar. $K_p=\dfrac{0.50\times0.50}{0.50}=0.50$ bar.",
  num(_kp(0.5, 1.5), 0.5, 0.75, 0.25, 1.5))


def split(k, volume):
    """Fraction of 1 mol N2O4 dissociated in a given volume."""
    return solve(lambda a: (2 * a) ** 2 / volume - k * (1 - a), 0, 1)


_base = split(0.5, 1)
q("11-06.8", 2, r"$\ce{N2O4(g) <=> 2NO2(g)}$ is endothermic. Which change increases the fraction of $\ce{N2O4}$ that is dissociated?",
  ["Adding argon at constant pressure and temperature", "Adding argon at constant volume and temperature", "Compressing the gas at constant temperature", "Cooling the gas at constant volume"],
  "At constant pressure, adding argon makes the volume larger. The equilibrium then moves to the side with more moles of gas. At constant volume argon changes no concentration, so nothing happens. Compressing favours fewer moles, and cooling favours the exothermic reverse reaction.",
  only(split(0.5, 2) > _base, split(0.5, 1) > _base, split(0.5, 0.5) > _base, split(0.25, 1) > _base))
_q = 2.0 ** 2 / (0.5 * 0.5)
q("11-06.7", 2, r"For $\ce{A(g) + B(g) <=> 2C(g)}$, $K_c=4$. At one moment a 1 L vessel contains 0.5 mol of A, 0.5 mol of B and 2.0 mol of C. What happens next?",
  ["The reaction goes backwards, because $Q_c=16$ is greater than $K_c$", "The reaction goes forwards, because $Q_c=16$ is greater than $K_c$",
   "The reaction goes backwards, because $Q_c=8$ is greater than $K_c$", "Nothing changes, because $Q_c=4$ is equal to $K_c$"],
  r"$Q_c=\dfrac{2.0^2}{0.5\times0.5}=16>4$. There is too much product, so C changes back into A and B until $Q_c$ falls to 4.",
  only(_q == 16 and _q > 4, _q == 16 and _q < 4, _q == 8 and _q > 4, _q == 4))
q("11-06.11", 1, r"What is the pH of 0.10 M acetic acid? ($K_a=1.8\times10^{-5}$)",
  ["2.9", "1.0", "4.7", "3.7"], r"$[\ce{H+}]\approx\sqrt{K_ac}=\sqrt{1.8\times10^{-6}}=1.34\times10^{-3}$ M, so pH $=2.9$. The value 4.7 is p$K_a$, not the pH.",
  num(-log10(solve(lambda h: h * h - 1.8e-5 * (0.1 - h), 0, 0.1)), 2.9, 1.0, 4.7, 3.7, tol=0.02))


def ph_buffer(ka, acid, salt):
    """Exact pH from the charge balance (acid and salt in mol/L)."""
    return solve(lambda ph: 10 ** -ph + salt - 1e-14 / 10 ** -ph - (acid + salt) * ka / (ka + 10 ** -ph), 0, 14)


q("11-06.12", 2, r"0.10 mol of NaOH is added to 1.0 L of a solution that contains 0.30 mol of acetic acid. What is the pH? (p$K_a=4.74$, $\log2=0.30$)",
  ["4.44", "4.74", "5.04", "4.26"], r"NaOH turns 0.10 mol of the acid into acetate and leaves 0.20 mol of acid. pH $=4.74+\log\dfrac{0.10}{0.20}=4.74-0.30=4.44$.",
  num(ph_buffer(10 ** -4.74, 0.2, 0.1), 4.44, 4.74, 5.04, 4.26, tol=0.003))
q("11-06.13", 2, r"The solubility product of $\ce{Mg(OH)2}$ is $1.8\times10^{-11}$. What is its solubility in 0.10 M NaOH?",
  [r"$1.8\times10^{-9}$ M", r"$1.8\times10^{-10}$ M", r"$1.7\times10^{-4}$ M", r"$4.2\times10^{-6}$ M"],
  r"NaOH already supplies $[\ce{OH-}]=0.10$ M. $[\ce{Mg^2+}]=\dfrac{1.8\times10^{-11}}{(0.10)^2}=1.8\times10^{-9}$ M. In pure water it is $1.7\times10^{-4}$ M: the common ion lowers the solubility a lot.",
  num(solve(lambda s: s * (0.1 + 2 * s) ** 2 - 1.8e-11, 0, 0.01), 1.8e-9, 1.8e-10, 1.7e-4, 4.2e-6, tol=1e-3))
_salts = [ph_buffer(4.9e-10, 0, 0.1), ph_buffer(1.8e-5, 0, 0.1), 7.0, 14 - ph_buffer(1.8e-5, 0, 0.1)]
q("11-06.11", 2, r"Which 0.1 M solution has the highest pH? ($K_a$: $\ce{HCN}$ $4.9\times10^{-10}$, $\ce{CH3COOH}$ $1.8\times10^{-5}$)",
  [r"$\ce{NaCN}$", r"$\ce{CH3COONa}$", r"$\ce{KNO3}$", r"$\ce{NH4Cl}$"],
  r"The weaker the acid, the stronger its conjugate base. $\ce{HCN}$ is the weaker acid, so $\ce{CN-}$ takes more $\ce{H+}$ from water than $\ce{CH3COO-}$ does. $\ce{KNO3}$ is neutral and $\ce{NH4Cl}$ is acidic.",
  only(*(p == max(_salts) for p in _salts)))
q("11-06.11", 2, r"What is the approximate pH of $1.0\times10^{-8}$ M HCl at 298 K?",
  ["6.98", "8.00", "7.00", "6.00"], r"An acid cannot have a pH above 7. Water itself also supplies $\ce{H+}$. From $[\ce{H+}]=10^{-8}+[\ce{OH-}]$ and $[\ce{H+}][\ce{OH-}]=10^{-14}$, $[\ce{H+}]=1.05\times10^{-7}$ M and pH $=6.98$.",
  num(-log10(solve(lambda h: h - 1e-8 - 1e-14 / h, 1e-9, 1e-5)), 6.98, 8.00, 7.00, 6.00, tol=0.001))
q("11-06.5", 2, r"Solid $\ce{NH4HS}$ is placed in an empty vessel, and $\ce{NH4HS(s) <=> NH3(g) + H2S(g)}$ comes to equilibrium at a total pressure of 0.66 bar. What is $K_p$?",
  [r"$0.11\ \text{bar}^2$", r"$0.44\ \text{bar}^2$", r"$0.33\ \text{bar}^2$", r"$0.22\ \text{bar}^2$"],
  r"The two gases form in equal amounts, so each has a partial pressure of 0.33 bar. The solid does not appear in $K_p$: $K_p=0.33\times0.33=0.11\ \text{bar}^2$.",
  num((0.66 / 2) ** 2, 0.11, 0.44, 0.33, 0.22, tol=0.02))

# 7 Redox Reactions
q("11-07.3", 2, r"In which reaction does $\ce{H2O2}$ act as the reducing agent?",
  [r"$\ce{2MnO4- + 5H2O2 + 6H+ -> 2Mn^2+ + 5O2 + 8H2O}$", r"$\ce{2Fe^2+ + H2O2 + 2H+ -> 2Fe^3+ + 2H2O}$",
   r"$\ce{PbS + 4H2O2 -> PbSO4 + 4H2O}$", r"$\ce{2I- + H2O2 + 2H+ -> I2 + 2H2O}$"],
  r"Look at the other substance. In the reaction with $\ce{MnO4-}$, Mn goes from +7 to +2, so it is reduced and $\ce{H2O2}$ is the reducing agent: its oxygen goes from −1 to 0 in $\ce{O2}$. In the others Fe, S and I are oxidised, and the oxygen of $\ce{H2O2}$ goes from −1 to −2.",
  only(*(after < before for before, after in ((ox("MnO4", "Mn", -1), 2), (2, 3), (ox("PbS", "S", Pb=2), ox("PbSO4", "S", Pb=2)), (-1, 0)))), covers="2022-1")
_e = ox("NO3", "N", -1) - ox("NH4", "N", 1)
_h = 4 + 2 * 3  # 4 H in NH4+ and 2 for each O that leaves as water
q("11-07.3", 2, r"Nitrate is reduced in acid: $\ce{NO3-}+x\,\ce{H+}+y\,\ce{e-}\rightarrow\ce{NH4+}+3\,\ce{H2O}$. What are $x$ and $y$?",
  [r"$x=10,\ y=8$", r"$x=8,\ y=8$", r"$x=10,\ y=5$", r"$x=4,\ y=3$"],
  r"Hydrogen: 4 in $\ce{NH4+}$ and 6 in $\ce{3H2O}$ make $x=10$. Charge: $-1+10-y=+1$, so $y=8$. This agrees with nitrogen going from +5 to −3.",
  only(*(x == _h and y == _e and -1 + x - y == 1 for x, y in ((10, 8), (8, 8), (10, 5), (4, 3)))), covers="2026-12")
q("11-07.3", 1, r"What is the average oxidation number of sulphur in the tetrathionate ion, $\ce{S4O6^2-}$?",
  ["+2.5", "+3", "+2", "+5"], r"$4x+6(-2)=-2$, so $x=+2.5$. It is an average: two of the sulphur atoms are at +5 and two at 0.",
  num(float(ox("S4O6", "S", -2)), 2.5, 3, 2, 5))
_dis = lambda start, *end: min(end) < start < max(end)
q("11-07.3", 2, "Which of these is a disproportionation reaction?",
  [r"$\ce{Cl2 + 2OH- -> Cl- + ClO- + H2O}$", r"$\ce{2KClO3 -> 2KCl + 3O2}$", r"$\ce{2H2S + SO2 -> 3S + 2H2O}$", r"$\ce{Zn + Cu^2+ -> Zn^2+ + Cu}$"],
  r"In disproportionation the same element in one oxidation state goes both up and down. Chlorine goes from 0 to −1 and +1. In $\ce{KClO3}$ chlorine is reduced and oxygen is oxidised. $\ce{H2S}$ with $\ce{SO2}$ is the opposite: two oxidation states of sulphur become one.",
  only(_dis(0, -1, ox("ClO", "Cl", -1)), _dis(ox("KClO3", "Cl"), -1), _dis(ox("H2S", "S"), 0), _dis(0, 2)))
_o = {"H2O": ox("H2O", "O"), "H2O2": ox("H2O2", "O"), "KO2": ox("KO2", "O"), "OF2": ox("OF2", "O")}
q("11-07.3", 2, "In which order does the oxidation number of oxygen increase?",
  [r"$\ce{H2O2} < \ce{KO2} < \ce{O2} < \ce{OF2}$", r"$\ce{KO2} < \ce{H2O2} < \ce{O2} < \ce{OF2}$", r"$\ce{OF2} < \ce{H2O2} < \ce{KO2} < \ce{O2}$", r"$\ce{H2O2} < \ce{KO2} < \ce{OF2} < \ce{O2}$"],
  r"Oxygen is $-1$ in $\ce{H2O2}$, $-\frac12$ in $\ce{KO2}$ (a superoxide), 0 in $\ce{O2}$ and $+2$ in $\ce{OF2}$, because fluorine is always $-1$.",
  ordered({**_o, "O2": 0}, "H2O2 KO2 O2 OF2", "KO2 H2O2 O2 OF2", "OF2 H2O2 KO2 O2", "H2O2 KO2 OF2 O2"))
_lost = (3 - 2) + 2 * (4 - ox("C2O4", "C", -2))
q("11-07.3", 3, r"How many moles of $\ce{KMnO4}$ are needed to oxidise one mole of iron(II) oxalate, $\ce{FeC2O4}$, completely in acid? (Both ions are oxidised.)",
  [r"$\dfrac35$", r"$\dfrac25$", r"$\dfrac15$", r"$\dfrac53$"],
  r"$\ce{Fe^2+ -> Fe^3+}$ gives 1 electron and $\ce{C2O4^2- -> 2CO2}$ gives 2, so 3 in total. Each $\ce{MnO4-}$ takes 5 to become $\ce{Mn^2+}$. The ratio is $\dfrac35$.",
  num(float(_lost / (ox("MnO4", "Mn", -1) - 2)), 3 / 5, 2 / 5, 1 / 5, 5 / 3))
q("11-07.3", 2, r"25.0 mL of 0.020 M $\ce{K2Cr2O7}$ in acid is titrated with 0.15 M $\ce{Fe^2+}$ solution. What volume of the $\ce{Fe^2+}$ solution is needed?",
  ["20.0 mL", "3.3 mL", "10.0 mL", "16.7 mL"], r"Each $\ce{Cr2O7^2-}$ takes 6 electrons (two Cr from +6 to +3), so it oxidises 6 $\ce{Fe^2+}$. $25.0\times0.020\times6=3.0$ mmol of $\ce{Fe^2+}$, which is $\dfrac{3.0}{0.15}=20.0$ mL.",
  num(25 * 0.02 * float(2 * (ox("Cr2O7", "Cr", -2) - 3)) / 0.15, 20.0, 3.3, 10.0, 16.7))
_pot = dict(Fe=0.77, Ag=0.80, I=0.54, Zn=-0.76)
q("11-07.4", 2, r"Standard electrode potentials: $\ce{Ag+/Ag}$ 0.80 V, $\ce{Fe^3+/Fe^2+}$ 0.77 V, $\ce{I2/I-}$ 0.54 V, $\ce{Zn^2+/Zn}$ −0.76 V. Which reaction is spontaneous under standard conditions?",
  [r"$\ce{2Fe^3+ + 2I- -> 2Fe^2+ + I2}$", r"$\ce{Fe^3+ + Ag -> Fe^2+ + Ag+}$", r"$\ce{I2 + 2Ag -> 2I- + 2Ag+}$", r"$\ce{Zn^2+ + 2Fe^2+ -> Zn + 2Fe^3+}$"],
  r"The species that gains electrons must belong to the couple with the higher potential. $\ce{Fe^3+}$ (0.77 V) can take electrons from $\ce{I-}$ (0.54 V): $E^\circ=+0.23$ V. The other three have negative $E^\circ$.",
  only(*(_pot[taker] > _pot[giver] for taker, giver in (("Fe", "I"), ("Fe", "Ag"), ("I", "Ag"), ("Zn", "Fe")))))
q("11-07.3", 1, r"What are the oxidation numbers of the two nitrogen atoms in ammonium nitrate, $\ce{NH4NO3}$?",
  ["−3 and +5", "+1 and +1", "−3 and +3", "+3 and +5"], r"Treat the ions separately. In $\ce{NH4+}$: $x+4=+1$, $x=-3$. In $\ce{NO3-}$: $x-6=-1$, $x=+5$. The average of +1 hides this difference.",
  only(*((ox("NH4", "N", 1), ox("NO3", "N", -1)) == t for t in ((-3, 5), (1, 1), (-3, 3), (3, 5)))))


# 8 Organic Chemistry - Some Basic Principles and Techniques
_stereo = {(alkene, *min((a, b), (b, a))) for alkene in "EZ" for a in "RS" for b in "RS"}
q("11-08.6", 3, r"How many stereoisomers does 2,5-dibromohex-3-ene, $\ce{CH3CHBrCH=CHCHBrCH3}$, have?",
  ["6", "8", "4", "3"],
  "There is one C=C bond (cis or trans) and two chiral carbon atoms, which suggests $2^3=8$. But the two halves of the molecule are the same, so (R,S) and (S,R) are one and the same meso form. Each of cis and trans has 3 forms: (R,R), (S,S) and meso. The total is 6.",
  num(len(_stereo), 6, 8, 4, 3), covers="2021-10")
q("11-08.8", 2, "On a silica gel TLC plate the solvent front moves 8.0 cm from the base line. Compound P moves 2.0 cm and compound Q moves 6.0 cm. Which statement is correct?",
  [r"Q has $R_f=0.75$ and is adsorbed less strongly by the silica than P", r"Q has $R_f=0.75$ and is adsorbed more strongly by the silica than P",
   r"P has $R_f=0.33$ and is less polar than Q", r"P has $R_f=0.25$ and is less polar than Q"],
  r"$R_f=\dfrac{\text{distance moved by the compound}}{\text{distance moved by the solvent}}$, so Q has $\dfrac{6.0}{8.0}=0.75$ and P has 0.25. Silica is polar and holds polar compounds back. P moves less, so it is held more strongly and is the more polar one.",
  only(6 / 8 == 0.75 and 6 > 2, 6 / 8 == 0.75 and 6 < 2, isclose(2 / 8, 0.33, abs_tol=.01) and 2 > 6, 2 / 8 == 0.25 and 2 > 6), covers="2026-5")
_moved = sum(1 for step in range(1000) if step % 5 == 0) / 1000
q("11-08.8", 2, r"During chromatography on silica, a compound spends 80% of the time adsorbed on the solid and 20% of the time dissolved in the moving solvent. The compound moves only while it is dissolved, and then as fast as the solvent. What is its retardation factor $R_f$?",
  ["0.20", "0.80", "0.25", "4.0"], r"The compound moves only while it is dissolved, and then it moves with the solvent. So it covers 20% of the distance that the solvent covers: $R_f=0.20$. Stronger adsorption gives a smaller $R_f$, and $R_f$ can never be more than 1.",
  num(_moved, 0.20, 0.80, 0.25, 4.0), covers="2023-12")


def chain(length, double=(), ketone=(), **groups):
    """A molecule built from its name: chain length, positions of C=C and C=O, and m2=... for a methyl on C2."""
    m = Mol("C" * length)
    for i in double:
        m.join(i - 1, i, 2)
    for i in ketone:
        m.join(i - 1, m.add("O"), 2)
    for place in groups:
        m.join(int(place[1:]) - 1, m.add("C"))
    return m


q("11-08.5", 2, "Which structure is 4-methylpent-3-en-2-one?",
  [S("CC(=O)C=C(C)C"), S("CC(=O)CC(C)=C"), S("CC(=O)C(C)=CC"), S("CC(=O)CC(C)C")],
  "Pent: five carbon atoms in the main chain. 2-one: C=O at C2, and the numbering starts from the end nearer to it. 3-en: C=C between C3 and C4. 4-methyl: a methyl group on C4.",
  gives(chain(5, double=[3], ketone=[2], m4=1), "CC(=O)C=C(C)C", "CC(=O)CC(C)=C", "CC(=O)C(C)=CC", "CC(=O)CC(C)C"))
_alkyl = {1: ["C"], 2: ["CC"], 3: ["CCC", "C(C)C"], 4: ["CCCC", "C(C)CC", "CC(C)C", "C(C)(C)C"]}
_ethers = {str(Mol(a + "O" + b).parts()) for n in (1, 2, 3) for a in _alkyl[n] for b in _alkyl[4 - n]}
q("11-08.6", 2, r"How many structural isomers with the molecular formula $\ce{C4H10O}$ are ethers?",
  ["3", "2", "4", "7"], r"The four carbon atoms are shared between the two sides of the oxygen: 1 + 3 or 2 + 2. Methyl propyl ether, methyl isopropyl ether and diethyl ether make 3. (The other four of the seven isomers are alcohols.)",
  num(len(_ethers), 3, 2, 4, 7))
_beta = {"ter": Mol("C[C+](C)C"), "sec": Mol("C[CH+]C"), "pri": Mol("C[CH2+]"), "met": Mol("[CH3+]")}
_hyper = {k: sum(m.h(j) for i, a in enumerate(m.atoms) if a[2] == 1 for j in m.bonds[i]) for k, m in _beta.items()}
q("11-08.7", 1, "Which order of carbocation stability is correct?",
  [r"$\ce{CH3+} < \ce{CH3CH2+} < \ce{(CH3)2CH+} < \ce{(CH3)3C+}$", r"$\ce{(CH3)3C+} < \ce{(CH3)2CH+} < \ce{CH3CH2+} < \ce{CH3+}$",
   r"$\ce{CH3CH2+} < \ce{CH3+} < \ce{(CH3)2CH+} < \ce{(CH3)3C+}$", r"$\ce{CH3+} < \ce{CH3CH2+} < \ce{(CH3)3C+} < \ce{(CH3)2CH+}$"],
  r"Alkyl groups release electrons and spread out the positive charge. Hyperconjugation says the same: the number of C–H bonds on the carbon atoms next to $\ce{C+}$ is 0, 3, 6 and 9.",
  ordered(_hyper, "met pri sec ter", "ter sec pri met", "pri met sec ter", "met pri ter sec"))
q("11-08.7", 1, "Which of these species is an electrophile?",
  [r"$\ce{BF3}$", r"$\ce{NH3}$", r"$\ce{CN-}$", r"$\ce{H2O}$"],
  r"An electrophile accepts an electron pair. Boron in $\ce{BF3}$ has only six electrons in its valence shell, so it has room for one more pair. The other three have a lone pair to give, so they are nucleophiles.",
  only(*(2 * bonds + 2 * lone < 8 for bonds, lone in ((3, pairs(3, 3)[1]), (3, pairs(5, 3)[1]), (3, 1), (2, pairs(6, 2)[1])))))
q("11-08.10", 2, r"In Kjeldahl's method, the ammonia from 0.50 g of an organic compound is exactly neutralised by 10 mL of 0.50 M $\ce{H2SO4}$. What is the percentage of nitrogen in the compound? (N = 14)",
  ["28%", "14%", "7.0%", "56%"], r"$\ce{2NH3 + H2SO4 -> (NH4)2SO4}$. 5.0 mmol of acid neutralises 10 mmol of $\ce{NH3}$, which contains 10 mmol of N: 0.14 g. $\dfrac{0.14}{0.50}=28\%$.",
  num(10 * 0.5 * 2 * 14 / 500 * 100, 28, 14, 7, 56))
q("11-08.10", 2, r"By the Carius method, 0.197 g of an organic compound gives 0.287 g of $\ce{AgCl}$. What is the percentage of chlorine in the compound? (Ag = 108, Cl = 35.5)",
  ["36%", "25%", "72%", "18%"], r"$\dfrac{0.287}{143.5}=0.00200$ mol of $\ce{AgCl}$ contains $0.00200\times35.5=0.071$ g of Cl. $\dfrac{0.071}{0.197}=36\%$.",
  num(0.287 * 35.5 / mass("AgCl") / 0.197 * 100, 36, 25, 72, 18, tol=0.005))
q("11-08.8", 3, "Aniline (molar mass 93) is steam distilled at a total pressure of 760 mm Hg. The mixture boils when the vapour pressure of water is 717 mm Hg. What is the mass ratio of aniline to water in the distillate?",
  ["0.31 : 1", "0.060 : 1", "3.2 : 1", "5.2 : 1"],
  r"The liquids do not mix, so the mixture boils when the two vapour pressures add up to 760 mm Hg: aniline has 43 mm Hg. In the vapour the ratio of moles is the ratio of pressures: $\dfrac{43\times93}{717\times18}=0.31$. This happens below 100 °C, far below the boiling point of aniline.",
  num((760 - 717) / 717 * 93 / 18, 0.31, 0.060, 3.2, 5.2, tol=0.005))
_phk = Mol("CC(=O)C1=CC=CC=C1")
_unsat = len([1 for i, b in enumerate(_phk.bonds) for j, o in b.items() if i < j and o == 2]) + sum(map(len, _phk.bonds)) // 2 - len(_phk.atoms) + 1
q("11-08.3", 2, r"A compound has the molecular formula $\ce{C8H8O}$. What is the total number of rings and $\pi$ bonds in its molecule?",
  ["5", "4", "3", "6"], r"A saturated open-chain compound with 8 C atoms has $2\times8+2=18$ H atoms (oxygen changes nothing). Each ring or $\pi$ bond removes 2 H: $\dfrac{18-8}{2}=5$. Example: acetophenone, with a benzene ring (4) and C=O (1).",
  only(*(_phk.formula() == parse("C8H8O") and n == _unsat for n in (5, 4, 3, 6))))
_hybr = hybrid("CC#CC=C")
q("11-08.2", 1, r"How many $sp^2$ carbon atoms and how many $sp$ carbon atoms are there in pent-1-en-3-yne, $\ce{CH2=CH-C#C-CH3}$?",
  [r"Two $sp^2$ and two $sp$", r"Three $sp^2$ and two $sp$", r"Two $sp^2$ and three $sp$", r"One $sp^2$ and three $sp$"],
  r"The two carbon atoms of C=C are $sp^2$, the two of C≡C are $sp$, and the methyl carbon is $sp^3$.",
  only(*((_hybr.count("sp2"), _hybr.count("sp")) == t for t in ((2, 2), (3, 2), (2, 3), (1, 3)))))

# 9 Hydrocarbons
_cl2 = lambda deg: sqrt(2 + 2 * cos(radians(deg)))
q("11-09.2", 2, r"What is the angle between the two $\ce{C-Cl}$ bonds in the Newman projection of the most stable conformation of 1,2-dichloroethane, and what is the dipole moment of this conformation?",
  ["180°, and the dipole moment is zero", "180°, and the dipole moment has its largest value", "60°, and the dipole moment is zero", "0°, and the dipole moment has its largest value"],
  "The most stable form is staggered, with the two large Cl atoms as far apart as possible (anti, 180°). The two C–Cl dipoles then point in opposite directions and cancel. Eclipsing at 0° gives the largest dipole moment but the least stable form.",
  only(*(isclose(_cl2(a), value, abs_tol=1e-9) and a == 180 for a, value in ((180, 0), (180, 2), (60, 0), (0, 2)))), covers="2021-6")


def aromatic(smiles):
    """Hueckel test for a single-ring molecule or ion: conjugated all round, with 4n + 2 pi electrons."""
    m, electrons = Mol(smiles), 0
    for i, (sym, _, charge, _, _) in enumerate(m.atoms):
        if 2 in m.bonds[i].values():
            electrons += 1
        elif sym in "NOS" or charge == -1:
            electrons += 2
        elif charge != 1:
            return False
    return huckel(electrons)


q("11-09.5", 2, "Which of these compounds is aromatic?",
  [S("C1=COC=C1"), S("C1=CC=CC=CC=C1"), S("C1C=CC=C1"), S("C1CC=CC=C1")],
  r"An aromatic ring is planar, conjugated all the way round and has $4n+2$ $\pi$ electrons. In furan, oxygen gives one lone pair: $4+2=6$. Cyclooctatetraene has 8 $\pi$ electrons. The other two have $sp^3$ carbon atoms that break the conjugation.",
  only(*map(aromatic, ("C1=COC=C1", "C1=CC=CC=CC=C1", "C1C=CC=C1", "C1CC=CC=C1"))), covers="2022-6")
_ions = ("[CH+]1C=CC=CC=C1", "[CH-]1C=CC=CC=C1", "[CH+]1C=CC=C1", "[CH-]1C=C1")
q("11-09.5", 2, "Which of these ions is aromatic?",
  [S(s) for s in _ions],
  r"A carbon with a positive charge has an empty p orbital (0 electrons), and one with a negative charge has two $\pi$ electrons. The seven-membered cation has $6+0=6$ $\pi$ electrons, which fits $4n+2$. The others have 8, 4 and 4.",
  only(*map(aromatic, _ions)), covers="2023-10")
_ps = ("ClC1(c2ccccc2)CCCCC1", "ClC1CCCCC1c1ccccc1", "Clc1ccc(cc1)C1=CCCCC1", "ClC1CCCC(C1)c1ccccc1")
q("11-09.3", 2, f"What is the major product when dry HCl is added to 1-phenylcyclohexene?\n{S('C1=C(c2ccccc2)CCCC1')}",
  [S(s) for s in _ps],
  r"$\ce{H+}$ adds first and gives the more stable carbocation. Here the positive charge is on the carbon that carries the phenyl group: it is tertiary and also stabilised by resonance with the ring. $\ce{Cl-}$ then joins that carbon (Markovnikov's rule). HCl does not attack the benzene ring.",
  gives(add_hx("C1=C(c2ccccc2)CCCC1", "Cl"), *_ps), covers="2022-11")
_pr = ("CC(C)CBr", "CC(C)(C)Br", "BrCC(C)CBr", "CC(=C)CBr")
q("11-09.3", 2, f"What is the major product when 2-methylpropene reacts with HBr in the presence of benzoyl peroxide?\n{S('CC(C)=C')}",
  [S(s) for s in _pr],
  r"With peroxide and HBr the reaction goes through free radicals. A bromine atom adds first, to the $\ce{CH2}$ end, because this leaves the more stable tertiary radical. So Br ends up on the carbon with more H atoms, the opposite of Markovnikov's rule.",
  gives(add_hx("CC(C)=C", "Br", anti=True), *_pr))


def acyl_then_clemmensen(chloride):
    """Benzene joined to the acyl group, then C=O changed to CH2."""
    m = Mol(chloride + ".c1ccccc1")
    cl = next(i for i, a in enumerate(m.atoms) if a[0] == "Cl")
    c, = m.bonds[cl]
    m.cut(cl, c)
    m.join(c, cl + 1)
    m.cut(c, next(o for o in m.bonds[c] if m.atoms[o][0] == "O"))
    return m


_acid_cl = ("CC(C)C(=O)Cl", "CC(C)CC(=O)Cl", "CCCC(=O)Cl", "CC(C)(C)C(=O)Cl")
_target = "CC(C)Cc1ccccc1"
q("11-09.5", 2, f"Benzene is treated with an acyl chloride and anhydrous $\\ce{{AlCl3}}$, and the product is reduced with Zn–Hg and concentrated HCl. Which acyl chloride gives (2-methylpropyl)benzene?\n{S(_target)}",
  # Formulas, because the drawing library squeezes COCl into "OClC".
  [r"$\ce{(CH3)2CHCOCl}$", r"$\ce{(CH3)2CHCH2COCl}$", r"$\ce{CH3CH2CH2COCl}$", r"$\ce{(CH3)3CCOCl}$"],
  r"The $\ce{C=O}$ of the acyl chloride becomes the $\ce{CH2}$ next to the ring, so the acyl chloride must have the same four-carbon skeleton: 2-methylpropanoyl chloride. Direct alkylation with 1-chloro-2-methylpropane is a poor route, because the carbocation rearranges and gives mainly tert-butylbenzene.",
  only(*(sorted(acyl_then_clemmensen(s).parts(), key=len)[-1] == Mol(_target).parts()[0] for s in _acid_cl)), covers="2023-7")
_enes = ("CC(C)=CC", "C=C(C)CC", "CC=CCC", "C=CC(C)C")
q("11-09.3", 2, "An alkene is treated with ozone and then with zinc and water. The only products are propanone and ethanal. Which alkene is it?",
  [S(s) for s in _enes],
  r"Ozonolysis cuts the $\ce{C=C}$ bond and puts an oxygen atom on each end. Work backwards: remove the two oxygen atoms and join $\ce{(CH3)2C=}$ to $\ce{=CHCH3}$. This is 2-methylbut-2-ene.",
  only(*(same(ozonolysis(s), "CC(C)=O.CC=O") for s in _enes)))
q("11-09.3", 1, "Which reagent changes but-2-yne into trans-but-2-ene?",
  ["Sodium in liquid ammonia", "Hydrogen with Lindlar's catalyst", "Hydrogen with platinum", "Mercuric sulphate with dilute sulphuric acid"],
  "Lindlar's catalyst adds both H atoms to the same side of the triple bond and gives the cis alkene. Hydrogen with platinum goes on to butane. Mercuric sulphate with dilute acid adds water and gives butanone.",
  "NCERT 11-09.3: with sodium in liquid ammonia form trans")
_terminal = lambda s: any(m.h(i) for m in [Mol(s)] for i, _ in m.pairs("C", "C", 3))
q("11-09.4", 1, r"Which of these hydrocarbons reacts with sodamide ($\ce{NaNH2}$) to form a sodium salt?",
  [S(s) for s in ("CCC#C", "CC#CC", "C=CC=C", "CCC=C")],
  r"Only a hydrogen atom on a triply bonded carbon is acidic enough. The $sp$ carbon has 50% s-character, is more electronegative and holds the negative charge better. But-1-yne has such a hydrogen; but-2-yne does not.",
  only(*map(_terminal, ("CCC#C", "CC#CC", "C=CC=C", "CCC=C"))))
_mono = Mol("CC(C)CC")
_label = _mono.classes()
q("11-09.2", 2, "How many different monochlorinated structural isomers can form when 2-methylbutane reacts with chlorine in sunlight?",
  ["4", "3", "5", "2"],
  r"Count the different kinds of hydrogen in $\ce{(CH3)2CHCH2CH3}$: the two methyl groups on C2 (the same), the H on C2, the $\ce{CH2}$, and the last $\ce{CH3}$. That makes 4.",
  num(len({_label[i] for i in _label if _mono.h(i)}), 4, 3, 5, 2))
_wurtz = {str(Mol(a + b).parts()) for a in ("C", "CC") for b in ("C", "CC")}
q("11-09.2", 1, "A mixture of bromomethane and bromoethane is heated with sodium in dry ether. How many different alkanes can be formed by coupling?",
  ["3", "1", "2", "4"], "Any two alkyl groups can join: methyl + methyl (ethane), methyl + ethyl (propane) and ethyl + ethyl (butane). This is why the Wurtz reaction is not a good way to make alkanes with an odd number of carbon atoms.",
  num(len(_wurtz), 3, 1, 2, 4))
q("11-09.2", 2, "10 mL of a gaseous hydrocarbon needs exactly 65 mL of oxygen for complete combustion and gives 40 mL of carbon dioxide. All volumes are measured at the same temperature and pressure. What is the formula of the hydrocarbon?",
  [r"$\ce{C4H10}$", r"$\ce{C4H8}$", r"$\ce{C4H6}$", r"$\ce{C3H8}$"],
  r"Volumes of gases are in the ratio of moles. $\text{C}_x\text{H}_y+\left(x+\tfrac y4\right)\ce{O2}\rightarrow x\,\ce{CO2}+\tfrac y2\,\ce{H2O}$. $x=\dfrac{40}{10}=4$, and $4+\dfrac y4=6.5$ gives $y=10$.",
  only(*(10 * x == 40 and 10 * (x + y / 4) == 65 for x, y in ((4, 10), (4, 8), (4, 6), (3, 8)))))


def cis_trans(smiles):
    m = Mol(smiles)
    label = m.classes()
    ends = lambda i, j: [label[k] for k in m.bonds[i] if k != j] + ["H"] * m.h(i)
    return any(len(set(ends(i, j))) == 2 == len(set(ends(j, i))) for i, j in alkenes(m))


q("11-09.3", 1, "Which of these alkenes shows cis–trans isomerism?",
  [S(s) for s in ("CC=C(C)CC", "CC(C)=CC", "C=C(C)CC", "CC(C)=C(C)CC")],
  "Each carbon atom of the double bond must carry two different groups. In 3-methylpent-2-ene one has H and methyl, and the other has methyl and ethyl. In each of the other alkenes at least one of the doubly bonded carbon atoms carries two identical groups.",
  only(*map(cis_trans, ("CC=C(C)CC", "CC(C)=CC", "C=C(C)CC", "CC(C)=C(C)CC"))))

# ---------------------------------------------------------------- Class 12
# 1 Solutions
_i = 1.23 / (5.12 * (2.44 / 122) / 0.050)
q("12-01.7", 3, r"2.44 g of benzoic acid (molar mass $122\ \text{g mol}^{-1}$) is dissolved in 50.0 g of benzene. The freezing point falls by 1.23 K. What percentage of the benzoic acid molecules have joined into dimers? ($K_f=5.12\ \text{K kg mol}^{-1}$)",
  ["80%", "40%", "60%", "20%"],
  r"Molality $=\dfrac{2.44/122}{0.0500}=0.400$ m. Without association $\Delta T_f=5.12\times0.400=2.05$ K, so $i=\dfrac{1.23}{2.05}=0.60$. If a fraction $\alpha$ dimerises, $i=1-\alpha+\dfrac\alpha2=1-\dfrac\alpha2$, so $\alpha=0.80$.",
  num(next(a for a in range(0, 101) if 1 - a / 100 + a / 200 <= _i + 0.001), 80, 40, 60, 20), covers="2022-13")
q("12-01.5", 1, "Phenol and aniline are mixed. What kind of deviation from Raoult's law does the solution show, and why?",
  ["Negative, because hydrogen bonds between phenol and aniline are stronger than those in the pure liquids",
   "Positive, because hydrogen bonds between phenol and aniline are stronger than those in the pure liquids",
   "Negative, because the forces between phenol and aniline are weaker than those in the pure liquids",
   "None, because both compounds contain a benzene ring"],
  r"The acidic H of phenol forms a strong hydrogen bond with the lone pair on the N of aniline. The molecules are held in the liquid more firmly, so fewer escape and the vapour pressure is lower than Raoult's law predicts.",
  "NCERT 12-01.5: deviations. An example of this type is a mixture of phenol and aniline.", covers="2023-14")
_osm = lambda v: 0.010 * 0.083 * 300 / v
q("12-01.6", 2, r"0.010 mol of glucose is dissolved in water at 300 K. The osmotic pressure $\Pi$ is measured at different volumes $V$ (in litres) of the solution, and $\Pi$ is plotted against $1/V$. What is the graph? ($R=0.083\ \text{L bar K}^{-1}\,\text{mol}^{-1}$)",
  ["A straight line through the origin with slope 0.25 L bar", "A straight line through the origin with slope 4.0 L bar", "A horizontal line at 0.25 bar", "A curve that falls as $1/V$ increases"],
  r"$\Pi=\dfrac{n}{V}RT=(nRT)\times\dfrac1V$. The slope is $nRT=0.010\times0.083\times300=0.25$ L bar. Against $V$ itself, the graph would be a falling curve (a hyperbola).",
  only(isclose((_osm(.5) - _osm(1)) / (2 - 1), 0.25, rel_tol=.01), isclose((_osm(.5) - _osm(1)) / (2 - 1), 4.0, rel_tol=.01), _osm(1) == _osm(.5), _osm(1) > _osm(.5)), covers="2024-14")
q("12-01.5", 2, "In a mixture of two liquids A and B, the A–B attractions are much stronger than the A–A and B–B attractions. What kind of azeotrope can the mixture form?",
  ["One that boils at a higher temperature than both pure liquids", "One that boils at a lower temperature than both pure liquids",
   "One that boils at the average of the two boiling points", "None, because azeotropes form only in ideal solutions"],
  "Strong A–B attractions lower the vapour pressure below the value from Raoult's law (negative deviation). A liquid with a lower vapour pressure has to be heated more before it boils, so at one composition the boiling point has a maximum. Nitric acid and water behave like this.",
  "NCERT 12-01.5: The solutions that show large negative deviation from Raoult's law form maximum boiling azeotrope", covers="2026-7")
q("12-01.4", 2, "Liquids A and B form an ideal solution. At a certain temperature the vapour pressures of pure A and pure B are 100 mm Hg and 40 mm Hg. What is the mole fraction of A in the vapour above an equimolar mixture?",
  ["0.71", "0.50", "0.29", "0.60"], r"$p_A=0.5\times100=50$ and $p_B=0.5\times40=20$ mm Hg. $y_A=\dfrac{50}{70}=0.71$. The vapour is richer in the more volatile liquid.",
  num(1 / (1 + 40 / 100), 0.71, 0.50, 0.29, 0.60, tol=0.01))
q("12-01.3", 2, r"The Henry's law constant for oxygen in water at 293 K is 34.9 kbar. Water is in contact with air in which the partial pressure of oxygen is 0.20 bar. How many millimoles of $\ce{O2}$ dissolve in 1.0 L (55.5 mol) of water?",
  ["0.32", "3.2", "1.6", "0.0057"], r"$x=\dfrac{p}{K_H}=\dfrac{0.20}{34900}=5.7\times10^{-6}$. As $x$ is tiny, $n=5.7\times10^{-6}\times55.5=3.2\times10^{-4}$ mol $=0.32$ mmol.",
  num(1000 * 55.5 / (34900 / 0.20 - 1), 0.32, 3.2, 1.6, 0.0057, tol=0.01))
_part = [0.10 * 3, 0.12 * 2, 0.25, 0.10 * 2]
q("12-01.7", 1, "Which aqueous solution has the highest boiling point? Assume that salts are completely dissociated.",
  [r"0.10 m $\ce{K2SO4}$", r"0.12 m $\ce{NaCl}$", "0.25 m glucose", r"0.10 m $\ce{MgSO4}$"],
  r"The rise in boiling point depends on the total concentration of particles: $0.10\times3=0.30$, $0.12\times2=0.24$, 0.25 and $0.10\times2=0.20$ m. $\ce{K2SO4}$ gives the most.",
  only(*(p == max(_part) for p in _part)))
q("12-01.6", 2, r"1.0 g of a protein is dissolved in water to make 250 mL of solution. The osmotic pressure is $1.66\times10^{-3}$ bar at 300 K. What is the molar mass of the protein? ($R=0.083\ \text{L bar K}^{-1}\,\text{mol}^{-1}$)",
  [r"$6.0\times10^4\ \text{g mol}^{-1}$", r"$1.5\times10^4\ \text{g mol}^{-1}$", r"$2.4\times10^5\ \text{g mol}^{-1}$", r"$6.0\times10^3\ \text{g mol}^{-1}$"],
  r"$c=\dfrac{\Pi}{RT}=\dfrac{1.66\times10^{-3}}{0.083\times300}=6.67\times10^{-5}$ M. 250 mL contains $1.67\times10^{-5}$ mol, so $M=\dfrac{1.0}{1.67\times10^{-5}}=6.0\times10^4\ \text{g mol}^{-1}$.",
  num(1.0 / (1.66e-3 * 0.250 / (0.083 * 300)), 6.0e4, 1.5e4, 2.4e5, 6.0e3))
q("12-01.7", 2, r"A 0.100 m aqueous solution of a weak acid HA freezes at −0.205 °C. What percentage of the acid is ionised? ($K_f$ of water $=1.86\ \text{K kg mol}^{-1}$)",
  ["10%", "90%", "20%", "1.1%"], r"$i=\dfrac{0.205}{1.86\times0.100}=1.10$. For $\ce{HA <=> H+ + A-}$, $i=1+\alpha$, so $\alpha=0.10$.",
  num(min(range(101), key=lambda a: abs(1.86 * 0.1 * ((1 - a / 100) + 2 * a / 100) - 0.205)), 10, 90, 20, 1.1))
q("12-01.6", 1, "How does reverse osmosis make drinking water from sea water?",
  ["A pressure larger than the osmotic pressure on the sea water side pushes water out through the membrane",
   "A pressure larger than the osmotic pressure on the pure water side pushes salt out through the membrane",
   "Water flows from the sea water into the pure water without any extra pressure", "The membrane lets the ions pass but holds back the water"],
  "By normal osmosis water would flow into the sea water. A pressure above the osmotic pressure of the solution turns the flow round. The membrane lets water through but not the ions.",
  "NCERT 12-01.6: When pressure more than osmotic pressure is applied, pure water is squeezed out of the sea water through the membrane")


# 2 Electrochemistry
def nernst(e0, n, quotient):
    return e0 - R * 298 / (n * 96485) * log(quotient)


q("12-02.3", 2, r"What is the cell potential at $298\ \text{K}$ of $\ce{Zn}|\ce{Zn^2+}(0.1\ \text{M})||\ce{Cu^2+}(0.001\ \text{M})|\ce{Cu}$? ($E^\circ_{cell}=1.10\ \text{V}$)",
  [r"$1.04\ \text{V}$", r"$1.16\ \text{V}$", r"$1.10\ \text{V}$", r"$0.98\ \text{V}$"],
  r"$E=E^\circ-\dfrac{0.059}{2}\log\dfrac{[\ce{Zn^2+}]}{[\ce{Cu^2+}]}=1.10-0.0295\log 100=1.10-0.059\approx1.04\ \text{V}$.",
  num(nernst(1.10, 2, 0.1 / 0.001), 1.04, 1.16, 1.10, 0.98, tol=0.002))
q("12-02.4", 2, r"A weak acid HA has $K_a=1.0\times10^{-6}$ and a limiting molar conductivity of $400\ \text{S cm}^2\,\text{mol}^{-1}$. What is the molar conductivity of its 0.010 M solution?",
  [r"$4.0\ \text{S cm}^2\,\text{mol}^{-1}$", r"$40\ \text{S cm}^2\,\text{mol}^{-1}$", r"$0.40\ \text{S cm}^2\,\text{mol}^{-1}$", r"$396\ \text{S cm}^2\,\text{mol}^{-1}$"],
  r"$\alpha\approx\sqrt{\dfrac{K_a}{c}}=\sqrt{\dfrac{10^{-6}}{10^{-2}}}=0.010$. Only this fraction of the acid conducts: $\Lambda_m=\alpha\Lambda_m^\circ=0.010\times400=4.0\ \text{S cm}^2\,\text{mol}^{-1}$.",
  num(400 * solve(lambda a: 0.01 * a * a / (1 - a) - 1e-6, 0, 0.9), 4.0, 40, 0.40, 396, tol=0.01), covers="2020-2")
q("12-02.5", 2, r"What steady current reduces 0.10 mol of $\ce{Cr2O7^2-}$ to $\ce{Cr^3+}$ in exactly 2.0 hours? ($F=96500\ \text{C mol}^{-1}$)",
  ["8.0 A", "4.0 A", "1.3 A", "16 A"], r"Each $\ce{Cr2O7^2-}$ contains two Cr atoms that go from +6 to +3, so it takes 6 electrons. Charge $=0.10\times6\times96500=57900$ C. $I=\dfrac{57900}{7200}=8.0$ A.",
  num(0.1 * float(2 * (ox("Cr2O7", "Cr", -2) - 3)) * FARADAY / 7200, 8.0, 4.0, 1.3, 16, tol=0.01), covers="2021-14")
q("12-02.5", 3, r"A solution with 0.10 M $\ce{Ag+}$ and 1.0 M $\ce{Cu^2+}$ is electrolysed slowly at 298 K. What is the concentration of $\ce{Ag+}$ left in solution when copper just begins to deposit? ($E^\circ$: $\ce{Ag+/Ag}$ 0.80 V, $\ce{Cu^2+/Cu}$ 0.34 V; $\dfrac{2.303RT}{F}=0.059$ V)",
  [r"$1.6\times10^{-8}$ M", r"$1.3\times10^{-4}$ M", r"$2.5\times10^{-16}$ M", r"$1.0\times10^{-1}$ M"],
  r"Silver has the higher electrode potential, so it deposits first and $[\ce{Ag+}]$ falls. Copper begins when both potentials are 0.34 V: $0.80+0.059\log[\ce{Ag+}]=0.34$. So $\log[\ce{Ag+}]=-7.8$ and $[\ce{Ag+}]=1.6\times10^{-8}$ M. The metals are separated almost completely.",
  num(solve(lambda x: 0.80 + 0.059 * log10(x) - 0.34, 1e-20, 1), 1.6e-8, 1.3e-4, 2.5e-16, 0.1, tol=0.02), covers="2022-12")
_kohl = lambda c: 130.0 - (130.0 - 126.4) / sqrt(0.0016) * sqrt(c)
q("12-02.4", 2, r"A strong electrolyte has a limiting molar conductivity of $130.0\ \text{S cm}^2\,\text{mol}^{-1}$. Its molar conductivity is $126.4\ \text{S cm}^2\,\text{mol}^{-1}$ at 0.0016 M. What is it at 0.0025 M?",
  [r"$125.5\ \text{S cm}^2\,\text{mol}^{-1}$", r"$124.4\ \text{S cm}^2\,\text{mol}^{-1}$", r"$127.7\ \text{S cm}^2\,\text{mol}^{-1}$", r"$121.0\ \text{S cm}^2\,\text{mol}^{-1}$"],
  r"For a strong electrolyte $\Lambda_m=\Lambda_m^\circ-A\sqrt c$. $A=\dfrac{130.0-126.4}{\sqrt{0.0016}}=\dfrac{3.6}{0.040}=90$. At 0.0025 M, $\sqrt c=0.050$ and $\Lambda_m=130.0-4.5=125.5$. The fall is proportional to $\sqrt c$, not to $c$.",
  num(_kohl(0.0025), 125.5, 124.4, 127.7, 121.0), covers="2024-15")
q("12-02.3", 3, r"In acid, $E^\circ(\ce{MnO4-/MnO2})=1.70$ V and $E^\circ(\ce{MnO2/Mn^2+})=1.23$ V. What is $E^\circ(\ce{MnO4-/Mn^2+})$?",
  ["1.51 V", "1.47 V", "2.93 V", "1.42 V"],
  r"Potentials do not add, but $\Delta G^\circ=-nFE^\circ$ does. The steps take 3 and 2 electrons: $5E^\circ=3\times1.70+2\times1.23=7.56$, so $E^\circ=1.51$ V.",
  num((-3 * FARADAY * 1.70 - 2 * FARADAY * 1.23) / (-FARADAY * float(ox("MnO4", "Mn", -1) - 2)), 1.51, 1.47, 2.93, 1.42, tol=0.002), covers="2025-3")
q("12-02.6", 2, r"In a lead storage battery the electrode that is the cathode during discharge is made of $\ce{PbO2}$. Which reaction takes place at this same electrode while the battery is being charged?",
  [r"$\ce{PbSO4 + 2H2O -> PbO2 + SO4^2- + 4H+ + 2e-}$", r"$\ce{PbSO4 + 2e- -> Pb + SO4^2-}$",
   r"$\ce{PbO2 + SO4^2- + 4H+ + 2e- -> PbSO4 + 2H2O}$", r"$\ce{Pb + SO4^2- -> PbSO4 + 2e-}$"],
  r"During discharge $\ce{PbO2}$ is reduced to $\ce{PbSO4}$. Charging reverses the reaction at each electrode, so here $\ce{PbSO4}$ is oxidised back to $\ce{PbO2}$. At the other electrode $\ce{PbSO4}$ is reduced to Pb.",
  "NCERT 12-02.6: anode and cathode is converted into Pb and PbO2, respectively", covers="2025-15")
q("12-02.4", 1, r"The limiting molar conductivities of HCl, NaCl and $\ce{CH3COONa}$ are 426, 126 and $91\ \text{S cm}^2\,\text{mol}^{-1}$. What is the limiting molar conductivity of acetic acid?",
  [r"$391\ \text{S cm}^2\,\text{mol}^{-1}$", r"$461\ \text{S cm}^2\,\text{mol}^{-1}$", r"$643\ \text{S cm}^2\,\text{mol}^{-1}$", r"$209\ \text{S cm}^2\,\text{mol}^{-1}$"],
  r"Each ion makes its own contribution (Kohlrausch's law). $\ce{CH3COOH}=\ce{HCl}+\ce{CH3COONa}-\ce{NaCl}=426+91-126=391$.",
  num(next((h + ac) for na in [50.0] for cl in [126 - na] for h in [426 - cl] for ac in [91 - na]), 391, 461, 643, 209))
q("12-02.3", 2, r"The standard potential of a cell is 0.295 V at 298 K, and two electrons are transferred in the cell reaction. What is the equilibrium constant? ($\dfrac{2.303RT}{F}=0.059$ V)",
  [r"$1\times10^{10}$", r"$1\times10^{5}$", r"$1\times10^{-10}$", r"$1\times10^{20}$"],
  r"At equilibrium $E=0$, so $E^\circ=\dfrac{0.059}{n}\log K$. $\log K=\dfrac{2\times0.295}{0.059}=10$.",
  num(10 ** solve(lambda x: 0.295 - 0.059 / 2 * x, -30, 30), 1e10, 1e5, 1e-10, 1e20))
_cell = 0.0129 * 100
q("12-02.4", 2, r"A conductivity cell filled with 0.10 M KCl ($\kappa=0.0129\ \text{S cm}^{-1}$) has a resistance of $100\ \Omega$. Filled with a 0.010 M solution of another salt, it has a resistance of $860\ \Omega$. What is the molar conductivity of the salt?",
  [r"$150\ \text{S cm}^2\,\text{mol}^{-1}$", r"$129\ \text{S cm}^2\,\text{mol}^{-1}$", r"$15\ \text{S cm}^2\,\text{mol}^{-1}$", r"$116\ \text{S cm}^2\,\text{mol}^{-1}$"],
  r"Cell constant $=\kappa R=0.0129\times100=1.29\ \text{cm}^{-1}$. For the salt $\kappa=\dfrac{1.29}{860}=1.50\times10^{-3}\ \text{S cm}^{-1}$. $\Lambda_m=\dfrac{1000\,\kappa}{c}=\dfrac{1.50}{0.010}=150\ \text{S cm}^2\,\text{mol}^{-1}$.",
  num(_cell / 860 / (0.010 / 1000), 150, 129, 15, 116))
q("12-02.5", 2, r"In the electrolysis of concentrated aqueous NaCl, water ($E^\circ=1.23$ V) should be oxidised more easily than $\ce{Cl-}$ ($E^\circ=1.36$ V). Why is chlorine formed at the anode?",
  ["The formation of oxygen needs a large overpotential", "Chloride ions are heavier than water molecules", r"$\ce{Na+}$ ions stop water from reaching the anode", r"$\ce{O2}$ forms, but it changes $\ce{Cl-}$ into $\ce{Cl2}$ in the solution"],
  r"$E^\circ$ values say what is possible, not how fast it happens. The oxidation of water to $\ce{O2}$ is slow, and an extra voltage (overpotential) is needed. $\ce{Cl-}$ is oxidised at a lower actual voltage.",
  "NCERT 12-02.5: on account of overpotential of oxygen, reaction (2.36) is preferred")
q("12-02.6", 1, "The potential of a mercury cell stays almost constant (1.35 V) during its whole life. Why?",
  ["No ion in solution changes its concentration in the overall reaction", "Mercury is a liquid at room temperature", "The cell can be recharged", "The electrolyte is a solid"],
  r"The overall reaction is $\ce{Zn(Hg) + HgO(s) -> ZnO(s) + Hg(l)}$. Only solids and liquids appear in it, so the Nernst equation has no concentration that could change.",
  "NCERT 12-02.6: involve any ion in solution whose concentration can change")
_metals = dict(Zn=-0.76, Cr=-0.74, Fe=-0.44, Sn=-0.14)
q("12-02.8", 2, r"One iron sheet is coated with zinc and another with tin. Both coatings are scratched through to the iron. What happens in moist air? ($E^\circ$: $\ce{Zn^2+/Zn}$ −0.76 V, $\ce{Fe^2+/Fe}$ −0.44 V, $\ce{Sn^2+/Sn}$ −0.14 V)",
  ["Zinc still protects its iron sheet, but tin makes the iron rust faster", "Tin still protects its iron sheet, but zinc makes the iron rust faster",
   "Both coatings still protect the iron", "Both coatings make the iron rust faster"],
  "In a pair of metals in contact, the one with the lower potential is the anode and corrodes. Zinc is lower than iron, so zinc is used up and iron is saved. Iron is lower than tin, so iron is the anode and rusts.",
  only(*((_metals["Zn"] < _metals["Fe"]) == zn and (_metals["Sn"] < _metals["Fe"]) == sn for zn, sn in ((True, False), (False, True), (True, True), (False, False)))))

# 3 Chemical Kinetics
q("12-03.3", 1, r"A first-order reaction has a half-life of $10$ minutes. How long does it take for $87.5\%$ of the reactant to be used up?",
  ["30 minutes", "20 minutes", "35 minutes", "40 minutes"],
  r"$12.5\%=\tfrac18=\left(\tfrac12\right)^3$ remains, which takes three half-lives: $30$ minutes.",
  num(log(1 / 0.125) / (log(2) / 10), 30, 20, 35, 40))
q("12-03.3", 2, "In a first-order reaction 90% of the reactant is used up in 20 minutes. How long does it take from the start until 99.9% is used up?",
  ["60 minutes", "22 minutes", "40 minutes", "200 minutes"],
  r"After every 20 minutes one tenth of the reactant is left: $\dfrac1{10}$ at 20 min, $\dfrac1{100}$ at 40 min and $\dfrac1{1000}$ at 60 min. 99.9% used up means that $\dfrac1{1000}$ is left.",
  num(log(1000) / (log(10) / 20), 60, 22, 40, 200), covers="2020-7")


def zero_half(start, k, step=1e-5):
    """Half-life of a zero-order reaction by stepping through time."""
    left, t = start, 0
    while left > start / 2:
        left -= k * step
        t += step
    return t


q("12-03.3", 2, r"For a zero-order reaction the initial concentration is doubled and the rate constant is halved (by lowering the temperature). How does the half-life change?",
  ["It becomes 4 times as long", "It does not change", "It becomes 2 times as long", "It becomes half as long"],
  r"$t_{1/2}=\dfrac{[\text{R}]_0}{2k}$. Twice as much reactant is used at half the speed, so it takes $2\times2=4$ times as long.",
  num(zero_half(2, 0.5) / zero_half(1, 1), 4, 1, 2, 0.5, tol=1e-3), covers="2021-13")
_a, _t1, _b, _t2, _c = 40, 110, 20, 130, -30  # heights drawn in the figure
q("12-03.4", 2, "The figure shows the energy profile of a reaction that takes place in two steps, A → B → C. Which statement is correct?",
  ["B → C is the slower step, and B is more stable than A", "A → B is the slower step, and B is more stable than A",
   "B → C is the slower step, and B is less stable than A", "A → B is the slower step, and C is less stable than B"],
  "The step with the higher barrier is slower. The barrier is measured from the minimum just before the peak: it is higher for B → C than for A → B. A lower energy means more stable, so B is more stable than A, and C is the most stable.",
  only(_t2 - _b > _t1 - _a and _b < _a, _t2 - _b < _t1 - _a and _b < _a, _t2 - _b > _t1 - _a and _b > _a, _t2 - _b < _t1 - _a and _c > _b),
  covers="2021-15", figure=("img/chem-energy-profile.svg", "Energy against reaction coordinate. From A the curve rises over a peak and falls to B, which is a little lower than A. It then rises over a second, higher peak and falls to C, which is the lowest level."))
q("12-03.3", 2, r"The concentration of a reactant falls in a straight line with time, from $0.80\ \text{mol L}^{-1}$ at the start to $0.50\ \text{mol L}^{-1}$ after 15 minutes. What is the half-life for this starting concentration?",
  ["20 minutes", "22 minutes", "35 minutes", "12 minutes"], r"A straight line of $[\text{R}]$ against $t$ means zero order. $k=\dfrac{0.80-0.50}{15}=0.020\ \text{mol L}^{-1}\,\text{min}^{-1}$. To fall by $0.40\ \text{mol L}^{-1}$ takes $\dfrac{0.40}{0.020}=20$ minutes. (22 minutes is the result if first order is wrongly assumed.)",
  num(zero_half(0.8, 0.3 / 15, 1e-3), 20, 22, 35, 12, tol=1e-3), covers="2024-13")
_order = next(n for n in range(5) if (1 - n, n - 1) == (-1, 1))
q("12-03.4", 2, r"The pre-exponential factor $A$ in the Arrhenius equation of a reaction $\text{R}\to\text{P}$ has the unit $\text{L mol}^{-1}\,\text{s}^{-1}$. What happens to the initial rate if the initial concentration of R is tripled?",
  ["It becomes 9 times as large", "It becomes 3 times as large", "It does not change", "It becomes 27 times as large"],
  r"In $k=Ae^{-E_a/RT}$ the exponential has no unit, so $k$ has the same unit as $A$. $\text{L mol}^{-1}\,\text{s}^{-1}$ is the unit for a second-order reaction: rate $=k[\text{R}]^2$, and $3^2=9$.",
  num(3 ** _order, 9, 3, 1, 27), covers="2025-12")
q("12-03.4", 3, r"The half-life of a first-order reaction is 60 minutes at 300 K and 10 minutes at 320 K. What is its activation energy? ($R=8.314\ \text{J K}^{-1}\,\text{mol}^{-1}$, $\ln6=1.79$)",
  [r"$71.5\ \text{kJ mol}^{-1}$", r"$31.1\ \text{kJ mol}^{-1}$", r"$4.5\ \text{kJ mol}^{-1}$", r"$143\ \text{kJ mol}^{-1}$"],
  r"$k=\dfrac{0.693}{t_{1/2}}$, so $k$ is 6 times as large at 320 K. $\ln6=\dfrac{E_a}{R}\left(\dfrac1{300}-\dfrac1{320}\right)$, so $E_a=\dfrac{8.314\times1.79}{2.083\times10^{-4}}=71.5\ \text{kJ mol}^{-1}$.",
  num(solve(lambda e: exp(-e * 1000 / R / 320) / exp(-e * 1000 / R / 300) - 6, 1, 400), 71.5, 31.1, 4.5, 143, tol=0.002), covers="2026-8")
_runs = [(0.10, 0.10, 2.0), (0.20, 0.10, 4.0), (0.20, 0.30, 36.0)]
q("12-03.2", 2, "The initial rate of a reaction between A and B was measured three times.\nRun 1: [A] = 0.10 M, [B] = 0.10 M, rate = 2.0 (in some unit)\nRun 2: [A] = 0.20 M, [B] = 0.10 M, rate = 4.0\nRun 3: [A] = 0.20 M, [B] = 0.30 M, rate = 36\nWhat is the rate law?",
  [r"Rate $=k[\text{A}][\text{B}]^2$", r"Rate $=k[\text{A}]^2[\text{B}]$", r"Rate $=k[\text{A}][\text{B}]$", r"Rate $=k[\text{A}][\text{B}]^3$"],
  "From run 1 to run 2 only [A] doubles and the rate doubles: order 1 in A. From run 2 to run 3 only [B] becomes 3 times as large and the rate becomes $9=3^2$ times as large: order 2 in B.",
  only(*(max(ks) - min(ks) < 1e-6 * max(ks) for x, y in ((1, 2), (2, 1), (1, 1), (1, 3)) for ks in [[r / a ** x / b ** y for a, b, r in _runs]])))
q("12-03.3", 1, "Which of these is a pseudo first order reaction?",
  ["The inversion of cane sugar in dilute acid", r"The decomposition of $\ce{N2O5}$ gas", "The radioactive decay of radium", "The decomposition of ammonia on hot platinum at high pressure"],
  "In the inversion of cane sugar two substances react, sugar and water. Water is present in such a large excess that its concentration hardly changes, so the rate seems to depend only on the sugar. Radioactive decay and the decomposition of dinitrogen pentoxide are truly first order, and the reaction on platinum is zero order.",
  "NCERT 12-03.3: Inversion of cane sugar is another pseudo first order reaction")
q("12-03.4", 1, "What does a catalyst change in a reversible reaction?",
  ["The activation energies of the forward and backward reactions", "The equilibrium constant", r"The Gibbs energy change $\Delta G$", "The amount of product at equilibrium"],
  "A catalyst offers another path with a lower energy barrier. The energies of the reactants and products stay the same, so the forward and backward barriers fall by the same amount. Equilibrium is reached sooner but is not shifted.",
  "NCERT 12-03.4: extent so that the equilibrium state remains same but is reached earlier")
q("12-03.1", 1, r"For $\ce{2N2O5(g) -> 4NO2(g) + O2(g)}$, $\ce{NO2}$ is formed at $2.0\times10^{-3}\ \text{mol L}^{-1}\,\text{s}^{-1}$. How fast does $\ce{N2O5}$ disappear?",
  [r"$1.0\times10^{-3}\ \text{mol L}^{-1}\,\text{s}^{-1}$", r"$4.0\times10^{-3}\ \text{mol L}^{-1}\,\text{s}^{-1}$", r"$2.0\times10^{-3}\ \text{mol L}^{-1}\,\text{s}^{-1}$", r"$5.0\times10^{-4}\ \text{mol L}^{-1}\,\text{s}^{-1}$"],
  r"2 mol of $\ce{N2O5}$ disappear while 4 mol of $\ce{NO2}$ form, so $\ce{N2O5}$ disappears half as fast. $5.0\times10^{-4}$ is the rate of the reaction itself, $\dfrac14\dfrac{\Delta[\ce{NO2}]}{\Delta t}$.",
  num(2.0e-3 * parse("NO2")["N"] / parse("N2O5")["N"], 1.0e-3, 4.0e-3, 2.0e-3, 5.0e-4))
q("12-03.2", 2, "The reaction $\\ce{NO2 + CO -> NO + CO2}$ takes place in two steps at low temperature.\nStep 1 (slow): $\\ce{NO2 + NO2 -> NO3 + NO}$\nStep 2 (fast): $\\ce{NO3 + CO -> NO2 + CO2}$\nWhat is the rate law?",
  [r"Rate $=k[\ce{NO2}]^2$", r"Rate $=k[\ce{NO2}][\ce{CO}]$", r"Rate $=k[\ce{NO3}][\ce{CO}]$", r"Rate $=k[\ce{NO2}]^2[\ce{CO}]$"],
  r"The slow step decides the rate of the whole reaction. It needs two molecules of $\ce{NO2}$, so the rate is proportional to $[\ce{NO2}]^2$. $\ce{CO}$ reacts only after the slow step, so its concentration does not matter.",
  "NCERT 12-03.2: of the reaction is controlled by the slowest step in a reaction called the rate determining step")
q("12-03.4", 2, r"A catalyst lowers the activation energy of a reaction by $20\ \text{kJ mol}^{-1}$ at 300 K. The pre-exponential factor does not change. By about what factor does the rate constant increase? ($R=8.314\ \text{J K}^{-1}\,\text{mol}^{-1}$, $e^{8}\approx3000$)",
  ["3000", "20", "8", "300"], r"$\dfrac{k_{cat}}{k}=e^{\Delta E_a/RT}$ with $\dfrac{20000}{8.314\times300}=8.0$. $e^{8.0}\approx3000$: a small change in the barrier has a very large effect.",
  num(exp(-50000 / R / 300) / exp(-70000 / R / 300), 3000, 20, 8, 300, tol=0.03))

# 4 The d- and f-Block Elements
q("12-04.3", 1, "Which of these ions is colourless in water?",
  [r"$\ce{Sc^3+}$", r"$\ce{Ti^3+}$", r"$\ce{V^3+}$", r"$\ce{Cu^2+}$"],
  r"The colour comes from an electron moving from one d orbital to another. This needs at least one d electron and at least one gap in the d subshell. $\ce{Sc^3+}$ is $3d^0$; the others are $3d^1$, $3d^2$ and $3d^9$.",
  only(*(d_count(m, s) in (0, 10) for m, s in (("Sc", 3), ("Ti", 3), ("V", 3), ("Cu", 2)))), covers="2022-2")
_mn7 = d_count("Mn", int(ox("MnO4", "Mn", -1)))
q("12-04.4", 2, r"A 0.1 M solution of $\ce{KMnO4}$ is far more intensely coloured than a 0.1 M solution of $\ce{MnSO4}$. Why can the colour of $\ce{MnO4-}$ NOT come from d–d transitions?",
  ["Manganese in it has no d electrons", "The d orbitals of manganese in it are all full", "Manganese in it has a half-filled d subshell", "Manganese in it is surrounded by six oxygen atoms"],
  r"Manganese is in the +7 state, $3d^0$, so there is no d electron to be excited. The strong colour comes from electrons that light moves from oxygen to manganese (charge transfer). The very pale pink of $\ce{Mn^2+}$ ($3d^5$) comes from weak d–d transitions.",
  only(_mn7 == 0, _mn7 == 10, _mn7 == 5, parse("MnO4")["O"] == 6), covers="2020-11")
q("12-04.3", 2, r"Potassium iodide solution is added to copper(II) sulphate solution. What is formed?",
  [r"$\ce{Cu2I2}$ and $\ce{I2}$", r"$\ce{CuI2}$ only", r"$\ce{Cu}$ and $\ce{I2}$", r"$\ce{Cu2I2}$ and $\ce{SO2}$"],
  r"$\ce{CuF2}$, $\ce{CuCl2}$ and $\ce{CuBr2}$ exist, but $\ce{CuI2}$ does not: $\ce{Cu^2+}$ oxidises iodide. $\ce{2Cu^2+ + 4I- -> Cu2I2 + I2}$. The iodine formed can be titrated with thiosulphate to find the amount of copper.",
  "NCERT 12-04.3: known except the iodide. In this case, Cu2+ oxidises I– to I2", covers="2025-4")
q("12-04.3", 1, r"An ion $\ce{M^2+}$ of a 3d metal has a spin-only magnetic moment of 4.90 BM and forms high-spin complexes. Which ion could it be?",
  [r"$\ce{Fe^2+}$", r"$\ce{Mn^2+}$", r"$\ce{Co^2+}$", r"$\ce{Ni^2+}$"],
  r"$\sqrt{n(n+2)}=4.90$ gives $n=4$ unpaired electrons. $\ce{Fe^2+}$ is $3d^6$, which has 4. $\ce{Mn^2+}$ ($3d^5$), $\ce{Co^2+}$ ($3d^7$) and $\ce{Ni^2+}$ ($3d^8$) have 5, 3 and 2.",
  only(*(isclose(moment(unpaired(d_count(m, 2))), 4.90, abs_tol=0.01) for m in ("Fe", "Mn", "Co", "Ni"))))
q("12-04.3", 2, r"The highest oxide of manganese is $\ce{Mn2O7}$, but its highest simple fluoride is $\ce{MnF4}$. Why can oxygen bring out a higher oxidation state than fluorine?",
  ["Oxygen can form multiple bonds with the metal", "Oxygen is more electronegative than fluorine", "The oxide ion is smaller than the fluoride ion", "Manganese has only four valence electrons"],
  r"To reach +7 with fluorine, seven F atoms would have to fit round one Mn atom. With oxygen, $\ce{Mn=O}$ double bonds do the job with only four O atoms round each Mn. Fluorine can form only single bonds.",
  "NCERT 12-04.3: The ability of oxygen to form multiple bonds to metals explains its superiority")
q("12-04.5", 1, "Zirconium and hafnium are in different periods, but their atomic radii are 160 pm and 159 pm. Why are they almost equal?",
  ["The filling of the 4f orbitals before hafnium makes the atoms contract", "Both atoms have the same number of protons", "Hafnium has fewer electron shells than zirconium", "The 4f electrons shield the outer electrons very well"],
  "Between the two series, 14 electrons enter the 4f orbitals. They shield the nuclear charge poorly, so the atoms shrink steadily (lanthanoid contraction). This cancels the increase in size expected from one more shell.",
  "NCERT 12-04.5: the lanthanoid contraction, account for their occurrence together in nature")
q("12-04.4", 1, "Dilute sulphuric acid is added to a yellow solution of potassium chromate. What happens?",
  ["The solution turns orange, and the oxidation state of chromium stays +6", "The solution turns orange, and chromium changes from +6 to +7",
   "The solution turns green, and chromium changes from +6 to +3", "The solution stays yellow, because acids do not react with chromates"],
  r"$\ce{2CrO4^2- + 2H+ -> Cr2O7^2- + H2O}$. Orange dichromate forms. Chromium is +6 in both ions, so this is not a redox reaction. Alkali turns the solution yellow again.",
  "NCERT 12-04.4: The oxidation state of chromium in chromate and dichromate is the same")
q("12-04.4", 2, r"In acid, green manganate ions $\ce{MnO4^2-}$ change into $\ce{MnO4-}$ and $\ce{MnO2}$. How many moles of $\ce{MnO4-}$ form from 3 moles of $\ce{MnO4^2-}$?",
  ["2", "1", "3", "1.5"], r"Mn(+6) goes up by 1 to +7 and down by 2 to +4. For equal numbers of electrons, two ions are oxidised for each one that is reduced: $\ce{3MnO4^2- + 4H+ -> 2MnO4- + MnO2 + 2H2O}$.",
  num(next(n for n in (i / 2 for i in range(7)) if n * 7 + (3 - n) * 4 == 3 * float(ox("MnO4", "Mn", -2))), 2, 1, 3, 1.5))
q("12-04.3", 2, r"$\ce{Cr^2+}$ and $\ce{Mn^3+}$ are both $d^4$ ions. Why is $\ce{Mn^3+}$ a strong oxidising agent while $\ce{Cr^2+}$ is a reducing agent?",
  [r"$\ce{Mn^3+}$ gains an electron to become $d^5$, and $\ce{Cr^2+}$ loses one to become $d^3$ with a half-filled $t_{2g}$ level", r"$\ce{Mn^3+}$ loses an electron to become $d^3$, and $\ce{Cr^2+}$ gains one to become $d^5$",
   r"$\ce{Mn^3+}$ has more d electrons than $\ce{Cr^2+}$", r"$\ce{Cr^2+}$ is a larger ion, so it holds its electrons more tightly"],
  r"Each ion moves towards an especially stable arrangement. For manganese this is $\ce{Mn^2+}$, a half-filled d subshell. For chromium it is $\ce{Cr^3+}$, with one electron in each of the three $t_{2g}$ orbitals.",
  "NCERT 12-04.3: from Mn3+ to Mn2+ results in the half-filled (d5) configuration which has extra stability")
_f = lambda z, charge: z - 54 - charge
q("12-04.5", 2, "Which of these lanthanoid ions has a half-filled 4f subshell? (Atomic numbers: Ce 58, Sm 62, Eu 63, Yb 70)",
  [r"$\ce{Eu^2+}$", r"$\ce{Sm^2+}$", r"$\ce{Yb^2+}$", r"$\ce{Ce^3+}$"],
  r"The ions have the xenon core (54 electrons) and 4f electrons. $\ce{Eu^2+}$: $63-2-54=7$, half-filled. $\ce{Sm^2+}$ has 6, $\ce{Yb^2+}$ has 14 (full) and $\ce{Ce^3+}$ has 1.",
  only(*(_f(z, c) == 7 for z, c in ((63, 2), (62, 2), (70, 2), (58, 3)))))
q("12-04.3", 1, r"Small atoms such as H, C or N can be trapped between the atoms of a transition metal, as in $\ce{TiC}$. Which statement about these interstitial compounds is NOT correct?",
  ["They are softer than the pure metal", "They melt at higher temperatures than the pure metal", "They conduct electricity like a metal", "They are chemically inert"],
  "The trapped atoms make it hard for layers of metal atoms to slide over each other, so interstitial compounds are very hard. That is why carbon turns soft iron into hard steel.",
  "NCERT 12-04.3: They are very hard, some borides approach diamond in hardness")

# 5 Coordination Compounds
q("12-05.5", 1, r"How many unpaired electrons are there in $\ce{[CoF6]^3-}$? ($\ce{F-}$ is a weak field ligand; Co: $Z=27$)",
  ["4", "0", "2", "3"], r"Cobalt is +3, so it is $3d^6$. A weak field does not force the electrons to pair: $t_{2g}^4\,e_g^2$, with 4 unpaired. With a strong field ligand, as in $\ce{[Co(NH3)6]^3+}$, there would be none.",
  num(unpaired(d_count("Co", int(ox("CoF6", "Co", -3)))), 4, 0, 2, 3), covers="2020-13")
_cu = int(ox("CuC4N4", "Cu", -3, C=2, N=-3))
q("12-05.5", 2, r"The complex $\ce{[Cu(CN)4]^3-}$ is colourless and diamagnetic. What is the main reason?",
  ["Copper has a completely filled 3d subshell in it", r"$\ce{CN-}$ is a strong field ligand and pairs up the eight 3d electrons", "Copper has nine 3d electrons in it", "Copper has no 3d electrons in it"],
  r"Four $\ce{CN-}$ and a total charge of −3 mean copper is +1, which is $3d^{10}$. With a full subshell there are no unpaired electrons and no d–d transitions. The ligand field makes no difference here.",
  only(d_count("Cu", _cu) == 10, d_count("Cu", _cu) == 8, d_count("Cu", _cu) == 9, d_count("Cu", _cu) == 0), covers="2021-5")
_bm = [unpaired(5, "low"), unpaired(5), unpaired(6, "low"), unpaired(6)]
q("12-05.5", 2, "Which complex has a spin-only magnetic moment of about 1.7 BM? (Fe: $Z=26$)",
  [r"$\ce{[Fe(CN)6]^3-}$", r"$\ce{[FeF6]^3-}$", r"$\ce{[Fe(CN)6]^4-}$", r"$\ce{[Fe(H2O)6]^2+}$"],
  r"$\sqrt{n(n+2)}=1.73$ for $n=1$. $\ce{[Fe(CN)6]^3-}$ is low-spin $d^5$: $t_{2g}^5$, 1 unpaired. $\ce{[FeF6]^3-}$ has 5, $\ce{[Fe(CN)6]^4-}$ has 0 and $\ce{[Fe(H2O)6]^2+}$ has 4.",
  only(*(isclose(moment(n), 1.73, abs_tol=0.05) for n in _bm)), covers="2024-3")
_series = "I Br SCN Cl S F OH C2O4 H2O NCS edta NH3 en CN CO".split()
q("12-05.5", 2, "Which of these chromium(III) complexes absorbs light of the longest wavelength?",
  [r"$\ce{[CrCl6]^3-}$", r"$\ce{[Cr(H2O)6]^3+}$", r"$\ce{[Cr(NH3)6]^3+}$", r"$\ce{[Cr(CN)6]^3-}$"],
  r"Long wavelength means low energy, so we need the smallest splitting $\Delta_o$. In the spectrochemical series $\ce{Cl-} < \ce{H2O} < \ce{NH3} < \ce{CN-}$, so $\ce{Cl-}$ gives the smallest splitting.",
  only(*(_series.index(l) == min(map(_series.index, ("Cl", "H2O", "NH3", "CN"))) for l in ("Cl", "H2O", "NH3", "CN"))), covers="2024-5")

# An octahedron: positions 0-5, opposite pairs (0,1) (2,3) (4,5).
_axes = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]


def _symmetries():
    for order in permutations(range(3)):
        for signs in product((1, -1), repeat=3):
            sign = signs[0] * signs[1] * signs[2] * (1 if order in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1)
            yield sign, [_axes.index(tuple(signs[k] * v[order[k]] for k in range(3))) for v in _axes]


_SYM = list(_symmetries())


def octahedral(single, chelates=0):
    """(geometrical isomers, all stereoisomers) for one-atom ligands such as "aab" plus symmetrical two-atom ligands."""
    found = {True: set(), False: set()}
    for places in set(permutations(list(single) + ["*"] * (2 * chelates))):
        stars = [i for i in range(6) if places[i] == "*"]
        for order in permutations(stars):
            bites = [tuple(sorted(order[i:i + 2])) for i in range(0, len(order), 2)]
            if any(a // 2 == b // 2 for a, b in bites):
                continue
            for mirror in found:
                found[mirror].add(min((tuple(l for _, l in sorted((s[i], places[i]) for i in range(6))),
                                       tuple(sorted(tuple(sorted((s[a], s[b]))) for a, b in bites)))
                                      for sign, s in _SYM if mirror or sign == 1))
    return len(found[True]), len(found[False])


q("12-05.4", 2, r"$\ce{PtCl4.3NH3}$ contains six-coordinate platinum. How many moles of $\ce{AgCl}$ does one mole of it give with excess $\ce{AgNO3}$ in the cold, and how many geometrical isomers does its complex ion have?",
  ["1 mol, 2 isomers", "3 mol, 2 isomers", "1 mol, 3 isomers", "4 mol, 1 isomer"],
  r"Three $\ce{NH3}$ take three of the six places, so three $\ce{Cl}$ take the others: $\ce{[Pt(NH3)3Cl3]Cl}$. Only the $\ce{Cl-}$ outside the bracket reacts: 1 mol. An $\ce{MA3B3}$ octahedron has two forms, facial and meridional.",
  only(*((4 - (6 - 3), octahedral("aaabbb")[0]) == t for t in ((1, 2), (3, 2), (1, 3), (4, 1)))), covers="2025-5")
q("12-05.6", 2, r"In a metal carbonyl, how does the $\pi$ bond between the metal and CO form, and what does it do to the C–O bond?",
  [r"The metal gives electrons to a $\pi^*$ orbital of CO, and the C–O bond becomes weaker", r"The metal gives electrons to a $\pi^*$ orbital of CO, and the C–O bond becomes stronger",
   r"CO gives electrons from a $\pi^*$ orbital to the metal, and the C–O bond becomes weaker", r"CO gives its lone pair to the metal, and the C–O bond becomes stronger"],
  r"CO first gives its lone pair on carbon to the metal ($\sigma$ bond). The metal then gives d electrons back into the empty antibonding $\pi^*$ orbital of CO ($\pi$ bond). Electrons in an antibonding orbital weaken the C–O bond, while the metal–carbon bond becomes stronger.",
  "NCERT 12-05.6: donation of a pair of electrons from a filled d orbital of metal into the vacant antibonding p* orbital of carbon monoxide", covers="2026-9")
_mix = [unpaired(5), unpaired(8), unpaired(3), unpaired(6, "low")]
q("12-05.5", 2, "Which complex has the largest spin-only magnetic moment?",
  [r"$\ce{[MnBr4]^2-}$", r"$\ce{[Ni(H2O)6]^2+}$", r"$\ce{[Cr(NH3)6]^3+}$", r"$\ce{[Co(NH3)6]^3+}$"],
  r"Count unpaired electrons. $\ce{Mn^2+}$ is $d^5$ in a weak tetrahedral field: 5. $\ce{Ni^2+}$ ($d^8$): 2. $\ce{Cr^3+}$ ($d^3$): 3. $\ce{Co^3+}$ with $\ce{NH3}$ is low-spin $d^6$: 0.",
  only(*(n == max(_mix) for n in _mix)), covers="2026-10")
_co2 = d_count("Co", 2)
q("12-05.5", 2, r"Which statement about complexes of $\ce{Co^2+}$ ($Z=27$) is NOT correct? (Spin-only magnetic moments)",
  ["An octahedral complex with strong field ligands has a magnetic moment of 3.87 BM", "An octahedral complex with weak field ligands has a magnetic moment of 3.87 BM",
   "A tetrahedral complex with weak field ligands has a magnetic moment of 3.87 BM", "An octahedral complex with strong field ligands has a magnetic moment of 1.73 BM"],
  r"$\ce{Co^2+}$ is $d^7$. In a weak field, octahedral ($t_{2g}^5e_g^2$) or tetrahedral ($e^4t_2^3$), it has 3 unpaired electrons: 3.87 BM. In a strong octahedral field ($t_{2g}^6e_g^1$) only 1 is unpaired: 1.73 BM.",
  only(*(not isclose(moment(unpaired(_co2, f)), b, abs_tol=0.01) for f, b in (("low", 3.87), ("high", 3.87), ("high", 3.87), ("low", 1.73)))), covers="2021-4")
q("12-05.4", 3, r"How many stereoisomers does the complex ion $\ce{[Co(en)2Cl2]+}$ have, counting optical isomers separately? (en = ethane-1,2-diamine)",
  ["3", "2", "4", "1"], "The two Cl can be opposite (trans) or adjacent (cis). The trans form has a plane of symmetry and is achiral. The cis form has none and exists as two mirror images. Total: 1 + 2 = 3.",
  num(octahedral("bb", 2)[1], 3, 2, 4, 1))
q("12-05.4", 1, r"A dilute violet solution contains $\ce{[Co(NH3)5Br]SO4}$ and a dilute red solution contains $\ce{[Co(NH3)5(SO4)]Br}$. Which reagent gives a white precipitate only with the first?",
  [r"$\ce{BaCl2}$ solution", r"$\ce{AgNO3}$ solution", r"$\ce{NaOH}$ solution", r"$\ce{KCl}$ solution"],
  r"These are ionisation isomers: a different ion is outside the bracket. In the first, free $\ce{SO4^2-}$ gives white $\ce{BaSO4}$. In the second the sulphate is bonded to cobalt and does not react. $\ce{AgNO3}$ would give a precipitate ($\ce{AgBr}$) with the second.",
  "NCERT 12-05.4: isomers [Co(NH3)5(SO4)]Br and [Co(NH3)5Br]SO4")


def cfse(d, spin):
    """Crystal field energy in units of the octahedral splitting, pairing energy left out."""
    t2g = min(d, 6) if spin == "low" else sum(1 for i in range(d) if i % 5 < 3)
    return round(-0.4 * t2g + 0.6 * (d - t2g), 6)


q("12-05.5", 2, r"What is the crystal field stabilisation energy of a high-spin octahedral $d^6$ ion, in terms of $\Delta_o$? (Leave out the pairing energy.)",
  [r"$-0.4\,\Delta_o$", r"$-2.4\,\Delta_o$", r"$-0.6\,\Delta_o$", r"$0$"],
  r"High spin $d^6$ is $t_{2g}^4\,e_g^2$. Each $t_{2g}$ electron counts $-0.4\,\Delta_o$ and each $e_g$ electron $+0.6\,\Delta_o$: $4(-0.4)+2(0.6)=-0.4$. The low-spin ion, $t_{2g}^6$, would have $-2.4\,\Delta_o$.",
  num(cfse(6, "high"), -0.4, -2.4, -0.6, 0))
q("12-05.2", 1, r"What are the oxidation state and the coordination number of chromium in $\ce{[Cr(en)2(C2O4)]+}$? (en = ethane-1,2-diamine)",
  ["+3 and 6", "+3 and 3", "+1 and 6", "+2 and 5"],
  r"en is neutral and oxalate is 2−, so $x-2=+1$ and $x=+3$. Both ligands are didentate: they hold the metal with two atoms each, so three ligands make a coordination number of 6.",
  only(*((1 - (2 * 0 - 2), 2 * 2 + 2) == t for t in ((3, 6), (3, 3), (1, 6), (2, 5)))))
_ni = (unpaired(8), unpaired(8, "square"))
q("12-05.5", 2, r"$\ce{[NiCl4]^2-}$ is tetrahedral and $\ce{[Ni(CN)4]^2-}$ is square planar. How many unpaired electrons do they have, in that order? (Ni: $Z=28$)",
  ["2 and 0", "0 and 2", "2 and 2", "0 and 0"],
  r"Both contain $\ce{Ni^2+}$, $3d^8$. The weak ligand $\ce{Cl-}$ leaves two electrons unpaired ($sp^3$). The strong ligand $\ce{CN-}$ makes them pair up, which frees one 3d orbital for $dsp^2$ hybridisation.",
  only(*(_ni == t for t in ((2, 0), (0, 2), (2, 2), (0, 0)))))


# 6 Haloalkanes and Haloarenes
def ring_steps(m, i, j):
    """Number of bonds between two atoms along the aromatic ring."""
    seen, edge, steps = {i}, {i}, 0
    while j not in edge:
        edge = {k for a in edge for k in m.bonds[a] if m.atoms[k][1]} - seen
        seen |= edge
        steps += 1
    return steps


def helpful_nitros(smiles):
    """Nitro groups ortho or para to the chlorine of a chloroarene."""
    m = Mol(smiles)
    cl = next(c for c, _ in m.pairs("C", "Cl", 1))
    return sum(ring_steps(m, cl, c) in (1, 3) for c, n in m.pairs("C", "N", 1))


NO2 = "[N+](=O)[O-]"
_aryl = (f"Clc1c({NO2})cc({NO2})cc1", f"Clc1ccc({NO2})cc1", f"Clc1cccc({NO2})c1", "Clc1ccccc1")
q("12-06.7", 2, "Which of these compounds changes most easily into a phenol when it is warmed with aqueous sodium hydroxide?",
  ["1-Chloro-2,4-dinitrobenzene", "1-Chloro-4-nitrobenzene", "1-Chloro-3-nitrobenzene", "Chlorobenzene"],
  r"$\ce{OH-}$ attacks the carbon that carries Cl and makes the ring negative. The negative charge appears at the ortho and para positions, where a nitro group can take it up. 1-Chloro-2,4-dinitrobenzene has two such groups. A nitro group in the meta position does not help.",
  only(*(helpful_nitros(s) == max(map(helpful_nitros, _aryl)) for s in _aryl)), covers="2021-7")


def halide_kind(smiles):
    m = Mol(smiles)
    c, = [c for c, _ in m.pairs("C", "Br", 1)]
    if m.atoms[c][1]:
        return "aryl"
    if 2 in m.bonds[c].values():
        return "vinylic"
    near = [k for k in m.carbons(c)]
    return "benzylic" if any(m.atoms[k][1] for k in near) else "allylic" if any(2 in m.bonds[k].values() for k in near) else "alkyl"


_hal = ("BrC1C=CCCC1", "BrC1=CCCCC1", "BrC1CC=CCC1", "Brc1ccccc1")
q("12-06.1", 1, "Which of these is an allylic halide?", [S(s) for s in _hal],
  r"In an allylic halide the halogen is on an $sp^3$ carbon atom next to a C=C bond. If the halogen is on the C=C carbon itself, the halide is vinylic, and if it is on a benzene ring, it is an aryl halide. In 4-bromocyclohexene the double bond is one carbon further away.",
  only(*(halide_kind(s) == "allylic" for s in _hal)), covers="2022-7")


def crowding(smiles):
    """Carbon groups on the C–X carbon, then on its neighbours: more means a slower SN2 attack."""
    m = Mol(smiles)
    c, = [c for c, _ in m.pairs("C", "Br", 1)]
    return len(m.carbons(c)), sum(len(m.carbons(k)) - 1 for k in m.carbons(c))


_sn2 = ("CCCCBr", "CC(C)(C)CBr", "CCC(C)Br", "CC(C)(C)Br")
q("12-06.7", 2, "Which bromoalkane reacts fastest with sodium iodide in dry acetone?", [S(s) for s in _sn2],
  r"This is an $\text{S}_\text{N}2$ reaction: iodide attacks from the back while bromide leaves, so crowding slows it down. The order is primary > secondary > tertiary. 1-Bromo-2,2-dimethylpropane is primary too, but the bulky tert-butyl group next to the $\ce{CH2}$ blocks the attack.",
  only(*(crowding(s) == min(map(crowding, _sn2)) for s in _sn2)), covers="2023-6")
q("12-06.4", 2, "Iodoalkanes are made from chloroalkanes or bromoalkanes with sodium iodide. Why is dry acetone used as the solvent?",
  ["Sodium chloride and sodium bromide do not dissolve in it, so the reaction is driven forward", "Sodium iodide does not dissolve in it, so the iodoalkane stays pure",
   "It gives up protons that help the halide ion to leave", "It reduces iodine back to iodide ions"],
  "NaI dissolves in acetone but NaCl and NaBr do not. They come out as solids, which removes a product. By Le Chatelier's principle the equilibrium moves towards the iodoalkane.",
  "NCERT 12-06.4: NaCl or NaBr thus formed is precipitated in dry acetone")
_sn1 = lambda rx, oh: 0.01 * rx ** 1 * oh ** 0
q("12-06.7", 2, r"1-Bromo-1-methylcyclohexane reacts with $\ce{OH-}$ by the $\text{S}_\text{N}1$ mechanism. The concentration of the bromide is doubled and that of $\ce{OH-}$ is tripled. By what factor does the rate change?",
  ["2", "6", "3", "1"], r"The slow step is the breaking of the C–Br bond, which gives a tertiary carbocation. $\ce{OH-}$ joins only in the fast second step, so rate $=k[\text{RBr}]$. Doubling the bromide doubles the rate; $\ce{OH-}$ has no effect.",
  num(_sn1(2, 3) / _sn1(1, 1), 2, 6, 3, 1), covers="2026-11")
_chi = ("CC1CCCC1=O", "CC1CCC(=O)CC1", "CCC(Cl)CC", "CC(C)CCl")
q("12-06.7", 2, "Which of these compounds is chiral?", [S(s) for s in _chi],
  r"Look for a carbon atom with four different groups. In 2-methylcyclopentanone C2 carries H, $\ce{CH3}$, the C=O carbon and a ring $\ce{CH2}$. In 4-methylcyclohexanone the two ways round the ring from C4 are the same, 3-chloropentane has two equal ethyl groups, and 1-chloro-2-methylpropane has two equal methyl groups.",
  only(*(len(Mol(s).centres()) == 1 for s in _chi)), covers="2023-8")


def ring_chiral(size, *groups):
    """Is a flat ring with equal groups at (position, up or down) different from its mirror image?"""
    here = set(groups)
    turns = [lambda p, u, k=k: ((p + k) % size, u) for k in range(size)] + [lambda p, u, k=k: ((k - p) % size, -u) for k in range(size)]
    mirror = {(p, -u) for p, u in here}
    return all({t(p, u) for p, u in here} != mirror for t in turns)


q("12-06.7", 3, "Which of these ring compounds is chiral?",
  ["trans-1,2-Dimethylcyclopentane", "cis-1,2-Dimethylcyclopentane", "cis-1,3-Dimethylcyclopentane", "trans-1,4-Dimethylcyclohexane"],
  "A molecule with a plane of symmetry is achiral. In both cis compounds a plane passes between the two methyl groups and swaps them (they are meso). In trans-1,4-dimethylcyclohexane a plane passes through C1 and C4. The trans-1,2 compound has no such plane, so it is different from its mirror image.",
  only(ring_chiral(5, (0, 1), (1, -1)), ring_chiral(5, (0, 1), (1, 1)), ring_chiral(5, (0, 1), (2, 1)), ring_chiral(6, (0, 1), (3, -1))), covers="2026-6")


def handed(front):
    """Sense of rotation CH3 -> OH -> H on the front carbon, from their angles in the Newman projection."""
    a, b, c = (front[k] for k in ("CH3", "OH", "H"))
    return ((b - a) % 360 < (c - a) % 360)


_p, _qq = {"CH3": 90, "OH": 330, "H": 210}, {"CH3": 90, "OH": 210, "H": 330}
q("12-06.7", 3, r"The Newman projections P and Q show two molecules of butan-2-ol. The front carbon atom is C2 and the back one is C3. What is the relation between P and Q?",
  ["They are enantiomers", "They are conformers of the same molecule", "They are position isomers", "They are identical"],
  r"P and Q are mirror images. Rotation about the C–C bond turns the front groups together and keeps their order. Going clockwise, the front groups are $\ce{CH3}$, OH, H in P but $\ce{CH3}$, H, OH in Q. No rotation changes one order into the other, so C2 has opposite configurations.",
  only(handed(_p) != handed(_qq), handed(_p) == handed(_qq), False, _p == _qq),
  covers="2024-6", figure=("img/chem-newman-pair.svg", "Two Newman projections. In both, the front carbon has CH3 at the top and the back carbon has CH3 at the bottom and H at the upper left and upper right. In P the front carbon has H at the lower left and OH at the lower right. In Q it has OH at the lower left and H at the lower right."))


def eliminate(smiles):
    """Alkenes formed by loss of HBr, with the number of carbon groups on each double bond."""
    result = {}
    c, br = Mol(smiles).pairs("C", "Br", 1)[0]
    for b in Mol(smiles).carbons(c):
        m = Mol(smiles)
        if m.h(b):
            m.cut(c, br)
            m.atoms.pop(br), m.bonds.pop(br)
            m.bonds = [{k - (k > br): o for k, o in x.items()} for x in m.bonds]
            i, j = c - (c > br), b - (b > br)
            m.join(i, j, 2)
            result[str(m.parts())] = len(m.carbons(i)) + len(m.carbons(j)) - 2
    return result


_ring = Mol("BrC1(C)CCCCC1")
_cbr = _ring.pairs("C", "Br", 1)[0][0]
q("12-06.7", 2, f"How many β-hydrogen atoms are there in 1-bromo-1-methylcyclohexane?\n{S('BrC1(C)CCCCC1')}",
  ["7", "4", "3", "10"], r"The carbon atom that carries Br is the α-carbon. The β-carbons are the ones next to it: two ring $\ce{CH2}$ groups and the $\ce{CH3}$ group. $2+2+3=7$. Each of these hydrogens can be lost in the elimination of HBr.",
  num(sum(_ring.h(k) for k in _ring.carbons(_cbr)), 7, 4, 3, 10), covers="2025-6")
_made = eliminate("CC(Br)C(C)C")
_zai = ("CC=C(C)C", "C=CC(C)C", "C=C(C)CC", "CC=CC")
q("12-06.7", 1, "What is the main product when 2-bromo-3-methylbutane is heated with alcoholic potassium hydroxide?", [S(s) for s in _zai],
  "HBr is lost. The H can come from C1 or from C3. By Zaitsev's (Saytzeff's) rule the main product is the alkene with more alkyl groups on the double bond, so the H comes from C3: 2-methylbut-2-ene (three alkyl groups).",
  only(*(_made.get(str(Mol(s).parts()), 0) == max(_made.values()) for s in _zai)))
q("12-06.7", 2, r"One enantiomer of 2-bromooctane reacts with NaOH by the $\text{S}_\text{N}2$ mechanism. What is the product?",
  ["Octan-2-ol with the opposite arrangement at C2, optically active", "Octan-2-ol with the same arrangement at C2, optically active", "A racemic mixture of octan-2-ol", "Octan-1-ol, optically inactive"],
  r"$\ce{OH-}$ attacks from the side opposite to Br, and the other three groups flip over like an umbrella in the wind. Every molecule is inverted, so the product is a single enantiomer. A racemic mixture would be typical of $\text{S}_\text{N}1$, where a flat carbocation can be attacked from both sides.",
  "NCERT 12-06.7: Thus, SN2 reactions of optically active halides are accompanied by inversion of configuration.")
q("12-06.7", 1, r"Bromoethane is heated with silver cyanide, $\ce{AgCN}$. What is the main organic product?",
  [r"Ethyl isocyanide, $\ce{CH3CH2NC}$", r"Propanenitrile, $\ce{CH3CH2CN}$", r"Ethanamine, $\ce{CH3CH2NH2}$", r"Ethene, $\ce{CH2=CH2}$"],
  r"The cyanide group can attack through C or through N. In ionic KCN, carbon attacks and gives the nitrile. In AgCN the carbon is bonded covalently to silver, so only the lone pair on nitrogen is free to attack.",
  "NCERT 12-06.7: However, AgCN is mainly covalent in nature and nitrogen is free")
q("12-06.7", 2, r"Bromoethane is treated with magnesium in dry ether, and heavy water, $\ce{D2O}$, is then added. Which hydrocarbon is formed?",
  [r"$\ce{CH3CH2D}$", r"$\ce{CH3CH3}$", r"$\ce{CH2DCH2D}$", r"$\ce{CH3CH2CH2CH3}$"],
  r"The Grignard reagent $\ce{CH3CH2MgBr}$ has a negatively polarised carbon, which takes a proton from water. From $\ce{D2O}$ it takes D. The same reaction with ordinary water destroys the reagent, which is why the ether must be dry.",
  "NCERT 12-06.7: Grignard reagents are highly reactive and react with any source of proton to give hydrocarbons")

# 7 Alcohols, Phenols and Ethers
_bp = dict(ether=307.6, tert=355.5, sec=372.6, prim=390)
q("12-07.4", 2, r"All these compounds have the formula $\ce{C4H10O}$. Which order of boiling points is correct?",
  ["Ethoxyethane < 2-methylpropan-2-ol < butan-2-ol < butan-1-ol", "Butan-1-ol < butan-2-ol < 2-methylpropan-2-ol < ethoxyethane",
   "2-Methylpropan-2-ol < ethoxyethane < butan-2-ol < butan-1-ol", "Ethoxyethane < butan-1-ol < butan-2-ol < 2-methylpropan-2-ol"],
  "Ethoxyethane has no O–H group, so its molecules cannot form hydrogen bonds with each other: it has the lowest boiling point. Among the alcohols, more branching gives a rounder molecule with less contact area, and the boiling point falls.",
  ordered(_bp, "ether tert sec prim", "prim sec tert ether", "tert ether sec prim", "ether prim sec tert"), covers="2020-5")
_pka = dict(ethanol=15.9, cresol=10.2, phenol=10.0, nitro=7.1)
q("12-07.4", 2, "Which order of acid strength is correct?",
  ["Ethanol < 4-methylphenol < phenol < 4-nitrophenol", "4-Nitrophenol < phenol < 4-methylphenol < ethanol", "Ethanol < phenol < 4-methylphenol < 4-nitrophenol", "Ethanol < 4-nitrophenol < phenol < 4-methylphenol"],
  "The more stable the anion, the stronger the acid. In ethoxide the charge stays on oxygen; in phenoxide it is spread over the ring. A nitro group in the para position spreads the charge further. A methyl group releases electrons and makes the anion a little less stable.",
  ordered({k: -v for k, v in _pka.items()}, "ethanol cresol phenol nitro", "nitro phenol cresol ethanol", "ethanol phenol cresol nitro", "ethanol nitro phenol cresol"), covers="2024-7")
_hb = ("CC(C)=CC", "CC(C)C=C", "C=C(C)CC", "CC(C)CC=C")
q("12-07.4", 2, r"Which alkene gives 3-methylbutan-2-ol on hydroboration–oxidation ($\ce{B2H6}$, then $\ce{H2O2}$ and NaOH)?", [S(s) for s in _hb],
  r"Hydroboration–oxidation adds H and OH in the opposite way to Markovnikov's rule: OH goes to the doubly bonded carbon with more H atoms. In 2-methylbut-2-ene that is C3, which gives $\ce{(CH3)2CH-CH(OH)-CH3}$. With dilute acid the same alkene would give 2-methylbutan-2-ol.",
  only(*(same(add_hx(s, "O", anti=True), "CC(C)C(C)O") for s in _hb)), covers="2025-10")


def ether_hi(smiles):
    """Aryl alkyl ether with HI: the alkyl-oxygen bond breaks and iodine joins the alkyl group."""
    m = Mol(smiles)
    o, c = next((o, c) for o, c in m.pairs("O", "C", 1) if not m.atoms[c][1])
    m.cut(o, c)
    m.join(c, m.add("I"))
    return m


_hi = ("Oc1ccc(Br)cc1.CCI", "Ic1ccc(Br)cc1.CCO", "Oc1cccc(Br)c1.CCI", "Oc1ccc(I)cc1.CCBr")
q("12-07.6", 2, r"Phenol is treated with NaOH and then with bromoethane to give X. X reacts with bromine in ethanoic acid to give Y as the main product. Y is heated with HI. What is formed from Y?",
  [" and ".join(S(p) for p in s.split(".")) for s in _hi],
  r"X is ethoxybenzene (Williamson synthesis). The ethoxy group directs to ortho and para, and the main product Y is 1-bromo-4-ethoxybenzene. HI breaks the O–ethyl bond, because the O–ring bond is stronger (partial double-bond character). The products are 4-bromophenol and iodoethane.",
  gives(ether_hi("CCOc1ccc(Br)cc1"), *_hi), covers="2022-9")
_order_c = lambda s: next(len(m.carbons(c)) for m in [Mol(s)] for c, o in m.pairs("C", "O", 1))
_luc = ("CCC(C)(C)O", "CC(C)C(C)O", "CC(C)CCO", "CCCCCO")
q("12-07.4", 1, r"Four isomers of $\ce{C5H12O}$ are shaken with Lucas reagent (concentrated HCl and $\ce{ZnCl2}$) at room temperature. Which one turns cloudy at once?", [S(s) for s in _luc],
  "The cloudiness is the insoluble chloroalkane. It forms through a carbocation, so tertiary alcohols react at once, secondary ones after some minutes, and primary ones hardly at all at room temperature. 2-Methylbutan-2-ol is tertiary.",
  only(*(_order_c(s) == 3 for s in _luc)))
q("12-07.6", 1, "Ethanol is heated with concentrated sulphuric acid. What is the main organic product at 413 K, and what is it at 443 K?",
  ["Ethoxyethane at 413 K and ethene at 443 K", "Ethene at 413 K and ethoxyethane at 443 K", "Ethanal at 413 K and ethanoic acid at 443 K", "Ethane at 413 K and ethene at 443 K"],
  "At the lower temperature a second ethanol molecule attacks the protonated alcohol (substitution) and gives the ether. At the higher temperature elimination wins and gives the alkene.",
  "NCERT 12-07.6: dehydrated to ethene in the presence of sulphuric acid at 443 K. At 413 K, ethoxyethane is the main product.")
q("12-07.6", 2, "Which pair of reagents is best for making 2-methoxy-2-methylpropane (tert-butyl methyl ether) by Williamson synthesis?",
  [r"$\ce{(CH3)3CONa}$ and $\ce{CH3Br}$", r"$\ce{CH3ONa}$ and $\ce{(CH3)3CBr}$", r"$\ce{(CH3)3COH}$ and $\ce{CH3OH}$", r"$\ce{(CH3)3CBr}$ and $\ce{CH3OH}$ with sodium metal"],
  r"The reaction is $\text{S}_\text{N}2$, so the halide must not be crowded: use $\ce{CH3Br}$. With a tertiary halide the alkoxide acts as a base instead and removes HBr, which gives 2-methylpropene. Sodium metal with methanol also makes $\ce{CH3ONa}$, so using it with the tertiary bromide has the same problem.",
  "NCERT 12-07.6: If a tertiary alkyl halide is used, an alkene is the only reaction product and no ether is formed.")
q("12-07.6", 2, r"What are the products when $\ce{(CH3)3C-O-CH3}$ reacts with one mole of cold concentrated HI?",
  [r"$\ce{(CH3)3CI}$ and $\ce{CH3OH}$", r"$\ce{(CH3)3COH}$ and $\ce{CH3I}$", r"$\ce{(CH3)2C=CH2}$ and $\ce{CH4}$", r"$\ce{(CH3)3CH}$ and $\ce{CH3OI}$"],
  r"The protonated ether breaks where it gives the more stable carbocation, $\ce{(CH3)3C+}$, and iodide joins it ($\text{S}_\text{N}1$). If both groups were primary or secondary, iodide would attack the smaller group ($\text{S}_\text{N}2$).",
  "NCERT 12-07.6: when one of the alkyl group is a tertiary group, the halide formed is a tertiary halide.")
_reim = ("O=Cc1ccccc1O", "O=C(O)c1ccccc1O", "ClC(Cl)c1ccccc1", "O=Cc1cccc(O)c1")
q("12-07.4", 1, "Phenol is heated with chloroform and aqueous sodium hydroxide, and the mixture is then acidified. What is the main product?", [S(s) for s in _reim],
  "This is the Reimer–Tiemann reaction. A CHO group enters the ring in the ortho position: the product is salicylaldehyde (2-hydroxybenzaldehyde). With carbon dioxide instead of chloroform (Kolbe's reaction) the product is salicylic acid.",
  "NCERT 12-07.4: a –CHO group is introduced at ortho position of benzene ring. This reaction is known as Reimer - Tiemann reaction.")
q("12-07.4", 2, "A mixture of 2-nitrophenol and 4-nitrophenol is separated by steam distillation. Which one comes over with the steam, and why?",
  ["2-Nitrophenol, because its hydrogen bond is inside the molecule", "4-Nitrophenol, because its hydrogen bond is inside the molecule",
   "2-Nitrophenol, because its molecules are linked in chains by hydrogen bonds", "4-Nitrophenol, because it is the stronger acid"],
  "In 2-nitrophenol the OH group and the nitro group are neighbours and form a hydrogen bond within the molecule. The molecules then hardly attract each other, so the compound is more volatile. In 4-nitrophenol the hydrogen bonds link different molecules.",
  "NCERT 12-07.4: o-Nitrophenol is steam volatile due to intramolecular hydrogen bonding")
q("12-07.4", 1, "Which reagent is best for changing but-2-en-1-ol into but-2-enal?",
  ["Pyridinium chlorochromate (PCC)", r"Acidified $\ce{KMnO4}$", r"$\ce{LiAlH4}$", r"$\ce{H2}$ with nickel"],
  r"A primary alcohol must be oxidised only as far as the aldehyde. PCC stops there and leaves the C=C bond alone. $\ce{KMnO4}$ would go on to the acid and also attack the double bond. The other two are reducing agents.",
  "NCERT 12-07.4: A better reagent for oxidation of primary alcohols to aldehydes in good yield is pyridinium chlorochromate (PCC)")
_brp = ("Oc1c(Br)cc(Br)cc1Br", "Oc1ccc(Br)cc1", "Oc1cc(Br)cc(Br)c1", "Brc1ccccc1")
q("12-07.4", 1, "Bromine water is added to an aqueous solution of phenol, and a white solid appears. What is it?", [S(s) for s in _brp],
  r"The OH group activates the ring strongly, and in water part of the phenol is present as phenoxide, which is even more reactive. All three ortho and para positions are brominated: 2,4,6-tribromophenol. In $\ce{CS2}$ at low temperature the reaction stops at monobromophenols.",
  "NCERT 12-07.4: When phenol is treated with bromine water, 2,4,6-tribromophenol is formed as white precipitate.")

# 8 Aldehydes, Ketones and Carboxylic Acids
_can = ("O=Cc1ccccc1", "CC=O", "CC(C)=O", "CCC=O")
q("12-08.4", 2, "Which of these compounds undergoes the Cannizzaro reaction when heated with concentrated NaOH?", [S(s) for s in _can],
  r"The Cannizzaro reaction needs an aldehyde with no $\alpha$-hydrogen. Benzaldehyde has none. Ethanal and propanal have $\alpha$-hydrogens and undergo aldol reactions instead, and propanone is a ketone with $\alpha$-hydrogens.",
  only(*(bool(m.aldehydes()) and not m.alpha_h() for m in map(Mol, _can))))


def haloform(smiles):
    """R-CO-CH3 -> R-COOH (carbon lost as CHI3); None if there is no methyl next to C=O."""
    m = Mol(smiles)
    for c, _ in m.carbonyls():
        for k in m.carbons(c):
            if m.h(k) == 3:
                m.cut(c, k)
                m.atoms[k][0], m.atoms[k][3] = "I", 0  # leaves as a separate piece
                m.join(c, m.add("O"))
                return m
    return None


_iod = ("CCCC(C)=O", "CCC(=O)CC", "CC(C)C(C)=O", "CCCCC=O")
_butyric = Mol("CCCC(=O)O").parts()[0]
q("12-08.4", 2, r"A compound $\ce{C5H10O}$ gives a yellow precipitate with iodine and NaOH. When the solution is acidified, butanoic acid is obtained. What is the compound?", [S(s) for s in _iod],
  r"The iodoform reaction shows a $\ce{CH3CO}$ group. This $\ce{CH3}$ leaves as $\ce{CHI3}$ and the rest becomes an acid with one carbon atom less. Butanoic acid has a straight chain, so the ketone is pentan-2-one. 3-Methylbutan-2-one would give 2-methylpropanoic acid.",
  only(*(bool(haloform(s)) and _butyric in haloform(s).parts() for s in _iod)), covers="2020-14")


def nitrile_to_aldehyde(smiles):
    """C#N -> CH=O (Stephen, or DIBAL-H and water)."""
    m = Mol(smiles)
    (c, n), = m.pairs("C", "N", 3)
    m.atoms[n][0] = "O"
    m.join(c, n, 2)
    return m


def reduce_co(mol):
    """Aldehyde or ketone C=O -> CH-OH, with C=C untouched (NaBH4)."""
    for c, o in mol.carbonyls():
        mol.join(c, o, 1)
    return mol


_alk = ("CC=CCO", "CC=CC=O", "CCCCO", "CC(O)CC=O")
q("12-08.4", 2, r"Ethanoyl chloride is treated with $\ce{H2}$ and $\ce{Pd-BaSO4}$ to give P. P is warmed with dilute NaOH and loses water to give Q. Q is treated with $\ce{NaBH4}$ to give R. What is R?", [S(s) for s in _alk],
  r"P is ethanal (Rosenmund reduction). Two molecules of ethanal join by aldol condensation: Q is but-2-enal, $\ce{CH3CH=CHCHO}$. $\ce{NaBH4}$ reduces the C=O group but not the C=C bond, so R is but-2-en-1-ol.",
  only(*(reduce_co(aldol("CC=O", "CC=O")).parts()[-1:] == Mol(s).parts() or Mol(s).parts()[0] in reduce_co(aldol("CC=O", "CC=O")).parts() for s in _alk)), covers="2021-8")
_nit = ("Cc1ccc(C#N)cc1", "Cc1ccc(CC#N)cc1", "N#Cc1ccccc1", "Cc1cccc(C#N)c1")
q("12-08.2", 2, r"Toluene reacts with CO and HCl in the presence of anhydrous $\ce{AlCl3}$ to give mainly aldehyde X. The same aldehyde X can be made from a nitrile with $\ce{SnCl2}$ and HCl, followed by $\ce{H3O+}$. Which nitrile is needed?", [S(s) for s in _nit],
  r"The Gatterman–Koch reaction puts a CHO group on the ring, mainly para to the methyl group: X is 4-methylbenzaldehyde. The Stephen reaction changes $\ce{-C#N}$ into $\ce{-CHO}$ without changing the number of carbon atoms, so the nitrile is 4-methylbenzonitrile.",
  only(*(same(nitrile_to_aldehyde(s), "Cc1ccc(C=O)cc1") for s in _nit)), covers="2024-8")
_chal = ("O=C(C=Cc1ccccc1)c1ccccc1", "O=C(CCc1ccccc1)c1ccccc1", "O=CC=C(c1ccccc1)c1ccccc1", "CC(=O)C=Cc1ccccc1")
q("12-08.4", 2, r"Phenylethyne, $\ce{C6H5C#CH}$, is warmed with dilute $\ce{H2SO4}$ and $\ce{HgSO4}$ to give Y. Y is then treated with benzaldehyde and dilute NaOH and heated. What is the product?", [S(s) for s in _chal],
  r"Water adds by Markovnikov's rule, and the enol changes into a ketone: Y is acetophenone, $\ce{C6H5COCH3}$. Its $\ce{CH3}$ group has α-hydrogens but benzaldehyde has none, so only one crossed aldol condensation is likely: $\ce{C6H5CO-CH=CH-C6H5}$.",
  only(*(Mol(s).parts()[0] in aldol("CC(=O)c1ccccc1", "O=Cc1ccccc1").parts() for s in _chal)), covers="2024-9")
q("12-08.2", 2, "Which of these reactions gives a ketone?",
  [r"$\ce{C6H5CN}$ with $\ce{CH3MgBr}$, then $\ce{H3O+}$", r"$\ce{C6H5CN}$ with $\ce{SnCl2}$ and HCl, then $\ce{H3O+}$", r"$\ce{C6H5COCl}$ with $\ce{H2}$ and $\ce{Pd-BaSO4}$", r"$\ce{C6H5CH3}$ with $\ce{CrO2Cl2}$ in $\ce{CS2}$, then $\ce{H3O+}$"],
  r"The methyl group of the Grignard reagent joins the nitrile carbon, and hydrolysis of the imine gives acetophenone, $\ce{C6H5COCH3}$. The other three (Stephen, Rosenmund and Etard reactions) all give benzaldehyde.",
  "NCERT 12-08.2: Treating a nitrile with Grignard reagent followed by hydrolysis yields a ketone.", covers="2025-7")
_two = ("CC(O)c1ccccc1.CC(C)O", "OCc1ccccc1.CCO", "CC(O)c1ccccc1.CCO", "CC(=O)c1ccccc1.CC(C)=O")
_split = ozonolysis("CC=Cc1ccccc1")
q("12-08.4", 3, r"1-Phenylpropene, $\ce{C6H5CH=CHCH3}$, is treated with ozone and then with zinc and water. The mixture of products is treated with excess $\ce{CH3MgBr}$ and then with dilute acid. Which two compounds are formed?",
  [" and ".join(S(p) for p in s.split(".")) for s in _two],
  r"Ozonolysis cuts the double bond and gives benzaldehyde and ethanal. $\ce{CH3MgBr}$ adds a methyl group to the C=O carbon of each aldehyde and gives secondary alcohols: 1-phenylethanol and propan-2-ol.",
  only(*(same(_split, "O=Cc1ccccc1.CC=O") and same(grignard("O=Cc1ccccc1.CC=O"), s) for s in _two)), covers="2025-8")
_dib = ("CC=CCCCO", "CCCCCCO", "CC=CCCCN", "CC=CCCC")
q("12-08.2", 2, r"Hex-4-enenitrile, $\ce{CH3CH=CHCH2CH2CN}$, is treated with (i) DIBAL-H, (ii) $\ce{H2O}$ and (iii) $\ce{NaBH4}$. What is the final product?", [S(s) for s in _dib],
  r"DIBAL-H reduces the nitrile only as far as the imine, and water turns this into an aldehyde: hex-4-enal. $\ce{NaBH4}$ then reduces the CHO group to $\ce{CH2OH}$. Neither reagent attacks the C=C bond, so the product is hex-4-en-1-ol.",
  gives(reduce_co(nitrile_to_aldehyde("CC=CCCC#N")), *_dib), covers="2025-9")


def cannizzaro_alcohol(on_carbon, solvent="H"):
    """Label of the alcohol from Ar-C(on_carbon)=O: one molecule hands its aldehyde atom to the carbon of another."""
    atoms = sorted([on_carbon, on_carbon])
    return "C" + ("%s2" % atoms[0] if atoms[0] == atoms[1] else "".join(atoms)) + "O" + solvent


q("12-08.4", 3, r"Benzaldehyde with deuterium in the aldehyde group, $\ce{C6H5CDO}$, is heated with concentrated NaOH in ordinary water. Which alcohol is formed?",
  [r"$\ce{C6H5CD2OH}$", r"$\ce{C6H5CHDOH}$", r"$\ce{C6H5CH2OD}$", r"$\ce{C6H5CH2OH}$"],
  r"In the Cannizzaro reaction, $\ce{OH-}$ adds to one aldehyde molecule. This molecule then passes its aldehyde hydrogen, here D, directly to the carbon of a second molecule. The alcohol carbon therefore carries its own D and the transferred D. The H of the OH group comes from water.",
  only(*(cannizzaro_alcohol("D") == s for s in ("CD2OH", "CHDOH", "CH2OD", "CH2OH"))), covers="2026-13")
q("12-08.9", 2, r"Bromobenzene is treated with (i) Mg in dry ether, (ii) dry ice and then $\ce{H3O+}$, and (iii) concentrated $\ce{HNO3}$ and $\ce{H2SO4}$. What is the main product?",
  ["3-Nitrobenzoic acid", "4-Nitrobenzoic acid", "2-Nitrobenzoic acid", "Nitrobenzene"],
  r"Steps (i) and (ii) give phenylmagnesium bromide and then benzoic acid. The COOH group withdraws electrons and directs the nitro group to the meta position: 3-nitrobenzoic acid. The order of the steps matters: a nitro group put on first would react with the Grignard reagent.",
  "NCERT 12-08.9: in which the carboxyl group acts as a deactivating and meta-directing group", covers="2020-15")
q("12-08.9", 2, "Which reagent changes 4-nitrobenzoic acid into 4-nitrobenzyl alcohol in one step (followed by treatment with dilute acid)?",
  [r"$\ce{B2H6}$ in ether", r"$\ce{NaBH4}$ in ethanol", r"$\ce{Sn}$ and HCl", r"$\ce{H2}$ and Pd at room temperature"],
  r"Diborane reduces COOH easily but leaves nitro, halogen and ester groups alone. $\ce{NaBH4}$ is too weak to reduce COOH. Sn with HCl, and $\ce{H2}$ with Pd, reduce the nitro group to $\ce{NH2}$ instead.",
  "NCERT 12-08.9: aluminium hydride or better with diborane. Diborane does not easily reduce functional groups such as ester, nitro, halo", covers="2020-6")
_hba = Mol("Oc1ccc(C=O)cc1")
_need = sum(_hba.h(o) for o, a in enumerate(_hba.atoms) if a[0] == "O") + len(_hba.carbonyls())
q("12-08.4", 3, f"What is the smallest number of moles of $\\ce{{CH3MgBr}}$ needed to change one mole of 4-hydroxybenzaldehyde completely into 4-(1-hydroxyethyl)phenol (after acidification)?\n{S('Oc1ccc(C=O)cc1')}",
  ["2", "1", "3", "4"], r"A Grignard reagent is a strong base. The first mole is used up by the acidic phenol OH group and gives methane. Only the second mole adds to the C=O group. With one mole, the aldehyde would be recovered after acidification.",
  num(_need, 2, 1, 3, 4), covers="2021-9")
_ak = dict(prop=4.87, eth=4.76, cl=2.86, cl2=1.29)
q("12-08.9", 1, "Which order of strength of these carboxylic acids is correct?",
  [r"$\ce{CH3CH2COOH} < \ce{CH3COOH} < \ce{ClCH2COOH} < \ce{Cl2CHCOOH}$", r"$\ce{CH3COOH} < \ce{CH3CH2COOH} < \ce{ClCH2COOH} < \ce{Cl2CHCOOH}$",
   r"$\ce{Cl2CHCOOH} < \ce{ClCH2COOH} < \ce{CH3COOH} < \ce{CH3CH2COOH}$", r"$\ce{CH3CH2COOH} < \ce{CH3COOH} < \ce{Cl2CHCOOH} < \ce{ClCH2COOH}$"],
  r"Chlorine withdraws electrons through the σ bonds and stabilises the carboxylate ion; two Cl atoms do this more than one. Alkyl groups release electrons and have the opposite effect, so propanoic acid is slightly weaker than ethanoic acid.",
  ordered({k: -v for k, v in _ak.items()}, "prop eth cl cl2", "eth prop cl cl2", "cl2 cl eth prop", "prop eth cl2 cl"))


def shielding(smiles):
    """(alkyl groups on C=O, carbon atoms attached to those groups)."""
    m = Mol(smiles)
    c, _ = m.carbonyls()[0] if m.carbonyls() else (0, 0)
    return len(m.carbons(c)), sum(len(m.carbons(k)) - 1 for k in m.carbons(c))


_add = {"but": shielding("CC(C)(C)C(=O)C(C)(C)C"), "prop": shielding("CC(C)=O"), "eth": shielding("CC=O"), "meth": (0, 0)}
_add = {k: (-a, -b) for k, (a, b) in _add.items()}
q("12-08.4", 1, "Which order of reactivity towards the addition of HCN is correct?",
  ["Di-tert-butyl ketone < propanone < ethanal < methanal", "Methanal < ethanal < propanone < di-tert-butyl ketone", "Propanone < di-tert-butyl ketone < ethanal < methanal", "Di-tert-butyl ketone < propanone < methanal < ethanal"],
  "The nucleophile attacks the C=O carbon. Alkyl groups get in the way, and they also release electrons and make this carbon less positive. Aldehydes therefore react faster than ketones, and bulky groups slow the reaction most.",
  ordered(_add, "but prop eth meth", "meth eth prop but", "prop but eth meth", "but prop meth eth"))
q("12-08.4", 2, "Which test tells benzaldehyde and ethanal apart?",
  ["Fehling's test", "Tollens' test", "2,4-Dinitrophenylhydrazine test", "Sodium hydrogencarbonate test"],
  "Both are aldehydes: both give a silver mirror with Tollens' reagent and an orange solid with 2,4-DNP. Neither is acidic enough to react with sodium hydrogencarbonate. But Fehling's solution is reduced only by aliphatic aldehydes, so only ethanal gives the red-brown precipitate.",
  "NCERT 12-08.4: Aldehydes are oxidised to corresponding carboxylate anion. Aromatic aldehydes do not respond to this test.")


def acid_alpha_h(smiles):
    m = Mol(smiles)
    c = next(c for c, o in m.pairs("C", "O", 1) if 2 in m.bonds[c].values())
    return sum(m.h(k) for k in m.carbons(c) if not m.atoms[k][1])


_hvz = ("CC(C)(C)C(=O)O", "CC(C)C(=O)O", "CCC(=O)O", "OC(=O)Cc1ccccc1")
q("12-08.9", 1, "Which carboxylic acid does NOT react with bromine and red phosphorus (Hell–Volhard–Zelinsky reaction)?", [S(s) for s in _hvz],
  r"In this reaction a hydrogen on the α-carbon, the one next to COOH, is replaced by a halogen. In 2,2-dimethylpropanoic acid the α-carbon carries three methyl groups and no hydrogen.",
  only(*(acid_alpha_h(s) == 0 for s in _hvz)))

# 9 Amines
def hofmann(smiles):
    """R-CO-NH2 -> R-NH2: the C=O carbon is lost."""
    m = Mol(smiles)
    c, o = next((c, o) for c, o in m.pairs("C", "O", 2))
    n = next(k for k in m.bonds[c] if m.atoms[k][0] == "N")
    r = m.carbons(c)[0]
    m.cut(c, n), m.cut(c, r)
    m.join(r, n)
    return m


def replace_amino(mol, group):
    """Ar-NH2 -> Ar-group, by way of the diazonium salt."""
    n = next(i for i, a in enumerate(mol.atoms) if a[0] == "N" and mol.h(i) == 2)
    r, = mol.bonds[n]
    mol.atoms[n][0] = "C"
    if group == "CN":
        mol.join(n, mol.add("N"), 3)
    return mol


_zz = ("Cc1ccc(C#N)cc1", "Cc1ccc(N)cc1", "Cc1ccc(CC#N)cc1", "Cc1ccc(Br)cc1")
q("12-09.9", 2, r"4-Methylbenzamide is treated with $\ce{Br2}$ and NaOH to give X. X reacts with $\ce{NaNO2}$ and HCl at 273–278 K to give Y. Y is treated with CuCN and KCN. What is the product?", [S(s) for s in _zz],
  r"The Hoffmann bromamide reaction removes the C=O group: X is 4-methylaniline. Y is its diazonium salt. In the Sandmeyer reaction, $\ce{Cu+}$ helps $\ce{CN-}$ to replace $\ce{N2}$: 4-methylbenzonitrile.",
  only(*(Mol(s).parts()[0] in replace_amino(hofmann("Cc1ccc(C(N)=O)cc1"), "CN").parts() for s in _zz)), covers="2022-8")
_pkb = dict(diethyl=3.00, ammonia=4.75, toluidine=8.92, nitro=13.0)
q("12-09.6", 2, r"Which order of p$K_b$ values in water is correct?",
  ["N-Ethylethanamine < ammonia < 4-methylaniline < 4-nitroaniline", "4-Nitroaniline < 4-methylaniline < ammonia < N-ethylethanamine", "Ammonia < N-ethylethanamine < 4-methylaniline < 4-nitroaniline", "N-Ethylethanamine < ammonia < 4-nitroaniline < 4-methylaniline"],
  r"A small p$K_b$ means a strong base. Ethyl groups release electrons, so N-ethylethanamine is a stronger base than ammonia. In anilines the lone pair on N is shared with the ring, which makes them weaker. A methyl group on the ring helps a little; a nitro group pulls the lone pair in further and gives the weakest base.",
  ordered(_pkb, "diethyl ammonia toluidine nitro", "nitro toluidine ammonia diethyl", "ammonia diethyl toluidine nitro", "diethyl ammonia nitro toluidine"), covers="2026-15")
_gab = ("NCc1ccccc1", "Nc1ccccc1", "CNCc1ccccc1", "CN(C)Cc1ccccc1")
q("12-09.4", 2, "Which amine can be prepared by the Gabriel phthalimide synthesis?", [S(s) for s in _gab],
  r"The phthalimide ion replaces a halogen atom by $\text{S}_\text{N}2$, and hydrolysis sets free a primary amine only. Benzylamine is made from benzyl chloride. Aniline cannot be made in this way, because chlorobenzene does not react with the phthalimide ion. The other two are secondary and tertiary amines.",
  "NCERT 12-09.4: Aromatic primary amines cannot be prepared by this method because aryl halides do not undergo nucleophilic substitution")
_nh = lambda s: next(m.h(i) for m in [Mol(s)] for i, a in enumerate(m.atoms) if a[0] == "N")
_c3 = ("CCNC", "CCCN", "CC(C)N", "CN(C)C")
q("12-09.6", 2, r"An amine $\ce{C3H9N}$ reacts with benzenesulphonyl chloride to give a solid that does not dissolve in aqueous KOH. Which amine is it?", [S(s) for s in _c3],
  "A sulphonamide dissolves in alkali only if it still has an H on nitrogen, because this H is acidic. A secondary amine uses up its only N–H, so its sulphonamide is insoluble. Primary amines give soluble products, and tertiary amines do not form sulphonamides.",
  only(*(_nh(s) == 1 for s in _c3)))
_carb = ("Cc1ccc(N)cc1", "CNc1ccccc1", "CN(C)c1ccccc1", "CC(=O)Nc1ccccc1")
q("12-09.6", 1, "Which compound gives a foul-smelling product when it is heated with chloroform and ethanolic KOH?", [S(s) for s in _carb],
  r"This is the carbylamine test, which only primary amines ($\ce{-NH2}$) give. The bad smell is that of the isocyanide, $\ce{R-NC}$. 4-Methylaniline is primary. The others are a secondary amine, a tertiary amine and an amide.",
  only(*(_nh(s) == 2 for s in _carb)))
q("12-09.6", 2, "What is the best way to make 4-nitroaniline from aniline?",
  ["Acetylate the amino group, nitrate the ring and then remove the acetyl group by hydrolysis", "Treat aniline directly with concentrated nitric and sulphuric acids",
   "Treat aniline with nitrous acid at 273 K and then warm the solution", "Change aniline into nitrobenzene and then nitrate it again"],
  "Direct nitration gives tarry oxidation products and much 3-nitroaniline, because the acid turns the amino group into the meta-directing anilinium ion. The acetyl group protects the nitrogen, is still ortho/para-directing, and is easy to remove.",
  "NCERT 12-09.6: with acetic anhydride, the nitration reaction can be controlled and the p-nitro derivative can be obtained as the major product.")
q("12-09.6", 2, r"Why does aniline NOT undergo Friedel–Crafts alkylation with $\ce{CH3Cl}$ and $\ce{AlCl3}$?",
  [r"Its nitrogen atom bonds to $\ce{AlCl3}$ and becomes positively charged, which deactivates the ring", "The amino group withdraws electrons from the ring by resonance",
   r"$\ce{AlCl3}$ oxidises the amino group to a nitro group", "The amino group blocks the ortho and para positions"],
  r"The lone pair on nitrogen reacts with the Lewis acid $\ce{AlCl3}$ and forms a salt. The catalyst is used up, and the positive nitrogen withdraws electrons strongly from the ring. In aniline itself the amino group activates the ring.",
  "NCERT 12-09.6: Lewis acid, which is used as a catalyst. Due to this, nitrogen of aniline acquires positive charge")
_azo = ("Oc1ccc(N=Nc2ccccc2)cc1", "Oc1cccc(N=Nc2ccccc2)c1", "Oc1ccc(cc1)-c1ccccc1", "O(c1ccccc1)c1ccccc1")
q("12-09.9", 1, "Benzenediazonium chloride is added to a cold alkaline solution of phenol, and an orange dye is formed. What is its structure?", [S(s) for s in _azo],
  "This is a coupling reaction. The diazonium ion is a weak electrophile and attacks the activated phenol ring, mainly at the para position. Both nitrogen atoms stay in the product: 4-hydroxyazobenzene. The long conjugated system makes it coloured.",
  "NCERT 12-09.9: reacts with phenol in which the phenol molecule at its para position is coupled with the diazonium salt to form p-hydroxyazobenzene")
q("12-09.5", 1, r"Which order of boiling points is correct for these isomers of $\ce{C3H9N}$?",
  ["N,N-Dimethylmethanamine < N-methylethanamine < propan-1-amine", "Propan-1-amine < N-methylethanamine < N,N-dimethylmethanamine", "N-Methylethanamine < propan-1-amine < N,N-dimethylmethanamine", "N,N-Dimethylmethanamine < propan-1-amine < N-methylethanamine"],
  "Hydrogen bonds between amine molecules need an H on nitrogen. A primary amine has two such atoms, a secondary amine one and a tertiary amine none. More hydrogen bonding means a higher boiling point.",
  ordered(dict(prim=_nh("CCCN"), sec=_nh("CCNC"), tert=_nh("CN(C)C")), "tert sec prim", "prim sec tert", "sec prim tert", "tert prim sec"))
_prim = {str(Mol("N" + a).parts()) for a in _alkyl[4]}
q("12-09.2", 2, r"How many structural isomers of $\ce{C4H11N}$ are primary amines?",
  ["4", "2", "3", "8"], r"A primary amine is $\ce{R-NH2}$, so count the butyl groups: butyl, butan-2-yl (sec-butyl), 2-methylpropyl (isobutyl) and tert-butyl. There are eight amines with this formula altogether; three are secondary and one is tertiary.",
  num(len(_prim), 4, 2, 3, 8))
_tri = ("Brc1cc(Br)cc(Br)c1", "Nc1c(Br)cc(Br)cc1Br", "Brc1ccc(Br)c(Br)c1", "Brc1ccccc1")


def deaminate(smiles):
    """Ar-NH2 -> Ar-H, by way of the diazonium salt and H3PO2."""
    m = Mol(smiles)
    n = next(i for i, a in enumerate(m.atoms) if a[0] == "N")
    m.cut(n, next(iter(m.bonds[n])))
    return m


q("12-09.9", 2, r"Aniline is treated with excess bromine water. The product is treated with $\ce{NaNO2}$ and HCl at 273–278 K and then with $\ce{H3PO2}$ and water. What is the final product?", [S(s) for s in _tri],
  r"Bromine water gives 2,4,6-tribromoaniline. The amino group is changed into a diazonium group, and $\ce{H3PO2}$ replaces this by H. The result is 1,3,5-tribromobenzene, which cannot be made directly from benzene, because Br directs to ortho and para.",
  only(*(Mol(s).parts()[0] in deaminate("Nc1c(Br)cc(Br)cc1Br").parts() for s in _tri)))

# 10 Biomolecules
q("12-10.1", 2, "How are the two monosaccharide units joined in lactose (milk sugar)?",
  ["C1 of β-D-galactose is linked to C4 of β-D-glucose", "C1 of α-D-glucose is linked to C2 of β-D-fructose", "C1 of α-D-glucose is linked to C4 of α-D-glucose", "C1 of β-D-galactose is linked to C1 of β-D-glucose"],
  "Lactose is made of galactose and glucose with a β-1,4 link. C1 of the glucose unit stays free, so lactose is a reducing sugar. In sucrose, C1 of glucose is linked to C2 of fructose. In maltose, C1 of one glucose unit is linked to C4 of another.",
  "NCERT 12-10.1: The linkage is between C1 of galactose and C4 of glucose. Free aldehyde group may be produced", covers="2020-4")
q("12-10.1", 2, "Which statement about the two components of starch is correct?",
  ["Amylose is a linear chain, and amylopectin is branched through C1–C6 links", "Amylose is branched through C1–C6 links, and amylopectin is a linear chain",
   "Both are linear chains, but only amylose is made of glucose", "Amylopectin is a linear chain made of β-D-glucose"],
  "Both are polymers of α-D-glucose. In amylose every unit is linked to two neighbours through C1 and C4, which gives an unbranched chain. In amylopectin some units have a third link, through C6, and a branch starts there.",
  "NCERT 12-10.1: units in which chain is formed by C1–C4 glycosidic linkage whereas branching occurs by C1–C6 glycosidic linkage", covers="2021-3")
q("12-10.5", 2, "DNA and RNA are hydrolysed completely. Which two compounds are obtained from DNA but not from RNA?",
  ["Thymine and 2-deoxyribose", "Uracil and ribose", "Cytosine and 2-deoxyribose", "Thymine and phosphoric acid"],
  "DNA contains 2-deoxyribose and the bases A, G, C and T. RNA contains ribose and the bases A, G, C and U. Cytosine and phosphoric acid are obtained from both.",
  "NCERT 12-10.5: and thymine (T). RNA also contains four bases, the first three bases are same as in DNA but the fourth one is uracil (U).", covers="2023-9")
q("12-10.1", 1, "What is the difference between α-D-(+)-glucopyranose and β-D-(+)-glucopyranose?",
  ["The position of the OH group at C1", "The position of the OH group at C5", "The number of atoms in the ring", "They are mirror images of each other"],
  "When the chain closes into a ring, the C=O carbon (C1) becomes a new chiral centre, and its OH group can point either way. All the other centres are the same, so the two forms are anomers and not mirror images. In the usual Haworth formula the OH at C1 is below the ring in the α form and above it in the β form.",
  "NCERT 12-10.1: The two cyclic hemiacetal forms of glucose differ only in the configuration of the hydroxyl group at C1, called anomeric carbon", covers="2024-10")
_size = lambda a, b: abs(a - b) + 2  # ring atoms: the carbons from a to b, and one oxygen
q("12-10.1", 2, "Fructose is a ketohexose with its C=O group at C2. Which OH group adds to the C=O group when fructose forms a five-membered (furanose) ring?",
  ["The OH at C5", "The OH at C6", "The OH at C4", "The OH at C1"],
  "A furanose ring has four carbon atoms and one oxygen. Starting from C2, the carbon atoms are C2, C3, C4 and C5, so the ring is closed by the oxygen on C5. The OH at C6 would give a six-membered ring.",
  only(*(_size(n, 2) == 5 for n in (5, 6, 4, 1))))
q("12-10.1", 2, "Which fact shows that glucose does not have a free CHO group in its cyclic form?",
  ["Its pentaacetate does not react with hydroxylamine", "It is oxidised to gluconic acid by bromine water", "It gives n-hexane when heated with HI for a long time", "It forms a pentaacetate with acetic anhydride"],
  "Hydroxylamine reacts with a free C=O group to form an oxime. In glucose pentaacetate the ring cannot open, and there is no reaction. Bromine water shows that a CHO group is available in the open-chain form, HI shows the straight chain of six carbon atoms, and the pentaacetate shows five OH groups.",
  "NCERT 12-10.1: The pentaacetate of glucose does not react with hydroxylamine indicating the absence of free —CHO group.")
q("12-10.1", 2, r"The specific rotations of D-(+)-glucose and D-(−)-fructose are +52.5° and −92.4°. What is the specific rotation of the mixture obtained by complete hydrolysis of sucrose?",
  ["−20.0°", "−39.9°", "+20.0°", "+66.5°"],
  r"Hydrolysis gives equal masses of the two sugars, so the rotation is the average: $\dfrac{52.5-92.4}{2}=-20.0°$. Sucrose itself is dextrorotatory (+66.5°). As the sign changes, the mixture is called invert sugar.".replace("20.0°$", r"20.0^\circ$"),
  num((180 * 52.5 - 180 * 92.4) / 360, -20.0, -39.9, 20.0, 66.5, tol=0.003))
q("12-10.2", 2, "How many different tripeptides can be made from one molecule each of glycine, alanine and valine?",
  ["6", "3", "9", "27"], r"A peptide chain has two different ends ($\ce{NH2}$ and COOH), so the order matters: Gly-Ala-Val is not the same as Val-Ala-Gly. The number of orders is $3\times2\times1=6$.",
  num(len(set(permutations(("Gly", "Ala", "Val")))), 6, 3, 9, 27))


def glycine_charge(ph, acid=2.34, ammonium=9.60):
    """Charges of (N end, COOH end) of the main species."""
    return (1 if ph < ammonium else 0, 0 if ph < acid else -1)


q("12-10.2", 2, "What is the main form of glycine in a strongly acidic solution (pH 1)?",
  [r"$\ce{H3N+-CH2-COOH}$", r"$\ce{H3N+-CH2-COO-}$", r"$\ce{H2N-CH2-COO-}$", r"$\ce{H2N-CH2-COOH}$"],
  r"In neutral solution glycine is a zwitter ion, $\ce{H3N+-CH2-COO-}$. In strong acid the $\ce{COO-}$ group takes up a proton, and the ion that is left has a positive charge. In strong alkali the $\ce{NH3+}$ group loses a proton instead.",
  only(*(glycine_charge(1) == c for c in ((1, 0), (1, -1), (0, -1), (0, 0)))))
_aa = ("NCC(=O)O", "CC(N)C(=O)O", "OCC(N)C(=O)O", "CC(C)C(N)C(=O)O")
q("12-10.2", 1, "Which amino acid is optically inactive?", [S(s) for s in _aa],
  r"In an α-amino acid the α-carbon carries $\ce{NH2}$, COOH, H and a side group. In glycine the side group is also H, so there are no four different groups. Alanine, serine and valine each have a chiral α-carbon.",
  only(*(not Mol(s).centres() for s in _aa)))
q("12-10.2", 1, "An egg is boiled and its white becomes solid. Which level of structure of the protein is NOT destroyed?",
  ["Primary structure", "Secondary structure", "Tertiary structure", "The folded, globular shape"],
  "Heat breaks the weak forces, such as hydrogen bonds, that hold the helices and folds together. This is denaturation. The strong covalent peptide bonds stay, so the order of the amino acids (primary structure) does not change.",
  "NCERT 12-10.2: protein. During denaturation secondary and tertiary structures are destroyed but primary structure remains intact.")
q("12-10.4", 1, "Which vitamin must be supplied regularly in the diet because the body cannot store it?",
  ["Vitamin C", "Vitamin A", "Vitamin D", "Vitamin K"],
  "Vitamin C dissolves in water and is soon lost in the urine. Vitamins A, D, E and K dissolve in fat and are stored in the liver and in fatty tissue.",
  "NCERT 12-10.4: Water soluble vitamins must be supplied regularly in diet because they are readily excreted in urine")
_dna = {"A": 22, "T": 22}
q("12-10.5", 1, "In a sample of double-stranded DNA, 22% of the bases are adenine. What percentage are cytosine?",
  ["28%", "22%", "56%", "39%"], "Adenine always pairs with thymine, so 22% are thymine too. The other 56% are guanine and cytosine in equal amounts: 28% each.",
  num((100 - sum(_dna.values())) / 2, 28, 22, 56, 39))


bank.load_more("chemistry")

if __name__ == "__main__":
    sys.exit(bank.main())
