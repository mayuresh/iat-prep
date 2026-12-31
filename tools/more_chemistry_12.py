"""More Chemistry questions, Class 12: at least 3 for every topic. Rules: tools/question_bank.py."""
import re
from collections import Counter
from math import exp, sqrt

from question_bank import num, only

# ---------------------------------------------------------------- Helpers
R = 8.314
FARADAY = 96500
MASS = {"H": 1, "C": 12, "N": 14, "O": 16, "Na": 23, "Mg": 24, "S": 32, "Cl": 35.5, "Ca": 40, "Br": 80, "I": 127}
NOBLE = (2, 10, 18, 36, 54, 86, 118)


def core(z):
    """Electrons in the noble gas core of element z."""
    return max(n for n in NOBLE if n < z)


def block(z):
    """(block, series) from the order in which subshells fill, ignoring small exceptions."""
    left = z
    for n, l in sorted(((n, l) for n in range(1, 9) for l in range(min(n, 4))), key=lambda s: (sum(s), s[0])):
        room = 4 * l + 2
        if left <= room:
            return "spdf"[l], n
        left -= room


def d_count(z, charge):
    """d electrons of a transition metal ion (outer s electrons are lost first)."""
    return z - core(z) - charge


def unpaired(electrons, orbitals):
    return electrons if electrons <= orbitals else 2 * orbitals - electrons


def molar(formula):
    return sum(MASS[s] * int(n or 1) for s, n in re.findall(r"([A-Z][a-z]?)(\d*)", formula))


class Mol:
    """A small molecule from a simple SMILES string: atoms, bonds and implicit hydrogens."""
    TOKEN = re.compile(r"(Cl|Br|[BCNOSFI]|[cno])|([=#])|(\()|(\))|(\d)")
    VALENCE = {"C": 4, "N": 3, "O": 2, "S": 2, "F": 1, "Cl": 1, "Br": 1, "I": 1}

    def __init__(self, smiles):
        self.atoms, self.bonds = [], []
        last, order, stack, rings = None, 1, [], {}
        tokens = list(self.TOKEN.finditer(smiles))
        assert "".join(t[0] for t in tokens) == smiles, smiles
        for t in tokens:
            if t[1]:
                self.atoms.append(t[1])
                self.bonds.append({})
                i = len(self.atoms) - 1
                if last is not None:
                    self.join(last, i, order)
                last, order = i, 1
            elif t[2]:
                order = "-=#".index(t[2]) + 1
            elif t[3]:
                stack.append(last)
            elif t[4]:
                last = stack.pop()
            elif t[5] in rings:
                self.join(last, rings.pop(t[5]), order)
                order = 1
            else:
                rings[t[5]] = last

    def join(self, i, j, order):
        if self.atoms[i].islower() and self.atoms[j].islower():
            order = 1.5
        self.bonds[i][j] = self.bonds[j][i] = order

    def h(self, i):
        return int(self.VALENCE[self.atoms[i].capitalize()] - sum(self.bonds[i].values()))

    def formula(self):
        count = Counter(a.capitalize() for a in self.atoms)
        count["H"] = sum(map(self.h, range(len(self.atoms))))
        return {k: v for k, v in count.items() if v}

    def next_to(self, i, symbols="Cc"):
        return [j for j in self.bonds[i] if self.atoms[j] in symbols]

    def find(self, symbol):
        return [i for i, a in enumerate(self.atoms) if a == symbol]


def formula(smiles):
    return Mol(smiles).formula()


def key(smiles):
    """The same value for two SMILES strings of the same constitution."""
    m = Mol(smiles)
    label = {i: hash((a, m.h(i))) for i, a in enumerate(m.atoms)}
    for _ in range(12):
        label = {i: hash((label[i], tuple(sorted((label[j], o) for j, o in m.bonds[i].items())))) for i in label}
    return tuple(sorted(label.values()))


def chain(length, groups, double=0):
    """SMILES of a carbon chain with groups {position: [SMILES branches]} and perhaps a double bond after an atom."""
    return "".join("C" + "".join(f"({g})" for g in groups.get(i, [])) + ("=" if i == double else "") for i in range(1, length + 1))


def named(smiles, *names):
    """only() for names: each name is (chain arguments, does it follow the numbering rules); one name must fit both."""
    return only(*(key(chain(*args)) == key(smiles) and allowed for args, allowed in names))


def degree(smiles, atom):
    """For a halide or alcohol: (carbons on the C that holds `atom`, is that C part of a multiple bond or ring c)."""
    m = Mol(smiles)
    for x in m.find(atom):
        for c in m.next_to(x):
            return len(m.next_to(c)), m.atoms[c] == "c" or max(m.bonds[c].values()) > 1


def amine_degree(smiles):
    m = Mol(smiles)
    return [len(m.next_to(n)) for n in m.find("N")]


def add(q):
    chapter_1(q)
    chapter_2(q)
    chapter_3(q)
    chapter_4(q)
    chapter_5(q)
    chapter_6(q)
    chapter_7(q)
    chapter_8(q)
    chapter_9(q)
    chapter_10(q)


# ---------------------------------------------------------------- 1 Solutions
def chapter_1(q):
    q("12-01.1", 1, "In which of these solutions is the solute a gas and the solvent a solid?",
      ["Hydrogen in palladium", "Camphor in nitrogen", "Carbon dioxide in water", "Copper in gold"],
      "The solvent decides the state of the solution. Palladium metal takes up hydrogen gas and stays solid. Camphor in nitrogen is a solid in a gas, carbon dioxide in water is a gas in a liquid, and copper in gold is a solid in a solid.",
      "NCERT 12-01.1: Gas Solid Solution of hydrogen in palladium")
    q("12-01.1", 2, "A jeweller melts together 30 g of gold, 10 g of silver and 5 g of copper. The liquid is stirred well and cooled to a uniform solid. How is this alloy best described?",
      ["A solid solution with gold as the solvent", "A liquid solution with gold as the solvent", "A solid solution with copper as the solvent", "Not a solution, because no liquid is present"],
      "A solution is any homogeneous mixture, so it can be a solid. The component present in the largest amount, here gold, is the solvent, and the solution has the same physical state as the solvent. Melting was only a way to mix the metals.",
      "NCERT 12-01.1: component that is present in the largest quantity is known as solvent")
    q("12-01.1", 1, "Which of these mixtures is a solution?",
      ["Brass", "Milk", "Smoke", "Muddy water"],
      "In a solution the composition and the properties are the same everywhere, down to the size of molecules or atoms. Brass is a uniform mixture of copper and zinc atoms. Milk contains droplets of fat, smoke contains specks of solid, and muddy water contains particles of soil.",
      "NCERT 12-01.1: composition and properties are uniform throughout the mixture")

    q("12-01.2", 2, r"Concentrated hydrochloric acid contains 36.5% HCl by mass and has a density of $1.20\ \text{g mL}^{-1}$. What is its molarity? (HCl $=36.5\ \text{g mol}^{-1}$)",
      ["12.0 M", "10.0 M", "15.7 M", "8.3 M"],
      "One litre of the acid has a mass of 1200 g. Of this, 36.5% is HCl: 438 g, which is 12.0 mol. If the density is forgotten, the answer comes out as 10.0. The value 15.7 is the molality (10.0 mol in 63.5 g of water).",
      num(1.20 * 0.365 / molar("HCl") * 1000, 12.0, 10.0, 15.7, 8.3))
    q("12-01.2", 1, r"An aqueous solution of urea is warmed from 20 °C to 60 °C in a closed bottle. No water escapes. How do its molarity and molality change?",
      ["The molarity falls and the molality stays the same", "The molarity stays the same and the molality falls", "Both of them fall", "Both of them stay the same"],
      "Molarity uses the volume of the solution, and the liquid expands when it is warmed, so there are fewer moles in each litre. Molality uses the mass of the solvent, and mass does not depend on temperature.",
      "NCERT 12-01.2: are independent of temperature, whereas molarity is a function of temperature")
    q("12-01.2", 2, r"The mole fraction of glucose in an aqueous solution is 0.10. What is the molality of the solution? (Molar masses: glucose $180\ \text{g mol}^{-1}$, water $18\ \text{g mol}^{-1}$)",
      [r"$6.2\ \text{mol kg}^{-1}$", r"$5.6\ \text{mol kg}^{-1}$", r"$2.9\ \text{mol kg}^{-1}$", r"$0.11\ \text{mol kg}^{-1}$"],
      r"Take 1 mol of solution: 0.10 mol of glucose and 0.90 mol of water. The water has a mass of $0.90\times18=16.2$ g. Molality $=\dfrac{0.10}{0.0162}=6.2\ \text{mol kg}^{-1}$. Dividing by the mass of the whole solution would give 2.9, which is wrong: molality uses the mass of the solvent only.",
      num(1000 / 18 / (1 / 0.10 - 1), 6.2, 5.6, 2.9, 0.11, tol=0.01))

    q("12-01.3", 1, "Which change makes nitrogen gas much more soluble in water but has almost no effect on the solubility of sugar in water?",
      ["Increasing the pressure of the gas above the solution", "Raising the temperature of the solution", "Lowering the temperature of the solution", "Stirring the solution faster"],
      "The solubility of a gas is proportional to its partial pressure (Henry's law). Solids and liquids are almost incompressible, so pressure hardly matters for a solid solute. Cooling would help nitrogen too, but it also makes sugar less soluble. Stirring only makes dissolving faster.",
      "NCERT 12-01.3: Pressure does not have any significant effect on solubility of solids in")
    q("12-01.3", 2, r"Henry's law constant $K_H$ of oxygen in water is 34.9 kbar at 293 K and 46.8 kbar at 303 K. A pond is saturated with oxygen from the air at 293 K. It is slowly warmed to 303 K while the partial pressure of oxygen stays the same. About what percentage of the dissolved oxygen escapes?",
      ["25%", "34%", "75%", "12%"],
      r"$x=\dfrac{p}{K_H}$, so at the same $p$ the amount that stays is $\dfrac{34.9}{46.8}=0.75$ of the original. About 25% escapes. A larger $K_H$ means a lower solubility: this is why fish find it harder to breathe in warm water.",
      num((1 / 34.9 - 1 / 46.8) / (1 / 34.9), 0.25, 0.34, 0.75, 0.12, tol=0.03))

    q("12-01.4", 2, "The vapour pressure of pure water at 298 K is 23.8 mm Hg. 1.0 mol of urea, which is not volatile, is dissolved in 9.0 mol of water. What is the vapour pressure of the solution at 298 K?",
      ["21.4 mm Hg", "2.4 mm Hg", "23.8 mm Hg", "26.4 mm Hg"],
      r"Only water is in the vapour. By Raoult's law $p=x_{\text{water}}\,p^0=\dfrac{9.0}{10.0}\times23.8=21.4$ mm Hg. The value 2.4 mm Hg is the lowering of the vapour pressure, not the vapour pressure itself.",
      num(23.8 - 23.8 * 1 / (1 + 9), 21.4, 2.4, 23.8, 26.4, tol=0.002))
    q("12-01.4", 2, r"Liquids A and B form an ideal solution. At a fixed temperature the total vapour pressure (in mm Hg) is $p=120+80\,x_B$, where $x_B$ is the mole fraction of B in the liquid. What are the vapour pressures of the pure liquids?",
      ["A: 120 mm Hg, B: 200 mm Hg", "A: 120 mm Hg, B: 80 mm Hg", "A: 200 mm Hg, B: 120 mm Hg", "A: 80 mm Hg, B: 200 mm Hg"],
      r"Pure A means $x_B=0$, so $p_A^0=120$. Pure B means $x_B=1$, so $p_B^0=120+80=200$. In general $p=p_A^0+(p_B^0-p_A^0)\,x_B$, so the slope 80 is the difference between the two vapour pressures.",
      only(*(all(abs(a * (1 - x) + b * x - (120 + 80 * x)) < 1e-9 for x in (0.2, 0.5, 0.9)) for a, b in ((120, 200), (120, 80), (200, 120), (80, 200)))))

    q("12-01.5", 2, r"When 50 mL of liquid A is mixed with 50 mL of liquid B, the mixture becomes cooler and its volume is 101 mL. What does this show?",
      ["A–B attractions are weaker than A–A and B–B attractions, so the deviation from Raoult's law is positive",
       "A–B attractions are weaker than A–A and B–B attractions, so the deviation from Raoult's law is negative",
       "A–B attractions are stronger than A–A and B–B attractions, so the deviation from Raoult's law is positive",
       "A–B attractions are equal to A–A and B–B attractions, so the solution is ideal"],
      r"Heat is taken in ($\Delta_{mix}H>0$) and the volume grows ($\Delta_{mix}V>0$), so the new A–B attractions are weaker than the ones they replace. Molecules then escape more easily, and the vapour pressure is higher than Raoult's law predicts. An ideal solution has $\Delta_{mix}H=0$ and $\Delta_{mix}V=0$.",
      "NCERT 12-01.5: In case of positive deviation from Raoult's law, A-B interactions are weaker than those between A-A or B-B")


