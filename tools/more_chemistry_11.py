"""More Chemistry questions, Class 11: at least 3 for every topic. Rules: tools/question_bank.py."""
import re
from collections import Counter
from itertools import permutations
from math import cos, exp, gcd, isclose, log, log10, radians, sqrt

from question_bank import num, only

R = 8.314
WEIGHT = dict(H=1, C=12, N=14, O=16, F=19, Na=23, Mg=24, Al=27, S=32, Cl=35.5, K=39, Ca=40, Fe=56, Cu=63.5, Hg=201, Sn=119)
NOBLE = (0, 2, 10, 18, 36, 54, 86, 118)


def parse(formula):
    formula = re.sub(r"\(([A-Za-z0-9]+)\)(\d+)", lambda m: m[1] * int(m[2]), formula)
    count = Counter()
    for sym, n in re.findall(r"([A-Z][a-z]?)(\d*)", formula):
        count[sym] += int(n or 1)
    return count


def mass(formula):
    return sum(WEIGHT[s] * n for s, n in parse(formula).items())


def ox(formula, atom, charge=0, **known):
    """Oxidation number of one element from the charge balance."""
    known = {"H": 1, "O": -2, "Cl": -1, "Na": 1, **known}
    count = parse(formula)
    return (charge - sum(known[s] * n for s, n in count.items() if s != atom)) / count[atom]


def aufbau(z):
    """[(n, l, electrons), ...] in order of filling (n + l rule)."""
    shells = []
    for n, l in sorted(((n, l) for n in range(1, 10) for l in range(min(n, 4))), key=lambda s: (sum(s), s[0])):
        if z <= 0:
            break
        shells.append((n, l, min(z, 4 * l + 2)))
        z -= 4 * l + 2
    return shells


def group(z):
    """Group 1-18, by counting back from the noble gas that ends the period (not for f-block elements)."""
    start, end = next((a, b) for a, b in zip(NOBLE, NOBLE[1:]) if a < z <= b)
    return z - start if z - start <= 2 else 18 - (end - z)


def solve(f, lo, hi):
    """Root of an increasing or decreasing function by bisection."""
    up = f(hi) > f(lo)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if (f(mid) > 0) == up else (mid, hi)
    return lo


def ph(ka, acid, base):
    """Exact pH of a weak acid (mol/L) with its sodium salt (mol/L), from the charge balance."""
    return solve(lambda p: 10 ** -p + base - 1e-14 / 10 ** -p - (acid + base) * ka / (ka + 10 ** -p), 0, 14)


def ordered(data, *claims):
    """only() for claimed orders, each a string of names from smallest to largest."""
    return only(*(c.split() == sorted(c.split(), key=data.get) for c in claims))


S = lambda smiles: f"[[smiles:{smiles}]]"


class Mol:
    """A small molecule graph from SMILES, with implicit hydrogens. Lower-case atoms are aromatic."""
    VALENCE = {"C": 4, "N": 3, "O": 2, "S": 2, "Cl": 1, "Br": 1, "I": 1}

    def __init__(self, smiles):
        self.atoms, self.bonds = [], []
        last, order, stack, rings = None, 0, [], {}
        for t in re.findall(r"Cl|Br|[BCNOSIcnos]|[=#()]|\d", smiles):
            if t in "=#":
                order = "?-=#".index(t)
            elif t == "(":
                stack.append(last)
            elif t == ")":
                last = stack.pop()
            elif t.isdigit():
                if t in rings:
                    j, o = rings.pop(t)
                    self.join(last, j, order or o)
                else:
                    rings[t] = last, order
                order = 0
            else:
                self.atoms.append(t)
                self.bonds.append({})
                if last is not None:
                    self.join(last, len(self.atoms) - 1, order)
                last, order = len(self.atoms) - 1, 0

    def join(self, i, j, order=0):
        order = order or (1.5 if self.atoms[i].islower() and self.atoms[j].islower() else 1)
        self.bonds[i][j] = self.bonds[j][i] = order

    def h(self, i):
        return int(self.VALENCE[self.atoms[i].capitalize()] - sum(self.bonds[i].values()))

    def formula(self):
        count = Counter(a.capitalize() for a in self.atoms)
        count["H"] += sum(map(self.h, range(len(self.atoms))))
        return count

    def hybrid(self, i):
        return {2: "sp", 3: "sp2", 4: "sp3"}[len(self.bonds[i]) + self.h(i)]

    def key(self):
        """The same for two SMILES of the same constitution."""
        label = {i: (a, self.h(i)) for i, a in enumerate(self.atoms)}
        for _ in range(12):
            label = {i: hash((label[i], tuple(sorted((label[j], o) for j, o in self.bonds[i].items())))) for i in label}
        return sorted(label.values())

    def rings(self):
        return sum(map(len, self.bonds)) // 2 - len(self.atoms) + 1

    def reach(self, start, skip=()):
        seen, todo = set(), [start]
        while todo:
            i = todo.pop()
            if i not in seen:
                seen.add(i)
                todo += [j for j in self.bonds[i] if {i, j} != set(skip)]
        return seen

    def in_ring(self, i, j):
        """The bond i-j is part of a ring: the two atoms stay connected without it."""
        return j in self.reach(i, (i, j))

    def ring_atoms(self):
        return {i for i, b in enumerate(self.bonds) for j in b if self.in_ring(i, j)}

    def pi(self):
        return sum(o - 1 for b in self.bonds for o in b.values()) / 2


def saturated(smiles):
    return Mol(smiles).pi() == 0


def aromatic(smiles):
    """One ring, conjugated all round, with 4n + 2 pi electrons (a ring O or N without a double bond gives 2)."""
    m = Mol(smiles)
    if any(a.islower() for a in m.atoms):
        return True
    ring, electrons = m.ring_atoms(), 0
    for i in ring:
        double = any(o == 2 for j, o in m.bonds[i].items() if j in ring)
        if not double and m.atoms[i] == "C":
            return False
        electrons += 1 if double else 2
    return bool(ring) and electrons % 4 == 2


