"""More Biology questions, Class 12: at least 3 for every topic. Rules: tools/question_bank.py."""
from fractions import Fraction as F
from itertools import product
from math import isclose

from question_bank import num, only

CODE = {"".join(c): a for c, a in zip(product("UCAG", repeat=3),
        "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG")}


def selfed(generations, start=(F(0), F(1), F(0))):
    """Fractions (TT, Tt, tt) after selfing every plant for some generations."""
    a, h, b = start
    for _ in range(generations):
        a, h, b = a + h / 4, h / 2, b + h / 4
    return a, h, b


def add(q):
    reproduction(q)
    genetics(q)
    molecular(q)
    evolution(q)
    health_and_microbes(q)
    biotechnology(q)
    ecology(q)


def reproduction(q):
    # 1 Sexual Reproduction in Flowering Plants
    q("12-01.1", 1, "From a bisexual flower bud one whorl is removed. When the flower opens, suitable pollen is available from other plants and is dusted by hand where possible. The loss of which whorl makes seed formation impossible?",
      ["Gynoecium", "Androecium", "Corolla", "Calyx"],
      "Seeds develop from ovules, and the ovules lie in the ovary of the gynoecium. Without the androecium the flower makes no pollen of its own, but pollen from another plant can take its place. Sepals and petals protect and attract; they do not form gametes.",
      "NCERT 12-01.2: the female reproductive organ")
    q("12-01.1", 2, "In which parts of a flower do the male and the female gametophytes develop?",
      ["Male in the anther, female in the ovule", "Male in the filament, female in the style", "Male in the anther, female in the stigma", "Male in the pollen tube, female in the thalamus"],
      "The pollen grain is the male gametophyte and forms inside the anther. The embryo sac is the female gametophyte and forms inside the ovule. The filament and the style only hold up the anther and the stigma, and the stigma only receives pollen.",
      "NCERT 12-01.2: nucellus is the embryo sac or female gametophyte")
    q("12-01.1", 2, "A gardener always multiplies a rose by cuttings and removes every flower bud. A friend lets the same rose flower and grows new plants from its seeds, after pollen has come from other roses. What does the friend get that the gardener does not?",
      ["Plants with new combinations of characters", "Plants exactly like the parent", "Plants with double the number of chromosomes", "Plants that can no longer flower"],
      "Flowers are the site of sexual reproduction. Meiosis and the fusion of gametes from two plants give new combinations of genes, so the seedlings differ. Cuttings are pieces of one plant and are genetically identical to it. The chromosome number stays the same in both ways.",
      "NCERT 12-01.4: products of sexual reproduction, they generate new genetic combinations")
    q("12-01.3", 2, "How many haploid nuclei in all are used up when double fertilisation is completed in one typical embryo sac?",
      ["5", "3", "4", "2"],
      "One male gamete fuses with the egg: 2 haploid nuclei. The other fuses with two polar nuclei: 3 haploid nuclei. The total is 5. The answer 3 counts only triple fusion, and 4 forgets that there are two polar nuclei.",
      num(sum({"egg": 1, "polar nuclei": 2, "male gametes": 2}.values()), 5, 3, 4, 2))
    # polar nuclei and egg come from one megaspore, both male gametes from one microspore
    kinds = {(2 * m + p, m + p) for m in (0, 1) for p in (0, 1)}  # number of A alleles in endosperm, embryo
    q("12-01.3", 3, "A plant of genotype Aa is self-pollinated. The endosperm of one of its seeds is AAa. What is the genotype of the embryo in this seed? (The embryo sac is of the usual type, formed from one megaspore.)",
      ["Aa", "AA", "aa", "AA or Aa, with equal chances"],
      "All nuclei of an embryo sac come from one megaspore by mitosis, so the egg and both polar nuclei carry the same allele. In AAa the two equal alleles, A and A, are from the polar nuclei, so the egg is A. The male gamete gave a. The second male gamete, its sister, is also a, so the embryo is Aa.",
      only(*({e for n, e in kinds if n == 2} == o for o in [{1}, {2}, {0}, {1, 2}])))
    q("12-01.4", 2, "A plant has $2n=24$. How many chromosomes are expected in a cell of (i) its seed coat, (ii) the endosperm and (iii) the radicle of the embryo?",
      ["(i) 24, (ii) 36, (iii) 24", "(i) 12, (ii) 24, (iii) 24", "(i) 36, (ii) 36, (iii) 24", "(i) 24, (ii) 24, (iii) 12"],
      "The seed coat develops from the integuments, which are diploid tissue of the mother plant: 24. The endosperm starts from the fusion of three haploid nuclei: $3\\times12=36$. The radicle is part of the embryo, which grows from the zygote: 24.",
      only(*(o == tuple(24 // 2 * sets for sets in (2, 3, 2)) for o in [(24, 36, 24), (12, 24, 24), (36, 36, 24), (24, 24, 12)])))
    q("12-01.4", 2, "A mature pea seed has no endosperm, while a mature castor seed has plenty of it. What happened to the endosperm of the pea?",
      ["The embryo used it up while the seed was ripening", "It never formed, as the pea has no triple fusion", "It hardened to form the seed coat", "It is used up only after the seed is sown"],
      "Endosperm forms in both plants after triple fusion and feeds the embryo. In pea, beans and groundnut the embryo uses all of it before the seed is ripe, so these seeds are non-albuminous and have thick cotyledons full of food. In castor some endosperm persists and is used during germination. The seed coat comes from the integuments.",
      "NCERT 12-01.4: endosperm may either be completely consumed by the")
    q("12-01.5", 2, "A farmer has to buy fresh seeds of a high-yielding hybrid every year, because the crop grown from its own seeds is uneven. Why would an apomictic form of this hybrid solve the problem?",
      ["Its seeds form without meiosis, so the characters do not segregate", "Its flowers accept pollen only from the original parent varieties", "It produces fruits without seeds, so all its plants are equal", "Its genes become homozygous in the first generation of seeds"],
      "In a normal hybrid, meiosis separates the alleles, and the next generation shows many combinations. Apomictic seeds have embryos made from the mother's own cells without reduction division, so every plant is a copy of the hybrid. The hybrid stays heterozygous; it is not made homozygous.",
      "NCERT 12-01.5: made into apomicts, there is no segregation of characters in the hybrid")
    q("12-01.5", 2, "In a banana the fruit develops though no ovule is fertilised. In some grasses seeds with living embryos develop though no egg is fertilised. What are these two processes called?",
      ["Banana: parthenocarpy; grass: apomixis", "Banana: apomixis; grass: parthenocarpy", "Banana: parthenocarpy; grass: polyembryony", "Banana: polyembryony; grass: apomixis"],
      "Parthenocarpy is the formation of a fruit without fertilisation; such fruits have no seeds. Apomixis is the formation of seeds without fertilisation. Polyembryony means more than one embryo in a seed, whatever their origin.",
      "NCERT 12-01.5: special mechanism, to produce seeds without fertilisation, called apomixis")

    # 2 Human Reproduction
    q("12-02.1", 2, "In a boy both testes remained inside the abdomen and were not treated. As an adult he has a normal level of testosterone but almost no sperms. What is the most likely reason?",
      ["The abdomen is too warm for sperm formation", "The abdomen has no blood supply for the testes", "Sperms are formed but cannot swim up to the urethra", "The pituitary cannot act on organs in the abdomen"],
      "Spermatogenesis needs a temperature about 2 to 2.5 $^\\circ$C below that of the body, and the scrotum provides it. Leydig cells can still make testosterone in the warm abdomen. The normal testosterone also shows that blood and pituitary hormones do reach the testes.",
      "NCERT 12-02.1: the normal internal body temperature) necessary for spermatogenesis")
    q("12-02.1", 2, "Through which parts does a sperm pass, in the right order, after it leaves the seminiferous tubule?",
      ["Rete testis, vasa efferentia, epididymis, vas deferens", "Vasa efferentia, rete testis, vas deferens, epididymis", "Epididymis, rete testis, vasa efferentia, vas deferens", "Rete testis, epididymis, vasa efferentia, vas deferens"],
      "The tubules open into the rete testis, from which the vasa efferentia leave the testis and enter the epididymis on its surface. The vas deferens then carries the sperms up into the abdomen, and it joins the urethra through the ejaculatory duct.",
      "NCERT 12-02.1: the testis open into the vasa efferentia through rete testis. The vasa efferentia")
    q("12-02.1", 2, "A poison destroys only the Sertoli cells of an animal's testes. Which effect is expected first?",
      ["Germ cells lose their nourishment", "Secretion of androgens stops completely", "Seminal plasma has no fructose", "Sperms already in the vas deferens cannot leave"],
      "Sertoli cells line the seminiferous tubules and nourish the germ cells, so sperm formation fails. Androgens come from Leydig cells, which lie between the tubules. Fructose is added by accessory glands such as the seminal vesicles.",
      "NCERT 12-02.1: Sertoli cells provide nutrition to the")
    q("12-02.2", 2, "Two drugs act on the uterus. Drug P stops its smooth muscle from contracting. Drug Q stops the monthly growth of its inner lining. Which layers do they act on?",
      ["P on the myometrium, Q on the endometrium", "P on the endometrium, Q on the myometrium", "P on the perimetrium, Q on the endometrium", "P on the myometrium, Q on the perimetrium"],
      "The wall of the uterus has three layers. The middle myometrium is thick smooth muscle and contracts strongly at birth. The inner endometrium is glandular and changes during each menstrual cycle. The perimetrium is only a thin outer covering.",
      "NCERT 12-02.2: menstrual cycle while the myometrium exhibits strong contraction during")
    q("12-02.2", 2, "An ovum released from the ovary is not fertilised and moves down to the uterus. Through which parts of the fallopian tube does it pass, in order?",
      ["Infundibulum, ampulla, isthmus", "Isthmus, ampulla, infundibulum", "Ampulla, infundibulum, isthmus", "Infundibulum, isthmus, ampulla"],
      "The funnel-shaped infundibulum lies next to the ovary and collects the ovum with its fimbriae. It leads to the wide ampulla, where a sperm could have met the ovum. The narrow isthmus joins the uterus.",
      "NCERT 12-02.2: The last part of the oviduct, isthmus has")
    q("12-02.3", 2, "In a man the pituitary makes no LH, but it still makes FSH. Which cells of his testes will directly lack their stimulus, and what will fall as a result?",
      ["Leydig cells; secretion of androgens", "Sertoli cells; secretion of androgens", "Leydig cells; secretion of GnRH", "Spermatogonia; secretion of LH"],
      "LH acts on the Leydig cells, which make androgens. Androgens then stimulate spermatogenesis, so sperm formation will suffer too. FSH acts on the Sertoli cells. GnRH is made by the hypothalamus, not by the testes.",
      "NCERT 12-02.3: FSH). LH acts at the Leydig cells and stimulates synthesis and")
    q("12-02.4", 2, "In a woman the follicles grow and estrogen rises normally, but the mid-cycle surge of LH does not occur. What happens in this cycle?",
      ["No ovum is released from the follicle", "The ovum is released but has 46 chromosomes", "Two ova are released, one from each ovary", "The corpus luteum forms earlier than usual"],
      "The LH surge near the middle of the cycle makes the Graafian follicle rupture. Without it there is no ovulation. The corpus luteum forms from the ruptured follicle, so it does not form either.",
      "NCERT 12-02.4: its maximum level during the mid-cycle called LH surge induces rupture")
    q("12-02.4", 2, "A blood test of a woman with a regular 28-day cycle, who is not pregnant, shows high progesterone and low LH and FSH. The endometrium is thick. On which day of the cycle was the sample most likely taken?",
      ["Day 21", "Day 2", "Day 8", "Day 14"],
      "High progesterone comes from the corpus luteum, which is present only after ovulation (about day 14), so this is the luteal phase. On day 2 the endometrium is being shed. On day 8 follicles are growing and progesterone is low. On day 14 LH and FSH are at their peak.",
      "NCERT 12-02.4: luteum (Figure 2.9). The corpus luteum secretes large amounts of")
    q("12-02.5", 2, "A human zygote completes four rounds of cleavage. How many blastomeres are there, and how many chromosomes does each have?",
      ["16 cells with 46 chromosomes each", "16 cells with 23 chromosomes each", "8 cells with 46 chromosomes each", "4 cells with 46 chromosomes each"],
      "Cleavage is mitosis, so each round doubles the number of cells and keeps the number of chromosomes: $2^4=16$ cells with 46 chromosomes. An embryo of 8 to 16 blastomeres is called a morula. A cell with 23 chromosomes would need meiosis.",
      only(*(o == (len(list(product("ab", repeat=4))), 23 + 23) for o in [(16, 46), (16, 23), (8, 46), (4, 46)])))
    q("12-02.6", 2, "Which substances move across the placenta mainly from the foetus to the mother?",
      ["Carbon dioxide and urea", "Oxygen and glucose", "Oxygen and carbon dioxide", "Glucose and urea"],
      "The foetus uses oxygen and nutrients such as glucose from the mother's blood. It gives back carbon dioxide and its waste, such as urea, which the mother's lungs and kidneys remove. The chorionic villi provide a large surface for this exchange.",
      "NCERT 12-02.6: embryo and also removal of carbon dioxide and excretory/waste materials")
    q("12-02.6", 2, "In which order do these events of human development normally take place?\n(i) Limbs and digits develop\n(ii) The heart is formed\n(iii) Eyelids separate and eyelashes form\n(iv) Hair appears on the head and first movements are felt",
      ["(ii), (i), (iv), (iii)", "(i), (ii), (iii), (iv)", "(ii), (iv), (i), (iii)", "(i), (iv), (ii), (iii)"],
      "The heart is formed after about one month, because the growing embryo soon needs a circulation. Limbs and digits develop by the end of the second month. First movements and hair on the head are usually seen in the fifth month, and the eyelids separate by about 24 weeks.",
      "NCERT 12-02.6: the head are usually observed during the fifth month. By the end of about")
    q("12-02.7", 2, "Why do doctors advise that a baby be given the first milk, colostrum, in the days after birth?",
      ["It contains antibodies that protect the baby at once", "It contains antigens that act like a vaccine", "It contains oxytocin that makes the baby grow", "It contains red blood cells that prevent anaemia"],
      "Colostrum has many antibodies made by the mother. They protect the new-born, whose own immune system is still weak. This is passive immunity, because the baby receives the antibodies ready-made. A vaccine, in contrast, contains antigens.",
      "NCERT 12-02.7: colostrum which contains several antibodies absolutely essential to")
    q("12-02.7", 2, "What is the correct sequence of events at the start of childbirth?\n(i) The mother's pituitary releases oxytocin\n(ii) The fully developed foetus and the placenta send signals\n(iii) The uterus contracts strongly\n(iv) The uterus contracts mildly",
      ["(ii), (iv), (i), (iii)", "(i), (iv), (iii), (ii)", "(iv), (ii), (iii), (i)", "(ii), (i), (iii), (iv)"],
      "Signals come first from the foetus and the placenta and cause mild contractions, the foetal ejection reflex. These trigger the release of oxytocin from the mother's pituitary, and oxytocin makes the contractions stronger.",
      "NCERT 12-02.7: parturition originate from the fully developed foetus and the placenta")

    # 3 Reproductive Health
    q("12-03.1", 2, "Why is the use of amniocentesis to find the sex of a foetus banned by law in India, though the technique itself is useful?",
      ["It was misused to abort female foetuses", "It cannot show the sex chromosomes of the foetus", "It changes the sex of the foetus", "It is needed only when the mother is healthy"],
      "Amniocentesis examines fetal cells from the amniotic fluid and helps to find certain genetic disorders. The same cells show the sex chromosomes, and people used this to end pregnancies with female foetuses. So the ban is on sex determination, not on the detection of disorders.",
      "NCERT 12-03.1: sex-determination to legally check increasing menace of female foeticides")
    q("12-03.1", 2, "Data for a region are compared after ten years of a reproductive health programme. Which set of changes shows that reproductive health has improved?",
      ["Maternal deaths fell, and more births took place with medical help", "Maternal deaths fell, and more STIs were left untreated", "Infant deaths rose, and families became larger", "Infant deaths rose, and fewer mothers received care after childbirth"],
      "Signs of better reproductive health are fewer deaths of mothers and infants, more births with medical help, better care after birth, and early detection and cure of STIs. Every other choice contains at least one change for the worse.",
      "NCERT 12-03.1: assisted deliveries and better post-natal care leading to decreased maternal")
    q("12-03.3", 2, "In a year 48 million medical terminations of pregnancy are carried out in the world, and they are one-fifth of all pregnancies conceived in that year. How many of the pregnancies were not ended in this way?",
      ["192 million", "240 million", "9.6 million", "38.4 million"],
      "If 48 million is one-fifth, all conceived pregnancies are $48\\times5=240$ million. The rest are $240-48=192$ million, or four-fifths. The value 9.6 comes from dividing by 5 instead of multiplying.",
      num(48 * F(4, 5) / F(1, 5), 192, 240, F(96, 10), F(384, 10)))
    q("12-03.3", 1, "During which part of pregnancy is a medical termination considered relatively safe for the woman?",
      ["The first 12 weeks", "Weeks 13 to 24", "Weeks 25 to 36", "The last month"],
      "Termination is relatively safe in the first trimester, that is, up to 12 weeks. In the second trimester the foetus and the placenta are larger, and the risk to the woman is much higher.",
      "NCERT 12-03.3: during the first trimester, i.e., upto")
    q("12-03.3", 2, "Which situation is an accepted medical reason for the termination of a pregnancy under Indian law?",
      ["Continuing it would put the life of the woman in danger", "Tests show that the foetus is female", "The family would prefer a child of the other sex", "An untrained person offers to do it at low cost"],
      "The law allows termination when continuing the pregnancy involves a risk to the woman's life or grave injury to her health, or when the child would be seriously handicapped. Choosing the sex of a child is not a legal reason. The operation must be done by qualified doctors, because it can be fatal in untrained hands.",
      "NCERT 12-03.3: cases where continuation of the pregnancy could be harmful or")
    q("12-03.4", 2, "Which method of birth control also lowers the risk of getting a sexually transmitted infection?",
      ["Condom", "Oral pill", "Copper-T", "Tubectomy"],
      "A condom is a barrier: it keeps semen and body fluids from passing from one partner to the other, so it stops many microbes as well as sperms. The other three methods prevent pregnancy but do not stop contact with infected fluids.",
      "NCERT 12-03.2: protecting the user from contracting STIs and AIDS. Both")
    q("12-03.4", 2, "Two persons who use the same unsterilised injection needle, but have no sexual contact, can pass on some infections that are counted as STIs. Which pair of infections can spread in this way?",
      ["Hepatitis-B and HIV infection", "Genital warts and gonorrhoea", "Trichomoniasis and genital warts", "Gonorrhoea and trichomoniasis"],
      "The viruses of hepatitis-B and AIDS are present in blood, so shared needles, surgical instruments, blood transfusion and passage from mother to foetus can all spread them. The microbes of the other infections live on or in the lining and skin of the reproductive tract and spread by sexual contact.",
      "NCERT 12-03.4: transmitted by sharing of injection needles, surgical instruments")
    q("12-03.5", 2, "A woman's ovaries do not produce ova, but her fallopian tubes and uterus are healthy. Doctors want fertilisation to take place inside her body. Which technique suits her?",
      ["GIFT: an ovum from a donor is placed in her fallopian tube", "ZIFT: a zygote made in the laboratory is placed in her fallopian tube", "ICSI: a sperm is injected into an ovum in the laboratory", "AI: only semen is placed in her uterus"],
      "In gamete intra fallopian transfer a donor's ovum is put into the fallopian tube, and fertilisation happens there. In ZIFT and ICSI fertilisation takes place in the laboratory. Artificial insemination alone cannot help her, because she has no ova.",
      "NCERT 12-03.5: Transfer of an ovum collected from a donor into the fallopian tube")
    q("12-03.5", 2, "A man's semen has very few sperms, but they move normally. His wife ovulates normally and her tubes are open. Which is the simplest technique that could help this couple?",
      ["Placing his concentrated semen directly in her uterus", "Transferring a donor's ovum to her fallopian tube", "Removing a part of her fallopian tubes", "Giving her progesterone tablets every day"],
      "With few sperms, hardly any reach the ovum after passing the vagina and cervix. In artificial insemination the semen is introduced into the vagina or the uterus (IUI), so more sperms get close to the ovum. She has her own ova. Cutting the tubes and taking progestogen pills both prevent pregnancy.",
      "NCERT 12-03.5: the female or due to very low sperm counts in the ejaculates, could be")


def genetics(q):
    # 4 Principles of Inheritance and Variation
    q("12-04.1", 2, "Before crossing his pea plants, Mendel let each variety pollinate itself for several generations and kept only those that never changed. What was the purpose of this?",
      ["To be sure that each line was true-breeding", "To raise the rate of mutation in the plants", "To make the plants heterozygous for the trait", "To remove the anthers from the flowers"],
      "Continued self-pollination gives lines that show the same trait generation after generation: true-breeding, homozygous lines. Only then does an F1 plant surely carry one factor from each parent, and the ratios in F2 can be interpreted. Removing anthers is a separate step, done at the time of crossing.",
      "NCERT 12-04.1: continuous self-pollination, shows the stable trait inheritance and")
    q("12-04.1", 2, "Two students cross the same kind of plants. Student 1 counts 8 offspring in F2 and finds 4 tall and 4 dwarf. Student 2 counts 800 and finds 605 tall and 195 dwarf. What lesson, which Mendel followed, does this show?",
      ["A large sample is needed for a ratio to show reliably", "A small sample gives the true ratio more often", "The ratio depends on the person who counts", "Dwarf plants become rarer as plants are counted"],
      "Each offspring gets its alleles by chance. In a small sample chance can hide the true ratio; in a large one the result comes close to the expected 3:1. Mendel's large samples and his use of statistics made his conclusions credible.",
      "NCERT 12-04.1: large sampling size, which gave greater")
    q("12-04.1", 1, "Mendel studied seven characters of the garden pea, each with two contrasting traits. Which pair of traits belongs to one character and could be used for such a cross?",
      ["Axial flowers and terminal flowers", "Tall stem and white flowers", "Round seeds and yellow seeds", "Green pods and green seeds"],
      "Contrasting traits are two forms of the same character, here the position of the flower. Tall stem and white flowers belong to two characters, stem height and flower colour. Seed shape and seed colour are two characters, and so are pod colour and seed colour.",
      "NCERT 12-04.1: 3. Flower position Axial/terminal")
    third = selfed(1, tuple(x / F(3, 4) for x in (F(1, 4), F(1, 2), F(0))))[2]
    q("12-04.2", 3, "True-breeding tall (TT) and dwarf (tt) pea plants are crossed, and the F1 is selfed. From the F2 all dwarf plants are thrown away, and each tall plant is self-pollinated. What fraction of the next generation is expected to be dwarf, if all plants give equal numbers of seeds?",
      [r"$\dfrac16$", r"$\dfrac14$", r"$\dfrac18$", r"$\dfrac13$"],
      r"Among the tall F2 plants, $\tfrac13$ are TT and $\tfrac23$ are Tt. TT plants give no dwarf offspring, and Tt plants give $\tfrac14$. So the fraction is $\tfrac23\times\tfrac14=\tfrac16$. The value $\tfrac18$ takes Tt as half of the tall plants, but half is its share of the whole F2.",
      num(third, F(1, 6), F(1, 4), F(1, 8), F(1, 3)))
    auto = 11
    sperm = {auto, auto + 1}  # XO male: half of the sperms lack the X
    q("12-04.6", 2, "In a grasshopper the body cells of a female have 24 chromosomes. How many chromosomes are in a body cell of a male, and in his sperms?",
      ["23 in the body cell; 11 or 12 in the sperms", "24 in the body cell; 12 in all sperms", "12 in the body cell; 12 in all sperms", "23 in the body cell; 11 in all sperms"],
      "Grasshoppers have the XO type. The female has 22 autosomes and XX, the male 22 autosomes and a single X: 23. In meiosis half of his sperms get the X (11 + 1 = 12) and half do not (11). A male with half the female number is found in honey bees.",
      only(*(o == (2 * auto + 1, sperm) for o in [(23, {11, 12}), (24, {12}), (12, {12}), (23, {11})])))
    q("12-04.7", 2, "Which change in a coding sequence is a point mutation?",
      ["One A-T pair is replaced by a T-A pair", "A long segment of a chromosome is lost", "A whole extra chromosome is present", "A segment of DNA is present twice in a row"],
      "A point mutation is a change in a single base pair, as in sickle-cell anaemia. Loss or doubling of a segment (deletion, duplication) changes the structure of a chromosome. An extra chromosome changes their number.",
      "NCERT 12-04.7: to change in a single base pair of DNA. This is known")
    q("12-04.7", 2, "A man's skin gets much UV light, and a mutation arises in one of his skin cells. A second mutation arises in a cell of his testes that forms sperms. Which of the two can appear in his children?",
      ["Only the mutation in the testis cell", "Only the mutation in the skin cell", "Both of them", "Neither, because mutations are never inherited"],
      "Children receive only the DNA of the gametes. A mutation in a germ cell can be copied into sperms and passed on. A mutation in a body cell affects only the cells that arise from it, though it may cause harm there, for example cancer.",
      "NCERT 12-05.10: the germ cells (cells that generate gametes in sexually reproducing")
    q("12-04.7", 2, "Besides mutation, new varieties of organisms also arise by recombination in meiosis. What can mutation do that recombination of existing alleles cannot?",
      ["Produce a completely new allele", "Produce new combinations of alleles on a chromosome", "Bring alleles of two parents together in one offspring", "Separate two linked genes"],
      "Mutation alters the DNA sequence, so an allele that did not exist before can arise. Recombination by crossing over only puts existing alleles into new combinations and can separate linked genes. Alleles of two parents come together in fertilisation.",
      "NCERT 12-04.7: Mutation is a phenomenon which results in alteration of DNA sequences")


def molecular(q):
    # 5 Molecular Basis of Inheritance
    pairs = round(3.4e-6 / 0.34e-9)
    at = round(2 * pairs * .2)  # every A sits in one A-T pair
    q("12-05.1", 2, "A double-stranded DNA molecule is $3.4\\ \\mu\\text{m}$ long, and $20\\%$ of its bases are adenine. The distance between neighbouring base pairs is 0.34 nm. How many hydrogen bonds hold the two strands together?",
      ["26,000", "24,000", "25,000", "13,000"],
      "The number of base pairs is $\\dfrac{3.4\\times10^{-6}}{0.34\\times10^{-9}}=10^4$, that is 20,000 bases. Adenine makes up 4000 of them, so there are 4000 A-T pairs and 6000 G-C pairs. A-T has 2 hydrogen bonds and G-C has 3: $4000\\times2+6000\\times3=26000$.",
      num(2 * pairs + (pairs - at), 26000, 24000, 25000, 13000))
    q("12-05.2", 2, r"Bacteriophages are grown with both radioactive phosphorus $\ce{^{32}P}$ and radioactive sulphur $\ce{^{35}S}$. They infect ordinary E. coli for a few minutes. The mixture is then shaken in a blender and spun in a centrifuge, so that the bacteria settle. Where is most of each label found?",
      [r"$\ce{^{32}P}$ in the settled bacteria, $\ce{^{35}S}$ in the liquid above", r"$\ce{^{35}S}$ in the settled bacteria, $\ce{^{32}P}$ in the liquid above", "Both labels in the settled bacteria", "Both labels in the liquid above"],
      "DNA contains phosphorus but no sulphur, and the phage's protein contains sulphur but almost no phosphorus. The phage injects its DNA into the cell, so the phosphorus label settles with the bacteria. The protein coats stay outside, are shaken off and remain in the liquid.",
      "NCERT 12-05.2: phosphorus but protein does not. Similarly, viruses grown on radioactive")
    q("12-05.2", 2, "Proteins are stable and very varied, yet they cannot serve as genetic material. Which requirement do they fail to meet?",
      ["They cannot direct the making of their own copies", "They cannot differ between two organisms", "They cannot be stored inside a cell", "They cannot influence the characters of an organism"],
      "A genetic material must be able to replicate. In DNA and RNA each base pairs with a partner, so a strand is a template for a new one. Amino acids have no such pairing. Proteins do differ between organisms, they do stay in cells, and they do produce characters.",
      "NCERT 12-05.2: system, such as proteins fail to fulfill first criteria itself")
    q("12-05.3", 2, "Why is RNA, rather than DNA or protein, thought to have been the basis of the first living systems?",
      ["RNA can both store information and speed up reactions", "RNA is chemically more stable than DNA", "RNA can be made of twenty kinds of units, like protein", "RNA is always double-stranded and can be repaired"],
      "An early system needed information that could be copied and also catalysts. RNA can do both jobs, since some RNAs act as enzymes (ribozymes). DNA stores information but needs enzymes, and proteins cannot be copied directly. RNA is in fact less stable than DNA and is usually single-stranded.",
      "NCERT 12-05.3: a genetic material as well as a catalyst (there are some")
    q("12-05.3", 2, "Ribosomes are treated so that nearly all their protein is removed, and the large RNA of the large subunit remains. This preparation can still join amino acids by peptide bonds. Which idea does this support?",
      ["RNA could have been an enzyme before proteins", "Proteins were the first genetic material", "DNA is needed directly for making peptide bonds", "Ribosomes store the genetic information of the cell"],
      "If the RNA alone forms peptide bonds, it is the catalyst: a ribozyme. So RNA enzymes could have made the first proteins, which fits the idea of an RNA world. No DNA is present in the preparation, and the information for proteins comes from mRNA.",
      "NCERT 12-05.3: important biochemical reactions in living systems that")
    q("12-05.3", 2, "In the course of evolution DNA took over the storage of genetic information from RNA. Which two features made DNA better for this job?",
      [r"No $\ce{OH}$ group at the $2'$ position, and a second strand that allows repair", r"An $\ce{OH}$ group at the $2'$ position, and a second strand that allows repair", "Uracil instead of thymine, and a single strand that is easily read", "Power to catalyse reactions, and a faster rate of mutation"],
      r"The $2'$-$\ce{OH}$ group of RNA is reactive and makes RNA easy to break. DNA lacks it. DNA is also double-stranded, so damage in one strand can be corrected by using the other as a guide. A catalyst must be reactive, which is a drawback in a store of information, and fast mutation is one too.",
      "NCERT 12-05.3: with chemical modifications that make it more stable")
    q("12-05.4", 2, "A circular bacterial chromosome has $4.8\\times10^6$ base pairs and one origin of replication. Two replication forks start there and move in opposite directions, each at 1000 base pairs per second. How long does one round of replication take?",
      ["40 minutes", "80 minutes", "20 minutes", "160 minutes"],
      "Each fork has to copy only half of the circle: $2.4\\times10^6$ base pairs. At 1000 per second this takes 2400 s, or 40 minutes. The answer 80 minutes would be right for a single fork.",
      num(4.8e6 / (1000 + 1000) / 60, 40, 80, 20, 160))
    q("12-05.6", 3, "Imagine a form of life whose nucleic acid has only two kinds of bases. Its proteins are made of 20 kinds of amino acids, and at least one codon must mean stop. All codons have the same length. What is the smallest possible number of bases in a codon?",
      ["5", "4", "3", "10"],
      "With 2 bases, codons of length $n$ give $2^n$ different words, and at least 21 are needed. $2^4=16$ is too few and $2^5=32$ is enough. By the same reasoning Gamow found that four bases need a triplet code: $4^2=16$ is too few, $4^3=64$ is enough.",
      num(next(n for n in range(1, 12) if len(set(product("AB", repeat=n))) >= 21), 5, 4, 3, 10))
    q("12-05.7", 2, "A mature mRNA has 90 nucleotides before the start codon and 160 after the stop codon. The polypeptide made on it has 200 amino acids, counting the first methionine. How many nucleotides does this mRNA have?",
      ["853", "850", "603", "856"],
      "200 amino acids need 200 codons, including AUG: 600 nucleotides. The stop codon adds 3, although it codes for no amino acid. The untranslated regions add $90+160=250$. The total is 853. The value 850 forgets the stop codon, and 856 counts the start codon twice.",
      num(len("U" * 90 + "AUG" + "GCU" * 199 + "UAA" + "A" * 160), 853, 850, 603, 856))
    q("12-05.7", 3, "In a cell-free system a tRNA that has the anticodon for cysteine and carries cysteine is treated chemically, so that the cysteine on it becomes alanine. It is then used in translation. What will the polypeptide have at the places where the mRNA has a codon for cysteine?",
      ["Alanine", "Cysteine", "No amino acid, because translation stops there", "Either amino acid, depending on the ribosome"],
      "On the ribosome, only the anticodon is matched with the codon. The amino acid itself is not checked, so whatever the tRNA carries is built in: alanine. That is why the charging of each tRNA with its right amino acid is so important for correct translation.",
      "NCERT 12-05.7: appropriate codon in mRNA by forming complementary base pairs with")
    q("12-05.8", 2, "E. coli without glucose is given a small amount of lactose. The lac operon is switched on, and some time later it is switched off again. Why does it switch off?",
      ["The lactose is used up, so the repressor binds again", "The i gene starts to work only after lactose has been used", "The galactose formed is a stronger inducer than lactose", "Beta-galactosidase destroys the z, y and a genes"],
      "The enzyme breaks lactose into glucose and galactose, so the inducer disappears. The repressor is then no longer inactivated and binds the operator again. The i gene works all the time. Galactose and glucose cannot act as inducers.",
      "NCERT 12-05.8: inactivated by interaction with the inducer. This allows RNA polymerase")
    q("12-05.8", 3, "A mutant of E. coli makes no permease at all, but its i and z genes are normal. It is grown with lactose as the only sugar. What is expected?",
      ["Lactose stays outside, and the operon is not induced", "Lactose enters, but it cannot be broken down", "The operon stays switched on all the time", "The repressor is no longer made"],
      "Permease, the product of the y gene, lets lactose into the cell. In a normal cell a few molecules of it are always present, and the first lactose that enters starts induction. Without permease the inducer does not reach the repressor, so the operon stays off. Lack of the z product would give the second result.",
      "NCERT 12-05.8: of expression of lac operon has to be present in the cell all the time")
    reads = ["GATTAC", "TACCGA", "CGATGG"]
    built = {a + b[k1:] + c[k2:] for a, b, c in ((x, y, z) for x in reads for y in reads for z in reads if len({x, y, z}) == 3)
             for k1 in (3,) for k2 in (3,) if a[-k1:] == b[:k1] and b[-k2:] == c[:k2]}
    q("12-05.9", 2, "In genome sequencing, long DNA is broken at random into overlapping pieces, and a computer puts their sequences in order. Three pieces of one strand, all read $5'$ to $3'$, are\nTACCGA, CGATGG and GATTAC.\nEach overlaps the next by three bases. What is the full sequence?",
      ["GATTACCGATGG", "TACCGATGGATTAC", "CGATGGATTACCGA", "GATTACTACCGACGATGG"],
      "Look for the end of one piece that equals the start of another: GATTAC ends in TAC, with which TACCGA begins; TACCGA ends in CGA, with which CGATGG begins. Joining them and writing each overlap once gives GATTACCGATGG. In the second and third choices one join overlaps by a single base, the last G of CGATGG with the first G of GATTAC. The last choice writes the overlaps twice.",
      only(*(built == {o} for o in ["GATTACCGATGG", "TACCGATGGATTAC", "CGATGGATTACCGA", "GATTACTACCGACGATGG"])))
    q("12-05.9", 2, "To find human genes, a group sequences only the DNA copies of RNA taken from liver cells (expressed sequence tags). Which part of the genome will this approach miss, though sequencing the whole genome would show it?",
      ["Genes that are not active in the liver", "Genes that are active in both liver and brain", "Exons of the genes for liver enzymes", "Genes that liver cells share with bacteria"],
      "Expressed sequence tags show only genes that are being transcribed in the cells used. Genes switched off in the liver, as well as most non-coding DNA, give no RNA there and are missed. The other approach sequences everything first and assigns functions later (sequence annotation).",
      "NCERT 12-05.9: approach focused on identifying all the genes that are expressed as")
    q("12-05.9", 2, "A genome of $3\\times10^9$ base pairs is printed as one letter per base pair. Each page holds 2000 letters and each book has 500 pages. How many books are needed?",
      ["3000", "1500", "300", "6000"],
      "One book holds $2000\\times500=10^6$ letters, so $\\dfrac{3\\times10^9}{10^6}=3000$ books are needed. Such amounts of data are why the Human Genome Project depended on computers and led to the growth of bioinformatics.",
      num(3e9 / 2000 / 500, 3000, 1500, 300, 6000))
    q("12-05.10", 2, "At one place on a chromosome a sequence of 20 base pairs is repeated in tandem. A person has 6 repeats on one chromosome and 11 on its partner. A restriction enzyme cuts outside the repeats and leaves 100 base pairs in all on the two sides. What bands does the VNTR probe show for this person?",
      ["220 and 320 base pairs", "120 and 220 base pairs", "440 base pairs only", "220 base pairs only"],
      "Each chromosome gives one fragment: $6\\times20+100=220$ and $11\\times20+100=320$ base pairs. The number of repeats decides the length, so people with different numbers of repeats show different bands. The two chromosomes are separate molecules, so their lengths are not added.",
      only(*(sorted(len("A" * 50 + "ACGTACGTACGTACGTACGT" * n + "T" * 50) for n in (6, 11)) == o for o in [[220, 320], [120, 220], [440], [220]])))
    q("12-05.10", 2, "Why does DNA fingerprinting use repeated sequences that code for no protein, rather than the coding sequence of an essential enzyme?",
      ["The repeats differ much more from person to person", "The repeats are identical in all people", "Coding sequences are absent from blood and hair cells", "Coding sequences cannot be cut by restriction enzymes"],
      "A mutation in an essential gene often harms its owner and is lost, so such genes are nearly the same in everyone. Mutations in non-coding DNA usually do no harm, so they collect over the generations. High polymorphism is what makes a sequence useful for telling people apart. Every cell with a nucleus has the full set of genes.",
      "NCERT 12-05.10: coding DNA sequence would be higher as mutations in these sequences")


def evolution(q):
    # 6 Evolution
    q("12-06.1", 2, "Broth is boiled in two flasks. Flask 1 is sealed while hot; flask 2 is left open. After some days only flask 2 is full of microbes. What does this result show about the origin of the microbes?",
      ["They came from microbes in the air", "They arose from the dead material of the broth", "They arose from the chemicals of the glass", "They survived the boiling in flask 2 but not in flask 1"],
      "Both flasks had the same broth and the same boiling, so if life arose from broth, both would have microbes. The only difference is contact with air, which carries living cells. Pasteur's experiments of this type showed that life comes only from pre-existing life and ended the theory of spontaneous generation.",
      "NCERT 12-06.1: experimentation demonstrated that life comes only from pre-existing life")
    q("12-06.1", 2, "In what order did the following appear on the early earth, according to the idea of Oparin and Haldane?\n(i) Cells\n(ii) Simple organic molecules such as amino acids\n(iii) Inorganic substances such as ammonia and water vapour\n(iv) Giant molecules such as RNA and protein",
      ["(iii), (ii), (iv), (i)", "(ii), (iii), (iv), (i)", "(iii), (iv), (i), (ii)", "(iii), (i), (ii), (iv)"],
      "Chemical evolution came before life. Inorganic substances reacted, with energy from lightning and heat, to give small organic molecules. These joined into large molecules, some of which could be copied. Cells came last.",
      "NCERT 12-06.1: evolution, i.e., formation of diverse organic molecules from inorganic")
    q("12-06.2", 2, "Four beetles of one species live in the same forest.\nP: lives 5 years, 12 surviving offspring\nQ: lives 2 years, 40 surviving offspring\nR: lives 3 years, 25 surviving offspring\nS: lives 6 years, no offspring\nWhich beetle has the highest fitness in the Darwinian sense?",
      ["Q", "S", "P", "R"],
      "Darwin's fitness means reproductive success: how many offspring an individual leaves in the next generation. Q leaves the most, though it lives the shortest. Strength or a long life counts only if it leads to more offspring, so S has a fitness of zero.",
      only(*(max({"P": 12, "Q": 40, "R": 25, "S": 0}.items(), key=lambda b: b[1])[0] == o for o in "QSPR")))
    q("12-06.2", 2, "Which observation goes against the idea that all species were created as they are today and never change?",
      ["Old rocks hold many life forms that no longer exist", "Offspring of dogs are always dogs", "Different species live in deserts and in seas", "No animal can live for long without food"],
      "Special creation says that the variety of life has always been the same. Fossils show that some life forms died out and that others appeared at different times in the history of the earth. The other three statements are true but fit either view.",
      "NCERT 12-06.2: exist any more. There had been extinctions of different life forms in the")
    q("12-06.2", 2, "All plants in a field were grown from cuttings of one plant, and no mutations have taken place. A new disease kills most of them at random. Why can natural selection not make this population more resistant?",
      ["The plants have no inherited differences", "Selection acts only on animals", "The population is too large for selection", "Plants grown from cuttings cannot reproduce"],
      "Natural selection needs individuals that differ in inherited characters, so that some leave more offspring than others. These plants are genetically identical. Which of them survive is a matter of chance, and the survivors pass on the same genes as the dead ones had.",
      "NCERT 12-06.2: has built in variation in characteristics. Those characteristics which enable")
    q("12-06.3", 2, "In a town blackened by soot, dark-winged moths became far more common than white-winged ones of the same species. Later the air was cleaned, and pale lichens grew again on the tree trunks. What change in the moths is expected, and why?",
      ["White-winged moths increase, because birds now see the dark ones more easily", "White-winged moths increase, because dark moths turn white in clean air", "Dark-winged moths increase further, because their colour is inherited", "There is no change, because the white form had been completely wiped out"],
      "Predators pick out moths that stand out against their background. On pale trunks the dark moths are easy to see, so more white-winged moths survive and breed. A single moth does not change its colour. A variant is rarely wiped out completely, so white-winged moths are still there to be selected.",
      "NCERT 12-06.3: spot a moth against a contrasting background")
    q("12-06.4", 2, "On a group of islands live 13 species of small birds with beaks suited to seeds, insects, buds or cactus. Which finding would best support the view that they arose by adaptive radiation?",
      ["Their DNA shows that all come from one island ancestor", "Their DNA shows that each is closest to a different mainland species", "All of them eat the same food in the same way", "Birds of the same size also live on other islands of the world"],
      "In adaptive radiation one ancestral stock gives rise to many species that spread into different habitats of an area. So the species should be more closely related to each other than to birds elsewhere. If each were closest to a different mainland bird, they would have come by many separate arrivals.",
      "NCERT 12-06.4: evolved on the island itself. From the original seed-eating features, many")
    q("12-06.4", 2, "The Tasmanian wolf, a marsupial, and the placental wolf look very much alike. The marsupials of Australia came from one marsupial ancestor. What does the likeness of the two wolves show?",
      ["Convergent evolution: similar ways of life led to similar forms in two groups", "Divergent evolution: one wolf changed into two forms in Australia", "Genetic drift: the likeness arose in one small population", "Gene flow: the two wolves often bred with each other"],
      "Marsupials and placental mammals each went through their own adaptive radiation. In both groups a hunter on the ground evolved, and similar needs selected similar bodies. The two wolves are therefore not close relatives: the Tasmanian wolf is closer to a kangaroo than to the placental wolf.",
      "NCERT 12-06.4: varieties of such placental mammals each of")
    q("12-06.4", 2, "One seed-eating species reaches two places: a new volcanic island group with varied habitats and no other birds, and a mainland forest already full of bird species. Where is adaptive radiation more likely, and why?",
      ["On the islands, because many habitats and foods are not yet used by others", "On the islands, because there is no natural selection there", "In the forest, because competition gives every newcomer a new habitat", "In the forest, because more species always produce more species"],
      "Where habitats are empty, groups of the newcomer can spread into different ways of life and adapt to each. In the full forest, established species already use most foods and habitats and compete with the newcomer. Selection does act on the islands; it is what shapes the different beaks.",
      "NCERT 12-06.4: radiating to other areas of geography (habitats) is called adaptive radiation")
    q("12-06.5", 2, "A blacksmith builds strong arms through years of work. According to Lamarck and according to our present knowledge, what will his children born later be like?",
      ["Lamarck: born with stronger arms; present view: not affected by his training", "Lamarck: not affected by his training; present view: born with stronger arms", "Both: born with stronger arms", "Both: not affected by his training"],
      "Lamarck thought that characters gained by use of an organ are passed on, as in his story of the giraffe's neck. We now know that exercise does not change the genes in the sperms in this way, so the children do not inherit the effect. Selection acts only on differences that are inherited.",
      "NCERT 12-06.5: evolution of life forms had occurred but driven by use and disuse of")
    q("12-06.5", 2, "When the food supply changes, a new, better adapted type of bacterium can take over a culture within days. A similar change in a fish population would take a very long time. What is the main reason?",
      ["Bacteria have a much shorter generation time", "Bacteria can choose the mutations they need", "Fish do not show inherited variation", "Natural selection does not act on fish"],
      "Selection changes a population from one generation to the next. Bacteria may pass through dozens of generations in a day, while a fish generation takes months or years. Mutation is random in both, and both show inherited variation on which selection acts.",
      "NCERT 12-06.5: appearance of new forms is linked to the life cycle")
    q("12-06.5", 3, "In a new medium, bacterium type A doubles every 60 minutes and its variant B doubles every 20 minutes. At the start there are 1024 cells of A for each cell of B. After how long are the two types equally common, if none die?",
      ["5 hours", "10 hours", "3 hours 20 minutes", "6 hours 40 minutes"],
      "In one hour A becomes 2 times and B becomes $2^3=8$ times as many, so the ratio of B to A grows 4 times per hour. To make up a factor of $1024=4^5$, 5 hours are needed. A rare variant can thus take over quickly if it is fitter in the new conditions.",
      num(next(m for m in range(0, 1000, 10) if isclose(2 ** (m / 20), 1024 * 2 ** (m / 60))) / 60, 5, 10, F(10, 3), F(20, 3)))
    q("12-06.6", 2, "How did the view of de Vries on the cause of new species differ from Darwin's?",
      ["De Vries: sudden large mutations; Darwin: selection of small variations over a long time", "De Vries: small variations over a long time; Darwin: sudden large mutations", "De Vries: use and disuse of organs; Darwin: sudden large mutations", "De Vries: selection of small variations; Darwin: characters gained during life"],
      "De Vries worked on evening primrose and saw large differences arise suddenly. He thought that one large step (saltation) can make a species. For Darwin evolution was gradual: many small inherited variations are selected. Use and disuse was Lamarck's idea.",
      "NCERT 12-06.6: mutation caused speciation and hence called it saltation")
    q("12-06.6", 3, "Colonies of bacteria on a plate without antibiotic are copied, by pressing velvet on them, onto several plates with the antibiotic. On all these plates resistant colonies grow at the same positions. The bacteria had never met the antibiotic before. What does this show?",
      ["The mutations came before the antibiotic", "The antibiotic caused the resistance mutations", "Every cell can become resistant when it needs to", "Resistance is not inherited"],
      "If the antibiotic caused the mutations, or if cells changed when needed, resistant colonies would appear at different, random positions on each plate. The same positions mean that these colonies were already resistant on the first plate. Mutations arise at random, and the antibiotic only selects them.",
      "NCERT 12-06.6: are random and directionless while Darwinian variations are small and")
    q("12-06.6", 2, "Darwin could show that inherited variation leads to evolution by selection. Which question did he leave unanswered, which genetics later answered?",
      ["How new inherited variation arises and is passed on", "Whether individuals of a species differ from each other", "Whether more offspring are born than can survive", "Whether some individuals leave more offspring than others"],
      "Darwin observed variation, the excess of offspring and unequal success, and built his theory on them. He did not know what variation is or how it is inherited, and he did not make use of Mendel's factors. Mutation, recombination and the behaviour of genes explain this.",
      "NCERT 12-06.6: though Mendel had talked of inheritable")
    q("12-06.8", 2, "In which order did these groups first appear in the history of the earth?",
      ["Invertebrates, jawless fish, amphibians, reptiles", "Jawless fish, invertebrates, amphibians, reptiles", "Invertebrates, amphibians, jawless fish, reptiles", "Invertebrates, jawless fish, reptiles, amphibians"],
      "Invertebrates were active by about 500 million years ago. Jawless fish came later. Fish with strong lobed fins gave rise to the first amphibians, and amphibians gave rise to reptiles.",
      "NCERT 12-06.8: of these left with us. However, these were ancestors of modern day frogs")
    q("12-06.8", 2, "Early reptiles could spread into dry regions where amphibians could not breed. Which new feature made this possible?",
      ["Eggs with a thick shell", "Lungs, which no amphibian has", "Four legs, which no amphibian has", "Young that develop inside the mother and feed on milk"],
      "Amphibian eggs have no shell and must be laid in water or in very wet places. The thick-shelled egg freed reptiles from water for breeding. Adult amphibians already had lungs and four legs. Feeding the young on milk is a feature of mammals.",
      "NCERT 12-06.8: shelled eggs which do not dry up in sun unlike those of amphibians")
    q("12-06.8", 2, "In South America many native mammals disappeared after the continent joined North America, but the pouched mammals of Australia survived. What explains the difference?",
      ["Australia stayed isolated, with no strong competitors", "Pouched mammals are fitter than all other mammals", "Australia joined Asia, and new mammals helped the pouched ones", "The climate of Australia has never changed"],
      "When the two Americas joined through continental drift, the North American animals moved south and replaced many native forms. Drift kept Australia separate, so its marsupials faced no such competition. They are not better in general: placental mammals brought there by man have harmed many of them.",
      "NCERT 12-06.8: Due to the same continental drift pouched mammals of Australia survived")
    q("12-06.9", 2, "Three fossil human skulls have brain capacities of about 700 cc (P), 900 cc (Q) and 1400 cc (R). Which identification is the most likely?",
      ["P Homo habilis, Q Homo erectus, R Neanderthal man", "P Homo erectus, Q Homo habilis, R Neanderthal man", "P Neanderthal man, Q Homo erectus, R Homo habilis", "P Homo habilis, Q Neanderthal man, R Homo erectus"],
      "Homo habilis had a brain of 650 to 800 cc, Homo erectus about 900 cc and Neanderthal man about 1400 cc. The size of the brain increased from the earlier to the later of these forms.",
      "NCERT 12-06.9: The brain capacities were between 650-800cc. They probably did not eat")
    q("12-06.9", 2, "A cave was used by Neanderthal people about 60,000 years ago. Which find in the layers of that time would contradict what is known of human history?",
      ["Stores of grain from cultivated wheat", "A human skeleton laid in a grave", "Stone tools used to clean animal hides", "Bones of hunted wild animals"],
      "Agriculture began only about 10,000 years ago, so cultivated grain cannot be 60,000 years old. Neanderthals buried their dead and used hides to cover their bodies, and they lived long before farming, by hunting and gathering.",
      "NCERT 12-06.9: Agriculture came around 10,000 years back and human settlements")
    q("12-06.9", 2, "The skull of a baby chimpanzee looks more like the skull of an adult human than the skull of an adult chimpanzee does. What is this observation taken to suggest?",
      ["Humans and chimpanzees are related through a common ancestor", "Humans developed from baby chimpanzees", "Adult humans have a smaller brain than adult chimpanzees", "Chimpanzees will change into humans in future"],
      "The two species start from a similar plan, which points to common ancestry. In the chimpanzee the jaws and face then grow strongly, while the human skull keeps a large rounded brain case and a flat face. No living ape is the ancestor of man, and evolution has no fixed goal.",
      "NCERT 12-06.9: skulls of adult modern human being, baby chimpanzee and")


def health_and_microbes(q):
    # 7 Human Health and Disease
    q("12-07.1", 2, "A town releases Gambusia fish into its ponds and tells people to empty their coolers every week. Which pair of diseases should become less common?",
      ["Malaria and filariasis", "Typhoid and amoebiasis", "Pneumonia and common cold", "Ascariasis and ringworm"],
      "Gambusia eat mosquito larvae, and mosquitoes breed in standing water. Malaria and filariasis are both spread by female mosquitoes. Typhoid, amoebiasis and ascariasis spread through food and water, pneumonia and common cold through droplets, and ringworm through soil or shared towels.",
      "NCERT 12-07.1: For diseases such as malaria and filariasis that are transmitted through")
    q("12-07.3", 2, "Patients with AIDS often die of infections, for example by Mycobacterium or Toxoplasma, that a healthy body can usually overcome. Why?",
      ["HIV destroys helper T-lymphocytes, so immune responses fail", "HIV destroys red blood cells, so tissues lack oxygen", "HIV carries these other microbes into the body", "HIV makes the antibodies attack the person's own nerves"],
      "HIV multiplies in helper T-lymphocytes, and their number falls steadily. These cells help B-cells to make antibodies and support other immune cells, so the whole defence becomes weak. The other microbes enter on their own; HIV does not carry them.",
      "NCERT 12-07.3: in the number of helper T-lymphocytes in the body of the infected person")
    q("12-07.3", 1, "In which situation can HIV pass from an infected person to another person?",
      ["Sharing a needle for injections", "Shaking hands", "Eating at the same table", "Sitting side by side in class"],
      "HIV spreads only through body fluids: by sexual contact, infected blood, shared needles, and from an infected mother to her child. Touch and ordinary company do not spread it, so there is no reason to keep infected people away from family and society.",
      "NCERT 12-07.3: infected needles as in the case of intravenous drug abusers and (d) from")
    q("12-07.4", 2, "Cells of normal tissue contain proto-oncogenes, yet most people never get cancer. How can X-rays or UV light increase the risk?",
      ["They can activate one by damaging DNA", "They bring viral oncogenes into the cells", "They make contact inhibition stronger", "They change a benign tumour into a virus"],
      "Proto-oncogenes are genes present in normal cells. When they are activated, for example after DNA damage by radiation, the cell can lose control of its division. Viral oncogenes come from cancer-causing viruses, not from radiation. Contact inhibition is lost in cancer, not made stronger.",
      "NCERT 12-07.4: which, when activated under certain conditions, could lead to oncogenic")
    q("12-07.4", 2, "A doctor wants a detailed picture of a suspected tumour inside the body of a patient who should not be exposed to ionising radiation. Which method is suitable?",
      ["MRI", "CT", "Radiography", "Radiotherapy"],
      "MRI (magnetic resonance imaging) uses strong magnetic fields and non-ionising radiation. Radiography and CT (computed tomography) both use X-rays, which are ionising; CT builds a three-dimensional image from them. Radiotherapy is a treatment that kills tumour cells, not a method of making images.",
      "NCERT 12-07.4: uses strong magnetic fields and non-ionising radiations to accurately detect")
    q("12-07.5", 2, "Match each drug (P to R) with its source or action (i to iii).\nP. Heroin\nQ. Cocaine\nR. Hashish\n(i) From Cannabis sativa; acts on cannabinoid receptors\n(ii) Made by acetylation of morphine; slows down body functions\n(iii) From a South American plant; stimulates the nervous system",
      ["P-(ii), Q-(iii), R-(i)", "P-(iii), Q-(ii), R-(i)", "P-(ii), Q-(i), R-(iii)", "P-(i), Q-(iii), R-(ii)"],
      "Morphine comes from the latex of the opium poppy, and its acetylation gives heroin, a depressant. Cocaine from the coca plant interferes with the transport of dopamine and is a stimulant. Hashish, charas, ganja and marijuana all come from the cannabis plant.",
      "NCERT 12-07.5: which is a white, odourless, bitter crystalline compound. This is obtained by")
    q("12-07.5", 2, "A person who has used a drug for months needs a much larger dose than at first to feel the same effect. What explains this?",
      ["The receptors now respond only to higher doses", "The body now makes the drug itself", "The liver has stopped breaking down the drug", "Antibodies have made the receptors more sensitive"],
      "Repeated use raises the tolerance level of the receptors, so the same dose has less effect and the person takes more. This leads to addiction. If the liver broke down less drug, or if the receptors were more sensitive, a smaller dose would be enough.",
      "NCERT 12-07.5: receptors present in our body increases. Consequently the receptors")
    q("12-07.5", 2, "What happens in the body of a person who smokes a cigarette?",
      ["Heart rate rises, and blood carries less oxygen", "Heart rate falls, and blood carries less oxygen", "Heart rate rises, and blood carries more oxygen", "Heart rate falls, and blood carries more oxygen"],
      "Nicotine makes the adrenal glands release adrenaline and nor-adrenaline, which raise the heart rate and blood pressure. Carbon monoxide in the smoke binds to haemoglobin and takes the place of oxygen. So the heart works harder while the tissues get less oxygen.",
      "NCERT 12-07.5: Smoking increases carbon monoxide (CO) content in blood and reduces")

    # 8 Microbes in Human Welfare
    q("12-08.1", 1, "Batter for idli is left overnight in a warm kitchen. In the morning it has risen and is full of small bubbles. What are the bubbles, and how did they form?",
      ["Carbon dioxide, from fermentation by microbes", "Oxygen, from photosynthesis by microbes", "Air, let in by enzymes that dissolve starch", "Water vapour, from the warmth of the kitchen"],
      "Bacteria in the batter break down sugars by fermentation and give off carbon dioxide. The gas is trapped in the thick batter and puffs it up. A warm kitchen helps the microbes to grow, but it is not nearly hot enough to form bubbles of water vapour.",
      "NCERT 12-08.1: fermented by bacteria. The puffed-up appearance of dough is due to")
    q("12-08.1", 2, "Milk and curd made from the same milk are compared. Which difference is expected?",
      ["Curd is more acidic and has more vitamin B12", "Curd is less acidic and has more vitamin B12", "Curd is more acidic and has no protein", "Curd is less acidic and has more milk sugar"],
      "Lactic acid bacteria turn milk sugar into lactic acid, so curd is more acidic and has less of this sugar. The acid coagulates the milk proteins and partly digests them, but they remain in the curd. Growth of the bacteria also increases vitamin B12.",
      "NCERT 12-08.1: also improves its nutritional quality by increasing vitamin B12")
    q("12-08.2", 2, "Match each microbe (P to S) with its commercial product (i to iv).\nP. Aspergillus niger\nQ. Saccharomyces cerevisiae\nR. Trichoderma polysporum\nS. Streptococcus\n(i) Ethanol\n(ii) Citric acid\n(iii) Streptokinase, which removes blood clots\n(iv) Cyclosporin A, which suppresses the immune system",
      ["P-(ii), Q-(i), R-(iv), S-(iii)", "P-(i), Q-(ii), R-(iv), S-(iii)", "P-(ii), Q-(i), R-(iii), S-(iv)", "P-(iv), Q-(i), R-(ii), S-(iii)"],
      "The fungus Aspergillus niger makes citric acid, and yeast ferments sugar to ethanol. The fungus Trichoderma polysporum gives cyclosporin A, used after organ transplants. The bacterium Streptococcus gives streptokinase, used after a heart attack.",
      "NCERT 12-08.2: immunosuppressive agent in organ-transplant patients, is produced by")
    q("12-08.2", 2, "A plate is covered evenly with Staphylococcus bacteria. A colony of a mould then grows on it, and a clear ring without bacteria appears around the mould, even where the mould does not touch them. What is the best explanation?",
      ["The mould releases a substance that stops growth", "The mould eats the bacteria that it touches", "The bacteria move towards the edge to find light", "The mould has used up all the oxygen in the dish"],
      "The ring extends beyond the mould, so something must diffuse from it through the medium. Alexander Fleming made such an observation with Penicillium and named the substance penicillin. An antibiotic is a chemical from one microbe that kills other microbes or slows their growth. If oxygen were used up, bacteria would fail everywhere on the plate.",
      "NCERT 12-08.2: was due to a chemical produced by the mould and he named it Penicillin")
    q("12-08.3", 2, "In a sewage treatment plant the air pumps of the aeration tank stop working for several days, while sewage keeps flowing through. What change is expected in the water leaving the tank?",
      ["Its BOD rises, because aerobic microbes break down less organic matter", "Its BOD falls, because fewer microbes use oxygen", "Its BOD is unchanged, because primary treatment removes all organic matter", "Its BOD falls, because methane escapes from the tank"],
      "The flocs of aerobic bacteria and fungi need oxygen to use up the organic matter. Without air they work poorly, so more organic matter stays in the water, and that is what a high BOD means. Primary treatment removes only what can be filtered or can settle.",
      "NCERT 12-08.3: of the organic matter in the effluent. This significantly reduces the")
    q("12-08.3", 2, "In sewage treatment most of the activated sludge goes to the anaerobic digester, but a small part is pumped back into the aeration tank. Why?",
      ["It supplies active microbes for the new sewage", "It raises the BOD, which is needed for release into a river", "It supplies oxygen to the aeration tank", "It makes sand and pebbles settle"],
      "Activated sludge consists of settled flocs, which are masses of living microbes. A part of it acts as an inoculum and starts the breakdown of the new sewage at once, just as a spoon of curd starts new curd. Sand and pebbles are already removed in the primary treatment.",
      "NCERT 12-08.3: part of the activated sludge is pumped back into the aeration tank to")
    q("12-08.4", 2, "Why does fresh cattle dung work well for starting the production of biogas from plant waste?",
      ["It contains methanogens that live in the rumen of cattle", "It contains yeast that turns cellulose into ethanol", "It contains cellulose-digesting enzymes made by the cow's own cells", "It contains algae that supply oxygen"],
      "Methanogens such as Methanobacterium live without oxygen in the rumen of cattle and help in the breakdown of cellulose. They pass out with the dung, which also still holds cellulose for them to use. The cow, like us, cannot make enzymes that digest cellulose, and oxygen would harm the methanogens.",
      "NCERT 12-08.4: These bacteria are also present in the rumen")
    q("12-08.4", 2, "A biogas plant is fed with dung slurry. Besides the gas, what useful product does it give, and why is it useful?",
      ["Spent slurry, a fertiliser, because minerals stay behind when the gas forms", "Spent slurry, a fuel, because most of the methane stays dissolved in it", "Clean drinking water, because methanogens kill all other microbes", "Pure oxygen, because methanogens split water"],
      r"The gas carries away mainly carbon, hydrogen and oxygen as $\ce{CH4}$ and $\ce{CO2}$. Nitrogen, phosphorus and other minerals of the dung mostly remain in the slurry, so it can go to the fields. So the plant gives both fuel and manure, while burning dry dung gives only fuel and ash.",
      "NCERT 12-08.4: outlet and may be used")
    q("12-08.5", 2, "Match each organism (P to S) with the target against which it is used (i to iv).\nP. Ladybird beetle\nQ. Dragonfly\nR. Trichoderma\nS. Bacillus thuringiensis\n(i) Mosquitoes\n(ii) Butterfly caterpillars\n(iii) Aphids\n(iv) Microbes that cause disease in plant roots",
      ["P-(iii), Q-(i), R-(iv), S-(ii)", "P-(i), Q-(iii), R-(iv), S-(ii)", "P-(iii), Q-(i), R-(ii), S-(iv)", "P-(iv), Q-(i), R-(iii), S-(ii)"],
      "Ladybirds eat aphids and dragonflies eat mosquitoes. Trichoderma is a free-living fungus common around roots, and it acts against several plant pathogens. Spores of Bacillus thuringiensis are sprayed on leaves and release a toxin in the gut of the caterpillars that eat them.",
      "NCERT 12-08.5: and Dragonflies are useful to get rid of aphids and mosquitoes")
    q("12-08.5", 2, "An organic farmer wants to keep insect pests at a low level but not to wipe them out completely. What is the biological reason?",
      ["Without pests, the useful insects that eat them would die out", "Without pests, the crop plants could not form fruits", "Pests supply the soil with nitrogen from the air", "Pests that are left become harmless to the crop"],
      "Predatory and parasitic insects need the pests as food or hosts. If the pests disappear, these helpers disappear too, and the next pest to arrive meets no enemies. So the farmer aims at a balance. Pollination is done by other insects, and nitrogen is fixed by certain bacteria.",
      "NCERT 12-08.5: them as food or hosts would not be able to survive. Thus, the use of")
    q("12-08.6", 2, "A rice farmer lets the cyanobacterium Anabaena grow in his flooded field and uses less urea than before. Which two abilities of Anabaena make it useful here?",
      ["It fixes nitrogen from the air, and it makes its own food by photosynthesis", "It fixes nitrogen from the air, and it takes sugar from nodules on rice roots", "It dissolves phosphate rock, and it lives inside the root cells of rice", "It kills insect pests, and it makes its own food by photosynthesis"],
      "Cyanobacteria are autotrophs, so they grow in the flooded field with light, and many of them fix atmospheric nitrogen. Their dead cells also add organic matter to the soil. Rice has no root nodules; these are formed by Rhizobium in legumes. Phosphorus is supplied to plants by mycorrhizal fungi.",
      "NCERT 12-08.6: e.g. Anabaena, Nostoc, Oscillatoria, etc. In paddy fields, cyanobacteria")


def biotechnology(q):
    # 9 Biotechnology: Principles and Processes
    q("12-09.1", 2, "A linear piece of DNA with a useful gene, but no origin of replication, enters a bacterium. It does not join the chromosome or a plasmid. The bacterium divides many times. What is found?",
      ["The gene is lost from nearly all the descendants", "Every descendant has one copy of the gene", "Every descendant has many copies of the gene", "The gene grows longer in each generation"],
      "Replication starts only at an origin of replication. A piece without one is not copied, so at best one cell of the growing colony still has it. That is why a foreign gene is linked to a vector, such as a plasmid, or must become part of a chromosome.",
      "NCERT 12-09.1: known as ‘origin of replication’. Thus, an alien DNA is linked with the")
    q("12-09.1", 2, "To make the first recombinant DNA, an antibiotic resistance gene was put into a plasmid and copied in E. coli. Match each step (P to R) with the enzyme that did it (i to iii).\nP. Cutting out the gene at definite places\nQ. Joining the gene to the plasmid\nR. Making many copies inside E. coli\n(i) DNA ligase\n(ii) DNA polymerase of the host\n(iii) Restriction enzyme",
      ["P-(iii), Q-(i), R-(ii)", "P-(i), Q-(iii), R-(ii)", "P-(iii), Q-(ii), R-(i)", "P-(ii), Q-(i), R-(iii)"],
      "Restriction enzymes are the molecular scissors that cut DNA at particular sequences. DNA ligase joins the cut ends. Once the recombinant plasmid is inside E. coli, the cell's own DNA polymerase copies it each time.",
      "NCERT 12-09.1: replicate using the new host")
    q("12-09.1", 2, "A wild rice has one gene for resistance to a disease, but poor yield. A breeder wants to add only this gene to a high-yielding variety. What is the main advantage of genetic engineering over ordinary crossing here?",
      ["The wanted gene can be added without other genes of the wild rice", "The new plant will need no DNA polymerase", "The offspring will get half of their genes from each parent", "The gene will work without being transcribed"],
      "In a cross, half of the hybrid's genes come from the wild rice, including those for poor yield, and it takes many generations to remove them. With genetic engineering one gene, or a few, can be isolated and introduced. The gene must still be replicated and transcribed as usual.",
      "NCERT 12-09.1: to isolate and introduce only one or a set of desirable genes without")

    # 10 Biotechnology and its Applications
    cells = {"tomato": 2 * 12, "potato": 4 * 12}
    q("12-10.1", 2, "Protoplasts from leaf cells of tomato ($2n=24$) and of potato ($2n=48$) are fused, and a hybrid plant is grown from the fused cell. If no chromosomes are lost, how many chromosomes does each body cell of the hybrid have?",
      ["72", "36", "24", "144"],
      "Leaf cells are body cells with the full diploid number, so somatic hybridisation adds both sets: $24+48=72$. The value 36 would come from a sexual cross, in which each gamete brings only half of the parent's number: $12+24$.",
      num(sum(cells.values()), 72, 36, 24, 144))
    q("12-10.3", 2, "Which of these animals is transgenic?",
      ["A goat that carries and expresses a gene of a spider", "A mule born to a horse and a donkey", "A sheep grown from a body cell of another sheep", "A cow born by artificial insemination"],
      "A transgenic animal has had its DNA manipulated so that it has and expresses an extra, foreign gene. A mule is a hybrid from normal mating of two species. A sheep grown from a body cell is a clone without foreign genes. In artificial insemination only the way of bringing sperm to the ovum differs.",
      "NCERT 12-10.3: Animals that have had their DNA manipulated to possess and express an")
    q("12-10.3", 2, "To test whether a chemical is poisonous, scientists use mice with an added gene that makes them more sensitive to toxic substances than normal mice. What is the advantage?",
      ["The harmful effects show up in less time", "The chemical loses its harmful effect", "The mice become immune to the chemical", "The results no longer depend on the dose"],
      "In more sensitive animals the effects of a poison can be seen sooner, so results come faster. The mice are not protected; they are affected more easily. The effect of a substance still depends on its dose.",
      "NCERT 12-10.3: testing in such animals will allow us to obtain results in less time")
    q("12-10.4", 2, "A company has developed a new genetically modified brinjal and wants to grow it in open fields in India. Why must a body such as GEAC first examine the plan?",
      ["The plant may affect the ecosystem in unforeseen ways", "Genetically modified plants cannot form seeds without approval", "The body must supply the foreign gene to the company", "Every new variety must first be patented in another country"],
      "Once grown in the open, a modified organism can interact with other species, for example by passing its genes to wild relatives. GEAC judges the validity of research on genetically modified organisms and the safety of releasing them for public use. It does not make the plants or grant patents.",
      "NCERT 12-10.4: decisions regarding the validity of GM research and the safety of")
    q("12-10.4", 2, "In 1997 an American company was granted a patent on a 'new' Basmati rice obtained by crossing Indian Basmati with a semi-dwarf variety. What was the main objection to this patent?",
      ["It came from varieties long grown by Indian farmers", "The rice contained a toxin gene from a bacterium", "Rice plants cannot be crossed with each other", "The rice had been grown only in laboratories"],
      "A patent is meant for a true invention. The special qualities of Basmati came from varieties that farmers in India had bred and grown for centuries, and the patent could have restricted others from selling Basmati. The variety came from ordinary crossing, not from a bacterial gene.",
      "NCERT 12-10.4: actually been derived from Indian farmer")


def ecology(q):
    # 12 Ecosystem
    q("12-12.1", 1, "In a forest, tall trees form the top layer, shrubs grow below them, and herbs and grasses cover the ground. What is this arrangement called?",
      ["Stratification", "Species composition", "Succession", "Trophic structure"],
      "Stratification is the vertical distribution of species at different levels. Species composition is the list and number of species, without their position. Succession is a change of the community with time. Trophic structure is about who eats whom.",
      "NCERT 12-12.1: different levels is called stratification")
    q("12-12.1", 2, "All bacteria and fungi are removed from a pond, but the plants and animals stay. What will be the first serious problem for the pond as an ecosystem?",
      ["Dead matter piles up, with its minerals locked in it", "Sunlight can no longer enter the water", "Phytoplankton can no longer carry out photosynthesis without these microbes", "Zooplankton become producers"],
      "Decomposers break down dead matter and release its minerals for reuse by the autotrophs. Without them the nutrients stay locked in dead bodies, and in time the producers lack minerals. Phytoplankton have their own chlorophyll and do not need microbes for photosynthesis itself.",
      "NCERT 12-12.1: decomposition and mineralisation of the dead matter to release them back")
    q("12-12.1", 2, "Match each part of a pond ecosystem (P to S) with its role (i to iv).\nP. Zooplankton\nQ. Phytoplankton\nR. Dissolved salts\nS. Fungi at the bottom\n(i) Autotrophic component\n(ii) Abiotic component\n(iii) Consumers\n(iv) Decomposers",
      ["P-(iii), Q-(i), R-(ii), S-(iv)", "P-(i), Q-(iii), R-(ii), S-(iv)", "P-(iii), Q-(i), R-(iv), S-(ii)", "P-(iv), Q-(i), R-(ii), S-(iii)"],
      "Phytoplankton are tiny photosynthetic organisms, so they are autotrophs. Zooplankton are small animals and similar forms that feed on them. Dissolved salts are not living, so they are abiotic. Fungi, bacteria and flagellates at the bottom decompose dead matter.",
      "NCERT 12-12.1: components include the phytoplankton, some algae and the floating")
    land, sea = F(170 - 55, 30), F(55, 70)
    q("12-12.2", 3, "The net primary productivity of the whole biosphere is about 170 billion tons a year. The oceans give 55 billion tons of this, though they cover about $70\\%$ of the earth's surface. About how many times as productive as the oceans is the land, per unit area?",
      ["5 times", "2 times", "3 times", "0.5 times"],
      "Land gives $170-55=115$ billion tons from $30\\%$ of the surface. The ratio per unit area is $\\dfrac{115/30}{55/70}\\approx4.9$, about 5. The value 2 compares only the total amounts, $\\tfrac{115}{55}$, and ignores the areas.",
      num(round(float(land / sea)), 5, 2, 3, .5))
    q("12-12.3", 2, "Why does humus make a soil fertile for a long time instead of only for a few weeks?",
      ["Microbes break it down very slowly, so minerals come out bit by bit", "Microbes break it down at once, so all minerals are free on the first day", "It fixes nitrogen from the air by itself", "It contains no minerals, so it cannot be washed away"],
      "Humus is a dark, colloidal substance that resists microbial action and decomposes extremely slowly. It acts as a store of nutrients, which are set free little by little by mineralisation. Minerals that were all freed at once would soon be washed out by rain.",
      "NCERT 12-12.3: that is highly resistant to microbial action and undergoes decomposition")
    q("12-12.4", 2, "In a forest, animals eat only a small part of the leaves produced in a year; the rest fall to the ground. Through which path does most of the energy fixed by the trees flow, and with which organisms does this path begin?",
      ["Detritus food chain; fungi and bacteria that feed on dead matter", "Grazing food chain; herbivores that eat living leaves", "Detritus food chain; green plants that take up dead matter", "Grazing food chain; carnivores that eat herbivores"],
      "On land, much more energy flows through the detritus food chain than through the grazing food chain. The detritus chain starts from dead organic matter, which decomposers such as fungi and bacteria use as food. In water, the grazing food chain is the main path. Green plants do not take energy from dead matter.",
      "NCERT 12-12.4: flows through the detritus food chain than through the GFC")
    counts = [1, 5000, 100, 4]
    q("12-12.5", 2, "One large tree feeds 5000 insects. The insects are eaten by 100 small birds, and these by 4 hawks. What is the shape of the pyramid of numbers, from the producer to the top?",
      ["Narrow at the base, widest at the insects, then narrower", "Widest at the base and narrower at each step", "Narrowest at the base and wider at each step", "Equally wide at all steps"],
      "The numbers are 1, 5000, 100 and 4. The tree is a single organism, so the base is narrow, but its huge size lets it feed thousands of insects. A pyramid of energy for the same food chain would be upright.",
      only(counts.index(max(counts)) == 1 and counts[1] > counts[2] > counts[3], counts == sorted(counts, reverse=True), counts == sorted(counts), len(set(counts)) == 1))
    q("12-12.5", 2, "A sparrow eats seeds in the morning and insects that feed on plants in the evening. What problem does it show for the use of ecological pyramids?",
      ["One species can belong to two trophic levels", "A bird cannot be a consumer of plants", "A sparrow loses no energy as heat", "Birds cannot be counted in a pyramid"],
      "When it eats seeds the sparrow is a primary consumer, at the second trophic level. When it eats plant-eating insects it is a secondary consumer, at the third. Ecological pyramids assume a simple food chain with each species at one level. They also leave out saprophytes.",
      "NCERT 12-12.5: a sparrow is a primary consumer when it eats seeds, fruits, peas, and a")

    # 13 Biodiversity and Conservation
    q("12-13.2", 2, "Three people give reasons for saving a forest.\nP: It gives us timber, fruits and medicines.\nQ: Its insects pollinate crops, and its trees release oxygen.\nR: Every species has a right to live, whether or not it is useful to us.\nWhich kinds of argument are these?",
      ["P narrowly utilitarian, Q broadly utilitarian, R ethical", "P broadly utilitarian, Q narrowly utilitarian, R ethical", "P narrowly utilitarian, Q ethical, R broadly utilitarian", "P ethical, Q broadly utilitarian, R narrowly utilitarian"],
      "Direct products that people use or sell are the narrowly utilitarian reason. Services of the ecosystem, such as pollination and oxygen, are the broadly utilitarian reason. The intrinsic value of each species, apart from any use, is the ethical reason.",
      "NCERT 12-13.2: utilitarian, broadly utilitarian, and ethical")