# ---------------------------------------------------------------- 2 Electrochemistry
def chapter_2(q):
    q("12-02.1", 2, "A Daniell cell (zinc and copper, emf 1.10 V) and a zinc–silver cell (emf 1.56 V) are joined with their positive poles together and their negative poles together. What happens inside the Daniell cell?",
      ["Copper dissolves and zinc is deposited", "Zinc dissolves and copper is deposited", "Nothing, because the two cells oppose each other", "Zinc and copper both dissolve"],
      "The two emfs oppose each other and the larger one wins: 1.56 V is more than 1.10 V. Current is pushed through the Daniell cell in the reverse direction, so its reaction runs backwards. It now works as an electrolytic cell. The reaction would stop only if the opposing voltage were exactly 1.10 V.",
      only(*((1.10 - 1.56 < 0) == t for t in (True, False)), 1.10 == 1.56, False))
    q("12-02.1", 1, "Which statement is true both for a galvanic cell and for an electrolytic cell?",
      ["Oxidation takes place at the anode", "The anode is the negative electrode", "The cell reaction is spontaneous", "Electrical energy is taken in from outside"],
      "Anode always means the electrode where oxidation takes place. Its sign is different: negative in a galvanic cell, positive in an electrolytic cell. A galvanic cell uses a spontaneous reaction to give electrical energy, and an electrolytic cell uses electrical energy to drive a reaction that is not spontaneous.",
      "NCERT 12-02.2: the half-cell in which oxidation takes place is called anode")
    q("12-02.1", 2, "A variable voltage is connected so that it opposes a Daniell cell of emf 1.1 V. It is raised slowly from 0 to 1.5 V. What happens to the current in the circuit?",
      ["It falls to zero at 1.1 V and then flows in the opposite direction", "It falls to zero at 1.1 V and then stays at zero", "It rises steadily and does not change direction", "It stays constant up to 1.1 V and then stops"],
      "The current depends on the difference between the emf of the cell and the opposing voltage. The difference shrinks to zero at 1.1 V. Above 1.1 V the outside source is the stronger one, so the current and the cell reaction are reversed.",
      "NCERT 12-02.1: potential again starts the reaction but in the opposite direction")

    metals = (0.20, -0.25, 0.80, -0.76)
    q("12-02.2", 2, r"Which metal M deposits copper from a 1 M $\ce{CuSO4}$ solution but does NOT give hydrogen with 1 M HCl? ($E^\circ$ of $\ce{Cu^2+/Cu}$ is +0.34 V)",
      [r"M with $E^\circ(\ce{M^2+/M})=+0.20$ V", r"M with $E^\circ(\ce{M^2+/M})=-0.25$ V", r"M with $E^\circ(\ce{M^2+/M})=+0.80$ V", r"M with $E^\circ(\ce{M^2+/M})=-0.76$ V"],
      r"To reduce $\ce{Cu^2+}$, the metal needs a potential below +0.34 V. To be safe in 1 M acid, it needs a potential above that of $\ce{H+/H2}$, which is 0 V. Only +0.20 V lies between them.",
      only(*(0.34 - e > 0 and not 0.00 - e > 0 for e in metals)))
    q("12-02.2", 1, r"What is the standard emf of the cell $\ce{Ni}|\ce{Ni^2+}(1\ \text{M})||\ce{Ag+}(1\ \text{M})|\ce{Ag}$? ($E^\circ$: $\ce{Ni^2+/Ni}$ −0.25 V, $\ce{Ag+/Ag}$ +0.80 V)",
      ["1.05 V", "1.85 V", "0.55 V", "−1.05 V"],
      r"$E^\circ_{cell}=E^\circ_{right}-E^\circ_{left}=0.80-(-0.25)=1.05$ V. The cell reaction $\ce{Ni + 2Ag+ -> Ni^2+ + 2Ag}$ uses two $\ce{Ag+}$ ions, but a potential is not multiplied: it does not depend on the amount of substance.",
      num(-(-1 * 2 * 0.80 * FARADAY + 2 * -0.25 * FARADAY) / (2 * FARADAY), 1.05, 1.85, 0.55, -1.05))
    q("12-02.2", 2, r"The potential of the standard hydrogen electrode is set at 0 V by agreement. Suppose chemists had chosen $\ce{Cu^2+/Cu}$ as the zero instead. What would the standard potential of $\ce{Zn^2+/Zn}$ be? ($E^\circ$ on the usual scale: $\ce{Cu^2+/Cu}$ +0.34 V, $\ce{Zn^2+/Zn}$ −0.76 V)",
      ["−1.10 V", "−0.42 V", "−0.76 V", "+1.10 V"],
      "Only differences between electrodes can be measured, and these cannot change. Zinc lies 1.10 V below copper, so with copper at zero it would be at −1.10 V. Every potential in the table would become smaller by 0.34 V.",
      num(next(e / 100 for e in range(-300, 300) if e - 0 == round(100 * (-0.76 - 0.34))), -1.10, -0.42, -0.76, 1.10))

    q("12-02.6", 2, r"A lead storage battery delivers a charge of 19300 C. What mass of $\ce{H2SO4}$ is used up? ($\ce{H2SO4}=98\ \text{g mol}^{-1}$, $F=96500\ \text{C mol}^{-1}$)",
      ["19.6 g", "9.8 g", "39.2 g", "4.9 g"],
      r"$\ce{Pb + PbO2 + 2H2SO4 -> 2PbSO4 + 2H2O}$ transfers 2 electrons, so one mole of $\ce{H2SO4}$ is used for each mole of electrons. $\dfrac{19300}{96500}=0.20$ mol, and $0.20\times98=19.6$ g. The acid becomes more dilute, which is why its density shows how well the battery is charged.",
      num(2 * (19300 / FARADAY / 2) * molar("H2SO4"), 19.6, 9.8, 39.2, 4.9))

    q("12-02.7", 2, r"A hydrogen–oxygen fuel cell gives a steady current of 10.0 A for 19300 s. What mass of water does it produce? ($F=96500\ \text{C mol}^{-1}$)",
      ["18 g", "36 g", "9 g", "72 g"],
      r"Charge $=10.0\times19300=193000$ C, which is 2.0 mol of electrons. In $\ce{2H2 + O2 -> 2H2O}$ each molecule of $\ce{H2}$ gives 2 electrons, so 2.0 mol of electrons means 1.0 mol of water: 18 g.",
      num(10.0 * 19300 / FARADAY / 4 * 2 * molar("H2O"), 18, 36, 9, 72))
    q("12-02.7", 2, r"In a hydrogen–oxygen fuel cell the electrolyte is concentrated aqueous NaOH. Which reaction takes place at the cathode?",
      [r"$\ce{O2 + 2H2O + 4e- -> 4OH-}$", r"$\ce{2H2 + 4OH- -> 4H2O + 4e-}$", r"$\ce{O2 + 4H+ + 4e- -> 2H2O}$", r"$\ce{H2 -> 2H+ + 2e-}$"],
      r"Reduction takes place at the cathode, so oxygen gains electrons there. In a strongly alkaline solution there is almost no $\ce{H+}$, so the equation is written with $\ce{H2O}$ and $\ce{OH-}$. Hydrogen is oxidised at the anode, where it uses up the same number of $\ce{OH-}$ ions.",
      "NCERT 12-02.7: Cathode: O2(g) + 2H2O(l ) + 4e–")
    q("12-02.7", 1, "Why can a fuel cell turn a larger part of the energy of a fuel into electricity than a thermal power plant can?",
      ["It turns chemical energy into electrical energy directly, not by way of heat and steam", "It burns the fuel at a much higher temperature", "Its catalyst makes the reaction of the fuel release more energy", "It uses no oxygen, so no energy is needed to heat air"],
      "In a power plant the fuel is burnt, the heat makes steam and the steam turns a turbine. Much of the heat is lost on the way (efficiency about 40%). In a fuel cell the electrons pass from the fuel to the oxygen through a wire (about 70%). A catalyst only makes the electrode reactions faster: it does not change the energy released.",
      "NCERT 12-02.7: etc. directly into electrical energy are called fuel cells")

    q("12-02.8", 2, "When iron rusts in moist air, some spots on its surface act as anodes and others as cathodes. Which reaction takes place at the cathodic spots?",
      [r"$\ce{O2 + 4H+ + 4e- -> 2H2O}$", r"$\ce{Fe -> Fe^2+ + 2e-}$", r"$\ce{Fe^2+ -> Fe^3+ + e-}$", r"$\ce{Fe^2+ + 2e- -> Fe}$"],
      r"Iron loses electrons at the anodic spots. The electrons travel through the metal to the cathodic spots, where oxygen from the air takes them up together with $\ce{H+}$. The $\ce{Fe^2+}$ ions are later oxidised by air to rust, $\ce{Fe2O3.xH2O}$. Acids speed up rusting because they supply $\ce{H+}$.",
      "NCERT 12-02.8: and reduce oxygen in the presence of H+")
    q("12-02.8", 2, r"A buried iron pipe is connected by a wire to a block of magnesium, which corrodes in place of the iron. The block supplies a steady current of 0.10 A. About how long does 2.4 kg of magnesium last? (Mg $=24\ \text{g mol}^{-1}$, $F=96500\ \text{C mol}^{-1}$, 1 year $=3.15\times10^7$ s)",
      ["6 years", "3 years", "12 years", "60 years"],
      r"2.4 kg is 100 mol of Mg. $\ce{Mg -> Mg^2+ + 2e-}$ gives 200 mol of electrons: $200\times96500=1.93\times10^7$ C. Time $=\dfrac{1.93\times10^7}{0.10}=1.93\times10^8$ s, about 6 years. The iron receives electrons, so it is the cathode and does not rust.",
      num(1 / (0.10 * 3.15e7 / (2 * FARADAY) * molar("Mg") / 2400), 6, 3, 12, 60, tol=0.03))


# ---------------------------------------------------------------- 3 Chemical Kinetics
def chapter_3(q):
    ammonia = {"N2": -1, "H2": -3, "NH3": 2}
    q("12-03.1", 1, r"Which relation is correct for the reaction $\ce{N2 + 3H2 -> 2NH3}$?",
      [r"$-\dfrac13\dfrac{\Delta[\ce{H2}]}{\Delta t}=\dfrac12\dfrac{\Delta[\ce{NH3}]}{\Delta t}$", r"$-3\,\dfrac{\Delta[\ce{H2}]}{\Delta t}=2\,\dfrac{\Delta[\ce{NH3}]}{\Delta t}$",
       r"$-\dfrac{\Delta[\ce{N2}]}{\Delta t}=\dfrac{\Delta[\ce{NH3}]}{\Delta t}$", r"$-\dfrac12\dfrac{\Delta[\ce{H2}]}{\Delta t}=\dfrac13\dfrac{\Delta[\ce{NH3}]}{\Delta t}$"],
      r"While 3 mol of $\ce{H2}$ disappear, 2 mol of $\ce{NH3}$ form. Dividing each change by its coefficient gives the same number for every substance: this is the rate of the reaction. The minus sign makes the rate positive for a reactant.",
      only(*(abs(-a * ammonia[x] - b * ammonia[y]) < 1e-9 for a, x, b, y in ((1 / 3, "H2", 1 / 2, "NH3"), (3, "H2", 2, "NH3"), (1, "N2", 1, "NH3"), (1 / 2, "H2", 1 / 3, "NH3")))))
    a = {0: 0.80, 20: 0.50, 40: 0.32}
    q("12-03.1", 2, r"In the reaction $\ce{2A -> B}$ the concentration of A is $0.80\ \text{mol L}^{-1}$ at the start, $0.50\ \text{mol L}^{-1}$ after 20 s and $0.32\ \text{mol L}^{-1}$ after 40 s. What is the average rate of the reaction between 20 s and 40 s?",
      [r"$4.5\times10^{-3}\ \text{mol L}^{-1}\,\text{s}^{-1}$", r"$9.0\times10^{-3}\ \text{mol L}^{-1}\,\text{s}^{-1}$", r"$6.0\times10^{-3}\ \text{mol L}^{-1}\,\text{s}^{-1}$", r"$1.2\times10^{-2}\ \text{mol L}^{-1}\,\text{s}^{-1}$"],
      r"$\text{Rate}=-\dfrac12\dfrac{\Delta[\text{A}]}{\Delta t}=\dfrac12\times\dfrac{0.50-0.32}{20}=4.5\times10^{-3}$. Use only the interval asked for. The factor ½ is there because two A react each time. The rate in the first 20 s was larger, because more A was present.",
      num((a[20] - a[40]) / 2 / (40 - 20), 4.5e-3, 9.0e-3, 6.0e-3, 1.2e-2))

    q("12-03.2", 2, r"For $\ce{2NO(g) + O2(g) -> 2NO2(g)}$ the rate law is: rate $=k[\ce{NO}]^2[\ce{O2}]$. The mixture of NO and $\ce{O2}$ is suddenly compressed to half its volume at the same temperature. How does the initial rate change?",
      ["It becomes 8 times as large", "It becomes 2 times as large", "It becomes 4 times as large", "It becomes 6 times as large"],
      r"Halving the volume doubles both concentrations. The rate changes by $2^2\times2=8$. The overall order is 3, and $2^3=8$. The rate constant $k$ stays the same because the temperature does.",
      num((0.3 / 0.5) ** 2 * (0.7 / 0.5) / (0.3 ** 2 * 0.7), 8, 2, 4, 6))

    q("12-03.5", 2, r"For reactions between large, complicated molecules, the rate is often far smaller than the value $Z_{AB}\,e^{-E_a/RT}$ calculated from the number of collisions and the activation energy. Why?",
      ["In most collisions the molecules do not have the proper orientation", "Large molecules never reach the activation energy", "Large molecules do not collide with each other", "The activation energy becomes larger during the reaction"],
      r"The factor $e^{-E_a/RT}$ already accounts for the energy. A collision also has to bring the reacting groups together, and in a large molecule these are only a small part of the surface. The steric factor $P$, smaller than 1, corrects for this: rate $=PZ_{AB}\,e^{-E_a/RT}$.",
      "NCERT 12-03.5: collision, molecules must be properly oriented")
    q("12-03.5", 1, r"In a gas mixture there are $2.0\times10^{30}$ collisions between A and B in each litre every second. A fraction $1.0\times10^{-10}$ of them have at least the activation energy, and the steric factor is 0.05. How many effective collisions take place in each litre every second?",
      [r"$1.0\times10^{19}$", r"$2.0\times10^{20}$", r"$4.0\times10^{21}$", r"$1.0\times10^{29}$"],
      r"An effective collision needs enough energy and the proper orientation, so multiply by both fractions: $2.0\times10^{30}\times1.0\times10^{-10}\times0.05=1.0\times10^{19}$. Without the steric factor the result would be $2.0\times10^{20}$.",
      num(2.0e30 / (1.0e10 * 20), 1.0e19, 2.0e20, 4.0e21, 1.0e29))
    ea, t1, t2 = 54000, 300, 310
    energy, hits = exp(-ea / R / t2) / exp(-ea / R / t1), sqrt(t2 / t1)
    q("12-03.5", 2, r"A reaction with an activation energy of $54\ \text{kJ mol}^{-1}$ goes about twice as fast when the temperature rises from 300 K to 310 K. What is the main reason?",
      ["About twice as many of the collisions have at least the activation energy", "The molecules collide about twice as often", "The activation energy falls to about half its value", "About twice as many of the collisions have the proper orientation"],
      r"$\dfrac{e^{-E_a/(310R)}}{e^{-E_a/(300R)}}\approx2$, so the fraction of energetic collisions doubles. The speed of the molecules goes up only as $\sqrt{T}$, so the number of collisions grows by less than 2%. The activation energy and the steric factor hardly depend on temperature.",
      only(1.8 < energy < 2.2, hits > 1.8, exp(-ea / 2 / R / t2) / exp(-ea / R / t1) < 2.2, False))


