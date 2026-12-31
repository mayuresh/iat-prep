"""More Biology questions, Class 11: at least 3 for every topic. Rules: tools/question_bank.py."""
from fractions import Fraction as F
from itertools import product

from question_bank import num, only


def add(q):
    # 1 The Living World
    q("11-01.1", 1, "In the name Mangifera indica Linn., what does the part 'Linn.' tell us?",
      ["Linnaeus first described this species", "Linnaeus is the genus of the plant", "The plant was first found in Linnaeus's garden", "The name is still waiting for approval"],
      "The author's name, usually shortened, is written after the specific epithet. It credits the person who first described the species. The genus is Mangifera and the specific epithet is indica.",
      "NCERT 11-01.1: It indicates that this species was first described by Linnaeus")
    q("11-01.1", 2, "Two students study a set of beetles. Student P only names them and sorts them into groups. Student Q also works out which beetles share a recent common ancestor. Which statement is correct?",
      ["Q's extra work is part of systematics", "Q's extra work is part of nomenclature", "P's work has no place in taxonomy", "P's work is systematics but Q's is not"],
      "Naming and grouping are basic parts of taxonomy. Systematics includes these too, and also takes into account how the organisms are related by evolution. Nomenclature deals only with names.",
      "NCERT 11-01.1: and classification. Systematics takes into account evolutionary relationships between organisms")

    # 2 Biological Classification
    q("11-02.1", 2, "Penicillin kills many bacteria by stopping them from building their cell wall. Which organism would you expect to be unaffected by it?",
      ["Mycoplasma", "Nostoc", "Vibrio", "Bacillus"],
      "A drug that attacks wall building cannot harm a cell that never makes a wall. Mycoplasma has no cell wall at all. Nostoc is a cyanobacterium, and like Vibrio and Bacillus it has a wall.",
      "NCERT 11-02.1: The Mycoplasma are organisms that completely lack a cell wall")
    q("11-02.2", 2, "Thick beds of 'diatomaceous earth' are found where diatoms lived long ago, but no such beds are left by Euglena. Why?",
      ["Diatom walls contain silica, which does not decay", "Diatom cells contain more chlorophyll, which does not decay", "Diatoms have a protein pellicle that turns to stone", "Diatoms are multicellular and leave wood behind"],
      "The two overlapping shells of a diatom contain silica, so they remain after the cell dies and pile up over a very long time. Euglena has no wall, only a flexible protein-rich pellicle, which decays.",
      "NCERT 11-02.2: The walls are embedded with silica and thus the walls are indestructible")
    q("11-02.3", 2, "A mould on stale bread has a mycelium without cross walls. Its asexual spores form inside a sporangium. Which fungus could it be?",
      ["Rhizopus", "Aspergillus", "Penicillium", "Agaricus"],
      "An aseptate, coenocytic mycelium with spores formed inside a sporangium is typical of phycomycetes such as Rhizopus. Aspergillus and Penicillium are septate and carry conidia on the outside of special hyphae. Agaricus is a septate basidiomycete.",
      "NCERT 11-02.3: spores are endogenously produced in sporangium")
    q("11-02.3", 2, "A fungus was placed in Deuteromycetes because only its conidia were known. Later it was seen to form four sexual spores on the outside of club-shaped cells. Where should it be placed now?",
      ["Basidiomycetes", "Ascomycetes", "Phycomycetes", "It should stay in Deuteromycetes"],
      "Deuteromycetes is a group for fungi whose sexual stage is not known. Four spores borne outside a basidium are basidiospores, so the fungus belongs to Basidiomycetes. Ascospores form inside a sac, the ascus.",
      "NCERT 11-02.3: meiosis take place in the basidium producing four basidiospores")
    q("11-02.4", 2, "The Venus fly trap catches and digests insects. Why is it still placed in Kingdom Plantae?",
      ["Its cells have chloroplasts and cellulose walls", "It is multicellular, and animals are not", "It cannot carry out any chemical digestion", "It lives on dead insects, as every plant can"],
      "Insectivorous plants are only partly heterotrophic. They make their own sugar by photosynthesis, and their cells have the plant features: chloroplasts and cellulose walls. The insects mainly supply nitrogen.",
      "NCERT 11-02.4: chloroplasts and cell wall mainly made of cellulose")
    q("11-02.4", 2, "Plants show alternation of generations. Which event begins the gametophytic phase, and which begins the sporophytic phase?",
      ["Meiosis begins the gametophytic, and fertilisation the sporophytic", "Fertilisation begins the gametophytic, and meiosis the sporophytic", "Mitosis begins the gametophytic, and meiosis the sporophytic", "Fertilisation begins both phases"],
      "Meiosis in the diploid sporophyte gives haploid spores, which grow into the gametophyte. Gametes from the gametophyte fuse, and the diploid zygote grows into the sporophyte. Mitosis keeps the chromosome number the same, so it cannot switch from one phase to the other.",
      "NCERT 11-02.4: the diploid sporophytic and the haploid gametophytic")
    q("11-02.4", 1, "A multicellular organism could belong to Plantae or to Fungi. Which finding would settle that it is a plant?",
      ["It has chlorophyll in chloroplasts", "It has a cell wall around each cell", "It has a true nucleus in each cell", "It has mitochondria in its cells"],
      "Both plants and fungi are eukaryotes, so both have a true nucleus, mitochondria and cell walls. Only plants have chlorophyll. The walls also differ: mainly cellulose in plants, chitin in fungi.",
      "NCERT 11-02.4: Kingdom Plantae includes all eukaryotic chlorophyll-containing organisms")
    q("11-02.5", 2, "A mushroom and an earthworm both live on dead leaves. How does the way they take in food differ?",
      ["The earthworm swallows food and digests it inside its body; the mushroom absorbs dissolved food", "The mushroom swallows food and digests it inside its body; the earthworm absorbs dissolved food", "Both swallow solid food, but only the earthworm digests it", "The earthworm makes its own food; the mushroom does not"],
      "Animals are holozoic: they ingest food and digest it in an internal cavity. Fungi are absorptive: enzymes act outside the body and the soluble products are taken in. Neither can photosynthesise.",
      "NCERT 11-02.5: digest their food in an internal cavity and store food reserves as glycogen or fat")
    q("11-02.5", 1, "Which feature is true of all members of Kingdom Animalia but of no member of Kingdom Fungi?",
      ["Their cells have no cell wall", "They are heterotrophic", "Their cells have a true nucleus", "They can store food as glycogen"],
      "Animal cells have only a cell membrane, while fungal cells have a wall containing chitin. Both kingdoms are eukaryotic and heterotrophic, and fungi, like animals, can store glycogen.",
      "NCERT 11-02.5: heterotrophic eukaryotic organisms that are multicellular and their cells lack cell walls")
    q("11-02.5", 2, "A hawk eats only snakes and lizards. If all green plants in its area died, what would happen to the hawk in the long run?",
      ["It would starve, because its food chain begins with plants", "It would not be affected, because it eats only animals", "It would switch to making its own food", "It would live on the glycogen of its prey for ever"],
      "Every animal depends on plants directly or indirectly. Insects and mice eat plants, reptiles eat them, and the hawk eats the reptiles. Without plants, each link of the chain fails in turn.",
      "NCERT 11-02.5: They directly or indirectly depend on plants for food")

    # 3 Plant Kingdom
    q("11-03.1", 2, "In an alga the two fusing gametes are equal in size and neither has a flagellum. Which alga could it be?",
      ["Spirogyra", "Ulothrix", "Eudorina", "Fucus"],
      "Gametes of equal size mean isogamy, seen in both Ulothrix and Spirogyra. Those of Ulothrix have flagella and those of Spirogyra do not. Eudorina has gametes of unequal size, and Fucus has a large non-motile egg and small motile male gametes.",
      "NCERT 11-03.1: but similar in size (as in Spirogyra)")
    q("11-03.2", 2, "The green leafy part of a moss plant carrying a young sporophyte is kept in the dark, but the sporophyte still receives light. The sporophyte soon stops growing. What does this show?",
      ["The sporophyte is fed by the gametophyte", "The gametophyte is fed by the sporophyte", "The sporophyte is a free-living plant", "The sporophyte has its own true roots"],
      "In bryophytes the green gametophyte is the main plant. The sporophyte stays attached to it and draws food from it, so when the gametophyte cannot photosynthesise the sporophyte suffers. True roots are absent in mosses.",
      "NCERT 11-03.2: gametophyte and derives nourishment from it")
    q("11-03.3", 1, "Many ferns grow a metre tall while mosses stay a few centimetres high. Which feature of ferns best explains this?",
      ["They have xylem and phloem", "They have a cuticle made of silica", "They do not need water for fertilisation", "Their main plant body is haploid"],
      "Pteridophytes are the first land plants with vascular tissues. Xylem carries water up and gives support, and phloem carries food. Ferns still need water for fertilisation, and their main plant body is the diploid sporophyte.",
      "NCERT 11-03.3: possess vascular tissues")
    q("11-03.3", 2, "Fern spores land on open soil that is hot and dry for most of the year. Adult ferns could survive there, but no new ferns appear. What is the best explanation?",
      ["The prothallus needs damp shade, and sperms need water to reach the egg", "The spores must first be fertilised by pollen", "The spores can grow only on the parent plant", "The prothallus grows only inside a seed"],
      "A spore grows into a small free-living prothallus, not straight into a fern. The prothallus needs a cool, damp, shady place, and its antherozoids must swim to the archegonium. Pollen and seeds are not formed by ferns.",
      "NCERT 11-03.3: These gametophytes require cool, damp, shady places to grow")
    q("11-03.4", 2, "Young Cycas plants grow in poor sand. When the cyanobacteria in their small, coral-shaped roots are killed, the plants become pale and grow slowly. Which substance are they most likely short of?",
      ["Nitrogen compounds", "Carbon dioxide", "Oxygen", "Water"],
      "The coralloid roots of Cycas shelter cyanobacteria that fix nitrogen from the air into a form the plant can use. Without them the plant lacks nitrogen for proteins and chlorophyll. In Pinus the root partner is a fungus instead.",
      "NCERT 11-03.4: roots called coralloid roots are associated with N2- fixing cyanobacteria")
    q("11-03.5", 2, "An unknown tree has no flowers at present. Which single find under the tree would prove that it is an angiosperm?",
      ["A fruit with seeds enclosed in it", "A seed with a hard coat lying on a woody scale", "A piece of wood with xylem and phloem", "A strobilus that sheds pollen grains"],
      "Only angiosperms have ovules inside an ovary, and the ovary ripens into a fruit around the seeds. Gymnosperms also have wood, pollen and seeds, but their seeds lie bare on scales.",
      "NCERT 11-03.5: In angiosperms, the seeds are enclosed in fruits")
    q("11-03.5", 2, "Wolffia is a green speck about a millimetre long that floats on ponds. Why is it grouped with the mango tree and not with the algae?",
      ["It forms flowers in which its ovules develop", "It contains chlorophyll and makes its own food", "It lives in fresh water", "It can multiply without seeds"],
      "Size and habitat do not decide the group. Angiosperms are the plants whose pollen and ovules develop in flowers, and Wolffia has very tiny flowers. Algae also have chlorophyll, live in water and multiply without seeds, so those points would not separate them.",
      "NCERT 11-03.5: flowering plants, the pollen grains and ovules are developed in specialised structures called flowers")
    monocots = {"wheat", "onion", "maize", "banana", "grass"}
    q("11-03.5", 1, "The seeds of angiosperms have one or two cotyledons, and the group is divided into two classes on this basis. Which two plants belong to the same class?",
      ["Wheat and onion", "Maize and pea", "Mustard and grass", "Sunflower and banana"],
      "Wheat and onion are both monocotyledons, with one cotyledon in the seed. In each other pair one plant is a monocotyledon (maize, grass, banana) and the other a dicotyledon (pea, mustard, sunflower).",
      only(*((a in monocots) == (b in monocots) for a, b in [("wheat", "onion"), ("maize", "pea"), ("mustard", "grass"), ("sunflower", "banana")])))

    # 4 Animal Kingdom
    q("11-04.1", 2, "Which list puts the animals in order from the simplest to the most complex level of body organisation?",
      ["Sponge, jelly fish, flatworm, earthworm", "Jelly fish, sponge, flatworm, earthworm", "Sponge, flatworm, jelly fish, earthworm", "Sponge, jelly fish, earthworm, flatworm"],
      "Sponges have only loose groups of cells (cellular level). Jelly fish have tissues. Flatworms have organs. In the earthworm, organs work together as organ systems.",
      "NCERT 11-04.1: called tissue level of organisation. A still higher level of organisation, i.e., organ level is exhibited by members of Platyhelminthes")
    q("11-04.1", 2, "A section of the body wall of Hydra shows an outer layer, a jelly-like middle layer and an inner layer. A student calls Hydra triploblastic. What is wrong with this?",
      ["The middle layer is mesoglea, which is not a germ layer", "The outer layer is mesoderm, so there are only two layers", "The inner layer is a coelom and not a tissue", "Only animals with a notochord can be triploblastic"],
      "Triploblastic animals have a third germ layer, the mesoderm, between ectoderm and endoderm. In Hydra the material between these two is mesoglea, an undifferentiated layer, so Hydra is diploblastic. Many triploblastic animals, such as earthworms, have no notochord.",
      "NCERT 11-04.1: animals, e.g., coelenterates. An undifferentiated layer, mesoglea, is present")

    # 5 Morphology of Flowering Plants
    q("11-05.1", 2, "Fine ink marks are made 1 mm apart along the tip of a growing root. After a day, some marks are much farther apart than others. Where has the spacing increased most?",
      ["Just behind the zone of dividing cells", "On the root cap at the very tip", "In the zone that bears root hairs", "In the oldest part of the root, near the stem"],
      "New cells form in the meristematic zone, but most of the lengthening happens in the zone just behind it, the region of elongation. Cells that bear root hairs have already matured and no longer lengthen.",
      "NCERT 11-05.1: undergo rapid elongation and enlargement and are responsible for the growth of the root in length")
    q("11-05.1", 2, "Seedlings pulled roughly out of the soil and replanted often wilt, even in wet soil. Which damage is the most likely cause?",
      ["Loss of the root hairs in the region of maturation", "Loss of root hairs in the meristematic region", "Loss of the cuticle on the root cap", "Loss of the stomata of the young roots"],
      "Root hairs are delicate extensions of epidermal cells in the region of maturation. They provide most of the surface that absorbs water. If they are torn off, the leaves lose water faster than the roots replace it. The dividing zone bears no root hairs.",
      "NCERT 11-05.1: root hairs. These root hairs absorb water and minerals from the soil")
    q("11-05.2", 2, "A potato tuber grows underground, yet it is a stem and not a root. Which observation supports this?",
      ["It has nodes with buds, seen as its 'eyes'", "It stores a large amount of starch", "It has no chlorophyll when dug up", "It takes in water from the soil"],
      "Nodes, internodes and buds are found on stems and never on roots. Each eye of a potato is a node with buds that can grow into shoots. Storing starch does not decide it, because roots such as the sweet potato do that too.",
      "NCERT 11-05.2: The stem bears nodes and internodes")
    q("11-05.2", 1, "The plumule of a germinating bean embryo is destroyed, but the radicle is unharmed. Which part of the seedling will fail to develop from the embryo axis?",
      ["The stem with its leaves", "The tap root", "The root hairs", "The lateral roots"],
      "The stem and the leaves it bears develop from the plumule. The radicle forms the primary root, which then gives lateral roots and root hairs, so these can still appear.",
      "NCERT 11-05.2: develops from the plumule of the embryo of a germinating seed")
    q("11-05.2", 1, "A straight, unbranched piece of stem has 9 nodes, with one node at each end. Each internode is 4 cm long. How long is the piece, ignoring the thickness of the nodes?",
      ["32 cm", "36 cm", "40 cm", "28 cm"],
      "An internode is the part of the stem between two nodes that follow each other. Nine nodes in a row have 8 internodes between them, so the length is $8\\times4=32$ cm.",
      num(max(4 * i for i in range(9)), 32, 36, 40, 28))
    q("11-05.3", 2, "How can you tell whether a small green blade is a whole simple leaf or just one leaflet of a compound leaf?",
      ["Look for a bud in its axil: a leaf has one, a leaflet does not", "Look for a bud in its axil: a leaflet has one, a leaf does not", "Look for veins: only a whole leaf has them", "Look at the colour: leaflets have no chlorophyll"],
      "A bud lies in the axil of the petiole of every leaf, simple or compound. Leaflets sit on the rachis or at the tip of the petiole and have no bud in their axils. Leaflets have veins and are green, like any blade.",
      "NCERT 11-05.3: leaves, but not in the axil of leaflets of the compound leaf")
    q("11-05.3", 2, "A leaf has a base that wraps around the stem like a sheath, and its main veins run side by side without forming a network. From which plant did it most likely come?",
      ["Wheat", "Mustard", "China rose", "Pea"],
      "A sheathing leaf base and parallel venation are features of monocotyledons such as wheat. Mustard, china rose and pea are dicotyledons, whose veinlets form a network (reticulate venation).",
      "NCERT 11-05.3: In monocotyledons, the leaf base expands into a sheath covering the stem partially or wholly")
    leaves = {"alternate": 1, "opposite": 2, "whorled": 4}
    q("11-05.3", 2, "Three twigs have 6 nodes each. Twig P has 12 leaves in facing pairs, twig Q has 6 leaves and twig R has 24 leaves. Which types of phyllotaxy do P, Q and R show?",
      ["P opposite, Q alternate, R whorled", "P alternate, Q opposite, R whorled", "P whorled, Q alternate, R opposite", "P opposite, Q whorled, R alternate"],
      "Divide leaves by nodes. P has 2 at each node, facing each other: opposite, as in guava. Q has 1: alternate, as in china rose. R has 4 at each node: more than two make a whorl, as in Alstonia.",
      only(*([leaves[k] * 6 for k in o] == [12, 6, 24] for o in [("opposite", "alternate", "whorled"), ("alternate", "opposite", "whorled"), ("whorled", "alternate", "opposite"), ("opposite", "whorled", "alternate")])))
    q("11-05.4", 2, "In an inflorescence the main axis ends in a flower, and further flowers form lower down on side branches. Where is the oldest flower, and what is the type?",
      ["At the tip of the axis; cymose", "At the base of the axis; cymose", "At the tip of the axis; racemose", "At the base of the axis; racemose"],
      "When the tip of the axis turns into a flower, that flower is the first and the axis can grow no longer. Younger flowers lie below it: basipetal order, a cymose inflorescence. In a racemose one the axis keeps growing and the oldest flowers are at the base.",
      "NCERT 11-05.4: axis terminates in a flower, hence is limited in growth")
    q("11-05.4", 2, "A flower is described as a modified shoot. What happens to a shoot tip when it turns into a flower?",
      ["Its internodes stay short, and floral parts form at the nodes in place of leaves", "Its internodes grow long, and floral parts form between the nodes", "Its nodes disappear, and the petals grow from root tissue", "Its leaves fall off, and each leaf scar becomes a petal"],
      "The shoot apical meristem becomes a floral meristem. The axis stays condensed because the internodes do not lengthen, and the successive nodes produce sepals, petals, stamens and carpels where a normal shoot would bear leaves.",
      "NCERT 11-05.4: Internodes do not elongate and the axis gets condensed")
    q("11-05.6", 1, "Which of these vegetables is a fruit in the botanical sense?",
      ["Brinjal", "Carrot", "Potato", "Cabbage"],
      "A fruit is a ripened ovary, and cutting a brinjal shows seeds inside it. A carrot is a root, a potato is an underground stem and a cabbage is a bud of leaves.",
      "NCERT 11-05.6: mature or ripened ovary, developed after fertilisation")
    q("11-05.6", 2, "Flowers of a tomato plant are kept free of pollen and sprayed with a growth regulator. They still form fruits. What is expected of these fruits?",
      ["They are parthenocarpic and have no proper seeds", "They are parthenocarpic and have the usual seeds", "They are formed from the petals and have no pericarp", "They are drupes, each with a single seed"],
      "A fruit formed without fertilisation is parthenocarpic. The ovary wall still grows into the pericarp, but the ovules were not fertilised, so no proper seeds form. The method is used to grow seedless fruits.",
      "NCERT 11-05.6: formed without fertilisation of the ovary, it is called a parthenocarpic fruit")
    q("11-05.7", 2, "Mature seeds of pea and castor are cut open and stained for stored food. In which part is most of the food expected in each?",
      ["Pea: cotyledons; castor: endosperm", "Pea: endosperm; castor: cotyledons", "Pea: endosperm; castor: endosperm", "Pea: seed coat; castor: radicle"],
      "Both seeds formed an endosperm at first. In pea the embryo uses it up while the seed develops, and the food ends in the thick cotyledons. In castor the endosperm remains as the storage tissue, so the seed is endospermic.",
      "NCERT 11-05.7: present in mature seeds and such seeds are called non-endospermous")
    q("11-05.7", 2, "Match each seed part (P to S) with its description (i to iv).\nP. Hilum\nQ. Micropyle\nR. Testa\nS. Coleorhiza\n(i) Sheath around the radicle of a maize embryo\n(ii) Scar where the seed was attached to the fruit\n(iii) Outer layer of the seed coat\n(iv) Small pore in the seed coat",
      ["P-(ii), Q-(iv), R-(iii), S-(i)", "P-(iv), Q-(ii), R-(iii), S-(i)", "P-(ii), Q-(iv), R-(i), S-(iii)", "P-(iii), Q-(iv), R-(ii), S-(i)"],
      "The hilum is the attachment scar, and the micropyle is the tiny pore just above it. The seed coat has an outer testa and an inner tegmen. In cereals the radicle is covered by the coleorhiza and the plumule by the coleoptile.",
      "NCERT 11-05.7: The hilum is a scar on the seed coat")
    formula = {"K": (2, 2), "C": (4,), "A": (2, 4)}
    q("11-05.8", 2, "The floral formula of a flower is $\\oplus\\ K_{2+2}\\ C_4\\ A_{2+4}\\ G_{\\underline{(2)}}$. What does it say about the flower?",
      ["6 stamens in two whorls, free petals, fused carpels, superior ovary", "6 stamens in two whorls, fused petals, free carpels, superior ovary", "8 stamens in one whorl, free petals, fused carpels, inferior ovary", "4 stamens in two whorls, free petals, free carpels, inferior ovary"],
      "$A_{2+4}$ means whorls of 2 and 4 stamens. Brackets show fusion: there are none around the 4 petals, but there are around the 2 carpels. A line below the figure for G shows a superior ovary. This is the formula of mustard.",
      only(*(o == (sum(formula["A"]), len(formula["A"]), False, True) for o in [(6, 2, False, True), (6, 2, True, False), (8, 1, False, True), (4, 2, False, False)])))
    q("11-05.8", 2, "In a floral formula a line is drawn above the symbols C and A, joining them, and A is written without brackets as $A_5$. What does this mean?",
      ["Five stamens, free from one another but attached to the petals", "Five stamens, fused with one another but free from the petals", "Five stamens, free from one another and from the petals", "Five petals, fused with one another and with the sepals"],
      "A line above the symbols shows adhesion, which is union between different whorls: the stamens are epipetalous. Brackets show cohesion, union within one whorl. There are no brackets around 5, so the stamens are not joined to each other.",
      "NCERT 11-05.8: within bracket and adhesion by a line drawn above the symbols of the floral parts")
    q("11-05.9", 1, "Three of these plants belong to the family Solanaceae. Which one does not?",
      ["Sweet potato", "Potato", "Brinjal", "Chilli"],
      "Potato, brinjal and chilli are members of the potato family. The sweet potato, in spite of its name, is a swollen root of a plant of another family, Convolvulaceae. Similar names or uses do not show relationship; floral features do.",
      "NCERT 11-05.9: are source of food (tomato, brinjal, potato), spice (chilli)")
    q("11-05.9", 2, "A cross section is cut through the ovary of a Solanum flower. What will it show?",
      ["Two chambers, with many ovules on a swollen central placenta", "One chamber, with a single ovule attached at its base", "One chamber, with ovules in two rows along one side", "Five chambers, each with a single ovule on the outer wall"],
      "In Solanaceae the two carpels are fused into an ovary with two chambers. The placentation is axile, and the placenta is swollen and bears many ovules. That is why a tomato or brinjal has so many seeds.",
      "NCERT 11-05.9: bilocular, placenta swollen with many ovules, axile")
    q("11-05.9", 2, "Which single observation about an unknown flower would rule out the family Solanaceae?",
      ["It has ten stamens in two bundles", "It has five united sepals that stay on the fruit", "It has stamens attached to the petals", "It has a superior ovary with many ovules"],
      "Flowers of Solanaceae have five separate stamens attached to the petals, five united sepals that persist, and a superior ovary with many ovules. Ten stamens in two bundles (diadelphous) is typical of the pea.",
      "NCERT 11-05.9: Androecium: stamens five, epipetalous")

    # 7 Structural Organisation in Animals
    q("11-07.1", 2, "The wall of the stomach contains all four basic tissues. Match each tissue (P to S) with its main job there (i to iv).\nP. Epithelial\nQ. Muscular\nR. Neural\nS. Connective\n(i) Churns the food\n(ii) Lines the inside and secretes gastric juice\n(iii) Binds other tissues and carries blood vessels\n(iv) Controls when the wall contracts",
      ["P-(ii), Q-(i), R-(iv), S-(iii)", "P-(iii), Q-(i), R-(iv), S-(ii)", "P-(ii), Q-(iv), R-(i), S-(iii)", "P-(i), Q-(ii), R-(iv), S-(iii)"],
      "Epithelium covers surfaces and forms glands, muscle contracts, nerve tissue carries control signals, and connective tissue binds and supports. An organ works only because its tissues are arranged together in a definite pattern.",
      "NCERT 11-07.1: all the four types of tissues, i.e., epithelial, connective, muscular and neural")
    q("11-07.1", 2, "Why are the kidneys, ureters, urinary bladder and urethra together called an organ system and not an organ?",
      ["They are organs that share one common function", "They are made of one tissue spread over several places", "They all have the same shape and structure", "They lie close together in the same part of the body"],
      "Each of these is an organ made of several tissues. Together they carry out one job, excretion, so they form a system. Position does not matter: organs of the digestive or endocrine system are far apart in the body.",
      "NCERT 11-07.1: organs which in turn associate to form organ systems")

    # 8 Cell: The Unit of Life
    q("11-08.1", 2, "A nucleus removed from an Amoeba and kept in a nutrient solution soon breaks down. A whole Amoeba in the same solution lives and divides. What does this show?",
      ["A complete cell is the smallest unit that can live on its own", "The nucleus has no role in the life of the cell", "The nucleus can live only in salt water", "Every organelle is a unit of life by itself"],
      "The nucleus controls the cell, but it needs the rest of the cell for energy, raw materials and protein synthesis. Nothing less than a complete cell can live independently, so the cell is the basic unit of life.",
      "NCERT 11-08.1: structure of a cell does not ensure independent living")
    q("11-08.1", 1, "Leeuwenhoek described living cells in the 1600s, but the detailed structure of organelles was worked out only in the 20th century. What made the difference?",
      ["The electron microscope, which shows much finer detail", "The discovery that cells have a nucleus", "The use of larger organisms with larger cells", "The idea that cells come from other cells"],
      "Simple lenses could show whole cells but not structures far smaller than the wavelength of light. The electron microscope resolves much smaller details, so the fine structure of organelles became visible.",
      "NCERT 11-08.1: its improvement leading to the electron microscope revealed all the structural details")
    q("11-08.1", 2, "Why is a bacterium called a unicellular organism while a virus particle is not?",
      ["A virus particle is not a cell and cannot live alone", "A virus particle is made of many cells", "A virus particle has no genetic material", "A virus particle has a nucleus but no cytoplasm"],
      "A unicellular organism is one complete cell that carries out all essential functions of life by itself. A virus has nucleic acid in a protein coat but no cytoplasm or metabolism, and it multiplies only inside a host cell.",
      "NCERT 11-08.1: Unicellular organisms are capable of (i) independent existence")
    q("11-08.2", 2, "Boiled broth in a sealed flask stays clear for years, but it turns cloudy with bacteria within days when a drop of pond water is added. Which statement of the cell theory does this support?",
      ["All cells arise from pre-existing cells", "All cells have a nucleus", "All organisms are made of many cells", "Plant cells and animal cells have the same parts"],
      "Boiling killed the cells in the broth, and none appeared until living cells were added. New cells therefore came from existing cells, not from the broth. Rudolf Virchow added this idea to the cell theory.",
      "NCERT 11-08.2: new cells are formed from pre-existing cells")
    q("11-08.2", 2, "Much of bone is hard material between the cells, and a tendon is mostly collagen fibres lying outside the cells. How does the cell theory account for such parts of the body?",
      ["They are products made by cells", "They are exceptions that disprove the theory", "They are made of cells too small to be seen", "They are formed directly from food without cells"],
      "The theory says that living organisms are composed of cells and products of cells. Bone cells secrete the hard matrix around them, and the cells of a tendon secrete its fibres.",
      "NCERT 11-08.2: all living organisms are composed of cells and products of cells")
    q("11-08.2", 2, "Schwann concluded that a cell wall is a unique character of plant cells. Which later finding shows that this was too broad?",
      ["Fungi and most bacteria also have cell walls", "Animal cells also have a thin cell wall", "Some plant cells have no nucleus when mature", "Plant cells also have a plasma membrane"],
      "Schwann compared plants with animals, and among these two only plants have walls. Fungal cells have walls of chitin, and almost all bacteria have walls too, so a wall is not limited to plants. Animal cells have none.",
      "NCERT 11-08.2: presence of cell wall is a unique character of the plant cells")
    q("11-08.3", 1, "Which structure is present in an onion peel cell, a human cheek cell and a bacterium?",
      ["Ribosome", "Mitochondrion", "Nuclear envelope", "Endoplasmic reticulum"],
      "Every cell must make proteins, so ribosomes occur in all cells, and they have no membrane around them. Mitochondria, ER and the nuclear envelope are membrane-bound structures, which prokaryotes lack.",
      "NCERT 11-08.3: Ribosomes are non-membrane bound organelles found in all cells")
    q("11-08.3", 2, "A Mycoplasma cell is $0.3$ micrometre across and a certain bacterium is $3$ micrometres across. If both are treated as spheres, how many times larger is the volume of the bacterium?",
      ["1000 times", "10 times", "100 times", "30 times"],
      "The bacterium is $\\tfrac{3}{0.3}=10$ times wider. Volume depends on the cube of the width, so it is $10^3=1000$ times larger. The surface area is only 100 times larger.",
      num((4 / 3 * 3.14159265 * 1.5 ** 3) / (4 / 3 * 3.14159265 * .15 ** 3), 1000, 10, 100, 30))
    q("11-08.4", 2, "An enzyme removes the cell wall of rod-shaped bacteria kept in a solution as concentrated as their cytoplasm. The cells are then moved to pure water. What is seen at the two stages?",
      ["The cells become round, and then burst in pure water", "The cells stay rod-shaped, and then burst in pure water", "The cells become round, and then shrink in pure water", "The cells burst at once, before being moved"],
      "The wall gives a bacterium its shape, so without it the cell becomes a sphere. In a solution of equal concentration no net water enters. In pure water, water rushes in by osmosis, and with no wall to resist the pressure the cell bursts.",
      "NCERT 11-08.4: cell and provides a strong structural support to prevent the bacterium from bursting or collapsing")
    q("11-08.4", 2, "A mutant bacterium swims normally, but unlike the normal type it cannot stick to stones in a stream or to host cells. Which structure is most likely missing?",
      ["Fimbriae", "Flagella", "Mesosomes", "Gas vacuoles"],
      "Fimbriae are small bristle-like fibres on the surface that help some bacteria to attach to rocks and host tissues. The mutant swims, so its flagella are working. Mesosomes are infoldings of the membrane, and gas vacuoles lie inside the cell.",
      "NCERT 11-08.4: attach the bacteria to rocks in streams and also to the host tissues")

    # 9 Biomolecules
    q("11-09.1", 2, "A leaf weighs 10.0 g when fresh and 2.0 g after complete drying. When the dry leaf is fully burnt, 0.3 g of ash is left. What percentage of the fresh leaf is water, and what mass of the leaf was carbon compounds?",
      ["$80\\%$ and 1.7 g", "$80\\%$ and 0.3 g", "$20\\%$ and 1.7 g", "$83\\%$ and 2.0 g"],
      "Drying removes water: 8.0 g out of 10.0 g is $80\\%$. Burning turns the carbon compounds into gases, so their mass is $2.0-0.3=1.7$ g. The ash that remains contains the inorganic elements such as calcium and magnesium.",
      only(*(o == (100 * (100 - 20) // 100, 20 - 3) for o in [(80, 17), (80, 3), (20, 17), (83, 20)])))
    q("11-09.2", 1, "Which list contains only secondary metabolites?",
      ["Morphine, rubber, carotenoids", "Morphine, glucose, rubber", "Glycine, ribose, palmitic acid", "Rubber, carotenoids, alanine"],
      "Secondary metabolites include alkaloids, pigments, rubber, gums, essential oils and antibiotics. Glucose, ribose, amino acids such as glycine and alanine, and fatty acids are primary metabolites, needed for the normal working of cells.",
      "NCERT 11-09.2: e.g. alkaloids, flavonoids, rubber, essential oils, antibiotics")
    q("11-09.2", 2, "A mutant plant cannot make one bitter alkaloid but makes all its sugars, amino acids and nucleotides as usual. What is the most likely result?",
      ["It grows normally in a greenhouse but may be eaten more by insects outdoors", "It dies as a seedling because it cannot release energy", "It cannot make proteins because alkaloids are their building blocks", "It cannot photosynthesise because alkaloids absorb light"],
      "Alkaloids are secondary metabolites: they are not part of the basic processes of growth and energy release. Many have ecological value, such as keeping plant eaters away, so the loss would matter mainly where there are insects.",
      "NCERT 11-09.2: pigments). Some secondary metabolites have")
    q("11-09.2", 2, "Match each secondary metabolite (P to S) with its type (i to iv).\nP. Codeine\nQ. Ricin\nR. Concanavalin A\nS. Lemon grass oil\n(i) Lectin\n(ii) Essential oil\n(iii) Alkaloid\n(iv) Toxin",
      ["P-(iii), Q-(iv), R-(i), S-(ii)", "P-(iv), Q-(iii), R-(i), S-(ii)", "P-(iii), Q-(i), R-(iv), S-(ii)", "P-(i), Q-(iv), R-(ii), S-(iii)"],
      "Codeine, like morphine, is an alkaloid. Ricin and abrin are toxins from seeds. Concanavalin A is a lectin, a protein that binds sugars. Lemon grass oil is an essential oil, which gives the plant its scent.",
      "NCERT 11-09.2: Toxins Abrin, Ricin")
    q("11-09.3", 2, "Lipids have molecular weights below about 800 Da, yet they are found in the acid-insoluble fraction with the macromolecules. Why?",
      ["Membranes break into vesicles that do not dissolve and are held back", "Lipids join into long polymers when acid is added", "Lipids are bonded to amino acids in every cell", "The acid breaks lipids into heavy ions that settle down"],
      "Lipids are not true macromolecules. In the cell many of them are arranged in membranes. Grinding breaks the membranes into small vesicles, which are not soluble in water and so separate along with the macromolecules.",
      "NCERT 11-09.3: broken into pieces, and form vesicles")
    q("11-09.3", 2, "Liver tissue is ground in trichloroacetic acid and strained through cloth. Where will glycine, glycogen and RNA mostly be found?",
      ["Glycine in the filtrate; glycogen and RNA in the retained solid", "Glycine and RNA in the filtrate; glycogen in the retained solid", "Glycogen in the filtrate; glycine and RNA in the retained solid", "All three in the filtrate"],
      "The filtrate, or acid-soluble pool, holds small molecules such as amino acids and sugars. Large polymers, namely proteins, nucleic acids and polysaccharides, stay in the acid-insoluble part. RNA and glycogen are polymers; glycine is a single amino acid.",
      "NCERT 11-09.3: i.e., proteins, nucleic acids, polysaccharides and lipids")
    q("11-09.3", 2, "In a certain cell $70\\%$ of the mass is water and $15\\%$ is protein. The cell is dried completely. What percentage of the dry mass is protein?",
      ["$50\\%$", "$15\\%$", "$21\\%$", "$45\\%$"],
      "In 100 g of cells there are 70 g of water, so 30 g of dry matter, of which 15 g is protein: $\\tfrac{15}{30}=50\\%$. Water is the most abundant substance in cells, and proteins are the most abundant of the rest.",
      num(F(15, 100 - 70) * 100, 50, 15, 21, 45))
    q("11-09.4", 2, "How many different tripeptides (chains of three amino acids) can be made from the 20 kinds of amino acids found in proteins, if the same amino acid may be used more than once?",
      ["8000", "60", "6840", "400"],
      "Each of the three positions can be filled in 20 ways: $20^3=8000$. Leaving out repeats gives $20\\times19\\times18=6840$. This huge choice of sequences is why proteins can do so many jobs.",
      num(sum(1 for _ in product(range(20), repeat=3)), 8000, 60, 6840, 400))
    q("11-09.4", 2, "Rats are fed a diet with enough energy and all amino acids except one, lysine. They stop growing, although their cells can still make alanine from other compounds. What does this show?",
      ["Lysine is an essential amino acid for them", "Lysine is a non-essential amino acid for them", "Lysine is their main source of energy", "Alanine is an essential amino acid for them"],
      "Essential amino acids cannot be made by the body and must come from food. Without lysine, chains that need it cannot be completed and growth stops. Alanine can be made in the body, so it is non-essential.",
      "NCERT 11-09.4: can be essential or non-essential. The latter are those")
    q("11-09.5", 3, "Glucose has a molecular mass of 180. What is the molecular mass of an unbranched starch chain made of 500 glucose units? (Water = 18)",
      ["81018", "90000", "98982", "8982"],
      "One water molecule is lost for each glycosidic bond, and 500 units are joined by 499 bonds. So the mass is $500\\times180-499\\times18=90000-8982=81018$.",
      num(180 + 499 * (180 - 18), 81018, 90000, 98982, 8982))
    q("11-09.6", 1, "The nucleotides of an RNA sample are broken down completely into the parts they are made of. What is obtained?",
      ["Ribose, phosphate, adenine, guanine, cytosine and uracil", "Ribose, phosphate, adenine, guanine, cytosine and thymine", "Deoxyribose, phosphate, adenine, guanine, cytosine and thymine", "Glucose, phosphate, adenine, guanine, cytosine and uracil"],
      "Each nucleotide has a nitrogenous base, a five-carbon sugar and a phosphate. In RNA the sugar is ribose, and uracil takes the place of thymine. DNA has deoxyribose and thymine.",
      "NCERT 11-09.6: deoxyribonucleic acid (DNA) while that which contains ribose is called ribonucleic acid (RNA)")
    q("11-09.6", 2, "Adenosine is a nucleoside. What must be added to it to make a building block of RNA?",
      ["A phosphate group", "A ribose sugar", "A nitrogenous base", "An amino acid"],
      "Adenosine already has adenine joined to ribose. A nucleoside becomes a nucleotide when a phosphate is attached to its sugar; here the product is adenylic acid. Nucleotides are the building blocks of nucleic acids.",
      "NCERT 11-09.6: second is a monosaccharide and the third a phosphoric acid or phosphate")
    strand = "A" * 30 + "G" * 20 + "C" * 25 + "U" * 25
    q("11-09.6", 2, "A single strand of nucleic acid has 30 A, 20 G, 25 C and 25 U. How many of its bases are purines, and which sugar does it contain?",
      ["50; ribose", "55; ribose", "50; deoxyribose", "45; deoxyribose"],
      "Adenine and guanine are purines: $30+20=50$. Cytosine, uracil and thymine are pyrimidines. Uracil shows that the strand is RNA, so the sugar is ribose.",
      only(*(o == (sum(strand.count(b) for b in "AG"), "U" in strand) for o in [(50, True), (55, True), (50, False), (45, False)])))
    q("11-09.7", 2, "Two peptides have the sequences Gly-Ala-Ser-Val and Gly-Ser-Ala-Val. Which statement is correct?",
      ["They have the same composition but different primary structures", "They have the same primary structure but different compositions", "They have the same composition and the same primary structure", "They have different N-terminal amino acids"],
      "Both contain one each of glycine, alanine, serine and valine, so the composition is the same. Primary structure means the order of the amino acids, and this differs at positions 2 and 3. In both, glycine is the N-terminal and valine the C-terminal amino acid.",
      only(sorted(["G", "A", "S", "V"]) == sorted(["G", "S", "A", "V"]) and "GASV" != "GSAV", "GASV" == "GSAV", "GASV" == "GSAV", "GASV"[0] != "GSAV"[0]))
    q("11-09.7", 2, "A single-chain enzyme is warmed gently until it unfolds and loses its activity. No peptide bond is broken. Which level of structure is still intact?",
      ["Primary structure only", "Primary and secondary structures", "Tertiary structure only", "Primary and quaternary structures"],
      "Primary structure is the sequence held together by peptide bonds, and these are unbroken. Helices and the overall fold are held by weaker bonds, which heat disturbs. Activity depends on the tertiary structure. A single chain has no quaternary structure.",
      "NCERT 11-09.7: Tertiary structure is absolutely necessary for the many biological activities of proteins")

    # 10 Cell Cycle and Cell Division
    q("11-10.2", 2, "In a young coconut, one nucleus divides by mitosis 6 times in succession, along with all the nuclei formed from it, but the cytoplasm never divides. What is the result?",
      ["One cell with 64 nuclei", "64 cells with one nucleus each", "One cell with 12 nuclei", "One cell with a single nucleus of 64 chromosome sets"],
      "Each round of karyokinesis doubles the nuclei: $2^6=64$. Without cytokinesis they all stay in one mass of cytoplasm, called a syncytium. The liquid endosperm of coconut forms in this way.",
      only(*(o == (len([0] * 2 ** 6), 1) for o in [(64, 1), (64, 64), (12, 1), (1, 1)])))
    q("11-10.3", 2, "As a cell grows, its cytoplasm increases much more than its nucleus. How does this lead to the significance of mitosis?",
      ["Division restores a suitable ratio of nucleus to cytoplasm", "Division halves the DNA in each nucleus to match the cytoplasm", "Division removes the extra cytoplasm from the body", "Division stops all further growth of the organism"],
      "A nucleus can control only a limited amount of cytoplasm. Growth disturbs this balance, and mitosis restores it by giving two smaller cells, each with a complete nucleus. The DNA is copied first, so it is not halved below normal.",
      "NCERT 11-10.3: divide to restore the nucleo-cytoplasmic ratio")
    q("11-10.3", 1, "Which of these does NOT depend on mitosis?",
      ["Halving of the chromosome number in pollen mother cells", "Healing of a cut in the skin", "Lengthening of a root at its tip", "Replacement of the cells lining the gut"],
      "Growth, repair and replacement all need new cells with the same chromosome number, and these come from mitosis. Halving of the chromosome number is the work of meiosis.",
      "NCERT 11-10.3: cells of the lining of the gut, and blood cells are being constantly replaced")
    q("11-10.3", 2, "A cancer drug stops all mitosis in the body for some weeks. Which normal cells will run short first?",
      ["Blood cells and cells lining the gut", "Nerve cells of the brain", "Muscle cells of the heart", "Cells of the eye lens"],
      "Tissues whose cells are short-lived need constant mitosis to replace them. Blood cells and the gut lining are renewed all the time, so patients on such drugs often have anaemia and stomach trouble. Nerve and heart muscle cells hardly divide in an adult.",
      "NCERT 11-10.3: contribution of mitosis is cell repair")
    q("11-10.4", 2, "An animal has $2n=4$. In a dividing cell, 2 chromosomes, each still made of two chromatids, are moving to each pole. Which stage is it?",
      ["Anaphase I of meiosis", "Anaphase II of meiosis", "Anaphase of mitosis", "Metaphase I of meiosis"],
      "Chromosomes that move apart while still two-stranded are homologous chromosomes separating, which happens only in anaphase I. In mitosis 4 single-stranded chromosomes would go to each pole, and in anaphase II only 2 single-stranded ones.",
      "NCERT 11-10.4: Anaphase I: The homologous chromosomes separate, while sister chromatids remain associated")
    def without_meiosis(count, generations):
        for _ in range(generations):
            count += count
        return count
    q("11-10.5", 2, "Suppose that in a species with $2n=20$ the gametes were formed by mitosis instead of meiosis. How many chromosomes would the body cells have after three generations of sexual reproduction?",
      ["160", "20", "60", "80"],
      "Each gamete would carry the full number, so the number would double at every fertilisation: 40, 80, 160. Meiosis halves the number in gametes, and fertilisation restores it, so the number of a species stays constant.",
      num(without_meiosis(20, 3), 160, 20, 60, 80))
    q("11-10.5", 2, "Children of the same parents differ from one another in many ways. Which two events of meiosis are the main sources of these differences?",
      ["Crossing over, and the random arrangement of homologous pairs at metaphase I", "DNA replication before meiosis I, and again before meiosis II", "Separation of sister chromatids, and loss of the nuclear membrane", "Condensation of chromosomes, and formation of the cell plate"],
      "Crossing over makes chromosomes with new mixtures of genes. Each pair of homologues then lines up independently of the others, so gametes receive different sets. DNA is copied only once, and the other events occur in the same way in every division.",
      "NCERT 11-10.5: It also increases the genetic variability in the population of organisms")

    # 11 Photosynthesis in Higher Plants
    q("11-11.2", 2, "A strand of a green alga is lit by a spectrum running from violet to red. Bacteria that need oxygen are spread evenly in the water around it. Where will most of them gather after some time?",
      ["In the blue and the red regions", "In the green region only", "In the green and the yellow regions", "Evenly along the whole strand"],
      "The bacteria move to where oxygen is most plentiful, that is, where photosynthesis is fastest. Chlorophyll absorbs mostly blue and red light, so these parts release most oxygen. Engelmann used this idea to describe the first action spectrum.",
      "NCERT 11-11.2: accumulated mainly in the region of blue and red light of the split spectrum")
    q("11-11.2", 2, "Green sulphur bacteria use $\\ce{H2S}$ in photosynthesis in the way that plants use $\\ce{H2O}$. What do they give out in place of the oxygen given out by plants?",
      ["Sulphur", "Oxygen from $\\ce{CO2}$", "Hydrogen gas", "Methane"],
      "The hydrogen donor is oxidised in photosynthesis. Water gives oxygen, and $\\ce{H2S}$ gives sulphur (or sulphate). As these bacteria use $\\ce{CO2}$ but release no oxygen, van Niel reasoned that the oxygen from plants comes from water.",
      "NCERT 11-11.2: product is sulphur or sulphate depending on the organism")
    q("11-11.3", 2, "The stroma of chloroplasts is separated from all membranes and kept in the dark with $\\ce{CO2}$, ATP and NADPH. What is expected?",
      ["Sugar is formed until the ATP and NADPH run out", "Sugar is not formed, because its synthesis needs light directly", "Oxygen is released as the NADPH is used up", "More ATP is formed as $\\ce{CO2}$ is fixed"],
      "The enzymes that build sugar are in the stroma. They need the products of the light reactions, ATP and NADPH, and not light itself. Oxygen release and ATP synthesis are the work of the membranes, which are absent here.",
      "NCERT 11-11.3: In stroma, enzymatic reactions synthesise sugar")
    q("11-11.3", 2, "In dim light the chloroplasts of a mesophyll cell turn so that their flat faces meet the light. In very strong light they turn their edges to it. What is the advantage?",
      ["They catch dim light well and avoid damage from strong light", "They lose less water through the stomata when it is strong", "They let more $\\ce{CO2}$ into the cell when it is dim", "They move closer to the nucleus when light is needed there"],
      "Flat faces towards the light catch the most light, which helps when light is limiting. Too much light can break down chlorophyll, so turning the edges reduces the light absorbed. Stomata lie in the epidermis and are not controlled by this movement.",
      "NCERT 11-11.3: align themselves along the walls of the mesophyll cells, such that they get the optimum quantity of the incident light")
    q("11-11.3", 1, "The leaves of a cactus are reduced to spines. Where does most of its photosynthesis take place?",
      ["In the green stem", "In the spines", "In the roots", "In the dead tissue of the wood"],
      "Photosynthesis can take place in any green part that has chloroplasts, not only in leaves. The thick stem of a cactus is green and does this work. Roots, spines and wood lack working chloroplasts.",
      "NCERT 11-11.3: also in other green parts of the plants")
    q("11-11.4", 2, "Chlorophyll a absorbs little light of wavelength 500 nm, yet a leaf still photosynthesises noticeably in this light. What is the best explanation?",
      ["Other pigments absorb it and pass the energy to chlorophyll a", "The enzymes of the stroma absorb it and make sugar directly", "Water absorbs it and splits without any pigment", "Chlorophyll a changes it to $\\ce{CO2}$"],
      "Chlorophyll b, xanthophylls and carotenoids are accessory pigments. They absorb wavelengths that chlorophyll a uses poorly and hand on the energy. This is why the action spectrum is broader than the absorption spectrum of chlorophyll a.",
      "NCERT 11-11.4: also absorb light and transfer the energy to chlorophyll a")
    q("11-11.4", 1, "Leaf pigments are separated by paper chromatography. One band is yellow-green, another is bright blue-green and the others are yellow to yellow-orange. Which pigment is the blue-green band, and what is its role?",
      ["Chlorophyll a, the chief pigment of photosynthesis", "Chlorophyll b, the chief pigment of photosynthesis", "Chlorophyll a, only an accessory pigment", "Xanthophyll, only an accessory pigment"],
      "Chlorophyll a gives the bright or blue-green band and chlorophyll b the yellow-green one. Xanthophylls and carotenoids are yellow to orange. Chlorophyll a forms the reaction centres; the other pigments collect light for it.",
      "NCERT 11-11.4: pigments: Chlorophyll a (bright or blue green")
    q("11-11.5", 2, "In non-cyclic electron flow PS II works before PS I. Why, then, is it called PS II?",
      ["The photosystems were numbered in the order of their discovery", "PS II has two reaction centres and PS I has one", "PS II absorbs twice as much light as PS I", "PS II needs two electrons and PS I needs one"],
      "The numbers tell only which photosystem was discovered first. Electrons from water enter at PS II (P680) and later reach PS I (P700). Each photosystem has its own chlorophyll a reaction centre.",
      "NCERT 11-11.5: in the sequence of their discovery, and not in the")
    q("11-11.5", 2, "A photosystem has hundreds of pigment molecules but only its reaction centre gives up electrons. What is the use of the other pigment molecules?",
      ["They catch light and pass its energy to the reaction centre", "They store the ATP that the reaction centre will use", "They split $\\ce{CO2}$ and pass its electrons to the reaction centre", "They block light so that the reaction centre stays cool"],
      "The other pigments form an antenna, or light-harvesting complex. One chlorophyll a molecule alone would rarely be hit by light it can absorb; many different molecules around it catch far more light and funnel the energy to it.",
      "NCERT 11-11.5: harvesting system also called antennae")
    q("11-11.6", 2, "While one glucose molecule is made, 6 molecules of $\\ce{O2}$ are released from water. How many electrons does the water supply, and how many NADPH can they form?",
      ["24 electrons and 12 NADPH", "12 electrons and 12 NADPH", "24 electrons and 24 NADPH", "12 electrons and 6 NADPH"],
      "$\\ce{2H2O -> 4H+ + O2 + 4e-}$, so 6 $\\ce{O2}$ come with $6\\times4=24$ electrons. Each $\\ce{NADP+}$ takes up 2 electrons to form NADPH, which gives 12 NADPH, just the number needed in the Calvin cycle for one glucose.",
      only(*(o == (2 * 12, 6 * 2) for o in [(24, 12), (12, 12), (24, 24), (12, 6)])))
    q("11-11.7", 3, "A green alga is photosynthesising steadily. The light is suddenly switched off, while $\\ce{CO2}$ is still supplied. What happens in the first few seconds?",
      ["PGA rises and RuBP falls", "PGA falls and RuBP rises", "Both PGA and RuBP rise", "Neither PGA nor RuBP changes"],
      "Fixing $\\ce{CO2}$ onto RuBP needs no ATP or NADPH, so PGA is still formed for a while. Turning PGA to sugar and making RuBP again need ATP and NADPH, which are no longer supplied. So PGA piles up and RuBP is used up.",
      "NCERT 11-11.7: The regeneration steps require one ATP for phosphorylation to form RuBP")
    q("11-11.7", 2, "In the Calvin cycle 6 molecules of $\\ce{CO2}$ are fixed. How many PGA molecules form, and how many of their carbon atoms must go to make RuBP again so that the cycle continues?",
      ["12 PGA; 30 carbon atoms", "6 PGA; 12 carbon atoms", "12 PGA; 6 carbon atoms", "12 PGA; 36 carbon atoms"],
      "Six RuBP ($6\\times5=30$ carbons) join with 6 $\\ce{CO2}$, giving 36 carbons in 12 PGA. To restore the 6 RuBP, 30 carbons must be kept in the cycle. The other 6 are the net gain, enough for one glucose.",
      only(*(o == (6 * (5 + 1) // 3, 6 * (5 + 1) - 6) for o in [(12, 30), (6, 12), (12, 6), (12, 36)])))
    q("11-11.8", 2, "A maize leaf in light is given $\\ce{^{14}CO2}$ for a moment and then ordinary $\\ce{CO2}$. In which order will the label appear in these compounds?",
      ["Malic acid, PGA, sucrose", "PGA, malic acid, sucrose", "Sucrose, PGA, malic acid", "Malic acid, sucrose, PGA"],
      "In mesophyll cells $\\ce{CO2}$ is first fixed into the 4-carbon OAA, which is changed to malic or aspartic acid. In bundle sheath cells this acid releases $\\ce{CO2}$, which RuBisCO fixes into PGA. The Calvin cycle then makes sugars.",
      "NCERT 11-11.8: sheath cells. In the bundle sheath cells these C4 acids are broken down to release CO2")
    q("11-11.9", 2, "In a $\\ce{C3}$ leaf, out of every 100 RuBP molecules used by RuBisCO, 80 react with $\\ce{CO2}$ and 20 react with $\\ce{O2}$. How many molecules of PGA (phosphoglycerate) are formed directly?",
      ["180", "200", "160", "100"],
      "Each reaction with $\\ce{CO2}$ gives 2 PGA: $80\\times2=160$. Each reaction with $\\ce{O2}$ gives one PGA and one 2-carbon phosphoglycolate: 20 more PGA. The total is 180, against 200 without photorespiration.",
      num(sum(2 if gas == "CO2" else 1 for gas in ["CO2"] * 80 + ["O2"] * 20), 180, 200, 160, 100))
    q("11-11.9", 2, "Wheat ($\\ce{C3}$) and maize ($\\ce{C4}$) are moved from normal air to air with twice as much oxygen but the same $\\ce{CO2}$, in bright light. What happens to their rates of photosynthesis?",
      ["Falls clearly in wheat, but hardly changes in maize", "Falls clearly in maize, but hardly changes in wheat", "Rises in both, because more oxygen is available", "Falls equally in both, because both have RuBisCO"],
      "Oxygen competes with $\\ce{CO2}$ for the active site of RuBisCO, so photorespiration rises in wheat. In maize $\\ce{CO2}$ is concentrated in the bundle sheath cells around RuBisCO, so extra oxygen has little effect.",
      "NCERT 11-11.9: have a mechanism that increases the concentration of CO2 at the enzyme site")
    q("11-11.10", 2, "A plant that is short of water photosynthesises much more slowly, although photosynthesis uses less than $1\\%$ of the water it takes up. What is the main reason?",
      ["The stomata close, so less $\\ce{CO2}$ enters the leaf", "There is no water left in the chloroplasts to split", "The stomata open wide, so $\\ce{O2}$ escapes from the leaf", "Chlorophyll dissolves only when much water is present"],
      "Water acts mostly through its effect on the whole plant. Under water stress the stomata close to save water, and this also cuts the supply of $\\ce{CO2}$. Wilting further reduces the leaf surface that receives light.",
      "NCERT 11-11.10: Water stress causes the stomata to close hence reducing the CO2 availability")

    # 12 Respiration in Plants
    q("11-12.1", 2, "The trunk of a tree is very thick, yet it has no special organs for breathing. Why do its living cells not run short of oxygen?",
      ["They lie in thin layers near the surface, and lenticels let air in", "They get oxygen from the xylem, which carries it as gas from the leaves", "They make their own oxygen by photosynthesis inside the wood", "They do not respire, because all cells of a trunk are dead"],
      "Most of the inner wood is dead and needs no oxygen. The living cells are inside and beneath the bark, close to the air, and lenticels in the bark allow gases to diffuse. Plant parts also respire more slowly than animals.",
      "NCERT 11-12.1: beneath the bark. They also have openings called lenticels")
    q("11-12.1", 2, "In bright light the chloroplasts of a leaf release 50 units of $\\ce{O2}$ per hour, while its mitochondria use 8 units per hour. Assume that respiration is the same in the dark. What gas exchange with the air is measured (i) in light and (ii) in the dark?",
      ["(i) 42 units of $\\ce{O2}$ given out, (ii) 8 units taken in", "(i) 50 units of $\\ce{O2}$ given out, (ii) 8 units taken in", "(i) 58 units of $\\ce{O2}$ given out, (ii) no exchange", "(i) 42 units of $\\ce{O2}$ given out, (ii) no exchange"],
      "Leaves respire all the time, in light as well as in the dark. In light part of the oxygen from photosynthesis is used at once by the mitochondria, so $50-8=42$ units leave the leaf. In the dark only respiration goes on and 8 units are taken in.",
      only(*(o == (50 - 8, 0 - 8) for o in [(42, -8), (50, -8), (58, 0), (42, 0)])))
    q("11-12.1", 2, "Burning glucose and respiring it both give $\\ce{CO2}$ and water. What does a cell gain by breaking glucose down in many small steps?",
      ["Some of the energy can be trapped as ATP", "More total energy is released from each glucose molecule", "No oxygen is needed at any stage", "No heat is given out at any stage"],
      "The total energy released depends only on the starting and end products, so it is the same. When it is released in small steps, some steps can be coupled to making ATP. Part of the energy still leaves as heat, and oxygen is still needed.",
      "NCERT 11-12.1: large enough such that the energy released can be coupled to ATP synthesis")
    q("11-12.2", 2, "Glycolysis gives a net gain of 2 ATP from glucose. If a cell extract is given fructose 1,6-bisphosphate instead of glucose, how many ATP are gained directly in glycolysis from each molecule as it changes to pyruvic acid?",
      ["4 ATP", "2 ATP", "3 ATP", "8 ATP"],
      "Two ATP are used in changing glucose to fructose 1,6-bisphosphate: one at each phosphorylation. Starting from the bisphosphate, these are not spent. The later steps make 4 ATP, two from each triose, so the net gain is 4.",
      num(sum(trioses * atp for trioses, atp in [(2, 1), (2, 1)]), 4, 2, 3, 8))
    q("11-12.2", 2, "Mature human red blood cells have no mitochondria. Which process can still give them ATP from glucose?",
      ["Glycolysis, because it takes place in the cytoplasm", "The Krebs' cycle, because it takes place in the cytoplasm", "Electron transport, because it needs only haemoglobin", "None, so these cells do not need ATP"],
      "The enzymes of glycolysis are in the cytoplasm, and all living cells have them. The Krebs' cycle and electron transport need mitochondria. Red blood cells need ATP, for example for their ion pumps, and turn pyruvic acid to lactic acid.",
      "NCERT 11-12.2: Glycolysis occurs in the cytoplasm of the cell and is present in all living organisms")
    q("11-12.2", 3, "All the $\\ce{NAD+}$ in a cell extract has been changed to NADH, and nothing turns it back. Glucose and ATP are then added. Which step of glycolysis is stopped directly?",
      ["3-phosphoglyceraldehyde to 1,3-bisphosphoglyceric acid", "Glucose to glucose 6-phosphate", "Fructose 6-phosphate to fructose 1,6-bisphosphate", "Phosphoenolpyruvate to pyruvic acid"],
      "Only one step of glycolysis is an oxidation: two hydrogen atoms are removed from PGAL and given to $\\ce{NAD+}$. Without $\\ce{NAD+}$ it stops. The other steps listed use or make ATP, but none of them needs $\\ce{NAD+}$.",
      "NCERT 11-12.2: two hydrogen atoms) from PGAL and transferred")
    q("11-12.3", 2, "During a fast sprint, muscle cells change pyruvic acid to lactic acid, although this step makes no ATP. What do the cells gain from it?",
      ["$\\ce{NAD+}$ is formed again, so glycolysis can go on", "Oxygen is released for the mitochondria", "$\\ce{CO2}$ is removed from the blood", "Pyruvic acid is stored as an energy-rich fat"],
      "Glycolysis needs $\\ce{NAD+}$. When oxygen is short, the mitochondria cannot reoxidise NADH fast enough. Passing its hydrogen to pyruvic acid gives lactic acid and $\\ce{NAD+}$, so glycolysis can keep making its 2 ATP per glucose.",
      "NCERT 11-12.3: agent is NADH+H+ which is reoxidised to NAD+")
    q("11-12.5", 2, "Take 3 ATP for each NADH and 2 ATP for each $\\ce{FADH2}$. How many ATP (counting GTP as ATP) are formed when one molecule of pyruvic acid is completely oxidised in a mitochondrion?",
      ["15", "12", "30", "38"],
      "Pyruvic acid to acetyl CoA gives 1 NADH. One turn of the Krebs' cycle gives 3 NADH, 1 $\\ce{FADH2}$ and 1 GTP. So $4\\times3+1\\times2+1=15$. The figure 12 leaves out the first step, and 30 is for two pyruvic acids.",
      num((38 - 2 - 2 * 3) / 2, 15, 12, 30, 38))
    q("11-12.5", 2, "The figure of 38 ATP for each glucose assumes that none of the intermediates is used for making other compounds. In a growing cell, acetyl CoA and acids of the Krebs' cycle are drawn off to make fats and amino acids. What follows?",
      ["Fewer than 38 ATP are gained from each glucose", "Exactly 38 ATP are still gained from each glucose", "More than 38 ATP are gained, because fats hold more energy", "No ATP is gained, because the cycle stops completely"],
      "Every carbon compound that is taken out of the pathway is not oxidised, so its NADH and $\\ce{FADH2}$ are never formed. The balance sheet is a theoretical maximum. The pathway goes on, but with a smaller gain.",
      "NCERT 11-12.5: None of the intermediates in the pathway are utilised to synthesise any other compound")
    q("11-12.5", 3, "The net gain of 38 ATP for each glucose assumes 3 ATP for every NADH. In some cells, electrons from the NADH made in glycolysis are handed over to FAD in the mitochondria, and each pair gives only 2 ATP. What is the net gain then?",
      ["36", "34", "37", "28"],
      "Glycolysis makes 2 NADH for each glucose. Each now gives 2 ATP instead of 3, a loss of 1 each. So the net gain is $38-2=36$. The other 8 NADH are made inside the mitochondria and are not affected.",
      num(2 + 2 * 2 + 8 * 3 + 2 * 2 + 2, 36, 34, 37, 28))
    q("11-12.7", 1, "Germinating seeds take in 50 mL of $\\ce{O2}$ and give out 35 mL of $\\ce{CO2}$ in the same time. Which substance are they mainly respiring?",
      ["Fat", "Starch", "Sucrose", "Organic acids"],
      "RQ $=\\dfrac{35}{50}=0.7$, which is typical of fats. They contain little oxygen, so more must be taken in. Carbohydrates such as starch and sucrose give 1, and organic acids give more than 1.",
      only(*(abs(35 / 50 - rq) < .05 for rq in (102 / 145, 1, 1, 4 / 3))))
    q("11-12.7", 3, "Yeast in a sugar solution first takes in 20 mL of $\\ce{O2}$ and gives out 20 mL of $\\ce{CO2}$ per minute. Later it takes in 5 mL of $\\ce{O2}$ and gives out 25 mL of $\\ce{CO2}$ per minute. How does the RQ change, and what does this show?",
      ["It rises from 1 to 5; part of the sugar is now being fermented", "It rises from 1 to 5; the yeast is now respiring only fats", "It falls from 1 to 0.2; part of the sugar is now being fermented", "It stays at 1; the yeast respires sugar throughout"],
      "RQ is $\\ce{CO2}$ given out divided by $\\ce{O2}$ taken in: $\\tfrac{20}{20}=1$, then $\\tfrac{25}{5}=5$. Alcoholic fermentation gives $\\ce{CO2}$ without using $\\ce{O2}$, so it raises the RQ far above 1. Fats would lower it to about 0.7.",
      only(*(o == (F(20, 20), F(25, 5), 25 > 5) for o in [(1, 5, True), (1, 5, False), (1, F(1, 5), True), (1, 1, False)])))

    # 13 Plant Growth and Development
    def cells(rounds, both_divide):
        dividing, resting = 1, 0
        for _ in range(rounds):
            dividing, resting = (2 * dividing, resting) if both_divide else (dividing, resting + dividing)
        return dividing + resting
    q("11-13.1", 2, "A single cell goes through 5 rounds of division. In case P both daughter cells keep dividing each time. In case Q only one daughter divides again and the other matures. How many cells are there at the end?",
      ["P: 32, Q: 6", "P: 32, Q: 5", "P: 10, Q: 6", "P: 25, Q: 10"],
      "In P the number doubles each time: $2^5=32$. This is geometric growth. In Q each round adds just one cell: $1+5=6$. This is arithmetic growth, as in a root that lengthens at a constant rate.",
      only(*(o == (cells(5, True), cells(5, False)) for o in [(32, 6), (32, 5), (10, 6), (25, 10)])))
    q("11-13.2", 2, "While a xylem vessel element forms, the cell builds thick lignified walls and then loses its protoplasm. How do these changes suit its job?",
      ["Water flows in an open tube that does not collapse", "Food is stored in the space left by the protoplasm", "The cell can divide faster without its protoplasm", "The cell can pump water using energy stored in lignin"],
      "Water in xylem is pulled up under great tension. Strong lignified walls stop the tube from collapsing, and an empty cell offers little resistance to flow. A cell without protoplasm is dead, so it can neither divide nor pump.",
      "NCERT 11-13.2: secondary cell walls, to carry water to long distances even under extreme tension")
    q("11-13.2", 2, "In a root tip, cells made by the same apical meristem become root cap cells on one side and epidermis at the edge. What mainly decides which kind of cell each one becomes?",
      ["Its position in the organ", "The set of genes it received", "Its number of chromosomes", "The age of the whole plant"],
      "Mitosis gives all these cells the same genes and chromosome number. What differs is where each cell lies: those pushed to the tip form the cap, and those at the outer edge form the epidermis. This is why differentiation in plants is called open.",
      "NCERT 11-13.2: also determined by the location of the cell within")
    q("11-13.3", 2, "A piece of stem tissue in culture forms a callus. The callus becomes ten times heavier, but it remains a mass of similar cells without roots or shoots. How should this be described?",
      ["Growth without the differentiation needed for development", "Differentiation without any growth", "Full development, because the mass has increased", "Senescence, because no organs are formed"],
      "Development is growth and differentiation together. The callus has grown, since its size has increased permanently, but its cells have not become specialised to form organs. A change in the growth regulators supplied can start root or shoot formation.",
      "NCERT 11-13.3: development is considered as the sum of growth and differentiation")
    q("11-13.3", 1, "Which list gives the usual order of stages in the life of a plant cell?",
      ["Division, elongation, maturation, senescence", "Elongation, division, senescence, maturation", "Maturation, elongation, division, senescence", "Division, maturation, elongation, senescence"],
      "A meristematic cell divides, and the new cells first enlarge. They then mature into a specialised type, work for some time, and finally age (senescence) and die. A mature cell with a thick wall can no longer elongate.",
      "NCERT 11-13.3: life cycle from germination of the seed to senescence")

    # 14 Breathing and Exchange of Gases
    q("11-14.1", 1, "Air is breathed in through the nose. In which order does it pass through these parts?",
      ["Pharynx, larynx, trachea, bronchi, bronchioles, alveoli", "Larynx, pharynx, trachea, bronchi, bronchioles, alveoli", "Pharynx, trachea, larynx, bronchi, bronchioles, alveoli", "Pharynx, larynx, trachea, bronchioles, bronchi, alveoli"],
      "From the nasal chamber air enters the pharynx, which food also uses. It then passes through the larynx, or sound box, into the trachea. The trachea divides into bronchi, which branch into finer bronchioles that end in alveoli.",
      "NCERT 11-14.1: opens through the larynx region into the trachea")
    q("11-14.1", 2, "At each breath a person takes in 500 mL of air, of which 150 mL stays in the nose, trachea and bronchi. At 12 breaths per minute, how much fresh air reaches the alveoli in a minute?",
      ["4200 mL", "6000 mL", "1800 mL", "7800 mL"],
      "Gases are exchanged only in the alveoli, not in the conducting part. Fresh air reaching the alveoli in one breath is $500-150=350$ mL, and $350\\times12=4200$ mL per minute. The conducting part warms, moistens and cleans the air.",
      num(sum(500 - 150 for _ in range(12)), 4200, 6000, 1800, 7800))
    q("11-14.1", 1, "Match each animal (P to S) with the structure it mainly uses for gas exchange (i to iv).\nP. Flatworm\nQ. Earthworm\nR. Cockroach\nS. Rohu\n(i) Moist cuticle\n(ii) Gills\n(iii) Tracheal tubes\n(iv) Whole body surface, by simple diffusion",
      ["P-(iv), Q-(i), R-(iii), S-(ii)", "P-(i), Q-(iv), R-(iii), S-(ii)", "P-(iv), Q-(iii), R-(i), S-(ii)", "P-(iv), Q-(i), R-(ii), S-(iii)"],
      "A flatworm is so thin that diffusion over the whole surface is enough. An earthworm uses its moist cuticle. Insects such as the cockroach have air tubes that lead right to the tissues, and fishes have gills.",
      "NCERT 11-14.1: use their moist cuticle and insects have a network of tubes")
    q("11-14.2", 3, "A stab wound lets air enter the space between the chest wall and one lung. The diaphragm and rib muscles still work, but this lung hardly fills. Why?",
      ["The lung no longer expands with the chest to draw air in", "The lung muscles are cut, so they cannot pull air in", "The pressure in the lung becomes too low for air to enter", "Oxygen can no longer dissolve in the pleural fluid"],
      "The lungs have no muscles of their own for breathing. They follow the chest wall because the thoracic chamber is air-tight. If air leaks into it, the chest expands but the lung does not, so no low pressure forms in the lung to draw air in.",
      "NCERT 11-14.2: increase in the volume of the thoracic chamber in the dorso-ventral axis. The overall increase in the thoracic volume causes a similar increase in pulmonary volume")
    q("11-14.3", 2, "In the lungs the difference in partial pressure between blood and alveoli is about 64 mm Hg for $\\ce{O2}$ but only 5 mm Hg for $\\ce{CO2}$. Yet the volumes of the two gases exchanged are nearly equal. Why?",
      ["$\\ce{CO2}$ is far more soluble than $\\ce{O2}$", "$\\ce{CO2}$ is moved by active transport", "$\\ce{CO2}$ molecules are lighter than $\\ce{O2}$ molecules", "$\\ce{CO2}$ passes through a thinner membrane"],
      "Diffusion depends on solubility as well as on the pressure difference. $\\ce{CO2}$ is 20 to 25 times more soluble, so much more of it passes for each unit of pressure difference. Both gases cross the same membrane by simple diffusion, and $\\ce{CO2}$ is the heavier molecule.",
      "NCERT 11-14.3: solubility of CO2 is 20-25 times higher than that of O2")
    q("11-14.3", 2, "In a lung infection, a layer of fluid collects inside the alveoli. The patient breathes in the usual volume of air, but the oxygen in the blood falls. What is the main reason?",
      ["The gases must diffuse through a thicker layer", "The partial pressure of $\\ce{O2}$ in the atmosphere has fallen", "The fluid carries away the haemoglobin", "The alveoli now have a larger surface area"],
      "The wall between air and blood is normally much thinner than a millimetre. Extra fluid lengthens the path, so diffusion is slower and less oxygen enters the blood in the short time it spends in the lung capillaries.",
      "NCERT 11-14.3: thickness of the membranes involved in diffusion are also some important factors")
    q("11-14.5", 2, "Which of these would make a resting person breathe faster and deeper most strongly?",
      ["Air with $5\\%$ $\\ce{CO2}$ and normal oxygen", "Air with $18\\%$ oxygen and normal $\\ce{CO2}$", "Air with $25\\%$ oxygen and normal $\\ce{CO2}$", "Normal air with extra water vapour"],
      "The chemosensitive area near the rhythm centre responds strongly to $\\ce{CO2}$ and $\\ce{H+}$. Breathing air rich in $\\ce{CO2}$ raises its level in the blood and drives breathing. Small changes in oxygen have very little effect.",
      "NCERT 11-14.5: role of oxygen in the regulation of respiratory rhythm is quite insignificant")
    q("11-14.5", 2, "The pneumotaxic centre in the pons is damaged, but the rhythm centre in the medulla still works. What change in breathing is expected?",
      ["Longer inspirations and fewer breaths per minute", "Shorter inspirations and more breaths per minute", "No change, because the pons has no role in breathing", "Breathing stops at once"],
      "Signals from the pneumotaxic centre cut inspiration short. Without them each inspiration lasts longer, so there are fewer breaths in a minute. The basic rhythm comes from the medulla, so breathing goes on.",
      "NCERT 11-14.5: can reduce the duration of inspiration and thereby alter the respiratory rate")
    q("11-14.5", 3, "In a patient with untreated diabetes, acids collect in the blood and its pH falls. The patient breathes fast and deeply. How does this help?",
      ["More $\\ce{CO2}$ is removed, so the $\\ce{H+}$ in the blood falls", "More $\\ce{O2}$ enters, which neutralises the acids", "More $\\ce{CO2}$ is kept back, so the $\\ce{H+}$ in the blood falls", "More water is lost, so the acids are diluted"],
      "$\\ce{H+ + HCO3- <=> H2CO3 <=> CO2 + H2O}$. A rise in $\\ce{H+}$ stimulates the chemosensitive area, and breathing increases. As $\\ce{CO2}$ is breathed out, the reaction moves to the right and uses up $\\ce{H+}$, so the pH rises towards normal.",
      "NCERT 11-14.5: is situated adjacent to the rhythm centre which is highly sensitive to CO2 and hydrogen ions")
    q("11-14.6", 1, "On some days a child wheezes and finds it hard to breathe out, but the walls of the alveoli are healthy. The airways are found to be inflamed and narrow. What is the disorder?",
      ["Asthma", "Emphysema", "Fibrosis of the lungs", "Angina"],
      "In asthma the bronchi and bronchioles become inflamed, and air whistles through the narrowed tubes. In emphysema the alveolar walls are damaged. Fibrosis is the growth of fibrous tissue in the lung, and angina is a pain from the heart.",
      "NCERT 11-14.6: Asthma is a difficulty in breathing causing wheezing due to inflammation")
    q("11-14.6", 2, "Many workers at a stone-crushing unit develop stiff, damaged lungs after years of work. What has happened in their lungs, and what would have prevented it?",
      ["Dust caused inflammation and growth of fibrous tissue; masks", "Dust caused an infection by bacteria; antibiotics", "Dust blocked the haemoglobin of the blood; extra iron", "Dust made the alveoli multiply; breathing exercises"],
      "The airways can clear a little dust, but not the large amounts found at such places. Long exposure leads to inflammation and then fibrosis, which makes the lungs stiff. The damage lasts, so prevention with protective masks is important.",
      "NCERT 11-14.6: Long exposure can give rise to inflammation leading to fibrosis")

    # 15 Body Fluids and Circulation
    q("11-15.2", 2, "Compared with blood from the same person, what does the tissue fluid contain?",
      ["Similar ions, but few large proteins or red cells", "Similar red cells, but no mineral ions", "More large proteins and more red cells", "Similar proteins, but no water or glucose"],
      "Water and small dissolved substances pass out of the capillaries. Large proteins and most of the blood cells are held back, so tissue fluid is colourless and has less protein than plasma. Ions pass freely, so their distribution is similar.",
      "NCERT 11-15.2: leaving the larger proteins and most of the formed elements in the blood vessels")
    q("11-15.2", 2, "Some hours after a meal of fried food, the lymph coming from a person's intestine looks milky. Why?",
      ["Digested fats enter the lacteals of the villi", "Digested proteins enter the lacteals of the villi", "Red blood cells burst and enter the lymph", "Glucose turns to starch in the lymph"],
      "Each villus has a small lymph vessel, the lacteal. Fats are taken up by the lacteals as tiny droplets, which make the lymph cloudy. Glucose and amino acids pass into the blood capillaries instead.",
      "NCERT 11-15.2: absorbed through lymph in the lacteals present in the intestinal villi")
    q("11-15.4", 2, "A red blood cell travels from a vein in the leg to an artery in the brain by the shortest route. How many times does it pass through the heart, and does it pass through the lungs?",
      ["Twice, and it passes through the lungs once", "Once, and it does not pass through the lungs", "Once, and it passes through the lungs once", "Twice, and it does not pass through the lungs"],
      "Blood from the leg enters the right side of the heart, goes to the lungs and returns to the left side of the heart, which sends it to the brain. So it crosses the heart twice, once on each side. This is double circulation.",
      "NCERT 11-15.4: passed on to the lungs from where the oxygenated blood is carried by the pulmonary veins into the left atrium")
    q("11-15.4", 2, "Some medicines are largely broken down before they reach the rest of the body if they are swallowed, but not if they are injected into an arm vein. Which feature of the circulation explains this?",
      ["The hepatic portal vein takes blood from the intestine to the liver first", "The coronary system takes blood from the intestine to the heart first", "The pulmonary artery takes blood from the stomach to the lungs first", "The renal artery takes blood from the intestine to the kidneys first"],
      "Substances absorbed in the gut do not go straight into the general circulation. The hepatic portal vein carries them to the liver, whose enzymes can change or destroy them. A medicine injected into an arm vein reaches the heart without passing through the liver first.",
      "NCERT 11-15.4: The hepatic portal vein carries blood from intestine to the liver before it is delivered to the systemic circulation")
    q("11-15.4", 1, "In cross section, one vessel has a thick middle layer of smooth muscle and elastic fibres. A vessel beside it, of similar width, has a thin middle layer. Which vessel is which, and why?",
      ["The first is an artery, which must withstand high pressure", "The first is a vein, which must withstand high pressure", "The first is an artery, which must let gases diffuse out", "The first is a vein, which must push blood by its own beat"],
      "The tunica media is thick in arteries. Blood enters them straight from the heart at high pressure, so the wall must stretch and spring back. Veins carry blood at low pressure and have a thinner middle layer. Gases are exchanged only in capillaries.",
      "NCERT 11-15.4: The tunica media is comparatively thin in the veins")
    q("11-15.5", 2, "In a heart transplant all nerves to the heart are cut, yet the new heart beats regularly. Why?",
      ["Its own nodal tissue starts each beat", "The nerves grow back within minutes", "The brain controls it through the blood vessels", "Its valves open and close and so make it contract"],
      "The human heart is myogenic: the impulse for each beat arises in the SAN, a patch of special muscle. Nerves only change the pace. The valves open and close because of the pressure of the blood; they do not cause the beat.",
      "NCERT 11-15.5: specialised muscles (nodal tissue), hence the heart is called myogenic")
    q("11-15.5", 3, "A person with a transplanted heart, which has no nerve supply, starts to run. The heart rate does rise, but only after a few minutes. What is the most likely cause of the rise?",
      ["Hormones from the adrenal medulla in the blood", "Signals along sympathetic nerves to the SAN", "Signals along parasympathetic nerves to the SAN", "A second pacemaker formed during the operation"],
      "Without nerves, the quick rise caused by sympathetic signals is missing. The adrenal medulla releases its hormones into the blood, and they also raise the heart rate, but this takes longer. Parasympathetic signals would lower the rate.",
      "NCERT 11-15.5: Adrenal medullary hormones can also increase the cardiac output")
    q("11-15.6", 1, "A patient's blood pressure is measured on several days and is about 155/95 mm Hg each time. What does this show?",
      ["Hypertension; 155 is the pressure when the ventricles contract", "Hypertension; 155 is the pressure when the ventricles relax", "Normal pressure; 155 is the pressure when the ventricles contract", "Low pressure; 95 is the pressure when the ventricles contract"],
      "The first figure is the systolic (pumping) pressure and the second the diastolic (resting) pressure. The normal value is about 120/80. Repeated readings of 140/90 or more show hypertension, which can harm the heart, brain and kidneys.",
      "NCERT 11-15.6: 120 mm Hg (millimetres of mercury pressure) is the systolic, or pumping, pressure")
    q("11-15.6", 2, "Fatty deposits have narrowed the coronary arteries of a man. He has chest pain when he climbs stairs, but not when he rests. Why?",
      ["During effort the heart muscle needs more oxygen than the narrow arteries can bring", "During effort the heart muscle needs less oxygen, so blood collects in it", "During rest the coronary arteries become blocked completely", "During effort the blood in the ventricles cannot leave the heart"],
      "The heart muscle gets its oxygen through the coronary arteries. At rest the reduced flow is still enough. During effort the heart works harder, and the narrowed arteries cannot supply enough, which causes the pain called angina.",
      "NCERT 11-15.6: symptom of acute chest pain appears when no enough oxygen is reaching the heart muscle")
    q("11-15.6", 2, "Match each condition (P to R) with what has happened (i to iii).\nP. Heart failure\nQ. Cardiac arrest\nR. Heart attack\n(i) The heart has stopped beating\n(ii) The heart beats but does not pump enough blood for the body's needs\n(iii) Heart muscle is suddenly damaged by a poor blood supply",
      ["P-(ii), Q-(i), R-(iii)", "P-(i), Q-(ii), R-(iii)", "P-(iii), Q-(i), R-(ii)", "P-(i), Q-(iii), R-(ii)"],
      "The three are often confused. In heart failure pumping is too weak, and the lungs become congested. In cardiac arrest the beat stops. In a heart attack part of the muscle is damaged because its blood supply is cut off.",
      "NCERT 11-15.6: arrest (when the heart stops beating) or a heart attack (when the heart")

    # 16 Excretory Products and their Elimination
    q("11-16.1", 2, "A thin slice is cut entirely from the medulla of a human kidney. Which structure will NOT be found in it?",
      ["A glomerulus", "A collecting duct", "A loop of Henle", "The vasa recta"],
      "Malpighian corpuscles (glomerulus with Bowman's capsule) and the convoluted tubules lie in the cortex. The loops of Henle, the vasa recta beside them and the collecting ducts run through the medulla.",
      "NCERT 11-16.1: loop of Henle dips into the medulla")
    q("11-16.1", 1, "A drop of filtrate has just entered Bowman's capsule. Which path does it follow until it leaves the kidney?",
      ["Proximal tubule, loop of Henle, distal tubule, collecting duct, renal pelvis", "Distal tubule, loop of Henle, proximal tubule, collecting duct, renal pelvis", "Proximal tubule, collecting duct, loop of Henle, distal tubule, renal pelvis", "Loop of Henle, proximal tubule, distal tubule, renal pelvis, collecting duct"],
      "The proximal tubule is the part nearest to the capsule and the distal tubule the part farthest along. The distal tubules of many nephrons open into one collecting duct, which leads to the renal pelvis and then the ureter.",
      "NCERT 11-16.1: collecting duct, many of which converge and open into the renal pelvis")
    q("11-16.2", 2, "A patient's urine contains a large amount of albumin, a plasma protein. Which part of the kidney is most likely damaged?",
      ["The filtering layers of the glomerulus", "The cells of the collecting duct", "The descending limb of the loop of Henle", "The wall of the renal pelvis"],
      "Healthy filtration layers let through almost everything in plasma except proteins. Protein in the urine shows that these layers have become leaky. The later parts of the tubule receive the filtrate only after this step.",
      "NCERT 11-16.2: almost all the constituents of the plasma except the proteins pass onto the lumen of the Bowman")
    q("11-16.3", 2, "Filtrate is sampled at three points: P, the start of the descending limb; Q, the bend of a long loop of Henle; R, the top of the ascending limb. Where is it most concentrated, and why?",
      ["At Q, because water leaves the descending limb", "At R, because salt is pumped into the ascending limb", "At P, because the proximal tubule removes only water", "At R, because water leaves the ascending limb"],
      "The descending limb lets water out but hardly any electrolytes, so the filtrate becomes more concentrated down to the bend. The ascending limb does not let water out but allows salts to leave, so the filtrate becomes dilute again by R.",
      "NCERT 11-16.3: Henle is permeable to water but almost impermeable to electrolytes")
    q("11-16.4", 2, "A drug stops the transport of NaCl out of the ascending limb of the loop of Henle. What happens to the urine?",
      ["Its volume rises and it becomes dilute", "Its volume rises and it becomes more concentrated", "Its volume falls and it becomes more concentrated", "Its volume falls and it becomes dilute"],
      "NaCl from the ascending limb makes the medulla concentrated. Without it the gradient is lost, so water is no longer drawn out of the collecting duct. More water stays in the urine, which is plentiful and dilute. Some drugs used to increase urine flow act in this way.",
      "NCERT 11-16.4: gradient is mainly caused by NaCl and urea")
    q("11-16.4", 3, "The vasa recta form a U-shaped loop beside the loop of Henle. Suppose that blood instead entered at the cortex, ran straight down through the medulla and left at its inner end. What would be the main effect?",
      ["Blood would carry salt away and the gradient in the medulla would weaken", "Blood would bring more salt and the gradient in the medulla would increase", "The glomerulus would no longer filter blood", "Glucose would no longer be reabsorbed"],
      "In the U-shaped vessel, blood picks up NaCl on its way down and gives it back on its way up. If it left at the inner end, the salt picked up would be carried away. The gradient would be washed out, and the urine could not be concentrated.",
      "NCERT 11-16.4: vasa recta. NaCl is returned to the interstitium by the ascending portion of vasa recta")
    q("11-16.5", 2, "A large volume of saline is run into a patient's vein, and the atria of the heart are stretched. The heart releases a hormone in response. What does this hormone do?",
      ["It widens blood vessels and lowers the blood pressure", "It narrows blood vessels and raises the blood pressure", "It makes the adrenal cortex release more aldosterone", "It makes the hypothalamus release more ADH"],
      "Extra blood flow to the atria releases atrial natriuretic factor (ANF). It dilates the vessels and lowers the pressure, so it acts as a check on the renin-angiotensin mechanism. More aldosterone or ADH would keep back even more fluid.",
      "NCERT 11-16.5: vessels) and thereby decrease the blood pressure. ANF mechanism")
    q("11-16.6", 2, "The sensory nerves from the wall of the urinary bladder stop working, but the kidneys and the motor nerves are healthy. What is the most likely result?",
      ["The bladder fills, but the person feels no urge to empty it", "The kidneys stop forming urine as the bladder fills", "The bladder contracts all the time and stays empty", "The urine becomes rich in glucose"],
      "Stretch receptors in the bladder wall tell the CNS that it is filling. If these signals do not arrive, the reflex is not started and no urge is felt, so the bladder becomes overfull. Urine formation in the kidneys does not depend on this reflex.",
      "NCERT 11-16.6: initiated by the stretching of the urinary bladder as it gets filled with urine")
    q("11-16.6", 1, "Which two actions take place together when urine is passed?",
      ["The bladder muscle contracts and the urethral sphincter relaxes", "The bladder muscle relaxes and the urethral sphincter contracts", "Both the bladder muscle and the urethral sphincter contract", "Both the bladder muscle and the urethral sphincter relax"],
      "Motor messages from the CNS make the smooth muscle of the bladder contract, which pushes the urine out. At the same time the sphincter guarding the urethra must relax to open the way. While the bladder is filling, the opposite holds.",
      "NCERT 11-16.6: simultaneous relaxation of the urethral sphincter causing the release of urine")
    q("11-16.7", 2, "Both kidneys of a patient have stopped working. Which waste product is still removed from the body at nearly the normal rate?",
      ["$\\ce{CO2}$", "Urea", "Creatinine", "Extra $\\ce{K+}$"],
      "The lungs remove about 200 mL of $\\ce{CO2}$ every minute and do not depend on the kidneys. Urea, creatinine and extra potassium ions leave mainly in the urine, so they collect in the blood.",
      "NCERT 11-16.7: Our lungs remove large amounts of CO2")
    q("11-16.7", 2, "A stone blocks the bile duct. The patient's skin turns yellow and the faeces become pale. What explains both changes?",
      ["Bilirubin cannot leave the liver in bile, so it collects in the blood", "Bilirubin is lost in the bile faster than it is made", "Urea cannot leave the liver in bile, so it collects in the skin", "Sebum cannot leave the skin, so it turns yellow"],
      "The liver excretes bilirubin, a yellow product of haemoglobin breakdown, in bile, and it then passes out with the faeces. With the duct blocked, less of it reaches the intestine, so the faeces are pale, and its level in the blood rises. Urea leaves by the kidneys.",
      "NCERT 11-16.7: substances like bilirubin")
    q("11-16.7", 1, "Sweat contains NaCl, a little urea and lactic acid. What is the main function of sweating?",
      ["To cool the surface of the body", "To remove most of the urea made by the body", "To make a waxy, oily cover for the skin", "To raise the amount of salt in the blood"],
      "When sweat evaporates, it takes heat from the skin. The small amounts of waste it removes are only a side benefit; most urea leaves in the urine. The oily cover of the skin comes from sebaceous glands.",
      "NCERT 11-16.7: primary function of sweat is to facilitate a cooling effect on the body surface")
    q("11-16.8", 2, "In an artificial kidney, blood flows through a tube of porous cellophane placed in a dialysing fluid. How should this fluid compare with normal plasma?",
      ["Same glucose and salts, but no urea", "Same urea, but no glucose or salts", "Pure water with no dissolved substances", "Same glucose, salts and urea"],
      "Substances cross the cellophane by diffusion, from high to low concentration. With no urea in the fluid, urea leaves the blood. Equal glucose and salts on both sides means that these useful substances are not lost. In pure water they would be lost too.",
      "NCERT 11-16.8: nitrogenous wastes are absent in the dialysing fluid, these substances freely move out")
    q("11-16.8", 2, "During haemodialysis, heparin is added to the blood before it enters the machine, and anti-heparin before it returns to the body. Why are both needed?",
      ["Heparin stops clotting in the tubes, and anti-heparin allows normal clotting again in the body", "Heparin breaks down urea in the tubes, and anti-heparin removes the products", "Heparin starts clotting in the tubes, and anti-heparin dissolves the clots", "Heparin kills germs in the tubes, and anti-heparin restores the white blood cells"],
      "Blood tends to clot when it touches a foreign surface, which would block the machine; heparin is an anticoagulant and prevents this. If it stayed active in the body, the patient could bleed dangerously from a small wound, so its effect is cancelled.",
      "NCERT 11-16.8: blood is pumped back to the body through a vein after adding anti-heparin to it")
    q("11-16.8", 1, "Match each term (P to R) with its meaning (i to iii).\nP. Uremia\nQ. Renal calculi\nR. Glomerulonephritis\n(i) Inflammation of the filtering tufts of the kidney\n(ii) Build-up of urea in the blood\n(iii) Hard masses of crystallised salts in the kidney",
      ["P-(ii), Q-(iii), R-(i)", "P-(iii), Q-(ii), R-(i)", "P-(ii), Q-(i), R-(iii)", "P-(i), Q-(iii), R-(ii)"],
      "The names help: '-emia' refers to blood, a calculus is a stone, and '-itis' means inflammation. Kidney stones are often made of oxalates. Uremia is the result when failing kidneys no longer remove urea.",
      "NCERT 11-16.8: Inflammation of glomeruli of kidney")

    # 17 Locomotion and Movement
    q("11-17.1", 2, "Cigarette smoke stops the cilia lining the trachea from beating. Which result follows most directly?",
      ["Dust and mucus collect in the airways", "Air cannot be drawn into the lungs", "Oxygen cannot bind to haemoglobin", "The larynx can no longer make sound"],
      "The cilia beat together and carry mucus with trapped dust up and out of the airways. If they stop, the mucus stays, which leads to coughing and infections. Drawing in air is the work of the diaphragm and rib muscles.",
      "NCERT 11-17.1: help us in removing dust particles and some of the foreign substances inhaled")
    q("11-17.1", 2, "White blood cells squeeze out of capillaries and creep towards bacteria in a wound. Which type of movement is this?",
      ["Amoeboid, by pseudopodia formed as protoplasm streams", "Ciliary, by the beating of many short hairs", "Muscular, by the contraction of muscle fibres", "Flagellar, by the lashing of a long tail"],
      "Leucocytes and macrophages change shape and put out pseudopodia, just as Amoeba does. Microfilaments of the cytoskeleton take part. These cells have neither cilia nor flagella, and they are single cells, not muscle fibres.",
      "NCERT 11-17.1: effected by pseudopodia formed by the streaming of protoplasm")
    q("11-17.1", 1, "All locomotion is movement, but not all movement is locomotion. Which of these is movement without locomotion?",
      ["Chewing of food by a sitting cow", "Swimming of a Paramoecium", "Flight of a bat from a cave", "Crawling of an earthworm"],
      "Locomotion means movement that changes the place of the whole animal. A sitting cow moves its jaws but stays where it is. The other three animals all travel from one place to another.",
      "NCERT 11-17.1: movements but all movements are not locomotions")
    q("11-17.3", 2, "Each human limb has 30 bones. The pectoral girdle has 2 clavicles and 2 scapulae, and the pelvic girdle has 2 coxal bones. How many bones are there in the appendicular skeleton?",
      ["126", "120", "66", "206"],
      "The appendicular skeleton consists of the limbs and their girdles: $4\\times30+4+2=126$. The whole skeleton has 206 bones, so the other 80 belong to the axial skeleton: skull, vertebral column, sternum and ribs.",
      num(206 - (22 + 1 + 6 + 26 + 1 + 24), 126, 120, 66, 206))
    q("11-17.3", 2, "Which bone fits into which cavity at the shoulder and at the hip?",
      ["Humerus in the glenoid cavity; femur in the acetabulum", "Humerus in the acetabulum; femur in the glenoid cavity", "Clavicle in the glenoid cavity; tibia in the acetabulum", "Radius in the glenoid cavity; femur in the acetabulum"],
      "The glenoid cavity is a hollow in the scapula, and the head of the humerus fits into it. The acetabulum is a deep cup formed where the ilium, ischium and pubis meet, and the head of the femur fits into it.",
      "NCERT 11-17.3: depression called the glenoid cavity which articulates with the head of the humerus")
    q("11-17.4", 2, "Match each place (P to S) with its type of synovial joint (i to iv).\nP. Shoulder\nQ. Knee\nR. Between the carpals of the wrist\nS. Between carpal and metacarpal of the thumb\n(i) Hinge\n(ii) Saddle\n(iii) Ball and socket\n(iv) Gliding",
      ["P-(iii), Q-(i), R-(iv), S-(ii)", "P-(i), Q-(iii), R-(iv), S-(ii)", "P-(iii), Q-(i), R-(ii), S-(iv)", "P-(iv), Q-(ii), R-(i), S-(iii)"],
      "The shoulder moves in almost every direction, as a ball in a socket. The knee bends mainly in one plane, like a door hinge. The small wrist bones glide over one another. The saddle joint lets the thumb move across the palm.",
      "NCERT 11-17.4: joint (between the carpals) and saddle joint (between carpal and metacarpal")
    q("11-17.4", 2, "The flat bones of an adult's skull do not move against one another, but the thigh bone moves freely at the hip. Which difference in the joints explains this?",
      ["Skull bones are joined by dense fibrous tissue; the hip has a fluid-filled cavity", "Skull bones are joined by a fluid-filled cavity; the hip has dense fibrous tissue", "Skull bones are joined by pads of cartilage; the hip has sutures", "Skull bones have no joints; the hip bones are fused to the thigh bone"],
      "Fibrous joints, such as the sutures of the skull, hold the bones firmly and allow no movement, which protects the brain. The hip is a synovial joint: fluid between the surfaces reduces friction and allows free movement.",
      "NCERT 11-17.4: with the help of dense fibrous connective tissues in the form of sutures")
    q("11-17.5", 2, "A patient has rapid, painful muscle spasms. An injection of a calcium salt stops them. Which disorder did the patient have?",
      ["Tetany", "Muscular dystrophy", "Myasthenia gravis", "Gout"],
      "Low calcium in the body fluid makes nerves and muscles fire too easily, which causes the spasms of tetany. Raising the calcium level cures it. Muscular dystrophy and myasthenia gravis weaken the muscles, and gout affects the joints.",
      "NCERT 11-17.5: Rapid spasms (wild contractions) in muscle due to low")
    q("11-17.5", 2, "A boy's leg muscles become weaker year after year as the muscle fibres break down. His nerves are healthy, and an uncle had the same disease. What is the most likely disorder?",
      ["Muscular dystrophy", "Osteoporosis", "Tetany", "Arthritis"],
      "Slow, continuing breakdown of skeletal muscle that runs in a family fits muscular dystrophy, which is mostly genetic. Osteoporosis is a loss of bone mass in older people, tetany causes sudden spasms, and arthritis is inflammation of joints.",
      "NCERT 11-17.5: Progressive degeneration of skeletal muscle mostly due to genetic disorder")

    # 18 Neural Control and Coordination
    q("11-18.1", 2, "If one tentacle of a Hydra is touched, the whole body may shrink. Which feature of its neural system fits this?",
      ["A network of neurons without a brain", "A brain that sends signals to each tentacle", "A spinal cord with many pairs of nerves", "A chain of ganglia, one in each segment"],
      "Hydra has a simple net of connected neurons spread through its body, so a signal started at one point can spread in all directions. A brain and ganglia are found in better organised animals such as insects, and a spinal cord only in vertebrates.",
      "NCERT 11-18.1: in Hydra it is composed of a network of neurons")
    q("11-18.1", 2, "A cockroach that has lost its head can still move its legs for some time. Which feature of the neural system of insects best explains this?",
      ["Ganglia in the body can control nearby parts", "The brain of an insect lies in its abdomen", "The legs of an insect work without neurons", "Hormones alone make the legs move"],
      "Insects have a brain and also a number of ganglia, which are groups of neurons in different parts of the body. The ganglia in the thorax can produce leg movements without the brain. In vertebrates control is centred more in the brain.",
      "NCERT 11-18.1: insects, where a brain is present along with a number of ganglia and neural tissues")
    q("11-18.1", 1, "You jerk your hand away from a hot pan in a fraction of a second, but you grow taller over years. Which systems mainly coordinate these two processes?",
      ["Neural system for the hand; endocrine system for growth", "Endocrine system for the hand; neural system for growth", "Neural system for both", "Endocrine system for both"],
      "Neurons give fast, point-to-point signals that act at once and do not last. Hormones travel in the blood and act more slowly but for longer, which suits growth. The two systems work together to coordinate the body.",
      "NCERT 11-18.1: neural system provides an organised network of point-to-point connections for a quick coordination")
    q("11-18.2", 2, "After an injury a person can move one hand normally but feels nothing when it is pricked. Which nerve fibres from the hand are damaged?",
      ["Afferent fibres", "Efferent fibres", "Autonomic motor fibres", "Both afferent and efferent fibres"],
      "Afferent fibres carry impulses from the skin to the CNS, so without them nothing is felt. The hand still moves, so the efferent fibres, which carry orders from the CNS to the muscles, are working.",
      "NCERT 11-18.2: afferent nerve fibres transmit impulses from tissues/organs to the CNS")
    q("11-18.2", 2, "Your foot touches a sharp stone and is pulled back at once. In which order do the impulses pass through these parts?",
      ["Receptor in the skin, afferent fibre, spinal cord, efferent fibre, leg muscle", "Receptor in the skin, efferent fibre, spinal cord, afferent fibre, leg muscle", "Spinal cord, afferent fibre, receptor in the skin, efferent fibre, leg muscle", "Receptor in the skin, afferent fibre, efferent fibre, spinal cord, leg muscle"],
      "The receptor starts the impulse, and afferent fibres carry it to the CNS. In a quick reflex the spinal cord processes it. Efferent fibres then carry the order to the muscle. The brain is informed too, but the foot moves before the pain is felt.",
      "NCERT 11-18.2: the efferent fibres transmit regulatory impulses from the CNS to the concerned peripheral tissues/organs")

    # 19 Chemical Coordination and Integration
    q("11-19.1", 1, "Why is the thyroid called an endocrine gland, but a sweat gland is not?",
      ["The thyroid has no duct and releases its product into the blood", "The thyroid has a duct that opens into the trachea", "The thyroid makes its product only when we are ill", "The thyroid is larger than any sweat gland"],
      "Endocrine glands are ductless: their hormones pass straight into the blood, which carries them to the target. A sweat gland is exocrine: it has a duct through which sweat reaches the skin.",
      "NCERT 11-19.1: called ductless glands")
    q("11-19.1", 2, "Some cells in a tissue release tiny amounts of a chemical that changes the behaviour of neighbouring cells. No gland is involved, and the chemical does not travel in the blood. Is it a hormone?",
      ["Yes by the present definition, but not by the classical one", "Yes by the classical definition, but not by the present one", "Yes by both definitions", "No by both definitions"],
      "By the classical definition a hormone comes from an endocrine gland and travels in the blood to a distant organ. By the present one it is any non-nutrient chemical made in trace amounts that acts as a messenger between cells. This chemical fits only the second.",
      "NCERT 11-19.1: act as intercellular messengers and are produced in trace amounts")
    q("11-19.1", 2, "Glucose and insulin both travel in the blood and both affect cells of the body. Why is only insulin called a hormone?",
      ["Insulin is a messenger present in traces; glucose is a nutrient used in bulk", "Insulin is a small molecule; glucose is a large protein", "Insulin is made by the body; glucose can never be made by the body", "Insulin enters every cell; glucose stays in the blood"],
      "Hormones are non-nutrient chemicals that carry signals in very small amounts. Glucose is a fuel, used in large amounts. The liver does release glucose made in the body, so that is not the difference. Insulin is a protein that acts from outside the cell.",
      "NCERT 11-19.1: Hormones are non-nutrient chemicals")
    q("11-19.3", 2, "Acid food from the stomach enters the small intestine of an animal whose nerves to the pancreas have been cut. The pancreas still pours out a fluid rich in bicarbonate. What carries the signal?",
      ["Secretin, carried by the blood", "Gastrin, carried by the bile duct", "Insulin, carried by the blood", "Erythropoietin, carried by the lymph"],
      "With no nerves the signal must be chemical. Cells in the wall of the intestine release secretin into the blood, and it makes the exocrine pancreas give out water and bicarbonate ions, which neutralise the acid. Gastrin acts on the glands of the stomach.",
      "NCERT 11-19.3: Secretin acts on the exocrine pancreas and stimulates secretion of water and bicarbonate ions")
    q("11-19.3", 2, "After a fatty meal the gall bladder contracts and the pancreas releases its enzymes. A person cannot make the peptide hormone that causes both. Which hormone is missing, and what is the main effect?",
      ["Cholecystokinin; fats are poorly digested", "Gastrin; fats are poorly digested", "Cholecystokinin; the stomach makes no acid", "Atrial natriuretic factor; the blood pressure falls"],
      "Cholecystokinin (CCK) acts on both the pancreas and the gall bladder. Without it, less bile and fewer pancreatic enzymes, such as lipase, reach the food, so fats are digested poorly. Acid secretion in the stomach is stimulated by gastrin.",
      "NCERT 11-19.3: pancreas and gall bladder and stimulates the secretion of pancreatic enzymes and bile juice")
    q("11-19.4", 1, "Thyroid stimulating hormone is carried by the blood to every organ, but it acts mainly on the thyroid. Why?",
      ["Thyroid cells have receptors that fit this hormone", "The blood flows only once through other organs", "Other organs destroy the hormone as it arrives", "The thyroid is nearest to the pituitary"],
      "A hormone acts only on cells that have its specific receptor. Cells without the receptor are bathed in the same blood but do not respond. Distance does not matter, since blood reaches the whole body within about a minute.",
      "NCERT 11-19.4: proteins called hormone receptors located in the target tissues only")
    q("11-19.4", 3, "Cells are treated with a substance that blocks the making of mRNA. Hormone X no longer has its effect on them, but hormone Y still acts within seconds. What could X and Y be?",
      ["X: cortisol, Y: epinephrine", "X: epinephrine, Y: cortisol", "X: glucagon, Y: testosterone", "X: epinephrine, Y: glucagon"],
      "Steroids such as cortisol and testosterone join intracellular receptors and act mostly by regulating gene expression, which needs new mRNA. Epinephrine and glucagon bind to membrane receptors and act quickly through second messengers on enzymes already in the cell.",
      "NCERT 11-19.4: hormones, iodothyronines, etc.) mostly regulate gene expression")