def add(q):
    # ------------------------------------------------------------ 1 Some Basic Concepts of Chemistry
    q("11-01.2", 1, "A clear liquid has the same composition in every part. When it is distilled, it separates into two liquids with different boiling points, and no chemical reaction takes place. What is the original liquid?",
      ["A homogeneous mixture", "A heterogeneous mixture", "A compound", "An element"],
      "The same composition throughout means homogeneous. Distillation is a physical method, and it separates the parts of a mixture. A compound can be split into simpler substances only by a chemical change, and an element cannot be split by either.",
      "NCERT 11-01.2: be separated by using physical methods")
    made_of = {"Ozone": ["O3"], "dry ice": ["CO2"], "air": ["N2", "O2"], "Carbon monoxide": ["CO"], "ozone": ["O3"], "sea water": ["H2O", "NaCl"],
               "Diamond": ["C"], "glucose": ["C6H12O6"], "Brass": ["Cu", "Zn"], "water": ["H2O"], "sugar solution": ["H2O", "C12H22O11"]}
    kind = lambda name: "mixture" if len(made_of[name]) > 1 else "element" if len(parse(made_of[name][0])) == 1 else "compound"
    lists = ("Ozone, dry ice, air", "Carbon monoxide, ozone, sea water", "Diamond, air, glucose", "Brass, water, sugar solution")
    q("11-01.2", 1, "Which list names an element, a compound and a homogeneous mixture, in that order? (Assume that the air is clean.)",
      list(lists),
      r"Ozone, $\ce{O3}$, contains only oxygen atoms, so it is an element although its particles are molecules. Dry ice is solid $\ce{CO2}$, a compound. Air is a uniform mixture of gases. Carbon monoxide is a compound, and brass is a mixture (an alloy).",
      only(*([kind(n) for n in text.split(", ")] == ["element", "compound", "mixture"] for text in lists)))
    reacted = min(20, 75 / 3)
    q("11-01.5", 2, r"20 mL of nitrogen and 75 mL of hydrogen react as completely as possible to form ammonia gas. All volumes are measured at the same temperature and pressure. What is the total volume of gas at the end?",
      ["55 mL", "40 mL", "95 mL", "50 mL"],
      r"By Gay Lussac's law the volumes react in the ratio of the equation $\ce{N2 + 3H2 -> 2NH3}$. 20 mL of $\ce{N2}$ uses 60 mL of $\ce{H2}$ and gives 40 mL of $\ce{NH3}$. 15 mL of $\ce{H2}$ is left over. Total: $40+15=55$ mL.",
      num((20 - reacted) + (75 - 3 * reacted) + 2 * reacted, 55, 40, 95, 50))
    left = lambda oxide, metal, oxygen: isclose(oxide + metal + oxygen, 14) and isclose(oxide * 6 / 10 + metal, 9) and min(metal, oxygen) == 0
    q("11-01.5", 2, "6.0 g of magnesium burns completely and gives 10.0 g of magnesium oxide. In another experiment, 9.0 g of magnesium is heated with 5.0 g of oxygen in a closed vessel until the reaction stops. What does the vessel contain at the end?",
      ["12.5 g of magnesium oxide and 1.5 g of magnesium", "14.0 g of magnesium oxide only", "12.5 g of magnesium oxide and 1.5 g of oxygen", "10.0 g of magnesium oxide and 4.0 g of magnesium"],
      "The first experiment shows that 6.0 g of magnesium combines with 4.0 g of oxygen. The oxide always has this ratio of masses, 3 : 2 (law of definite proportions). So 5.0 g of oxygen takes 7.5 g of magnesium and makes 12.5 g of oxide, and 1.5 g of magnesium is left. The total is still 14.0 g (conservation of mass).",
      only(left(12.5, 1.5, 0), left(14, 0, 0), left(12.5, 0, 1.5), left(10, 4, 0) and 4 / 5 == 1))
    q("11-01.6", 1, "Which later discovery does NOT agree with a statement of Dalton's atomic theory?",
      ["Some chlorine atoms are heavier than others", "Carbon forms two different oxides", "The mass of a sealed flask does not change during a reaction", "Pure water from any source contains 11.1% hydrogen by mass"],
      "Dalton said that all atoms of an element are identical, including their mass. Isotopes such as chlorine-35 and chlorine-37 show that this is not so. The other three facts are laws of chemical combination, and Dalton's theory explains them well.",
      "NCERT 11-01.6: properties, including identical mass. Atoms")
    q("11-01.6", 2, "Dalton's theory, as he first gave it, could explain most of the laws of chemical combination. Which one could it not explain?",
      ["The law of gaseous volumes", "The law of conservation of mass", "The law of definite proportions", "The law of multiple proportions"],
      "The other three laws follow directly if atoms are never created or destroyed and combine in fixed whole-number ratios. To explain why 1 volume of oxygen gives 2 volumes of steam, one must accept that an oxygen molecule can split into two atoms. Dalton did not believe that atoms of the same kind could join together.",
      "NCERT 11-01.6: not explain the laws of gaseous volumes. It")
    q("11-01.6", 2, "In water, 1.0 g of hydrogen is combined with 8.0 g of oxygen. Dalton assumed that a particle of water contains one atom of each element. What atomic mass of oxygen (with H = 1) follows from his assumption?",
      ["8", "16", "4", "32"],
      r"If the numbers of atoms are equal, the ratio of the masses of the atoms is the same as the ratio of the total masses, $8:1$. This gives 8. The correct formula $\ce{H2O}$ has two H atoms for each O atom, and so the oxygen atom has 16 times the mass of a hydrogen atom.",
      num(solve(lambda m: 1.0 / 1 - 8.0 / m, 0.1, 100), 8, 16, 4, 32))
    new_scale = 24 / 12
    q("11-01.7", 2, r"Suppose chemists had chosen to give the carbon-12 atom a mass of exactly 24 units instead of 12. What would the molecular mass of water be on this scale, and what would happen to the real mass (in grams) of one water molecule?",
      ["36, and the real mass would be the same as now", "18, and the real mass would be the same as now", "36, and the real mass would be twice as large", "9, and the real mass would be half as large"],
      "Atomic masses are relative: they compare an atom with carbon-12. If the number for carbon is doubled, the numbers for all other atoms and molecules are doubled as well, so water is 36. The choice of a scale does not change the molecule itself.",
      only(*(value == 18 * new_scale and factor == 1 for value, factor in ((36, 1), (18, 1), (36, 2), (9, 0.5)))))
    pairs = Counter(a + b for a in (79, 81) for b in (79, 81))
    q("11-01.7", 2, r"Assume that natural bromine is an equal mixture of $\ce{^{79}Br}$ and $\ce{^{81}Br}$. What fraction of the $\ce{Br2}$ molecules has a molecular mass of 160 u?",
      [r"$\dfrac12$", r"$\dfrac13$", r"$\dfrac14$", r"$1$"],
      r"A mass of 160 u needs one atom of each kind. Each atom of the molecule is equally likely to be 79 or 81, so there are four equal cases: 79+79, 79+81, 81+79 and 81+81. Two of the four give 160, which is $\frac12$. (158 and 162 have $\frac14$ each.) The average molecular mass is 160 u, but half of the molecules do not have this mass.",
      num(pairs[160] / sum(pairs.values()), 1 / 2, 1 / 3, 1 / 4, 1))
    q("11-01.8", 2, r"How many oxygen atoms are there in 2.46 g of $\ce{MgSO4.7H2O}$? (Mg = 24, S = 32, O = 16, H = 1, $N_A=6.02\times10^{23}\ \text{mol}^{-1}$)",
      [r"$6.6\times10^{22}$", r"$4.2\times10^{22}$", r"$2.4\times10^{22}$", r"$6.0\times10^{21}$"],
      r"The molar mass is $120+7\times18=246\ \text{g mol}^{-1}$, so 2.46 g is 0.0100 mol. Each formula unit has $4+7=11$ oxygen atoms. $0.0100\times11\times6.02\times10^{23}=6.6\times10^{22}$. Do not forget the oxygen of the sulphate or that of the water.",
      num(2.46 * parse("MgSO4" + "H2O" * 7)["O"] / mass("MgSO4" + "H2O" * 7) * 6.02e23, 6.6e22, 4.2e22, 2.4e22, 6.0e21, tol=0.01))
    share = lambda f, e: WEIGHT[e] * parse(f)[e] / mass(f) * 100
    formulas = ("C3H6O3", "CH2O", "C2H4O2", "C6H12O6")
    q("11-01.9", 2, "A compound contains 40.0% carbon, 6.7% hydrogen and 53.3% oxygen by mass. 0.50 mol of it has a mass of 45 g. What is its molecular formula? (C = 12, H = 1, O = 16)",
      [rf"$\ce{{{f}}}$" for f in formulas],
      r"In 100 g there are $\frac{40.0}{12}=3.33$ mol of C, 6.7 mol of H and $\frac{53.3}{16}=3.33$ mol of O, so the empirical formula is $\ce{CH2O}$ (30 g). The molar mass is $\frac{45}{0.50}=90\ \text{g mol}^{-1}$, which is three times as much: $\ce{C3H6O3}$.",
      only(*(isclose(mass(f) * 0.5, 45) and isclose(share(f, "C"), 40, abs_tol=.1) and isclose(share(f, "O"), 53.3, abs_tol=.1) for f in formulas)))

    # ------------------------------------------------------------ 2 Structure of Atom
    q("11-02.1", 2, r"In an oil-drop experiment, the charges on three drops are $-4.8\times10^{-19}$ C, $-8.0\times10^{-19}$ C and $-11.2\times10^{-19}$ C. What is the largest value of the basic unit of charge that fits all three results?",
      [r"$1.6\times10^{-19}$ C", r"$3.2\times10^{-19}$ C", r"$4.8\times10^{-19}$ C", r"$0.8\times10^{-19}$ C"],
      r"The charge on every drop must be a whole number of units. With $1.6\times10^{-19}$ C the drops have 3, 5 and 7 units. The value $3.2\times10^{-19}$ C is the difference between the drops, but it would give 1.5, 2.5 and 3.5 units. $0.8\times10^{-19}$ C also fits, but it is not the largest.",
      num(gcd(48, 80, 112) / 10, 1.6, 3.2, 4.8, 0.8))
    q("11-02.1", 2, "The hydrogen in a discharge tube is replaced by neon. Which measured quantity changes?",
      ["The charge-to-mass ratio of the positive (canal) rays", "The charge-to-mass ratio of the cathode rays", "The charge on one cathode ray particle", "The direction in which an electric field bends cathode rays"],
      "Cathode rays are electrons, and electrons are the same in every element. The positive rays are what is left of the gas atoms after they lose electrons. A neon ion is much heavier than a hydrogen ion, so its charge-to-mass ratio is smaller.",
      "NCERT 11-02.1: depends on the gas from which these")
    bend = {"electron": -1 / 9.11e-31, "proton": 1 / 1.673e-27}
    more = abs(bend["electron"]) > abs(bend["proton"])
    opposite = bend["electron"] * bend["proton"] < 0
    q("11-02.1", 1, "An electron and a proton enter the space between two charged plates with the same velocity. How do their deflections compare?",
      ["The electron is deflected much more, and in the opposite direction", "The electron is deflected much more, and in the same direction",
       "The proton is deflected much more, and in the opposite direction", "Both are deflected equally, but in opposite directions"],
      "The charges are equal in size and opposite in sign, so the forces are equal and opposite. But the electron is about 1840 times lighter, so the same force moves it aside much more. A lighter particle is deflected more.",
      only(more and opposite, more and not opposite, not more and opposite, isclose(*map(abs, bend.values()))))
    q("11-02.2", 2, "In the gold foil experiment, about 1 alpha particle in 20 000 bounced back. Why does Thomson's model of the atom fail to explain this?",
      ["Its positive charge is spread out, so it cannot push a fast alpha particle back", "Its electrons are too heavy to be pushed aside by an alpha particle",
       "It has so much empty space that an alpha particle would never be deflected", "It gives the atom an overall charge, which attracts alpha particles"],
      "To turn round a fast, heavy alpha particle there must be a very strong repulsion. This is possible only if all the positive charge, and nearly all the mass, sits in a very small volume: the nucleus. In Thomson's model the charge is thinly spread over the whole atom.",
      "NCERT 11-02.2: is not spread throughout the atom as")
    z, a = 18 - 2, 18 - 2 + 18
    nuclides = ((34, 17), (32, 16), (36, 18), (35, 17))
    q("11-02.2", 2, r"An ion $\ce{X^2-}$ has 18 electrons and 18 neutrons. Which atom is an isobar of X?",
      [r"$\ce{^{34}_{17}Cl}$", r"$\ce{^{32}_{16}S}$", r"$\ce{^{36}_{18}Ar}$", r"$\ce{^{35}_{17}Cl}$"],
      r"The ion has 2 extra electrons, so X has 16 protons, and its mass number is $16+18=34$. An isobar has the same mass number but a different atomic number: $\ce{^{34}_{17}Cl}$. $\ce{^{32}_{16}S}$ is an isotope of X. $\ce{^{36}Ar}$ has the same number of neutrons and of electrons as the ion, but not the same mass number.",
      only(*(mass_no == a and number != z for mass_no, number in nuclides)))
    q("11-02.2", 2, "According to classical physics, what should happen to an electron that moves in a circular orbit as in Rutherford's model?",
      ["It loses energy as radiation and spirals into the nucleus", "It keeps its energy, because its speed is constant", "It moves away from the nucleus, because it gains energy", "It gives out light of a few fixed wavelengths only"],
      "A particle in a circular orbit changes direction all the time, so it is accelerated even if its speed is constant. An accelerated charge must radiate. The electron would lose energy steadily and fall into the nucleus in about $10^{-8}$ s. Real atoms are stable, so the model needed Bohr's correction.",
      "NCERT 11-02.2: to spiral into the nucleus. But this does")
    photo = lambda power, nu, w: (power / nu, nu - w)  # photons per second, kinetic energy (h = 1)
    before, after = photo(1, 3, 2), photo(2, 3, 2)
    change = (after[0] / before[0], after[1] / before[1])
    q("11-02.3", 1, "Light of a fixed frequency, above the threshold, falls on a metal. The brightness (intensity) of the light is doubled. What happens to the ejected electrons?",
      ["Twice as many are ejected per second, with the same maximum kinetic energy", "The same number are ejected per second, with twice the maximum kinetic energy",
       "Twice as many are ejected per second, with twice the maximum kinetic energy", "The same number are ejected per second, with the same maximum kinetic energy"],
      r"Brighter light of the same frequency has more photons, but each photon has the same energy $h\nu$. One photon ejects one electron, so the number doubles. The kinetic energy $h\nu-h\nu_0$ depends only on the frequency.",
      only(*(change == c for c in ((2, 1), (1, 2), (2, 2), (1, 1)))))
    line = lambda n1, n2: 1 / (109677 * (1 / n1 ** 2 - 1 / n2 ** 2)) * 1e7  # nm
    q("11-02.3", 2, r"The lines in the spectrum of hydrogen follow $\bar\nu=109677\left(\dfrac1{n_1^2}-\dfrac1{n_2^2}\right)\ \text{cm}^{-1}$. The line with the longest wavelength in the Balmer series ($n_1=2$) is at 656 nm. Where is the line with the longest wavelength in the Lyman series ($n_1=1$)?",
      ["122 nm", "91 nm", "365 nm", "486 nm"],
      r"The longest wavelength means the smallest difference, so $n_2=n_1+1$. For Balmer the bracket is $\frac14-\frac19=\frac5{36}$. For Lyman it is $1-\frac14=\frac34$. $\lambda=656\times\dfrac{5/36}{3/4}=122$ nm. The value 91 nm is the shortest wavelength of the Lyman series ($n_2=\infty$).",
      num(line(1, 2), 122, 91, 365, 486, tol=0.005))
    q("11-02.5", 2, "Which part of Bohr's model of the hydrogen atom is in conflict with Heisenberg's uncertainty principle?",
      ["The electron moves in an orbit with an exact radius and an exact speed", "The electron can have only certain values of energy",
       "Light is given out when the electron drops to a lower energy level", "The electron is held by the attraction of the positive nucleus"],
      "A path means that the position and the velocity are both known exactly at every moment. The uncertainty principle says that this is impossible for a particle as light as an electron. The other three ideas are kept in quantum mechanics, where the orbit is replaced by an orbital.",
      "NCERT 11-02.5: rules out existence of definite paths or")

    # ------------------------------------------------------------ 3 Classification of Elements
    q("11-03.2", 1, "Sulphur (atomic weight 32), selenium and tellurium (atomic weight 128) form one of Dobereiner's triads. What atomic weight does the law of triads predict for selenium?",
      ["80", "64", "96", "160"],
      r"In a triad the middle element has an atomic weight about half-way between the other two: $\dfrac{32+128}{2}=80$. The measured value is 79. The rule worked for only a few sets of elements, so it was not taken seriously at the time.",
      num(solve(lambda x: (x - 32) - (128 - x), 32, 128), 80, 64, 96, 160))
    q("11-03.2", 2, "Mendeleev knew that the atomic weight of tellurium (128) is a little greater than that of iodine (127). How did he place the two elements, and why?",
      ["Tellurium first, because iodine is similar to chlorine and bromine", "Iodine first, because his table followed atomic weights without exception",
       "Tellurium first, because he knew that it has the lower atomic number", "Both in the same group, because their atomic weights are almost equal"],
      "Mendeleev used the order of atomic weights as a rule, but he put similar properties first. Iodine clearly belongs with the halogens, so it had to follow tellurium. He thought that the atomic weights might have been measured wrongly. Atomic numbers were not known until much later.",
      "NCERT 11-03.2: in Group VII along with fluorine, chlorine,")
    q("11-03.2", 2, "Mendeleev left a gap under silicon for an unknown element E, which he called eka-silicon. Which formulas did he predict for its oxide and chloride?",
      [r"$\ce{EO2}$ and $\ce{ECl4}$", r"$\ce{E2O3}$ and $\ce{ECl3}$", r"$\ce{EO2}$ and $\ce{ECl2}$", r"$\ce{E2O5}$ and $\ce{ECl5}$"],
      r"Elements of one group form compounds with the same type of formula. Silicon forms $\ce{SiO2}$ and $\ce{SiCl4}$, so E should form $\ce{EO2}$ and $\ce{ECl4}$. Germanium was found later and fits. $\ce{E2O3}$ and $\ce{ECl3}$ were the predictions for eka-aluminium (gallium).",
      "NCERT 11-03.2: Formula of chloride E Cl3 GaCl3 ECl4 GeCl4")
    q("11-03.3", 2, r"Moseley found that $\sqrt\nu=a(Z-b)$ for the characteristic X-rays of the elements, where $\nu$ is the frequency and $a$ and $b$ are constants. If $b=1$, how many times larger is $\nu$ for gallium ($Z=31$) than for scandium ($Z=21$)?",
      ["2.25", "1.50", "2.18", "1.22"],
      r"$\dfrac{\sqrt{\nu_1}}{\sqrt{\nu_2}}=\dfrac{31-1}{21-1}=1.5$, so $\dfrac{\nu_1}{\nu_2}=1.5^2=2.25$. The straight line of $\sqrt\nu$ against $Z$ (and not against atomic mass) showed that the atomic number is the more basic property.",
      num(solve(lambda v: sqrt(v) - 30, 1, 5000) / solve(lambda v: sqrt(v) - 20, 1, 5000), 2.25, 1.5, 2.18, 1.22))
    q("11-03.3", 1, "Argon (atomic mass 39.9) comes before potassium (atomic mass 39.1) in the periodic table. Why is this correct according to the modern periodic law?",
      ["Argon has fewer protons in its nucleus than potassium", "Argon has fewer neutrons in its nucleus than potassium", "Gases are placed before metals in every period", "The two atomic masses were measured wrongly"],
      "The modern law arranges elements by atomic number, not by atomic mass: Ar is 18 and K is 19. The masses are correct. Argon is heavier because its most common isotope has 22 neutrons, while potassium has mostly 20.",
      "NCERT 11-03.3: is a more fundamental property of an element")
    q("11-03.3", 2, "The seven periods contain 2, 8, 8, 18, 18, 32 and 32 elements. Which atomic number belongs to the element directly below tin ($Z=50$) in the same group?",
      ["82", "68", "100", "114"],
      "Tin is in the fifth period. The noble gas that ends this period has $Z=54$, so tin is 4 places before it. The sixth period ends at $54+32=86$, and 4 places before that is 82 (lead). Adding 18 is wrong here, because the sixth period also contains the 14 lanthanoids. 114 is two places down.",
      only(*(group(n) == group(50) and 54 < n <= 86 for n in (82, 68, 100, 114))))
    sixth = " ".join(f"{n}{'spdf'[l]}" for n, l, _ in aufbau(86) if (n, l) not in {s[:2] for s in aufbau(54)})
    q("11-03.5", 2, "The sixth period begins with caesium and ends with radon. In which order are the subshells filled in this period?",
      ["6s, 4f, 5d, 6p", "6s, 6p, 6d, 6f", "6s, 5d, 4f, 6p", "6s, 4d, 5f, 6p"],
      r"Subshells fill in order of $n+l$, and for equal values the lower $n$ comes first: 6s ($6+0$), 4f ($4+3$), 5d ($5+2$), 6p ($6+1$). They hold $2+14+10+6=32$ electrons, which is why this period has 32 elements.",
      only(*(t.replace(",", "") == sixth for t in ("6s, 4f, 5d, 6p", "6s, 6p, 6d, 6f", "6s, 5d, 4f, 6p", "6s, 4d, 5f, 6p"))))
    q("11-03.5", 2, "The atomic numbers of four pairs of elements are given. Which pair belongs to the same group?",
      ["12 and 38", "12 and 30", "19 and 29", "9 and 18"],
      r"Elements of a group have the same arrangement of all outer electrons. 12 is $[\ce{Ne}]\,3s^2$ and 38 is $[\ce{Kr}]\,5s^2$: group 2. 30 is $3d^{10}4s^2$ and 29 is $3d^{10}4s^1$. They have the same number of s electrons as 12 and 19, but the filled d subshell puts them in groups 12 and 11. 9 is a halogen and 18 a noble gas.",
      only(*(group(a) == group(b) for a, b in ((12, 38), (12, 30), (19, 29), (9, 18)))))
    last = aufbau(81)[-1]
    q("11-03.6", 1, r"The electronic configuration of an element is $[\ce{Xe}]\,4f^{14}\,5d^{10}\,6s^2\,6p^1$. Which type of element is it?",
      ["A p-block element", "A d-block element", "An f-block element", "An s-block element"],
      "The block is named after the subshell that receives the last electron. The 4f, 5d and 6s subshells are already full, and the last electron is in 6p. The element is thallium, in group 13.",
      only(*("spdf"[last[1]] == b for b in "pdfs")))
    q("11-03.6", 2, "Zinc, cadmium and mercury are in the d-block, but they do not show most of the typical properties of transition elements. Why?",
      [r"Their d subshell is completely filled", r"They have no electrons in d orbitals", r"Their last electron enters a p orbital", r"They have only one electron in the outer s orbital"],
      r"Their configuration is $(n-1)d^{10}ns^2$. Variable oxidation states, coloured ions and paramagnetism need a partly filled d subshell, but these metals keep all ten d electrons in their $\ce{M^2+}$ ions too.",
      "NCERT 11-03.6: d10ns2 do not show most of the properties")
    q("11-03.6", 1, r"Helium has the configuration $1s^2$, as if it were an s-block element. Why is it placed in group 18 with the noble gases?",
      ["Its valence shell is completely filled", "Its last electron enters a p orbital", "It has eight electrons in its valence shell", "It loses two electrons easily to form an ion"],
      "The first shell has only a 1s orbital, so two electrons fill it completely. This makes helium very unreactive, like neon and argon. The elements of group 2 also end in $ns^2$, but their shell still has empty p orbitals and they are reactive metals.",
      "NCERT 11-03.6: justified because it has a completely filled")

    # ------------------------------------------------------------ 4 Chemical Bonding
    around = lambda valence, bonds: valence + bonds  # electrons around an atom with single bonds only
    q("11-04.1", 1, "In which molecule does the central atom have exactly eight electrons in its valence shell?",
      [r"$\ce{PCl3}$", r"$\ce{BCl3}$", r"$\ce{SF4}$", r"$\ce{XeF2}$"],
      r"Each single bond adds one electron to those of the central atom. P: $5+3=8$. B: $3+3=6$, an incomplete octet. S: $6+4=10$ and Xe: $8+2=10$, both expanded octets. The octet rule has many exceptions of these two kinds.",
      only(*(around(v, b) == 8 for v, b in ((5, 3), (3, 3), (6, 4), (8, 2)))))
    born = 436.7 + 89.2 + 418.6 + 243 / 2 - 348.6
    q("11-04.2", 3, r"The enthalpy of formation of $\ce{KCl(s)}$ is $-436.7\ \text{kJ mol}^{-1}$. For potassium the enthalpy of sublimation is 89.2 and the ionization enthalpy is $418.6\ \text{kJ mol}^{-1}$. The bond enthalpy of $\ce{Cl2}$ is 243 and the electron gain enthalpy of Cl is $-348.6\ \text{kJ mol}^{-1}$. What is the lattice enthalpy of KCl, for $\ce{KCl(s) -> K+(g) + Cl-(g)}$?",
      [r"$717\ \text{kJ mol}^{-1}$", r"$839\ \text{kJ mol}^{-1}$", r"$281\ \text{kJ mol}^{-1}$", r"$156\ \text{kJ mol}^{-1}$"],
      r"Go from the solid to the elements ($+436.7$) and then to the gaseous ions: $89.2+418.6+\frac12\times243-348.6=280.7$. The sum is $436.7+280.7=717\ \text{kJ mol}^{-1}$. Only one Cl atom is needed, so only half of the bond enthalpy counts.",
      num(born, 717, 839, 281, 156, tol=0.002))
    radius = dict(Li=76, Na=102, Mg=72, Ca=100, F=133, O=140)
    coulomb = {f"{m}{x}": c / (radius[m] + radius[x]) for m, x, c in (("Mg", "O", 4), ("Ca", "O", 4), ("Li", "F", 1), ("Na", "F", 1))}
    q("11-04.2", 2, r"Which compound has the largest lattice enthalpy? (Ionic radii in pm: $\ce{Li+}$ 76, $\ce{Na+}$ 102, $\ce{Mg^2+}$ 72, $\ce{Ca^2+}$ 100, $\ce{F-}$ 133, $\ce{O^2-}$ 140.)",
      [r"$\ce{MgO}$", r"$\ce{CaO}$", r"$\ce{LiF}$", r"$\ce{NaF}$"],
      r"The attraction between ions grows with the product of their charges and falls with the distance between them. The product is $2\times2=4$ in the oxides and 1 in the fluorides. Of the two oxides, MgO has the smaller cation, so its ions are closer together.",
      only(*(coulomb[k] == max(coulomb.values()) for k in ("MgO", "CaO", "LiF", "NaF"))))
    ie, gain, lattice = 495.8, 348.7, 788
    q("11-04.2", 2, r"The change $\ce{Na(g) + Cl(g) -> Na+(g) + Cl-(g)}$ needs $147\ \text{kJ mol}^{-1}$. Still, solid sodium chloride is very stable compared with the separate atoms. Why?",
      [r"Much more than $147\ \text{kJ mol}^{-1}$ is released when the gaseous ions form the crystal", r"Chlorine releases more energy when it gains an electron than sodium needs to lose one",
       r"Ions with an octet of electrons need no energy to form from the atoms", r"The crystal takes in another $147\ \text{kJ mol}^{-1}$ when the gaseous ions come together"],
      r"Removing the electron from Na costs $496\ \text{kJ mol}^{-1}$ and Cl gives back only $349\ \text{kJ mol}^{-1}$. The octets alone do not pay for this. The lattice of NaCl releases $788\ \text{kJ mol}^{-1}$ as it forms, because each ion is attracted by many ions of opposite charge.",
      only(lattice > ie - gain, gain > ie, ie - gain == 0, lattice < 0))
    q("11-04.5", 2, "The potential energy of two hydrogen atoms is plotted against the distance between their nuclei. The curve has a minimum. What is true at this minimum?",
      ["The attractive and repulsive forces between the atoms balance", "There is no repulsion between the two nuclei", "The two atoms have the same energy as when they are far apart", "The attraction between the atoms is just beginning"],
      "As the atoms approach, attraction (nucleus and electron of different atoms) is at first greater than repulsion, and the energy falls. At the minimum the two balance: this distance is the bond length, 74 pm. The depth of the minimum is the bond enthalpy. At a smaller distance repulsion wins and the energy rises steeply.",
      "NCERT 11-04.5: balances the force of repulsion and system")

    def overlap(f, g):
        """Overlap of two orbitals 2 units apart along z, by adding up over a grid."""
        grid = [i / 2 for i in range(-8, 9)]
        return sum(f(x, y, z + 1) * g(x, y, z - 1) * exp(-(x * x + y * y + (z + 1) ** 2) / 2 - (x * x + y * y + (z - 1) ** 2) / 2)
                   for x in grid for y in grid for z in grid)

    orbital = {"s": lambda x, y, z: 1, "px": lambda x, y, z: x, "pz": lambda x, y, z: z}
    joined = (("s", "px"), ("s", "pz"), ("px", "px"), ("pz", "pz"))
    q("11-04.5", 2, r"Two atoms lie on the $z$ axis. One orbital of the first atom comes near one orbital of the second. Which pair has zero overlap, so that no bond can form?",
      [r"$s$ and $p_x$", r"$s$ and $p_z$", r"$p_x$ and $p_x$", r"$p_z$ and $p_z$"],
      r"The $s$ orbital has the same sign everywhere. It meets the positive lobe of $p_x$ on one side of the axis and the negative lobe on the other side, and the two parts cancel. $s$–$p_z$ and $p_z$–$p_z$ overlap head-on ($\sigma$), and $p_x$–$p_x$ overlap sideways ($\pi$).",
      only(*(abs(overlap(orbital[a], orbital[b])) < 1e-9 for a, b in joined)))
    steric = lambda valence, bonds, charge: bonds + (valence - charge - bonds) // 2
    name = {4: "sp3", 5: "sp3d", 6: "sp3d2"}
    solid = (name[steric(5, 4, 1)], name[steric(5, 6, -1)])
    q("11-04.6", 2, r"Solid phosphorus pentachloride consists of the ions $\ce{[PCl4]+}$ and $\ce{[PCl6]-}$. What is the hybridisation of phosphorus in the cation and in the anion, in that order?",
      [r"$sp^3$ and $sp^3d^2$", r"$sp^3d$ and $sp^3d$", r"$sp^3$ and $sp^3d$", r"$sp^3d^2$ and $sp^3$"],
      r"The cation has four bond pairs and no lone pair on P: four hybrid orbitals, $sp^3$, tetrahedral. The anion has six bond pairs: $sp^3d^2$, octahedral. Only the $\ce{PCl5}$ molecule of the gas has five bond pairs ($sp^3d$, trigonal bipyramidal).",
      only(*(solid == t for t in (("sp3", "sp3d2"), ("sp3d", "sp3d"), ("sp3", "sp3d"), ("sp3d2", "sp3")))))
    made = [(axis, sign) for axis in "xyz" for sign in (1, -1)]
    q("11-04.7", 2, "The 2p orbitals of two identical atoms combine to form molecular orbitals. How many molecular orbitals are formed, and how many of them are antibonding?",
      ["6, of which 3 are antibonding", "6, of which 2 are antibonding", "3, of which 1 is antibonding", "12, of which 6 are antibonding"],
      r"The number of molecular orbitals equals the number of atomic orbitals that combine: $3+3=6$. Each pair of atomic orbitals gives one bonding and one antibonding orbital, so three are antibonding: one $\sigma^*$ and two $\pi^*$. (Each can hold two electrons, 12 in all.)",
      only(*((len(made), sum(s < 0 for _, s in made)) == t for t in ((6, 3), (6, 2), (3, 1), (12, 6)))))
    h1s, f2s, f2p = -13.6, -40.2, -18.6
    q("11-04.7", 2, r"Orbital energies: H 1s $-13.6$ eV, F 2p $-18.6$ eV, F 2s $-40.2$ eV. In HF, the 1s orbital of hydrogen combines mainly with the $2p_z$ orbital of fluorine ($z$ is the bond axis) and hardly with the 2s orbital. Why?",
      [r"The energy of 1s of H is much closer to that of $2p_z$ than to that of 2s", r"The 2s orbital does not have the right symmetry about the bond axis",
       r"The 2s orbital of fluorine is empty, so it has no electrons to share", r"The $2p_z$ orbital has a lower energy than the 2s orbital of fluorine"],
      "Atomic orbitals combine well only if their energies are nearly the same, their symmetry about the axis is the same, and they overlap strongly. Both 2s and $2p_z$ have the right symmetry. The difference is the energy: 5 eV for 2p, but 27 eV for 2s.",
      only(abs(h1s - f2p) < abs(h1s - f2s), abs(overlap(orbital["s"], orbital["s"])) < 1e-9, aufbau(9)[1][2] == 0, f2p < f2s))
    minus = exp(-1) - exp(-1)  # psi_A - psi_B half-way between the nuclei
    low, high = -13.6 - 2, -13.6 + 2  # E = alpha + beta and alpha - beta
    q("11-04.7", 1, r"The 1s orbitals of two hydrogen atoms are combined by subtraction, $\psi_A-\psi_B$. How does the resulting molecular orbital differ from the one made by addition?",
      ["It has a nodal plane between the nuclei and a higher energy", "It has a nodal plane between the nuclei and a lower energy", "It has more electron density between the nuclei and a higher energy", "It has more electron density between the nuclei and a lower energy"],
      r"Half-way between the nuclei the two wave functions are equal, so their difference is zero: a nodal plane (destructive interference). With little electron density there, the nuclei repel each other. This is the antibonding orbital $\sigma^*1s$, and its energy is higher than that of the 1s orbitals. Addition gives the bonding orbital $\sigma1s$.",
      only(*((minus == 0) == node and (high > low) == up for node, up in ((True, True), (True, False), (False, True), (False, False)))))
    q("11-04.9", 2, "2-Nitrophenol boils at a lower temperature than 4-nitrophenol and can be separated from it by steam distillation. Why?",
      ["In 2-nitrophenol the hydrogen bond is inside the molecule, so the molecules attract each other less", "In 2-nitrophenol there is no hydrogen bond of any kind",
       "2-Nitrophenol has a smaller molar mass than 4-nitrophenol", "In 4-nitrophenol the hydrogen bond is inside the molecule, so the molecules attract each other less"],
      r"In 2-nitrophenol the OH group is next to the $\ce{NO2}$ group, and its hydrogen atom bonds to an oxygen atom of the same molecule. In 4-nitrophenol the groups are too far apart, so the OH groups form hydrogen bonds to other molecules and hold them together. The two are isomers, so their molar masses are equal.",
      "NCERT 11-04.9: atoms present within the same molecule. For")
    links = lambda donors, lone: 2 * min(donors, lone)
    q("11-04.9", 2, r"Fluorine is more electronegative than oxygen, but water ($100\ ^\circ$C) boils at a higher temperature than hydrogen fluoride ($20\ ^\circ$C). What is the best explanation?",
      ["A water molecule can take part in more hydrogen bonds than an HF molecule", "A single O–H···O hydrogen bond is stronger than a single F–H···F hydrogen bond", "HF has no lone pairs, so it cannot accept a hydrogen bond", "Water molecules are heavier than HF molecules"],
      "A water molecule has two H atoms and two lone pairs, so it can form up to four hydrogen bonds. HF has three lone pairs but only one H atom, so on average each molecule takes part in only two. Each bond in HF is in fact stronger, but there are fewer of them.",
      only(links(2, 2) > links(1, 3), 3.5 > 4.0, 3 == 0, mass("H2O") > mass("HF")))

    # ------------------------------------------------------------ 5 Thermodynamics
    q("11-05.3", 2, r"100 mL of 0.50 M HCl and 100 mL of 0.50 M NaOH are mixed in an insulated cup at constant pressure. The temperature rises by 3.4 K. What is the enthalpy of neutralisation per mole of water? (Take the density as $1.0\ \text{g mL}^{-1}$ and the specific heat as $4.18\ \text{J g}^{-1}\,\text{K}^{-1}$ for the solution. The cup takes up no heat.)",
      [r"$-57\ \text{kJ mol}^{-1}$", r"$-28\ \text{kJ mol}^{-1}$", r"$+57\ \text{kJ mol}^{-1}$", r"$-2.8\ \text{kJ mol}^{-1}$"],
      r"The whole solution, 200 g, gets warmer: $q=200\times4.18\times3.4=2840$ J. This heat came from $0.100\times0.50=0.050$ mol of water formed. $\Delta H=-\dfrac{2.84}{0.050}=-57\ \text{kJ mol}^{-1}$. The sign is negative because the reaction gives out heat.",
      only(*(isclose(3.4, -h * 1000 * 0.05 / (200 * 4.18), rel_tol=0.01) for h in (-57, -28, 57, -2.8))))
    q("11-05.4", 2, r"Standard enthalpies of formation in $\text{kJ mol}^{-1}$: $\ce{Fe2O3(s)}$ $-824$, $\ce{CO(g)}$ $-110.5$, $\ce{CO2(g)}$ $-393.5$. What is $\Delta_rH^\circ$ for $\ce{Fe2O3(s) + 3CO(g) -> 2Fe(s) + 3CO2(g)}$?",
      [r"$-25\ \text{kJ mol}^{-1}$", r"$+25\ \text{kJ mol}^{-1}$", r"$+541\ \text{kJ mol}^{-1}$", r"$-1673\ \text{kJ mol}^{-1}$"],
      r"$\Delta_rH^\circ=$ products $-$ reactants, with each value multiplied by its coefficient: $3(-393.5)-[-824+3(-110.5)]=-1180.5+1155.5=-25\ \text{kJ mol}^{-1}$. Iron is an element in its standard state, so its value is zero. The value +541 comes from leaving out the coefficients.",
      num(3 * (-393.5 - -110.5) + 824, -25, 25, 541, -1673))
    q("11-05.4", 2, r"How much heat changes 36 g of ice at $0\ ^\circ$C into water at $50\ ^\circ$C? (Enthalpy of fusion of ice $6.00\ \text{kJ mol}^{-1}$, specific heat of water $4.18\ \text{J g}^{-1}\,\text{K}^{-1}$, molar mass of water $18\ \text{g mol}^{-1}$)",
      ["19.5 kJ", "12.0 kJ", "7.5 kJ", "13.5 kJ"],
      r"Melting: 36 g is 2.0 mol, so $2.0\times6.00=12.0$ kJ. The temperature does not change during this step. Warming: $36\times4.18\times50=7520$ J $=7.5$ kJ. Total: 19.5 kJ.",
      num(sum(6.00 / 18 + 4.18 * 50 / 1000 for _ in range(36)), 19.5, 12.0, 7.5, 13.5, tol=0.003))
    dissolve = 701 - 684
    q("11-05.5", 2, r"For an ionic solid MX, separating the solid into gaseous ions needs $701\ \text{kJ mol}^{-1}$, and the hydration of these ions releases $684\ \text{kJ mol}^{-1}$. What is the enthalpy of solution of MX, and what happens when it dissolves in water in an insulated cup?",
      [r"$+17\ \text{kJ mol}^{-1}$; the solution gets cooler", r"$+17\ \text{kJ mol}^{-1}$; the solution gets warmer", r"$-17\ \text{kJ mol}^{-1}$; the solution gets warmer", r"$+1385\ \text{kJ mol}^{-1}$; the solution gets cooler"],
      r"$\Delta_{sol}H=\Delta_{lattice}H+\Delta_{hyd}H=701-684=+17\ \text{kJ mol}^{-1}$. A positive value means that heat is taken in. In an insulated cup it comes from the water, so the temperature falls. The salt can still dissolve, because the entropy increases.",
      only(*(value == dissolve and cooler == (dissolve > 0) for value, cooler in ((17, True), (17, False), (-17, False), (1385, True)))))
    total = -150 + 100000 / 300
    q("11-05.6", 2, r"A reaction at 300 K has $\Delta H=-100\ \text{kJ mol}^{-1}$, and the entropy change of the system is $-150\ \text{J K}^{-1}\,\text{mol}^{-1}$. What is the total entropy change of system and surroundings, and is the reaction spontaneous?",
      [r"$+183\ \text{J K}^{-1}\,\text{mol}^{-1}$; spontaneous", r"$-150\ \text{J K}^{-1}\,\text{mol}^{-1}$; not spontaneous", r"$-483\ \text{J K}^{-1}\,\text{mol}^{-1}$; not spontaneous", r"$+183\ \text{J K}^{-1}\,\text{mol}^{-1}$; not spontaneous"],
      r"The surroundings receive the 100 kJ: $\Delta S_{surr}=\dfrac{100000}{300}=+333\ \text{J K}^{-1}\,\text{mol}^{-1}$. $\Delta S_{total}=-150+333=+183\ \text{J K}^{-1}\,\text{mol}^{-1}$. The total is positive, so the reaction is spontaneous, although the system itself becomes more ordered.",
      only(*(isclose(value, total, abs_tol=0.5) and spont == (-100000 + 300 * 150 < 0) for value, spont in ((183, True), (-150, False), (-483, False), (183, False)))))
    k1, k2 = exp(-17100 / (R * 298)), exp(34200 / (R * 298))
    q("11-05.7", 3, r"At 298 K, a change of $5.7\ \text{kJ mol}^{-1}$ in $\Delta_rG^\circ$ changes $K$ by a factor of 10. Reaction 1 has $\Delta_rG^\circ=+17.1\ \text{kJ mol}^{-1}$ and reaction 2 has $\Delta_rG^\circ=-34.2\ \text{kJ mol}^{-1}$. What is $K$ for the overall reaction, which is the sum of the two?",
      [r"$10^{3}$", r"$10^{-3}$", r"$10^{9}$", r"$10^{6}$"],
      r"$\Delta_rG^\circ$ values add up: $17.1-34.2=-17.1\ \text{kJ mol}^{-1}$, which is $-3\times5.7$. $\Delta_rG^\circ=-RT\ln K$, so a negative value means $K>1$: $K=10^3$. The equilibrium constants multiply: $10^{-3}\times10^{6}=10^{3}$. A favourable reaction can drive an unfavourable one.",
      num(round(log10(k1 * k2), 1), 3, -3, 9, 6))

    # ------------------------------------------------------------ 6 Equilibrium
    q("11-06.1", 2, "A crystal of sodium chloride that contains some radioactive sodium is added to a saturated solution of ordinary sodium chloride. The temperature is kept constant. What is found after a long time?",
      ["Radioactivity in the solution and in the solid, with the mass of solid unchanged", "Radioactivity in the solid only, because a saturated solution cannot dissolve more salt",
       "Radioactivity in the solution only, because the added crystal dissolves completely", "Radioactivity in the solution and in the solid, with the mass of solid much smaller"],
      "In a saturated solution, dissolving and crystallising have not stopped. They go on at equal rates. Radioactive ions leave the crystal while other ions take their places. The amounts of solid and of dissolved salt stay the same, but the ions are exchanged: this is a dynamic equilibrium.",
      "NCERT 11-06.1: radioactivity is observed both in the solution")
    vapour = lambda volume: (0.0356, 0.0356 * volume / (0.08314 * 300))  # bar, mol: liquid is still present
    small, big = vapour(1), vapour(2)
    q("11-06.1", 2, "Water is in equilibrium with its vapour in a closed vessel at 300 K. The volume of the vessel is doubled at the same temperature, and some liquid water still remains. What is true when equilibrium is reached again?",
      ["The vapour pressure is the same, and there is more water vapour", "The vapour pressure is half as large, and there is the same amount of water vapour", "The vapour pressure is the same, and there is the same amount of water vapour", "The vapour pressure is twice as large, and there is more water vapour"],
      "The vapour pressure of a liquid depends only on the temperature, as long as some liquid is present. When the volume is doubled the pressure falls for a moment, evaporation is faster than condensation, and more water evaporates until the old pressure is reached. The larger space then holds twice as much vapour.",
      only(*((big[0] / small[0], big[1] > small[1]) == t for t in ((1, True), (0.5, False), (1, False), (2, True)))))
    q("11-06.1", 2, r"Water in a sealed bottle is in equilibrium with $\ce{CO2}$ at 4.0 bar and contains $0.136\ \text{mol L}^{-1}$ of dissolved $\ce{CO2}$. The bottle is opened and left for a long time at the same temperature in air, where the partial pressure of $\ce{CO2}$ is $4.0\times10^{-4}$ bar. What is the final concentration of dissolved $\ce{CO2}$?",
      [r"$1.4\times10^{-5}\ \text{mol L}^{-1}$", r"$1.4\times10^{-4}\ \text{mol L}^{-1}$", r"$3.4\times10^{-2}\ \text{mol L}^{-1}$", "Zero"],
      r"The dissolved amount of a gas is proportional to its pressure above the liquid (Henry's law). The pressure of $\ce{CO2}$ falls by a factor of $\dfrac{4.0}{4.0\times10^{-4}}=10^4$, so the concentration does too: $1.4\times10^{-5}\ \text{mol L}^{-1}$. It is not zero, because air contains a little $\ce{CO2}$. The drink goes flat.",
      num(solve(lambda c: c / 4.0e-4 - 0.136 / 4.0, 0, 1), 1.4e-5, 1.4e-4, 3.4e-2, 0, tol=0.03))
    q("11-06.2", 2, r"One vessel contains $\ce{N2}$, $\ce{H2}$ and $\ce{NH3}$ at equilibrium. Another contains $\ce{N2}$, $\ce{D2}$ and $\ce{ND3}$ at equilibrium under the same conditions. The two mixtures are combined. Later, molecules such as $\ce{NH2D}$ and $\ce{HD}$ are found. What does this show?",
      ["The forward and reverse reactions continue at equilibrium", "The reaction stops when equilibrium is reached", "Deuterium moves the equilibrium towards the products", "Ammonia is no longer in equilibrium with nitrogen and hydrogen"],
      "H and D atoms can change places only if molecules are being broken and formed all the time. If the reactions had stopped at equilibrium, each kind of molecule would have stayed as it was. The total concentration of ammonia (with H or D) does not change, because the two rates are equal.",
      "NCERT 11-06.2: forms of ammonia (NH3, NH2D, NHD2 and")

    def follow(a, c, kf=1.0, kr=0.25, dt=0.001, steps=20000):
        """Rates (forward, reverse) with time for A + B <=> C + D, starting from equal amounts of each side."""
        rates = []
        for _ in range(steps):
            rates.append((kf * a * a, kr * c * c))
            net = (kf * a * a - kr * c * c) * dt
            a, c = a - net, c + net
        return rates

    run = follow(1.0, 0.0)
    falls, rises = run[0][0] > run[-1][0] + .01, run[-1][1] > run[0][1] + .01
    level = isclose(*run[-1], rel_tol=1e-3) and run[-1][0] > 0.01
    q("11-06.2", 1, r"A and B are mixed in a closed vessel, and $\ce{A + B <=> C + D}$ goes to equilibrium. How do the rates of the forward and the reverse reaction change with time?",
      ["The forward rate falls and the reverse rate rises, until they are equal", "The forward rate falls and the reverse rate rises, until both are zero", "Both rates fall, until they are equal", "The forward rate stays constant and the reverse rate rises, until they are equal"],
      "At the start there is a lot of A and B and no C and D, so the forward reaction is fast and the reverse rate is zero. As A and B are used up the forward rate falls, and as C and D form the reverse rate rises. When the two are equal, but not zero, the concentrations stop changing.",
      only(falls and rises and level, falls and rises and run[-1][0] < 1e-6, falls and not rises, not falls and rises))

    def hydrogen_iodide(h2, i2, hi, k):
        x = solve(lambda x: (hi + 2 * x) ** 2 - k * (h2 - x) * (i2 - x), -hi / 2, min(h2, i2))
        return hi + 2 * x

    p, r_ = hydrogen_iodide(1, 1, 0, 50), hydrogen_iodide(0, 0, 2, 50)
    p1, r1 = hydrogen_iodide(1, 1, 0, 3), hydrogen_iodide(0, 0, 2, 3)
    q("11-06.2", 2, r"Vessel P (1 L) is filled with 1 mol of $\ce{H2}$ and 1 mol of $\ce{I2}$. Vessel Q (1 L) is filled with 2 mol of $\ce{HI}$. Both are kept at the same temperature until $\ce{H2 + I2 <=> 2HI}$ is at equilibrium. How do the amounts of HI compare?",
      ["They are equal in P and Q, whatever the value of $K$", "There is more HI in P, because the reaction starts from the elements", "There is more HI in Q, because it was filled with HI", "They are equal in P and Q only if $K=1$"],
      "Both vessels contain the same numbers of H atoms (2 mol) and I atoms (2 mol) in the same volume at the same temperature. Equilibrium can be reached from either side, and the final mixture is the same. In P some HI forms, and in Q some HI breaks up.",
      only(isclose(p, r_, rel_tol=1e-6) and isclose(p1, r1, rel_tol=1e-6), p > r_ + 1e-6, r_ > p + 1e-6, not isclose(p, r_, rel_tol=1e-6)))
    so2, o2 = 0.3, 0.2
    so3 = sqrt(400 * so2 ** 2 * o2)
    q("11-06.3", 2, r"$K_c=400\ \text{L mol}^{-1}$ for $\ce{2SO2(g) + O2(g) <=> 2SO3(g)}$ at a certain temperature. What is the numerical value of $K_c$ for $\ce{SO3(g) <=> SO2(g) + \frac{1}{2}O2(g)}$ at the same temperature?",
      ["0.050", "0.0025", "20", "200"],
      r"Turning the equation round gives $\dfrac1K$, and halving all coefficients gives the square root. $K'=\dfrac{1}{\sqrt{400}}=\dfrac1{20}=0.050$. The value 0.0025 is for the reversed equation without the halving.",
      num(so2 * sqrt(o2) / so3, 0.05, 0.0025, 20, 200))
    n2, ox2, ka, kb = 0.7, 0.4, 2.0, 5.0
    no = sqrt(ka * n2 * ox2)
    no2 = sqrt(kb * no ** 2 * ox2)
    q("11-06.3", 3, r"The equilibrium constant is $K_1$ for $\ce{N2 + O2 <=> 2NO}$ and $K_2$ for $\ce{2NO + O2 <=> 2NO2}$. What is it for $\ce{\frac{1}{2}N2 + O2 <=> NO2}$?",
      [r"$\sqrt{K_1K_2}$", r"$K_1K_2$", r"$\dfrac{K_1+K_2}{2}$", r"$\sqrt{\dfrac{K_1}{K_2}}$"],
      r"Adding the two equations gives $\ce{N2 + 2O2 <=> 2NO2}$, and the constants multiply: $K_1K_2$. Halving this equation gives the one we want, so the constant is $(K_1K_2)^{1/2}$.",
      num(no2 / (sqrt(n2) * ox2), sqrt(ka * kb), ka * kb, (ka + kb) / 2, sqrt(ka / kb)))
    first = 0.20 ** 2 / (0.20 * 0.10 ** 2)
    q("11-06.3", 2, r"For $\ce{A(g) + 2B(g) <=> 2C(g)}$ an equilibrium mixture has $[\text{A}]=0.20$ M, $[\text{B}]=0.10$ M and $[\text{C}]=0.20$ M. In another equilibrium mixture at the same temperature, $[\text{A}]=0.050$ M and $[\text{B}]=0.20$ M. What is $[\text{C}]$ in it?",
      ["0.20 M", "0.040 M", "0.10 M", "0.40 M"],
      r"From the first mixture $K_c=\dfrac{0.20^2}{0.20\times0.10^2}=20$. It is the same for every equilibrium mixture at this temperature. $[\text{C}]^2=20\times0.050\times0.20^2=0.040$, so $[\text{C}]=0.20$ M. Remember to take the square root.",
      num(solve(lambda c: c * c / (0.05 * 0.2 ** 2) - first, 0, 5), 0.20, 0.040, 0.10, 0.40))
    ratio = lambda dn: (0.08314 * 500) ** dn
    q("11-06.4", 1, r"For which reaction is $K_p$ greater than $K_c$ at 500 K? (Pressures in bar, concentrations in $\text{mol L}^{-1}$, $R=0.0831\ \text{L bar K}^{-1}\,\text{mol}^{-1}$)",
      [r"$\ce{PCl5(g) <=> PCl3(g) + Cl2(g)}$", r"$\ce{H2(g) + I2(g) <=> 2HI(g)}$", r"$\ce{2SO2(g) + O2(g) <=> 2SO3(g)}$", r"$\ce{2NO(g) + O2(g) <=> 2NO2(g)}$"],
      r"$K_p=K_c(RT)^{\Delta n}$, and $RT=0.0831\times500=41.6$ is greater than 1. So $K_p>K_c$ needs $\Delta n>0$, that is, more moles of gas on the right. $\Delta n$ is $+1$ for $\ce{PCl5}$, 0 for HI and $-1$ for the other two.",
      only(*(ratio(after - before) > 1 for before, after in ((1, 2), (2, 2), (3, 2), (3, 2)))))
    q("11-06.5", 2, r"For $\ce{CaCO3(s) <=> CaO(s) + CO2(g)}$, $K_p=0.25$ bar at 1100 K. 0.100 mol of $\ce{CaCO3}$ is heated to 1100 K in an empty closed 10 L vessel. What percentage of it has decomposed at equilibrium? ($R=0.0831\ \text{L bar K}^{-1}\,\text{mol}^{-1}$)",
      ["27%", "73%", "25%", "100%"],
      r"Solids do not appear in $K_p$, so $p_{\ce{CO2}}=0.25$ bar. $n=\dfrac{pV}{RT}=\dfrac{0.25\times10}{0.0831\times1100}=0.027$ mol of $\ce{CO2}$. The same amount of $\ce{CaCO3}$ has decomposed: $\dfrac{0.027}{0.100}=27\%$. Solid remains, so equilibrium is really reached.",
      num(solve(lambda n: n * 0.0831 * 1100 / 10 - 0.25, 0, 0.1) / 0.1 * 100, 27, 73, 25, 100, tol=0.02))
    steam = solve(lambda w: ((3.0 - w) / w) ** 4 - 16, 0.01, 3)
    q("11-06.5", 3, r"For $\ce{3Fe(s) + 4H2O(g) <=> Fe3O4(s) + 4H2(g)}$, $K_p=16$ at a certain temperature. At equilibrium the total pressure of the gas is 3.0 bar. What is the partial pressure of hydrogen?",
      ["2.0 bar", "2.8 bar", "1.5 bar", "1.0 bar"],
      r"Fe and $\ce{Fe3O4}$ are solids and do not appear: $K_p=\left(\dfrac{p_{\ce{H2}}}{p_{\ce{H2O}}}\right)^4=16$, so $\dfrac{p_{\ce{H2}}}{p_{\ce{H2O}}}=2$. With a total of 3.0 bar, hydrogen has 2.0 bar and steam 1.0 bar.",
      num(3.0 - steam, 2.0, 2.8, 1.5, 1.0, tol=1e-4))
    q("11-06.6", 1, r"$K_c=2.4\times10^{47}$ for the reaction of $\ce{H2}$ with $\ce{O2}$ to form water at 500 K. Yet a mixture of the two gases can be kept for a long time without any change. Why?",
      ["The value of $K_c$ says nothing about how fast equilibrium is reached", "The value of $K_c$ shows that the reactants are favoured at equilibrium", "The mixture is already at equilibrium", "$K_c$ becomes very small when no water is present at the start"],
      "A large $K_c$ tells us how far the reaction will go: almost to completion. It does not tell us how long this takes. The reaction has a high activation energy, so it is extremely slow without a spark or a catalyst. $K_c$ does not depend on the starting amounts.",
      "NCERT 11-06.6: any information about the rate at which")
    q("11-06.6", 2, r"1.0 mol of $\ce{H2}$ and 1.0 mol of $\ce{CO2}$ are heated in a closed vessel until $\ce{H2(g) + CO2(g) <=> H2O(g) + CO(g)}$ is at equilibrium, with $K_c=0.64$. How many moles of CO are present?",
      ["0.44", "0.80", "0.64", "0.39"],
      r"If $x$ mol of each reacts, $\dfrac{x^2}{(1-x)^2}=0.64$ (the volume cancels). So $\dfrac{x}{1-x}=0.80$ and $x=\dfrac{0.80}{1.80}=0.44$. As $K_c$ lies between $10^{-3}$ and $10^3$, there are appreciable amounts of both reactants and products.",
      num(solve(lambda x: x * x - 0.64 * (1 - x) ** 2, 0, 1), 0.44, 0.80, 0.64, 0.39, tol=0.02))
    mixtures = ((0.10, 0.80), (0.20, 1.00), (0.50, 1.00), (0.30, 1.20))
    q("11-06.6", 1, r"$K_c=5.0$ for $\ce{A(g) <=> B(g)}$ at a certain temperature. In which of these mixtures will B change into A?",
      [rf"$[\text{{A}}]={a:.2f}$ M, $[\text{{B}}]={b:.2f}$ M" for a, b in mixtures],
      r"Compare $Q_c=\dfrac{[\text{B}]}{[\text{A}]}$ with 5.0. The four values are 8.0, 5.0, 2.0 and 4.0. The net reaction goes backwards only if $Q_c>K_c$, which is true for 8.0. At $Q_c=5.0$ there is equilibrium, and for the smaller values more B forms.",
      only(*(b - 5 * a > 1e-9 for a, b in mixtures)))
    dg = 5.7 + R * 0.298 * log(0.01)
    q("11-06.7", 3, r"For $\ce{A(g) <=> B(g)}$, $\Delta_rG^\circ=+5.7\ \text{kJ mol}^{-1}$ at 298 K. A mixture contains B and A at partial pressures of 0.010 bar and 1.0 bar. What are $\Delta_rG$ and the direction of the net reaction? ($2.303\,RT=5.7\ \text{kJ mol}^{-1}$)",
      [r"$-5.7\ \text{kJ mol}^{-1}$; A changes into B", r"$+5.7\ \text{kJ mol}^{-1}$; B changes into A", r"$-11.4\ \text{kJ mol}^{-1}$; A changes into B", r"$+17.1\ \text{kJ mol}^{-1}$; B changes into A"],
      r"$\Delta_rG=\Delta_rG^\circ+2.303\,RT\log Q=5.7+5.7\times\log0.010=5.7-11.4=-5.7\ \text{kJ mol}^{-1}$. It is negative, so A changes into B until $Q=K=0.10$. A positive $\Delta_rG^\circ$ means only that $K<1$, not that no reaction can happen.",
      only(*(isclose(value, dg, abs_tol=0.05) and forward == (0.010 < exp(-5700 / (R * 298))) for value, forward in ((-5.7, True), (5.7, False), (-11.4, True), (17.1, False)))))

    def gas_yield(k, pressure):
        """Fraction of A changed in A + 2B <=> C from 1 mol A and 2 mol B."""
        kp = lambda x: x / (3 - 2 * x) / (((1 - x) / (3 - 2 * x)) * ((2 - 2 * x) / (3 - 2 * x)) ** 2) / pressure ** 2
        return solve(lambda x: kp(x) - k, 1e-9, 1 - 1e-9)

    warm = lambda t: exp(90000 / R * (1 / t - 1 / 500))
    settings = {(t, p_): gas_yield(warm(t), p_) for t in (450, 550) for p_ in (1, 50)}
    q("11-06.8", 2, r"For $\ce{A(g) + 2B(g) <=> C(g)}$ the equilibrium constant is smaller at 550 K than at 450 K. Which conditions give the highest percentage of C at equilibrium?",
      ["450 K and high pressure", "450 K and low pressure", "550 K and high pressure", "550 K and low pressure"],
      "If $K$ falls as the temperature rises, the forward reaction is exothermic, and a lower temperature gives more C. Three moles of gas become one, so a higher pressure also moves the equilibrium towards C.",
      only(*(settings[s] == max(settings.values()) for s in ((450, 50), (450, 1), (550, 50), (550, 1)))))
    q("11-06.8", 2, r"The ions $\ce{Fe^3+}$ (yellow) and $\ce{SCN-}$ (colourless) form the deep red ion $\ce{[Fe(SCN)]^2+}$ in an equilibrium. What makes the red colour of the solution deeper?",
      ["Adding a few drops of concentrated KSCN solution", r"Adding oxalic acid, which binds $\ce{Fe^3+}$ ions", r"Adding $\ce{HgCl2}$ solution, in which $\ce{Hg^2+}$ binds $\ce{SCN-}$ ions", "Adding an equal volume of water"],
      r"More $\ce{SCN-}$ makes $Q_c<K_c$, so more of the red ion forms. Oxalic acid takes away $\ce{Fe^3+}$ and $\ce{Hg^2+}$ takes away $\ce{SCN-}$. In both cases the red ion breaks up to replace what was removed. Water makes the solution paler: all concentrations fall, and the equilibrium also moves to the side with more ions.",
      "NCERT 11-06.8: thiocyanate on the other hand increases the")
    q("11-06.9", 1, "Acetic acid is 1.3% ionised in a 0.100 M solution. What is the total concentration of dissolved particles (molecules and ions) that come from the acid?",
      ["0.1013 M", "0.2000 M", "0.1000 M", "0.0013 M"],
      r"$\ce{CH3COOH <=> CH3COO- + H+}$. The ionised part is 0.0013 M: this many molecules disappear, and 0.0013 M of each ion forms. Total: $0.0987+0.0013+0.0013=0.1013$ M. A strong acid such as HCl would give 0.200 M.",
      num(0.1 * (1 - 0.013) + 2 * 0.1 * 0.013, 0.1013, 0.2, 0.1, 0.0013))
    ions = {"HCl": 0.2, "ammonia": 0.1 * 0.013 * 2, "urea": 0, "sodium chloride": 0.2, "acetic acid": 0.1 * 0.013 * 2, "sodium hydroxide": 0.2, "glucose": 0}
    glow = lambda name: "bright" if ions[name] > 0.05 else "dim" if ions[name] else "none"
    guesses = (("ammonia", "urea"), ("urea", "ammonia"), ("sodium chloride", "acetic acid"), ("sodium hydroxide", "glucose"))
    q("11-06.9", 1, "Three 0.1 M aqueous solutions are tested in the same way with a lamp and a battery. The lamp glows brightly with HCl, dimly with X and not at all with Y. What can X and Y be?",
      [f"X is {x}, Y is {y}" for x, y in guesses],
      "The lamp needs ions. HCl is a strong electrolyte and is fully ionised. X must be a weak electrolyte, such as ammonia or acetic acid, which has only a few ions. Y must be a non-electrolyte, such as urea or glucose, which dissolves as molecules. NaCl and NaOH are strong electrolytes.",
      only(*(glow("HCl") == "bright" and glow(x) == "dim" and glow(y) == "none" for x, y in guesses)))
    strong, weak = 0.001, 10 ** -ph(1.8e-5, 1.0, 0)
    q("11-06.9", 2, r"Compare 0.001 M HCl, which is fully ionised, with 1.0 M acetic acid, of which 0.42% is ionised. Which statement is correct?",
      [r"The acetic acid contains more $\ce{H+}$ ions per litre, although it is a weak electrolyte", r"The HCl contains more $\ce{H+}$ ions per litre, because it is a strong electrolyte",
       r"Both contain the same number of $\ce{H+}$ ions per litre", "A larger fraction of the acetic acid is ionised, because its solution is more concentrated"],
      r"Weak and dilute are different ideas. HCl is fully ionised, but its solution is dilute: $[\ce{H+}]=0.001$ M. Only 0.42% of the acetic acid is ionised, but there is much more of it: $[\ce{H+}]=0.0042\times1.0=0.0042$ M.",
      only(weak > strong * 1.01, strong > weak * 1.01, isclose(weak, strong, rel_tol=0.01), weak / 1.0 > strong / 0.001))
    # each family from the species with most H+ to the one with fewest
    families = (("H2S", "HS-", "S2-"), ("HSO4-", "SO4 2-"), ("H3O+", "H2O", "OH-", "O2-"), ("NH4+", "NH3"))
    both = lambda ion: any(0 < f.index(ion) < len(f) - 1 for f in families if ion in f)
    q("11-06.10", 2, "Which of these ions can act both as a Brönsted acid and as a Brönsted base in water?",
      [r"$\ce{HS-}$", r"$\ce{SO4^2-}$", r"$\ce{H3O+}$", r"$\ce{NH4+}$"],
      r"It must be able to give a proton and also to accept one. $\ce{HS-}$ can form $\ce{S^2-}$ or $\ce{H2S}$. $\ce{SO4^2-}$ has no hydrogen to give. $\ce{H3O+}$ and $\ce{NH4+}$ can only give a proton: their central atom has all its hydrogen, and a positive ion does not take up another proton in water.",
      only(*map(both, ("HS-", "SO4 2-", "H3O+", "NH4+"))))
    sextet = lambda valence, bonds, lone: 2 * bonds + 2 * lone < 8
    q("11-06.10", 1, "Which substance is a Lewis acid but not a Brönsted acid?",
      [r"$\ce{AlCl3}$", r"$\ce{NH4+}$", r"$\ce{HCl}$", r"$\ce{NH3}$"],
      r"A Lewis acid accepts an electron pair. Al in $\ce{AlCl3}$ has only six valence electrons, so it can accept a pair, for example from $\ce{Cl-}$ or $\ce{NH3}$. It has no hydrogen, so it cannot give a proton. $\ce{NH4+}$ and HCl are Brönsted acids. $\ce{NH3}$ is a base in both senses.",
      only(*("H" not in parse(f) and sextet(*b) for f, b in (("AlCl3", (3, 3, 0)), ("NH4", (5, 4, 0)), ("HCl", (7, 1, 3)), ("NH3", (5, 3, 1))))))
    left_over = lambda nh3, hcl: (max(0, nh3 - hcl), min(nh3, hcl), max(0, hcl - nh3))  # NH3, NH4+, HCl in mmol
    mixes = ((50, 25), (50, 50), (50, 100), (25, 50))
    q("11-06.12", 2, "0.10 M ammonia solution and 0.10 M HCl are mixed. Which mixture is a buffer solution?",
      [f"{a} mL of ammonia and {b} mL of HCl" for a, b in mixes],
      r"$\ce{NH3 + HCl -> NH4Cl}$. A buffer needs both the weak base and its salt. With 50 mL and 25 mL, half of the ammonia is left and the other half has become $\ce{NH4Cl}$. In equal volumes only $\ce{NH4Cl}$ is left. With more HCl than ammonia, a strong acid is left over.",
      only(*(left_over(a * 0.1, b * 0.1)[0] > 0 and left_over(a * 0.1, b * 0.1)[1] > 0 for a, b in mixes)))
    q("11-06.12", 2, r"1.0 L of a buffer contains 0.10 mol of acetic acid and 0.10 mol of sodium acetate. 0.010 mol of HCl is added, and the volume does not change. What is the new pH? (p$K_a=4.74$, $\log\dfrac{9}{11}=-0.09$)",
      ["4.65", "4.74", "4.83", "2.00"],
      r"$\ce{H+}$ turns 0.010 mol of acetate into acetic acid, so there are 0.09 mol of acetate and 0.11 mol of acid. pH $=4.74+\log\dfrac{0.09}{0.11}=4.65$. In pure water the same amount of HCl would give pH 2.00. The buffer absorbs nearly all of the added acid.",
      num(ph(10 ** -4.74, 0.11, 0.09), 4.65, 4.74, 4.83, 2.00, tol=0.001))
    q("11-06.13", 2, r"Equal volumes of $\ce{AgNO3}$ and NaCl solutions, both of concentration $c$, are mixed. What is the smallest $c$ at which AgCl begins to precipitate? ($K_{sp}=1.8\times10^{-10}$, $\sqrt{1.8}=1.34$)",
      [r"$2.7\times10^{-5}$ M", r"$1.3\times10^{-5}$ M", r"$6.7\times10^{-6}$ M", r"$3.6\times10^{-10}$ M"],
      r"Mixing equal volumes halves both concentrations. Precipitation begins when $\dfrac c2\times\dfrac c2=1.8\times10^{-10}$, so $\dfrac c2=1.34\times10^{-5}$ M and $c=2.7\times10^{-5}$ M. Forgetting the dilution gives $1.3\times10^{-5}$ M.",
      num(solve(lambda c: (c * 50 / 100) ** 2 - 1.8e-10, 0, 1e-3), 2.7e-5, 1.3e-5, 6.7e-6, 3.6e-10, tol=0.01))
    chromate, chloride = solve(lambda s: (2 * s) ** 2 * s - 1.1e-12, 0, 1), solve(lambda s: s * s - 1.8e-10, 0, 1)
    q("11-06.13", 3, r"$K_{sp}$ is $1.1\times10^{-12}$ for $\ce{Ag2CrO4}$ and $1.8\times10^{-10}$ for $\ce{AgCl}$. Which salt has the greater molar solubility in pure water? ($\sqrt[3]{0.275}=0.65$)",
      [r"$\ce{Ag2CrO4}$, with $6.5\times10^{-5}$ M", r"$\ce{AgCl}$, with $1.3\times10^{-5}$ M", r"$\ce{Ag2CrO4}$, with $1.0\times10^{-4}$ M", r"$\ce{AgCl}$, with $1.8\times10^{-10}$ M"],
      r"$\ce{Ag2CrO4}$ gives $2s$ of $\ce{Ag+}$ and $s$ of $\ce{CrO4^2-}$: $K_{sp}=(2s)^2s=4s^3$, so $s=\sqrt[3]{0.275\times10^{-12}}=6.5\times10^{-5}$ M. For AgCl, $s=\sqrt{1.8\times10^{-10}}=1.3\times10^{-5}$ M. $K_{sp}$ values can be compared directly only for salts with the same type of formula.",
      only(*(winner == (chromate > chloride) and isclose(s, chromate if winner else chloride, rel_tol=0.05) for winner, s in ((True, 6.5e-5), (False, 1.3e-5), (True, 1.0e-4), (False, 1.8e-10)))))

    # ------------------------------------------------------------ 7 Redox Reactions
    gains_oxygen = lambda before, after: after > before
    hydrogen_gains = gains_oxygen(parse("H2")["O"], parse("H2O")["O"])
    iron_gains = gains_oxygen(parse("Fe3O4")["O"] / 3, parse("Fe")["O"])
    q("11-07.1", 1, r"In the reaction $\ce{Fe3O4 + 4H2 -> 3Fe + 4H2O}$, which substance is oxidised according to the classical definition, and why?",
      [r"$\ce{H2}$, because oxygen is added to it", r"$\ce{Fe3O4}$, because it contains oxygen", r"$\ce{H2}$, because hydrogen is removed from the iron oxide", r"$\ce{Fe3O4}$, because oxygen is removed from it"],
      r"Oxidation was first defined as the addition of oxygen. Hydrogen takes up oxygen and becomes water, so it is oxidised. $\ce{Fe3O4}$ loses oxygen and is reduced. One cannot happen without the other: this is why such reactions are called redox reactions.",
      only(hydrogen_gains, iron_gains, "H" in parse("Fe3O4"), iron_gains))
    steps = ((ox("H2S", "S"), 0), (ox("C2H4", "C"), ox("C2H6", "C")), (ox("HgO", "Hg"), 0), (ox("FeCl3", "Fe"), ox("FeCl2", "Fe")))
    q("11-07.1", 2, "In which reaction is the first substance oxidised, although no oxygen is added to it?",
      [r"$\ce{H2S + Cl2 -> 2HCl + S}$", r"$\ce{C2H4 + H2 -> C2H6}$", r"$\ce{2HgO -> 2Hg + O2}$", r"$\ce{2FeCl3 + H2 -> 2FeCl2 + 2HCl}$"],
      r"Removing hydrogen is also oxidation, so $\ce{H2S}$ is oxidised to S. In the other reactions the first substance is reduced: ethene gains hydrogen, the Hg in $\ce{HgO}$ loses oxygen, and $\ce{FeCl3}$ loses the electronegative element chlorine.",
      only(*(after > before for before, after in steps)))
    tin = ox("SnCl4", "Sn") > ox("SnCl2", "Sn")
    mercury = ox("Hg2Cl2", "Hg") < ox("HgCl2", "Hg")
    q("11-07.1", 2, r"What happens in the reaction $\ce{2HgCl2 + SnCl2 -> Hg2Cl2 + SnCl4}$?",
      [r"$\ce{SnCl2}$ is oxidised, because chlorine, an electronegative element, is added to it", r"$\ce{SnCl2}$ is reduced, because chlorine, an electronegative element, is added to it",
       r"$\ce{HgCl2}$ is oxidised, because mercury, an electropositive element, is added to it", "Nothing is oxidised or reduced, because no oxygen or hydrogen takes part"],
      r"Adding an electronegative element is oxidation, whether it is oxygen, chlorine or sulphur. $\ce{SnCl2}$ gains chlorine and is oxidised. In $\ce{Hg2Cl2}$ there is more mercury for each chlorine atom than in $\ce{HgCl2}$, so $\ce{HgCl2}$ is reduced.",
      only(tin, not tin, not mercury, not tin and not mercury))
    lost = 5.4 / 27 * 3
    q("11-07.2", 2, r"5.4 g of aluminium reacts completely with excess copper(II) sulphate solution: $\ce{2Al + 3Cu^2+ -> 2Al^3+ + 3Cu}$. How many moles of electrons pass from aluminium to copper ions? (Al = 27)",
      ["0.60 mol", "0.20 mol", "0.40 mol", "1.2 mol"],
      r"$\ce{Al -> Al^3+ + 3e-}$. 5.4 g is $\dfrac{5.4}{27}=0.20$ mol of Al, and each atom loses 3 electrons: $0.60$ mol. Check with copper: 0.30 mol of $\ce{Cu^2+}$ takes 2 electrons each, which is also 0.60 mol.",
      only(*(isclose(e, lost) and isclose(e / 2, 0.20 * 3 / 2) for e in (0.6, 0.2, 0.4, 1.2))))
    fits = [order for order in permutations("PQRS") if order.index("P") < order.index("Q") and order.index("R") < order.index("P") and order.index("S") < order.index("R")]
    claims = ("S > R > P > Q", "Q > P > R > S", "P > Q > R > S", "R > S > P > Q")
    q("11-07.2", 2, "Four metals form 2+ ions. Metal P placed in a solution of Q nitrate becomes coated with Q. Nothing happens when P is placed in a solution of R nitrate, or when R is placed in a solution of S nitrate. What is the order of the tendency to lose electrons? (The four tendencies are all different.)",
      list(claims),
      r"A metal passes electrons to the ions of a metal with a smaller tendency to lose electrons. P gives electrons to $\ce{Q^2+}$, so P > Q. P cannot give electrons to $\ce{R^2+}$, so R > P. R cannot give electrons to $\ce{S^2+}$, so S > R. Zinc, copper and silver are ordered in the same way: Zn > Cu > Ag.",
      only(*(fits == [tuple(c.split(" > "))] for c in claims)))
    hydride = ox("CaH2", "H", Ca=2)
    q("11-07.2", 2, r"What is the role of hydrogen in the reaction $\ce{Ca + H2 -> CaH2}$?",
      ["It gains electrons and is the oxidising agent", "It gains electrons and is the reducing agent", "It loses electrons and is the reducing agent", "It loses electrons and is the oxidising agent"],
      r"Calcium hydride is ionic: $\ce{Ca^2+}$ and two $\ce{H-}$ ions. $\ce{Ca -> Ca^2+ + 2e-}$ and $\ce{H2 + 2e- -> 2H-}$. Hydrogen accepts electrons, so it is reduced, and it is the oxidising agent. With non-metals such as oxygen, hydrogen is the reducing agent, but not with very electropositive metals.",
      only(*((hydride < 0) == gains and (hydride < 0) == oxidant for gains, oxidant in ((True, True), (True, False), (False, False), (False, True)))))
    e_zn, e_ag = -0.76, 0.80
    q("11-07.4", 2, r"A zinc rod in $\ce{Zn^2+}$ solution and a silver rod in $\ce{Ag+}$ solution are joined by a wire and a salt bridge. $E^\circ$ is $-0.76$ V for $\ce{Zn^2+/Zn}$ and $+0.80$ V for $\ce{Ag+/Ag}$. What happens under standard conditions when the switch is closed?",
      ["Electrons flow through the wire from zinc to silver, and the silver rod gets heavier", "Electrons flow through the wire from silver to zinc, and the zinc rod gets heavier",
       "Electrons flow through the salt bridge from zinc to silver, and the silver rod gets heavier", "Electrons flow through the wire from zinc to silver, and the zinc rod gets heavier"],
      r"The couple with the lower potential gives electrons: $\ce{Zn -> Zn^2+ + 2e-}$, so the zinc rod dissolves slowly. The electrons travel through the wire to the silver rod, where $\ce{Ag+ + e- -> Ag}$ is deposited. In the salt bridge ions move, not electrons.",
      only(e_zn < e_ag, e_ag < e_zn, "electron" in ("cation", "anion"), e_zn < e_ag and e_ag < e_zn))
    e0 = {"X": -0.40, "Y": 0.15, "Z": -2.90}
    q("11-07.4", 1, r"The standard electrode potentials of three metal couples are $\ce{X^2+/X}$ $-0.40$ V, $\ce{Y^2+/Y}$ $+0.15$ V and $\ce{Z^2+/Z}$ $-2.90$ V. Which of the metals can reduce $\ce{H+}$ ions to $\ce{H2}$ under standard conditions?",
      ["X and Z only", "Y only", "Z only", "X, Y and Z"],
      r"The potential of $\ce{H+/H2}$ is 0.00 V. A couple with a negative potential is a stronger reducing agent than $\ce{H+/H2}$, so its metal gives electrons to $\ce{H+}$. This is true of X and Z. Y has a positive potential and does not react with $\ce{H+}$. Z is the strongest reducing agent of the three.",
      only(*({m for m, e in e0.items() if e < 0} == set(c) for c in ("XZ", "Y", "Z", "XYZ"))))

    # ------------------------------------------------------------ 8 Organic Chemistry - Basic Principles
    all_hybrids = lambda s: {Mol(s).hybrid(i) for i in range(len(Mol(s).atoms))}
    q("11-08.2", 1, "In which molecule do all the atoms lie in one plane?",
      [S(s) for s in ("C=C", "CC", "CC=C", "CC#C")],
      r"The bonds of an $sp^2$ carbon lie in one plane, and the $\pi$ bond of ethene stops the two halves from turning. Any $sp^3$ carbon is tetrahedral, so a $\ce{CH3}$ group always has hydrogen atoms outside the plane. Ethane, propene and propyne each contain a $\ce{CH3}$ group.",
      only(*("sp3" not in all_hybrids(s) for s in ("C=C", "CC", "CC=C", "CC#C"))))
    s_part = {"sp": 1 / 2, "sp2": 1 / 3, "sp3": 1 / 4}

    def middle(smiles):
        """s-character of the two carbon atoms of the C-C single bond between C2 and C3, added."""
        m = Mol(smiles)
        assert m.bonds[1][2] == 1
        return s_part[m.hybrid(1)] + s_part[m.hybrid(2)]

    dienes = ("C#CC#C", "C=CC=C", "CCC=C", "CCCC")
    q("11-08.2", 2, "In which molecule is the single bond between the second and the third carbon atom the shortest?",
      [S(s) for s in dienes],
      r"An s orbital is closer to the nucleus than a p orbital, so more s-character gives shorter bonds. In butadiyne this bond joins two $sp$ carbon atoms (50% s each). In buta-1,3-diene it joins two $sp^2$ carbon atoms, in but-1-ene one $sp^3$ and one $sp^2$, and in butane two $sp^3$ carbon atoms.",
      only(*(middle(s) == max(map(middle, dienes)) for s in dienes)))
    ketone = Mol("CC(C)C(=O)C=C").formula()
    q("11-08.3", 1, f"What is the molecular formula of the compound with this bond-line structure?\n{S('CC(C)C(=O)C=C')}",
      [r"$\ce{C6H10O}$", r"$\ce{C6H12O}$", r"$\ce{C5H8O}$", r"$\ce{C6H8O}$"],
      r"Every corner and every free end of a line is a carbon atom: 6 here. Each carbon carries enough hydrogen atoms to have four bonds. The structure is $\ce{(CH3)2CHCOCH=CH2}$, with $3+3+1+0+1+2=10$ H atoms. A saturated compound $\ce{C6H14O}$ would have 4 more H atoms: 2 fewer for each of C=O and C=C.",
      only(*(parse(f) == ketone for f in ("C6H10O", "C6H12O", "C5H8O", "C6H8O"))))
    built = Mol("CCCCCC")  # chain numbered from the CH= end: C1=C2, OH on C3, methyl on C5
    built.join(0, 1, 2)
    for place, atom in ((2, "O"), (4, "C")):
        built.atoms.append(atom)
        built.bonds.append({})
        built.join(place, len(built.atoms) - 1, 1)
    drawings = ("CC(C)CC(O)C=C", "CC(C)C(O)CC=C", "CC(C)CC(O)CC", "CC(C)CCOC=C")
    q("11-08.3", 2, r"Which bond-line structure shows the compound $\ce{(CH3)2CHCH2CH(OH)CH=CH2}$?",
      [S(s) for s in drawings],
      r"Read the formula from the left: a carbon with two methyl groups, then $\ce{CH2}$, then a carbon with OH, then $\ce{CH=CH2}$. So there is one $\ce{CH2}$ between the branch and the C–OH carbon, and the double bond is on the next carbon after it. The oxygen is an OH group, not part of the chain.",
      only(*(Mol(s).key() == built.key() for s in drawings)))
    hetero = lambda s: any(Mol(s).atoms[i].upper() in "NOS" for i in Mol(s).ring_atoms())
    cycles = ("C1CCOC1", "C1=CC=NC=C1", "C1=COC=C1", "C1CCCCC1")
    q("11-08.4", 2, "Which compound is heterocyclic but NOT aromatic?",
      [S(s) for s in cycles],
      r"A heterocyclic ring contains at least one atom other than carbon. Tetrahydrofuran has an oxygen atom in the ring and only single bonds, so it behaves like an open-chain ether. Pyridine and furan are heterocyclic and have 6 $\pi$ electrons round the ring, so they are aromatic. Cyclohexane contains only carbon in its ring.",
      only(*(hetero(s) and not aromatic(s) for s in cycles)))

    def groups(smiles):
        """The functional groups of a small molecule."""
        m, found = Mol(smiles), set()
        for i, a in enumerate(m.atoms):
            if a == "O" and 2 not in m.bonds[i].values():
                carbons = list(m.bonds[i])
                acyl = any(m.atoms[k] == "O" and o == 2 for c in carbons for k, o in m.bonds[c].items())
                ring = any(o == 2 and c in m.ring_atoms() for c in carbons for o in m.bonds[c].values())
                found.add(("acid" if acyl else "phenol" if ring else "alcohol") if m.h(i) else "ester" if acyl else "ether")
            elif a == "C":
                partners = [m.atoms[k] for k, o in m.bonds[i].items() if o == 2]
                single = [m.atoms[k] for k, o in m.bonds[i].items() if o == 1]
                if "O" in partners and "O" not in single:
                    found.add("aldehyde" if m.h(i) else "ketone")
                elif "C" in partners and i not in m.ring_atoms():
                    found.add("alkene")
        return found

    series = (("CC=O", "CCC=O"), ("CO", "COC"), ("CC(=O)O", "CC(=O)OC"), ("C=C", "CC"))
    differ = lambda a, b: {k: n for k, n in (Mol(b).formula() - Mol(a).formula()).items()}
    q("11-08.4", 1, "Which two compounds are neighbouring members of one homologous series?",
      [r"$\ce{CH3CHO}$ and $\ce{CH3CH2CHO}$", r"$\ce{CH3OH}$ and $\ce{CH3OCH3}$", r"$\ce{CH3COOH}$ and $\ce{CH3COOCH3}$", r"$\ce{CH2=CH2}$ and $\ce{CH3CH3}$"],
      r"Neighbouring members of a series differ by $\ce{CH2}$ and have the same functional group. Ethanal and propanal are both aldehydes. Methanol and methoxymethane also differ by $\ce{CH2}$, but one is an alcohol and the other an ether. Ethanoic acid is an acid, and methyl ethanoate is an ester. Ethene and ethane differ by $\ce{H2}$.",
      only(*(differ(a, b) == {"C": 1, "H": 2} and groups(a) == groups(b) for a, b in series)))
    vanillin = "COC1=C(O)C=CC(C=O)=C1"
    q("11-08.4", 2, f"Which functional groups are attached to the benzene ring in vanillin?\n{S(vanillin)}",
      ["Aldehyde, ether and phenolic OH", "Ketone, ether and phenolic OH", "Carboxylic acid and ether", "Aldehyde and ester"],
      r"$\ce{-CHO}$ is an aldehyde group: its C=O carbon carries a hydrogen atom. In a ketone it would be joined to two carbon atoms. $\ce{-OCH3}$ is an ether group, and an OH group on a benzene ring is phenolic. A carboxylic acid or an ester would need a C=O and an O on the same carbon atom.",
      only(*(groups(vanillin) == g for g in ({"aldehyde", "ether", "phenol"}, {"ketone", "ether", "phenol"}, {"acid", "ether"}, {"aldehyde", "ester"}))))

    def alkane_name(smiles):
        """(length of the main chain, positions of the methyl groups) for an alkane with methyl branches only."""
        m, best = Mol(smiles), []
        def walk(path):
            best.append(path)
            for j in m.bonds[path[-1]]:
                if j not in path:
                    walk(path + [j])
        for i in range(len(m.atoms)):
            walk([i])
        size = max(map(len, best))
        return size, min(sorted(n + 1 for n, i in enumerate(p) for j in m.bonds[i] if j not in p) for p in best if len(p) == size)

    q("11-08.5", 2, r"What is the IUPAC name of $\ce{CH3-CH(C2H5)-CH2-CH(CH3)-CH3}$?",
      ["2,4-Dimethylhexane", "3,5-Dimethylhexane", "4-Ethyl-2-methylpentane", "2-Ethyl-4-methylpentane"],
      r"Look for the longest chain first. It runs through the ethyl group: $\ce{CH3CH2-CH(CH3)-CH2-CH(CH3)-CH3}$, with 6 carbon atoms. Two methyl groups are on it. Counting from one end gives 3,5 and from the other end 2,4. The lower set, 2,4, is correct.",
      only(*(alkane_name("CC(CC)CC(C)C") == n for n in ((6, [2, 4]), (6, [3, 5]), (5, [2, 4]), (5, [2, 4, 4])))))
    rank = ["acid", "ester", "aldehyde", "ketone", "alcohol", "alkene"]
    hydroxy = groups("OCCC(=O)C")
    senior = min(hydroxy, key=rank.index)
    from_end = min(3, 2)  # the C=O carbon is number 3 from the OH end and number 2 from the other end
    q("11-08.5", 2, r"What is the IUPAC name of $\ce{HOCH2CH2COCH3}$?",
      ["4-Hydroxybutan-2-one", "1-Hydroxybutan-3-one", "3-Oxobutan-1-ol", "4-Hydroxybutanal"],
      "The molecule has an OH group and a ketone group. In the order of priority a ketone comes before an alcohol, so the name ends in -one and OH becomes the prefix hydroxy. The chain is numbered so that C=O gets the lower number, 2. OH is then on C4. An aldehyde would have CHO at the end of the chain.",
      only(*(senior == end and place == from_end for end, place in (("ketone", 2), ("ketone", 3), ("alcohol", 1), ("aldehyde", 1)))))

    def split_carbon(smiles):
        """Numbers of carbon atoms on the two sides of an ether oxygen."""
        m = Mol(smiles)
        o = m.atoms.index("O")
        return sorted(len(m.reach(c, (o, c))) for c in m.bonds[o])

    twins = (("CCOCC", "COCCC"), ("CCOCC", "CCCCO"), ("CCCCO", "CCC(C)O"), ("CCCC", "CC(C)C"))
    q("11-08.6", 2, "Which two compounds are metamers?",
      ["Diethyl ether and methyl propyl ether", "Diethyl ether and butan-1-ol", "Butan-1-ol and butan-2-ol", "Butane and 2-methylpropane"],
      "Metamers have the same molecular formula and the same functional group, but the alkyl chains on the two sides of this group are different: 2 + 2 carbon atoms in one ether and 1 + 3 in the other. The other pairs show functional group isomerism, position isomerism and chain isomerism.",
      only(*(Mol(a).formula() == Mol(b).formula() and groups(a) == groups(b) == {"ether"} and split_carbon(a) != split_carbon(b) for a, b in twins)))
    pka = {r"$\ce{FCH2COOH}$": 2.59, r"$\ce{ClCH2COOH}$": 2.87, r"$\ce{ClCH2CH2COOH}$": 3.98, r"$\ce{CH3COOH}$": 4.76}
    q("11-08.7", 2, "Which of these acids is the strongest?",
      list(pka),
      r"A halogen atom pulls electrons through the $\sigma$ bonds (the $-I$ effect). This spreads out the negative charge of the $\ce{COO-}$ ion and makes it more stable, so the acid is stronger. Fluorine is more electronegative than chlorine. The effect becomes weak very quickly with distance, so chlorine on the next carbon atom helps much less.",
      only(*(v == min(pka.values()) for v in pka.values())))
    contents = {"Thiourea": "CH4N2S", "Urea": "CH4N2O", "Benzenesulphonic acid": "C6H6O3S", "Aniline": "C6H7N"}
    q("11-08.9", 2, r"An organic compound is fused with a small amount of sodium and the product is boiled with water. When $\ce{Fe^3+}$ ions are added to a part of this extract, a blood-red colour appears at once. Which compound could it be?",
      [r"Thiourea, $\ce{(NH2)2CS}$", r"Urea, $\ce{(NH2)2CO}$", r"Benzenesulphonic acid, $\ce{C6H5SO3H}$", r"Aniline, $\ce{C6H5NH2}$"],
      r"The red colour is due to $\ce{[Fe(SCN)]^2+}$. The thiocyanate ion needs carbon, nitrogen and sulphur in the same compound: $\ce{Na + C + N + S -> NaSCN}$. Urea and aniline contain nitrogen but no sulphur (they give $\ce{CN-}$, and Prussian blue in the test for nitrogen). Benzenesulphonic acid contains sulphur but no nitrogen (it gives $\ce{S^2-}$).",
      only(*({"C", "N", "S"} <= set(parse(f)) for f in contents.values())))
    ksp = {"AgCl": 1.8e-10, "AgBr": 5.0e-13, "AgI": 8.3e-17, "AgCN": 6.0e-17, "Ag2S": 6e-51}
    solid_forms = {s: 1e-3 * 1e-2 > ksp[s] for s in ("AgCl", "AgCN")}
    solid_forms["Ag2S"] = 1e-3 * 1e-2 ** 2 > ksp["Ag2S"]
    q("11-08.9", 2, "Before silver nitrate is added to a sodium fusion extract to test for halogens, the extract is boiled with concentrated nitric acid. Why is this necessary if the compound also contains nitrogen or sulphur?",
      ["It removes cyanide and sulphide ions, which also form precipitates with silver ions", "It changes covalently bound halogen into halide ions",
       "It changes the halide ions into free halogen, which reacts with silver ions", "It dissolves the silver halide, so that its colour can be seen"],
      r"Nitrogen and sulphur are present in the extract as $\ce{CN-}$ and $\ce{S^2-}$. Silver ions would give white AgCN and black $\ce{Ag2S}$, which could be mistaken for a silver halide or hide it. Boiling with $\ce{HNO3}$ drives them off as HCN and $\ce{H2S}$. The halogen was already changed into halide ions by the fusion with sodium.",
      only(solid_forms["AgCN"] and solid_forms["Ag2S"], False, not solid_forms["AgCl"], not solid_forms["AgCl"]))
    # AgX + 2 NH3 -> [Ag(NH3)2]+ + X-, with the formation constant of the complex; solubility in 6 M ammonia
    in_ammonia = {x: solve(lambda s: s * s - ksp[x] * 1.6e7 * (6 - 2 * s) ** 2, 0, 3) for x in ("AgCl", "AgBr", "AgI")}
    tested = {"Iodoethane": "AgI", "Chloroethane": "AgCl", "Nitroethane": None, "Ethanethiol": None}
    q("11-08.9", 1, "A compound is fused with sodium. The extract is boiled with nitric acid, and silver nitrate is added. A yellow precipitate forms that does not dissolve in ammonia solution. Which compound was tested?",
      list(tested),
      "The colour and the behaviour in ammonia tell the silver halides apart. AgCl is white and dissolves easily in ammonia. AgBr is pale yellow and dissolves with difficulty. AgI is yellow and does not dissolve. Nitroethane and ethanethiol contain no halogen, so they give no silver halide after boiling with nitric acid.",
      only(*(salt is not None and in_ammonia[salt] < 0.01 for salt in tested.values())))
    carbon, hydrogen = 0.44 / 44 * 12, 0.18 / 18 * 2
    q("11-08.10", 2, r"0.30 g of a compound that contains only carbon, hydrogen and oxygen is burned completely. It gives 0.44 g of $\ce{CO2}$ and 0.18 g of $\ce{H2O}$. What is the percentage of oxygen in the compound? (C = 12, H = 1, O = 16)",
      ["53%", "40%", "47%", "60%"],
      r"C: $\dfrac{12}{44}\times0.44=0.12$ g, which is 40%. H: $\dfrac{2}{18}\times0.18=0.02$ g, which is 6.7%. The oxygen in the products comes partly from the air, so it cannot be used directly. The percentage of oxygen is what is left: $100-40-6.7=53\%$.",
      num((0.30 - carbon - hydrogen) / 0.30 * 100, 53, 40, 47, 60, tol=0.01))

    # ------------------------------------------------------------ 9 Hydrocarbons
    alkane_like = lambda s: Mol(s).formula()["H"] == 2 * Mol(s).formula()["C"] + 2
    four = ("C1CCCCC1", "CCCCCC", "C1CCC=CC1", "C=CCCCC")
    q("11-09.1", 1, r"Which hydrocarbon is saturated, although its formula does not fit $\text{C}_n\text{H}_{2n+2}$?",
      ["Cyclohexane", "Hexane", "Cyclohexene", "Hex-1-ene"],
      r"Saturated means that all carbon–carbon bonds are single bonds. Closing a chain to a ring needs one more C–C bond, so two hydrogen atoms are lost: cyclohexane is $\ce{C6H12}$. Hex-1-ene has the same formula, but it contains a double bond and is unsaturated.",
      only(*(saturated(s) and not alkane_like(s) for s in four)))

    def family(smiles):
        return "aromatic" if aromatic(smiles) else "saturated" if saturated(smiles) else "unsaturated"

    sets = {"Cyclopentane, propyne, naphthalene": ("C1CCCC1", "CC#C", "c1ccc2ccccc2c1"), "Propene, propane, benzene": ("C=CC", "CCC", "c1ccccc1"),
            "Cyclopentane, toluene, cyclohexene": ("C1CCCC1", "Cc1ccccc1", "C1CCC=CC1"), "Cyclohexene, hexane, toluene": ("C1CCC=CC1", "CCCCCC", "Cc1ccccc1")}
    q("11-09.1", 1, "Which list names a saturated, an unsaturated and an aromatic hydrocarbon, in that order?",
      list(sets),
      "Cyclopentane has only single bonds, so it is saturated, even though it is a ring. Propyne has a triple bond. Naphthalene contains two fused benzene rings. Cyclohexene has one double bond in a ring: it is unsaturated but not aromatic. Toluene is aromatic because it contains a benzene ring.",
      only(*([family(s) for s in group_] == ["saturated", "unsaturated", "aromatic"] for group_ in sets.values())))
    q("11-09.1", 2, r"A hydrocarbon molecule has 10 carbon atoms, one ring and two C=C double bonds. What is its molecular formula?",
      [r"$\ce{C10H16}$", r"$\ce{C10H18}$", r"$\ce{C10H20}$", r"$\ce{C10H14}$"],
      r"An open-chain alkane with 10 carbon atoms is $\ce{C10H22}$. The ring takes away 2 H atoms and each double bond takes away 2 more: $22-6=16$. Limonene, which gives oranges their smell, is an example.",
      only(*(Mol("CC1=CCC(CC1)C(C)=C").rings() == 1 and Mol("CC1=CCC(CC1)C(C)=C").pi() == 2 and Mol("CC1=CCC(CC1)C(C)=C").formula() == parse(f) for f in ("C10H16", "C10H18", "C10H20", "C10H14"))))

    def hydrate(smiles):
        """Water added to a terminal alkyne by Markovnikov's rule; the enol then becomes the carbonyl compound."""
        m = Mol(smiles)
        i, j = next((i, j) for i, b in enumerate(m.bonds) for j, o in b.items() if o == 3 and m.h(i) < m.h(j))
        m.join(i, j, 1)
        m.atoms.append("O")
        m.bonds.append({})
        m.join(i, len(m.atoms) - 1, 2)
        return m

    carbonyls = ("CCC(C)=O", "CCCC=O", "CCC(C)O", "CCCCO")
    q("11-09.4", 2, "What is the product when but-1-yne is warmed with dilute sulphuric acid and mercuric sulphate at 333 K?",
      ["Butan-2-one", "Butanal", "Butan-2-ol", "Butan-1-ol"],
      r"One molecule of water adds to the triple bond. By Markovnikov's rule, OH goes to the carbon with fewer hydrogen atoms: $\ce{CH3CH2C(OH)=CH2}$. This enol is not stable. A hydrogen atom moves from oxygen to carbon and butan-2-one, $\ce{CH3CH2COCH3}$, forms. Only ethyne gives an aldehyde.",
      only(*(hydrate("CCC#C").key() == Mol(s).key() for s in carbonyls)))
    carbon_in = 12.8 / mass("CaC2") * 2  # mol of C atoms that go through ethyne into benzene
    q("11-09.4", 2, r"Ethyne made from 12.8 g of calcium carbide, $\ce{CaC2}$, is passed through a red-hot iron tube, where it changes into benzene. What is the greatest mass of benzene that can form? (Ca = 40, C = 12, H = 1)",
      ["5.2 g", "15.6 g", "2.6 g", "7.8 g"],
      r"$\ce{CaC2 + 2H2O -> C2H2 + Ca(OH)2}$: $\dfrac{12.8}{64}=0.20$ mol of $\ce{CaC2}$ gives 0.20 mol of ethyne. Three molecules of ethyne join to make one of benzene: $\dfrac{0.20}{3}=0.0667$ mol, and $0.0667\times78=5.2$ g. This is cyclic polymerisation.",
      num(carbon_in / 6 * mass("C6H6"), 5.2, 15.6, 2.6, 7.8, tol=0.005))

    def fused(smiles):
        """Number of rings, if all rings are fused into one system (every bond between ring atoms is itself in a ring)."""
        m = Mol(smiles)
        ring = m.ring_atoms()
        joined_up = all(m.in_ring(i, j) for i in range(len(m.atoms)) for j in m.bonds[i])
        return m.rings() if joined_up and len(ring) == len(m.atoms) else 0

    tars = ("c1ccc2c(c1)ccc1cc3ccccc3cc12", "c1ccc2ccccc2c1", "c1ccc(cc1)c1ccccc1", "c1ccc(cc1)C(c1ccccc1)c1ccccc1")
    q("11-09.6", 1, "Which of these hydrocarbons belongs to the group of polynuclear hydrocarbons that contain more than two benzene rings fused together, and are known to cause cancer?",
      [S(s) for s in tars],
      "Fused rings share a side, that is, two carbon atoms. 1,2-Benzanthracene has four fused rings. Naphthalene has only two. In biphenyl and in triphenylmethane the rings are not fused: they are only linked by single bonds.",
      only(*(fused(s) > 2 for s in tars)))
    q("11-09.6", 1, "Tobacco smoke and the smoke of burning coal contain cancer-causing polynuclear hydrocarbons. How do these compounds form?",
      ["The organic material does not burn completely", r"The organic material burns completely to $\ce{CO2}$ and water", "Nitrogen of the air reacts with the hot carbon", "Carbon dioxide and water vapour react with each other in the cool smoke"],
      r"With enough oxygen all the carbon becomes $\ce{CO2}$ and all the hydrogen becomes water. When there is too little oxygen, or the temperature is too low, fragments of the molecules remain. They join to form soot and hydrocarbons with several fused benzene rings.",
      "NCERT 11-09.6: are formed on incomplete combustion of")
    q("11-09.6", 2, "How do carcinogenic polynuclear hydrocarbons cause cancer after they enter the body?",
      ["Reactions in the body change them, and in the end DNA is damaged", "They bind to haemoglobin, so that the blood cannot carry oxygen", "They dissolve in the blood and make it strongly acidic", "They are broken down completely, and the heat released kills the cells"],
      "The hydrocarbons themselves are not very reactive. The body changes them in several biochemical steps, and the products can react with DNA. Damaged DNA can make cells divide without control, which is cancer. Binding to haemoglobin is how carbon monoxide acts as a poison.",
      "NCERT 11-09.6: and finally damage DNA and cause cancer.")