# ---------------------------------------------------------------- 4 The d- and f-Block Elements
def chapter_4(q):
    q("12-04.1", 1, r"The outer electronic configuration of an element is $4d^5\,5s^2$. Where is it in the periodic table?",
      ["Period 5, group 7", "Period 4, group 7", "Period 5, group 5", "Period 5, group 2"],
      r"The highest principal quantum number, 5, gives the period. In the d-block the electrons being added go into the d subshell of the shell before the last one, here $4d$. The group number is the number of $(n-1)d$ and $ns$ electrons together: $5+2=7$. The element is technetium.",
      only(*((max(4, 5), 43 - core(43)) == t for t in ((5, 7), (4, 7), (5, 5), (5, 2)))))
    full = lambda z, *charges: all(d_count(z, c) >= 10 for c in charges)
    q("12-04.1", 1, "Which element belongs to the d-block but is NOT counted as a transition element?",
      ["Zinc", "Copper", "Scandium", "Silver"],
      r"A transition element has an incomplete d subshell in the atom or in one of its common ions. Zinc has $3d^{10}$ in the atom and in $\ce{Zn^2+}$. Copper is $3d^9$ in $\ce{Cu^2+}$, silver is $4d^9$ in $\ce{Ag^2+}$, and scandium has $3d^1$ in the atom.",
      only(full(30, 2), full(29, 1, 2), full(21, 3), full(47, 1, 2)))
    q("12-04.1", 2, r"Which atomic number belongs to an element of the third transition series, in which the $5d$ orbitals are being filled?",
      ["78", "46", "64", "82"],
      r"The third series is lanthanum (57) and then hafnium (72) to mercury (80), so 78 (platinum) belongs to it. 46 is in the $4d$ series. 64 is a lanthanoid, where $4f$ is being filled. 82 (lead) is in the p-block.",
      only(*(block(z) == ("d", 5) for z in (78, 46, 64, 82))))

    atoms = {"Cr": (5, 1), "Mn": (5, 2), "Fe": (6, 2), "V": (3, 2)}
    q("12-04.2", 2, "Which of these atoms has the largest number of unpaired electrons in its ground state?",
      ["Cr ($Z=24$)", "Mn ($Z=25$)", "Fe ($Z=26$)", "V ($Z=23$)"],
      r"Chromium is $3d^5\,4s^1$, not $3d^4\,4s^2$, because $3d$ and $4s$ are close in energy and a half-filled d subshell is especially stable. It has $5+1=6$ unpaired electrons. Mn ($3d^5\,4s^2$) has 5, Fe ($3d^6\,4s^2$) has 4 and V ($3d^3\,4s^2$) has 3.",
      only(*(unpaired(d, 5) + unpaired(s, 1) == max(unpaired(x, 5) + unpaired(y, 1) for x, y in atoms.values()) for d, s in atoms.values())))
    q("12-04.2", 2, r"Which of these has the electronic configuration $[\text{Ar}]\,3d^6$, with no electron in $4s$?",
      [r"$\ce{Fe^2+}$ (Fe: $Z=26$)", r"Cr ($Z=24$)", r"$\ce{Mn+}$ (Mn: $Z=25$)", r"$\ce{Co^2+}$ (Co: $Z=27$)"],
      r"When a d-block atom forms an ion, it loses its $4s$ electrons first. Fe ($3d^6\,4s^2$) becomes $\ce{Fe^2+}$, $3d^6$. The Cr atom and $\ce{Mn+}$ also have 24 electrons, but both are $3d^5\,4s^1$. $\ce{Co^2+}$ is $3d^7$.",
      only(*((d - max(0, c - s), max(0, s - c)) == (6, 0) for d, s, c in ((6, 2, 2), (5, 1, 0), (5, 2, 1), (7, 2, 2)))))
    q("12-04.2", 2, r"The outer configuration of most d-block atoms can be written as $(n-1)d^{1-10}\,ns^{1-2}$. Which element is an exception to this formula?",
      ["Palladium ($Z=46$)", "Silver ($Z=47$)", "Copper ($Z=29$)", "Molybdenum ($Z=42$)"],
      r"Palladium is $4d^{10}\,5s^0$: both electrons that would be in $5s$ are in $4d$, which completes that subshell. Silver ($4d^{10}\,5s^1$), copper ($3d^{10}\,4s^1$) and molybdenum ($4d^5\,5s^1$) have only one electron in the s orbital, but this still fits the formula.",
      "NCERT 12-04.2: except for Pd where its electronic configuration is 4d105s0")

    f = lambda z, charge: z - 54 - charge
    q("12-04.5", 2, "In which pair are both lanthanoid ions colourless and diamagnetic? (Atomic numbers: La 57, Ce 58, Gd 64, Yb 70, Lu 71)",
      [r"$\ce{La^3+}$ and $\ce{Lu^3+}$", r"$\ce{Ce^3+}$ and $\ce{Yb^3+}$", r"$\ce{Gd^3+}$ and $\ce{Lu^3+}$", r"$\ce{La^3+}$ and $\ce{Gd^3+}$"],
      r"Colour and paramagnetism come from a partly filled $4f$ subshell. $\ce{La^3+}$ is $4f^0$ and $\ce{Lu^3+}$ is $4f^{14}$, so neither has an unpaired electron or an f–f transition. $\ce{Ce^3+}$ is $4f^1$, $\ce{Gd^3+}$ is $4f^7$ and $\ce{Yb^3+}$ is $4f^{13}$.",
      only(*(f(x, 3) in (0, 14) and f(y, 3) in (0, 14) for x, y in ((57, 71), (58, 70), (64, 71), (57, 64)))))

    q("12-04.6", 1, "Lanthanoids are found mostly in the +3 state, but uranium, neptunium and plutonium also show states from +4 up to +6 or +7. Why?",
      [r"The $5f$, $6d$ and $7s$ levels are close in energy, so electrons from all of them can be used", r"The $5f$ electrons lie deeper inside the atom than $4f$ electrons do", "These elements are radioactive, so they lose electrons easily", r"Their $5f$ subshell is completely filled"],
      r"The $4f$ electrons of a lanthanoid are buried deep in the atom. In the early actinoids the $5f$ electrons reach further out and have about the same energy as the $6d$ and $7s$ electrons, so they can take part in bonding. Radioactivity is a change in the nucleus and does not set the oxidation state.",
      "NCERT 12-04.6: the fact that the 5f, 6d and 7s levels are of comparable energies")
    q("12-04.6", 2, r"The $\ce{M^3+}$ ions become smaller along both the lanthanoid and the actinoid series. From one element to the next, the change is larger for the actinoids. Why?",
      [r"$5f$ electrons shield each other from the nucleus even less than $4f$ electrons do", r"$5f$ electrons shield each other from the nucleus better than $4f$ electrons do", "The nuclear charge goes up by more than 1 from one actinoid to the next", "Each actinoid has one more shell than the actinoid before it"],
      "Along each series one proton and one f electron are added at every step. If the new electron shielded perfectly, the size would stay the same. Shielding by f electrons is poor, and it is poorest for $5f$, so the pull on the outer electrons grows faster.",
      "NCERT 12-04.6: in this series resulting from poor shielding by 5f electrons")
    q("12-04.6", 2, r"Which actinoid ion has a half-filled $5f$ subshell? (Atomic numbers: Pu 94, Am 95, Cm 96, Bk 97. The radon core has 86 electrons.)",
      [r"$\ce{Cm^3+}$", r"$\ce{Am^3+}$", r"$\ce{Pu^3+}$", r"$\ce{Bk^3+}$"],
      r"The $7s$ and $6d$ electrons are lost first, so the electrons outside the radon core of an $\ce{M^3+}$ ion are all $5f$. $\ce{Cm^3+}$: $96-86-3=7$, half-filled. $\ce{Am^3+}$ has 6, $\ce{Pu^3+}$ has 5 and $\ce{Bk^3+}$ has 8.",
      only(*(2 * (z - core(z) - 3) == 14 for z in (96, 95, 94, 97))))

    q("12-04.7", 1, "Which catalyst is paired with the correct industrial process?",
      [r"$\ce{V2O5}$: oxidation of $\ce{SO2}$ to $\ce{SO3}$", "Iron: hydrogenation of vegetable oils", r"$\ce{TiCl4}$ with a trialkylaluminium: making ammonia from $\ce{N2}$ and $\ce{H2}$", "Nickel: making polythene from ethene"],
      r"$\ce{V2O5}$ is used in the manufacture of sulphuric acid. Iron is the catalyst for ammonia (Haber process), nickel for the hydrogenation of oils and fats, and $\ce{TiCl4}$ with a trialkylaluminium (Ziegler catalyst) for polythene.",
      "NCERT 12-04.7: V2O5 catalyses the oxidation of SO2 in the manufacture of")
    q("12-04.7", 2, r"Titanium dioxide, $\ce{TiO2}$, is a white pigment used in paint, although many compounds of transition metals are coloured. Why is it white? (Ti: $Z=22$)",
      [r"$\ce{Ti^4+}$ has no d electron, so no d–d transition is possible", r"$\ce{Ti^4+}$ has a full d subshell, so no d–d transition is possible", r"$\ce{Ti^4+}$ has one d electron, which absorbs all visible light", "Titanium is not a transition element"],
      r"Ti has the configuration $3d^2\,4s^2$ and loses all four of these electrons: $3d^0$. With no d electron there is no d–d absorption, so all the visible light is reflected. $\ce{Ti^3+}$ compounds ($3d^1$) are coloured. A substance that absorbed all visible light would be black.",
      only(d_count(22, 4) == 0, d_count(22, 4) == 10, d_count(22, 4) == 1, d_count(22, 0) in (0, 10)))
    q("12-04.7", 1, "Which property of silver bromide makes it useful in photographic film?",
      ["Light breaks it down and leaves silver", "It gives out light when it is heated", "It dissolves easily in water", "It conducts electricity as well as silver does"],
      r"Where light falls on the film, a little $\ce{AgBr}$ is changed into silver, and this makes a dark image after developing. Silver bromide is almost insoluble in water, so the unchanged part has to be removed with sodium thiosulphate (hypo).",
      "NCERT 12-04.7: special light-sensitive properties of AgBr")


