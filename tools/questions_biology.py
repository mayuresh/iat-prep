"""Biology questions. Format and rules: tools/question_bank.py.

Run `python tools/questions_biology.py --check` to check every answer, without --check to write site/bank/bio-*.json.
"""
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import isclose, sqrt

from question_bank import Bank, num, only

bank = Bank("bio")
q = bank.q


# ---------------------------------------------------------------- tools for the checks
def gametes(genotype):
    """'AaBb' -> Counter of gametes, genes assorting independently."""
    pairs = [genotype[i:i + 2] for i in range(0, len(genotype), 2)]
    return Counter("".join(p) for p in product(*pairs))


def cross(mother, father):
    """Genotype -> fraction of the offspring; both parents written gene by gene, e.g. 'AaBb'."""
    kids, total = Counter(), 0
    for (g, n), (h, m) in product(gametes(mother).items(), gametes(father).items()):
        kids["".join("".join(sorted(pair)) for pair in zip(g, h))] += n * m
        total += n * m
    return {k: F(v, total) for k, v in kids.items()}


def share(kids, test):
    return sum(v for k, v in kids.items() if test(k))


CODE = {"".join(c): a for c, a in zip(product("UCAG", repeat=3),
        "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG")}
PAIR = str.maketrans("ACGTU", "TGCAA")


def revcomp(strand):
    """The partner DNA strand, also read 5' to 3'."""
    return strand.translate(PAIR)[::-1]


def rna(template):
    """mRNA made on a template strand; both written 5' to 3'."""
    return revcomp(template).replace("T", "U")


def protein(mrna):
    """One-letter amino acids from the first AUG to the first stop codon."""
    start = mrna.find("AUG")
    out = ""
    for i in range(start, len(mrna) - 2, 3):
        if CODE[mrna[i:i + 3]] == "*":
            break
        out += CODE[mrna[i:i + 3]]
    return out


def circular(size, cuts):
    """Sorted fragment sizes when a circular DNA is cut at these positions."""
    cuts = sorted(cuts)
    return sorted((b - a) % size or size for a, b in zip(cuts, cuts[1:] + cuts[:1]))


# ---------------------------------------------------------------- Class 11
# 1 The Living World
q("11-01.1", 1, "A student writes the scientific name of the tiger by hand. Which way follows the rules of binomial nomenclature?",
  ["Panthera tigris, with each word underlined separately", "Panthera Tigris, with each word underlined separately",
   "panthera tigris, with neither word underlined", "Panthera tigris, with one unbroken line under both words"],
  "The genus starts with a capital letter and the specific epithet with a small letter. In handwriting each word is underlined separately to show its Latin origin; in print, italics do this job.",
  "NCERT 11-01.1: separately underlined, or printed in italics to indicate their Latin")
q("11-01.2", 1, "What happens as we climb the taxonomic hierarchy from species towards kingdom?",
  ["Each group holds more kinds of organisms, which share fewer characters", "Each group holds more kinds of organisms, which share more characters",
   "Each group holds fewer kinds of organisms, which share fewer characters", "Each group holds fewer kinds of organisms, which share more characters"],
  "A higher category gathers several lower ones, so it holds more kinds of organisms. The features common to all of them must therefore be fewer. All lions share far more with one another than all animals do.",
  "NCERT 11-01.2: to kingdom, the number of common characteristics goes on")
q("11-01.2", 2, "Which two organisms are expected to share the largest number of characters?",
  ["Potato and brinjal", "Potato and petunia", "Lion and domestic cat", "Cat and dog"],
  "Potato and brinjal are both in the genus Solanum. Potato and petunia share only the family Solanaceae, lion and cat only the family Felidae, and cat and dog only the order Carnivora. The lower the shared category, the more characters are shared.",
  "NCERT 11-01.2: brinjal are two different species but both belong to the genus Solanum")
q("11-01.2", 2, "Muscidae, Diptera, Insecta and Arthropoda are four taxa to which the housefly belongs. Which categories are they, in this order?",
  ["Family, order, class, phylum", "Genus, family, order, class", "Order, family, class, phylum", "Family, class, order, phylum"],
  "The ending -idae marks an animal family. Several families of two-winged flies form the order Diptera, orders form the class Insecta, and classes form the phylum Arthropoda.",
  "NCERT 11-01.2: Housefly Musca Musca Muscidae Diptera Insecta Arthropoda")
_taxa = {"leo": ("Panthera", "Felidae", "Carnivora"), "pardus": ("Panthera", "Felidae", "Carnivora"),
         "domestica": ("Felis", "Felidae", "Carnivora"), "familiaris": ("Canis", "Canidae", "Carnivora")}
_count = tuple(len({t[i] for t in _taxa.values()}) for i in range(3))
q("11-01.2", 2, "A museum drawer holds one lion, one leopard, one domestic cat and one dog. How many genera, families and orders do these four specimens represent?",
  ["3 genera, 2 families, 1 order", "4 genera, 2 families, 1 order", "3 genera, 3 families, 2 orders", "2 genera, 2 families, 1 order"],
  "Lion and leopard are both Panthera; the cat is Felis and the dog is Canis, so there are 3 genera. Panthera and Felis belong to Felidae and the dog to Canidae, giving 2 families. Both families are in the order Carnivora.",
  only(_count == (3, 2, 1), _count == (4, 2, 1), _count == (3, 3, 2), _count == (2, 2, 1)))
q("11-01.2", 2, "Two animals belong to the same order but to different families. Which conclusion must be true?",
  ["They belong to the same class", "They belong to the same genus", "They can interbreed to give fertile young", "They differ in phylum"],
  "Categories are nested: every order lies inside one class and one phylum, so sharing an order means sharing all higher categories. A shared genus or species would need a shared family, which they do not have.",
  "NCERT 11-01.2: This category includes related orders")

# 2 Biological Classification
q("11-02.2", 2, "An old scheme calls every organism with a cell wall a plant and every organism without one an animal. Which pair, placed together in Kingdom Protista today, would this scheme separate?",
  ["Chlamydomonas and Amoeba", "Chlorella and Chlamydomonas", "Amoeba and Paramoecium", "Chlorella and diatoms"],
  "Chlamydomonas has a cell wall and Amoeba has none, so the old scheme would call one a plant and the other an animal. In each of the other pairs, both have walls or both lack them, so they stay together.",
  "NCERT 11-02.2: Chlamydomonas, Chlorella (earlier placed in Algae within Plants and both", covers="2026-1")
_virus = {"A": 29, "U": 18, "G": 22, "C": 31}
_isrna, _isds = "U" in _virus, _virus["A"] == _virus.get("U", _virus.get("T")) and _virus["G"] == _virus["C"]
q("11-02.6", 2, "The genome of a newly found virus has the base composition A $29\\%$, U $18\\%$, G $22\\%$ and C $31\\%$. What is its genetic material?",
  ["Single-stranded RNA", "Double-stranded RNA", "Single-stranded DNA", "Double-stranded DNA"],
  "Uracil in place of thymine means RNA. In a double-stranded molecule every A pairs with U and every G with C, so A = U and G = C. Here they are unequal, so the RNA is single-stranded, as in the coronavirus and influenza virus.",
  only(_isrna and not _isds, _isrna and _isds, not _isrna and not _isds, not _isrna and _isds), covers="2022-4")
q("11-02.6", 2, "An agent that causes a plant disease loses its infectivity when treated with RNase, but not when treated with DNase or protease. No protein is found in it. What is the agent?",
  ["A viroid", "A prion", "A bacteriophage", "A mycoplasma"],
  "RNase alone destroys it, so it is just RNA. A viroid is free RNA without a protein coat. A prion is an abnormally folded protein, so protease would affect it. Phages have a protein coat, and a mycoplasma is a whole cell.",
  "NCERT 11-02.6: a free RNA; it lacked the protein coat")
q("11-02.1", 2, "Nitrogenase is destroyed by oxygen, and photosynthesis releases oxygen. How does Nostoc, a photosynthetic cyanobacterium, manage to fix nitrogen in air?",
  ["It fixes nitrogen inside specialised cells called heterocysts", "It fixes nitrogen in its gelatinous sheath, outside the cells",
   "Its nitrogenase is made by a fungus living with it", "It converts nitrogen to nitrate, which needs no nitrogenase"],
  "Heterocysts are thick-walled cells set apart for nitrogen fixation; the oxygen-releasing part of photosynthesis goes on in the other cells. Free-living Nostoc needs no fungal partner, and the product of nitrogenase is ammonia, not nitrate.",
  "NCERT 11-02.1: specialised cells called heterocysts, e.g., Nostoc and", covers="2023-7")
q("11-02.1", 2, "Which feature of archaebacteria is chiefly responsible for their survival in hot springs and very salty water?",
  ["A cell wall structure different from that of other bacteria", "A nuclear membrane that shields their DNA", "Silica shells that cannot be destroyed", "Mitochondria that work at high temperatures"],
  "Archaebacteria are prokaryotes, so they have neither a nuclear membrane nor mitochondria. Silica walls belong to diatoms. Their unusual cell wall lets them live in extreme conditions.",
  "NCERT 11-02.1: in having a different cell wall structure and this feature is responsible for")
q("11-02.2", 2, "Euglena is grown in light and then moved to a dark tank that also holds smaller organisms. What is it expected to do?",
  ["Live as a heterotroph by feeding on the smaller organisms", "Form fruiting bodies bearing spores", "Continue photosynthesis using stored light energy", "Grow a rigid cellulose wall and die"],
  "Euglena photosynthesises in sunlight, but without light it behaves like a heterotroph and preys on smaller organisms. Fruiting bodies with spores are typical of slime moulds. Euglena has a flexible protein-rich pellicle, not a cell wall.",
  "NCERT 11-02.2: deprived of sunlight they behave like heterotrophs by")