# ---------------------------------------------------------------- 5 Coordination Compounds
def chapter_5(q):
    q("12-05.1", 1, r"One mole of $\ce{CoCl3.4NH3}$ gives one mole of $\ce{AgCl}$ with excess $\ce{AgNO3}$ solution. In Werner's theory, what are the primary and the secondary valence of cobalt in it?",
      ["Primary 3, secondary 6", "Primary 1, secondary 6", "Primary 3, secondary 4", "Primary 1, secondary 4"],
      r"The primary valence is the oxidation state: three $\ce{Cl-}$ make it 3. Only one chloride can be precipitated, so the other two are bonded directly to cobalt together with the four $\ce{NH3}$: secondary valence $4+2=6$. The compound is $\ce{[CoCl2(NH3)4]Cl}$. The two bonded chlorides satisfy both kinds of valence.",
      only(*((3 * 1, 4 + 3 - 1) == t for t in ((3, 6), (1, 6), (3, 4), (1, 4)))))
    q("12-05.1", 2, "Equal volumes of 0.01 M solutions of these cobalt(III) compounds are compared. Which one conducts electricity best?",
      [r"$\ce{CoCl3.6NH3}$", r"$\ce{CoCl3.5NH3}$", r"$\ce{CoCl3.4NH3}$", r"$\ce{CoCl3.3NH3}$"],
      r"Cobalt(III) always holds six groups. With six $\ce{NH3}$ all three chlorides are free: $\ce{[Co(NH3)6]Cl3}$ gives 4 ions, and the cation has the largest charge (3+). The others are $\ce{[CoCl(NH3)5]Cl2}$ (3 ions), $\ce{[CoCl2(NH3)4]Cl}$ (2 ions) and $\ce{[CoCl3(NH3)3]}$, which gives no ions.",
      only(*((lambda free: (free + 1 if free else 0) == 4)(3 - (6 - n)) for n in (6, 5, 4, 3))))
    q("12-05.1", 2, r"Mohr's salt, $\ce{FeSO4.(NH4)2SO4.6H2O}$, and potassium hexacyanidoferrate(II), $\ce{K4[Fe(CN)6]}$, both contain iron(II). Which solution gives the ordinary tests for $\ce{Fe^2+}$ ions?",
      ["Only the solution of Mohr's salt", r"Only the solution of $\ce{K4[Fe(CN)6]}$", "Both solutions", "Neither solution"],
      r"Mohr's salt is a double salt: in water it breaks up completely into simple ions, including $\ce{Fe^2+}$. $\ce{K4[Fe(CN)6]}$ is a complex: it gives $\ce{K+}$ and $\ce{[Fe(CN)6]^4-}$, and the iron stays bonded to the six $\ce{CN-}$ ligands.",
      "NCERT 12-05.1: dissociate into simple ions completely when dissolved in water")

    q("12-05.2", 1, "Which of these is an ambidentate ligand?",
      [r"$\ce{SCN-}$", r"$\ce{C2O4^2-}$", r"$\ce{NH3}$", r"$\ce{H2NCH2CH2NH2}$"],
      r"An ambidentate ligand has two different donor atoms but uses only one of them at a time. $\ce{SCN-}$ can bond through S or through N. Oxalate and ethane-1,2-diamine use two donor atoms at the same time (didentate), and $\ce{NH3}$ has only one donor atom.",
      "NCERT 12-05.2: SCN– ion can coordinate through the sulphur or nitrogen atom")
    q("12-05.2", 2, "Which of these nickel(II) complexes is the most stable? (en = ethane-1,2-diamine)",
      [r"$\ce{[Ni(en)3]^2+}$", r"$\ce{[Ni(NH3)6]^2+}$", r"$\ce{[Ni(H2O)6]^2+}$", r"$\ce{[NiCl4]^2-}$"],
      r"$\ce{en}$ and $\ce{NH3}$ both bond through nitrogen, but each en holds the metal with two nitrogen atoms and forms a ring (chelate). Such complexes are more stable than similar ones with unidentate ligands. $\ce{H2O}$ and $\ce{Cl-}$ are unidentate too, and they bond to nickel more weakly than $\ce{NH3}$ does.",
      "NCERT 12-05.2: tend to be more stable than similar complexes containing unidentate ligands")

    q("12-05.3", 1, r"What is the IUPAC name of $\ce{K3[CoF6]}$?",
      ["Potassium hexafluoridocobaltate(III)", "Potassium hexafluoridocobalt(III)", "Potassium hexafluoridocobaltate(VI)", "Tripotassium hexafluoridocobaltate(II)"],
      r"Three $\ce{K+}$ mean the complex ion is $\ce{[CoF6]^3-}$. $x-6=-3$, so cobalt is +3. In a negative complex ion the name of the metal ends in -ate. The number of potassium ions is not given in the name, because it follows from the charges.",
      only(*((-3 + 6, True) == t for t in ((3, True), (3, False), (6, True), (2, True)))))
    sulphate = lambda ammines, chlorides, inside_so4, cations, outside_so4, outside_cl: (
        ammines == 5 and chlorides == 1 and not inside_so4 and not outside_cl and cations * (3 - 1) == 2 * outside_so4)
    q("12-05.3", 2, "What is the formula of pentaamminechloridochromium(III) sulphate?",
      [r"$\ce{[Cr(NH3)5Cl]SO4}$", r"$\ce{[Cr(NH3)5(SO4)]Cl}$", r"$\ce{[Cr(NH3)5Cl]2SO4}$", r"$\ce{[Cr(NH3)5Cl]2(SO4)3}$"],
      r"Five $\ce{NH3}$ and one $\ce{Cl-}$ are bonded to $\ce{Cr^3+}$, so the charge of the complex ion is $3-1=+2$. One $\ce{SO4^2-}$ outside the bracket balances it. In $\ce{[Cr(NH3)5(SO4)]Cl}$ the sulphate is a ligand: that is a different compound.",
      only(sulphate(5, 1, 0, 1, 1, 0), sulphate(5, 0, 1, 1, 0, 1), sulphate(5, 1, 0, 2, 1, 0), sulphate(5, 1, 0, 2, 3, 0)))
    q("12-05.3", 2, r"What is the IUPAC name of $\ce{[Ni(H2O)2(en)2]Cl2}$? (en = ethane-1,2-diamine)",
      ["Diaquabis(ethane-1,2-diamine)nickel(II) chloride", "Diaquadi(ethane-1,2-diamine)nickel(II) chloride", "Diaquabis(ethane-1,2-diamine)nickelate(II) chloride", "Diaquabis(ethane-1,2-diamine)nickel(II) dichloride"],
      "The name ethane-1,2-diamine already contains the prefix di, so two of them are written as bis, with the ligand in brackets. The complex ion is positive, so the metal keeps its ordinary name. The number of chloride ions outside the bracket is not stated.",
      "NCERT 12-05.3: then the terms, bis, tris, tetrakis are used")

    q("12-05.6", 3, "In which of these species is the C–O bond the weakest? (Atomic numbers: V 23, Cr 24, Mn 25)",
      [r"$\ce{[V(CO)6]-}$", r"$\ce{[Cr(CO)6]}$", r"$\ce{[Mn(CO)6]+}$", "Free CO"],
      r"The three complexes have the same number of electrons ($3d^6$ metal, six CO). The lower the nuclear charge of the metal, the more easily it gives d electrons back to the empty $\pi^*$ orbitals of CO. $\ce{V-}$ gives the most, and electrons in $\pi^*$ weaken the C–O bond. Free CO receives none.",
      only(*(z == min(z for z, c in ((23, -1), (24, 0), (25, 1)) if z - 18 - c == 6) for z in (23, 24, 25, None))))
    q("12-05.6", 1, r"What are the oxidation state of nickel and the shape of the molecule in $\ce{[Ni(CO)4]}$?",
      ["0, tetrahedral", "0, square planar", "+2, tetrahedral", "+2, square planar"],
      r"CO is a neutral ligand and the molecule has no charge, so nickel is in the zero oxidation state. With $3d^{10}$ the d subshell is full, so nickel uses $sp^3$ orbitals and the shape is tetrahedral. Square planar needs an empty $3d$ orbital, as in $\ce{[Ni(CN)4]^2-}$ with $\ce{Ni^2+}$.",
      "NCERT 12-05.6: Tetracarbonylnickel(0) is tetrahedral")

    q("12-05.7", 2, r"The hardness of water is measured by titration with $\ce{Na2EDTA}$, which reacts 1 : 1 with $\ce{Ca^2+}$ and $\ce{Mg^2+}$. A 50.0 mL sample needs 10.0 mL of 0.0100 M solution. What is the hardness, expressed as mg of $\ce{CaCO3}$ per litre? ($\ce{CaCO3}=100\ \text{g mol}^{-1}$)",
      ["200", "100", "400", "20"],
      r"EDTA used: $0.0100\times10.0=0.100$ mmol, so the sample contains 0.100 mmol of $\ce{Ca^2+}$ and $\ce{Mg^2+}$ together. In one litre this is $0.100\times20=2.00$ mmol, equal to $2.00\times100=200$ mg of $\ce{CaCO3}$. One hexadentate EDTA ion takes up all six places round a metal ion, which is why the ratio is 1 : 1.",
      num(0.0100 * (10.0 / 50.0) * molar("CaCO3") * 1000, 200, 100, 400, 20))
    q("12-05.7", 2, r"In the extraction of gold, the ore is treated with cyanide solution and air, which gives $\ce{[Au(CN)2]-}$. Zinc is then added. What does the zinc do?",
      ["It reduces gold(I) to gold metal", "It oxidises the cyanide ions", "It takes oxygen out of the solution", "It forms an insoluble cyanide with gold"],
      r"$\ce{2[Au(CN)2]- + Zn -> [Zn(CN)4]^2- + 2Au}$. Gold goes from +1 to 0, so it is reduced, and zinc is oxidised to +2. Zinc is the more reactive metal, so it takes the place of gold in the complex.",
      "NCERT 12-05.7: Gold can be separated in metallic form from this solution by the addition of zinc")
    q("12-05.7", 1, r"Chlorophyll, haemoglobin and vitamin $\text{B}_{12}$ are coordination compounds. Which metals are at their centres, in that order?",
      ["Magnesium, iron, cobalt", "Iron, magnesium, cobalt", "Magnesium, cobalt, iron", "Copper, iron, zinc"],
      r"Chlorophyll (photosynthesis) contains magnesium, haemoglobin (oxygen transport) contains iron, and vitamin $\text{B}_{12}$, cyanocobalamin, contains cobalt, as its name shows.",
      "NCERT 12-05.7: pernicious anaemia factor, is a coordination compound of cobalt")


# ---------------------------------------------------------------- 6 Haloalkanes and Haloarenes
def chapter_6(q):
    opts = ["C=CCl", "C=CCCl", "ClCc1ccccc1", "ClC1CCCC1"]
    q("12-06.1", 1, r"In which of these compounds is the chlorine atom bonded to an $sp^2$ hybridised carbon atom?",
      [f"[[smiles:{s}]]" for s in opts],
      r"In chloroethene (vinyl chloride) chlorine is on a carbon atom of the double bond itself: a vinylic halide. In an allylic halide it is on the carbon next to the double bond, in a benzylic halide on the carbon next to the ring, and in chlorocyclopentane on a ring carbon with only single bonds. All of these are $sp^3$.",
      only(*(degree(s, "Cl")[1] for s in opts)))
    opts = ["CC(Br)C(C)C", "BrCCC(C)C", "CCC(C)(C)Br", "CC(C)(C)CBr"]
    q("12-06.1", 1, r"These bromides all have the formula $\ce{C5H11Br}$. Which one is a secondary alkyl bromide?",
      [f"[[smiles:{s}]]" for s in opts],
      r"Count the carbon atoms joined to the carbon that carries bromine. Two of them make the bromide secondary. How branched the rest of the chain is does not matter: a bromide of the type $\ce{R-CH2-Br}$ is primary even if the next carbon carries three methyl groups.",
      only(*(degree(s, "Br")[0] == 2 and formula(s) == {"C": 5, "H": 11, "Br": 1} for s in opts)))

    shown = "C=CC(C)CCl"
    q("12-06.2", 2, f"What is the IUPAC name of this compound?\n[[smiles:{shown}]]",
      ["4-Chloro-3-methylbut-1-ene", "1-Chloro-2-methylbut-3-ene", "4-Chloro-2-methylbut-1-ene", "4-Chloro-3-methylbut-2-ene"],
      "The chain has four carbon atoms. The double bond must get the lowest possible number, so count from its end: but-1-ene. Then methyl is on C3 and chlorine on C4. Counting from the chlorine end would give the double bond number 3, which is wrong.",
      named(shown, ((4, {3: ["C"], 4: ["Cl"]}, 1), True), ((4, {1: ["Cl"], 2: ["C"]}, 3), False), ((4, {2: ["C"], 4: ["Cl"]}, 1), True), ((4, {3: ["C"], 4: ["Cl"]}, 2), True)))
    gem = {key(chain(3, {i: ["Cl", "Cl"]})) for i in (1, 2, 3)}
    q("12-06.2", 2, r"How many of the structural isomers of $\ce{C3H6Cl2}$ are geminal dihalides?",
      ["2", "1", "3", "4"],
      "In a geminal dihalide both halogen atoms are on the same carbon atom: 1,1-dichloropropane and 2,2-dichloropropane. The other two isomers are 1,2-dichloropropane, which is vicinal (neighbouring carbon atoms), and 1,3-dichloropropane, which is neither.",
      num(len(gem), 2, 1, 3, 4))
    q("12-06.2", 1, "What is the IUPAC name of isobutyl chloride?",
      ["1-Chloro-2-methylpropane", "2-Chloro-2-methylpropane", "2-Chlorobutane", "1-Chlorobutane"],
      r"The isobutyl group is $\ce{(CH3)2CH-CH2}$–, so the chlorine is on an end carbon and the methyl branch is on the next one. 2-Chloro-2-methylpropane is tert-butyl chloride, 2-chlorobutane is sec-butyl chloride and 1-chlorobutane is n-butyl chloride.",
      "NCERT 12-07.2: Isobutyl alcohol 2-Methylpropan-1-ol")

    bond = {"F": (139, 452, 1.847), "Cl": (178, 351, 1.860), "Br": (193, 293, 1.830), "I": (214, 234, 1.636)}
    orders = [("I", "Br", "Cl", "F"), ("F", "Cl", "Br", "I"), ("I", "Cl", "Br", "F"), ("Cl", "Br", "I", "F")]
    q("12-06.3", 1, r"Which order of carbon–halogen bond enthalpies in $\ce{CH3X}$ is correct?",
      [" < ".join(rf"$\ce{{C-{x}}}$" for x in o) for o in orders],
      r"From F to I the halogen atom becomes larger, so the bond becomes longer and the orbitals overlap less well. The bond becomes weaker: about 452, 351, 293 and 234 kJ mol⁻¹. This is why iodoalkanes are the most reactive haloalkanes.",
      only(*([bond[x][1] for x in o] == sorted(b[1] for b in bond.values()) for o in orders)))
    charge = {x: mu / d for x, (d, _, mu) in bond.items()}
    q("12-06.3", 2, r"Fluorine is more electronegative than chlorine, but $\ce{CH3Cl}$ (1.86 D) has a slightly larger dipole moment than $\ce{CH3F}$ (1.85 D). Why?",
      ["The C–Cl bond is longer, and this outweighs the smaller charges on its atoms", "The partial charges on the atoms are larger in the C–Cl bond", "The C–F bond is so strong that it is not polar", "Fluorine gives its lone pairs to carbon, so the dipole of the C–F bond points towards carbon"],
      "Dipole moment is charge multiplied by distance. The charges are larger in the C–F bond, but that bond is only 139 pm long. The C–Cl bond is 178 pm long. The two effects nearly cancel, and chlorine wins by a little.",
      only(bond["Cl"][0] > bond["F"][0] and charge["Cl"] < charge["F"], charge["Cl"] > charge["F"], charge["F"] == 0, bond["F"][2] < 0))
    q("12-06.3", 1, r"The ion $\ce{CN-}$ reacts with bromomethane. Which atom of bromomethane does it attack, and why?",
      ["Carbon, because it has a partial positive charge", "Bromine, because it has a partial positive charge", "Carbon, because it has a partial negative charge", "Bromine, because it has a partial negative charge"],
      r"Bromine is more electronegative than carbon, so it pulls the bonding electrons towards itself: $\ce{C}^{\delta+}{-}\ce{Br}^{\delta-}$. The nucleophile $\ce{CN-}$ is rich in electrons and goes to the carbon atom, which is short of them. Bromine leaves as $\ce{Br-}$.",
      "NCERT 12-06.3: the carbon atom bears a partial positive charge whereas the halogen atom bears a partial")

    q("12-06.4", 1, "Which reagent changes bromoethane into fluoroethane (Swarts reaction)?",
      [r"$\ce{AgF}$", r"$\ce{NaI}$ in dry acetone", r"$\ce{F2}$ in sunlight", r"$\ce{SOCl2}$"],
      r"Heating an alkyl chloride or bromide with a metal fluoride such as $\ce{AgF}$, $\ce{Hg2F2}$ or $\ce{SbF3}$ puts fluorine in the place of the other halogen. $\ce{NaI}$ in acetone gives the iodide (Finkelstein reaction). $\ce{F2}$ reacts too violently and attacks the C–H bonds, and $\ce{SOCl2}$ is used with alcohols.",
      "NCERT 12-06.4: AgF, Hg2F2, CoF2 or SbF3. The reaction is termed as Swarts")
    q("12-06.4", 2, "Which method gives 1-chloropropane that is easiest to obtain pure?",
      [r"Propan-1-ol with $\ce{SOCl2}$", r"Propane with $\ce{Cl2}$ in sunlight", r"Propene with $\ce{HCl}$", r"Propan-2-ol with concentrated $\ce{HCl}$ and $\ce{ZnCl2}$"],
      r"$\ce{CH3CH2CH2OH + SOCl2 -> CH3CH2CH2Cl + SO2 + HCl}$. Both by-products are gases and escape. Chlorination of propane gives a mixture of isomers and compounds with more chlorine. Propene adds HCl by Markovnikov's rule, and propan-2-ol has its OH on C2, so both give 2-chloropropane.",
      "NCERT 12-06.4: hence, the reaction gives pure alkyl halides")

    q("12-06.5", 2, r"Benzene reacts with iodine only if an oxidising agent such as $\ce{HNO3}$ or $\ce{HIO4}$ is present. What does the oxidising agent do?",
      [r"It removes the HI that is formed, so the reaction cannot go back", "It oxidises the benzene ring to a phenol", r"It changes iodobenzene into a more stable compound", "It dissolves the iodine, which benzene cannot do"],
      r"$\ce{C6H6 + I2 <=> C6H5I + HI}$ is reversible: HI is a reducing agent and turns iodobenzene back into benzene. The oxidising agent changes HI into $\ce{I2}$, so the equilibrium moves to the right. Iodine does dissolve in benzene, so that is not the problem.",
      "NCERT 12-06.5: to oxidise the HI formed during iodination")
    q("12-06.5", 2, "How can aniline be changed into chlorobenzene?",
      [r"$\ce{NaNO2}$ and $\ce{HCl}$ at 273–278 K, then $\ce{Cu2Cl2}$", r"Concentrated $\ce{HCl}$ and $\ce{ZnCl2}$", r"$\ce{Cl2}$ with $\ce{FeCl3}$", r"$\ce{NaNO2}$ and $\ce{HCl}$ at 273–278 K, then $\ce{KI}$"],
      r"The amino group is first changed into a diazonium group, $\ce{-N2+}$, which leaves easily as $\ce{N2}$. Copper(I) chloride then puts Cl in its place (Sandmeyer reaction). $\ce{HCl}$ alone only forms the salt of aniline, $\ce{Cl2}$ puts chlorine on the ring but leaves the nitrogen there, and $\ce{KI}$ gives iodobenzene.",
      "NCERT 12-06.5: salt with cuprous chloride or cuprous bromide results in the")
    q("12-06.5", 1, r"Toluene reacts with chlorine in the dark in the presence of $\ce{FeCl3}$. What are the main products?",
      ["1-Chloro-2-methylbenzene and 1-chloro-4-methylbenzene", "Chlorophenylmethane (benzyl chloride) only", "1-Chloro-3-methylbenzene only", "Chlorobenzene and chloromethane"],
      r"$\ce{FeCl3}$ is a Lewis acid that helps chlorine attack the ring as an electrophile. The methyl group directs it to the ortho and para positions. Benzyl chloride would form without the catalyst in light, because then chlorine radicals attack the side chain.",
      "NCERT 12-06.5: The ortho and para isomers can be easily separated due to large difference in their melting points")

    q("12-06.6", 2, r"Which order of boiling points of these isomers of $\ce{C4H9Br}$ is correct?",
      ["2-Bromo-2-methylpropane < 2-bromobutane < 1-bromobutane", "1-Bromobutane < 2-bromobutane < 2-bromo-2-methylpropane", "2-Bromobutane < 2-bromo-2-methylpropane < 1-bromobutane", "2-Bromo-2-methylpropane < 1-bromobutane < 2-bromobutane"],
      "All three have the same molar mass, so the shape decides. A straight molecule has the largest surface in contact with its neighbours and the strongest van der Waals forces. The more branched the molecule, the closer it is to a ball, and the lower its boiling point.",
      "NCERT 12-06.6: The boiling points of isomeric haloalkanes decrease with increase in branching")
    q("12-06.6", 1, "The three dichlorobenzenes boil at almost the same temperature, but 1,4-dichlorobenzene melts at a much higher temperature than the other two. Why?",
      ["Its symmetrical molecules fit better into the crystal lattice", "Its molar mass is larger than that of the other two", "Its molecules have the largest dipole moment", "Its molecules form hydrogen bonds with each other"],
      "Melting breaks up the crystal, so it matters how well the molecules pack. The para isomer is the most symmetrical and packs best. Its two C–Cl dipoles point in opposite directions, so its dipole moment is zero. All three isomers have the same molar mass.",
      "NCERT 12-06.6: It is due to symmetry of para-isomers that fits in crystal lattice better")
    q("12-06.6", 2, "Haloalkanes are polar, but they dissolve only very slightly in water. Why?",
      ["The attractions they form with water are weaker than the hydrogen bonds of water that must be broken", "They react with water at once to form alkenes", "They are attracted to each other by hydrogen bonds", "Their densities are larger than the density of water"],
      "To make room for a haloalkane molecule, hydrogen bonds between water molecules have to be broken. The new haloalkane–water attractions give back less energy than this costs. In an organic solvent, the old and the new attractions are about equally strong, so haloalkanes dissolve well. Density does not decide solubility.",
      "NCERT 12-06.6: the haloalkane and the water molecules as these are not as strong as the original hydrogen bonds in water")

    q("12-06.8", 1, "Why is chloroform kept in dark bottles that are closed and completely filled?",
      ["Air slowly oxidises it in light to poisonous phosgene", "It absorbs water from the air and becomes hydrochloric acid", "Light changes it into carbon tetrachloride", "It catches fire in air when light falls on it"],
      r"$\ce{2CHCl3 + O2 -> 2COCl2 + 2HCl}$. The reaction needs light and oxygen: the dark glass keeps out the light and the full bottle leaves no room for air. Phosgene, $\ce{COCl2}$ (carbonyl chloride), is an extremely poisonous gas.",
      "NCERT 12-06.8: light to an extremely poisonous gas, carbonyl chloride, also known as phosgene")
    q("12-06.8", 2, "Very small amounts of the insecticide DDT in the environment can build up to large amounts in the bodies of animals. Which properties of DDT cause this?",
      ["It is chemically stable and dissolves in fat", "It is chemically stable and dissolves in water", "It reacts quickly with proteins and is volatile", "It breaks down quickly into poisonous chlorine"],
      "A body can get rid of a substance by breaking it down or by dissolving it in water and passing it out. DDT is broken down very slowly and is stored in fatty tissue, so each new meal adds to the amount already there.",
      "NCERT 12-06.8: animals; instead, it is deposited and stored in the fatty tissues")
    q("12-06.8", 2, r"In the stratosphere, ultraviolet light sets free a chlorine atom from the freon $\ce{CCl2F2}$. Why can this single atom destroy thousands of ozone molecules?",
      ["It is formed again at the end of each cycle of reactions, so it can attack again", "It splits into many smaller particles, each of which attacks ozone", "It joins with ozone to form a new freon molecule", "It attracts ultraviolet light, which then destroys the ozone"],
      r"$\ce{Cl + O3 -> ClO + O2}$ and then $\ce{ClO + O -> Cl + O2}$. The chlorine atom comes back unchanged and starts the next cycle: this is a radical chain reaction. Freons reach the stratosphere because they are so unreactive that nothing destroys them lower down.",
      "NCERT 12-06.8: freon is able to initiate radical chain reactions that can upset the natural ozone balance")


# ---------------------------------------------------------------- 7 Alcohols, Phenols and Ethers
def chapter_7(q):
    def allylic(smiles):
        m = Mol(smiles)
        c = m.next_to(m.find("O")[0])[0]
        return max(m.bonds[c].values()) == 1 and any(2 in m.bonds[j].values() for j in m.next_to(c))
    opts = ["C=CC(C)O", "C=CCO", "C=CCC(C)O", "C=CC(C)(C)O"]
    q("12-07.1", 2, "Which compound is both a secondary alcohol and an allylic alcohol?",
      [f"[[smiles:{s}]]" for s in opts],
      "Allylic means that the carbon with the OH group is next to a C=C double bond. Secondary means that this carbon is joined to two other carbon atoms. Prop-2-en-1-ol is allylic but primary, 2-methylbut-3-en-2-ol is allylic but tertiary, and pent-4-en-2-ol is secondary but not allylic.",
      only(*(allylic(s) and degree(s, "O")[0] == 2 for s in opts)))
    opts = ["Cc1ccccc1O", "OCc1ccccc1", "OC1CCCCC1", "COc1ccccc1"]
    q("12-07.1", 1, "Which of these compounds is a phenol?",
      [f"[[smiles:{s}]]" for s in opts],
      "In a phenol the OH group is bonded directly to a carbon atom of the aromatic ring. In phenylmethanol (benzyl alcohol) there is a carbon atom between the ring and the OH group. Cyclohexanol has a ring, but it is not aromatic. Methoxybenzene is an ether: its oxygen carries no hydrogen.",
      only(*((lambda m: any(m.h(o) and m.next_to(o, "c") for o in m.find("O")))(Mol(s)) for s in opts)))
    glycerol = Mol("OCC(O)CO")
    kinds = Counter(len(glycerol.next_to(glycerol.next_to(o)[0])) for o in glycerol.find("O"))
    q("12-07.1", 1, "How is glycerol, propane-1,2,3-triol, classified?",
      ["Trihydric, with two primary and one secondary OH group", "Trihydric, with three primary OH groups", "Trihydric, with one primary and two secondary OH groups", "Dihydric, with two primary OH groups"],
      r"Glycerol is $\ce{HOCH2-CH(OH)-CH2OH}$. Three OH groups make it trihydric. The two end carbons are each joined to one other carbon (primary), and the middle carbon is joined to two (secondary).",
      only(*((kinds[1], kinds[2]) == t for t in ((2, 1), (3, 0), (1, 2), (2, 0)))))

    shown = "CCC(O)C(C)C"
    q("12-07.2", 2, f"What is the IUPAC name of this alcohol?\n[[smiles:{shown}]]",
      ["2-Methylpentan-3-ol", "4-Methylpentan-3-ol", "3-Methylpentan-2-ol", "1-Ethyl-2-methylpropan-1-ol"],
      "The longest chain that carries the OH group has five carbon atoms. The OH group is on C3 whichever end you start from, so the methyl group decides: it gets the lower number, 2. The last name starts from a chain that is too short.",
      named(shown, ((5, {2: ["C"], 3: ["O"]}), True), ((5, {3: ["O"], 4: ["C"]}), False), ((5, {2: ["O"], 3: ["C"]}), True), ((3, {1: ["CC", "O"], 2: ["C"]}), False)))
    q("12-07.2", 1, r"What is the IUPAC name of $\ce{CH3-CH(OH)-CH2OH}$?",
      ["Propane-1,2-diol", "Propan-1,2-diol", "Propane-2,3-diol", "Propan-1,2-ol"],
      "The chain has three carbon atoms, and counting from the right gives the OH groups the lowest numbers, 1 and 2. When the ending is -diol, the final e of propane is kept. It is dropped only before a vowel, as in propan-1-ol.",
      "NCERT 12-07.2: polyhydric alcohols, the 'e' of alkane is retained and the ending 'ol' is")
    q("12-07.2", 2, r"What is the IUPAC name of the ether $\ce{CH3-O-CH(CH3)-CH2CH3}$?",
      ["2-Methoxybutane", "3-Methoxybutane", "1-Methoxy-1-methylpropane", "Butan-2-oxymethane"],
      r"The larger group gives the parent chain, here butane, and the smaller group with its oxygen is named as a methoxy substituent, $\ce{CH3O}$–. Its position gets the lowest number, 2. The longest chain has four carbon atoms, so propane is not the parent.",
      "NCERT 12-07.2: The larger (R) group is chosen as the parent hydrocarbon")

    q("12-07.3", 2, "The C–O bond is 136 pm long in phenol but 142 pm long in methanol. What makes it shorter in phenol?",
      ["A lone pair of oxygen is shared with the ring, which gives the bond some double bond character", "The oxygen atom of phenol has no lone pairs", "The carbon atom that holds the OH group is $sp^3$ hybridised in phenol", "Hydrogen bonds between phenol molecules pull the oxygen towards the ring"],
      r"The lone pair is conjugated with the $\pi$ electrons of the ring, so the C–O bond is between a single and a double bond. The ring carbon is also $sp^2$ hybridised, and such orbitals form shorter bonds than $sp^3$ orbitals. This strong bond is why the C–O bond of phenol is hard to break.",
      "NCERT 12-07.3: partial double bond character on account of the conjugation")
    q("12-07.3", 2, "In methanol the C–O–H angle is slightly less than the tetrahedral angle, but in methoxymethane the C–O–C angle is slightly greater. Why is it greater in the ether?",
      ["The two methyl groups repel each other", "The oxygen atom of the ether has only one lone pair", r"The oxygen atom of the ether is $sp$ hybridised", "Ether molecules form hydrogen bonds with each other"],
      "In both molecules oxygen has two bond pairs and two lone pairs. The lone pairs push the bonds together, which makes the angle in methanol smaller than 109.5°. In the ether two bulky groups are close to each other, and their repulsion opens the angle to about 112°.",
      "NCERT 12-07.3: tetrahedral angle due to the repulsive interaction between the two bulky")
    q("12-07.3", 1, "Which orbitals overlap to form the C–O bond in ethanol?",
      [r"An $sp^3$ orbital of carbon and an $sp^3$ orbital of oxygen", r"An $sp^2$ orbital of carbon and an $sp^2$ orbital of oxygen", r"An $sp^3$ orbital of carbon and a $2s$ orbital of oxygen", r"An $sp$ orbital of carbon and an $sp^3$ orbital of oxygen"],
      r"The carbon atom has four single bonds, so it is $sp^3$ hybridised. Oxygen has two bonds and two lone pairs, four pairs in all, so it is $sp^3$ hybridised too. The overlap along the line between the atoms is a $\sigma$ bond.",
      "NCERT 12-07.3: formed by the overlap of a sp3 hybridised orbital of")

    q("12-07.5", 1, "Grape juice is fermented to make wine. What happens if air gets into the mixture?",
      ["Ethanol is oxidised to ethanoic acid and the wine turns sour", "Ethanol is changed into poisonous methanol", "The sugar burns to carbon dioxide without the help of enzymes", "Nothing changes, because yeast needs a lot of air to make ethanol"],
      "Fermentation takes place without air. Oxygen oxidises ethanol to ethanoic acid, the acid in vinegar, and this spoils the taste.",
      "NCERT 12-07.5: oxygen of air oxidises ethanol to ethanoic acid")
    q("12-07.5", 2, r"What is the largest mass of ethanol that can be obtained by fermentation of 90 g of glucose? (Molar masses: glucose $180\ \text{g mol}^{-1}$, ethanol $46\ \text{g mol}^{-1}$)",
      ["46 g", "23 g", "92 g", "69 g"],
      r"Zymase catalyses $\ce{C6H12O6 -> 2C2H5OH + 2CO2}$. 90 g of glucose is 0.50 mol and gives 1.0 mol of ethanol: 46 g. The rest of the mass, 44 g, leaves as carbon dioxide. Two of the six carbon atoms are lost.",
      num(90 - 90 / molar("C6H12O6") * 2 * molar("CO2"), 46, 23, 92, 69))
    q("12-07.5", 1, "How is most of the methanol used by industry made today?",
      ["By the reaction of carbon monoxide with hydrogen over a catalyst", "By the fermentation of molasses with yeast", "By the addition of water to ethene", "By the oxidation of methanoic acid"],
      r"$\ce{CO + 2H2 -> CH3OH}$ at high pressure and temperature with a $\ce{ZnO-Cr2O3}$ catalyst. In the past methanol came from heating wood without air. Fermentation and the hydration of ethene both give ethanol. Methanoic acid is an oxidation product of methanol, not a source of it.",
      "NCERT 12-07.5: produced by catalytic hydrogenation of carbon monoxide at high")