q("11-02.3", 3, "In a sac fungus the haploid number of chromosomes is 7. How many chromosomes are present in (i) one nucleus of a cell in the dikaryophase, (ii) the nucleus just after karyogamy and (iii) an ascospore?",
  ["7, 14, 7", "14, 14, 7", "7, 7, 14", "14, 28, 14"],
  "In the dikaryophase each cell has two separate haploid nuclei (n + n), so one nucleus has 7. Karyogamy fuses the two nuclei: 14. Meiosis then gives haploid ascospores with 7. The tempting 14 for (i) counts both nuclei of the cell.",
  only(*(o == (7, 7 + 7, (7 + 7) // 2) for o in [(7, 14, 7), (14, 14, 7), (7, 7, 14), (14, 28, 14)])))
q("11-02.6", 1, "In a lichen, what does each partner contribute?",
  ["The alga prepares food; the fungus gives shelter and absorbs water and minerals", "The fungus prepares food; the alga gives shelter and absorbs water and minerals",
   "The alga fixes nitrogen only; the fungus photosynthesises", "The fungus feeds on the alga and gives nothing in return"],
  "Only the algal partner (phycobiont) has chlorophyll, so it makes the food. The fungal partner (mycobiont) provides shelter and absorbs mineral nutrients and water. Both gain, so it is mutualism, not parasitism.",
  "NCERT 11-02.6: food for fungi and fungi provide shelter and absorb mineral")

# 3 Plant Kingdom
q("11-03.2", 2, "Which of these is a means of asexual reproduction?",
  ["Gemmae of Marchantia", "Antherozoids of Funaria", "Female gametes of Volvox", "Pollen grains of Cycas"],
  "Gemmae are many-celled green buds that fall from the gemma cup and grow directly into new plants. Antherozoids and the egg of Volvox are gametes, and pollen grains are male gametophytes that lead to gametes; all of these serve sexual reproduction.",
  "NCERT 11-03.2: Gemmae are green, multicellular, asexual buds", covers="2021-2")
_moss = 28
q("11-03.2", 2, "A cell in the seta of a moss sporophyte has 28 chromosomes. How many are expected in (i) a cell of the protonema, (ii) a cell of the foot and (iii) an antherozoid?",
  ["14, 28, 14", "28, 28, 14", "14, 14, 14", "28, 14, 28"],
  "Foot, seta and capsule are parts of the diploid sporophyte: 28. Spores formed by meiosis grow into the protonema, so it is haploid: 14. The leafy moss plant is also haploid and makes antherozoids by mitosis: 14.",
  only(*(o == (_moss // 2, _moss, _moss // 2) for o in [(14, 28, 14), (28, 28, 14), (14, 14, 14), (28, 14, 28)])))
q("11-03.1", 2, "A marine alga contains chlorophylls a and c, stores food as mannitol and has a gelatinous coat of algin outside its cellulose wall. Which alga could it be?",
  ["Laminaria", "Chara", "Polysiphonia", "Volvox"],
  "Chlorophyll c, mannitol and algin all point to brown algae such as Laminaria. Chara and Volvox are green algae, with chlorophylls a and b and starch. Polysiphonia is a red alga, with chlorophylls a and d and floridean starch.",
  "NCERT 11-03.1: form of laminarin or mannitol. The vegetative cells have a cellulosic wall")
q("11-03.1", 2, "Red algae are found at great depths in the sea as well as near the surface. Which statement about them is correct?",
  ["They have no flagellated stage in their life cycle", "They store food as laminarin", "They contain chlorophyll b", "They lack chlorophyll altogether"],
  "In red algae even the spores and gametes are non-motile. They store floridean starch, not laminarin, and have chlorophylls a and d along with the red pigment r-phycoerythrin, which can use the light that reaches deep water.",
  "NCERT 11-03.1: They reproduce asexually by non-motile")
q("11-03.3", 2, "Which event in Selaginella is regarded as a step towards the seed habit?",
  ["The female gametophyte is retained on the parent sporophyte, where the zygote develops", "The gametophyte becomes larger than the sporophyte",
   "All spores become alike in size", "Antherozoids reach the egg without water"],
  "Selaginella makes two kinds of spores. Its female gametophyte stays on the parent sporophyte and the zygote grows into a young embryo inside it, much as in a seed. It still needs water for the antherozoids, and its main plant body is the sporophyte.",
  "NCERT 11-03.3: event is a precursor to")
q("11-03.4", 2, "Leaf cells of Pinus have 24 chromosomes. How many chromosomes are expected in the endosperm and in the embryo of its seed?",
  ["12 in the endosperm, 24 in the embryo", "36 in the endosperm, 24 in the embryo", "24 in the endosperm, 24 in the embryo", "12 in the endosperm, 12 in the embryo"],
  "In gymnosperms the endosperm is simply the female gametophyte. It grows from a haploid megaspore before fertilisation, so it has 12. The embryo comes from the zygote and has 24. The 36 is a trap: triploid endosperm needs double fertilisation, which occurs only in angiosperms.",
  only(*(o == (24 // 2, 24) for o in [(12, 24), (36, 24), (24, 24), (12, 12)])))
q("11-03.4", 2, "Why can Pinus complete fertilisation in dry surroundings while a fern cannot?",
  ["Its pollen is carried by air and a pollen tube takes the male gametes to the egg", "Its antherozoids swim through dew on the cones",
   "Its egg develops into an embryo without fertilisation", "Its ovules are protected inside an ovary"],
  "In a fern the antherozoids must swim through water to the archegonium. In Pinus, air currents carry pollen to the ovule and a pollen tube discharges the male gametes near the archegonia. The ovules of Pinus are naked; an ovary is found only in angiosperms.",
  "NCERT 11-03.4: pollen tube carrying the male gametes grows towards archegonia")

# 4 Animal Kingdom
q("11-04.2", 2, "The larva of an animal can be cut into identical halves in only one plane, but the adult can be cut so in several planes through its central axis. Which animal could it be?",
  ["Asterias (star fish)", "Aurelia (jelly fish)", "Pleurobrachia (comb jelly)", "Petromyzon (lamprey)"],
  "Echinoderms such as Asterias have bilaterally symmetrical larvae and radially symmetrical adults. Aurelia and Pleurobrachia belong to groups with a radial body plan. A lamprey, being a vertebrate, is bilateral even as an adult.",
  "NCERT 11-04.2: The adult echinoderms are radially symmetrical but larvae", covers="2020-9")
q("11-04.1", 2, "In the embryo of an animal the mesoderm lies only as scattered pouches between ectoderm and endoderm, so the adult's body cavity is not lined by mesoderm. The adult has a complete alimentary canal. Which phylum fits?",
  ["Aschelminthes", "Platyhelminthes", "Annelida", "Coelenterata"],
  "A body cavity not lined by mesoderm is a pseudocoelom, found in roundworms (Aschelminthes). Flatworms have no body cavity, annelids have a true coelom lined by mesoderm, and coelenterates have no mesoderm at all.",
  "NCERT 11-04.1: scattered pouches in between the ectoderm and", covers="2022-10")
q("11-04.2", 2, "Why is Balanoglossus no longer placed in phylum Chordata?",
  ["The structure in its collar region, the stomochord, only resembles a notochord", "It has no gills of any kind",
   "Its notochord disappears when the larva becomes an adult", "It is radially symmetrical and has a water vascular system"],
  "Hemichordates have a stomochord, which is similar to a notochord but is not one, so they are kept in a phylum of their own among the non-chordates. They do have gills. Loss of the larval notochord happens in urochordates, which are true chordates.",
  "NCERT 11-04.2: structure in the collar region called stomochord, a structure", covers="2024-14")
q("11-04.2", 2, "Match each animal (P to S) with a feature (i to iv).\nP. Ascidia\nQ. Branchiostoma\nR. Scoliodon\nS. Catla\n(i) Notochord from head to tail throughout life; no vertebral column\n(ii) Gills covered by an operculum\n(iii) Notochord only in the tail of the larva\n(iv) Placoid scales and separate gill slits",
  ["P-(iii), Q-(i), R-(iv), S-(ii)", "P-(i), Q-(iii), R-(iv), S-(ii)", "P-(iii), Q-(i), R-(ii), S-(iv)", "P-(i), Q-(iii), R-(ii), S-(iv)"],
  "Ascidia is a urochordate: its notochord is only in the larval tail. Branchiostoma is a cephalochordate and keeps its notochord for life. Scoliodon is a cartilaginous fish with placoid scales and uncovered gill slits. Catla is a bony fish with an operculum.",
  "NCERT 11-04.2: is present only in larval tail, while in", covers="2025-1")
_sv = lambda r: 3 / r
q("11-04.2", 2, "Two animals were kept in rooms at different temperatures.\nAnimal P: body temperature $36$ to $37\\,^\\circ$C in every room; surface area to volume ratio low\nAnimal Q: body temperature nearly equal to that of the room; surface area to volume ratio high\nWhich animals could P and Q be?",
  ["P: horse, Q: wall lizard", "P: wall lizard, Q: horse", "P: small bat, Q: crocodile", "P: crocodile, Q: tree frog"],
  "P is warm-blooded and large; Q is cold-blooded and small. A small body has more surface for each unit of volume. A horse and a wall lizard fit both clues. A small bat has a high ratio, and a crocodile and a frog do not hold a constant body temperature.",
  only(*(warm_p and big_p and not warm_q and not big_q for (warm_p, big_p), (warm_q, big_q) in
         [((True, _sv(60) < 1), (False, _sv(1) < 1)), ((False, _sv(1) < 1), (True, _sv(60) < 1)), ((True, _sv(2) < 1), (False, _sv(30) < 1)), ((False, _sv(30) < 1), (False, _sv(1) < 1))])),
  covers="2021-10")
q("11-04.2", 1, "Many animals have 'fish' in their common name. Which one of these is truly a bony fish?",
  ["Hippocampus (sea horse)", "Asterias (star fish)", "Sepia (cuttle fish)", "Scoliodon (dog fish)"],
  "Despite its odd shape, the sea horse is a marine bony fish (Osteichthyes). The star fish is an echinoderm, the cuttle fish a mollusc, and the dog fish a shark with a cartilaginous skeleton.",
  "NCERT 11-04.2: Hippocampus (Sea horse); Freshwater")
q("11-04.2", 2, "A shark that stops swimming begins to sink, but a rohu can stay still at the same depth. What explains the difference?",
  ["The rohu has an air bladder and the shark does not", "The shark has a four-chambered heart and the rohu a two-chambered one",
   "The skeleton of the shark is bony and heavier", "The rohu has placoid scales that trap air"],
  "The air bladder of bony fishes regulates buoyancy. Cartilaginous fishes lack it, so they must keep swimming. Both kinds of fish have two-chambered hearts, the bony skeleton belongs to the rohu, and placoid scales belong to the shark.",
  "NCERT 11-04.2: Due to the absence of air bladder")
q("11-04.2", 2, "In which group does blood leave the heart and bathe the tissues directly, while the body is segmented and has jointed appendages?",
  ["Arthropoda", "Annelida", "Mollusca", "Chordata"],
  "Segmentation, jointed appendages and an open circulatory system together identify arthropods. Annelids are segmented but have closed circulation. Molluscs are unsegmented. Chordates have closed circulation.",
  "NCERT 11-04.2: tracheal system. Circulatory system is of open")

# 5 Morphology of Flowering Plants
q("11-05.1", 2, "Which observation shows that the hanging pillar-like roots of a banyan are adventitious?",
  ["They arise from branches and not from the radicle", "They are thicker than the primary root", "They do not have a root cap", "They grow towards the soil"],
  "Any root that grows from a part of the plant other than the radicle is adventitious, whatever job it does. Thickness and direction of growth do not decide it, and these roots do have root caps.",
  "NCERT 11-05.1: from parts of the plant other than the", covers="2020-1")
q("11-05.8", 2, "Which description matches the floral formula of a pea-type flower that shows vexillary aestivation?",
  ["Zygomorphic, $K_{(5)}\\ C_{1+2+(2)}\\ A_{(9)+1}$, ovary superior", "Actinomorphic, $K_{(5)}\\ C_{(5)}\\ A_5$, ovary superior",
   "Actinomorphic, $K_{2+2}\\ C_4\\ A_{2+4}$, ovary superior", "Zygomorphic, $K_{(5)}\\ C_{1+2+(2)}\\ A_{(9)+1}$, ovary inferior"],
  "$C_{1+2+(2)}$ shows one standard, two free wings and two fused keel petals: vexillary aestivation, seen only in zygomorphic flowers. $A_{(9)+1}$ is two bundles of stamens. Pea has a superior ovary. The second formula is of the potato family and the third of mustard.",
  "NCERT 11-05.5: the two smallest anterior petals (keel); this type of aestivation is known", covers="2021-15")
q("11-05.7", 2, "In a maize grain, what is the scutellum?",
  ["The single large, shield-shaped cotyledon", "The protein-rich outer layer of the endosperm", "The sheath covering the plumule", "The seed coat fused with the fruit wall"],
  "Maize is a monocot, and its one cotyledon is the scutellum. The outer protein-rich layer of the endosperm is the aleurone layer, and the sheath over the plumule is the coleoptile. The fused seed coat and fruit wall is just the covering of the grain.",
  "NCERT 11-05.7: consists of one large and shield shaped cotyledon known as scutellum", covers="2023-5")
q("11-05.5", 2, "A flower has five petals of three different shapes and can be cut into two similar halves in only one vertical plane. Which plant is most likely to bear it?",
  ["Bean", "Mustard", "Datura", "Chilli"],
  "A flower with only one plane of symmetry is zygomorphic, like the bean, whose petals are a standard, two wings and a keel. Mustard, datura and chilli flowers are actinomorphic: many planes through the centre give equal halves.",
  "NCERT 11-05.5: divided into two similar halves only in one particular vertical plane, it is")
q("11-05.5", 2, "A cut across an ovary shows several chambers with ovules attached to a central axis. In another ovary there is a single chamber with ovules on a central axis and no septa. Which types of placentation are these?",
  ["Axile, then free central", "Free central, then axile", "Parietal, then basal", "Axile, then parietal"],
  "Ovules on a central axis in a many-chambered ovary is axile placentation, as in tomato. If there are no septa it is free central, as in Dianthus. In parietal placentation the ovules are on the inner wall of the ovary.",
  "NCERT 11-05.5: septa are absent, as in Dianthus and Primrose the placentation is")
q("11-05.5", 2, "Flower X has petals and stamens on the rim of a cup-like thalamus around the ovary. In flower Y the thalamus encloses the ovary completely and fuses with it. Which plants could X and Y be?",
  ["X: rose, Y: guava", "X: guava, Y: rose", "X: mustard, Y: cucumber", "X: brinjal, Y: plum"],
  "Parts on the rim at about the same level as the ovary make the flower perigynous, as in rose, plum and peach. An ovary enclosed by the thalamus is inferior and the flower epigynous, as in guava and cucumber. Mustard and brinjal have superior ovaries.",
  "NCERT 11-05.5: inferior, e.g., plum, rose, peach. In epigynous flowers")
q("11-05.6", 2, "In which fruit is the part we eat the mesocarp?",
  ["Mango", "Coconut", "Pea", "Maize"],
  "In mango the middle layer of the fruit wall, the mesocarp, is fleshy and edible. In coconut the mesocarp is the fibrous husk and we eat the endosperm. In pea and maize we eat seeds or whole grains.",
  "NCERT 11-05.6: outer thin epicarp, a middle fleshy edible mesocarp")
q("11-05.4", 2, "On a flowering stalk the oldest flowers are at the bottom and new buds keep forming at the growing tip. What is this arrangement?",
  ["Racemose, with acropetal succession", "Racemose, with basipetal succession", "Cymose, with acropetal succession", "Cymose, with basipetal succession"],
  "The main axis keeps growing, so the inflorescence is racemose. Flowers open from the base towards the tip, which is acropetal succession. In a cymose inflorescence the axis ends in a flower and its growth is limited.",
  "NCERT 11-05.4: grow, the flowers are borne laterally in an")

# 6 Anatomy of Flowering Plants
q("11-06.1", 2, "Which of these structures develops from the ground tissue and not from the epidermal tissue system?",
  ["Endodermis of a maize root", "Root hairs of mustard", "Guard cells of a rice leaf", "Trichomes on a cotton stem"],
  "The endodermis is the innermost layer of the cortex, which is ground tissue. Root hairs, guard cells and trichomes are all formed by epidermal cells.",
  "NCERT 11-06.1: All tissues except epidermis and vascular bundles constitute the ground", covers="2024-4")
q("11-06.2", 2, "In a transverse section, xylem and phloem lie on separate radii, there are nine xylem patches and the pith is large. Which organ is it?",
  ["Monocot root", "Dicot root", "Monocot stem", "Dicot stem"],
  "Xylem and phloem on different radii form radial bundles, found in roots. More than six xylem patches (polyarch) with a large pith indicates a monocot root. A dicot root usually has two to four patches and a small pith. Stems have conjoint bundles.",
  "NCERT 11-06.2: than six (polyarch) xylem bundles in the", covers="2026-2")
q("11-06.1", 2, "Which tissue lets the stem of a mango tree grow thicker every year, and why does a maize stem not do so?",
  ["Cambium; the vascular bundles of maize have none", "Cambium; the vascular bundles of maize are radial", "Pericycle; maize stems have no epidermis", "Collenchyma; maize stems have no ground tissue"],
  "Dicot stems have open bundles, with cambium between xylem and phloem. Cambium adds secondary xylem each year, which is how a tree gains wood. Monocot bundles are closed: conjoint but without cambium. Radial bundles are found in roots.",
  "NCERT 11-06.1: monocotyledons, the vascular bundles have no", covers="2023-6")
q("11-06.2", 2, "On a hot dry day the leaves of a grass roll inwards. Which cells cause this, and how?",
  ["Bulliform cells, by losing water and becoming flaccid", "Bulliform cells, by absorbing water and becoming turgid", "Guard cells, by losing water and closing the pore", "Bundle sheath cells, by storing starch"],
  "Bulliform cells are large, empty epidermal cells. When turgid they keep the leaf surface exposed; when water stress makes them flaccid, the leaf curls inwards and loses less water. Guard cells control the stomatal pore, not the rolling.",
  "NCERT 11-06.2: water stress, they make the leaves curl inwards to minimise water loss")
q("11-06.2", 2, "In a root, water moving through the cell walls of the cortex cannot pass between the cells of the endodermis. What stops it?",
  ["Bands of waxy suberin in the endodermal walls", "A layer of cuticle over the endodermis", "Thick cellulose at the corners of the cells", "Sclerenchyma of the bundle sheath"],
  "The Casparian strips are deposits of suberin, which is waxy and does not let water through. Water must then enter the endodermal cells, so the root can control what goes in. Cuticle is absent in roots, and thick corners are a feature of collenchyma.",
  "NCERT 11-06.2: material suberin in the form of casparian")
q("11-06.2", 1, "Which feature is found in a maize stem but not in a sunflower stem?",
  ["Scattered vascular bundles, each with a sclerenchymatous sheath", "Vascular bundles in a ring with cambium", "Collenchyma below the epidermis", "Conjoint vascular bundles"],
  "Maize is a monocot: its bundles are scattered, each with a sheath of sclerenchyma. Sunflower has a ring of open bundles and a collenchymatous hypodermis. Conjoint bundles occur in both stems.",
  "NCERT 11-06.2: of scattered vascular bundles, each surrounded by a sclerenchymatous")
q("11-06.1", 2, "How does the epidermis of a rice leaf differ from that of a bean leaf?",
  ["Its guard cells are dumb-bell shaped", "Its guard cells have no chloroplasts", "It has no cuticle", "Its stomata have no pore"],
  "Grasses such as rice have dumb-bell shaped guard cells, while bean has bean-shaped ones. In both, the guard cells contain chloroplasts and enclose a pore, and the leaf has a cuticle.",
  "NCERT 11-06.1: grasses, the guard cells are dumb-bell shaped")

# 7 Structural Organisation in Animals
q("11-07.2", 2, "A frog spends winter buried deep in mud and hardly moves. How does it exchange gases during this time?",
  ["Through its moist skin", "Through its lungs", "Through the lining of its buccal cavity", "Through its cloaca"],
  "During winter sleep and summer sleep the frog breathes only through its skin. The lungs and buccal cavity are used on land, when it is active and can draw in air. The cloaca passes out wastes and gametes and plays no part in breathing.",
  "NCERT 11-07.2: gaseous exchange takes place through skin")
q("11-07.2", 2, "Which observation helps to tell a male frog from a female frog without dissection?",
  ["A pad on the first digit of the fore limbs", "Webbed digits on the hind limbs", "A tympanum behind each eye", "Four digits on each fore limb"],
  "Male frogs have a copulatory pad on the first digit of the fore limb and sound-producing vocal sacs. Webbed feet, a tympanum and four digits on the fore limb are common to both sexes.",
  "NCERT 11-07.2: producing vocal sacs and also a copulatory pad on the first digit of the")
q("11-07.2", 2, "In a frog, blood carrying absorbed glucose leaves the intestine. Where does it go before it returns to the heart?",
  ["To the liver, by the hepatic portal system", "To the kidneys, by the renal portal system", "To the skin, to pick up oxygen", "To the spleen, through lymph channels"],
  "A portal vein carries blood from one organ to another without passing through the heart. The hepatic portal system links the intestine to the liver, which can store the sugar. The renal portal system links the lower parts of the body with the kidneys.",
  "NCERT 11-07.2: former is called hepatic portal system and the latter is called renal portal")
q("11-07.2", 2, "Tadpoles of many frogs feed on algae and have a long coiled intestine, but the adult has a short one. What best explains the change?",
  ["The adult is a carnivore, and animal food needs a shorter intestine", "The adult absorbs all its food through the skin", "The adult has no stomach", "The adult does not make digestive enzymes"],
  "Plant food is slow to digest, so plant eaters usually have a long intestine. The adult frog eats insects and other animals, and its alimentary canal is short. The skin absorbs water, not food, and the adult has both a stomach and digestive enzymes.",
  "NCERT 11-07.2: The alimentary canal is short because frogs are carnivores and hence the")
q("11-07.2", 2, "How does the frog's heart differ from the human heart?",
  ["It has one ventricle, so blood from the two atria meets there", "It has one atrium, so only deoxygenated blood reaches it", "It has no covering membrane", "It pumps blood into open spaces and not into vessels"],
  "The frog's heart has two atria and one ventricle. Blood from the lungs and skin and blood from the body meet in the same ventricle, so some mixing takes place. The heart has a pericardium, and the circulation is closed.",
  "NCERT 11-07.2: upper part of the body cavity. It has three chambers, two atria and one")
q("11-07.1", 2, "Which list goes from the smallest to the largest level of organisation in an animal?",
  ["Muscle fibre, muscular tissue, stomach, digestive system", "Muscular tissue, muscle fibre, stomach, digestive system", "Muscle fibre, stomach, muscular tissue, digestive system", "Stomach, muscular tissue, muscle fibre, digestive system"],
  "Cells such as muscle fibres form tissues, tissues are organised into organs such as the stomach, and organs work together as organ systems. The stomach, like the heart, has all four basic types of tissue.",
  "NCERT 11-07.1: our heart consists of all the four types of tissues")
q("11-07.2", 2, "The body temperature of a frog and of a mouse is measured at room temperatures of $15\\,^\\circ$C and $30\\,^\\circ$C. Which result is expected?",
  ["Only the frog's temperature changes much", "Only the mouse's temperature changes much", "Both change by about $15\\,^\\circ$C", "Neither changes much"],
  "A frog is a poikilotherm: its body temperature follows the surroundings. A mouse is a mammal and keeps a nearly constant temperature. This is also why frogs hide in burrows in extreme heat and cold.",
  "NCERT 11-07.2: temperature varies with the temperature of the environment. Such animals")

# 8 Cell: The Unit of Life
_arms = {"P": (4.0, 4.1), "Q": (2.4, 4.6), "R": (0.5, 7.2), "S": (0, 6.8)}
def _kind(short, long):
    return "telocentric" if short == 0 else "metacentric" if long / short < 1.2 else "sub-metacentric" if long / short < 3 else "acrocentric"
q("11-08.5", 2, "The lengths of the two arms of four chromosomes were measured in micrometres.\nP: 4.0 and 4.1\nQ: 2.4 and 4.6\nR: 0.5 and 7.2\nS: a single arm of 6.8\nWhich chromosome is acrocentric?",
  ["R", "Q", "P", "S"],
  "An acrocentric chromosome has its centromere close to one end, giving one very short and one very long arm: R. P has nearly equal arms (metacentric), Q slightly unequal arms (sub-metacentric), and S has its centromere at the tip (telocentric).",
  only(*(_kind(*_arms[c]) == "acrocentric" for c in "RQPS")), covers="2025-2")
q("11-08.5", 2, "An antibiotic binds to the 50S ribosomal subunit and stops protein synthesis. In a green plant cell, where could it also stop protein synthesis?",
  ["In mitochondria and chloroplasts", "In the cytoplasm only", "On the rough endoplasmic reticulum only", "In the nucleus"],
  "50S subunits belong to 70S ribosomes, which are found in prokaryotes and also inside mitochondria and chloroplasts. The ribosomes in the cytoplasm and on rough ER are 80S, made of 60S and 40S subunits.",
  "NCERT 11-08.5: The ribosomes of the chloroplasts are smaller (70S)")
q("11-08.5", 2, "How many microtubules are seen in a cross section of (i) the axoneme of a cilium and (ii) a centriole?",
  ["20 and 27", "20 and 20", "11 and 9", "27 and 20"],
  "The axoneme has nine doublets around two single central microtubules: $9\\times2+2=20$. A centriole has nine triplets and no central microtubules: $9\\times3=27$.",
  only(*(o == (9 * 2 + 2, 9 * 3) for o in [(20, 27), (20, 20), (11, 9), (27, 20)])))
q("11-08.5", 2, "Cells of the pancreas are given radioactive amino acids for a short time. In what order will the label appear in the structures of the cell as digestive enzymes are made and released?",
  ["Rough ER, Golgi apparatus, secretory vesicles", "Golgi apparatus, rough ER, secretory vesicles", "Smooth ER, lysosomes, secretory vesicles", "Rough ER, secretory vesicles, Golgi apparatus"],
  "Proteins for export are made by ribosomes on rough ER. They pass to the forming face of the Golgi apparatus, are modified there, and leave from the maturing face in vesicles that fuse with the cell membrane.",
  "NCERT 11-08.5: in the cisternae of the golgi apparatus before they are released from its")
q("11-08.5", 2, "A poison stops a cell from making ATP. Which movement across the cell membrane stops first as the ATP runs out?",
  ["$\\ce{Na+}$ out of the cell against its concentration gradient", "$\\ce{O2}$ into the cell down its concentration gradient", "Water into the cell by osmosis", "$\\ce{CO2}$ out of the cell down its concentration gradient"],
  "Moving ions against a concentration gradient is active transport and uses ATP, as in the $\\ce{Na+}$/$\\ce{K+}$ pump. Diffusion of gases and osmosis are passive and need no ATP.",
  "NCERT 11-08.5: is called active transport, e.g., Na+/K+ Pump")
q("11-08.5", 2, "Why are mitochondria NOT counted as part of the endomembrane system?",
  ["Their functions are not coordinated with those of the ER, Golgi, lysosomes and vacuoles", "They are not bounded by any membrane", "They are found only in plant cells", "They contain digestive enzymes that work at acidic pH"],
  "The endomembrane system is a group of organelles that work together, passing materials from ER to Golgi to lysosomes and vacuoles. Mitochondria have two membranes but work independently. Acidic-pH enzymes are a feature of lysosomes.",
  "NCERT 11-08.5: chloroplast and peroxisomes are not coordinated with the above components")
q("11-08.4", 2, "A bacterium has a small circular DNA besides its main genome. When the small DNA is lost, the cell still grows normally but is now killed by an antibiotic. What was the small DNA?",
  ["A plasmid", "A nucleoid", "A mesosome", "An inclusion body"],
  "Plasmids are small circular DNA molecules outside the genomic DNA. They are not essential for growth but may give special features such as antibiotic resistance. The nucleoid holds the main genome. Mesosomes are membrane folds, and inclusion bodies store reserves.",
  "NCERT 11-08.4: plasmids. The plasmid DNA confers certain")
q("11-08.3", 3, "A cube-shaped cell grows until each side is three times as long, without changing shape. What happens to the surface area available for each unit of its volume?",
  ["It falls to one third", "It rises three times", "It falls to one ninth", "It does not change"],
  "Surface area grows $3^2=9$ times but volume grows $3^3=27$ times, so the ratio becomes $\\tfrac{9}{27}=\\tfrac13$ of its old value. This is one reason why active cells stay small.",
  num((6 * 3 ** 2 / 3 ** 3) / (6 * 1 / 1), 1 / 3, 3, 1 / 9, 1))

# 9 Biomolecules
q("11-09.1", 2, "Palmitic acid has the formula $\\ce{C16H32O2}$ (molar mass 256) and glycerol has molar mass 92. What is the molar mass of a triglyceride made only from these?",
  ["806", "860", "348", "842"],
  "Three fatty acids are joined to one glycerol by ester bonds, and each bond releases one water molecule. So the mass is $3\\times256+92-3\\times18=806$. 860 forgets to subtract the water, and 842 subtracts only one water.",
  num(12 * (16 * 3 + 3) + (32 * 3 + 8 - 6) + 16 * (2 * 3 + 3 - 3), 806, 860, 348, 842), covers="2025-3")
q("11-09.1", 2, "An enzyme splits a triglyceride by hydrolysis but removes only the two outer fatty acids. What are the products from one molecule of triglyceride?",
  ["One monoglyceride and two fatty acids", "One diglyceride and one fatty acid", "One glycerol and three fatty acids", "One phospholipid and two fatty acids"],
  "A triglyceride carries three fatty acids on glycerol. Removing two leaves glycerol with one fatty acid, a monoglyceride. Free glycerol would need the third bond to be broken as well, and a phospholipid would need phosphate.",
  "NCERT 11-09.1: esterified with glycerol. They can be then monoglycerides, diglycerides", covers="2020-8")
q("11-09.4", 3, "A protein that is a single chain of 150 amino acids is partly digested, and exactly 4 of its peptide bonds are broken. Which description of the result is correct?",
  ["5 shorter peptides with 145 peptide bonds in all, after using 4 water molecules", "4 shorter peptides with 146 peptide bonds in all, after using 4 water molecules",
   "5 shorter peptides with 146 peptide bonds in all, after releasing 4 water molecules", "150 free amino acids, after using 149 water molecules"],
  "A chain of 150 amino acids has 149 peptide bonds. Four cuts give 5 pieces and leave $149-4=145$ bonds. Hydrolysis uses one water molecule for each bond broken. Partial digestion of this kind gives mixtures such as proteoses and peptones.",
  only(*(o == (4 + 1, (150 - 1) - 4, -4) for o in [(5, 145, -4), (4, 146, -4), (5, 146, 4), (150, 0, -149)])), covers="2023-2")
q("11-09.5", 2, "Match each molecule (P to S) with its description (i to iv).\nP. Inulin\nQ. Collagen\nR. Morphine\nS. Lecithin\n(i) Alkaloid, a secondary metabolite\n(ii) Lipid that contains phosphorus\n(iii) Polymer of fructose\n(iv) Polymer of different amino acids",
  ["P-(iii), Q-(iv), R-(i), S-(ii)", "P-(iv), Q-(iii), R-(i), S-(ii)", "P-(iii), Q-(iv), R-(ii), S-(i)", "P-(iv), Q-(iii), R-(ii), S-(i)"],
  "Inulin is a polysaccharide of fructose; do not confuse it with insulin, which is a protein. Collagen is a protein, so a heteropolymer of amino acids. Morphine is an alkaloid, and lecithin is a phospholipid found in membranes.",
  "NCERT 11-09.5: Inulin is a polymer of fructose", covers="2023-3")
q("11-09.8", 2, "At a low substrate concentration, substance X cuts the rate of an enzyme reaction to $30\\%$. When the substrate concentration is raised very high, X has almost no effect. How does X most likely act?",
  ["It resembles the substrate and binds to the active site", "It binds firmly at a site away from the active site", "It denatures the enzyme", "It removes the metal ion that the enzyme needs"],
  "Plenty of substrate can overcome the inhibition only if both compete for the same place, so X is a competitive inhibitor that resembles the substrate. In the other three cases extra substrate could not bring the rate back to normal.",
  "NCERT 11-09.8: Due to its close structural similarity with the", covers="2023-12")
_rates = {2: 10, 4: 16.7, 8: 25, 16: 33.3, 32: 40, 400: 49, 800: 49.5}
q("11-09.8", 2, "The rate of an enzyme reaction was measured at different substrate concentrations.\n[S] (mM): 2, 4, 8, 16, 32\nRate (units): 10, 16.7, 25, 33.3, 40\nWith a very large amount of substrate the rate levels off at 50 units. What is the $K_m$ of the enzyme?",
  ["8 mM", "25 mM", "16 mM", "32 mM"],
  "$K_m$ is the substrate concentration at which the rate is half of $V_{max}$. Half of 50 is 25, and that rate is reached at 8 mM. The value 25 is a rate, not a concentration.",
  num(next(s for s, v in _rates.items() if v == max(50, *_rates.values()) / 2), 8, 25, 16, 32), covers="2026-3")
q("11-09.8", 2, "In a reaction the substrate has 40 units of energy, the transition state 110 units and the product 15 units. An enzyme lowers the energy of the transition state to 70 units. What are the activation energy with the enzyme and the energy released by the reaction?",
  ["30 units and 25 units", "30 units and 55 units", "70 units and 25 units", "55 units and 40 units"],
  "Activation energy is the climb from substrate to transition state: $70-40=30$. The energy released is the difference between substrate and product, $40-15=25$. The enzyme changes the climb but not the overall energy difference.",
  only(*(o == (70 - 40, 40 - 15) for o in [(30, 25), (30, 55), (70, 25), (55, 40)])))
q("11-09.8", 3, "An enzyme solution is kept in a bag through which only small molecules can pass, in a large volume of water. It loses its activity. Activity returns when the outside water, boiled and concentrated, is added back. What had left the bag?",
  ["A co-enzyme", "The apoenzyme", "A competitive inhibitor", "The substrate-binding part of the protein"],
  "The missing substance is small, survives boiling and is needed for activity, which fits a loosely bound co-enzyme. The apoenzyme is a protein: too big to leave, and boiling would denature it. Losing an inhibitor would raise the activity, not lower it.",
  "NCERT 11-09.8: the apoenzyme is only transient, usually occurring during the course of")
q("11-09.5", 1, "Iodine solution turns starch blue but does not colour cellulose, although both are made of glucose. Why?",
  ["Starch forms helices that hold iodine, and cellulose does not", "Cellulose is a heteropolymer", "Starch contains nitrogen, which binds iodine", "Cellulose is a protein"],
  "The colour comes from iodine molecules held inside the helical part of starch. Cellulose has no complex helices. Both are homopolymers of glucose and neither contains nitrogen.",
  "NCERT 11-09.5: complex helices and hence cannot hold I2")
q("11-09.7", 2, "Haemoglobin from an adult is treated so that its subunits separate but each chain stays folded. Which level of structure is lost, and how many chains are set free from one molecule?",
  ["Quaternary structure; 4 chains", "Tertiary structure; 4 chains", "Quaternary structure; 2 chains", "Primary structure; 2 chains"],
  "The arrangement of subunits with respect to one another is the quaternary structure. Adult haemoglobin has two alpha and two beta chains, so 4 are released. Each chain is still folded, so the tertiary structure is intact, and no peptide bond is broken.",
  "NCERT 11-09.7: Two of these are identical to each other. Hence, two subunits of")

# 10 Cell Cycle and Cell Division
_n2 = 16
q("11-10.4", 2, "An onion plant has $2n=16$. How many chromatids are present in (i) a root-tip cell in $G_2$, (ii) a cell formed at the end of meiosis I and (iii) an egg cell in the ovule?",
  ["32, 16, 8", "32, 8, 8", "16, 16, 8", "32, 16, 16"],
  "In $G_2$ all 16 chromosomes have been copied: 32 chromatids. Meiosis I halves the number to 8 chromosomes, but each still has two chromatids: 16. The egg has 8 chromosomes of one chromatid each.",
  only(*(o == (_n2 * 2, _n2 // 2 * 2, _n2 // 2) for o in [(32, 16, 8), (32, 8, 8), (16, 16, 8), (32, 16, 16)])), covers="2020-11")
q("11-10.4", 2, "Arrange these events of meiosis in the order in which they occur.\n(i) Crossing over between non-sister chromatids\n(ii) Separation of sister chromatids\n(iii) Pairing of homologous chromosomes\n(iv) Separation of homologous chromosomes",
  ["(iii), (i), (iv), (ii)", "(i), (iii), (iv), (ii)", "(iii), (i), (ii), (iv)", "(iii), (iv), (i), (ii)"],
  "Homologues pair in zygotene and cross over in pachytene. They separate in anaphase I. Sister chromatids stay joined until anaphase II. Crossing over cannot come before pairing, because it needs homologues lying side by side.",
  "NCERT 11-10.4: stage is characterised by the appearance of recombination nodules", covers="2021-14")
q("11-10.2", 2, "In a dividing animal cell, let Y be the distance between a centromere and the spindle pole to which its chromosome is attached. In which stage is the average value of Y smallest?",
  ["Late anaphase", "Early anaphase", "Metaphase", "It is the same in all stages"],
  "In metaphase the chromosomes lie at the equator, about as far from both poles as possible. In anaphase the centromeres lead the way towards the poles, so Y keeps falling and is smallest late in anaphase.",
  "NCERT 11-10.2: from the equatorial plate, the centromere of each chromosome", covers="2022-15")
q("11-10.2", 2, "A root-tip cell with $2n=16$ enters mitosis in the presence of a drug that stops spindle fibres from forming. Its chromatids separate but stay in one nucleus, and the drug is then washed out. How many chromosomes does the cell have now?",
  ["32", "16", "8", "64"],
  "The 16 chromosomes were copied in S phase, giving 32 chromatids. Without a spindle, the chromosomes cannot line up at the equator or be pulled apart to the poles. All 32 stay in one nucleus and each counts as a chromosome, so the cell is now $4n$.",
  num(16 * 2, 32, 16, 8, 64), covers="2023-4")
q("11-10.1", 2, "In a tissue where cells divide at random times, 40 out of 1000 cells are seen in M phase. The cell cycle lasts 25 hours. About how long is M phase?",
  ["1 hour", "4 hours", "40 minutes", "2.5 hours"],
  "The fraction of cells seen in a phase is about equal to the fraction of the cycle spent in it: $\\tfrac{40}{1000}\\times25=1$ hour. The remaining 24 hours are interphase.",
  num(F(40, 1000) * 25, 1, 4, F(40, 60), 2.5))
q("11-10.1", 2, "A cell in $G_1$ has 24 chromosomes and 10 pg of DNA. What will it have at the end of S phase?",
  ["24 chromosomes and 20 pg of DNA", "48 chromosomes and 20 pg of DNA", "48 chromosomes and 10 pg of DNA", "24 chromosomes and 10 pg of DNA"],
  "Replication doubles the DNA. The two copies stay joined at the centromere as sister chromatids of one chromosome, so the number of chromosomes does not change until they separate in anaphase.",
  "NCERT 11-10.1: increase in the chromosome number; if the cell had diploid or 2n number")
q("11-10.5", 3, "An insect has $2n=8$. Ignoring crossing over, how many genetically different kinds of gametes can one individual make, if the members of every homologous pair differ?",
  ["16", "8", "4", "256"],
  "There are 4 pairs. Each gamete receives either member of each pair, independently, so there are $2^4=16$ kinds. Crossing over would raise the number much further.",
  num(len(set(product(*[("m", "p")] * 4))), 16, 8, 4, 256))
q("11-10.1", 1, "Heart muscle cells of an adult do not divide but remain active. In which stage of the cell cycle are they?",
  ["$G_0$", "$G_1$", "$G_2$", "S"],
  "Cells that leave $G_1$ and stop dividing enter the quiescent stage $G_0$. They remain metabolically active but do not proliferate unless called on to do so.",
  "NCERT 11-10.1: quiescent stage (G0) of the cell cycle. Cells in this stage")

# 11 Photosynthesis in Higher Plants
q("11-11.8", 2, r"In $\ce{C4}$ plants, which molecule first accepts $\ce{CO2}$, and in which cells?",
  ["PEP, in mesophyll cells", "RuBP, in mesophyll cells", "PEP, in bundle sheath cells", "RuBP, in bundle sheath cells"],
  r"PEP carboxylase in mesophyll cells joins $\ce{CO2}$ to phosphoenolpyruvate (PEP), giving the 4-carbon oxaloacetic acid. RuBP accepts $\ce{CO2}$ later, in the bundle sheath cells.",
  "NCERT 11-11.8: pyruvate (PEP) and is present in the mesophyll cells")
q("11-11.5", 2, r"Thylakoids are separated from the stroma and kept in light with water, ADP, phosphate and $\ce{NADP+}$, but without $\ce{CO2}$. Which substances will they form?",
  [r"ATP, NADPH and $\ce{O2}$", "ATP and sugar only", r"Sugar and $\ce{O2}$ only", "No new substances"],
  r"The light reactions take place in the thylakoid membranes and need no $\ce{CO2}$. They make ATP and NADPH and release $\ce{O2}$ from water. Sugar is made in the stroma, where $\ce{CO2}$ is fixed.",
  "NCERT 11-11.5: include light absorption, water splitting, oxygen", covers="2020-2")
q("11-11.6", 2, r"Chloroplasts are given only light of wavelength 710 nm. ATP is formed, but almost no $\ce{O2}$ is released and no NADPH is made. Why?",
  ["Only PS I is excited, and its electrons return to it by cyclic flow", "Only PS II is excited, and its electrons go to oxygen", "Both photosystems work, but the stroma uses up the NADPH at once", "Light of this wavelength splits water without forming ATP"],
  "PS II works at 680 nm, so beyond this wavelength it is hardly excited, water is not split and no oxygen forms. PS I sends its electrons back through the electron transport chain. This cyclic flow gives ATP but no NADPH.",
  "NCERT 11-11.6: but not of NADPH + H+. Cyclic photophosphorylation also occurs when", covers="2021-7")
_leaf = {"X": {15: 14, 20: 19, 25: 22, 30: 18, 35: 12, 40: 5}, "Y": {15: 4, 20: 11, 25: 21, 30: 31, 35: 38, 40: 36}}
_top = {k: max(v, key=v.get) for k, v in _leaf.items()}
q("11-11.10", 2, "The rate of photosynthesis (arbitrary units) of two crops was measured at different leaf temperatures.\nTemperature ($^\\circ$C): 15, 20, 25, 30, 35, 40\nCrop X: 14, 19, 22, 18, 12, 5\nCrop Y: 4, 11, 21, 31, 38, 36\nWhat could X and Y be?",
  ["X: wheat, Y: maize", "X: maize, Y: wheat", "X: sorghum, Y: maize", "X: sugarcane, Y: potato"],
  r"X does best near $25\,^\circ$C, as a $\ce{C3}$ plant of cooler places such as wheat does. Y does best near $35\,^\circ$C and reaches a higher rate, as a tropical $\ce{C4}$ plant such as maize does. Sorghum and sugarcane are $\ce{C4}$, so they do not fit X.",
  only(*((_top[a[0]] < 30) == a[1] and (_top[b[0]] < 30) == b[1] for a, b in
         [(("X", True), ("Y", False)), (("X", False), ("Y", True)), (("X", False), ("Y", False)), (("X", False), ("Y", True))])), covers="2021-9")
_low, _high = [10, 20, 28, 30, 30], [10, 20, 30, 40, 48]
q("11-11.10", 2, "The rate of photosynthesis of a leaf was measured in increasing light at two concentrations of $\\ce{CO2}$.\nLight (units): 1, 2, 3, 4, 5\nRate at $0.03\\%$ $\\ce{CO2}$: 10, 20, 28, 30, 30\nRate at $0.10\\%$ $\\ce{CO2}$: 10, 20, 30, 40, 48\nWhat limits the rate at $0.03\\%$ $\\ce{CO2}$ when the light is (i) 1 unit and (ii) 5 units?",
  ["(i) light, (ii) $\\ce{CO2}$", "(i) $\\ce{CO2}$, (ii) light", "(i) light, (ii) light", "(i) $\\ce{CO2}$, (ii) $\\ce{CO2}$"],
  "At 1 unit, extra $\\ce{CO2}$ does not help but extra light does, so light is limiting. At 5 units, extra light at $0.03\\%$ $\\ce{CO2}$ no longer helps, but more $\\ce{CO2}$ raises the rate from 30 to 48, so $\\ce{CO2}$ is limiting.",
  only(*((("light" if _low[1] > _low[0] and _high[0] == _low[0] else "CO2"), ("CO2" if _low[4] == _low[3] and _high[4] > _low[4] else "light")) == o
         for o in [("light", "CO2"), ("CO2", "light"), ("light", "light"), ("CO2", "CO2")])), covers="2024-9")
q("11-11.4", 2, "Seedlings of a mutant plant cannot make carotenoids. They grow in dim light but lose their green colour and die in bright light. What does this show about carotenoids?",
  ["They protect chlorophyll from being oxidised in light", "They are the reaction centre of PS II", "They absorb red light that chlorophyll cannot use", "They split water when light is strong"],
  "Carotenoids are accessory pigments. Besides widening the range of light used, they protect chlorophyll a from photo-oxidation. They absorb blue and green light, not red. The reaction centre is always a chlorophyll a molecule.",
  "NCERT 11-11.4: for photosyntesis but also protect chlorophyll a from photo-oxidation", covers="2025-4")
q("11-11.6", 3, "Thylakoids are soaked in a solution of pH 4 in the dark until their inside is also at pH 4. They are then moved, still in the dark, to a solution of pH 8 with ADP and phosphate. What happens?",
  ["ATP is formed, because protons flow out through ATP synthase", "ATP is formed, because protons are pumped in by the electron transport chain", "No ATP is formed, because ATP synthase needs light", "No ATP is formed, because the protons are used to make NADPH"],
  "ATP synthase only needs a proton gradient. Here the lumen has many protons and the outside has few, just as after water splitting and electron transport in light. Protons flow out through ATP synthase and ATP is made without light.",
  "NCERT 11-11.6: Chemiosmosis requires a membrane, a proton pump, a proton", covers="2026-4")
q("11-11.7", 2, "How many ATP and NADPH molecules does the Calvin cycle use to make the carbon skeletons of one molecule of sucrose ($\\ce{C12H22O11}$)?",
  ["36 ATP and 24 NADPH", "18 ATP and 12 NADPH", "24 ATP and 36 NADPH", "36 ATP and 36 NADPH"],
  "Each $\\ce{CO2}$ fixed needs 3 ATP and 2 NADPH. Sucrose has 12 carbon atoms, so $12\\times3=36$ ATP and $12\\times2=24$ NADPH. The numbers 18 and 12 are for one glucose.",
  only(*(o == (12 * (2 + 1), 12 * 2) for o in [(36, 24), (18, 12), (24, 36), (36, 36)])))
q("11-11.2", 2, "A green alga is given water containing the heavy isotope $\\ce{^{18}O}$ and ordinary $\\ce{CO2}$. In which product of photosynthesis will the heavy oxygen appear first?",
  ["The oxygen gas released", "The glucose formed", "The starch stored", "The 3-phosphoglyceric acid formed"],
  "The oxygen released in photosynthesis comes from the splitting of water, not from $\\ce{CO2}$. The oxygen atoms of sugar come from $\\ce{CO2}$, which was not labelled.",
  "NCERT 11-11.2: that the O2 evolved by the green plant comes from H2O, not from")
q("11-11.9", 2, r"On a hot day the stomata of a $\ce{C3}$ leaf nearly close. $\ce{O2}$ builds up inside and $\ce{CO2}$ falls. What is the direct effect on carbon fixation?",
  ["RuBisCO binds more oxygen, and one PGA and one phosphoglycolate form from RuBP", "RuBisCO binds more oxygen, and extra ATP is made", "PEP carboxylase takes over the fixation of carbon", "Two molecules of PGA form from every RuBP, as before"],
  "The active site of RuBisCO can bind both gases, and more $\\ce{O2}$ with less $\\ce{CO2}$ favours oxygenation. This photorespiration makes neither sugar nor ATP; it uses ATP up and releases $\\ce{CO2}$. PEP carboxylase does this work in $\\ce{C4}$ plants, which avoid the loss.",
  "NCERT 11-11.9: phosphoglycolate (2 Carbon) in a pathway called photorespiration")
q("11-11.8", 3, "In maize, $\\ce{CO2}$ is released from a $\\ce{C4}$ acid in the bundle sheath cells and then fixed again. What does the plant gain from this?",
  ["A high $\\ce{CO2}$ concentration around RuBisCO, which limits photorespiration", "Extra ATP, because the $\\ce{C4}$ pathway releases energy", "Fixation of $\\ce{CO2}$ without using RuBisCO at all", "Release of $\\ce{O2}$ close to RuBisCO"],
  "The $\\ce{C4}$ pathway works as a pump that concentrates $\\ce{CO2}$ where RuBisCO is found, so RuBisCO acts mainly as a carboxylase. This costs extra ATP, not less, and sugar is still made by RuBisCO in the Calvin cycle.",
  "NCERT 11-11.9: RuBisCO functions as a carboxylase minimising the oxygenase activity")

# 12 Respiration in Plants
q("11-12.4", 2, "Arrange these steps in the order in which carbon from glucose passes through them in aerobic respiration.\n(i) Citrate is changed to isocitrate\n(ii) Fructose 1,6-bisphosphate is split\n(iii) Succinate is changed to malate\n(iv) Pyruvate loses one carbon as $\\ce{CO2}$",
  ["(ii), (iv), (i), (iii)", "(ii), (i), (iv), (iii)", "(iv), (ii), (i), (iii)", "(ii), (iv), (iii), (i)"],
  "Fructose 1,6-bisphosphate is split in glycolysis, in the cytoplasm. Pyruvate then enters the mitochondrion and is decarboxylated to acetyl CoA. In the Krebs' cycle citrate comes first, and succinate and malate appear near the end.",
  "NCERT 11-12.4: Citrate is then isomerised to isocitrate. It is followed by two successive", covers="2022-2")
q("11-12.4", 3, "A chemical makes the inner mitochondrial membrane freely permeable to protons, without touching the electron transport chain. What happens in actively respiring mitochondria when it is added?",
  ["ATP synthesis falls sharply but oxygen is still used", "ATP synthesis and oxygen use both stop at once", "ATP synthesis rises because protons return faster", "Protons collect in the intermembrane space and the pH there falls"],
  "Electron transport pumps protons into the intermembrane space, and ATP forms when they return through ATP synthase. If the membrane leaks, protons return without passing through the enzyme. The gradient is lost and little ATP forms, while electrons still flow to oxygen.",
  "NCERT 11-12.4: membrane protein complex that forms the", covers="2022-14")
q("11-12.4", 2, "Plant cells are broken and separated into three fractions: cytosol, mitochondrial matrix and inner mitochondrial membrane. In which fraction is the activity of each enzyme highest?\nP. Lactate dehydrogenase or alcohol dehydrogenase\nQ. Citrate synthase\nR. Cytochrome c oxidase",
  ["P: cytosol, Q: matrix, R: inner membrane", "P: matrix, Q: cytosol, R: inner membrane", "P: cytosol, Q: inner membrane, R: matrix", "P: inner membrane, Q: matrix, R: cytosol"],
  "Fermentation enzymes work in the cytosol. The Krebs' cycle, which starts with citrate synthase, runs in the matrix. Cytochrome c oxidase is complex IV of the electron transport system, which is built into the inner membrane.",
  "NCERT 11-12.4: oxidase complex containing cytochromes", covers="2024-10")
q("11-12.4", 3, "Mitochondria are given a drug that blocks only the passage of electrons from complex I to ubiquinone. They then oxidise 10 NADH and 2 $\\ce{FADH2}$ in the usual way as far as they can. Using the values 3 ATP per NADH and 2 ATP per $\\ce{FADH2}$, how many ATP are made?",
  ["4", "30", "34", "0"],
  "Electrons of NADH enter at complex I, so they are stuck. Electrons of $\\ce{FADH2}$ enter through complex II and reach ubiquinone without complex I, giving $2\\times2=4$ ATP. A block at complex III would have stopped both.",
  num(sum(n * atp for n, atp, enters in [(10, 3, "I"), (2, 2, "II")] if enters != "I"), 4, 30, 34, 0), covers="2025-5")
_carbons = {"alpha-ketoglutaric acid": 5, "oxaloacetic acid": 4, "succinic acid": 4, "citric acid": 6}
q("11-12.6", 2, "Glutamic acid is a 5-carbon amino acid. Cells can make it by adding an amino group to a keto acid with the same number of carbon atoms. Which member of the Krebs' cycle is used?",
  ["alpha-Ketoglutaric acid", "Oxaloacetic acid", "Succinic acid", "Citric acid"],
  "alpha-Ketoglutaric acid has 5 carbon atoms and a keto group. Oxaloacetic acid is a keto acid with 4 carbons, succinic acid has 4 carbons and no keto group, and citric acid has 6. Drawing off such compounds for synthesis is why the pathway is called amphibolic.",
  only(*(c == 5 for c in _carbons.values())), covers="2021-11")
_rq = lambda c, h, o: F(c) / (c + F(h, 4) - F(o, 2))
q("11-12.7", 2, "What is the respiratory quotient when malic acid ($\\ce{C4H6O5}$) is completely oxidised to $\\ce{CO2}$ and water?",
  ["1.33", "1.0", "0.75", "0.7"],
  "$\\ce{C4H6O5 + 3O2 -> 4CO2 + 3H2O}$. So RQ $=\\dfrac{4}{3}=1.33$. Organic acids already hold much oxygen, so they need less from outside and their RQ is above 1. Carbohydrates give 1 and fats about 0.7.",
  num(round(float(_rq(4, 6, 5)), 2), 1.33, 1.0, .75, .7))
q("11-12.3", 2, "Taking the net gain as 38 ATP for each glucose in aerobic respiration, how many glucose molecules must yeast ferment to alcohol to gain as much ATP as from one glucose respired aerobically?",
  ["19", "2", "38", "9.5"],
  "Fermentation gives a net gain of only 2 ATP for each glucose, from glycolysis. So $\\tfrac{38}{2}=19$ molecules are needed. Most of the energy stays locked in the alcohol.",
  num(38 / (4 - 2), 19, 2, 38, 9.5))
q("11-12.4", 2, "Of the six carbon atoms of a glucose molecule respired aerobically, how many leave as $\\ce{CO2}$ in (i) glycolysis, (ii) the change of pyruvic acid to acetyl CoA and (iii) the Krebs' cycle?",
  ["0, 2, 4", "0, 0, 6", "2, 2, 2", "0, 4, 2"],
  "Glycolysis turns one 6-carbon glucose into two 3-carbon pyruvic acids with no loss of carbon. Each pyruvic acid loses one carbon to become the 2-carbon acetyl group (2 in all). Each acetyl group then gives two $\\ce{CO2}$ in the Krebs' cycle (4 in all).",
  only(*(o == (6 - 2 * 3, 2 * (3 - 2), 2 * 2) for o in [(0, 2, 4), (0, 0, 6), (2, 2, 2), (0, 4, 2)])))
q("11-12.3", 2, "Yeast growing in a closed tank of sugar solution stops producing alcohol after some time, though sugar is left. What is the most likely reason?",
  ["The alcohol has reached a concentration that poisons the yeast", "The yeast has run out of oxygen", "Alcohol dehydrogenase works only in light", "Glycolysis cannot run without the Krebs' cycle"],
  "Yeasts poison themselves to death when the alcohol concentration reaches about 13 per cent. Fermentation needs no oxygen, and glycolysis can go on without the Krebs' cycle as long as $\\ce{NAD+}$ is formed again.",
  "NCERT 11-12.3: concentration of alcohol reaches about 13 per")

# 13 Plant Growth and Development
q("11-13.1", 1, "A root is 2.0 cm long and grows arithmetically at $0.5$ cm per day. How long will it be after 10 days?",
  ["7.0 cm", "5.0 cm", "12.0 cm", "20.0 cm"],
  "In arithmetic growth a constant length is added each day: $L_t=L_0+rt=2.0+0.5\\times10=7.0$ cm. Leaving out the starting length gives the wrong value 5.0 cm.",
  num(2 + sum(.5 for _ in range(10)), 7, 5, 12, 20))
q("11-13.1", 2, "In two days leaf P grows from 5 cm$^2$ to 10 cm$^2$, and leaf Q from 50 cm$^2$ to 55 cm$^2$. Which statement is correct?",
  ["Absolute growth is equal, but relative growth is ten times higher in P", "Absolute growth is equal, and so is relative growth", "Absolute growth is higher in Q, and relative growth is higher in P", "Relative growth is equal, but absolute growth is higher in P"],
  "Both leaves add 5 cm$^2$, so absolute growth is the same. Relative growth compares the gain with the starting size: $\\tfrac55=100\\%$ for P and $\\tfrac5{50}=10\\%$ for Q.",
  only((10 - 5 == 55 - 50) and F(5, 5) / F(5, 50) == 10, F(5, 5) == F(5, 50), 55 - 50 > 10 - 5, 10 - 5 > 55 - 50))
q("11-13.4", 2, "The shoot tip of a bean plant is cut off. On half of the plants, auxin paste is put on the cut end. What is expected?",
  ["Side buds grow out only in the plants without auxin", "Side buds grow out only in the plants with auxin", "Side buds grow out in all the plants", "Side buds stay dormant in all the plants"],
  "Auxin from the growing tip keeps the lateral buds from growing: apical dominance. Removing the tip removes the auxin and the buds grow. Auxin paste replaces the tip, so the buds stay dormant.",
  "NCERT 11-13.4: Removal of shoot tips (decapitation) usually results in the growth of lateral")
q("11-13.4", 2, "A mutant plant wilts quickly in dry soil because its stomata stay open. Spraying it with a certain growth regulator closes the stomata and prevents wilting. Which growth regulator can the mutant not make?",
  ["Abscisic acid", "Gibberellic acid", "Cytokinin", "Auxin"],
  "Abscisic acid, the stress hormone, makes stomata close when water is short. The mutant lacks it, so supplying it repairs the fault. Gibberellins, cytokinins and auxins mainly promote growth and division.",
  "NCERT 11-13.4: ABA inhibits seed germination. ABA stimulates the closure of stomata")
q("11-13.4", 2, "Cabbage grows as a rosette with very short internodes. Which treatment would make its stem lengthen just before flowering?",
  ["Gibberellin", "Abscisic acid", "Ethylene", "Cytokinin"],
  "Gibberellins promote bolting, the sudden lengthening of internodes before flowering in rosette plants such as cabbage and beet. Abscisic acid is mainly an inhibitor, ethylene promotes ageing and ripening, and cytokinins act mainly on cell division.",
  "NCERT 11-13.4: leading to early seed production. Gibberellins also promotes bolting")
q("11-13.2", 2, "In a woody dicot stem, fully formed parenchyma cells begin to divide again and form cork cambium, whose cells later become cork. Which two processes are these, in order?",
  ["Dedifferentiation, then redifferentiation", "Redifferentiation, then dedifferentiation", "Differentiation, then dedifferentiation", "Dedifferentiation, then senescence"],
  "Mature cells regaining the power to divide is dedifferentiation. When the cells formed by this new meristem mature and lose the power to divide again, taking up special jobs, it is redifferentiation.",
  "NCERT 11-13.2: cambium and cork cambium from fully differentiated parenchyma cells")
q("11-13.3", 2, "A buttercup plant bears one kind of leaf under water and a different kind in air. What does this show?",
  ["Plasticity: the same genes give different forms in different surroundings", "A mutation in the cells of the submerged leaves", "Loss of genes from the submerged part", "Dedifferentiation of the leaf epidermis"],
  "All cells of the plant come from one zygote and have the same genes. The surroundings change how the leaf develops. This heterophylly is an example of plasticity.",
  "NCERT 11-13.3: heterophyllous development due to environment (Figure 13.9)")

# 14 Breathing and Exchange of Gases
_hill = lambda p, half: p ** 2.8 / (p ** 2.8 + half ** 2.8)  # the two curves drawn in bio-oxygen-curves.svg
q("11-14.4", 2, "The figure shows oxygen dissociation curves of haemoglobin under two conditions, P and Q. Blood that is fully saturated carries 20 mL of oxygen in every 100 mL. At a partial pressure of 40 mm Hg, how much more oxygen has been given up by 100 mL of blood under condition Q than under P, and what could have changed P into Q?",
  ["5 mL more; a rise in $\\ce{pCO2}$", "5 mL more; a fall in $\\ce{H+}$ concentration", "15 mL more; a rise in $\\ce{pCO2}$", "10 mL more; a fall in temperature"],
  "At 40 mm Hg the saturation is $75\\%$ on P and $50\\%$ on Q. The difference, $25\\%$ of 20 mL, is 5 mL. High $\\ce{pCO2}$, high $\\ce{H+}$ and high temperature shift the curve to the right and make haemoglobin release oxygen more easily. A fall in $\\ce{H+}$ or temperature shifts it to the left.",
  num(round(20 * (_hill(40, 40 / 3 ** (1 / 2.8)) - _hill(40, 40)), 6), 5, -5, 15, 10), covers="2024-15",
  figure=("img/bio-oxygen-curves.svg", "Graph of haemoglobin saturation in per cent against partial pressure of oxygen from 0 to 100 mm Hg. Two S-shaped curves: solid curve P lies to the left of dashed curve Q, with grid lines at every 20 mm Hg and every 25 per cent."))
q("11-14.4", 2, "Compared with blood in the lungs, what is true of blood in the capillaries of a hard-working leg muscle, and how does it affect oxyhaemoglobin?",
  ["pH is lower and temperature higher, so more oxygen is released", "pH is higher and temperature higher, so more oxygen is released", "pH is lower and temperature lower, so less oxygen is released", "pH is higher and temperature lower, so more oxygen is released"],
  "Working muscle gives out $\\ce{CO2}$, acid and heat. More $\\ce{H+}$ means a lower pH. Low $\\ce{pO2}$, high $\\ce{pCO2}$, high $\\ce{H+}$ and a higher temperature all favour the release of oxygen, just where it is needed.",
  "NCERT 11-14.4: the conditions are favourable for dissociation", covers="2025-7")
q("11-14.2", 2, "A person's tidal volume is 500 mL, inspiratory reserve volume 2700 mL, expiratory reserve volume 1000 mL and residual volume 1100 mL. What are the vital capacity and the functional residual capacity?",
  ["4200 mL and 2100 mL", "5300 mL and 2100 mL", "4200 mL and 1600 mL", "3200 mL and 1500 mL"],
  "Vital capacity is all the air that can be moved: $500+2700+1000=4200$ mL. Functional residual capacity is what stays in the lungs after a normal expiration: $1000+1100=2100$ mL. 5300 mL is the total lung capacity.",
  only(*(o == (500 + 2700 + 1000, 1000 + 1100) for o in [(4200, 2100), (5300, 2100), (4200, 1600), (3200, 1500)])))
q("11-14.3", 2, "A blood sample from a healthy resting person has $\\ce{pO2}=40$ mm Hg and $\\ce{pCO2}=45$ mm Hg. From which vessel was it most likely taken?",
  ["Pulmonary artery", "Pulmonary vein", "Aorta", "Renal artery"],
  "These are the values for deoxygenated blood. Only the pulmonary artery in the list carries deoxygenated blood, from the right ventricle to the lungs. Pulmonary vein, aorta and renal artery carry oxygenated blood, with $\\ce{pO2}$ about 95 and $\\ce{pCO2}$ about 40.",
  "NCERT 11-14.3: CO2 0.3 40 45 40 45")
q("11-14.4", 2, "A drug blocks carbonic anhydrase in red blood cells. Which form of $\\ce{CO2}$ transport is most affected?",
  ["Bicarbonate, which normally carries about $70\\%$ of the $\\ce{CO2}$", "Carbamino-haemoglobin, which normally carries about $70\\%$ of the $\\ce{CO2}$", "Dissolved $\\ce{CO2}$, which normally carries about $25\\%$ of the $\\ce{CO2}$", "Bicarbonate, which normally carries about $7\\%$ of the $\\ce{CO2}$"],
  "Carbonic anhydrase speeds up the change of $\\ce{CO2}$ and water to carbonic acid, which splits into $\\ce{H+}$ and bicarbonate. About $70\\%$ of $\\ce{CO2}$ travels as bicarbonate, 20 to $25\\%$ on haemoglobin and about $7\\%$ dissolved in plasma.",
  "NCERT 11-14.4: transported by RBCs whereas 70 per cent of it is carried as bicarbonate")
q("11-14.2", 2, "What happens when the diaphragm and the external intercostal muscles contract?",
  ["Lung volume rises, pressure in the lungs falls and air flows in", "Lung volume rises, pressure in the lungs rises and air flows in", "Lung volume falls, pressure in the lungs rises and air flows out", "Lung volume falls, pressure in the lungs falls and air flows out"],
  "The diaphragm flattens and the ribs lift, so the thorax and the lungs grow larger. A larger volume lowers the pressure below that of the atmosphere, so air moves in. Air always flows from higher to lower pressure.",
  "NCERT 11-14.2: decreases the intra-pulmonary pressure to less than the atmospheric")
q("11-14.6", 2, "In a long-term smoker the walls between many alveoli have broken down, leaving fewer and larger air spaces. Why is the person short of breath?",
  ["The surface area for gas exchange is reduced", "The bronchi are narrowed by an allergy", "Haemoglobin can no longer bind oxygen", "The solubility of oxygen in blood is reduced"],
  "This is emphysema. Many tiny alveoli give a large surface; when their walls break, the area falls even if the air volume is the same. Narrowed, inflamed bronchi are a feature of asthma.",
  "NCERT 11-14.6: Emphysema is a chronic disorder in which alveolar walls are damaged")

# 15 Body Fluids and Circulation
q("11-15.3", 1, "A person has a stroke volume of 70 mL and a heart rate of 72 beats per minute. What is their cardiac output, approximately?",
  ["5 L per minute", "1 L per minute", "2.5 L per minute", "50 L per minute"],
  r"Cardiac output = stroke volume × heart rate = $70\times72=5040$ mL per minute, about 5 L per minute.",
  num(round(70 * 72 / 1000), 5, 1, 2.5, 50))
q("11-15.2", 2, "A parasite blocks the lymph vessels of a leg, and the leg swells badly. What is the main reason?",
  ["Tissue fluid that is normally drained back into the veins collects in the leg", "Red blood cells leak out and multiply between the cells", "The heart pumps more blood into the leg to clear the block", "Lymph vessels stop supplying oxygen to the leg"],
  "Fluid keeps leaving the capillaries, and the lymphatic system collects it and returns it to the major veins. If this drainage is blocked, the fluid stays between the cells. Red cells normally stay in the capillaries, and lymph is not the carrier of oxygen.",
  "NCERT 11-15.2: called the lymphatic system collects this fluid and drains it back to the", covers="2022-5")
q("11-15.1", 2, "A person's red blood cells clump with anti-B serum but not with anti-A serum. Whose blood can this person safely receive, considering only the ABO system?",
  ["Donors of group B or O", "Donors of group A or O", "Donors of group O only", "Donors of any group"],
  "Clumping with anti-B means the cells carry antigen B only, so the group is B. The plasma has anti-A, so cells with antigen A must be avoided. Group O cells carry neither antigen and are safe.",
  only(*(o == {g for g, ag in {"A": "A", "B": "B", "AB": "AB", "O": ""}.items() if not set(ag) & ({"A", "B"} - {"B"})} for o in [{"B", "O"}, {"A", "O"}, {"O"}, {"A", "B", "AB", "O"}])))
q("11-15.1", 2, "An Rh-negative woman had an Rh-positive first child and was given no treatment. She is pregnant again. In which case is the second foetus in danger from her anti-Rh antibodies?",
  ["If the foetus is Rh-positive", "If the foetus is Rh-negative", "If the foetus has the same ABO group as the mother", "Whatever the Rh type of the foetus"],
  "At the first delivery some Rh-positive cells may enter her blood, and she makes anti-Rh antibodies. These can cross into the next foetus but harm it only if its red cells carry the Rh antigen. Giving her anti-Rh antibodies just after the first delivery would have prevented this.",
  "NCERT 11-15.1: can leak into the blood of the foetus (Rh+ve) and destroy the foetal RBCs", covers="2026-7")
q("11-15.3", 2, "On an ECG strip, five complete heart cycles, measured from one QRS complex to the next, take 4 seconds. What is the heart rate, and what does each QRS complex represent?",
  ["75 beats per minute; depolarisation of the ventricles", "75 beats per minute; repolarisation of the ventricles", "60 beats per minute; depolarisation of the atria", "80 beats per minute; depolarisation of the ventricles"],
  "One cycle takes $\\tfrac45=0.8$ s, so there are $\\tfrac{60}{0.8}=75$ beats in a minute. The QRS complex marks the depolarisation of the ventricles, which starts their contraction. The P-wave belongs to the atria and the T-wave to the repolarisation of the ventricles.",
  "NCERT 11-15.3: The QRS complex represents the depolarisation of the ventricles")
q("11-15.3", 2, "A doctor hears a normal first heart sound but an abnormal second one. Which valves should be examined first?",
  ["The semilunar valves", "The bicuspid and tricuspid valves", "The valves in the veins of the legs", "The tricuspid valve only"],
  "The first sound (lub) comes from the closing of the tricuspid and bicuspid valves. The second sound (dub) comes from the closing of the semilunar valves at the start of ventricular diastole.",
  "NCERT 11-15.3: the second heart sound (dub) is associated with the closure of the")
q("11-15.5", 2, "The parasympathetic nerve supply to the heart of an animal is stimulated. What happens to its cardiac output?",
  ["It falls, because the heart beats more slowly", "It rises, because the heart beats faster", "It stays the same, because the heart makes its own beat", "It falls, because the heart stops responding to the SAN"],
  "The heart is myogenic, but nerves can change its pace. Parasympathetic signals lower the heart rate and the speed of conduction, so the output falls. Sympathetic signals and adrenal medullary hormones raise it. The SAN remains the pacemaker.",
  "NCERT 11-15.5: On the other hand, parasympathetic neural signals (another component")
q("11-15.1", 2, "Blood drawn into a tube with a substance that binds calcium ions stays liquid. Which step of clotting is stopped?",
  ["Formation of thrombin, so fibrinogen is not changed to fibrin", "Formation of fibrinogen in the plasma", "Formation of red blood cells in the marrow", "Trapping of dead cells by ready-made fibrin"],
  "Calcium ions are needed for the chain of reactions that turns prothrombin into thrombin. Thrombin changes the soluble fibrinogen into threads of fibrin, which form the clot. Fibrinogen is already present in plasma, but it does not turn into fibrin.",
  "NCERT 11-15.1: coagulation. Calcium ions play a very important role in clotting")

# 16 Excretory Products and their Elimination
q("11-16.2", 2, "A poison stops ATP production in the cells of the kidney tubules. Which substance in the filtrate can still be reabsorbed to some extent by the process normally used for it?",
  ["Urea", "Glucose", "Amino acids", "$\\ce{Na+}$"],
  "Nitrogenous wastes such as urea are absorbed passively, down a concentration gradient, which needs no ATP. Glucose, amino acids and $\\ce{Na+}$ are reabsorbed actively, so they would be lost in the urine.",
  "NCERT 11-16.2: are reabsorbed actively whereas the nitrogenous wastes are absorbed by", covers="2020-10")
q("11-16.3", 2, "The lining of the proximal convoluted tubule of the kidney and the lining of the small intestine both carry a dense brush of microvilli. Which shared job explains this?",
  ["Rapid absorption of substances such as glucose into the blood", "Filtration of blood under pressure", "Secretion of digestive enzymes into the blood", "Movement of fluid by beating"],
  "A brush border greatly increases the surface area. The intestine absorbs digested food, and the proximal tubule takes back nearly all essential nutrients and most of the water and electrolytes. Filtration happens in the glomerulus. Microvilli do not beat; cilia do.",
  "NCERT 11-16.3: brush border epithelium which increases the surface area for reabsorption", covers="2021-12")
q("11-16.3", 2, "Match each place (P to R) with the lining epithelium that suits its job (i to iii).\nP. Alveolus of the lung\nQ. Proximal convoluted tubule\nR. Fallopian tube\n(i) Cuboidal cells with a brush border\n(ii) Cells with beating cilia\n(iii) A single layer of thin, flat cells",
  ["P-(iii), Q-(i), R-(ii)", "P-(iii), Q-(ii), R-(i)", "P-(i), Q-(iii), R-(ii)", "P-(ii), Q-(i), R-(iii)"],
  "Gases diffuse fastest through thin, flat squamous cells. Reabsorption needs a large surface, given by the brush border of cuboidal cells. Cilia in the fallopian tube help to move the ovum along.",
  "NCERT 11-16.3: PCT is lined by simple cuboidal", covers="2023-1 2021-1")
q("11-16.5", 2, "A person quickly drinks 1.5 litres of water. What change follows in the next hour?",
  ["Less ADH is released and a large volume of dilute urine forms", "More ADH is released and a small volume of concentrated urine forms", "Less ADH is released and a small volume of concentrated urine forms", "More aldosterone is released and a large volume of dilute urine forms"],
  "Extra body fluid switches off the osmoreceptors, so the hypothalamus releases less ADH. Without ADH, the latter parts of the tubule take back less water, and the urine is plentiful and dilute. Losing water has the opposite effect.",
  "NCERT 11-16.5: can switch off the osmoreceptors and suppress the ADH release to complete", covers="2022-7")
q("11-16.5", 2, "The artery to a kidney is partly narrowed, so the blood pressure in the glomeruli falls. What does the kidney do, and how does it affect the pressure of the blood in the body?",
  ["It releases renin, and the blood pressure rises", "It releases renin, and the blood pressure falls", "It stops releasing renin, and the blood pressure rises", "It releases atrial natriuretic factor, and the blood pressure falls"],
  "The juxtaglomerular cells sense the fall and release renin. This leads to angiotensin II, which narrows blood vessels and makes the adrenal cortex release aldosterone, so $\\ce{Na+}$ and water are kept back. Both effects raise the blood pressure. ANF comes from the heart and works against this system.",
  "NCERT 11-16.5: flow/glomerular blood pressure/GFR can activate the JG cells to release", covers="2025-6")
q("11-16.2", 2, "A person's glomerular filtration rate is 125 mL per minute and the urine passed in 24 hours is 1.8 litres. What percentage of the filtrate was reabsorbed?",
  ["$99\\%$", "$90\\%$", "$98.2\\%$", "$1\\%$"],
  "Filtrate in a day: $125\\times60\\times24=180000$ mL $=180$ L. Only 1.8 L leaves as urine, which is $1\\%$. So $99\\%$ was taken back by the tubules.",
  num(100 * (1 - 1.8 / (125 * 60 * 24 / 1000)), 99, 90, 98.2, 1))
q("11-16.4", 2, "A desert mammal makes very concentrated urine. Compared with a mammal that lives near water, its kidneys are expected to have which feature?",
  ["Longer loops of Henle reaching deep into the medulla", "Shorter loops of Henle lying in the cortex", "Larger glomeruli and no loops of Henle", "Vasa recta that are absent"],
  "The counter current in the loop of Henle and vasa recta builds up a high concentration in the inner medulla. Water then leaves the collecting duct and the urine becomes concentrated. Longer loops can build a steeper gradient.",
  "NCERT 11-16.4: loop and vasa recta play a significant role in this. The flow of filtrate in")
q("11-16.1", 2, "Birds get rid of nitrogen mainly as uric acid. What advantage does this give them over animals that excrete ammonia?",
  ["Very little water is lost, because uric acid is the least toxic", "Uric acid is highly soluble and leaves by diffusion", "Uric acid needs no energy to make", "Uric acid holds no nitrogen, so nitrogen is saved"],
  "Ammonia is very toxic and must be removed with a large amount of water. Uric acid is the least toxic and can be passed out as a paste with little water. It does contain nitrogen, and it takes more energy to make than ammonia.",
  "NCERT 11-16.1: whereas uric acid, being the least toxic, can be removed with a minimum")
q("11-16.6", 1, "Both glucose and ketone bodies are found in a person's urine. Which condition does this suggest?",
  ["Diabetes mellitus", "Diabetes insipidus", "Renal calculi", "Gout"],
  "Without enough insulin action, blood glucose rises too high for the tubules to take it all back, and fats are broken down to ketone bodies. In diabetes insipidus the urine is plentiful and dilute but has no glucose.",
  "NCERT 11-16.6: of glucose (Glycosuria) and ketone bodies (Ketonuria) in urine are")

# 17 Locomotion and Movement
q("11-17.2", 2, "A substance that binds calcium ions very tightly is injected into a muscle fibre. The motor nerve is then stimulated. What happens?",
  ["No contraction, because troponin keeps masking the myosin-binding sites on actin", "No contraction, because myosin heads lose their ATPase", "A normal contraction, because calcium is needed only for relaxation", "A stronger contraction, because calcium normally blocks actin"],
  "Calcium released from the sarcoplasmic reticulum must bind to troponin to uncover the active sites on actin. If the calcium is trapped, the sites stay masked and no cross bridges form. The ATPase in the myosin head is not affected.",
  "NCERT 11-17.2: Ca++ level leads to the binding of calcium with a subunit of troponin on", covers="2020-5")
_sarc, _short, _a = 2.4, 2.0, 1.6
q("11-17.2", 2, "In a relaxed muscle fibre the sarcomere is 2.4 micrometres long and the A band 1.6 micrometres. The sarcomere shortens to 2.0 micrometres. What are the lengths of the A band and of one full I band now?",
  ["1.6 and 0.4 micrometres", "1.2 and 0.8 micrometres", "1.6 and 0.8 micrometres", "1.4 and 0.6 micrometres"],
  "Calcium uncovers actin, myosin heads pull the thin filaments towards the centre of the A band and the Z lines come closer. The filaments slide but do not shorten, so the A band stays 1.6. A sarcomere is one A band plus two half I bands, so the I band is $2.0-1.6=0.4$.",
  only(*(isclose(a, _a) and isclose(i, _short - _a) for a, i in [(1.6, .4), (1.2, .8), (1.6, .8), (1.4, .6)])), covers="2026-8")
q("11-17.2", 2, "Which protein of the muscle fibre splits ATP to power the sliding of the filaments?",
  ["Myosin", "Tropomyosin", "Troponin", "Myoglobin"],
  "The globular head of myosin is an active ATPase; it binds actin and turns, pulling the thin filament. Troponin and tropomyosin only control access to actin. Myoglobin stores oxygen.",
  "NCERT 11-17.2: globular head is an active ATPase enzyme and has binding sites for ATP", covers="2024-3")
q("11-17.2", 2, "Two muscles are compared. Muscle P is dark red and can work for hours. Muscle Q is pale, contracts strongly but tires in seconds. Which description is correct?",
  ["P has more myoglobin and more mitochondria than Q", "P has less myoglobin and more sarcoplasmic reticulum than Q", "Q has more mitochondria and depends on oxygen", "Q has more myoglobin and gets its energy aerobically"],
  "Red fibres are rich in myoglobin, which stores oxygen, and in mitochondria, so they make ATP aerobically and tire slowly. White fibres have few mitochondria but much sarcoplasmic reticulum and depend on anaerobic processes, which build up lactic acid.",
  "NCERT 11-17.2: Red fibres. These muscles also contain plenty of mitochondria which can", covers="2025-8")
q("11-17.5", 2, "Match each disorder (P to S) with its cause (i to iv).\nP. Tetany\nQ. Gout\nR. Myasthenia gravis\nS. Osteoporosis\n(i) Crystals of uric acid in joints\n(ii) Low calcium ions in body fluid\n(iii) Loss of bone mass with age, often from low estrogen\n(iv) Autoimmune damage at the neuromuscular junction",
  ["P-(ii), Q-(i), R-(iv), S-(iii)", "P-(iii), Q-(i), R-(iv), S-(ii)", "P-(ii), Q-(iv), R-(i), S-(iii)", "P-(iv), Q-(iii), R-(ii), S-(i)"],
  "Low calcium in body fluid causes the rapid spasms of tetany. Uric acid crystals inflame the joints in gout. In myasthenia gravis the body attacks its own neuromuscular junctions, so muscles tire and weaken. In osteoporosis bone mass falls and fractures become likely.",
  "NCERT 11-17.5: Myasthenia gravis: Auto immune disorder affecting neuromuscular", covers="2024-5")
q("11-17.4", 1, "You turn your head from side to side as if to say no. At which joint does most of this movement take place, and what type is it?",
  ["Between atlas and axis; pivot joint", "Between skull and atlas; fibrous joint", "Between cervical vertebrae; cartilaginous joint", "Between atlas and axis; hinge joint"],
  "The atlas turns around the axis like a wheel on a peg: a pivot joint, one of the synovial joints. Fibrous joints allow no movement and cartilaginous joints between vertebrae only a little. A hinge joint, such as the knee, bends in one plane.",
  "NCERT 11-17.4: girdle), hinge joint (knee joint), pivot joint (between atlas and axis), gliding")
q("11-17.3", 2, "How many individual ribs (not pairs) in a human are attached at the front directly to the sternum by their own cartilage, and how many have no attachment at the front?",
  ["14 and 4", "7 and 2", "14 and 6", "20 and 4"],
  "There are 12 pairs. The first 7 pairs (14 ribs) are true ribs, joined directly to the sternum. The 8th, 9th and 10th pairs join the seventh rib. The last 2 pairs (4 ribs) are floating ribs. The numbers 7 and 2 are pairs, not ribs.",
  "NCERT 11-17.3: (false) ribs. Last 2 pairs (11th and 12th) of")

# 18 Neural Control and Coordination
q("11-18.4", 2, "A dye stains only the Nissl's granules of neurons. Which part of a slice of the cerebral hemisphere will take up the dye most strongly?",
  ["The outer grey layer, rich in cell bodies", "The inner white part, rich in myelinated fibres", "The corpus callosum joining the two halves", "All parts equally"],
  "Nissl's granules lie in cell bodies and dendrites, not in axons. Cell bodies are concentrated in the grey matter of the cortex. White matter and the corpus callosum are mostly bundles of axons with myelin.",
  "NCERT 11-18.4: matter due to its greyish appearance. The neuron cell bodies are", covers="2022-6")
q("11-18.3", 2, "In a resting axon the sodium-potassium pump works 200 times. What is the net effect on the number of positive charges inside the axon due to the pump alone?",
  ["200 fewer", "200 more", "1000 fewer", "No change"],
  "Each turn sends 3 $\\ce{Na+}$ out and brings 2 $\\ce{K+}$ in, a net loss of 1 positive charge. After 200 turns, 200 positive charges have been lost. This helps to keep the inside negative.",
  num(200 * (2 - 3), -200, 200, -1000, 0))
q("11-18.3", 2, "A toxin blocks the channels through which $\\ce{Na+}$ enters an axon. What happens when the axon is stimulated?",
  ["The membrane is not depolarised and no impulse forms", "The membrane is depolarised but cannot return to rest", "The impulse travels faster than usual", "The outer surface becomes negative and stays so"],
  "An impulse starts with a rapid entry of $\\ce{Na+}$, which reverses the polarity of the membrane. Without this entry there is no action potential. Return to rest depends mainly on $\\ce{K+}$ leaving the axon.",
  "NCERT 11-18.3: to a rapid influx of Na+ followed by the reversal of the polarity at that site")
q("11-18.3", 2, "At a synapse the arriving impulse causes normal release of neurotransmitter, but no new potential appears in the next neuron. Which fault can explain this?",
  ["Receptors on the post-synaptic membrane are blocked", "Synaptic vesicles do not fuse with the pre-synaptic membrane", "The axon of the first neuron has no $\\ce{Na+}$ channels", "The first neuron has no synaptic vesicles"],
  "The transmitter is being released, so the first neuron, its vesicles and its impulse are all working. The transmitter must then bind to receptors on the post-synaptic membrane to open ion channels. If these are blocked, the signal stops there.",
  "NCERT 11-18.3: the post-synaptic membrane. This binding opens ion channels allowing")
q("11-18.4", 2, "After a head injury a person's breathing and heartbeat become irregular, but memory and speech are normal. Which part of the brain is most likely damaged?",
  ["Medulla oblongata", "Cerebellum", "Cerebral cortex", "Corpus callosum"],
  "The medulla has the centres that control respiration, cardiovascular reflexes and gastric secretions. The cerebral cortex handles memory and speech, which are normal here. The cerebellum deals with balance and coordination.",
  "NCERT 11-18.4: which control respiration, cardiovascular reflexes and gastric secretions")
q("11-18.2", 1, "Signals that make the smooth muscle of the intestine contract travel from the central neural system through which division?",
  ["Autonomic neural system", "Somatic neural system", "Afferent nerve fibres", "Corpus callosum"],
  "The autonomic neural system carries impulses from the CNS to involuntary organs and smooth muscles. The somatic system goes to skeletal muscles. Afferent fibres carry signals towards the CNS, not away from it.",
  "NCERT 11-18.2: system transmits impulses from the CNS to the involuntary organs and")
q("11-18.4", 2, "Which centre controls body temperature, hunger and thirst, and also makes hormones that act on the pituitary?",
  ["Hypothalamus", "Thalamus", "Pons", "Medulla"],
  "The hypothalamus, at the base of the thalamus, has centres for body temperature and the urge to eat and drink, and neurosecretory cells that make hypothalamic hormones. The thalamus is a relay centre for sensory and motor signals.",
  "NCERT 11-18.4: thalamus. The hypothalamus contains a number of centres which control")

# 19 Chemical Coordination and Integration
q("11-19.4", 3, "A hormone is tied firmly to plastic beads too large to enter cells, and the beads are added to cells that normally respond to it. Which hormone would still produce its effect?",
  ["Glucagon", "Cortisol", "Testosterone", "Estradiol"],
  "Glucagon is a peptide. It binds to a receptor on the cell membrane and works through a second messenger such as cyclic AMP, so it need not enter the cell. The other three are steroids: they must enter the cell and join intracellular receptors that regulate genes.",
  "NCERT 11-19.4: do not enter the target cell, but generate second messengers (e.g., cyclic", covers="2026-5")
q("11-19.2", 2, "A patient passes 10 litres of very dilute urine in a day and is always thirsty, but the urine has no glucose. Which hormone is most likely lacking?",
  ["Vasopressin", "Insulin", "Glucagon", "Oxytocin"],
  "Vasopressin (ADH) makes the distal tubules take back water. Without enough of it, much water is lost: diabetes insipidus. Lack of insulin action also gives plenty of urine, but that urine contains glucose.",
  "NCERT 11-19.2: condition is known as Diabetes Insipidus")
q("11-19.2", 2, "Extra growth hormone is produced in two people: one aged 8 and one aged 45. What is the likely result?",
  ["Gigantism in the child and acromegaly in the adult", "Acromegaly in the child and gigantism in the adult", "Gigantism in both", "Dwarfism in the child and gigantism in the adult"],
  "In a child the bones can still lengthen, so too much growth hormone leads to abnormal height. In an adult the long bones cannot grow in length, so the bones, mainly of the face and limbs, thicken: acromegaly. Dwarfism comes from too little of the hormone.",
  "NCERT 11-19.2: to gigantism and low secretion of GH results in stunted growth")
q("11-19.2", 2, "The parathyroid glands of an animal are removed by accident during thyroid surgery. What happens to calcium in its blood, and why?",
  ["It falls, because less calcium is released from bone and taken back by the kidneys", "It rises, because thyrocalcitonin is no longer opposed", "It rises, because bone is broken down faster", "It stays the same, because calcium depends only on food"],
  "Parathyroid hormone raises blood calcium by acting on bone, on the kidney tubules and on absorption from food. Without it, blood calcium falls and tetany may follow. Thyrocalcitonin lowers calcium, so leaving it unopposed would not raise the level.",
  "NCERT 11-19.2: clear that PTH is a hypercalcemic hormone, i.e., it increases the blood")
q("11-19.2", 2, "Soon after a meal rich in sugar, which change is expected in a healthy person?",
  ["More insulin from beta cells, and glycogen formed in the liver", "More glucagon from alpha cells, and glycogen broken down in the liver", "More insulin from alpha cells, and glucose released by the liver", "Less insulin from beta cells, and less glucose taken up by cells"],
  "A rise in blood glucose stimulates the beta cells to release insulin. Insulin increases the uptake of glucose by liver and fat cells and its change to glycogen, so the level returns to normal. Glucagon, from alpha cells, does the opposite.",
  "NCERT 11-19.2: glucose levels (hypoglycemia). Insulin also stimulates conversion of")
q("11-19.3", 2, "People with long-standing kidney failure often become anaemic, even when their food has enough iron. Why?",
  ["Their kidneys release too little erythropoietin", "Their kidneys destroy red blood cells", "Their kidneys stop making haemoglobin", "Their kidneys release too much renin"],
  "Juxtaglomerular cells of the kidney make erythropoietin, which stimulates the formation of red blood cells. Red cells and haemoglobin are made in bone marrow, not in the kidney, and renin controls blood pressure.",
  "NCERT 11-19.3: erythropoietin which stimulates erythropoiesis (formation of RBC)")
q("11-19.2", 2, "A patient is treated for many weeks with a synthetic glucocorticoid. Which effect is expected?",
  ["Weaker immune response", "Lower blood glucose", "Faster building of muscle protein", "Fewer red blood cells"],
  "Glucocorticoids such as cortisol suppress inflammation and the immune response, which is why they are used against allergies and why patients catch infections easily. They promote formation of glucose and breakdown of protein, and cortisol stimulates red cell production.",
  "NCERT 11-19.2: inflammatory reactions and suppresses the immune response. Cortisol")

# ---------------------------------------------------------------- Class 12
# 1 Sexual Reproduction in Flowering Plants
q("12-01.5", 2, "A seed of a citrus fruit contains four embryos. One came from the zygote and three from cells of the nucellus. How do the plants grown from these embryos compare with the mother tree?",
  ["Three are genetically identical to it and one may differ", "All four are genetically identical to it", "One is identical to it and three may differ", "All four have half its number of chromosomes"],
  "Nucellar cells are diploid body cells of the mother, and they form embryos by mitosis without fertilisation (apomixis), so these three are clones. The zygote got genes from pollen too, so its plant may differ. All four plants are diploid.",
  "NCERT 12-01.5: varieties some of the nucellar cells surrounding the embryo sac start", covers="2020-15")
q("12-01.2", 2, "Match each cell (P to S) with its description (i to iv).\nP. Central cell of the embryo sac\nQ. Tapetal cell\nR. Antipodal cell\nS. Functional megaspore\n(i) Haploid cell formed directly by meiosis\n(ii) Haploid cell with one nucleus, formed after mitosis\n(iii) Cell with two haploid nuclei\n(iv) Nourishing cell, often with more than one nucleus, outside the embryo sac",
  ["P-(iii), Q-(iv), R-(ii), S-(i)", "P-(iv), Q-(iii), R-(ii), S-(i)", "P-(iii), Q-(iv), R-(i), S-(ii)", "P-(ii), Q-(iv), R-(iii), S-(i)"],
  "The megaspore is a direct product of meiosis. Its nucleus divides by mitosis three times to give eight nuclei: antipodals and other small cells get one each, and the central cell keeps two polar nuclei. The tapetum lies in the anther and feeds the pollen.",
  "NCERT 12-01.2: tapetum possess dense cytoplasm and generally have more than one", covers="2022-1")
def _seed(mother, father):  # both parents homozygous
    return "fruit wall " + mother, "embryo " + "".join(sorted(mother[0] + father[0])), "endosperm " + "".join(sorted(mother[0] * 2 + father[0]))
q("12-01.4", 2, "In a plant the allele T for thin fruit wall is dominant over t for thick fruit wall. Pollen from a TT plant is put on the stigmas of a tt plant. What will the fruit wall, the embryo and the endosperm of the fruits formed be?",
  ["Thick wall (tt), embryo Tt, endosperm Ttt", "Thin wall (Tt), embryo Tt, endosperm TTt", "Thin wall (Tt), embryo Tt, endosperm Ttt", "Thick wall (tt), embryo tt, endosperm ttt"],
  "The fruit wall grows from the ovary wall of the mother, so it is tt and thick, whatever the pollen. The embryo comes from egg (t) and male gamete (T): Tt. The endosperm comes from two polar nuclei (t, t) and one male gamete (T): Ttt.",
  only(*(set(_seed("tt", "TT")) == {"fruit wall " + w, "embryo " + e, "endosperm " + n} for w, e, n in [("tt", "Tt", "Ttt"), ("Tt", "Tt", "TTt"), ("Tt", "Tt", "Ttt"), ("tt", "tt", "ttt")])), covers="2022-3")
q("12-01.2", 2, "What is the smallest number of meiotic divisions needed to produce 100 pea seeds, and how many megaspores degenerate in the process?",
  ["125 divisions and 300 megaspores", "200 divisions and 300 megaspores", "125 divisions and 100 megaspores", "50 divisions and 75 megaspores"],
  "Each seed needs one egg and one pollen grain. A meiosis in an ovule gives four megaspores but only one survives, so 100 eggs need 100 divisions and $3\\times100=300$ megaspores are lost. A meiosis in an anther gives four pollen grains, so 100 grains need 25 divisions.",
  only(*(o == (100 // 1 + 100 // 4, 100 * (4 - 1)) for o in [(125, 300), (200, 300), (125, 100), (50, 75)])), covers="2024-6")
_en = lambda mother, father: 2 * mother // 2 + father // 2
q("12-01.3", 2, "Species M has $2n=14$ and species N has $2n=28$. They are crossed both ways and seeds form. How many chromosomes are in the endosperm when (i) M is the female parent and (ii) N is the female parent?",
  ["(i) 28, (ii) 35", "(i) 35, (ii) 28", "(i) 21, (ii) 21", "(i) 42, (ii) 42"],
  "The endosperm gets two polar nuclei from the mother and one male gamete. With M as female: $7+7+14=28$. With N as female: $14+14+7=35$. The embryo has $7+14=21$ in both crosses, because the egg and the male gamete each give one set.",
  only(*(o == (_en(14, 28), _en(28, 14)) for o in [(28, 35), (35, 28), (21, 21), (42, 42)])), covers="2024-11")
q("12-01.2", 2, "In which of these organisms are the male gametes formed by mitosis of a haploid cell?",
  ["Rice", "Frog", "Grasshopper", "Rabbit"],
  "In rice, meiosis gives microspores, which become pollen grains. The generative cell of the pollen then divides by mitosis into two male gametes. In the three animals, sperms come from meiosis of diploid cells.",
  "NCERT 12-01.2: generative cell divides mitotically to give rise to the two male", covers="2025-9")
q("12-01.2", 2, "Which condition prevents both self-pollination within a flower and pollination between flowers of the same plant?",
  ["Male and female flowers on separate plants, as in papaya", "Male and female flowers on the same plant, as in maize", "Flowers that never open, as in some flowers of Viola", "Pollen and stigma of a flower ready at the same time"],
  "If each plant has only male or only female flowers, pollen must come from another plant. In maize, pollen can still move between flowers of one plant (geitonogamy). Closed flowers always self-pollinate, and pollen and stigma ready together favour it.",
  "NCERT 12-01.2: that is each plant is either male or female (dioecy). This condition prevents")
q("12-01.2", 2, "A breeder wants to cross two varieties of papaya, in which male and female flowers are on separate plants. Which step used for tomato can be left out?",
  ["Removing the anthers from the flower buds of the female parent", "Covering the female flower buds with bags", "Dusting the chosen pollen on the stigma", "Covering the flowers again after pollination"],
  "Emasculation stops a bisexual flower from pollinating itself. A female flower has no anthers, so there is nothing to remove. Bagging is still needed, both before and after pollination, to keep out unwanted pollen.",
  "NCERT 12-01.2: emasculation. The female flower buds are bagged before the flowers open")

# 2 Human Reproduction
q("12-02.2", 2, "Match each structure (P to S) with its role (i to iv).\nP. Leydig cells\nQ. Corpus luteum\nR. Acrosome\nS. Fimbriae\n(i) Contains enzymes that help the sperm to enter the ovum\n(ii) Collect the ovum after ovulation\n(iii) Secrete androgens\n(iv) Secretes progesterone",
  ["P-(iii), Q-(iv), R-(i), S-(ii)", "P-(iv), Q-(iii), R-(i), S-(ii)", "P-(iii), Q-(iv), R-(ii), S-(i)", "P-(iii), Q-(i), R-(iv), S-(ii)"],
  "Leydig cells lie between the seminiferous tubules and make androgens. The corpus luteum, formed from the empty Graafian follicle, makes progesterone. The acrosome is the enzyme-filled cap of the sperm head. Fimbriae are the finger-like edges of the infundibulum.",
  "NCERT 12-02.2: infundibulum possess finger-like projections called fimbriae, which help in", covers="2023-10")
q("12-02.3", 2, "How many chromosomes and chromatids does a human secondary oocyte have when it is released at ovulation?",
  ["23 chromosomes and 46 chromatids", "23 chromosomes and 23 chromatids", "46 chromosomes and 92 chromatids", "46 chromosomes and 46 chromatids"],
  "The oocyte waits in prophase I from before birth until its follicle matures. It then completes meiosis I and is left with 23 chromosomes, each still of two chromatids. The chromatids separate only in meiosis II, which is completed when a sperm enters.",
  only(*(o == (46 // 2, 46 // 2 * 2) for o in [(23, 46), (23, 23), (46, 92), (46, 46)])), covers="2026-9")
q("12-02.3", 2, "How many sperms can form from 50 primary spermatocytes, and how many ova from 50 primary oocytes?",
  ["200 sperms and 50 ova", "200 sperms and 200 ova", "100 sperms and 50 ova", "50 sperms and 50 ova"],
  "Meiosis in the male gives four equal cells, all of which become sperms: $50\\times4=200$. In the female the divisions are unequal. Each primary oocyte gives one large ovum, and the rest are tiny polar bodies.",
  only(*(o == (50 * 4, 50 * 1) for o in [(200, 50), (200, 200), (100, 50), (50, 50)])))
q("12-02.4", 2, "In one menstrual cycle the ovum is not fertilised. Which change directly brings on the next menstrual flow?",
  ["Fall in progesterone as the corpus luteum degenerates", "Sudden rise in LH in the middle of the cycle", "Rise in estrogen from the growing follicles", "Rise in progesterone from the placenta"],
  "Progesterone keeps the endometrium in place. Without pregnancy the corpus luteum breaks down, progesterone falls and the endometrium is shed. The LH surge causes ovulation. Estrogen from growing follicles rebuilds the endometrium.",
  "NCERT 12-02.4: progesterone which is essential for maintenance of the endometrium")
q("12-02.5", 2, "Which mechanism makes sure that only one sperm fertilises an ovum?",
  ["Contact of a sperm with the zona pellucida changes the membrane and blocks other sperms", "The first sperm releases enzymes that kill all other sperms", "The second polar body closes the entry point", "The corona radiata falls off after ovulation"],
  "When a sperm touches the zona pellucida layer, it causes changes in the membrane that block the entry of additional sperms. The enzymes of the acrosome only help the sperm to get in; they do not kill others.",
  "NCERT 12-02.5: the membrane that block the entry of additional sperms")
q("12-02.5", 2, "In a blastocyst, which cells become attached to the endometrium and which become the embryo?",
  ["Trophoblast attaches; inner cell mass becomes the embryo", "Inner cell mass attaches; trophoblast becomes the embryo", "Trophoblast does both", "Corona radiata attaches; trophoblast becomes the embryo"],
  "The outer layer, the trophoblast, gets attached to the endometrium and later helps to form the placenta. The inner cell mass gets differentiated as the embryo. The corona radiata surrounds the ovum and is lost early.",
  "NCERT 12-02.5: endometrium and the inner cell mass gets differentiated as the embryo")
q("12-02.6", 2, "Which hormone, found in a woman's urine, shows that she is pregnant, and where does it come from?",
  ["Human chorionic gonadotropin, from the placenta", "Luteinising hormone, from the pituitary", "Estrogen, from the ovary", "Oxytocin, from the pituitary"],
  "hCG, human placental lactogen and relaxin are produced in women only during pregnancy, so hCG in urine is a sign of pregnancy. The other three hormones are found in women who are not pregnant as well.",
  "NCERT 12-02.6: are produced in women only during pregnancy")
q("12-02.7", 2, "During childbirth, contractions of the uterus cause release of oxytocin, and oxytocin causes stronger contractions. What kind of control is this, and when does it end?",
  ["Positive feedback; it ends when the baby is expelled", "Positive feedback; it ends when oxytocin reaches a set level", "Negative feedback; it ends when the contractions weaken", "Negative feedback; it ends when progesterone rises"],
  "Each effect strengthens its own cause, so it is positive feedback: contractions become stronger and stronger until the baby is born. In negative feedback the rise in oxytocin would weaken the contractions.",
  "NCERT 12-02.7: contraction and oxytocin secretion continues resulting in stronger and")

# 3 Reproductive Health
q("12-03.2", 2, "Some months after a successful vasectomy, how does the man's body differ from before?",
  ["His semen has no sperms, but his testosterone level is normal", "His semen has no sperms, and his testosterone level falls", "He produces no semen at all", "His testes stop making sperms and shrink"],
  "Only the vas deferens is cut or tied, so sperms cannot reach the semen. Most of the semen is fluid from glands that lie beyond the cut. Testosterone goes from the testes directly into the blood, and the testes keep working.",
  "NCERT 12-03.2: deferens is removed or tied up through a small incision on the scrotum")
q("12-03.2", 2, "How does a copper-releasing device such as CuT placed in the uterus prevent pregnancy?",
  ["It makes sperms less able to move and to fertilise", "It stops the ovary from releasing an ovum", "It closes the fallopian tubes", "It kills the ovum in the ovary"],
  "Copper ions suppress the motility of sperms and their capacity to fertilise, and the device increases the phagocytosis of sperms. Ovulation goes on as usual; stopping it is the work of hormonal pills. Closing the tubes is done by tubectomy.",
  "NCERT 12-03.2: within the uterus and the Cu ions released suppress sperm motility and")
q("12-03.5", 2, "Eggs and sperms from a couple are mixed in the laboratory, and one embryo develops to a stage with more than 8 blastomeres. Where should it be placed for further development?",
  ["In the uterus (IUT)", "In the fallopian tube (ZIFT)", "In the ovary", "In the cervix"],
  "A zygote or early embryo with up to 8 blastomeres can be put into the fallopian tube (ZIFT). With more than 8 blastomeres it goes into the uterus (IUT), where an embryo of that age would normally arrive.",
  "NCERT 12-03.5: embryos with more than 8 blastomeres, into the uterus")
q("12-03.1", 2, "Fetal cells taken from the amniotic fluid are grown and their chromosomes are examined. Which condition can this detect?",
  ["Down's syndrome", "Phenylketonuria", "Colour blindness", "Myopia"],
  "Down's syndrome is caused by an extra chromosome 21, so it is visible when chromosomes are counted. Phenylketonuria and colour blindness are changes within single genes: the chromosomes look normal, and other tests are needed.",
  "NCERT 12-03.1: genetic disorders such as, down syndrome")
q("12-03.4", 2, "Which group has only sexually transmitted infections that cannot be completely cured?",
  ["Hepatitis-B, genital herpes and HIV infection", "Syphilis, gonorrhoea and chlamydiasis", "Hepatitis-B, syphilis and gonorrhoea", "Genital herpes, trichomoniasis and syphilis"],
  "Hepatitis-B, genital herpes and HIV infection are caused by viruses and are not completely curable. Syphilis, gonorrhoea and chlamydiasis are bacterial and trichomoniasis is caused by a protozoan; these can be cured if found early and treated properly.",
  "NCERT 12-03.4: Except for hepatitis-B, genital herpes and HIV")
q("12-03.2", 2, "A new mother is told that breast-feeding her baby fully may delay her next pregnancy for a few months. What is the basis of this advice?",
  ["Ovulation does not occur during intense lactation", "Milk production uses up estrogen needed by sperms", "The uterus stays closed during lactation", "Sperms are destroyed by hormones in milk"],
  "Lactational amenorrhea means no menstrual cycle, and hence no ovulation, during intense lactation after childbirth. It works only for up to about six months, and its chance of failure is high.",
  "NCERT 12-03.2: and therefore the cycle do not occur during the period of")

# 4 Principles of Inheritance and Variation
q("12-04.3", 1, "Two genes assort independently. In the cross AaBb × aabb, what fraction of the offspring is expected to show both recessive traits?",
  [r"$\dfrac14$", r"$\dfrac{1}{16}$", r"$\dfrac{9}{16}$", r"$\dfrac12$"],
  r"The aabb parent makes only ab gametes. AaBb makes AB, Ab, aB and ab in equal numbers, so $\tfrac14$ of the offspring are aabb.",
  num(cross("AaBb", "aabb")["aabb"], F(1, 4), F(1, 16), F(9, 16), F(1, 2)))
_tetra = cross("AaBBCcDd", "AabbCcDD")
q("12-04.3", 2, "Four genes assort independently. In the cross AaBBCcDd × AabbCcDD, 640 offspring are produced. How many are expected to have the genotype AaBbccDD?",
  ["40", "80", "0", "160"],
  "Take one gene at a time: Aa has chance $\\tfrac12$, Bb is certain, cc has chance $\\tfrac14$ and DD has chance $\\tfrac12$. The product is $\\tfrac1{16}$, and $\\tfrac{640}{16}=40$.",
  num(640 * _tetra["AaBbccDD"], 40, 80, 0, 160), covers="2022-9")
q("12-04.5", 2, "Mice homozygous for one recessive allele are pale, have a poor sense of balance and die young. In over ten thousand offspring from many crosses, these three features have never been found apart. What is the best explanation?",
  ["One gene affects several traits", "Three genes each affect the same trait", "Three genes lie on different chromosomes", "The allele is codominant with the normal one"],
  "A single gene with many effects is pleiotropic, as in phenylketonuria. Three genes on different chromosomes would separate in half of the gametes, and even close genes on one chromosome would be parted by crossing over now and then. Many genes for one trait is polygenic inheritance.",
  "NCERT 12-04.5: phenotypic expression. Such a gene is called a pleiotropic gene", covers="2022-8")


def likelihood(mode, people, couples, f=F(1, 1000)):
    """Chance of a pedigree if the disease allele has frequency f. mode: 'AR', 'AD', 'XR' or 'XD'."""
    on_x, dominant = mode[0] == "X", mode[1] == "D"
    copies = lambda sex: 1 if on_x and sex == "M" else 2
    states = lambda p: range(copies(people[p][0]) + 1)

    def shown(p, g):
        ill = g >= 1 if dominant else g == copies(people[p][0])
        return ill == people[p][1]

    def start(p, g):  # chance of g disease alleles in someone who married in
        return [1 - f, f][g] if copies(people[p][0]) == 1 else [(1 - f) ** 2, 2 * f * (1 - f), f * f][g]

    def child(sex, g, mum, dad):
        m, d = F(mum, 2), F(dad, 2)
        if on_x and sex == "M":
            return m if g else 1 - m
        if on_x:
            d = F(dad)
        return [(1 - m) * (1 - d), m * (1 - d) + d * (1 - m), m * d][g]

    def below(p, g):  # chance of everything seen below p
        total = F(1)
        for a, b, kids in couples:
            if p in (a, b) and p in line:
                mate = b if p == a else a
                part = F(0)
                for h in states(mate):
                    if shown(mate, h):
                        mum, dad = (g, h) if people[p][0] == "F" else (h, g)
                        prod = start(mate, h)
                        for k in kids:
                            prod *= sum(child(people[k][0], c, mum, dad) * below(k, c) for c in states(k) if shown(k, c))
                        part += prod
                total *= part
        return total

    line = {couples[0][0]} | {k for c in couples for k in c[2]}
    root = couples[0][0]
    return sum(start(root, g) * below(root, g) for g in states(root) if shown(root, g))


def best(people, couples):
    """The mode that explains the pedigree at least 20 times better than each of the others, if any."""
    score = {m: likelihood(m, people, couples) for m in ("AR", "AD", "XR", "XD")}
    top = max(score, key=score.get)
    return top if all(score[top] > 20 * v for m, v in score.items() if m != top) else None


def who(text):  # 'I-1 M* II-2 F' -> {'I-1': ('M', True), 'II-2': ('F', False)}
    t = text.split()
    return {k: (v[0], v.endswith("*")) for k, v in zip(t[::2], t[1::2])}


_p1 = who("I-1 M I-2 F II-1 F* II-2 M II-3 F"), [("I-1", "I-2", ["II-1", "II-2", "II-3"])]
_carrier = cross("Aa", "Aa")["Aa"] / share(cross("Aa", "Aa"), lambda k: k != "aa")
q("12-04.8", 2, "In the family shown, the filled symbol marks a person with a rare disorder. What is the pattern of inheritance, and what is the chance that the healthy brother II-2 carries the allele?",
  ["Autosomal recessive; $\\tfrac23$", "Autosomal recessive; $\\tfrac12$", "X-linked recessive; $\\tfrac12$", "Autosomal dominant; $\\tfrac14$"],
  "Healthy parents with an affected child mean a recessive allele. If it were X-linked, the affected daughter would need an affected father, so it is autosomal and both parents are Aa. Their children are AA, Aa and aa as $1:2:1$. II-2 is healthy, so aa is ruled out, and 2 of the remaining 3 cases are Aa.",
  only(best(*_p1) == "AR" and _carrier == F(2, 3), _carrier == F(1, 2), best(*_p1) == "XR", best(*_p1) == "AD"), covers="2023-15",
  figure=("img/bio-pedigree-1.svg", "Pedigree of two generations. The unaffected man I-1 and the unaffected woman I-2 have three children: II-1, an affected daughter; II-2, an unaffected son; II-3, an unaffected daughter."))
_p2 = (who("I-1 M* I-2 F II-1 M II-2 F II-3 M II-4 F II-5 M III-1 M* III-2 F III-3 M III-4 F III-5 M* III-6 M"),
       [("I-1", "I-2", ["II-2", "II-3", "II-4"]), ("II-1", "II-2", ["III-1", "III-2", "III-3"]), ("II-5", "II-4", ["III-4", "III-5", "III-6"])])
q("12-04.8", 2, "The pedigree shows a rare disorder; filled symbols are affected persons. Which pattern of inheritance fits it best?",
  ["X-linked recessive", "X-linked dominant", "Autosomal dominant", "Autosomal recessive"],
  "Only males are affected, and the disorder passes from a grandfather through healthy daughters to about half of their sons. This is typical of an X-linked recessive allele. A dominant allele would show in the daughters who pass it on. An autosomal recessive one would need both II-1 and II-5, who married in, to be carriers of a rare allele.",
  only(*(best(*_p2) == m for m in ("XR", "XD", "AD", "AR"))), covers="2024-2",
  figure=("img/bio-pedigree-2.svg", "Pedigree of three generations. I-1 is an affected man; his wife I-2 is unaffected. Their children II-2, II-3 and II-4 (daughter, son, daughter) are unaffected. II-2 and unaffected II-1 have an affected son III-1, an unaffected daughter III-2 and an unaffected son III-3. II-4 and unaffected II-5 have an unaffected daughter III-4, an affected son III-5 and an unaffected son III-6."))
_p3 = (who("I-1 M* I-2 F II-1 M II-2 F* II-3 M II-4 F* II-5 M III-1 F III-2 M* III-3 F III-4 F* III-5 M III-6 F* III-7 M III-8 M* IV-1 F* IV-2 M IV-3 F* IV-4 M IV-5 F*"),
       [("I-1", "I-2", ["II-2", "II-3", "II-4"]), ("II-1", "II-2", ["III-2", "III-3", "III-4", "III-5"]),
        ("II-5", "II-4", ["III-6", "III-7", "III-8"]), ("III-1", "III-2", ["IV-1", "IV-2", "IV-3", "IV-4", "IV-5"])])
q("12-04.8", 3, "The pedigree shows a rare disorder caused by a gene on the X chromosome; filled symbols are affected persons. If III-8 marries an unaffected woman, which prediction about their children is most likely to be correct?",
  ["All daughters and no sons will be affected", "About half of the daughters and half of the sons will be affected", "All sons and no daughters will be affected", "No child will be affected, but all daughters will be carriers"],
  "Affected fathers I-1 and III-2 pass the disorder to every daughter and to no son, while affected mothers pass it to some children of both sexes. This fits an X-linked dominant allele. III-8 gives his X chromosome to all his daughters and his Y to all his sons. Half and half would fit a dominant allele on an autosome, not on the X chromosome, and the last choice an X-linked recessive one.",
  only(*(best(*_p3) == m for m in ("XD", "AD", "Y-linked", "XR"))), covers="2026-12",
  figure=("img/bio-pedigree-3.svg", "Pedigree of four generations. Affected I-1 (man) and unaffected I-2 have an affected daughter II-2, an unaffected son II-3 and an affected daughter II-4. II-2 and unaffected II-1 have III-2 (affected son), III-3 (unaffected daughter), III-4 (affected daughter) and III-5 (unaffected son). II-4 and unaffected II-5 have III-6 (affected daughter), III-7 (unaffected son) and III-8 (affected son). III-2 and unaffected III-1 have three affected daughters, IV-1, IV-3 and IV-5, and two unaffected sons, IV-2 and IV-4."))
_test = {"PQ": 84, "Pq": 416, "pQ": 404, "pq": 96}
_rf = F(sum(sorted(_test.values())[:2]), sum(_test.values()))
_par = {"".join(sorted(k)) for k in sorted(_test, key=_test.get)[2:]}
q("12-04.3", 3, "A PpQq plant raised from two true-breeding parents is crossed with a ppqq plant. The 1000 offspring are:\nPpqq: 416\nppQq: 404\nppqq: 96\nPpQq: 84\nWhat were the genotypes of the true-breeding parents, and what is the recombination frequency of the two genes?",
  ["PPqq and ppQQ; $18\\%$", "PPQQ and ppqq; $18\\%$", "PPqq and ppQQ; $82\\%$", "PPQQ and ppqq; $9\\%$"],
  "The two large classes come from gametes that kept the parental combinations: Pq and pQ. So the parents were PPqq and ppQQ. The two small classes are recombinants: $\\dfrac{96+84}{1000}=18\\%$. Recombination frequency can never exceed $50\\%$. Independent genes would have given four equal classes.",
  only(*(_par == set(p) and _rf == F(r, 100) for p, r in [(("Pq", "Qp"), 18), (("PQ", "pq"), 18), (("Pq", "Qp"), 82), (("PQ", "pq"), 9)])), covers="2025-11")
def _hive(queen, drone):  # daughters from fertilised eggs, sons from unfertilised ones
    return {"".join(sorted(e + drone)) for e in queen}, set(queen)
q("12-04.6", 2, "In honey bees the allele B for brown eyes is dominant over b for white eyes. A white-eyed queen mates with a brown-eyed drone. What eye colours are expected in the offspring?",
  ["All females brown and all males white", "All females white and all males brown", "Half of the females and half of the males brown", "All females and all males brown"],
  "The drone is haploid (B), so every sperm carries B, and fertilised eggs become Bb females with brown eyes. Males develop from unfertilised eggs. They have no father and get only the mother's b, so they are white-eyed.",
  only(*(_hive("bb", "B") == o for o in [({"Bb"}, {"b"}), ({"bb"}, {"B"}), ({"Bb", "bb"}, {"B", "b"}), ({"Bb"}, {"B"})])), covers="2025-14")
def _groups(x, y):  # every blood group a couple of these two groups could have among their children
    alleles = {"A": ["AA", "Ai"], "B": ["BB", "Bi"], "AB": ["AB"], "O": ["ii"]}
    name = lambda k: "".join(sorted(set(k) - {"i"})) or "O"
    return max(({name(a + b) for a in g for b in h} for g in alleles[x] for h in alleles[y]), key=len)
q("12-04.2", 2, "Which couple could have children of all four ABO blood groups?",
  ["Father A, mother B", "Father AB, mother O", "Father AB, mother AB", "Father A, mother AB"],
  "If the parents are $I^Ai$ and $I^Bi$, their children can be $I^AI^B$ (AB), $I^Ai$ (A), $I^Bi$ (B) or $ii$ (O). For a child of group O both parents must carry $i$, and a person of group AB cannot. AB and O give only groups A and B, neither of which is the group of a parent.",
  only(*(len(_groups(*c)) == 4 for c in [("A", "B"), ("AB", "O"), ("AB", "AB"), ("A", "AB")])), covers="2026-6")
q("12-04.2", 2, "In snapdragon, red flower (RR) and white flower (rr) give pink (Rr). In another gene, tall (T) is completely dominant over short (t). The genes assort independently. What fraction of the offspring of two TtRr plants is tall and pink?",
  [r"$\dfrac38$", r"$\dfrac9{16}$", r"$\dfrac14$", r"$\dfrac3{16}$"],
  r"Tall has chance $\tfrac34$. Pink is only the heterozygote Rr, with chance $\tfrac12$. The product is $\tfrac38$. The answer $\tfrac9{16}$ would be right only if R were completely dominant.",
  num(share(cross("TtRr", "TtRr"), lambda k: "T" in k and "Rr" in k), F(3, 8), F(9, 16), F(1, 4), F(3, 16)))
_kids = [(m, f) for m in ("X", "x") for f in ("X", "Y")]  # x carries the allele for colour blindness
q("12-04.8", 2, "A woman with normal vision, whose father is colour-blind, marries a man with normal vision. What is the chance that (i) their first child is colour-blind, and (ii) their first child, if a son, is colour-blind?",
  ["$\\tfrac14$ and $\\tfrac12$", "$\\tfrac12$ and $\\tfrac12$", "$\\tfrac14$ and $\\tfrac14$", "0 and $\\tfrac12$"],
  "She must have received the allele from her father on one X, so she is a carrier. Half of the sons get this X and are colour-blind. All daughters get a normal X from their father. Over all children the chance is $\\tfrac12\\times\\tfrac12=\\tfrac14$.",
  only(*((F(sum("X" not in k for k in _kids), 4), F(sum("X" not in k for k in _kids if "Y" in k), 2)) == o for o in [(F(1, 4), F(1, 2)), (F(1, 2), F(1, 2)), (F(1, 4), F(1, 4)), (0, F(1, 2))])))
_errors = {"mother, second division": [("x", "x", "Y")], "mother, first division": [("X", "x", "Y")], "father, first division": [("X", "X", "Y"), ("x", "X", "Y")], "father, second division": [("X", "Y", "Y"), ("x", "Y", "Y"), ("X", "X", "X"), ("x", "X", "X")]}
q("12-04.8", 3, "A boy with Klinefelter's syndrome (XXY) is colour-blind. Both his parents have normal vision. In which parent, and at which division of meiosis, did the chromosomes fail to separate? (Ignore crossing over.)",
  ["Mother, second division", "Mother, first division", "Father, first division", "Father, second division"],
  "To be colour-blind he must have the recessive allele on both X chromosomes. His father has only a normal X, so both came from his carrier mother. In the first division her two different X chromosomes would stay together, giving a normal allele too. Two copies of the same X stay together when the second division fails.",
  only(*(any(k.count("x") == 2 and "Y" in k for k in kids) for kids in _errors.values())))
_skin = cross("AaBbCc", "AaBbCc")
q("12-04.4", 3, "Skin colour is taken to depend on three independent genes, each dominant allele adding equally to the darkness. Two people of genotype AaBbCc have a child. What is the chance that the child's skin is of the same shade as theirs?",
  [r"$\dfrac5{16}$", r"$\dfrac18$", r"$\dfrac{27}{64}$", r"$\dfrac12$"],
  r"The shade depends only on the number of dominant alleles, here 3 out of 6. Each allele passed on is dominant with chance $\tfrac12$, so the chance is $\dfrac{\binom63}{2^6}=\dfrac{20}{64}=\dfrac5{16}$. The value $\tfrac18$ counts only the genotype AaBbCc and misses others such as AABbcc.",
  num(share(_skin, lambda k: sum(c.isupper() for c in k) == 3), F(5, 16), F(1, 8), F(27, 64), F(1, 2)))
q("12-04.6", 2, "In fowls, whose gamete decides the sex of the chick, and why?",
  ["The hen's, because half of her eggs carry Z and half carry W", "The cock's, because half of his sperms carry Z and half carry W", "The cock's, because half of his sperms have no sex chromosome", "The hen's, because unfertilised eggs become males"],
  "In birds the female is ZW and the male ZZ. All sperms carry Z, while eggs are of two kinds: female heterogamety. In humans it is the reverse, and the sperm decides. Males from unfertilised eggs are a feature of honey bees.",
  "NCERT 12-04.6: females have one Z and one W chromosome, whereas males have a pair of")

# 5 Molecular Basis of Inheritance
q("12-05.1", 1, "A double-stranded DNA molecule contains $20\\%$ adenine. What percentage of its bases is cytosine?",
  ["$30\\%$", "$20\\%$", "$40\\%$", "$60\\%$"],
  "By Chargaff's rule A = T, so A + T is $40\\%$. The remaining $60\\%$ is shared equally by G and C, giving $30\\%$ cytosine.",
  num((100 - 2 * 20) / 2, 30, 20, 40, 60))
_killed = lambda enzyme: enzyme != "DNase"  # does DNA from S cells survive to transform the R cells?
q("12-05.2", 2, "An extract of heat-killed S cells of Streptococcus pneumoniae is divided into three tubes. Tube 1 gets protease, tube 2 RNase and tube 3 DNase. Live R cells are then added to each, and the mixtures are injected into three groups of mice. From which mice can live S cells be recovered?",
  ["Groups 1 and 2 only", "Group 3 only", "Groups 1, 2 and 3", "Group 2 only"],
  "The transforming substance is DNA. Protease and RNase leave it intact, so some R cells become S cells and kill the mice in groups 1 and 2. DNase digests the DNA, the R cells stay harmless and group 3 survives.",
  only(*({i + 1 for i, e in enumerate(["protease", "RNase", "DNase"]) if _killed(e)} == o for o in [{1, 2}, {3}, {1, 2, 3}, {2}])), covers="2021-6")
def _bands(generations):  # strands: every old heavy strand persists, all new ones are light
    total = 2 ** generations
    return F(2, total), 1 - F(2, total)
q("12-05.4", 2, r"E. coli with both DNA strands labelled with $\ce{^{15}N}$ is moved to a medium with $\ce{^{14}N}$, where it divides every 20 minutes. What fraction of the DNA molecules is hybrid after 80 minutes?",
  [r"$\dfrac18$", r"$\dfrac1{16}$", r"$\dfrac14$", r"$\dfrac12$"],
  r"80 minutes is 4 generations, so one DNA molecule becomes $2^4=16$. The two old heavy strands are still there, each in a different molecule, so 2 of the 16 are hybrid: $\tfrac18$. The other 14 are light.",
  num(_bands(4)[0], F(1, 8), F(1, 16), F(1, 4), F(1, 2)))
_t = "GATTCGCCATAAGC"
q("12-05.5", 2, "The template strand of a piece of DNA is $5'$-GATTCGCCATAAGC-$3'$. What is the RNA transcribed from it?",
  ["$5'$-GCUUAUGGCGAAUC-$3'$", "$5'$-CUAAGCGGUAUUCG-$3'$", "$5'$-GAUUCGCCAUAAGC-$3'$", "$5'$-CGAAUACCGCUUAG-$3'$"],
  "RNA is made in the $5'$ to $3'$ direction while the template is read from its $3'$ end. Start from the right end of the strand, CGAATACC..., and write the partner of each base: GCUUAUGG... The second choice pairs the bases correctly but gives the wrong direction.",
  only(*(rna(_t) == o for o in ["GCUUAUGGCGAAUC", "CUAAGCGGUAUUCG", "GAUUCGCCAUAAGC", "CGAAUACCGCUUAG"])), covers="2024-1")
_top_strand = "ATGGCATTCGAC"
q("12-05.5", 3, "Part of a gene is shown below. The promoter lies to the right of this part and the terminator to its left.\n$5'$-ATGGCATTCGAC-$3'$\n$3'$-TACCGTAAGCTG-$5'$\nWhich RNA is made from this part?",
  ["$5'$-GUCGAAUGCCAU-$3'$", "$5'$-AUGGCAUUCGAC-$3'$", "$5'$-UACCGUAAGCUG-$3'$", "$5'$-CAGCUUACGGUA-$3'$"],
  "Transcription runs from right to left here. The template must be read from $3'$ to $5'$, and going from right to left this is the upper strand. So the lower strand is the coding strand, and the RNA is a copy of it with U for T, read from its $5'$ end: GUCGAAUGCCAU.",
  only(*(rna(_top_strand) == o for o in ["GUCGAAUGCCAU", "AUGGCAUUCGAC", "UACCGUAAGCUG", "CAGCUUACGGUA"])), covers="2026-11")
_anti = "GCA"
_aa = {"C": "Cysteine", "A": "Alanine", "R": "Arginine", "T": "Threonine"}
q("12-05.6", 3, "A tRNA has the anticodon $5'$-GCA-$3'$. Some codons are: UGC cysteine, GCA alanine, CGU arginine, ACG threonine. Which amino acid does this tRNA carry?",
  ["Cysteine", "Arginine", "Alanine", "Threonine"],
  "Codon and anticodon pair in opposite directions. The partner of $5'$-GCA-$3'$ is $3'$-CGU-$5'$, which is read from its $5'$ end as UGC: cysteine. Arginine is the trap you reach by forgetting to turn the codon round.",
  only(*(_aa[CODE[revcomp(_anti).replace("T", "U")]] == o for o in ["Cysteine", "Arginine", "Alanine", "Threonine"])), covers="2025-10")
q("12-05.7", 2, "In a bacterial mutant the release factor stops working when the culture is warmed. What will happen in the warmed cells?",
  ["Ribosomes reach the stop codon but the finished polypeptide is not set free", "Ribosomes cannot find the start codon", "RNA polymerase cannot stop at the terminator", "A tRNA adds an amino acid at every stop codon"],
  "The release factor binds to the stop codon, ends translation and frees the polypeptide from the ribosome. There are no tRNAs for stop codons. Ending transcription is the job of the terminator and the rho factor.",
  "NCERT 12-05.7: factor binds to the stop codon, terminating translation and releasing the", covers="2023-9")
q("12-05.5", 2, "A hnRNA molecule has 2400 nucleotides, including introns of 500, 350 and 250 nucleotides. In processing, a cap of 1 nucleotide and a tail of 200 adenylate residues are added. How long is the mature mRNA?",
  ["1501 nucleotides", "1300 nucleotides", "2601 nucleotides", "1301 nucleotides"],
  "Splicing removes the introns: $2400-1100=1300$. Capping adds 1 nucleotide at the $5'$ end and tailing adds 200 at the $3'$ end: 1501. The value 2601 forgets splicing. Adding an amino acid to tRNA is not part of this processing.",
  num(2400 - (500 + 350 + 250) + 1 + 200, 1501, 1300, 2601, 1301), covers="2020-12")
q("12-05.5", 2, "A gene is taken directly from the genome of Plasmodium, the malarial parasite, and put into E. coli. E. coli transcribes it, but the protein made is wrong. A gene taken the same way from another bacterium works well. What is the likely reason?",
  ["The parasite's gene has introns, which E. coli cannot splice out", "The parasite uses RNA as its genetic material", "The parasite's gene is made of different bases", "E. coli has no ribosomes that can read mRNA from other species"],
  "Plasmodium is a eukaryote, and its genes can be split by introns. E. coli has no machinery for splicing, so the introns are translated or bring in stop codons. The DNA bases and the genetic code are nearly the same in all organisms.",
  "NCERT 12-05.5: genes in eukaryotes are split. The coding sequences or expressed", covers="2023-11")
def _lac(repressor, operator, lactose):  # are the enzymes made (no glucose present)?
    return not (repressor and operator) or lactose
q("12-05.8", 2, "Three strains of E. coli are grown without lactose and without glucose.\nStrain 1: normal\nStrain 2: the i gene gives a repressor that cannot bind DNA\nStrain 3: the operator is missing\nWhich strains make beta-galactosidase?",
  ["Strains 2 and 3", "Strain 1 only", "Strain 3 only", "None of the strains"],
  "Without lactose the normal repressor sits on the operator and RNA polymerase cannot transcribe z, y and a. If the repressor cannot bind (strain 2), or has no operator to bind to (strain 3), the operon stays switched on all the time.",
  only(*({i + 1 for i, s in enumerate([(True, True), (False, True), (True, False)]) if _lac(*s, lactose=False)} == o for o in [{2, 3}, {1}, {3}, set()])), covers="2026-10")
q("12-05.1", 2, "A diploid human cell has about $6.6\\times10^9$ base pairs of DNA, and one nucleosome holds about 200 base pairs. If all the DNA is in nucleosomes, about how many histone molecules do the octamers of the cell need?",
  ["$2.6\\times10^8$", "$3.3\\times10^7$", "$1.3\\times10^8$", "$1.3\\times10^{12}$"],
  "There are $\\dfrac{6.6\\times10^9}{200}=3.3\\times10^7$ nucleosomes. Each core is an octamer of 8 histones, so $8\\times3.3\\times10^7\\approx2.6\\times10^8$ histone molecules are needed. $3.3\\times10^7$ is only the number of nucleosomes.",
  num(round(6.6e9 / 200 * 8 / 1e8, 1), 2.6, .33, 1.3, 1.3e4))
_m = "AUGGCUUACGAUUGGUAA"
_mut = {"one base deleted after the start codon": _m[:3] + _m[4:], "three bases deleted (GCU)": _m[:3] + _m[6:], "GCU changed to GCC": _m.replace("GCU", "GCC", 1), "GAU changed to GAC": _m.replace("GAU", "GAC", 1)}
_same = lambda p, r: sum(a != b for a, b in zip(p[::-1], r[::-1]))
q("12-05.6", 2, "An mRNA reads $5'$-AUG GCU UAC GAU UGG UAA-$3'$. Which change would alter nearly all the amino acids after the first one?",
  ["Deletion of the first G of GCU", "Deletion of all three bases of GCU", "Change of GCU to GCC, both alanine", "Change of GAU to GAC, both aspartic acid"],
  "Removing one base shifts the reading frame, so every later codon is read differently: AUG CUU ACG AUU GGU... Removing three bases takes away one amino acid and leaves the frame intact. The last two changes give the same amino acid, because the code is degenerate.",
  only(*(_same(protein(m), protein(_m)) > 2 for m in _mut.values())))
_mother, _child = {2, 5, 8, 11}, {2, 4, 8, 9}
_men = {"Man P": {3, 4, 7, 9}, "Man Q": {4, 6, 8, 10}, "Man R": {2, 3, 9, 12}, "Man S": {1, 5, 6, 11}}
q("12-05.10", 2, "DNA fingerprints were made with a VNTR probe. The numbers are the positions of the bands.\nMother: 2, 5, 8, 11\nChild: 2, 4, 8, 9\nMan P: 3, 4, 7, 9\nMan Q: 4, 6, 8, 10\nMan R: 2, 3, 9, 12\nMan S: 1, 5, 6, 11\nWho can be the father?",
  ["Man P", "Man Q", "Man R", "Man S"],
  "Every band of a child comes from one of the parents. Bands 2 and 8 can come from the mother, so 4 and 9 must both come from the father. Only P has both. Q lacks 9, R lacks 4 and S lacks both.",
  only(*(_child - _mother <= bands for bands in _men.values())))
q("12-05.4", 2, "A bacterial mutant cannot make DNA ligase. According to the usual model of the replication fork, what will be found when its DNA is copied?",
  ["Many short unjoined pieces on one of the new strands", "Many short unjoined pieces and no long new strand at all", "No new DNA, because the strands do not separate", "New strands made in the 3' to 5' direction"],
  "DNA polymerase adds nucleotides only in the $5'$ to $3'$ direction. One new strand therefore grows continuously, but the other is made in pieces, which ligase normally joins. Without ligase the pieces stay separate. Separating the strands is not the job of ligase.",
  "NCERT 12-05.4: fragments are later joined by the enzyme DNA ligase")

# 6 Evolution
def hardy(recessives):
    """Frequencies (AA, Aa, aa) and p, q when this fraction of the population shows the recessive trait."""
    r = sqrt(recessives)
    return (1 - r) ** 2, 2 * r * (1 - r), recessives, 1 - r, r
_hw = hardy(.36)
q("12-06.7", 2, "In a butterfly population in Hardy-Weinberg equilibrium, $36\\%$ of the insects are yellow, a recessive trait. The rest are black. What percentage of the black butterflies are heterozygous?",
  ["$75\\%$", "$48\\%$", "$64\\%$", "$50\\%$"],
  "$q^2=0.36$, so $q=0.6$ and $p=0.4$. Heterozygotes are $2pq=0.48$ of the whole population. Black ones are $1-0.36=0.64$ of it. The share asked for is $\\dfrac{0.48}{0.64}=75\\%$. The value $48\\%$ is their share among all butterflies, not among the black ones.",
  num(100 * _hw[1] / (_hw[0] + _hw[1]), 75, 48, 64, 50), covers="2020-4")
q("12-06.7", 1, "In a population in Hardy-Weinberg equilibrium, $84\\%$ of the people have a dominant trait controlled by one gene with two alleles. What is the frequency of the dominant allele?",
  ["0.6", "0.84", "0.4", "0.92"],
  "The square root must be taken of the recessive class: $q^2=1-0.84=0.16$, so $q=0.4$ and $p=0.6$. The dominant class is $p^2+2pq$, so its square root (about 0.92) is not $p$.",
  num(hardy(1 - .84)[3], .6, .84, .4, .92), covers="2022-12")
q("12-06.7", 2, "Phenylketonuria, a recessive disorder, is found in 1 of every 10,000 newborns in a large population in Hardy-Weinberg equilibrium. About how many carriers are expected among 10,000 people?",
  ["198", "100", "1", "9801"],
  "$q^2=\\tfrac1{10000}$, so $q=0.01$ and $p=0.99$. Carriers: $2pq\\times10000=2\\times0.99\\times0.01\\times10000=198$. So carriers of a rare allele are far more common than affected people.",
  num(10000 * hardy(1 / 10000)[1], 198, 100, 1, 9801), covers="2023-13")
q("12-06.7", 2, "A storm carries five birds to an empty island, and a population grows from them. Many generations later an allele that is rare on the mainland is very common on the island, though it gives no advantage. What is the best explanation?",
  ["Chance: the few founders happened to carry the allele more often", "Natural selection for the allele on the island", "Repeated gene flow from the mainland", "The allele arose by mutation because the island needed it"],
  "Five birds are a tiny sample, so by chance their allele frequencies can be very different from the mainland's. This is the founder effect, a form of genetic drift. Selection needs an advantage. Gene flow would make the island more like the mainland. Mutations do not arise because they are needed.",
  "NCERT 12-06.7: becomes founders and the effect is called founder effect", covers="2021-5")
_obs = {"AA": 300, "Aa": 300, "aa": 400}
_p = F(2 * _obs["AA"] + _obs["Aa"], 2000)
_exp = 2 * _p * (1 - _p) * 1000
q("12-06.7", 3, "In a sample of 1000 plants, 300 are AA, 300 are Aa and 400 are aa. What is the frequency of allele A, and how does the number of heterozygotes compare with the Hardy-Weinberg expectation?",
  ["0.45; fewer heterozygotes than expected", "0.45; exactly as many as expected", "0.30; more heterozygotes than expected", "0.55; fewer heterozygotes than expected"],
  "Each AA plant has two A alleles and each Aa plant one: $p=\\dfrac{600+300}{2000}=0.45$. The expected number of heterozygotes is $2\\times0.45\\times0.55\\times1000=495$, but only 300 are seen. So the population is not in equilibrium; frequent self-pollination could be a reason.",
  only(_p == F(45, 100) and _obs["Aa"] < _exp, _obs["Aa"] == _exp, _p == F(3, 10), _p == F(55, 100)))
q("12-06.3", 2, "Which pair of structures shows convergent evolution?",
  ["Eye of octopus and eye of mammals", "Forelimb of whale and forelimb of bat", "Thorn of Bougainvillea and tendril of Cucurbita", "Heart of a fish and heart of a bird"],
  "The eyes of octopus and mammals evolved separately and do the same job: they are analogous. The other three pairs are homologous, with a common origin and plan but different forms or uses, which shows divergent evolution.",
  "NCERT 12-06.3: similarity. Other examples of analogy are")
q("12-06.7", 2, "Records of a hospital show that babies of average mass at birth survive best, while very light and very heavy babies die more often. Which kind of natural selection is this?",
  ["Stabilising selection", "Directional selection", "Disruptive selection", "Artificial selection"],
  "Selection against both extremes favours the middle value and makes the curve narrower: stabilisation. In directional change the average shifts to one side. In disruption both extremes are favoured over the middle.",
  "NCERT 12-06.7: which more individuals acquire mean character value), directional change")
q("12-06.3", 2, "A field is sprayed with the same insecticide every year. At first nearly all the insects die, but after some years most survive. What has happened?",
  ["A few insects already had resistance, and they left more offspring", "The insecticide made each insect slowly become resistant during its life", "Insects developed the genes they needed after being sprayed", "The insects learnt to avoid the insecticide"],
  "Resistance arises by chance mutation, not in answer to a need. Spraying kills the sensitive insects, so the resistant ones breed and their alleles spread. This is natural selection caused by human action. Changes gained by a body during life are not passed on.",
  "NCERT 12-06.3: selection of resistant varieties in a much lesser time scale")
q("12-06.1", 1, "Which set of substances did S.L. Miller seal in a flask at $800\\,^\\circ$C to copy conditions on the early earth?",
  [r"$\ce{CH4}$, $\ce{H2}$, $\ce{NH3}$ and water vapour", r"$\ce{CH4}$, $\ce{O2}$, $\ce{NH3}$ and water vapour", r"$\ce{CO2}$, $\ce{O2}$, $\ce{N2}$ and water vapour", r"$\ce{CO2}$, $\ce{O2}$ and amino acids"],
  r"The early atmosphere is thought to have been reducing, so there was no free $\ce{O2}$. Miller passed electric discharges through methane, hydrogen, ammonia and water vapour and found that amino acids had formed.",
  "NCERT 12-06.1: storms, reducing atmosphere containing CH4, NH3")

# 7 Human Health and Disease
q("12-07.2", 2, "Cells in a dish are infected with a virus. After a day the liquid around them is collected, all virus particles are removed, and the liquid is added to healthy cells. These cells then resist infection by a different virus. What did the liquid most likely contain?",
  ["Interferons released by the infected cells", "Antibodies made by the infected cells", "Histamine released by the infected cells", "Memory cells against the first virus"],
  "Virus-infected cells secrete interferons, proteins that protect cells not yet infected, and this protection is not limited to one kind of virus. Antibodies are made by B-lymphocytes and act only on their own antigen. Histamine is released by mast cells in allergy.",
  "NCERT 12-07.2: interferons which protect non-infected cells from further viral", covers="2020-7")
q("12-07.2", 2, "A tiny amount of dust-mite extract placed under the skin of a boy causes swelling and redness within minutes. Which antibodies has he made against it, and which substance causes the swelling?",
  ["IgE; histamine from mast cells", "IgA; histamine from mast cells", "IgE; interferon from virus-infected cells", "IgG; haemozoin from red blood cells"],
  "An exaggerated response to a harmless substance in the surroundings is an allergy. The antibodies are of the IgE type, and mast cells release histamine and serotonin. That is why anti-histamine drugs give quick relief.",
  "NCERT 12-07.2: produced to these are of IgE type", covers="2021-4")
q("12-07.1", 2, "Match each condition (P to R) with the test used to confirm it (i to iii).\nP. Typhoid\nQ. AIDS\nR. Cancer of a tissue\n(i) Biopsy and study of thin stained sections\n(ii) Widal test\n(iii) ELISA",
  ["P-(ii), Q-(iii), R-(i)", "P-(iii), Q-(ii), R-(i)", "P-(ii), Q-(i), R-(iii)", "P-(i), Q-(iii), R-(ii)"],
  "The Widal test confirms typhoid. ELISA is widely used to detect HIV infection. In a biopsy a piece of the suspected tissue is cut into thin sections, stained and examined under a microscope.",
  "NCERT 12-07.1: Widal test : A classic case in medicine, that of Mary Mallon nicknamed", covers="2024-7")
q("12-07.3", 2, "A drug blocks reverse transcriptase. Which step in the life of HIV does it stop directly?",
  ["Making of viral DNA from viral RNA", "Entry of the virus into a macrophage", "Making of viral RNA from viral DNA", "Making of viral proteins on ribosomes"],
  "HIV is a retrovirus: its genetic material is RNA, and reverse transcriptase copies it into DNA, which then joins the host's DNA. Making RNA from this DNA is ordinary transcription by host enzymes, and proteins are made on the host's ribosomes.",
  "NCERT 12-07.3: the enzyme reverse transcriptase. This viral DNA gets incorporated into host", covers="2025-12")
q("12-07.2", 2, "A rabbit is injected with antigen X on day 1, and with antigens X and Y together on day 60. By day 70 its antibody level is very high against X but low against Y. Why?",
  ["Memory cells formed after the first injection act against X only", "Antigen X is stronger than any other antigen", "Antibodies against X destroy the antigen Y", "Antibodies from day 1 were stored and released on day 60"],
  "The first meeting with an antigen gives a weak primary response and leaves memory cells. The second meeting with X gives a fast and strong secondary response. Y is new to the rabbit, so it gets only a primary response. Acquired immunity is specific for each antigen.",
  "NCERT 12-07.2: pathogen elicits a highly intensified secondary or anamnestic response")
q("12-07.2", 2, "A person bitten by a snake is given ready-made antibodies against the venom. How does this protection compare with that from a vaccine?",
  ["It acts at once but does not last long", "It acts slowly but lasts for life", "It acts at once and leaves memory cells", "It acts slowly and does not last long"],
  "Ready-made antibodies give passive immunity: quick, but the person's own lymphocytes are not trained, so no memory remains. A vaccine gives active immunity, which takes time to develop but leaves memory cells.",
  "NCERT 12-07.2: the body against foreign agents, it is called passive immunity")
q("12-07.2", 2, "A kidney from an unrelated donor is rejected some weeks after the transplant. Which cells are mainly responsible, and what treatment reduces the risk?",
  ["T-lymphocytes; drugs that suppress the immune system", "B-lymphocytes; drugs that raise the number of antibodies", "Platelets; drugs that slow clotting", "Mast cells; anti-histamine drugs"],
  "The body can tell self from non-self, and the cell-mediated response of T-lymphocytes attacks the graft. So tissues and blood groups are matched first, and the patient takes immuno-suppressants all his or her life.",
  "NCERT 12-07.2: cell-mediated immune response or cell-mediated immunity (CMI)")
q("12-07.1", 2, "What causes the chill and high fever that return every three to four days in malaria?",
  ["Release of haemozoin when infected red blood cells burst", "Release of interferon by mosquito cells", "Growth of sporozoites in the salivary glands of the patient", "Blocking of lymph vessels by adult worms"],
  "The parasites multiply inside red blood cells, which burst together and release the toxic haemozoin. Sporozoites are stored in the salivary glands of the mosquito, not of the patient. Worms that block lymph vessels cause elephantiasis.",
  "NCERT 12-07.1: release of a toxic substance, haemozoin, which is responsible for the chill")
q("12-07.4", 2, "Which property makes a malignant tumour far more dangerous than a benign one?",
  ["Its cells break away and start new tumours in distant parts", "Its cells show contact inhibition", "It stays where it began and grows slowly", "Its cells stop taking up nutrients"],
  "Cells of a malignant tumour invade neighbouring tissue and travel through blood to distant sites: metastasis. A benign tumour stays where it began. Cancer cells have lost contact inhibition, and they compete with normal cells for nutrients.",
  "NCERT 12-07.4: metastasis is the most feared property of malignant tumors")

# 8 Microbes in Human Welfare
q("12-08.6", 2, "Seedlings are grown in two pots of soil that is poor in phosphorus. The soil of pot 1 is sterilised; pot 2 is also sterilised but then given the fungus Glomus. The plants in pot 2 grow much better. Why?",
  ["The fungus absorbs phosphorus from the soil and passes it to the roots", "The fungus fixes nitrogen from the air for the roots", "The fungus makes sugar for the plant by photosynthesis", "The fungus kills the root hairs that waste water"],
  "Glomus forms mycorrhiza with roots. Its threads reach far into the soil and bring phosphorus and water to the plant, and the plant gives it food. Nitrogen is fixed by certain bacteria, not by fungi, and fungi have no chlorophyll.",
  "NCERT 12-08.6: (mycorrhiza). Many members of the genus Glomus form mycorrhiza", covers="2020-13")
q("12-08.6", 2, "Pea plants are grown in sterile sand watered with a solution that has all minerals except nitrogen compounds. Set 1 gets Rhizobium and set 2 does not. What is expected after some weeks?",
  ["Set 1 has root nodules and stays green; set 2 turns yellow", "Both sets stay green, because leaves absorb nitrogen from air", "Set 1 turns yellow, because bacteria take its nitrogen", "Set 2 forms root nodules, because it needs nitrogen more"],
  r"Peas cannot use $\ce{N2}$ themselves. Rhizobium in root nodules changes it to ammonia with the enzyme nitrogenase, and the plant uses this to make amino acids. Without the bacteria there are no nodules, and the lack of nitrogen makes the leaves yellow.",
  "NCERT 12-08.6: formed by the symbiotic association of Rhizobium. These bacteria fix", covers="2023-7")
_bod = {"P": 380, "Q": 8, "R": 25}
_order = sorted(_bod, key=_bod.get)
q("12-08.3", 2, "Three water samples were taken: untreated sewage, the outflow after secondary (biological) treatment, and clean river water. Their BOD values are P: 380 mg/L, Q: 8 mg/L and R: 25 mg/L. Which sample is which?",
  ["P sewage, Q river water, R treated outflow", "P river water, Q sewage, R treated outflow", "P sewage, Q treated outflow, R river water", "P treated outflow, Q river water, R sewage"],
  "BOD measures the oxygen that microbes need to break down the organic matter in the water, so more organic matter means a higher BOD. Raw sewage has the most, the treated outflow much less, and clean river water the least.",
  only(*(_order == o for o in [["Q", "R", "P"], ["P", "R", "Q"], ["R", "Q", "P"], ["Q", "P", "R"]])))
q("12-08.4", 2, "Air leaks into the digester of a cow-dung biogas plant. What happens to the output, and why?",
  ["Less methane forms, because methanogens grow without oxygen", "More methane forms, because methanogens need oxygen", "The same amount of methane forms, but no carbon dioxide", "Only oxygen is given off, because the bacteria photosynthesise"],
  "Methanogens such as Methanobacterium break down cellulose-rich dung anaerobically and give off methane with carbon dioxide and hydrogen. Oxygen harms them, so the digester is kept closed.",
  "NCERT 12-08.4: These bacteria are commonly found in the anaerobic sludge during")
q("12-08.2", 2, "A product of the yeast Monascus purpureus resembles the substrate of an enzyme that the body uses to make cholesterol. How does it lower blood cholesterol?",
  ["It competes for the active site of that enzyme", "It dissolves cholesterol already in the blood", "It destroys the enzyme by digesting it", "It stops the intestine from absorbing any fat"],
  "The product is a statin. Being like the substrate, it occupies the active site: competitive inhibition. Less cholesterol is then made. Dissolving clots in blood vessels is the work of streptokinase, another microbial product.",
  "NCERT 12-08.2: Monascus purpureus have been commercialised as blood-cholesterol")
q("12-08.5", 2, "Why are baculoviruses preferred to ordinary insecticides where helpful insects such as bees must be protected?",
  ["Each kind attacks only a narrow range of insect species", "They kill every insect and then break down quickly", "They are proteins that make plants taste bitter", "They kill weeds but have no effect on insects"],
  "Baculoviruses, mostly of the genus Nucleopolyhedrovirus, are species-specific, narrow-spectrum pathogens of insects and other arthropods. Plants, mammals, birds, fish and non-target insects are not harmed.",
  "NCERT 12-08.5: These viruses are excellent candidates for species-specific, narrow spectrum")
q("12-08.1", 1, "A spoon of curd added to warm milk turns it into curd overnight. If the milk is boiling hot when the curd is added, it stays liquid. Why?",
  ["The heat kills the lactic acid bacteria in the curd", "Boiling destroys all the milk protein", "Lactic acid bacteria need ice-cold milk", "The milk loses the oxygen needed to form curd"],
  "The added curd is an inoculum with millions of lactic acid bacteria. At a suitable temperature they multiply and make acid that coagulates the milk proteins. Boiling heat kills them. Milk that has been boiled and cooled does form curd, so its protein is not destroyed.",
  "NCERT 12-08.1: to curd. During growth, the LAB produce acids that coagulate and")

# 9 Biotechnology: Principles and Processes
q("12-09.2", 2, "One strand of four short DNA pieces is given, read $5'$ to $3'$. Which piece, together with its partner strand, is palindromic?",
  ["GGATCC", "GGTTGG", "GACCAG", "CCTTCC"],
  "Write the partner strand and read it $5'$ to $3'$ too. For GGATCC the partner is also GGATCC, so it is a palindrome (the site of BamHI). GACCAG reads the same backwards as a word, but its partner strand reads CTGGTC, so it is not a DNA palindrome.",
  only(*(revcomp(s) == s for s in ["GGATCC", "GGTTGG", "GACCAG", "CCTTCC"])), covers="2021-3")
q("12-09.2", 2, "A circular plasmid of 5000 base pairs (bp) is cut once by each of three enzymes: EcoRI at position 700, BamHI at 1500 and HindIII at 3200. What fragments are seen on a gel after complete digestion with all three?",
  ["800, 1700 and 2500 bp", "700, 800, 1700 and 1800 bp", "700, 1500 and 3200 bp", "800, 1700 and 1800 bp"],
  "Three cuts in a circle give three pieces: $1500-700=800$, $3200-1500=1700$, and the piece that passes through position 0: $5000-3200+700=2500$. They must add up to 5000. Four pieces would form only from a linear DNA.",
  only(*(o == circular(5000, [700, 1500, 3200]) for o in [[800, 1700, 2500], [700, 800, 1700, 1800], [700, 1500, 3200], [800, 1700, 1800]])), covers="2021-8")
_target = "ATGCCGTAACTTGGCATTCAGGATTGACCT"
def _pcr(one, two):  # each primer must pair with a different strand and point towards the other
    a, b = _target.find(one), _target.find(revcomp(two))
    return a == 0 and b + len(two) == len(_target)
q("12-09.3", 3, "One strand of a DNA segment begins and ends as follows:\n$5'$-ATGCCGTA . . . GATTGACCT-$3'$\nTaq polymerase adds nucleotides only to the $3'$ end of a primer. Which pair of primers will copy the whole segment by PCR?",
  ["$5'$-ATGCCGTA-$3'$ and $5'$-AGGTCAAT-$3'$", "$5'$-ATGCCGTA-$3'$ and $5'$-ATTGACCT-$3'$", "$5'$-TACGGCAT-$3'$ and $5'$-AGGTCAAT-$3'$", "$5'$-TACGGCAT-$3'$ and $5'$-ATTGACCT-$3'$"],
  "The two strands are fully separated by heat, so each can be copied continuously from one primer at its $3'$ end. The first primer is the same as the start of the given strand. The second is the partner of its end, read $5'$ to $3'$: AGGTCAAT. With the other pairs, at least one primer points outwards, away from the segment.",
  only(*(_pcr(*p) for p in [("ATGCCGTA", "AGGTCAAT"), ("ATGCCGTA", "ATTGACCT"), ("TACGGCAT", "AGGTCAAT"), ("TACGGCAT", "ATTGACCT")])), covers="2022-13")
def _insert(far):  # vector 3000 bp: insertion point at 0, BamHI at 500; insert 1200 bp, BamHI site `far` bp from the end next to position 500
    return circular(4200, [0 - far, 500])
q("12-09.2", 3, "A 1200 bp gene is inserted at the only EcoRI site of a 3000 bp circular plasmid. The gene has one BamHI site, 300 bp from its start. The plasmid has one BamHI site, 500 bp from the EcoRI site. BamHI cuts the recombinant plasmid into pieces of 1400 and 2800 bp. What does this show?",
  ["The end of the gene is nearer to the plasmid's BamHI site", "The start of the gene is nearer to the plasmid's BamHI site", "Two copies of the gene have been inserted", "The gene has not been inserted"],
  "The recombinant is 4200 bp. If the start of the gene faces the BamHI site 500 bp away, the sites are $300+500=800$ bp apart and the pieces are 800 and 3400. If the end faces it, they are $900+500=1400$ apart, giving 1400 and 2800, as seen. Without an insert there would be one 3000 bp piece.",
  only(_insert(900) == [1400, 2800], _insert(300) == [1400, 2800], sum([1400, 2800]) == 3000 + 2 * 1200, sum([1400, 2800]) == 3000), covers="2023-14")
def _vector_ok(a, b, size=3000, genes=((100, 700), (1500, 2400))):  # nothing in either gene may be cut or removed
    cut = set(range(a, b)) if b - a <= size / 2 else set(range(size)) - set(range(a, b))
    return not any(cut & set(range(*g)) for g in genes)
q("12-09.2", 2, "A 3000 bp plasmid has its origin of replication (ori) at positions 100 to 700 and its ampicillin resistance gene at 1500 to 2400. The short piece between one EcoRI site and one BamHI site is to be replaced by a foreign gene, and transformed cells are to be selected on ampicillin. Which positions of the two sites are suitable?",
  ["EcoRI at 900 and BamHI at 1100", "EcoRI at 900 and BamHI at 2000", "EcoRI at 500 and BamHI at 1100", "EcoRI at 1300 and BamHI at 2600"],
  "Both the ori and the resistance gene must stay whole. Sites at 900 and 1100 lie between them. A site at 2000 cuts the resistance gene, and one at 500 cuts the ori. Sites at 1300 and 2600 cut neither, but the piece between them, which is thrown away, holds the whole resistance gene.",
  only(*(_vector_ok(*s) for s in [(900, 1100), (900, 2000), (500, 1100), (1300, 2600)])), covers="2024-12")
q("12-09.3", 2, "A PCR starts from a few molecules and gives $3.2\\times10^8$ copies after 25 cycles, doubling in every cycle. After which cycle were there $4\\times10^7$ copies?",
  ["22", "24", "17", "3"],
  "The number doubles in each cycle, so going back one cycle halves it. $\\dfrac{3.2\\times10^8}{4\\times10^7}=8=2^3$, so it was 3 cycles before the 25th: cycle 22.",
  num(next(c for c in range(25) if isclose(3.2e8 / 2 ** (25 - c), 4e7)), 22, 24, 17, 3), covers="2024-13")
_ys = (0, 3)  # Y cuts the 8 kb circle at 0 and 3
_fits = {x for x in [i / 2 for i in range(1, 16) if i / 2 != 3] if circular(8, [x]) == [8] and circular(8, [x, *_ys]) == [1, 2, 5]}
q("12-09.2", 3, "A circular plasmid of 8 kb was digested and run on a gel.\nEnzyme X: one band, 8 kb\nEnzyme Y: two bands, 5 kb and 3 kb\nX and Y together: three bands, 5 kb, 2 kb and 1 kb\nWhere is the site of X?",
  ["Inside the 3 kb Y fragment, 1 kb from one of its ends", "Inside the 5 kb Y fragment, 1 kb from one of its ends", "Inside the 5 kb Y fragment, 2 kb from one of its ends", "Exactly in the middle of the 3 kb Y fragment"],
  "X cuts once, because a circle cut once gives one linear piece of full length. In the double digest the 5 kb piece is still there, but the 3 kb piece has become 2 kb and 1 kb. So X cuts inside the 3 kb piece, 1 kb from one end.",
  only(_fits == {1.0, 2.0}, _fits == {4.0, 7.0}, _fits == {5.0, 6.0}, _fits == {1.5}), covers="2025-13")
_pbr = {"amp": {"PvuI", "PstI"}, "tet": {"BamHI", "SalI"}}  # sites inside each resistance gene; an insert there breaks it
q("12-09.2", 2, "In the vector pBR322 the PstI site lies inside the ampicillin resistance gene. A foreign gene is put into this site and E. coli cells are transformed. How can colonies with recombinant plasmids be recognised?",
  ["They grow on tetracycline but not on ampicillin", "They grow on ampicillin but not on tetracycline", "They grow on both ampicillin and tetracycline", "They grow on neither ampicillin nor tetracycline"],
  "The insert breaks the ampicillin resistance gene (insertional inactivation), but the tetracycline resistance gene is whole. Cells with the plain vector grow on both antibiotics. Cells without any plasmid grow on neither.",
  only(*({gene for gene, sites in _pbr.items() if "PstI" not in sites} == o for o in [{"tet"}, {"amp"}, {"amp", "tet"}, set()])), covers="2026-14")
q("12-09.2", 2, "DNA fragments are placed in wells at one end of an agarose gel and a current is passed. Which fragment moves farthest, and towards which electrode?",
  ["The smallest, towards the anode", "The smallest, towards the cathode", "The largest, towards the anode", "The largest, towards the cathode"],
  "DNA is negatively charged because of its phosphate groups, so it moves to the positive electrode, the anode. The gel acts as a sieve, and small fragments pass through its pores more easily.",
  "NCERT 12-09.2: by the agarose gel. Hence, the smaller the fragment size, the farther it")
q("12-09.3", 1, "DNA is to be isolated from the mould Penicillium. Which enzyme should be used first to break open its cells?",
  ["Chitinase", "Lysozyme", "Cellulase", "Ribonuclease"],
  "The wall of fungal cells is made mainly of chitin, so chitinase is needed. Lysozyme acts on bacterial walls and cellulase on plant cell walls. Ribonuclease is used later to remove RNA.",
  "NCERT 12-09.3: lysozyme (bacteria), cellulase (plant cells), chitinase (fungus)")
q("12-09.2", 3, "A restriction enzyme recognises one particular sequence of 6 base pairs. If the four bases occur at random and equally often, about how many sites are expected in a bacterial genome of $4.1\\times10^6$ base pairs?",
  ["1000", "6", "170", "16000"],
  "The chance that a given position starts the right sequence is $\\left(\\tfrac14\\right)^6=\\tfrac1{4096}$. So about $\\dfrac{4.1\\times10^6}{4096}\\approx1000$ sites are expected.",
  num(float(f"{4.1e6 / sum(1 for _ in product('ACGT', repeat=6)):.2g}"), 1000, 6, 170, 16000))

# 10 Biotechnology and its Applications
q("12-10.1", 2, "Crystals of a Bt protein taken from Bacillus thuringiensis are fed to bollworm caterpillars, which die, and to mice, which are not harmed. Which difference explains why the crystals become toxic in the caterpillar?",
  ["The gut of the caterpillar is alkaline and dissolves the crystals", "The gut of the caterpillar is strongly acidic and dissolves the crystals", "Caterpillars have no enzymes that digest protein", "The caterpillar's blood has antibodies against the protein"],
  "The crystals hold an inactive protoxin. The alkaline pH of the insect gut dissolves them and the toxin becomes active; it then makes pores in the cells of the midgut. The mouse's stomach is acidic. The bacterium itself survives because its toxin is inactive.",
  "NCERT 12-10.1: of toxin due to the alkaline pH of the gut which solubilise the crystals", covers="2020-3")
_gene = "ATGCTTGGACCA"  # coding strand of the nematode gene
_sense = _gene.replace("T", "U")
_antis = revcomp(_gene).replace("T", "U")
def _duplex(x, y):
    return revcomp(x.replace("U", "T")).replace("T", "U") == y and "T" not in x + y
q("12-10.1", 3, "Part of the mRNA of a nematode gene reads $5'$-AUGCUUGGACCA-$3'$. A tobacco plant is to be protected from the nematode by RNA interference. Which pair of RNA strands, made in the plant, can form the double-stranded RNA needed?",
  ["$5'$-AUGCUUGGACCA-$3'$ and $5'$-UGGUCCAAGCAU-$3'$", "$5'$-AUGCUUGGACCA-$3'$ and $5'$-AUGCUUGGACCA-$3'$", "$5'$-AUGCUUGGACCA-$3'$ and $5'$-UACGAACCUGGU-$3'$", "$5'$-UGGUCCAAGCAU-$3'$ and $5'$-UGGUCCAAGCAU-$3'$"],
  "RNAi needs a double-stranded RNA matching the target: a sense strand and an antisense strand that pair in opposite directions. The partner of the mRNA, read from its $5'$ end, is UGGUCCAAGCAU. The third pair has the right partner bases but in the wrong direction. Two equal strands do not pair along their length.",
  only(*(_duplex(*p) and _sense in p for p in [(_sense, _antis), (_sense, _sense), (_sense, _antis[::-1]), (_antis, _antis)])), covers="2026-13")
q("12-10.2", 2, "Why was human insulin made in E. coli by producing the A and B chains separately instead of putting the whole proinsulin gene into the cell?",
  ["Bacteria do not remove the C-peptide from proinsulin", "Bacteria cannot make proteins from human genes at all", "The A and B chains are made in different human organs", "Mature insulin has three chains, and bacteria can make only two"],
  "In mammals proinsulin matures when its C-peptide is cut out, and the main problem was to get insulin assembled into this mature form. So the A and B chains were made separately, taken out and joined by disulphide bonds. Bacteria can make human proteins, because the genetic code is shared.",
  "NCERT 12-10.2: rDNA techniques was getting insulin assembled into a")
q("12-10.2", 2, "In the first gene therapy for ADA deficiency, the patient's own lymphocytes were given a working ADA gene and put back. Why did the infusions have to be repeated?",
  ["These lymphocytes do not live for ever", "The gene changes back into the faulty form", "Antibodies destroy the ADA gene inside the cells", "The working gene is used up as ADA is made"],
  "Lymphocytes in the blood have a limited life, and new ones come from marrow cells that still have the faulty gene. If the gene were put into marrow cells at an early embryonic stage, the cure could be permanent. A gene is copied when it is used; it is not used up.",
  "NCERT 12-10.2: the gene isolate from marrow cells producing ADA is introduced into cells")
q("12-10.2", 2, "Two days after being infected by a virus, a person has no symptoms and no antibodies yet. Which method can best detect the infection now?",
  ["PCR for the nucleic acid of the virus", "ELISA for antibodies against the virus", "Widal test", "Examination of a blood film under a light microscope"],
  "PCR makes many copies of the nucleic acid, so even a very small number of viruses can be found before symptoms appear. An antibody test works only after the body has responded. The Widal test is for typhoid, and viruses are too small for a light microscope.",
  "NCERT 12-10.2: (PCR) and Enzyme Linked Immuno-sorbent Assay (ELISA) are some of")
q("12-10.3", 1, "Which product did the transgenic cow Rosie make in her milk?",
  ["Human alpha-lactalbumin", "Human insulin", "Human alpha-1-antitrypsin", "Cry protein"],
  "Rosie (1997) gave milk rich in protein, with human alpha-lactalbumin, which is nutritionally more balanced for human babies than natural cow milk. Alpha-1-antitrypsin, used to treat emphysema, is another product sought from transgenic animals, but it was not Rosie's.",
  "NCERT 12-10.3: contained the human alpha-lactalbumin and was nutritionally a")
q("12-10.4", 2, "A foreign company collects a medicinal plant from a village, develops a drug from it and sells it. It neither asks permission nor shares the profit. What is this called?",
  ["Biopiracy", "Bioremediation", "Biofortification", "Gene therapy"],
  "Biopiracy is the use of bio-resources without proper authorisation from the countries and people concerned and without compensatory payment. Biofortification is breeding crops for better nutrition. Bioremediation is the use of organisms to clean up pollution.",
  "NCERT 12-10.4: Biopiracy is the term used to refer to the use of bio-resources by")

# 11 Organisms and Populations
q("12-11.1", 2, "The graph shows how the size N of a population changes with time. At which marked point is the population growing fastest?",
  ["X", "W", "Y", "Z"],
  "The growth rate dN/dt is the steepness of the curve. In logistic growth, $\\dfrac{dN}{dt}=rN\\left(\\dfrac{K-N}{K}\\right)$, which is greatest when $N=\\tfrac K2$. At W there are few individuals to breed; at Y crowding slows growth; at Z the population has stopped growing.",
  only(*(n == max([.08, .5, .9, 1], key=lambda n: n * (1 - n)) for n in [.5, .08, .9, 1])), covers="2020-14",
  figure=("img/bio-s-curve.svg", "Graph of population size N against time. The curve starts low at W, rises through X at half of K and Y near the top, and levels off at Z, where N equals K."))
q("12-11.1", 2, "Match each pair of organisms (P to S) with the interaction between them (i to iv).\nP. Cuscuta growing on a hedge plant\nQ. Barnacles on the back of a whale\nR. Fig tree and its wasp\nS. Moth larvae feeding on prickly pear cactus\n(i) Commensalism\n(ii) Mutualism\n(iii) Parasitism\n(iv) Predation in the broad sense, which includes plant eating",
  ["P-(iii), Q-(i), R-(ii), S-(iv)", "P-(i), Q-(iii), R-(ii), S-(iv)", "P-(iii), Q-(ii), R-(i), S-(iv)", "P-(ii), Q-(i), R-(iii), S-(iv)"],
  "Cuscuta has lost its chlorophyll and leaves and takes food from the host. Barnacles get a place to live and the whale is not affected. The wasp pollinates the fig, and the fig gives it a place and food for its larvae. The cactus-feeding moth was used in Australia to control the cactus.",
  "NCERT 12-11.1: infested with ectoparasitic copepods. Cuscuta, a parasitic plant", covers="2021-13")
_rate = lambda r, n, k: r * n * (k - n) / k
q("12-11.1", 2, "A fish population in a pond grows logistically with $r=0.2$ per year and carrying capacity 1000. At which other population size is it growing at the same rate as when $N=200$, and what is that rate?",
  ["800; 32 fish per year", "800; 40 fish per year", "500; 50 fish per year", "400; 32 fish per year"],
  r"At $N=200$: $\dfrac{dN}{dt}=0.2\times200\times\dfrac{1000-200}{1000}=32$. The same product appears when $N$ and $K-N$ change places, so $N=800$: $0.2\times800\times0.2=32$. The value 40 leaves out the factor $\dfrac{K-N}K$.",
  only(*(isclose(_rate(.2, n, 1000), _rate(.2, 200, 1000)) and isclose(_rate(.2, n, 1000), v) for n, v in [(800, 32), (800, 40), (500, 50), (400, 32)])), covers="2024-8")
_alone, _both = {"P": 200, "Q": 150}, {"P": 200, "Q": 310}
_effect = tuple((_both[s] > _alone[s]) - (_both[s] < _alone[s]) for s in "PQ")
q("12-11.1", 2, "Two species, P and Q, are kept separately and then together in the same conditions. The steady numbers reached are:\nP alone: 200\nQ alone: 150\nP with Q: 200\nQ with P: 310\nWhich interaction do the data show?",
  ["Commensalism, with Q benefiting", "Mutualism, with both benefiting", "Predation, with Q eating P", "Competition, with Q winning"],
  "P reaches the same number with or without Q, so it is not affected (0). Q does better in the presence of P (+). A (+, 0) interaction is commensalism. If Q ate P or competed with it, P would be fewer when they live together.",
  only(*(_effect == e for e in [(0, 1), (1, 1), (-1, 1), (-1, -1)])), covers="2026-15")
q("12-11.1", 2, "Deer on an island are eaten by wolves. All the wolves are removed, and the grass that the deer eat is not increased. Which course of events is most likely?",
  ["Deer increase at first, then fall sharply after overgrazing", "Deer decrease at once, because wolves kept them healthy", "Deer increase without limit, because there is no predator", "Deer numbers stay the same, because predators never control prey"],
  "Predators keep the prey population under control. Without them the deer multiply, but the grass sets a limit. When it has been overgrazed, many deer starve. No population can grow without limit when its food is limited.",
  "NCERT 12-11.1: populations under control. But for predators, prey species could", covers="2020-6")
q("12-11.1", 1, "A pond had 80 lotus plants. In a year 24 new plants were added by reproduction and 8 plants died. No plants came in or went out. What were the birth rate and the size of the population at the end?",
  ["0.3 per plant per year; 96", "0.3 per plant per year; 104", "0.25 per plant per year; 96", "24 per plant per year; 96"],
  "The birth rate is $\\dfrac{24}{80}=0.3$ per plant per year. The final size is $80+24-8=96$. Rates are taken per member of the population at the start; dividing by 96 gives the wrong value 0.25.",
  only(*(isclose(b, 24 / 80) and n == 80 + 24 - 8 for b, n in [(.3, 96), (.3, 104), (.25, 96), (24, 96)])))
q("12-11.1", 2, "A bacterial population with unlimited resources doubles every 3 hours. How long will it take to become 64 times as large?",
  ["18 hours", "192 hours", "96 hours", "21 hours"],
  "$64=2^6$, so six doublings are needed: $6\\times3=18$ hours. Exponential growth multiplies by the same factor in equal times, so you do not multiply 64 by 3.",
  num(3 * next(k for k in range(30) if 2 ** k == 64), 18, 192, 96, 21))
q("12-11.1", 2, "On a rocky coast, barnacle species M is found only high on the shore while species N occupies the lower part. When N is removed, M spreads down the shore. What does this show?",
  ["Competition with N was keeping M out of the lower part", "M cannot live in the lower part", "M is a parasite of N", "M and N help each other"],
  "M can live lower down, but N, the better competitor there, excludes it. The spread of a species after its competitor is removed is called competitive release. If M were a parasite of N, or if they helped each other, removing N would harm M.",
  "NCERT 12-11.1: competitive release")

# 12 Ecosystem
q("12-12.2", 2, "Four places have the following conditions.\nP: warm and wet all year\nQ: warm, with a long dry season\nR: very cold, with a growing season of two months\nS: open ocean, poor in nutrients\nWhich place is expected to have the highest net primary productivity per unit area, and why?",
  ["P, because temperature and water allow photosynthesis all year", "R, because the cold stops respiration", "S, because the ocean covers the largest area", "Q, because dry air lets in more sunlight"],
  "Productivity depends on the plants present, nutrients and conditions such as temperature and water. In P nothing stops growth for long, as in a tropical rain forest. A large area raises the total production of the oceans, not the production per unit area. In R, photosynthesis is as limited as respiration.",
  "NCERT 12-12.2: particular area. It also depends on a variety of environmental factors", covers="2022-11")
q("12-12.4", 2, "Which statement about an ecosystem is false?",
  ["Energy lost as heat by animals is taken up again by plants for photosynthesis", "Nutrients can be used again and again", "Dead bodies of all trophic levels give energy to decomposers", "A longer food chain leaves less energy for the top carnivore"],
  "Heat cannot be used for photosynthesis, so energy flows one way and the sun must keep supplying it. Nutrients, in contrast, are cycled. Energy is lost at each step, so little remains after many steps.",
  "NCERT 12-12.1: There is unidirectional movement of energy towards the higher trophic", covers="2025-15")
q("12-12.2", 2, "In a grassland the gross primary productivity is 12,000 $\\text{kcal m}^{-2}\\,\\text{yr}^{-1}$ and plants use $40\\%$ of it in respiration. If the 10 per cent law holds from the net productivity onwards, how much energy reaches the primary carnivores?",
  ["72 $\\text{kcal m}^{-2}\\,\\text{yr}^{-1}$", "48 $\\text{kcal m}^{-2}\\,\\text{yr}^{-1}$", "720 $\\text{kcal m}^{-2}\\,\\text{yr}^{-1}$", "120 $\\text{kcal m}^{-2}\\,\\text{yr}^{-1}$"],
  "Net productivity is $12000-4800=7200$. Herbivores get $10\\%$ of it, 720, and primary carnivores $10\\%$ of that, 72. The value 120 forgets the respiration of the plants, and 720 stops one level too early.",
  num(12000 * F(60, 100) * F(1, 10) ** 2, 72, 48, 720, 120))
q("12-12.3", 2, "In which conditions will dead leaves decompose fastest?",
  ["Leaves rich in nitrogen and sugars, in warm moist soil with air", "Leaves rich in lignin, in warm moist soil with air", "Leaves rich in nitrogen and sugars, in cold waterlogged soil", "Leaves rich in lignin, in cold dry soil"],
  "Soil microbes work fastest when it is warm and moist and oxygen is present. Lignin and chitin are hard to break down, while nitrogen and water-soluble sugars speed up the process. Waterlogged soil lacks oxygen.",
  "NCERT 12-12.3: is slower if detritus is rich in lignin and chitin, and quicker, if detritus is")
q("12-12.3", 2, "Which step of decomposition carries water-soluble inorganic nutrients down into the soil?",
  ["Leaching", "Fragmentation", "Humification", "Catabolism"],
  "In leaching, water-soluble nutrients go down into the soil and get precipitated as unavailable salts. Fragmentation is the breaking of detritus into small pieces by animals like earthworms. Catabolism is breakdown by microbial enzymes, and humification forms the dark humus.",
  "NCERT 12-12.3: This process is called fragmentation. By the process of leaching, water-")
q("12-12.5", 2, "In a part of the sea, $4\\ \\text{g m}^{-2}$ of phytoplankton support $20\\ \\text{g m}^{-2}$ of zooplankton. How can so little phytoplankton feed so much zooplankton?",
  ["Phytoplankton reproduce and are replaced very quickly", "Energy flows from zooplankton to phytoplankton", "Zooplankton make part of their own food by photosynthesis", "The pyramid of energy is also inverted here"],
  "Biomass is only what is present at one moment. Phytoplankton multiply fast and are eaten fast, so over a year they produce far more than $4\\ \\text{g m}^{-2}$. The pyramid of energy is always upright, because some energy is lost as heat at each step.",
  "NCERT 12-12.5: Pyramid of energy is always upright, can never be inverted, because")
q("12-12.4", 2, "In the food chain grass to grasshopper to frog to snake to eagle, what are the trophic level and the consumer rank of the snake?",
  ["Fourth trophic level; tertiary consumer", "Third trophic level; tertiary consumer", "Fourth trophic level; secondary consumer", "Fifth trophic level; tertiary consumer"],
  "Producers are the first trophic level, so the levels are grass 1, grasshopper 2, frog 3, snake 4, eagle 5. Consumers are counted from the herbivore, so the snake is the third, or tertiary, consumer.",
  only(*(("grass grasshopper frog snake eagle".split().index("snake") + 1, "grass grasshopper frog snake eagle".split().index("snake")) == o for o in [(4, 3), (3, 3), (4, 2), (5, 3)])))

# 13 Biodiversity and Conservation
q("12-13.1", 2, "Which observation shows diversity at the genetic level?",
  ["Mango trees of one species that give fruits of a thousand varieties", "A lake with forty species of fish", "A state with deserts, wetlands and mangroves", "A forest with more kinds of frogs than another forest"],
  "Genetic diversity is variation within a single species. The mango varieties belong to one species, so they differ in their genes. Different kinds of fish or frogs show species diversity. Different habitats show ecological diversity.",
  "NCERT 12-13.1: of rice, and 1,000 varieties of mango", covers="2023-8")
q("12-13.1", 3, "In a region the species-area relationship has the slope $Z=0.15$. A forest is cut down to $\\tfrac1{100}$ of its area. About what fraction of the original number of species is expected to remain? (Take $\\log2=0.30$.)",
  [r"$\dfrac12$", r"$\dfrac1{100}$", r"$\dfrac1{10}$", r"$\dfrac{17}{20}$"],
  r"$\log S=\log C+Z\log A$. The change in $\log A$ is $-2$, so the change in $\log S$ is $0.15\times(-2)=-0.30=-\log2$. So $S$ becomes about half. Species are not lost in proportion to the area.",
  num(round((1 / 100) ** .15, 1), .5, .01, .1, .85))
q("12-13.1", 2, "Graphs of $\\log S$ against $\\log A$ are drawn for plants on small areas of one country ($Z=0.15$) and for fruit-eating mammals across whole continents ($Z=1.15$). What does the steeper line mean?",
  ["Species number rises faster with area among continents", "Species number rises equally fast with area in both cases", "Species number does not depend on area for mammals", "The number of species falls as the area grows among continents"],
  "Z is the slope: the rise in $\\log S$ for each unit rise in $\\log A$. With $Z=1.15$, ten times the area holds about 14 times as many species; with $Z=0.15$, only about 1.4 times. The slope is positive in both graphs, so species number rises with area in each.",
  only(10 ** 1.15 > 10 ** .15, 1.15 == .15, 10 ** 1.15 == 1, 10 ** 1.15 < 1))
q("12-13.1", 2, "A tree is pollinated by only one species of bee, and this bee feeds only on that tree. All the trees are cut down, and the bee also disappears. What is this kind of loss called?",
  ["Co-extinction", "Over-exploitation of the bee", "Invasion by an alien species", "Competitive exclusion"],
  "When a species becomes extinct, those that depend on it completely are lost too. This is one of the four major causes of loss of biodiversity (The Evil Quartet). The bee itself was not hunted, and no new species came in.",
  "NCERT 12-13.1: is the case of a coevolved plant-pollinator mutualism where")
q("12-13.2", 2, "Which is an example of ex situ conservation?",
  ["Keeping seeds of a rare plant in a seed bank", "Making a forest with rare frogs a national park", "Protecting a sacred grove from cutting", "Setting up a biosphere reserve in a wetland"],
  "Ex situ means off site: the species is protected away from its natural home, as in zoological parks, botanical gardens, seed banks and cryopreservation. The other three protect the whole habitat with all its species, which is in situ conservation.",
  "NCERT 12-13.2: urgent measures to save it from extinction, ex situ (off site) conservation")
q("12-13.2", 2, "Which two features are used to identify a region as a biodiversity hotspot?",
  ["High species richness and many species found nowhere else", "High species richness and a large area", "A high temperature and many domestic animals", "Many alien species and a small human population"],
  "Hotspots have very high species richness and a high degree of endemism. They are also regions of accelerated habitat loss. All of them together cover less than 2 per cent of the earth's land, so a large area is not a feature.",
  "NCERT 12-13.2: and high degree of endemism (that is, species confined to that region")
q("12-13.1", 2, "In the rivet popper hypothesis an airplane stands for an ecosystem. What does the loss of a rivet from the wing stand for?",
  ["Extinction of a key species with a major role", "Extinction of any species, since all are equally important", "Arrival of a new species", "Death of one animal of a common species"],
  "Rivets are species. Those on the wings are key species that drive major functions, so losing one is a more serious threat than losing a rivet on a seat. The hypothesis does not treat all species as equally important. The death of one animal is not the loss of a species.",
  "NCERT 12-13.1: (key species that drive major ecosystem functions) is obviously a more")


bank.load_more("biology")

if __name__ == "__main__":
    sys.exit(bank.main())