# ---------------------------------------------------------------- 8 Aldehydes, Ketones and Carboxylic Acids
def chapter_8(q):
    shown = "CC(C)CC(C)=O"
    q("12-08.1", 1, f"What is the IUPAC name of this compound?\n[[smiles:{shown}]]",
      ["4-Methylpentan-2-one", "2-Methylpentan-4-one", "3-Methylpentan-2-one", "4-Methylpentanal"],
      "The longest chain through the C=O group has five carbon atoms. Numbering starts from the end nearer to the C=O group, which makes it C2, and the methyl group is then on C4. The C=O carbon is joined to two carbon atoms, so the compound is a ketone, not an aldehyde.",
      named(shown, ((5, {2: ["=O"], 4: ["C"]}), True), ((5, {2: ["C"], 4: ["=O"]}), False), ((5, {2: ["=O"], 3: ["C"]}), True), ((5, {1: ["=O"], 4: ["C"]}), True)))
    q("12-08.1", 2, "Propanone has a much larger dipole moment (2.9 D) than methoxymethane (1.3 D), although both contain carbon and oxygen. Why?",
      [r"A structure with $\ce{C+}$ and $\ce{O-}$ contributes to the C=O group, so the charges are larger", "The oxygen atom of propanone is more electronegative than that of an ether", "The C=O bond is longer than the C–O bond", "Propanone molecules form hydrogen bonds with each other"],
      r"The $\pi$ electrons of C=O are easily pulled towards oxygen: $\ce{C=O <-> C+-O-}$. This makes the charges larger than in a C–O single bond. The C=O bond is in fact shorter than C–O. The same charges explain why nucleophiles attack the carbonyl carbon.",
      "NCERT 12-08.1: explained on the basis of resonance involving a neutral")
    acrolein = Mol("C=CC=O")
    size = len(acrolein.atoms) + acrolein.formula()["H"]
    double = sum(o - 1 for b in acrolein.bonds for o in b.values()) // 2
    q("12-08.1", 1, r"How many $\sigma$ bonds and $\pi$ bonds are there in prop-2-enal, $\ce{CH2=CH-CHO}$?",
      [r"7 $\sigma$ and 2 $\pi$", r"9 $\sigma$ and 2 $\pi$", r"7 $\sigma$ and 1 $\pi$", r"5 $\sigma$ and 2 $\pi$"],
      r"$\sigma$ bonds: four C–H, two between carbon atoms and one between carbon and oxygen, 7 in all. Each double bond (C=C and C=O) adds one $\pi$ bond. The carbonyl carbon forms three $\sigma$ bonds in one plane, about 120° apart: it is $sp^2$ hybridised.",
      only(*((size - 1, double) == t for t in ((7, 2), (9, 2), (7, 1), (5, 2)))))

    q("12-08.3", 1, "Butane, propanal and propan-1-ol have nearly the same molar mass. They boil at 273 K, 322 K and 370 K. Why is propanal in the middle?",
      ["It has dipole–dipole attractions, but its molecules cannot form hydrogen bonds with each other", "It has weaker hydrogen bonds than propan-1-ol has", "It has no attractions between its molecules except those also found in butane", "It breaks up into smaller molecules when it is heated"],
      "The polar C=O groups attract each other more strongly than the non-polar butane molecules do. But the hydrogen atoms of propanal are all bonded to carbon, so there is no hydrogen bonding between its molecules. Propan-1-ol has an O–H group and does form hydrogen bonds.",
      "NCERT 12-08.3: of alcohols of similar molecular masses due to absence of intermolecular hydrogen bonding")
    q("12-08.3", 2, "Propanone molecules cannot form hydrogen bonds with each other. Why does propanone still mix with water in all proportions?",
      ["Its oxygen atom accepts hydrogen bonds from water molecules", "Its hydrogen atoms form hydrogen bonds with the oxygen of water", "It reacts completely with water to form an alcohol", "Its molecules are not polar, so they fit between the water molecules"],
      r"A hydrogen bond needs a hydrogen atom on O, N or F and a lone pair to accept it. Propanone has no such hydrogen, but its C=O oxygen has lone pairs. Water provides the hydrogen: $\ce{(CH3)2C=O}\cdots\ce{H-O-H}$.",
      "NCERT 12-08.3: because they form hydrogen bond with water")
    ketones = {"Octan-2-one": 8, "Propanone": 3, "Butan-2-one": 4, "Pentan-2-one": 5}
    q("12-08.3", 1, "Which of these ketones is the least soluble in water?",
      list(ketones),
      "Every one of them has a single C=O group that can form hydrogen bonds with water. The longer the hydrocarbon chain, the larger the part of the molecule that water does not attract. Octan-2-one has the longest chain.",
      only(*(n == max(ketones.values()) for n in ketones.values())))

    q("12-08.5", 1, "Bakelite, the plastic used for electrical switches, is a polymer of two compounds. Which ones?",
      ["Phenol and methanal", "Phenol and propanone", "Urea and ethanal", "Benzaldehyde and methanol"],
      "Methanal (formaldehyde) links the rings of phenol molecules together. With urea in place of phenol, it gives the resins used in wood glues.",
      "NCERT 12-08.5: biological specimens and to prepare bakelite (a phenol-formaldehyde")
    q("12-08.5", 2, "A glass flask is wet with water and has some grease on it. Why is propanone a good liquid for rinsing it clean and dry?",
      ["It mixes with water, dissolves many organic substances and evaporates easily", "It does not mix with water, so it pushes the water out", "It reacts with grease to form a soap", "It has a higher boiling point than water, so it stays liquid"],
      "The C=O group forms hydrogen bonds with water, and the two methyl groups are attracted to non-polar substances such as grease. Propanone boils at 329 K, so the last traces evaporate quickly. For these reasons it is one of the most common solvents in industry.",
      "NCERT 12-08.5: Acetone and ethyl methyl ketone are common industrial solvents")
    q("12-08.5", 1, "Industry uses ethanal mainly as a starting material for other compounds. Which type of reaction changes ethanal into ethanoic acid?",
      ["Oxidation", "Reduction", "Dehydration", "Hydrolysis"],
      r"$\ce{2CH3CHO + O2 -> 2CH3COOH}$. An aldehyde has a hydrogen atom on its C=O carbon, and oxidation changes this C–H into C–OH. Reduction would give ethanol.",
      "NCERT 12-08.5: Acetaldehyde is used primarily as a starting material in the manufacture of acetic acid")

    shown = "OC(=O)CC(C)C(=O)O"
    acid = lambda n, groups: (n, {1: ["=O", "O"], n: ["=O", "O"], **groups})
    q("12-08.6", 2, f"What is the IUPAC name of this acid?\n[[smiles:{shown}]]",
      ["2-Methylbutanedioic acid", "3-Methylbutanedioic acid", "2-Methylpropanedioic acid", "2-Methylpentanedioic acid"],
      "The longest chain contains both COOH groups and has four carbon atoms, because the carboxyl carbons are counted: butanedioic acid. Start from the end that gives the methyl group the lower number, 2.",
      named(shown, (acid(4, {2: ["C"]}), True), (acid(4, {3: ["C"]}), False), (acid(3, {2: ["C"]}), True), (acid(5, {2: ["C"]}), True)))
    q("12-08.6", 2, r"Nucleophiles such as HCN add to the C=O group of ethanal but not to the C=O group of ethanoic acid. Which feature of the COOH group explains this?",
      ["The OH oxygen shares a lone pair with the C=O carbon and makes it less positive", r"The C=O carbon of the COOH group is $sp^3$ hybridised", "The OH oxygen takes electrons from the C=O carbon by resonance and makes it more positive", "The COOH group has no polar bonds"],
      r"In the resonance structure $\ce{R-C(O^-)=O^+H}$ the OH oxygen has given a lone pair towards the carbon atom. The carbon is then less electrophilic than in an aldehyde, so nucleophiles are less attracted to it. It is still $sp^2$ hybridised, with bond angles of about 120°.",
      "NCERT 12-08.6: electrophilic than carbonyl carbon because of the possible resonance")
    q("12-08.6", 1, r"What is the IUPAC name of $\ce{CH2=CH-CH2-COOH}$?",
      ["But-3-enoic acid", "But-1-enoic acid", "Prop-2-enoic acid", "But-2-enoic acid"],
      "The carbon atom of the COOH group is always C1, even if the double bond then gets a higher number. Counting from it, the double bond starts at C3. The chain has four carbon atoms, because the COOH carbon is counted.",
      named("C=CCC(=O)O", ((4, {1: ["=O", "O"]}, 3), True), ((4, {4: ["=O", "O"]}, 1), False), ((3, {1: ["=O", "O"]}, 2), True), ((4, {1: ["=O", "O"]}, 2), True)))

    def benzylic_h(smiles):
        m = Mol(smiles)
        return sum(m.h(j) for i in m.find("c") for j in m.next_to(i, "C"))
    opts = ["CC(C)(C)c1ccccc1", "CCc1ccccc1", "CC(C)c1ccccc1", "CCCc1ccccc1"]
    q("12-08.7", 2, r"Which compound does NOT give benzoic acid when it is heated with alkaline $\ce{KMnO4}$ and then acidified?",
      [f"[[smiles:{s}]]" for s in opts],
      r"The oxidation starts at the carbon atom next to the ring and needs at least one hydrogen atom on it. A tert-butyl group has none there, so it is not affected. All the other side chains, whatever their length, are oxidised down to one COOH group.",
      only(*(benzylic_h(s) == 0 for s in opts)))
    q("12-08.7", 2, "Which reagents change 1-bromopropane into butanoic acid?",
      [r"$\ce{KCN}$, then heating with $\ce{H3O+}$", r"Aqueous $\ce{NaOH}$, then acidified $\ce{KMnO4}$", r"$\ce{Mg}$ in dry ether, then methanal, then $\ce{H3O+}$", r"Alcoholic $\ce{KOH}$, then hot acidified $\ce{KMnO4}$"],
      r"Butanoic acid has one carbon atom more than the bromide. $\ce{CN-}$ brings this carbon in, and hydrolysis changes $\ce{-CN}$ into $\ce{-COOH}$. The second route gives propanoic acid, with no extra carbon. The Grignard route with methanal gives butan-1-ol (carbon dioxide would be needed for the acid). The last route goes through propene, which is broken into ethanoic acid and $\ce{CO2}$.",
      "NCERT 12-08.7: carboxylic acids having one carbon atom more than that present in")

    def ester_parts(smiles):
        """(carbons in the acid, carbons in the alcohol, hydrogens on the C–O carbon of the alcohol)"""
        m = Mol(smiles)
        o = next(o for o in m.find("O") if len(m.bonds[o]) == 2)
        acyl, alkyl = sorted(m.bonds[o], key=lambda c: 2 not in m.bonds[c].values())
        def size(start):
            seen, todo = {o}, [start]
            while todo:
                i = todo.pop()
                if i not in seen:
                    seen.add(i)
                    todo += m.next_to(i, "C")
            return len(seen) - 1
        return size(acyl), size(alkyl), m.h(alkyl)
    opts = ["CCOC(C)=O", "CCC(=O)OC", "CCCOC=O", "CC(C)OC=O"]
    q("12-08.7", 2, r"An ester $\ce{C4H8O2}$ is hydrolysed with dilute acid to an acid X and an alcohol Y. Oxidation of Y with acidified $\ce{K2Cr2O7}$ also gives X. What is the ester?",
      [f"[[smiles:{s}]]" for s in opts],
      "Oxidation of a primary alcohol to an acid keeps the number of carbon atoms, so X and Y must have two carbon atoms each: ethanoic acid and ethanol. The ester is ethyl ethanoate. The other esters split into pieces with three carbon atoms and one carbon atom.",
      only(*((lambda a, b, h: a == b and h == 2)(*ester_parts(s)) and formula(s) == {"C": 4, "H": 8, "O": 2} for s in opts)))

    q("12-08.8", 1, "These four compounds all have a molar mass of 60 g mol⁻¹. Which one has the highest boiling point?",
      ["Ethanoic acid", "Propan-1-ol", "Methoxyethane", "Methyl methanoate"],
      "Two molecules of a carboxylic acid hold each other with two hydrogen bonds, and this association is stronger than in an alcohol. Ethanoic acid boils at 391 K and propan-1-ol at 370 K. The ether and the ester have no O–H group and boil near room temperature or below it.",
      "NCERT 12-08.8: comparable molecular masses. This is due to more extensive association of carboxylic acid molecules")
    q("12-08.8", 2, "The molar mass of ethanoic acid is measured by dissolving it in benzene and finding the lowering of the freezing point. The result is close to 120 g mol⁻¹, not 60 g mol⁻¹. Why?",
      ["Two molecules are held together by hydrogen bonds in benzene", "Two molecules lose water and form ethanoic anhydride in benzene", "Each molecule breaks up into two ions in benzene", "Each molecule forms a hydrogen bond with a benzene molecule"],
      r"Benzene cannot form strong hydrogen bonds with the acid, so the acid molecules pair up with each other as dimers. The solution has half as many particles as expected, and the molar mass seems to be twice as large. The anhydride would have a molar mass of 102. Splitting into ions would make the value smaller, not larger.",
      "NCERT 12-08.8: most carboxylic acids exist as dimer in the vapour phase")
    q("12-08.8", 1, "Which of these acids mixes with cold water in all proportions?",
      ["Propanoic acid", "Benzoic acid", "Octanoic acid", "Decanoic acid"],
      "The COOH group forms hydrogen bonds with water, but water does not attract the hydrocarbon part. Aliphatic acids with up to four carbon atoms are miscible with water. In benzoic acid and in long-chain acids the hydrocarbon part is too large.",
      "NCERT 12-08.8: carbon atoms are miscible in water due to the formation")

    opts = ["OC(=O)CCCCC(=O)O", "OC(=O)CCCCCCC(=O)O", "OC(=O)CCC(=O)O", "CCCCCC(=O)O"]
    q("12-08.10", 1, "Nylon-6,6 is made from hexane-1,6-diamine and a dicarboxylic acid. Both monomers have six carbon atoms. Which acid is used?",
      [f"[[smiles:{s}]]" for s in opts],
      "It is hexanedioic acid (adipic acid). Count the two COOH carbons as well: 2 + 4 = 6. The acid needs a COOH group at each end so that the chain can grow in both directions. Hexanoic acid has six carbon atoms but only one COOH group.",
      only(*(formula(s)["C"] == 6 and formula(s)["O"] == 4 for s in opts)))
    q("12-08.10", 2, r"Vinegar is a solution of ethanoic acid. 10.0 mL of a vinegar needs 8.4 mL of 1.0 M NaOH for neutralisation. How many grams of ethanoic acid are there in 100 mL of the vinegar? ($\ce{CH3COOH}=60\ \text{g mol}^{-1}$)",
      ["5.0 g", "8.4 g", "0.50 g", "10 g"],
      r"Moles of acid = moles of NaOH $=8.4\times1.0=8.4$ mmol in 10.0 mL. In 100 mL there are 84 mmol, and $0.084\times60=5.0$ g. Ethanoic acid has only one acidic hydrogen, so it reacts 1 : 1.",
      num(60 / (1000 / (8.4 * 1.0 * 10)), 5.0, 8.4, 0.50, 10, tol=0.01))
    q("12-08.10", 1, "Which of these compounds is a soap?",
      [r"$\ce{C17H35COONa}$", r"$\ce{CH3COONa}$", r"$\ce{C6H5COONa}$", r"$\ce{HCOONa}$"],
      r"Soaps are sodium or potassium salts of higher fatty acids. The long hydrocarbon chain mixes with grease and the $\ce{-COO^-}$ end is attracted to water. Sodium benzoate, $\ce{C6H5COONa}$, is used as a food preservative. The two small salts have no long chain to hold grease.",
      "NCERT 12-08.10: Higher fatty acids are used for the manufacture of soaps and detergents")


# ---------------------------------------------------------------- 9 Amines
def chapter_9(q):
    q("12-09.1", 1, "The C–N–C angle in trimethylamine is 108°, a little less than the tetrahedral angle. Why?",
      ["The lone pair on nitrogen pushes the three bonds closer together", r"The nitrogen atom is $sp^2$ hybridised", "The three methyl groups attract each other", "The nitrogen atom has no lone pair, so nothing keeps the bonds apart"],
      r"Nitrogen has three bond pairs and one lone pair in four $sp^3$ orbitals. A lone pair takes up more room than a bond pair, so the bonds are pushed together. The molecule is a pyramid with nitrogen at the top.",
      "NCERT 12-09.1: unshared pair of electrons, the angle C–N–E")
    pairs = lambda valence, bonds, plus: (bonds, (valence - bonds - plus) // 2)
    amine, salt = pairs(5, 3, 0), pairs(5, 4, 1)
    q("12-09.1", 2, r"Trimethylamine, $\ce{(CH3)3N}$, reacts with iodomethane to give the ion $\ce{(CH3)4N+}$. How does the arrangement of the groups around nitrogen change?",
      [r"From pyramidal to tetrahedral, while nitrogen stays $sp^3$ hybridised", r"From planar to tetrahedral, while nitrogen changes from $sp^2$ to $sp^3$", r"From pyramidal to square planar, while nitrogen changes from $sp^3$ to $dsp^2$", r"It does not change: it is pyramidal in both, and nitrogen stays $sp^3$ hybridised"],
      r"In the amine there are three bonds and one lone pair: four $sp^3$ orbitals, pyramidal shape. The lone pair then forms the fourth bond. Four bonds and no lone pair give a regular tetrahedron. The number of electron pairs, and so the hybridisation, stays the same.",
      only(amine == (3, 1) and salt == (4, 0) and sum(amine) == sum(salt) == 4, amine == (3, 0), sum(salt) == 6, amine == salt))
    q("12-09.1", 2, r"Trimethylamine combines with boron trifluoride to give $\ce{(CH3)3N-BF3}$. Which feature of the amine makes this possible?",
      ["The lone pair on nitrogen, which it can share with boron", "An empty orbital on nitrogen, which accepts electrons from boron", "A hydrogen atom on nitrogen, which it can give to fluorine", "The positive charge on nitrogen, which attracts fluorine"],
      r"Boron in $\ce{BF3}$ has only six electrons in its outer shell and one empty orbital. Nitrogen gives it the unshared pair, so the amine is a Lewis base and $\ce{BF3}$ is a Lewis acid. The same lone pair makes amines take up $\ce{H+}$. Trimethylamine has no hydrogen on nitrogen.",
      "NCERT 12-09.1: carries an unshared pair of electrons")

    opts = ["CNC(C)C", "CC(C)N", "CC(C)(C)N", "CN(C)CC"]
    q("12-09.2", 1, "Which of these is a secondary amine?",
      [f"[[smiles:{s}]]" for s in opts],
      "For amines, count the carbon atoms on nitrogen, not on the carbon next to it. N-Methylpropan-2-amine has two. Propan-2-amine and 2-methylpropan-2-amine each have one, so they are primary, although their alkyl groups are secondary and tertiary. The amine with three carbon atoms on nitrogen is tertiary.",
      only(*(amine_degree(s) == [2] for s in opts)))
    alkyl = {1: ["C"], 2: ["CC"], 3: ["CCC", "C(C)C"]}
    tertiary = {key(f"N({a})({b}){c}") for i in alkyl for j in alkyl for k in alkyl if i + j + k == 5 for a in alkyl[i] for b in alkyl[j] for c in alkyl[k]}
    q("12-09.2", 2, r"How many structural isomers of $\ce{C5H13N}$ are tertiary amines?",
      ["3", "2", "4", "1"],
      r"Three alkyl groups on nitrogen must have five carbon atoms together: $1+1+3$ or $1+2+2$. The first gives two amines, because $\ce{C3H7}$ can be propyl or propan-2-yl. The second gives one, with one methyl and two ethyl groups. Total: 3.",
      num(len(tertiary), 3, 2, 4, 1))

    q("12-09.3", 1, r"What is the IUPAC name of $\ce{CH3CH2-N(CH3)2}$?",
      ["N,N-Dimethylethanamine", "N-Ethyl-N-methylmethanamine", "N,N-Dimethylmethanamine", "N-Methylpropan-2-amine"],
      "The longest carbon chain on nitrogen gives the parent name: ethanamine. The other two groups on nitrogen are methyl groups, and the locant N is written for each of them. The second name uses the shorter chain, methane, as the parent.",
      only(*(key(s) == key("CCN(C)C") and parent == 2 for s, parent in (("CCN(C)C", 2), ("CCN(C)C", 1), ("CN(C)C", 1), ("CNC(C)C", 3)))))
    shown = "CC(N)CCCN"
    q("12-09.3", 2, f"What is the IUPAC name of this compound?\n[[smiles:{shown}]]",
      ["Pentane-1,4-diamine", "Pentane-2,5-diamine", "Butane-1,4-diamine", "1-Methylbutane-1,4-diamine"],
      "The longest chain has five carbon atoms. Numbering from the right gives 1,4 and from the left 2,5, so 1,4 is correct. The end carbon on the left belongs to the main chain, so it must not be named as a methyl group. The e of pentane is kept before -diamine.",
      named(shown, ((5, {1: ["N"], 4: ["N"]}), True), ((5, {2: ["N"], 5: ["N"]}), False), ((4, {1: ["N"], 4: ["N"]}), True), ((4, {1: ["C", "N"], 4: ["N"]}), False)))
    opts = ["CCNc1ccccc1C", "CNc1ccccc1CC", "CCNc1ccc(C)cc1", "CCN(C)c1ccccc1"]
    q("12-09.3", 2, "Which structure is N-ethyl-2-methylaniline?",
      [f"[[smiles:{s}]]" for s in opts],
      "The locant N means that the ethyl group is on the nitrogen atom. The number 2 means that the methyl group is on the ring carbon next to the one that carries nitrogen. In the wrong structures the two groups have changed places, or the methyl group is on C4 of the ring or on nitrogen.",
      only(*(key(s) == key("Cc1c(NCC)cccc1") for s in opts)))

    q("12-09.4", 2, r"Propanamide, $\ce{CH3CH2CONH2}$, gives amine P with $\ce{LiAlH4}$ (and then water) and amine Q with $\ce{Br2}$ and NaOH. What are P and Q?",
      ["P is propan-1-amine and Q is ethanamine", "P is ethanamine and Q is propan-1-amine", "Both are propan-1-amine", "Both are ethanamine"],
      r"$\ce{LiAlH4}$ changes C=O into $\ce{CH2}$, so all three carbon atoms stay. In the Hoffmann bromamide reaction the ethyl group moves from the carbonyl carbon to nitrogen, and the carbonyl carbon is lost as carbonate. The amine has one carbon atom less than the amide.",
      "NCERT 12-09.4: to the nitrogen atom. The amine so formed contains one carbon less")
    q("12-09.4", 2, "Ethanamine is prepared by heating bromoethane with ammonia in ethanol. Why is a large excess of ammonia used?",
      ["So that bromoethane meets ammonia more often than it meets the ethanamine already formed", "So that all the ethanamine is changed into a quaternary ammonium salt", "So that ammonia removes HBr from bromoethane and forms ethene", "So that ammonia reduces the bromoethane"],
      "Ethanamine is itself a nucleophile and reacts with more bromoethane to give secondary and tertiary amines and a quaternary salt. If ammonia molecules are far more numerous, most of the bromoethane reacts with them and the primary amine is the main product.",
      "NCERT 12-09.4: However, primary amine is obtained as a major product by taking large excess of ammonia")

    boil = {"2-methylbutane": 300.8, "N-ethylethanamine": 329.3, "butan-1-amine": 350.8, "butan-1-ol": 390.3}
    names = list(boil)
    orders = [(0, 1, 2, 3), (0, 1, 3, 2), (0, 2, 1, 3), (1, 0, 2, 3)]
    show = lambda o: (lambda t: t[0].upper() + t[1:])(" < ".join(names[i] for i in o))
    q("12-09.5", 2, "These four compounds have nearly the same molar mass. Which order of boiling points is correct?",
      [show(o) for o in orders],
      "The alkane has no hydrogen bonds. The secondary amine has one N–H per molecule and the primary amine has two, so the primary amine is held together better. O–H hydrogen bonds are stronger than N–H hydrogen bonds, because oxygen is more electronegative than nitrogen, so the alcohol boils highest.",
      only(*([boil[names[i]] for i in o] == sorted(boil.values()) for o in orders)))
    q("12-09.5", 2, "Molecules of trimethylamine cannot form hydrogen bonds with each other. Why is trimethylamine still very soluble in water?",
      ["Its nitrogen atom accepts hydrogen bonds from water molecules", "Its nitrogen atom gives a hydrogen atom to water", "Its three methyl groups form hydrogen bonds with water", "It reacts with water to give methanol and ammonia"],
      r"There is no hydrogen atom on nitrogen, so the molecules cannot give a hydrogen bond. But nitrogen has a lone pair that can accept one: $\ce{(CH3)3N}\cdots\ce{H-O-H}$. This works well because the methyl groups are small. Amines with long chains are almost insoluble.",
      "NCERT 12-09.5: Lower aliphatic amines are soluble in water because they can form hydrogen bonds with water molecules")

    q("12-09.7", 1, "Why is the diazotisation of aniline carried out at 273–278 K, and why is the product used at once?",
      ["The diazonium salt is unstable and decomposes when it gets warmer", "Aniline is a gas above 278 K", "Nitrous acid is formed only at temperatures below 278 K", "The diazonium salt freezes and becomes inactive when it is stored"],
      r"$\ce{C6H5N2+}$ loses nitrogen gas easily. In water that is not kept cold it changes into phenol. Resonance with the ring makes it just stable enough to be used in cold solution for a short time.",
      "NCERT 12-09.7: Due to its instability, the diazonium salt is not generally stored and is used immediately after its preparation")
    left = {"C": 6, "H": 7, "N": 2, "Na": 1, "O": 2}
    acid_needed = next(n for n in range(1, 9) if left["H"] + n == 5 + 2 * left["O"])
    q("12-09.7", 2, r"Aniline is changed into benzenediazonium chloride with $\ce{NaNO2}$ and $\ce{HCl}$. What is the smallest number of moles of $\ce{HCl}$ needed for one mole of aniline?",
      ["2", "1", "3", "4"],
      r"$\ce{C6H5NH2 + NaNO2 + 2HCl -> C6H5N2+Cl- + NaCl + 2H2O}$. One mole of HCl sets nitrous acid free from sodium nitrite: $\ce{NaNO2 + HCl -> HNO2 + NaCl}$. The second is used when nitrous acid reacts with aniline, and it provides the chloride ion of the salt.",
      num(acid_needed, 2, 1, 3, 4))
    opts = ["Cc1ccc(N)cc1", "NCc1ccccc1", "NC1CCCCC1", "CNc1ccccc1"]
    q("12-09.7", 2, r"Which amine gives a diazonium salt that can be kept for a short time in solution at 273–278 K, when it is treated with $\ce{NaNO2}$ and HCl?",
      [f"[[smiles:{s}]]" for s in opts],
      r"The amine must be primary and its nitrogen must be bonded directly to an aromatic ring. The ring then stabilises the $\ce{-N2+}$ group by resonance. The $\ce{NH2}$ groups of phenylmethanamine and cyclohexanamine are on $sp^3$ carbon atoms, so their diazonium ions lose $\ce{N2}$ at once. N-Methylaniline is a secondary amine and does not give a diazonium salt.",
      only(*((lambda m: all(m.h(n) == 2 and m.next_to(n, "c") for n in m.find("N")))(Mol(s)) for s in opts)))

    q("12-09.8", 1, "Which benzenediazonium salt can be filtered off from water and kept at room temperature?",
      [r"The fluoroborate, $\ce{C6H5N2+BF4-}$", r"The chloride, $\ce{C6H5N2+Cl-}$", r"The bromide, $\ce{C6H5N2+Br-}$", r"The hydrogensulphate, $\ce{C6H5N2+HSO4-}$"],
      r"Most diazonium salts dissolve easily in water and decompose unless they are kept cold. The fluoroborate is insoluble and stable at room temperature. This is used to make fluorobenzene: the solid is filtered off, dried and then heated.",
      "NCERT 12-09.8: fluoroborate is water insoluble and stable at room temperature")
    q("12-09.8", 1, "Chlorobenzene is almost insoluble in water, but benzenediazonium chloride dissolves readily. Why?",
      ["Benzenediazonium chloride consists of ions, which water molecules surround", "Benzenediazonium chloride has a smaller molar mass than chlorobenzene", "Benzenediazonium chloride is a liquid at room temperature", "The nitrogen atoms of benzenediazonium chloride carry hydrogen atoms that form hydrogen bonds"],
      r"Benzenediazonium chloride is a colourless crystalline salt, $\ce{C6H5N2+}$ and $\ce{Cl-}$. Water separates the ions and surrounds them. In chlorobenzene the chlorine is held by a covalent bond. The diazonium ion has no N–H bonds, and its salt is heavier than chlorobenzene.",
      "NCERT 12-09.8: soluble in water and is stable in cold but reacts with water when warmed")
    q("12-09.8", 2, r"A cold solution that contains 0.020 mol of benzenediazonium chloride is warmed until the salt has reacted completely with water. What volume of gas, measured at 273 K and 1 atm, is given off? (Molar volume 22.4 L)",
      ["448 mL", "224 mL", "896 mL", "672 mL"],
      r"The salt is stable only in the cold. When it is warmed, $\ce{C6H5N2+Cl- + H2O -> C6H5OH + N2 + HCl}$. Each mole gives one mole of $\ce{N2}$, because both nitrogen atoms leave as one molecule: $0.020\times22.4=0.448$ L. Phenol and HCl stay in the solution.",
      num(1000 * 0.020 * 0.082057 * 273 / 1.0, 448, 224, 896, 672, tol=0.002))

    q("12-09.10", 2, "Which is the best way to make fluorobenzene?",
      [r"Diazotise aniline, add $\ce{HBF4}$ and heat the dry precipitate", r"Treat benzene with $\ce{F2}$ and $\ce{FeF3}$", r"Heat chlorobenzene with aqueous $\ce{NaF}$", r"Diazotise aniline and add $\ce{CuCN}$"],
      r"Fluorine reacts too violently with benzene. Chlorobenzene does not exchange its chlorine for a nucleophile under ordinary conditions, because its C–Cl bond has some double bond character. The diazonium group, however, leaves easily as $\ce{N2}$: $\ce{C6H5N2+BF4- -> C6H5F + N2 + BF3}$. $\ce{CuCN}$ would give cyanobenzene.",
      "NCERT 12-09.10: Aryl fluorides and iodides cannot be prepared by direct halogenation")
    q("12-09.10", 1, "Which starting material and reagent give cyanobenzene easily?",
      [r"Benzenediazonium chloride with $\ce{CuCN}$", r"Chlorobenzene with aqueous $\ce{KCN}$", r"Phenol with aqueous $\ce{KCN}$", r"Benzene with aqueous $\ce{KCN}$"],
      r"$\ce{CN-}$ is a nucleophile. The electron-rich ring of benzene, chlorobenzene or phenol does not react with it, and Cl and OH are held too strongly by the ring. $\ce{-N2+}$ is an excellent leaving group, because it becomes the very stable molecule $\ce{N2}$.",
      "NCERT 12-09.10: The cyano group cannot be introduced by nucleophilic substitution of chlorine in chlorobenzene")
    opts = ["Oc1cccc(Br)c1", "Oc1ccc(Br)cc1", "Oc1ccccc1Br", "Nc1cccc(Br)c1"]
    q("12-09.10", 3, r"Nitrobenzene is treated with (i) $\ce{Br2}$ and $\ce{FeBr3}$, (ii) Sn and HCl, then NaOH, (iii) $\ce{NaNO2}$ and HCl at 273–278 K, and (iv) warm water. What is the final product?",
      [f"[[smiles:{s}]]" for s in opts],
      r"(i) The nitro group directs bromine to the meta position. (ii) It is then reduced: 3-bromoaniline. (iii) The amino group becomes $\ce{-N2+}$. (iv) Water replaces it by OH: 3-bromophenol. Direct bromination of phenol cannot give this compound, because OH directs bromine to the ortho and para positions.",
      only(*((lambda m: bool(m.find("O")) and not m.find("N") and meta(m, m.find("O")[0], m.find("Br")[0]))(Mol(s)) for s in opts)))


def meta(m, a, b):
    """Are two groups on an aromatic ring two ring bonds apart?"""
    x, y = m.next_to(a, "c")[0], m.next_to(b, "c")[0]
    near = set(m.next_to(x, "c"))
    return y not in near and any(y in m.bonds[j] for j in near)


# ---------------------------------------------------------------- 10 Biomolecules
def chapter_10(q):
    q("12-10.3", 1, "The enzyme maltase speeds up the hydrolysis of maltose but has no effect on the hydrolysis of sucrose. Which property of enzymes does this show?",
      ["An enzyme acts on a particular substrate only", "An enzyme is used up in the reaction", "An enzyme works only at high temperatures", "An enzyme changes the position of equilibrium"],
      "Enzymes are very specific, both for the substrate and for the type of reaction. The substrate has to fit the enzyme. Many enzymes are named after their substrate: maltase acts on maltose and changes it into glucose. An acid, in contrast, helps to hydrolyse both sugars.",
      "NCERT 12-10.3: Enzymes are very specific for a particular reaction and for a")
    q("12-10.3", 2, "A solution of an enzyme is boiled for ten minutes and cooled again to body temperature. It no longer speeds up its reaction. What is the most likely reason?",
      ["The enzyme is a globular protein, and heating destroyed its folded shape", "Heating broke the peptide bonds and left only amino acids", "Heating raised the activation energy of the reaction without changing the enzyme", "The enzyme evaporated with the water"],
      "Nearly all enzymes are globular proteins. The substrate fits into the folded shape, which is held together by weak forces such as hydrogen bonds. Boiling breaks these forces (denaturation), but it leaves the peptide bonds, the primary structure, unbroken. Usually the shape does not come back on cooling.",
      "NCERT 12-10.3: Almost all the enzymes are globular")
    q("12-10.3", 2, "A very small amount of the enzyme sucrase can hydrolyse a large amount of sucrose quickly under mild conditions. Which statement explains this?",
      ["It gives the reaction a path with a lower activation energy and is set free again after each reaction", "It gives the reaction a path with a lower activation energy and is changed into glucose", "It raises the temperature of the sucrose molecules", "It makes the hydrolysis of sucrose release more energy"],
      "Like any catalyst, an enzyme lowers the activation energy, so many more molecules can react at body temperature. It is not used up: after one molecule of substrate has reacted, the enzyme takes the next one. The energy released by the reaction stays the same.",
      "NCERT 12-10.3: Enzymes are needed only in small quantities for the progress of a reaction")

    q("12-10.4", 2, "Taking far too much vitamin A or D for a long time is more dangerous than taking too much vitamin C. Why?",
      ["Vitamins A and D dissolve in fat and are stored in the body, but extra vitamin C leaves in the urine", "Vitamins A and D dissolve in water and enter the blood faster than vitamin C", "Vitamins A and D are proteins, but vitamin C is not", "The body can make vitamin C but not vitamins A and D"],
      "Vitamins A, D, E and K dissolve in fat but not in water. They collect in the liver and in fatty tissue and can reach harmful amounts. The B vitamins and vitamin C dissolve in water and are passed out, so they must be eaten regularly (vitamin B12 is an exception: it can be stored).",
      "NCERT 12-10.4: They are stored in liver and adipose (fat storing) tissues")
    q("12-10.4", 1, "A child who seldom goes out in the sun has soft bones that bend out of shape. Which vitamin is probably missing?",
      ["Vitamin D", "Vitamin A", "Vitamin C", "Vitamin K"],
      r"Sunlight on the skin helps the body to make vitamin D, which is needed for hard bones. A lack of it causes rickets in children. A lack of vitamin A causes night blindness, a lack of vitamin C causes scurvy (bleeding gums), and a lack of vitamin K makes blood clot slowly.",
      "NCERT 12-10.4: Exposure to sunlight, Rickets (bone deformities")

    q("12-10.5", 2, "How are neighbouring nucleotides joined to each other within one strand of DNA?",
      ["A phosphate group links the sugar of one nucleotide to the sugar of the next", "Hydrogen bonds link the base of one nucleotide to the base of the next", "A peptide bond links the base of one nucleotide to the sugar of the next", "A glycosidic bond links the sugar of one nucleotide directly to the sugar of the next"],
      r"The backbone of a strand is sugar–phosphate–sugar–phosphate. Each phosphate forms ester bonds with C5′ of one sugar and C3′ of the next (phosphodiester linkage). Hydrogen bonds between bases hold the two different strands together. Peptide bonds are found in proteins, and glycosidic bonds between sugars in carbohydrates.",
      "NCERT 12-10.5: Nucleotides are joined together by phosphodiester linkage between")

    q("12-10.6", 1, "Which of these hormones is a polypeptide?",
      ["Insulin", "Testosterone", "Epinephrine (adrenaline)", "Estradiol"],
      "Insulin is a chain of amino acids. Testosterone and estradiol, the sex hormones, are steroids. Epinephrine is a small molecule derived from an amino acid. Hormones are grouped by what they do, as messengers carried by the blood, and not by one common structure.",
      "NCERT 12-10.6: some are poly peptides for example insulin and")
    q("12-10.6", 1, "A person has not eaten for many hours and the glucose level in the blood begins to fall. Which hormone raises it again?",
      ["Glucagon", "Insulin", "Thyroxine", "Progesterone"],
      "Glucagon increases the glucose level in the blood. Insulin does the opposite: it is released when the level rises quickly, for example after a meal, and brings it down. Together the two hormones keep the level within narrow limits.",
      "NCERT 12-10.6: hormone glucagon tends to increase the glucose level in the blood")
    q("12-10.6", 2, "Why does adding a little sodium iodide to table salt prevent many cases of enlarged thyroid glands?",
      ["The thyroid gland needs iodine to make the hormone thyroxine", "Iodide destroys the extra thyroxine that makes the gland grow", "Iodide is needed for making insulin in the thyroid gland", "Iodide replaces the chloride ions, which harm the thyroid gland"],
      "Thyroxine is a derivative of the amino acid tyrosine that contains iodine atoms. Without enough iodine in the diet, the body cannot make enough of it (hypothyroidism), and the gland becomes larger.",
      "NCERT 12-10.6: in the diet may lead to hypothyroidism and enlargement of the thyroid gland")
