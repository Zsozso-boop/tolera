# -*- coding: utf-8 -*-
"""Builds data.json for the Tolera app.
Every numeric value below comes from a source fetched during research (see SOURCES).
Where no reliable number was found, the value is left empty and the app shows
"Nincs megbízhatóan meghatározott adat".
Rating codes: g = green, y = yellow, o = orange, r = red, u = no reliable data (grey).
Evidence levels (lvl): 1 measured, 2 reliable database/regulation, 3 professional
recommendation, 4 limited evidence, 5 not sufficiently clarified.
"""
import json, re

ACCESSED = "2026-12-09"

SOURCES = {
 "S1": dict(t="Sánchez-Pérez S. et al.: Biogenic Amines in Plant-Origin Foods: Are They Frequently Underestimated in Low-Histamine Diets?", pub="Foods 7(12):205", y="2018", url="https://doi.org/10.3390/foods7120205", l=1, kind="pubmed"),
 "S2": dict(t="Sánchez-Pérez S. et al.: Low-Histamine Diets: Is the Exclusion of Foods Justified by Their Histamine Content?", pub="Nutrients 13(5):1395", y="2021", url="https://doi.org/10.3390/nu13051395", l=1, kind="pubmed"),
 "S3": dict(t="EFSA BIOHAZ Panel: Scientific Opinion on risk based control of biogenic amine formation in fermented foods", pub="EFSA Journal 9(10):2393", y="2011", url="https://doi.org/10.2903/j.efsa.2011.2393", l=1, kind="efsa"),
 "S4": dict(t="Commission Regulation (EU) No 1019/2013 amending Regulation (EC) No 2073/2005 as regards histamine in fishery products", pub="EUR-Lex", y="2013", url="https://eur-lex.europa.eu/eli/reg/2013/1019/oj", l=2, kind="law"),
 "S5": dict(t="SIGHI – Swiss Interest Group Histamine Intolerance: Histamine Elimination Diet (leaflet)", pub="histaminintoleranz.ch", y="2021", url="https://www.histaminintoleranz.ch/downloads/SIGHI-Leaflet_HistamineEliminationDiet.pdf", l=3, kind="pro"),
 "S6": dict(t="Dr. Balaicza Erika: Étkezési tanácsok hisztamin intoleránsoknak / A rejtélyes hisztamintúlérzékenység", pub="balaicza.hu", y="2013", url="https://balaicza.hu/etkezesi-tanacsok-hisztamin-intoleransoknak/", l=3, kind="pro"),
 "S7": dict(t="Monash University FODMAP: High and low FODMAP foods", pub="monashfodmap.com", y="", url="https://www.monashfodmap.com/about-fodmap-and-ibs/high-and-low-fodmap-foods", l=3, kind="monash"),
 "S8": dict(t="Monash FODMAP Team: Avocado and FODMAPs – a smashing new discovery (perseitol)", pub="monashfodmap.com blog", y="2024", url="https://monashfodmap.com/blog/avocado-and-fodmaps-a-smashing-new-discovery/", l=3, kind="monash"),
 "S9": dict(t="Varney J. et al.: FODMAPs: food composition, defining cutoff values and international application", pub="J Gastroenterol Hepatol 32 Suppl 1:53-61", y="2017", url="https://doi.org/10.1111/jgh.13698", l=1, kind="pubmed"),
 "S10": dict(t="Yao C.K. et al.: Dietary sorbitol and mannitol: food content and distinct absorption patterns between healthy individuals and patients with IBS", pub="J Hum Nutr Diet 27 Suppl 2:263-75", y="2014", url="https://doi.org/10.1111/jhn.12144", l=1, kind="pubmed"),
 "S11": dict(t="Muir J.G. et al.: Measurement of short-chain carbohydrates in common Australian vegetables and fruits by HPLC", pub="J Agric Food Chem 57(2):554-65", y="2009", url="https://doi.org/10.1021/jf802700e", l=1, kind="pubmed"),
 "S12": dict(t="Walker R.P. et al.: Sugar metabolism in the stone fruits (Prunus) – Table 1, ripe flesh sugar and sorbitol contents", pub="Front Plant Sci 11:549921", y="2020", url="https://doi.org/10.3389/fpls.2020.549921", l=1, kind="pubmed"),
 "S13": dict(t="HPLC analysis of sugars (incl. sorbitol) and organic acids in 18 European and 4 Asian pear cultivars", pub="University repository (core.ac.uk)", y="", url="https://core.ac.uk/download/78480946.pdf", l=1, kind="uni"),
 "S14": dict(t="Castro S.B., DeJong T.M.: Soluble solid assessment of California Prunus domestica germplasm", pub="Acta Horticulturae 1260:221-228", y="2019", url="https://ishs.org/ishs-article/1260_35/", l=1, kind="uni"),
 "S15": dict(t="TU München, Klinikum rechts der Isar – Institut für Ernährungsmedizin: Glukose- und Fruktosegehalt von Obst (Souci-Fachmann-Kraut alapján)", pub="PDF", y="2016", url="https://www.deutsche-apotheker-zeitung.de/_Resources/Persistent/7/6/6/4/7664fa8c08ebc374fed5fa3562bdf64ba8c626eb/verhaeltniss_fruktose_glukose.pdf", l=2, kind="db"),
 "S16": dict(t="TU München, Klinikum rechts der Isar: Patienteninformation – Essen und Trinken bei Fruktosemalabsorption", pub="PDF", y="2022", url="https://mri.tum.de/sites/default/files/2023-06/essen-und-trinken-bei-fruktosemalabsorption.pdf", l=3, kind="pro"),
 "S17": dict(t="Fructose and glucose content of foods (Bundeslebensmittelschlüssel / EBISpro alapján) – táblázat", pub="Exploration of Medicine", y="", url="https://ceshi.explorationpub.com/Journals/Tables/10055/T1", l=2, kind="db"),
 "S18": dict(t="EFSA FAF Panel: Re-evaluation of erythritol (E 968) as a food additive", pub="EFSA Journal 21(12):e8430", y="2023", url="https://doi.org/10.2903/j.efsa.2023.8430", l=1, kind="efsa"),
 "S19": dict(t="Regulation (EU) No 1169/2011, Annex III – foods with >10% added polyols: 'excessive consumption may produce laxative effects'", pub="EUR-Lex", y="2011", url="https://eur-lex.europa.eu/eli/reg/2011/1169/oj", l=2, kind="law"),
 "S20": dict(t="NIDDK (NIH): Eating, Diet & Nutrition for Indigestion", pub="niddk.nih.gov", y="", url="https://www.niddk.nih.gov/health-information/digestive-diseases/indigestion-dyspepsia/eating-diet-nutrition", l=3, kind="pro"),
 "S21": dict(t="Michigan Medicine, Division of Gastroenterology: Nutrition for Patients with Gastritis", pub="med.umich.edu", y="", url="https://med.umich.edu/1libr/Gastro/NutritionforPatientswithGastritis.pdf", l=3, kind="uni"),
 "S22": dict(t="Council Directive 2001/111/EC – glucose-fructose vs fructose-glucose syrup naming", pub="EUR-Lex", y="2001", url="https://eur-lex.europa.eu/eli/dir/2001/111/oj", l=2, kind="law"),
 "S23": dict(t="Lenhart A., Chey W.D.: A Systematic Review of the Effects of Polyols on Gastrointestinal Health and IBS", pub="Adv Nutr 8(4):587-596", y="2017", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC5508768", l=1, kind="pubmed"),
 "S24": dict(t="Visciano P. et al.: Biogenic amines in raw and processed seafood", pub="Front Microbiol 3:188", y="2012", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC3366335", l=1, kind="pubmed"),
 "S25": dict(t="FSAI – Food Safety Authority of Ireland: Histamine in Fish and Fishery Products", pub="fsai.ie", y="", url="https://www.fsai.ie/Business-Advice/Running-a-Food-Business/Food-Safety-and-Hygiene/Chemicals-in-food/Histamine-in-Fish-and-Fishery-Products", l=2, kind="gov"),
 "S26": dict(t="Filderklinik: Fruktoseintoleranz – Patienteninformation (szorbit rontja a fruktóz felszívódását)", pub="PDF", y="", url="https://www.Filderklinik.de/fileadmin/default/mediapool/02_medizin/privatambulanz/downloads-schwerpunkte/Fruktoseintoleranz.pdf", l=3, kind="pro"),
 "S27": dict(t="Monosaccharide and net fructose content of common foods (USDA-alapú táblázat; agávé ~90% fruktóz)", pub="PMC3471321, Table 1", y="", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC3471321/table/T1", l=2, kind="db"),
 "S28": dict(t="Open Food Facts – közösségi termékadatbázis (termékoldal)", pub="openfoodfacts.org", y="", url="https://hu.openfoodfacts.org/", l=4, kind="community"),
}

GASTRO_SRC = ["S20", "S21"]

def X(r, c=None, v=None, s=(), l=3, b=None, hu=None, en=None, fg=None):
    d = {"r": r}
    if c: d["c"] = c
    if v: d["v"] = v
    if s: d["src"] = list(s)
    d["lvl"] = l
    if b: d["b"] = b
    if hu: d["t"] = {"hu": hu, "en": en or hu}
    if fg: d["fg"] = fg
    return d

def G(r, tags=(), hu=None, en=None):
    d = {"r": r, "tags": list(tags), "src": GASTRO_SRC, "lvl": 3}
    if hu: d["t"] = {"hu": hu, "en": en or hu}
    return d

FOODS = []
def F(id, cat, hu, en, syn, h, s, f, g, p=None, nhu=None, nen=None):
    d = {"id": id, "cat": cat, "n": {"hu": hu, "en": en}, "syn": syn, "h": h, "s": s, "f": f, "g": g}
    if p: d["p"] = p
    if nhu: d["note"] = {"hu": nhu, "en": nen or nhu}
    FOODS.append(d)

# shorthand builders -------------------------------------------------------
def hND(v=None, s=("S1",), l=1, b="raw", hu=None, en=None): return X("g", "hND", v, s, l, b, hu, en)
def hLib(v=None, s=("S1", "S5"), l=4, hu=None, en=None): return X("y", "hLib", v, s, l, "raw", hu, en)
def hTol(s=("S5",), l=3, hu=None, en=None): return X("g", "hTol", None, s, l, None, hu, en)
def hList(s=("S5",), l=4, r="y", hu=None, en=None): return X(r, "hList", None, s, l, None, hu, en)
def hU(): return X("u", "hNoData", l=5)
def sNone(s=(), l=4, hu=None, en=None): return X("g", "sNone", None, s, l, None, hu, en)
def sMonLow(): return X("g", "sMonLow", None, ("S7",), 3)
def sAnimal(): return X("g", "sAnimal", None, (), 2)
def sU(): return X("u", "sNoData", l=5)
def fNone(s=(), l=4, fg=None, hu=None, en=None): return X("g", "fNone", None, s, l, None, hu, en, fg)
def fVeg(): return X("g", "fVegLow", None, ("S16",), 3)
def fAnimal(): return X("g", "fAnimal", None, (), 2)
def fU(): return X("u", "fNoData", l=5)
def fFr(r="y", s=("S7",), l=3, hu=None, en=None): return X(r, "fFructan", None, s, l, None, hu, en)
def soufg(fr, gl): return [fr, gl]
def fFG(fr, gl, r=None, s=("S15",), l=2, b="raw", c=None, hu=None, en=None):
    ex = round(fr - gl, 2)
    if r is None:
        r = "r" if ex >= 1.0 else ("y" if ex > 0.4 else "g")
    if c is None:
        c = "fExcess" if ex > 0.4 else ("fHighTot" if fr >= 6 else "fBal")
    return X(r, c, None, s, l, b, hu, en, fg=[fr, gl])

# ==================================================================== FRUITS
F("alma", "fruit", "Alma", "Apple", ["apple", "apples", "almák", "Apfel", "piros alma", "zöld alma"],
  hND(hu="Almalében nem volt kimutatható hisztamin. A SIGHI jól tolerálhatónak tartja; a Balaicza-féle lista viszont kerülendőként említi – ez nem mérésen alapul.",
      en="No histamine detected in apple juice. SIGHI rates it well tolerated; the Balaicza list mentions it as to avoid – not based on measurements.", s=("S1", "S5", "S6")),
  X("r", "sHigh", None, ("S7",), 3, hu="A Monash szerint gazdag szorbitforrás. Pontos, ellenőrzött szorbitérték az alkalmazásban nincs.", en="Monash names apple as a rich sorbitol source. No verified numeric sorbitol value in the app."),
  fFG(5.7, 2.0), G("y", ["raw", "insol", "acid"], "Nyersen, héjjal több oldhatatlan rost és sav; párolva, sütve, héj nélkül kíméletesebb.", "Raw with skin: more insoluble fibre and acid; stewed/baked and peeled is gentler."), p=150)
F("almale", "drink", "Almalé (100%)", "Apple juice (100%)", ["apple juice", "almalé", "Apfelsaft", "almalé sűrítmény", "almaital"],
  hND(v="n.d.", hu="Almalében a vizsgált mintákban nem volt kimutatható hisztamin.", en="No histamine detected in the apple juice samples analysed.", b="proc"),
  X("y", "sMod", None, ("S7",), 4, hu="Az almában lévő szorbit a lébe is átkerül; a Monash az almalevet magas FODMAP-tartalmúnak sorolja. Mennyiség nem ismert.", en="Apple sorbitol passes into the juice; Monash lists apple juice as high FODMAP. Amount not known."),
  fFG(6.8, 2.4, s=("S17", "S7"), b="juice"), G("y", ["acid", "sugar"]), p=250)
F("korte", "fruit", "Körte", "Pear", ["pear", "Birne", "körték", "vilmoskörte"],
  hList(s=("S5", "S6"), hu="A SIGHI és a Balaicza-féle lista kerülendőként említi (feltételezett felszabadító hatás). Mért hisztaminadat nincs; a hatás emberben nem igazolt.", en="Listed as to avoid by SIGHI and Balaicza (assumed liberator). No measured histamine; effect not proven in humans."),
  X("r", "sHigh", "1.25–2.49 g/100 g", ("S13", "S7"), 1, "raw", hu="Európai körtefajtákban mért szorbit 12,5–24,9 g/kg – kifejezetten magas.", en="Sorbitol measured at 12.5–24.9 g/kg in European pear cultivars – distinctly high."),
  fFG(6.8, 1.7), G("y", ["raw", "insol"]), p=170)
F("banan", "fruit", "Banán", "Banana", ["banana", "Banane", "banánok"],
  hLib(v="n.d. (n=8)", s=("S1", "S5", "S6")),
  sNone(), fFG(3.4, 3.5), G("g", ["bland", "sol"], "Érett banán általában kíméletes, könnyen emészthető.", "Ripe banana is usually gentle and easy to digest."), p=120)
F("narancs", "fruit", "Narancs", "Orange", ["orange", "Orange", "Apfelsine", "narancsok"],
  hLib(v="n.d. (n=12)", s=("S1", "S5", "S6")), sMonLow(), fFG(2.5, 2.3, s=("S15", "S7")),
  G("y", ["acid"]), p=150)
F("mandarin", "fruit", "Mandarin", "Mandarin / tangerine", ["tangerine", "clementine", "klementin", "Mandarine"],
  hLib(v="n.d.–5.76 mg/kg (n=21)", s=("S1", "S5")), sMonLow(), fFG(1.3, 1.7, s=("S15", "S7")), G("y", ["acid"]), p=80)
F("citrom", "fruit", "Citrom", "Lemon", ["lemon", "Zitrone", "citromlé", "lemon juice", "lime", "lime"],
  hLib(v="n.d. (n=3)", s=("S1", "S5", "S6")), sNone(), fFG(1.3, 1.4), G("y", ["acid"], "Erősen savas; kis mennyiségben (ízesítésre) általában elfogadható.", "Strongly acidic; small amounts for flavouring are usually acceptable."), p=10)
F("grapefruit", "fruit", "Grapefruit", "Grapefruit", ["grépfrút", "Pampelmuse"],
  hLib(v="n.d. (n=2)", s=("S1", "S5")), sNone(), fFG(2.1, 2.4), G("y", ["acid"]), p=150,
  nhu="Sok gyógyszerrel kölcsönhat – ha gyógyszert szedsz, kérdezd meg a gyógyszerészt.", nen="Interacts with many medicines – ask your pharmacist if you take any.")
F("eper", "fruit", "Eper", "Strawberry", ["strawberry", "strawberries", "Erdbeere", "szamóca"],
  hLib(v="n.d. (n=9)", s=("S1", "S2", "S5", "S6")), sNone(), fFG(2.2, 2.2), G("g", ["sol"]), p=150)
F("malna", "fruit", "Málna", "Raspberry", ["raspberry", "Himbeere"],
  hList(s=("S5",)), sU(), fFG(2.0, 1.8), G("y", ["insol"], "Apró magjai miatt irritált bélnek kevésbé kíméletes.", "Small seeds make it less gentle for an irritated gut."), p=100)
F("afonya", "fruit", "Kék áfonya", "Blueberry", ["blueberry", "blueberries", "Heidelbeere", "áfonya"],
  hTol(), sMonLow(), fFG(3.3, 2.5, r="y", s=("S15", "S7"), hu="Kevés többletfruktóz (~0,8 g/100 g); a Monash szerint szokásos kis adagban alacsony FODMAP-tartalmú.", en="Small excess fructose (~0.8 g/100 g); Monash rates usual small servings as low FODMAP."),
  G("g", []), p=100)
F("szeder", "fruit", "Szeder", "Blackberry", ["blackberry", "Brombeere"], hTol(), sU(), fFG(3.1, 2.9), G("y", ["insol"]), p=100)
F("ribizli", "fruit", "Ribizli", "Currant", ["currant", "redcurrant", "Johannisbeere", "feketeribizli", "piros ribizli"], hTol(), sU(), fFG(2.5, 2.0), G("y", ["acid"]), p=80)
F("egres", "fruit", "Egres", "Gooseberry", ["gooseberry", "Stachelbeere"], hU(), sU(), fFG(3.3, 3.0), G("y", ["acid"]), p=80)
F("cseresznye", "fruit", "Cseresznye", "Sweet cherry", ["cherry", "cherries", "Kirsche", "Kirschen"],
  hTol(), X("r", "sHigh", "1.4–4.0 g/100 g", ("S12", "S7"), 1, "raw", hu="Édes cseresznye húsában 14–40 mg/g szorbitot mértek (fajtától függően).", en="14–40 mg/g sorbitol measured in sweet cherry flesh (cultivar-dependent)."),
  fFG(6.3, 7.1, r="y", c="fConflict", s=("S15", "S12", "S7"), hu="A mért adatok szerint a glükóz kicsit több a fruktóznál, de az összes fruktóz magas (6,3 g/100 g), a Monash pedig a többletfruktóz-források közé sorolja. A források eltérnek.", en="Measured glucose slightly exceeds fructose, but total fructose is high (6.3 g/100 g) and Monash lists cherries among excess-fructose sources. Sources disagree."),
  G("y", ["ferm"]), p=100)
F("meggy", "fruit", "Meggy", "Sour cherry", ["sour cherry", "morello", "Sauerkirsche", "Weichsel"],
  hU(), X("r", "sHigh", "1.4–4.3 g/100 g", ("S12",), 1, "raw", hu="Meggyfajtákban 14–43 mg/g szorbit volt mérhető.", en="14–43 mg/g sorbitol measured in sour cherry lines."),
  fFG(4.3, 5.2, s=("S12",), l=1), G("y", ["acid"]), p=100)
F("oszibarack", "fruit", "Őszibarack", "Peach", ["peach", "Pfirsich", "barack"],
  hTol(), X("r", "sHigh", "0.8–0.93 g/100 g", ("S12", "S7"), 1, "raw", hu="Érett őszibarackban 8–9,3 mg/g szorbitot mértek; a Monash a jelentős szorbitforrások közé sorolja.", en="8–9.3 mg/g sorbitol measured in ripe peach; Monash lists peach as a notable sorbitol source."),
  fFG(1.2, 1.0, r="y", c="fExcess", s=("S15", "S11"), hu="Kis többletfruktóz; HPLC-mérés szerint (Muir 2009) a magvaváló/kötött őszibarackban a fruktóz meghaladja a glükózt.", en="Small excess fructose; HPLC (Muir 2009) found fructose exceeding glucose in clingstone peach."),
  G("g", ["sol"]), p=150)
F("nektarin", "fruit", "Nektarin", "Nectarine", ["nectarine", "Nektarine"],
  X("g", "hTol", None, ("S5",), 4, hu="Az őszibarack változata, amelyet a SIGHI jól tolerálhatónak tart; külön adat nincs.", en="A peach variety; SIGHI rates peach as well tolerated; no separate data."),
  X("r", "sHigh", "0.27 g/100 g (1 fajta)", ("S12", "S7"), 3, "raw", hu="Egy fajtában 2,7 mg/g szorbitot mértek; a Monash a magas FODMAP-tartalmú gyümölcsök közé sorolja.", en="2.7 mg/g sorbitol measured in one cultivar; Monash lists nectarines as high FODMAP."),
  fFG(1.7, 1.7), G("g", []), p=140)
F("sargabarack", "fruit", "Sárgabarack", "Apricot", ["apricot", "Aprikose", "kajszi", "kajszibarack"],
  hTol(), X("y", "sMod", "0.17–0.28 g/100 g", ("S12",), 1, "raw", hu="Mért szorbit 1,7–2,8 mg/g. Aszalva többszörösére koncentrálódik.", en="Measured sorbitol 1.7–2.8 mg/g. Becomes several-fold concentrated when dried."),
  fFG(0.9, 1.7), G("g", []), p=120)
F("szilva", "fruit", "Szilva", "Plum", ["plum", "plums", "Pflaume", "Zwetschge", "besztercei szilva"],
  hLib(v="n.d.", s=("S1",), hu="Mérések szerint nem kimutatható; egyes szerzők „endogén hisztaminfelszabadítónak” tartják, de a mennyiségi adatok nem indokolják a kizárását.", en="Not detected in measurements; some authors call it an 'endogenous histamine releaser', but amine levels do not justify exclusion."),
  X("r", "sHigh", "0.8–9.8 g/100 g (európai szilva, fajtafüggő); japán szilva 2.5 g/100 g", ("S14", "S12", "S7"), 1, "raw", hu="Az egyik legjelentősebb természetes szorbitforrás; a fajta erősen befolyásolja.", en="One of the most significant natural sorbitol sources; strongly cultivar-dependent."),
  fFG(2.0, 3.3), G("y", ["ferm"], "Hashajtó hatású lehet (szorbit, rost).", "May be laxative (sorbitol, fibre)."), p=100)
F("aszalt_szilva", "fruit", "Aszalt szilva", "Prune (dried plum)", ["prune", "prunes", "Trockenpflaume", "aszaltszilva"],
  hU(), X("r", "sHigh", "a friss szilvánál koncentráltabb (friss: 0.8–9.8 g/100 g)", ("S14", "S7"), 2, "dried", hu="Szárítással a szorbit koncentrálódik; pontos, ellenőrzött érték az alkalmazásban nincs.", en="Drying concentrates sorbitol; no verified exact value in the app."),
  X("r", "fDried", None, ("S7",), 3, "dried", hu="A Monash szerint az aszalt gyümölcsök a többletfruktóz fő forrásai közé tartoznak.", en="Monash lists dried fruit among the main excess-fructose sources."),
  G("r", ["ferm", "insol"], "Kifejezetten hashajtó hatású.", "Distinctly laxative."), p=40)
F("szolo", "fruit", "Szőlő", "Grapes", ["grapes", "grape", "Weintrauben", "csemegeszőlő"],
  hU(), sU(), fFG(7.1, 7.1, r="y", c="fHighTot"), G("g", []), p=100)
F("mazsola", "fruit", "Mazsola", "Raisins", ["raisins", "sultanas", "Rosinen", "szultánmazsola"],
  hU(), sU(), fFG(33, 32, r="r", c="fDried", s=("S15", "S7"), b="dried", hu="Nagyon magas összes fruktóz (33 g/100 g); a Monash az aszalt gyümölcsöket a többletfruktóz-források közé sorolja.", en="Very high total fructose (33 g/100 g); Monash lists dried fruit among excess-fructose sources."),
  G("y", ["sugar"]), p=30)
F("gorogdinnye", "fruit", "Görögdinnye", "Watermelon", ["watermelon", "Wassermelone", "dinnye"],
  hTol(hu="A SIGHI a dinnyét jól tolerálhatónak tartja.", en="SIGHI rates melon as well tolerated."), sU(),
  fFG(3.9, 2.0, s=("S15", "S7")), G("g", []), p=250)
F("sargadinnye", "fruit", "Sárgadinnye (cantaloupe)", "Cantaloupe / rockmelon", ["cantaloupe", "rockmelon", "melon", "Honigmelone", "mézdinnye"],
  hTol(), sMonLow(), X("g", "fMonLow", None, ("S7", "S15"), 3, hu="A Monash alacsony FODMAP-tartalmúnak sorolja; mézdinnyében 1,3 g fruktóz / 1,6 g glükóz (100 g).", en="Monash rates it low FODMAP; honeydew has 1.3 g fructose / 1.6 g glucose per 100 g.", fg=[1.3, 1.6]),
  G("g", []), p=150)
F("mango", "fruit", "Mangó", "Mango", ["mango", "Mango"], hTol(), sU(), fFG(2.5, 0.8, s=("S15", "S7")), G("g", []), p=100)
F("ananasz", "fruit", "Ananász", "Pineapple", ["pineapple", "Ananas"],
  hLib(v="friss: n.d.; ananászlé: 2.44 mg/kg (n.d.–4.61)", s=("S1", "S5", "S6")), sMonLow(),
  fFG(2.4, 2.1, r="g", s=("S15", "S7"), hu="Kis többletfruktóz (0,3 g/100 g); a Monash alacsony FODMAP-tartalmúnak sorolja.", en="Small excess fructose (0.3 g/100 g); Monash rates it low FODMAP."),
  G("y", ["acid"]), p=140)
F("kivi", "fruit", "Kivi", "Kiwifruit", ["kiwi", "kiwifruit"],
  hLib(v="n.d. (n=13); másik vizsgálat: 1.9 mg/kg", s=("S1", "S5", "S6")), sMonLow(),
  fFG(4.6, 4.3, r="g", s=("S15", "S7")), G("y", ["acid"]), p=75)
F("papaya", "fruit", "Papaya", "Papaya", ["papaja", "Papaya"], hLib(v="n.d. (n=6)", s=("S2", "S5")), sU(), fFG(2.4, 2.5), G("g", []), p=100)
F("avokado", "fruit", "Avokádó", "Avocado", ["avocado", "Avocado", "guacamole"],
  X("y", "hConflict", "n.d. (n=5); egy másik vizsgálat: 23 mg/kg", ("S1", "S5"), 1, "raw", hu="A Sánchez-Pérez-áttekintés a jelentős hisztaminforrások közé sorolja, de a saját mintáikban nem volt kimutatható – a mérések ellentmondásosak. A SIGHI kerülendőnek tartja.", en="The Sánchez-Pérez review lists it among significant sources, yet their own samples showed none – data conflict. SIGHI lists it to avoid."),
  X("y", "sPerseitol", None, ("S8",), 3, hu="A Monash 2024-es újramérése szerint a korábban szorbitnak hitt anyag valójában perszeitol, amelynek hatása kevéssé ismert; nagyobb adagban továbbra is óvatosság javasolt.", en="Monash's 2024 re-testing showed the compound thought to be sorbitol is perseitol, whose effect is poorly known; caution with larger servings remains advised."),
  fFG(0.2, 0.1, r="g", c="fNone"), G("y", ["fat"]), p=50)
F("fuge_aszalt", "fruit", "Füge (aszalt)", "Dried fig", ["fig", "figs", "Feige", "füge"],
  hU(), sU(), fFG(23.5, 26, r="y", c="fDried", s=("S15", "S7"), b="dried", hu="A glükóz kissé több, de az összes cukor nagyon magas, és a Monash az aszalt gyümölcsöket magas FODMAP-tartalmúnak sorolja.", en="Glucose slightly exceeds fructose, but total sugar is very high and Monash lists dried fruit as high FODMAP."),
  G("y", ["insol", "ferm"]), p=30)
F("datolya", "fruit", "Datolya (aszalt)", "Dates (dried)", ["dates", "date", "Dattel", "medjool"],
  hU(), sU(), fFG(25, 25, r="y", c="fDried", s=("S15", "S7"), b="dried", hu="Kiegyenlített arány, de nagyon magas összes fruktóz; aszalt gyümölcsként a Monash magas FODMAP-nak sorolja.", en="Balanced ratio but very high total fructose; as dried fruit Monash rates it high FODMAP."),
  G("y", ["sugar"]), p=30)
F("kaki", "fruit", "Kaki (datolyaszilva)", "Persimmon (kaki)", ["persimmon", "kaki", "Kaki", "sharon"],
  hTol(), sU(), fFG(8.0, 7.0, r="y"), G("g", []), p=150)
F("licsi", "fruit", "Licsi", "Lychee", ["lychee", "litchi", "Litschi"], hTol(), sU(), fFG(3.2, 5.0), G("g", []), p=80)
F("granatalma", "fruit", "Gránátalma", "Pomegranate", ["pomegranate", "Granatapfel"], hU(), sU(), fFG(7.9, 7.2, r="y"), G("y", ["insol"]), p=80)
F("maracuja", "fruit", "Maracuja (golgotavirág)", "Passion fruit", ["passion fruit", "Maracuja", "passiógyümölcs"], hU(), sU(), fFG(2.8, 3.6), G("y", ["insol"]), p=40)
F("rebarbara", "fruit", "Rebarbara", "Rhubarb", ["rhubarb", "Rhabarber"], hU(), sU(), fFG(0.4, 0.4, c="fNone"), G("y", ["acid"]), p=100)
F("kokusz", "fruit", "Kókusz (hús, reszelék)", "Coconut (flesh, desiccated)", ["coconut", "Kokos", "kókuszreszelék", "kókuszdió"],
  hList(s=("S5",), hu="A SIGHI a kókuszt és kókusztermékeket kerülendőnek tartja; mért adat nincs.", en="SIGHI lists coconut and coconut products to avoid; no measured data."),
  sU(), fU(), G("y", ["fat", "insol"]), p=30)
F("vorosafonya", "fruit", "Vörös áfonya (tőzegáfonya)", "Cranberry", ["cranberry", "cranberries", "Cranberry", "tőzegáfonya"],
  hTol(), sU(), fU(), G("y", ["acid"]), p=40,
  nhu="Szárított, édesített formában gyakran hozzáadott cukrot (néha fruktózszirupot) tartalmaz – nézd meg az összetevőket.", nen="Dried sweetened versions often contain added sugar (sometimes fructose syrup) – check the label.")

# ==================================================================== VEGETABLES
F("paradicsom", "veg", "Paradicsom", "Tomato", ["tomato", "tomatoes", "Tomate", "koktélparadicsom", "cherry tomato"],
  X("r", "hHigh", "átlag 2.51 mg/kg (n.d.–17.07; n=53); más vizsgálatok: 6 és 22 mg/kg", ("S1", "S2", "S5", "S6"), 1, "raw",
    hu="A Sánchez-Pérez 2018-as áttekintés szerint a négy jelentős hisztamintartalmú növényi élelmiszer egyike; mintánként erősen ingadozik, és szinte minden szakmai lista kerülendőnek tartja.",
    en="Per the 2018 Sánchez-Pérez review, one of only four plant foods with significant histamine; highly variable between samples, and nearly all professional lists advise avoiding it."),
  X("g", "sNone", None, ("S7",), 4, hu="A Monash nem sorolja a poliolforrások közé; mért szorbitadat az alkalmazásban nincs.", en="Monash does not list it as a polyol source; no measured sorbitol data in the app."),
  X("y", "fNoData", None, (), 4, hu="Ellenőrzött fruktóz/glükóz érték az alkalmazásban nincs. Szószként, sűrítményként a cukrok koncentrálódnak – nagy adagnál óvatosan.", en="No verified fructose/glucose value in the app. In sauces and concentrates sugars become concentrated – caution with large servings."),
  G("y", ["acid"], "Savassága miatt az érzékeny, irritált gyomrot irritálhatja (reflux).", "Its acidity may irritate a sensitive stomach (reflux)."), p=120)
F("paradicsom_suritmeny", "sauce", "Paradicsompüré / -sűrítmény", "Tomato paste / passata", ["tomato paste", "passata", "Tomatenmark", "sűrített paradicsom", "zúzott paradicsom", "paradicsomszósz alap"],
  X("y", "hMod", "zúzott paradicsom: 1.22 mg/kg (n=3); más vizsgálat: 2 mg/kg", ("S1", "S5"), 1, "proc", hu="A feldolgozott paradicsomtermékekben mért hisztamin alacsony, de a szakmai listák a paradicsomot általában kerülendőnek tartják.", en="Measured histamine in processed tomato is low, but professional lists generally advise avoiding tomato."),
  X("g", "sNone", None, (), 4), X("y", "fNoData", None, (), 4, hu="Sűrítményben a természetes cukrok koncentráltak; ellenőrzött érték nincs.", en="Natural sugars are concentrated; no verified value."),
  G("y", ["acid"]), p=30)
F("ketchup", "sauce", "Ketchup", "Ketchup", ["ketchup", "catsup", "Tomatenketchup", "paradicsomszósz"],
  X("y", "hMod", "0.37 mg/kg (n.d.–1.11; n=3); más vizsgálat: 22 mg/kg", ("S1", "S5"), 1, "proc", hu="A mért értékek többnyire alacsonyak, de egy vizsgálatban 22 mg/kg-ot találtak; ecetet is tartalmaz. Egyéni tolerancia.", en="Measured values are mostly low, but one study found 22 mg/kg; it also contains vinegar. Individual tolerance."),
  X("g", "sNone", None, (), 4, hu="Cukorral készült változatban nem jellemző; „light” változatokban édesítőszer lehet – nézd meg a címkét.", en="Not typical in sugar-sweetened versions; 'light' versions may contain sweeteners – check the label."),
  X("y", "fSucrose", None, (), 4, hu="Hozzáadott cukrot (néha almalevet vagy glükóz-fruktóz szirupot) tartalmaz – a termék összetevőlistája dönt.", en="Contains added sugar (sometimes apple juice or glucose-fructose syrup) – the product label decides."),
  G("y", ["acid", "sugar"]), p=20)
F("spenot", "veg", "Spenót", "Spinach", ["spinach", "Spinat", "bébispenót", "baby spinach"],
  X("r", "hHigh", "átlag 31.77 mg/kg (9.46–69.71; n=18)", ("S1", "S2"), 1, "raw", hu="Mérésekkel igazoltan jelentős hisztamintartalom. Főzéskor kb. 83%-a a főzővízbe kerül (a vizet öntsd le).", en="Measured significant histamine. Boiling moves about 83% into the cooking water (discard the water)."),
  sNone(), fFG(0.1, 0.1, r="g", c="fNone", s=("S17",)), G("g", ["cooked", "sol"], "Főzve kíméletes; nyersen nagyobb mennyiségben nehezebben emészthető.", "Gentle when cooked; harder to digest raw in large amounts."), p=100)
F("padlizsan", "veg", "Padlizsán", "Eggplant / aubergine", ["eggplant", "aubergine", "Aubergine", "tojásgyümölcs", "ajvár"],
  X("r", "hHigh", "átlag 39.42 mg/kg (4.17–100.6; n=23)", ("S1", "S2"), 1, "raw", hu="A legmagasabb mért hisztamintartalmú zöldségek egyike; 10 perc forralás csak 11–14%-kal csökkenti.", en="Among the vegetables with the highest measured histamine; boiling 10 min reduces it by only 11–14%."),
  X("g", "sMonLow", None, ("S7",), 3), X("g", "fMonLow", None, ("S7",), 3),
  G("y", ["fried"], "Olajban sütve sok zsírt szív magába; párolva, sütőben kíméletesebb.", "Absorbs a lot of fat when fried; steamed or oven-baked is gentler."), p=75)
F("burgonya", "veg", "Burgonya", "Potato", ["potato", "potatoes", "krumpli", "Kartoffel", "főtt krumpli"],
  hND(v="n.d. (n=10)"), sMonLow(), fFG(0.2, 0.2, r="g", c="fNone", s=("S17",)),
  G("g", ["bland", "cooked"], "Főzve, pürésítve kifejezetten kíméletes; sült/rántott formában nem.", "Boiled or mashed it is very gentle; fried is not."), p=200)
F("sargarepa", "veg", "Sárgarépa", "Carrot", ["carrot", "carrots", "Karotte", "Möhre", "répa"],
  hND(v="n.d. (n=13)", hu="Mérések szerint nem kimutatható. A Balaicza-féle lista kerülendőként említi – ezt mérés nem támasztja alá.", en="Not detected in measurements. The Balaicza list mentions it as to avoid – not supported by measurements.", s=("S1", "S6")),
  sMonLow(), fFG(0.8, 0.8, r="g", c="fBal", s=("S17",)), G("g", ["cooked"]), p=80)
F("cukkini", "veg", "Cukkini", "Zucchini / courgette", ["zucchini", "courgette", "Zucchini"],
  hND(v="n.d. (n=41)"), sNone(), fVeg(), G("g", ["cooked"]), p=100)
F("uborka", "veg", "Uborka (friss)", "Cucumber", ["cucumber", "Gurke", "kígyóuborka", "salátauborka"],
  hND(v="n.d. (n=10)"), sMonLow(), fFG(1.0, 1.0, s=("S17",)), G("g", []), p=100)
F("salata", "veg", "Saláta (fejes, jég)", "Lettuce", ["lettuce", "Salat", "jégsaláta", "fejes saláta", "római saláta"],
  hND(v="n.d. (n=4)"), sMonLow(), fVeg(), G("g", []), p=50)
F("rukkola", "veg", "Rukkola", "Rocket / arugula", ["arugula", "rocket", "Rucola"], hTol(), sNone(), fVeg(), G("g", []), p=30)
F("voroshagyma", "veg", "Vöröshagyma", "Onion", ["onion", "onions", "Zwiebel", "hagyma", "lilahagyma", "újhagyma", "spring onion"],
  hND(v="n.d. (n=4)"), sNone(), fFr(), G("y", ["raw", "gas", "ferm"], "Nyersen erősen irritáló és puffasztó; párolva, kis mennyiségben jobban tűrhető.", "Raw it is strongly irritating and gassy; cooked in small amounts it is better tolerated."), p=30)
F("fokhagyma", "veg", "Fokhagyma", "Garlic", ["garlic", "Knoblauch", "fokhagymapor"],
  hTol(hu="A SIGHI a friss és porított fokhagymát jól tolerálhatónak tartja.", en="SIGHI rates fresh and powdered garlic as well tolerated."), sNone(), fFr(),
  G("y", ["raw", "ferm"]), p=5)
F("poreheagyma", "veg", "Póréhagyma", "Leek", ["leek", "Lauch", "Porree", "póré"], hU(), sNone(), fFr(), G("y", ["gas"]), p=50)
F("paprika_piros", "veg", "Paprika (piros, kalifornia)", "Red bell pepper", ["red pepper", "bell pepper", "capsicum", "Paprika rot", "kaliforniai paprika", "pritamin"],
  hND(v="n.d. (n=8)"), sNone(), fFG(3.8, 2.4, r="r", s=("S17", "S7"), hu="Többletfruktóz ~1,4 g/100 g; a Monash a piros paprikát a magas FODMAP-tartalmú zöldségek közé sorolja.", en="Excess fructose ~1.4 g/100 g; Monash lists red capsicum as high FODMAP."),
  G("y", ["raw"], "Nyers héja nehezebben emészthető; hámozva/sütve kíméletesebb.", "Raw skin is harder to digest; peeled/roasted is gentler."), p=100)
F("paprika_zold", "veg", "Paprika (zöld, TV, fehér)", "Green bell pepper", ["green pepper", "TV paprika", "Paprika grün", "fehér paprika"],
  hND(v="n.d. (n=9)"), sMonLow(), fFG(1.3, 1.6, s=("S17", "S7")), G("y", ["raw"]), p=100)
F("chili", "veg", "Csípős paprika / chili", "Chili pepper", ["chili", "chilli", "hot pepper", "Chili", "erőspaprika", "cseresznyepaprika", "jalapeno"],
  hList(s=("S5", "S6"), hu="A SIGHI a csípős fűszereket, a Balaicza-lista a chilit kerülendőnek tartja; mért hisztaminadat nincs.", en="SIGHI lists hot spices and the Balaicza list chili as to avoid; no measured histamine."),
  sU(), fVeg(), G("r", ["spicy"], "A kapszaicin az irritált gyomor-bélrendszert erősen ingerelheti.", "Capsaicin can strongly irritate an irritated GI tract."), p=5)
F("gomba", "veg", "Gomba (csiperke)", "Mushroom (button)", ["mushroom", "mushrooms", "champignon", "Pilz", "Champignon", "csiperke", "laskagomba"],
  hLib(v="csiperke: n.d. (n=11)", s=("S1", "S5"), hu="Mérések szerint nem kimutatható; a SIGHI egyes gombákat (csiperke, vargánya, kucsmagomba) kerülendőnek tart. Csak frissen!", en="Not detected in measurements; SIGHI lists some mushrooms (agaricus, ceps, morels) as to avoid. Fresh only!"),
  X("r", "sMannitol", None, ("S7", "S10"), 3, hu="Mannitot (rosszul felszívódó poliolt) tartalmaz – a Monash szerint fő mannitforrás.", en="Contains mannitol (a poorly absorbed polyol) – a main mannitol source per Monash."),
  fVeg(), G("y", ["insol"]), p=75)
F("karfiol", "veg", "Karfiol", "Cauliflower", ["cauliflower", "Blumenkohl", "karfiolrizs"],
  hND(v="n.d.–1.71 mg/kg (n=3)"),
  X("y", "sMannitol", None, ("S10",), 4, hu="Bizonyos zöldségekben a mannit (poliol) magasabb; a karfiolra az alkalmazásban nincs ellenőrzött érték – egyéni tolerancia.", en="Some vegetables are higher in mannitol (a polyol); no verified value for cauliflower in the app – individual tolerance."),
  fVeg(), G("y", ["gas", "raw"]), p=100)
F("brokkoli", "veg", "Brokkoli", "Broccoli", ["broccoli", "Brokkoli"], hTol(hu="A SIGHI a fel nem sorolt friss és fagyasztott zöldségeket jól tolerálhatónak tartja.", en="SIGHI rates fresh and frozen vegetables not otherwise listed as well tolerated."),
  sNone(), fVeg(), G("y", ["gas"]), p=100)
F("kaposzta", "veg", "Fejes káposzta", "Cabbage", ["cabbage", "Kohl", "Weißkohl", "lila káposzta", "kel", "kelkáposzta"],
  hTol(), sNone(), fVeg(), G("y", ["gas"], "Nagyobb adagban erősen puffaszt.", "Strongly gas-producing in larger portions."), p=100)
F("savanyu_kaposzta", "veg", "Savanyú káposzta", "Sauerkraut", ["sauerkraut", "Sauerkraut", "kimchi", "erjesztett káposzta"],
  X("r", "hFerm", "átlag 43.74 mg/kg (7.36–80.12; n=5)", ("S2", "S5", "S6"), 1, "proc"),
  sNone(), fVeg(), G("y", ["acid", "ferm", "gas"]), p=100)
F("kelbimbo", "veg", "Kelbimbó", "Brussels sprouts", ["brussels sprouts", "Rosenkohl"], hTol(), sNone(),
  X("y", "fFructan", None, (), 4, hu="Fruktánokat tartalmazhat; ellenőrzött érték nincs az alkalmazásban.", en="May contain fructans; no verified value in the app."), G("y", ["gas"]), p=80)
F("sparga", "veg", "Spárga", "Asparagus", ["asparagus", "Spargel", "zöldspárga"],
  hND(v="0.34 mg/kg (n.d.–1.42; n=5)"), sNone(),
  X("r", "fFructan", None, ("S7",), 3, hu="A Monash a magas FODMAP-tartalmú zöldségek közé sorolja (fruktóz/fruktán).", en="Monash lists asparagus as a high-FODMAP vegetable (fructose/fructans)."),
  G("y", ["insol"]), p=80)
F("zoldbab", "veg", "Zöldbab", "Green beans", ["green beans", "string beans", "Bohnen grün", "Fisolen"],
  hND(v="n.d. (n=12)", hu="Mérések szerint nem kimutatható; a SIGHI bizonytalanként („?”) jelöli.", en="Not detected; SIGHI marks it as uncertain ('?').", s=("S1", "S5")),
  sMonLow(), X("g", "fMonLow", None, ("S7",), 3), G("y", ["gas"]), p=80)
F("zoldborso", "veg", "Zöldborsó", "Green peas", ["peas", "green peas", "Erbsen", "borsó", "cukorborsó"],
  hND(v="borsó: n.d.", s=("S1", "S5"), hu="Mérések szerint nem kimutatható; a SIGHI bizonytalanként jelöli.", en="Not detected; SIGHI marks it as uncertain."),
  sNone(), X("y", "fOtherFodmap", None, ("S7",), 3, hu="A Monash magas FODMAP-tartalmúnak sorolja (főleg galakto-oligoszacharidok/fruktánok miatt); szabad fruktózban nem jelentős.", en="Monash rates it high FODMAP (mainly GOS/fructans); not significant in free fructose."),
  G("y", ["gas"]), p=80)
F("cekla", "veg", "Cékla", "Beetroot", ["beetroot", "beet", "Rote Bete", "Rote Beete"], hTol(), sNone(), fFG(0.3, 0.3, r="g", c="fNone", s=("S17",)), G("g", ["cooked"]), p=80)
F("tok", "veg", "Sütőtök / tök", "Pumpkin / squash", ["pumpkin", "squash", "Kürbis", "butternut", "hokkaido", "főzőtök"],
  hND(v="0.28 mg/kg (n.d.–1.90; n=12)", s=("S1", "S6"), hu="Mérések szerint elhanyagolható. A Balaicza-lista kerülendőként említi – ezt mérés nem támasztja alá.", en="Negligible in measurements. The Balaicza list mentions it to avoid – not supported by measurements."),
  sU(), fVeg(), G("g", ["cooked", "sol"]), p=150)
F("edesburgonya", "veg", "Édesburgonya (batáta)", "Sweet potato", ["sweet potato", "batata", "Süßkartoffel", "batáta"],
  hTol(), X("y", "sMannitol", None, (), 4, hu="Kis mennyiségű mannitot tartalmazhat; ellenőrzött érték az alkalmazásban nincs.", en="May contain some mannitol; no verified value in the app."), fVeg(), G("g", ["cooked"]), p=150)
F("zeller", "veg", "Szárzeller", "Celery (stalk)", ["celery", "Staudensellerie", "zellerszár"],
  hTol(), X("y", "sMannitol", None, ("S7",), 3, hu="A Monash a mannit egyik forrásaként nevezi meg; adagfüggő.", en="Monash names celery as a mannitol source; portion-dependent."), fVeg(), G("y", ["insol"]), p=50)
F("zellergumo", "veg", "Zellergumó", "Celeriac", ["celeriac", "Knollensellerie", "zeller"], hTol(), sU(), fVeg(), G("g", ["cooked"]), p=80)
F("retek", "veg", "Retek", "Radish", ["radish", "Radieschen", "jégcsapretek"], hTol(), sNone(), fVeg(), G("y", ["spicy", "raw"]), p=50)
F("torma", "veg", "Torma", "Horseradish", ["horseradish", "Meerrettich", "tormakrém"],
  hList(s=("S6",), hu="A Balaicza-lista kerülendőként említi; mért adat nincs.", en="Mentioned to avoid in the Balaicza list; no measured data."), sU(), fVeg(),
  G("r", ["spicy"]), p=10)
F("oliva", "veg", "Olívabogyó", "Olives", ["olives", "olive", "Oliven", "olajbogyó"],
  hList(s=("S5",), hu="A SIGHI kerülendőnek tartja (többnyire erjesztett/sós lében érlelt); mért adat az alkalmazásban nincs.", en="SIGHI lists olives to avoid (usually brine-cured/fermented); no measured data in the app."),
  sU(), fNone(), G("y", ["fat", "acid"]), p=30)
F("kovaszos_uborka", "veg", "Kovászos uborka (erjesztett)", "Lacto-fermented pickles", ["fermented pickles", "kovászos", "sour pickles", "Salzgurken"],
  X("r", "hFerm", None, ("S5", "S6"), 3, "proc", hu="Tejsavas erjesztésű termék; az erjesztett zöldségekben (pl. savanyú káposzta) mért hisztamin magas lehet. Konkrét mért érték nincs.", en="Lactic-fermented product; fermented vegetables (e.g. sauerkraut) can be high in histamine. No specific measured value."),
  sNone(), fVeg(), G("y", ["acid", "ferm"]), p=50)
F("ecetes_uborka", "veg", "Ecetes uborka / csemegeuborka", "Vinegar pickles (gherkins)", ["gherkins", "pickles", "Essiggurken", "csemege uborka", "savanyúság"],
  hList(s=("S5",), hu="A SIGHI a savanyúságokat kerülendőnek tartja; ecetes (nem erjesztett) változatban kisebb a kockázat. Mért adat nincs.", en="SIGHI lists pickled vegetables to avoid; vinegar (non-fermented) versions are lower risk. No measured data."),
  sNone(), X("y", "fSucrose", None, (), 4, hu="A felöntőlé gyakran cukrot (néha édesítőszert) tartalmaz.", en="The brine often contains sugar (sometimes sweeteners)."), G("y", ["acid"]), p=50)
F("kukorica", "veg", "Csemegekukorica", "Sweet corn", ["sweet corn", "corn", "Mais", "Zuckermais", "kukorica konzerv"],
  X("y", "hList", None, ("S5",), 3, hu="A SIGHI a kukoricát jól tűrhetőnek, a konzerv kukoricát viszont kockázatosnak tartja.", en="SIGHI rates corn as tolerated but canned corn as risky."),
  sU(), fU(), G("y", ["insol"]), p=80)
F("articsoka", "veg", "Articsóka", "Artichoke", ["artichoke", "Artischocke"], hTol(), sNone(), fFr(r="r", hu="A Monash szerint jelentős fruktánforrás.", en="A significant fructan source per Monash."), G("y", ["gas"]), p=60)

# ==================================================================== MEAT
def fresh_meat(id, hu, en, syn, gr, gtags, ghu=None, gen=None):
    F(id, "meat", hu, en, syn,
      X("g", "hFreshMeat", "friss hús: átlag n.d. (n.d.–9.68 mg/kg)", ("S2", "S5"), 1, "raw"),
      sAnimal(), fAnimal(), G(gr, gtags, ghu, gen), p=120,
      nhu="Csak friss, lejárat előtti, hűtve tárolt hús; a gyorsan felolvasztott fagyasztott hús is megfelelő (SIGHI).",
      nen="Only fresh, in-date, refrigerated meat; quickly thawed frozen meat is fine too (SIGHI).")
fresh_meat("csirkemell", "Csirkemell (friss)", "Chicken breast (fresh)", ["chicken", "chicken breast", "Hähnchenbrust", "csirke", "csirkehús"], "g", ["lean", "cooked"])
fresh_meat("pulykamell", "Pulykamell (friss)", "Turkey breast (fresh)", ["turkey", "Putenbrust", "pulyka"], "g", ["lean", "cooked"])
fresh_meat("sertes", "Sertéshús (friss)", "Pork (fresh)", ["pork", "Schweinefleisch", "karaj", "tarja", "sertés"], "y", ["fat"], "A zsírosabb részek (tarja, oldalas) nehezebben emészthetők; a sovány karaj kíméletesebb.", "Fattier cuts are harder to digest; lean loin is gentler.")
fresh_meat("marha", "Marhahús (friss)", "Beef (fresh)", ["beef", "Rindfleisch", "marha", "steak"], "y", ["fat"])
fresh_meat("barany", "Bárányhús (friss)", "Lamb (fresh)", ["lamb", "Lamm", "bárány"], "y", ["fat"])
fresh_meat("kacsa", "Kacsa (friss)", "Duck (fresh)", ["duck", "Ente", "kacsacomb"], "r", ["fat"], "Zsíros, különösen bőrrel.", "Fatty, especially with skin.")
F("daralt_hus", "meat", "Darált hús", "Minced meat", ["minced meat", "ground beef", "Hackfleisch", "darálthús", "fasírt"],
  X("y", "hList", None, ("S5",), 3, "raw", hu="A SIGHI kerülendőnek tartja: a darálás nagy felületet ad a baktériumoknak, így a hisztamin gyorsabban képződhet. Frissen, azonnal feldolgozva kisebb a kockázat.", en="SIGHI lists it to avoid: mincing increases the surface for bacteria, so histamine can form faster. Lower risk when fresh and cooked immediately."),
  sAnimal(), fAnimal(), G("y", ["fat"]), p=120)
F("fott_sonka", "meat", "Főtt sonka", "Cooked ham", ["ham", "cooked ham", "Kochschinken", "sonka", "pulykasonka", "csirkesonka"],
  X("g", "hTol", None, ("S5",), 3, "proc", hu="A SIGHI az élesztőkivonat és glutamát nélküli főtt sonkát jól tolerálhatónak tartja – nézd meg a címkét.", en="SIGHI rates cooked ham without yeast extract or glutamate as well tolerated – check the label."),
  sAnimal(), X("g", "fAnimal", None, (), 4, hu="Néha dextrózt/cukrot tartalmaz – kis mennyiségben nem jelentős.", en="Sometimes contains dextrose/sugar – not significant in small amounts."), G("g", ["lean"]), p=50)
F("erlelt_sonka", "meat", "Szárazon érlelt sonka (pl. serrano, prosciutto)", "Dry-cured ham (e.g. serrano, prosciutto)", ["prosciutto", "serrano", "parma ham", "dry-cured ham", "nyers sonka", "füstölt sonka"],
  X("y", "hFerm", "pácolt/érlelt húsok: átlag 4.89 mg/kg (n.d.–150)", ("S2", "S5", "S6"), 1, "proc", hu="Az átlag mérsékelt, de egyes mintákban magas (150 mg/kg-ig); a SIGHI és a Balaicza-lista kerülendőnek tartja.", en="Average is moderate but some samples are high (up to 150 mg/kg); SIGHI and Balaicza list it to avoid."),
  sAnimal(), fAnimal(), G("y", ["fat"]), p=40)
F("szalami", "meat", "Szalámi", "Salami", ["salami", "Salami", "téliszalámi", "pick", "chorizo"],
  X("r", "hFerm", "száraz-fermentált kolbászok: átlag 21.57 mg/kg (n.d.–474.82)", ("S2", "S5", "S6"), 1, "proc"),
  sAnimal(), fAnimal(), G("r", ["fat", "spicy"]), p=30)
F("kolbasz", "meat", "Kolbász (füstölt, érlelt)", "Sausage (smoked, cured)", ["sausage", "smoked sausage", "Wurst", "csabai", "gyulai", "lángolt kolbász"],
  X("r", "hFerm", "száraz-fermentált kolbászok: átlag 21.57 mg/kg (n.d.–474.82)", ("S2", "S5"), 1, "proc"),
  sAnimal(), fAnimal(), G("r", ["fat", "spicy"]), p=40)
F("virsli", "meat", "Virsli / párizsi (főtt húskészítmény)", "Frankfurter / bologna (cooked sausage)", ["frankfurter", "hot dog", "Wiener", "párizsi", "krinolin", "bologna"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="A SIGHI az előfőzött kolbászféléket kockázatosnak jelöli; mért adat nincs.", en="SIGHI marks pre-cooked sausages as risky; no measured data."),
  sAnimal(), X("g", "fAnimal", None, (), 4, hu="Néha dextrózt tartalmaz – nem jelentős.", en="Sometimes contains dextrose – not significant."), G("y", ["fat"]), p=50)
F("bacon", "meat", "Bacon / füstölt szalonna", "Bacon / smoked bacon", ["bacon", "Speck", "szalonna", "kolozsvári szalonna"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="Füstölt, pácolt hús – a SIGHI kerülendőnek tartja.", en="Smoked, cured meat – SIGHI lists it to avoid."), sAnimal(), fAnimal(), G("r", ["fat", "fried"]), p=30)
F("maj", "meat", "Máj (és belsőségek)", "Liver (and offal)", ["liver", "Leber", "csirkemáj", "májkrém", "pástétom", "offal"],
  hList(s=("S5",), hu="A SIGHI a májat és belsőségeket kerülendőnek tartja.", en="SIGHI lists liver and offal to avoid."), sAnimal(), fAnimal(), G("y", []), p=80)
F("vadhus", "meat", "Vadhús", "Game meat", ["game", "venison", "Wild", "őz", "szarvas", "vaddisznó"],
  hList(s=("S5",), hu="A SIGHI kerülendőnek tartja (gyakran érlelik/pihentetik).", en="SIGHI lists it to avoid (often hung/aged)."), sAnimal(), fAnimal(), G("y", []), p=120)

# ==================================================================== FISH
F("tonhal_konzerv", "fish", "Tonhal (konzerv)", "Tuna (canned)", ["canned tuna", "tuna", "Thunfisch", "tonhalkonzerv"],
  X("r", "hHigh", "tartósított halak: átlag 10.03 mg/kg (n.d.–657.05); EU-határérték: m=100, M=200 mg/kg", ("S2", "S4", "S5", "S6"), 1, "proc",
    hu="Makrélaféle (histidinben gazdag) hal – a hisztamin a feldolgozás és tárolás során gyorsan nőhet. A Balaicza-lista szerint még frissen sem ajánlott.", en="A histidine-rich (scombroid) fish – histamine can rise quickly during processing and storage. The Balaicza list advises against it even fresh."),
  sAnimal(), fAnimal(), G("g", ["lean"], "Saját levében sovány; olajos változatban zsírosabb.", "Lean in brine; fattier in oil."), p=80)
F("tonhal_friss", "fish", "Tonhal (friss)", "Tuna (fresh)", ["fresh tuna", "tuna steak", "Thunfisch frisch"],
  X("r", "hFreshFish", "friss zsíros halak: átlag 3.27 mg/kg (n.d.–111.26)", ("S2", "S5", "S6", "S24"), 3, "raw", hu="Friss állapotban általában alacsony, de makrélaféleként a nem megfelelő hűtésnél gyorsan nő; a SIGHI és a Balaicza-lista kerülendőnek tartja.", en="Usually low when fresh, but as a scombroid fish it rises fast without proper chilling; SIGHI and Balaicza list it to avoid."),
  sAnimal(), fAnimal(), G("g", ["lean"]), p=120)
F("makrela", "fish", "Makréla", "Mackerel", ["mackerel", "Makrele", "füstölt makréla"],
  X("r", "hHigh", "friss zsíros halak: átlag 3.27 mg/kg (n.d.–111.26); füstölt/tartósított: n.d.–657.05", ("S2", "S5"), 1, "var", hu="Makrélaféle: magas hisztaminképződési kockázat, különösen füstölve, konzervként.", en="Scombroid fish: high histamine formation risk, especially smoked or canned."),
  sAnimal(), fAnimal(), G("y", ["fat"]), p=100)
F("hering", "fish", "Hering (pácolt, füstölt)", "Herring (marinated, smoked)", ["herring", "Hering", "rollmops", "matjes"],
  X("r", "hHigh", "tartósított halak: átlag 10.03 mg/kg (n.d.–657.05)", ("S2", "S5"), 1, "proc"), sAnimal(), fAnimal(), G("y", ["fat", "acid"]), p=60)
F("szardinia", "fish", "Szardínia (konzerv)", "Sardines (canned)", ["sardines", "Sardinen", "szardínia"],
  X("r", "hHigh", "tartósított halak: átlag 10.03 mg/kg; egy konzervszardínia-mintában 657 mg/kg", ("S2", "S5"), 1, "proc"), sAnimal(), fAnimal(), G("y", ["fat"]), p=60)
F("szardella", "fish", "Szardella / ajóka", "Anchovies", ["anchovies", "anchovy", "Sardellen", "ajóka", "szardellapaszta"],
  X("r", "hHigh", "sólében enzimesen érlelt halak EU-határértéke: m=200, M=400 mg/kg", ("S4", "S5"), 2, "proc", hu="Sós lében érlelik – a jogszabály is magasabb hisztaminszintet enged meg nála.", en="Matured in brine – even the regulation allows higher histamine levels."),
  sAnimal(), fAnimal(), G("y", ["acid"]), p=15)
F("lazac_friss", "fish", "Lazac (friss)", "Salmon (fresh)", ["salmon", "Lachs", "lazacfilé"],
  X("y", "hFreshFish", "friss zsíros halak: átlag 3.27 mg/kg (n.d.–111.26); egy friss lazacmintában 111 mg/kg", ("S2",), 1, "raw", hu="Többnyire alacsony, de egyes mintákban magas – a frissesség és a hűtési lánc döntő.", en="Mostly low but high in some samples – freshness and the cold chain are decisive."),
  sAnimal(), fAnimal(), G("y", ["fat"]), p=120)
F("lazac_fustolt", "fish", "Füstölt lazac", "Smoked salmon", ["smoked salmon", "Räucherlachs", "lox"],
  X("r", "hList", "tartósított halak: átlag 10.03 mg/kg (n.d.–657.05)", ("S2", "S5"), 3, "proc", hu="Füstölt hal – a SIGHI kerülendőnek tartja; a tartósított halak hisztaminszintje erősen ingadozik.", en="Smoked fish – SIGHI lists it to avoid; histamine in preserved fish varies widely."),
  sAnimal(), fAnimal(), G("y", ["fat"]), p=50)
F("tokehal", "fish", "Tőkehal (friss vagy fagyasztott)", "Cod (fresh or frozen)", ["cod", "Kabeljau", "Dorsch", "tőkehal"],
  X("g", "hFreshFish", "friss fehér húsú halak: átlag 1.14 mg/kg (n.d.–36.55)", ("S2", "S5", "S24"), 1, "raw", hu="Fehér húsú hal, frissen fogva általában alacsony hisztamintartalmú; a SIGHI a gyorsan felolvasztott fagyasztott tőkehalat jól tolerálhatónak tartja.", en="White fish, usually low in histamine when freshly caught; SIGHI rates quickly thawed frozen cod as well tolerated."),
  sAnimal(), fAnimal(), G("g", ["lean", "cooked"]), p=150)
F("alaszkai_tokehal", "fish", "Alaszkai tőkehal (fagyasztott)", "Alaska pollock (frozen)", ["pollock", "Alaska-Seelachs", "alaszkai"],
  X("g", "hFreshFish", "friss fehér húsú halak: átlag 1.14 mg/kg (n.d.–36.55)", ("S2", "S5"), 1, "raw"), sAnimal(), fAnimal(), G("g", ["lean", "cooked"]), p=150)
F("pisztrang", "fish", "Pisztráng", "Trout", ["trout", "Forelle"], X("g", "hFreshFish", "friss fehér húsú halak: átlag 1.14 mg/kg", ("S2", "S5"), 1, "raw"), sAnimal(), fAnimal(), G("g", ["lean"]), p=150)
F("ponty", "fish", "Ponty", "Carp", ["carp", "Karpfen", "halászlé"], X("g", "hFreshFish", "friss fehér húsú halak: átlag 1.14 mg/kg (n.d.–36.55)", ("S2",), 3, "raw", hu="Csoportérték (friss fehér húsú halak); pontyra külön adat nincs. Csak frissen.", en="Group value (fresh white fish); no carp-specific data. Fresh only."), sAnimal(), fAnimal(), G("y", ["fat"]), p=150)
F("garnela", "fish", "Garnélarák / rák", "Shrimp / prawns", ["shrimp", "prawns", "Garnelen", "rák", "scampi", "tenger gyümölcsei", "seafood"],
  hLib(v="tenger gyümölcsei: n.d. (n=7)", s=("S2", "S5", "S6"), hu="A mért mintákban nem volt kimutatható; a SIGHI a rákféléket és kagylókat „felszabadítónak”, a Balaicza-lista kerülendőnek tartja. Frissen, megfelelő hűtéssel.", en="Not detected in measured samples; SIGHI calls crustaceans and molluscs 'liberators', Balaicza lists them to avoid. Fresh and properly chilled only."),
  sAnimal(), fAnimal(), G("g", ["lean"]), p=100)
F("kagylo", "fish", "Kagyló (pl. éticsiga, osztriga)", "Mussels / clams", ["mussels", "clams", "Muscheln", "osztriga", "oyster"],
  hLib(v="tenger gyümölcsei: n.d. (n=7)", s=("S2", "S5", "S6")), sAnimal(), fAnimal(), G("g", ["lean"]), p=100)
F("halrudacska", "fish", "Halrudacska (rántott, fagyasztott)", "Fish fingers (breaded, frozen)", ["fish fingers", "fish sticks", "Fischstäbchen"],
  X("g", "hFreshFish", None, ("S5",), 3, "proc", hu="Általában alaszkai tőkehalból készül, amelyet a SIGHI jól tolerálhatónak tart; a panír összetevőit ellenőrizd.", en="Usually made from Alaska pollock, which SIGHI rates as well tolerated; check the breading ingredients."),
  sAnimal(), X("y", "fFructan", None, ("S7",), 4, hu="A búzás panír fruktánt tartalmaz – kis mennyiségben általában tűrhető.", en="Wheat breading contains fructans – usually tolerated in small amounts."), G("y", ["fried"]), p=120)
F("halszosz", "fish", "Halszósz", "Fish sauce", ["fish sauce", "Fischsauce", "nam pla"],
  X("r", "hFerm", "EU-határérték erjesztett halszószra: 400 mg/kg", ("S4", "S5"), 2, "proc"), sAnimal(), fAnimal(), G("y", ["acid"]), p=10)

# ==================================================================== DAIRY & EGGS
F("tej", "dairy", "Tej (pasztőrözött, UHT)", "Milk (pasteurised, UHT)", ["milk", "Milch", "tehéntej", "UHT tej", "dobozos tej"],
  X("g", "hND", "n.d. (n=5)", ("S2", "S5"), 1, "proc"), sAnimal(), fAnimal(),
  G("g", ["bland"], "Laktózérzékenység esetén panaszt okozhat (ezt az alkalmazás külön nem értékeli).", "May cause symptoms in lactose intolerance (not rated separately in this app)."), p=200,
  nhu="A tej laktózt tartalmaz – a laktózintolerancia nem része ennek az értékelésnek.", nen="Milk contains lactose – lactose intolerance is not part of this rating.")
F("laktozmentes_tej", "dairy", "Laktózmentes tej", "Lactose-free milk", ["lactose-free milk", "laktosefreie Milch", "laktózmentes"],
  X("g", "hND", "tej: n.d. (n=5)", ("S2",), 1, "proc"), sAnimal(), X("g", "fGlucoseGal", None, (), 4, hu="A laktózt glükózra és galaktózra bontják – fruktóz nincs benne.", en="Lactose is split into glucose and galactose – no fructose."), G("g", ["bland"]), p=200)
F("joghurt", "dairy", "Natúr joghurt", "Plain yogurt", ["yogurt", "yoghurt", "Joghurt", "görög joghurt", "skyr"],
  X("y", "hFermND", "n.d. (n=5)", ("S2", "S5"), 4, "proc", hu="Mérések szerint nem kimutatható, de erjesztett termékként a SIGHI kerülendőnek tartja. Egyéni tolerancia – sokan jól tűrik.", en="Not detected in measurements, but as a fermented product SIGHI lists it to avoid. Individual tolerance – many tolerate it."),
  sAnimal(), fAnimal(), G("g", []), p=150,
  nhu="Gyümölcsös/ízesített változatokban fruktóz-glükóz szirup, gyümölcskészítmény vagy édesítőszer lehet.", nen="Fruit/flavoured versions may contain fructose-glucose syrup, fruit preparation or sweeteners.")
F("kefir", "dairy", "Kefir", "Kefir", ["kefir", "Kefir", "aludttej", "író", "buttermilk"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="Erjesztett tejtermék – a SIGHI kerülendőnek tartja.", en="Fermented dairy – SIGHI lists it to avoid."), sAnimal(), fAnimal(), G("y", ["acid", "ferm"]), p=200)
F("tejfol", "dairy", "Tejföl", "Sour cream", ["sour cream", "Sauerrahm", "Schmand", "crème fraîche", "creme fraiche"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="Savanyított tejtermék – a SIGHI kerülendőnek tartja.", en="Soured dairy – SIGHI lists it to avoid."), sAnimal(), fAnimal(), G("y", ["fat"]), p=30)
F("tejszin", "dairy", "Tejszín (főző, hab)", "Cream", ["cream", "Sahne", "habtejszín", "főzőtejszín", "whipping cream"], hTol(), sAnimal(), fAnimal(), G("y", ["fat"]), p=30)
F("vaj", "dairy", "Vaj", "Butter", ["butter", "Butter"], hTol(), sAnimal(), fAnimal(), G("y", ["fat"], "Kis mennyiségben általában tűrhető; nagyobb zsírbevitel lassítja a gyomorürülést.", "Usually fine in small amounts; larger fat intake slows gastric emptying."), p=10)
F("turo", "dairy", "Túró", "Quark / cottage cheese", ["quark", "cottage cheese", "Quark", "tehéntúró", "zsírszegény túró"],
  hTol(hu="A SIGHI a túrót és a friss sajtokat jól tolerálhatónak tartja.", en="SIGHI rates quark and fresh cheeses as well tolerated."), sAnimal(), fAnimal(), G("g", ["lean"]), p=125)
F("mozzarella", "dairy", "Mozzarella", "Mozzarella", ["mozzarella", "Mozzarella", "bivalymozzarella"], hTol(), sAnimal(), fAnimal(), G("y", ["fat"]), p=60)
F("mascarpone", "dairy", "Mascarpone", "Mascarpone", ["mascarpone"], hTol(), sAnimal(), fAnimal(), G("r", ["fat"]), p=30)
F("ricotta", "dairy", "Ricotta", "Ricotta", ["ricotta", "zsendice"], hTol(), sAnimal(), fAnimal(), G("g", ["lean"]), p=60)
F("kremsajt", "dairy", "Krémsajt (natúr)", "Cream cheese (plain)", ["cream cheese", "Frischkäse", "philadelphia"], hTol(), sAnimal(), fAnimal(), G("y", ["fat"]), p=30)
def ripe_cheese(id, hu, en, syn, r="r", gr="y", gtags=("fat",), hu_t=None, en_t=None):
    F(id, "dairy", hu, en, syn,
      X(r, "hFerm", "érlelt, félérett és reszelt sajtok: átlag 33.10 mg/kg (n.d.–389.86)", ("S2", "S5", "S6"), 1, "proc", hu_t, en_t),
      sAnimal(), fAnimal(), G(gr, list(gtags)), p=30)
ripe_cheese("trappista", "Trappista / fiatal gouda", "Trappist / young Gouda", ["trappist", "gouda", "edami", "edam", "Gouda jung", "félkemény sajt"], r="y",
            hu_t="Félkemény, rövid érlelésű sajt. A SIGHI a fiatal goudát jól tolerálhatónak tartja; a mért csoportérték (érlelt és félérett sajtok) azonban ingadozó – egyéni tolerancia.",
            en_t="Semi-hard, briefly ripened. SIGHI rates young Gouda as tolerated, but the measured group value (cured and semi-cured cheeses) varies – individual tolerance.")
ripe_cheese("parmezan", "Parmezán / grana padano", "Parmesan / grana padano", ["parmesan", "parmigiano", "grana padano", "Parmesan", "reszelt sajt"], gtags=("fat",))
ripe_cheese("cheddar", "Cheddar", "Cheddar", ["cheddar", "érlelt cheddar"], gr="r")
ripe_cheese("ementali", "Ementáli / gruyère", "Emmental / Gruyère", ["emmental", "emmentaler", "gruyere", "Emmentaler", "lyukas sajt"])
ripe_cheese("camembert", "Camembert / brie", "Camembert / Brie", ["camembert", "brie", "penészes sajt", "fehér nemespenészes"], gr="r",
            hu_t="Penésszel érlelt lágy sajt – a SIGHI kerülendőnek tartja.", en_t="Mould-ripened soft cheese – SIGHI lists it to avoid.")
ripe_cheese("keksajt", "Kéksajt (pl. gorgonzola, roquefort)", "Blue cheese (e.g. gorgonzola, roquefort)", ["blue cheese", "gorgonzola", "roquefort", "danablu", "Blauschimmelkäse"], gr="r")
F("feta", "dairy", "Feta", "Feta", ["feta", "Feta", "juhsajt", "sós lében érlelt sajt"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="A SIGHI kockázatosnak jelöli (sós lében érlelt).", en="SIGHI marks it as risky (brine-matured)."), sAnimal(), fAnimal(), G("y", ["fat"]), p=30)
F("omlesztett_sajt", "dairy", "Ömlesztett sajt", "Processed cheese", ["processed cheese", "Schmelzkäse", "sajtkrém", "cheese spread", "toast cheese"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="A SIGHI kerülendőnek tartja (érlelt sajtból készül); mért adat az alkalmazásban nincs.", en="SIGHI lists it to avoid (made from ripened cheese); no measured data in the app."), sAnimal(), fAnimal(), G("y", ["fat"]), p=30)
F("tojas", "dairy", "Tojás", "Egg", ["egg", "eggs", "Ei", "tojásfehérje", "tojássárgája"],
  X("g", "hND", "n.d. (n=14)", ("S2", "S5"), 1, "raw"), sAnimal(), fAnimal(),
  G("g", ["lean", "cooked"], "Főtt, buggyantott, rántotta formában kíméletes; olajban sütve kevésbé.", "Gentle boiled, poached or scrambled; less so fried."), p=60)
F("zabital", "dairy", "Zabital", "Oat drink", ["oat milk", "oat drink", "Haferdrink", "zabtej"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="A SIGHI kockázatosnak jelöli; mért adat nincs.", en="SIGHI marks it as risky; no measured data."), sNone(), X("g", "fNone", None, (), 4, hu="Főleg maltózt/glükózt tartalmaz, fruktózt alig.", en="Mainly maltose/glucose, hardly any fructose."), G("g", []), p=200)
F("mandulaital", "dairy", "Mandulaital", "Almond drink", ["almond milk", "almond drink", "Mandeldrink", "mandulatej"], hTol(), sNone(), fNone(), G("g", []), p=200)
F("szojaital", "dairy", "Szójaital", "Soy drink", ["soy milk", "soya drink", "Sojadrink", "szójatej"],
  hList(s=("S5", "S6"), hu="A SIGHI és a Balaicza-lista kerülendőnek tartja; a szójababban mért hisztamin nem volt kimutatható.", en="SIGHI and Balaicza list it to avoid; histamine was not detected in soybeans."),
  sNone(), X("y", "fOtherFodmap", None, ("S7",), 3, hu="Monash: az egész szójababból készült szójaital magas FODMAP-tartalmú (GOS), a szójafehérjéből készült alacsony.", en="Monash: soy drink from whole soybeans is high FODMAP (GOS); from soy protein it is low."), G("y", ["gas"]), p=200)
F("rizsital", "dairy", "Rizsital", "Rice drink", ["rice milk", "Reisdrink", "rizstej"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="A SIGHI kockázatosnak jelöli.", en="SIGHI marks it as risky."), sNone(), fNone(), G("g", []), p=200)

# ==================================================================== BAKERY
F("feher_kenyer", "bakery", "Fehér kenyér (búza)", "White bread (wheat)", ["white bread", "bread", "Weißbrot", "kenyér", "toast", "toastkenyér", "bagett", "baguette"],
  X("g", "hND", "n.d. (kenyerek)", ("S1",), 1, "proc", hu="Kenyerekben nem volt kimutatható hisztamin. A Balaicza-lista a búzatermékeket kerülendőként említi – ezt mérés nem támasztja alá.", en="No histamine detected in breads. The Balaicza list mentions wheat products to avoid – not supported by measurements."),
  sNone(), fFr(hu="A búzás kenyér fruktánt tartalmaz; a Monash magas FODMAP-nak sorolja. Kis adagban gyakran tűrhető.", en="Wheat bread contains fructans; Monash rates it high FODMAP. Small portions are often tolerated."),
  G("g", ["bland"]), p=60)
F("zsemle", "bakery", "Zsemle / kifli", "Bread roll / croissant-shaped roll", ["roll", "bread roll", "Brötchen", "Semmel", "kifli", "zsömle"],
  X("g", "hND", "n.d. (kenyerek)", ("S1",), 1, "proc"), sNone(), fFr(), G("g", ["bland"]), p=60)
F("teljes_kiorlesu_kenyer", "bakery", "Teljes kiőrlésű kenyér", "Wholemeal bread", ["wholemeal bread", "whole wheat bread", "Vollkornbrot", "graham", "barna kenyér"],
  X("g", "hND", "n.d. (kenyerek)", ("S1",), 1, "proc"), sNone(), fFr(r="y"), G("y", ["insol"], "Sok oldhatatlan rost – irritált bélnél panaszt okozhat.", "High insoluble fibre – may bother an irritated bowel."), p=60)
F("rozskenyer", "bakery", "Rozskenyér", "Rye bread", ["rye bread", "Roggenbrot", "rozs", "pumpernickel"],
  X("g", "hND", "n.d. (kenyerek)", ("S1",), 1, "proc", hu="Kenyerekben nem volt kimutatható; a kovásszal készült változat erjesztett tészta.", en="Not detected in breads; sourdough versions are fermented dough."),
  sNone(), fFr(), G("y", ["insol"]), p=60)
F("kovaszos_tonkoly", "bakery", "Kovászos tönkölykenyér", "Spelt sourdough bread", ["sourdough", "spelt bread", "Dinkelsauerteig", "kovászos kenyér", "tönköly"],
  X("y", "hFerm", None, ("S1", "S5"), 4, "proc", hu="Kenyerekben nem volt kimutatható hisztamin, de a kovász erjesztett; egyéni tolerancia.", en="No histamine detected in breads, but sourdough is fermented; individual tolerance."),
  sNone(), X("g", "fMonLow", None, ("S7",), 3, hu="A Monash szerint a kovászos tönkölykenyér alacsony FODMAP-tartalmú (az erjesztés lebontja a fruktánok egy részét).", en="Monash rates spelt sourdough bread as low FODMAP (fermentation breaks down some fructans)."),
  G("g", []), p=60)
F("kalacs", "bakery", "Kalács / briós", "Brioche / sweet bread", ["brioche", "challah", "Hefezopf", "kalács"],
  X("g", "hND", "n.d. (kenyerek)", ("S1",), 3, "proc"), sNone(), fFr(), G("y", ["fat", "sugar"]), p=60)
F("croissant", "bakery", "Croissant / leveles tészta", "Croissant / puff pastry", ["croissant", "puff pastry", "Blätterteig", "vajas kifli", "leveles tészta", "pogácsa"],
  X("g", "hND", "n.d. (kenyerek)", ("S1",), 3, "proc"), sNone(), fFr(), G("r", ["fat"]), p=60)
F("tortilla_buza", "bakery", "Tortilla (búzalisztes)", "Wheat tortilla / wrap", ["tortilla", "wrap", "wraps", "tortilla wrap", "Weizentortilla", "lepény"],
  X("g", "hND", "n.d. (gabonatermékek)", ("S1",), 3, "proc"),
  X("g", "sNone", None, (), 4, hu="Gyakran tartalmaz glicerint (E422) – ez nem tartozik a rosszul felszívódó poliolok közé. A kálium-szorbát (E202) tartósítószer, NEM szorbit.", en="Often contains glycerol (E422) – not among the poorly absorbed polyols. Potassium sorbate (E202) is a preservative, NOT sorbitol."),
  fFr(), G("g", []), p=60)
F("tortilla_kukorica", "bakery", "Tortilla (kukoricalisztes)", "Corn tortilla", ["corn tortilla", "Maistortilla", "taco", "nachos"],
  hTol(hu="A SIGHI a kukoricát és gabonákat jól tolerálhatónak tartja.", en="SIGHI rates corn and grains as tolerated."), sNone(), X("g", "fNone", None, ("S7",), 3), G("g", []), p=60)
F("rizsszelet", "bakery", "Puffasztott rizsszelet (natúr)", "Rice cake (plain)", ["rice cake", "rice cakes", "Reiswaffel", "puffasztott rizs", "rizskeksz"],
  X("g", "hND", "n.d. (rizs)", ("S1", "S5"), 1, "proc"), sNone(), X("g", "fMonLow", None, ("S7",), 3, hu="A Monash a natúr rizsszeletet alacsony FODMAP-tartalmúnak sorolja.", en="Monash rates plain rice cakes as low FODMAP."), G("g", []), p=20)
F("gm_kenyer", "bakery", "Gluténmentes kenyér", "Gluten-free bread", ["gluten-free bread", "glutenfreies Brot", "gluténmentes"],
  X("g", "hTol", None, ("S5",), 4), X("y", "sCheck", None, (), 4, hu="Egyes gluténmentes termékekben poliol vagy inulin lehet – nézd meg a címkét.", en="Some gluten-free products contain polyols or inulin – check the label."),
  X("y", "fCheck", None, ("S7",), 4, hu="A búza nélküli kenyerek a Monash szerint általában alacsony FODMAP-tartalmúak, de inulin, cikóriarost, almalé is lehet benne.", en="Wheat-free breads are generally low FODMAP per Monash, but may contain inulin, chicory fibre or apple juice."),
  G("g", []), p=60)
F("keksz", "bakery", "Háztartási keksz / édes keksz", "Biscuits / sweet cookies", ["biscuits", "cookies", "Kekse", "háztartási keksz", "babapiskóta"],
  X("g", "hND", "n.d. (gabonatermékek)", ("S1",), 3, "proc"), sNone(),
  X("y", "fCheck", None, ("S7",), 3, hu="Búzaliszt (fruktán) és cukor; gyakran glükóz-fruktóz szirup. A Monash a kekszeket általában magas FODMAP-tartalmúnak sorolja.", en="Wheat flour (fructans) and sugar; often glucose-fructose syrup. Monash generally rates biscuits as high FODMAP."),
  G("y", ["sugar", "fat"]), p=30)

# ==================================================================== GRAINS
F("rizs", "grain", "Rizs (fehér)", "Rice (white)", ["rice", "Reis", "basmati", "jázmin rizs", "rizottó rizs"],
  X("g", "hND", "n.d.", ("S1", "S5"), 1, "proc"), sNone(), X("g", "fNone", None, ("S7",), 3), G("g", ["bland", "cooked"]), p=180)
F("barna_rizs", "grain", "Barna rizs", "Brown rice", ["brown rice", "Naturreis", "barnarizs"], X("g", "hND", "n.d.", ("S1",), 1, "proc"), sNone(), X("g", "fNone", None, ("S7",), 3), G("y", ["insol"]), p=180)
F("zab", "grain", "Zabpehely", "Oats / oat flakes", ["oats", "oatmeal", "porridge", "Haferflocken", "zabkása", "zab"],
  X("g", "hND", "n.d.", ("S1",), 1, "proc"), sNone(), X("g", "fMonLow", None, ("S7",), 3, hu="A Monash szerint alacsony FODMAP-tartalmú (szokásos adagban).", en="Low FODMAP per Monash (usual serving)."), G("g", ["sol"], "Oldható rostja (béta-glükán) általában kíméletes.", "Its soluble fibre (beta-glucan) is usually gentle."), p=40)
F("teszta_buza", "grain", "Tészta (búza)", "Pasta (wheat)", ["pasta", "spaghetti", "noodles", "Nudeln", "spagetti", "makaróni", "száraztészta"],
  X("g", "hND", "n.d. (tészták)", ("S1",), 1, "proc"), sNone(), fFr(hu="A búzatészta fruktánt tartalmaz; a Monash magas FODMAP-nak sorolja.", en="Wheat pasta contains fructans; Monash rates it high FODMAP."), G("g", ["bland", "cooked"]), p=180)
F("teszta_gm", "grain", "Tészta (rizs/kukorica, gluténmentes)", "Pasta (rice/corn, gluten-free)", ["gluten-free pasta", "rice pasta", "corn pasta", "rizstészta", "rizsmetélt"],
  hTol(), sNone(), X("g", "fMonLow", None, ("S7",), 3), G("g", ["bland", "cooked"]), p=180)
F("kukoricadara", "grain", "Kukoricadara / puliszka", "Polenta / cornmeal", ["polenta", "cornmeal", "Maisgrieß", "puliszka"], hTol(), sNone(), fNone(), G("g", ["bland"]), p=150)
F("koles", "grain", "Köles", "Millet", ["millet", "Hirse"], hTol(), sNone(), fNone(), G("g", []), p=150)
F("hajdina", "grain", "Hajdina", "Buckwheat", ["buckwheat", "Buchweizen", "kása"],
  X("y", "hList", None, ("S5",), 3, hu="A SIGHI kockázatosnak jelöli (főleg a hántolatlant).", en="SIGHI marks it as risky (especially unhulled)."), sNone(), fNone(), G("g", []), p=150)
F("quinoa", "grain", "Quinoa", "Quinoa", ["quinoa", "kinoa", "Quinoa"], hU(), sNone(), X("g", "fMonLow", None, ("S7",), 3), G("g", []), p=150)
F("arpa", "grain", "Árpa (gyöngyárpa)", "Barley (pearl)", ["barley", "Gerste", "gersli", "gyöngyárpa"], X("g", "hND", "n.d.", ("S1",), 1, "proc"), sNone(), fFr(), G("y", ["insol"]), p=150)
F("kuszkusz", "grain", "Kuszkusz / bulgur", "Couscous / bulgur", ["couscous", "bulgur", "Couscous"], X("g", "hND", "n.d. (búza)", ("S1",), 3, "proc"), sNone(), fFr(), G("g", []), p=150)
F("buzacsira", "grain", "Búzacsíra", "Wheat germ", ["wheat germ", "Weizenkeime"],
  hLib(v="n.d.", s=("S1", "S5"), hu="Mérés szerint nem kimutatható, de a SIGHI kerülendőnek tartja.", en="Not detected in measurements, but SIGHI lists it to avoid."), sNone(), fFr(), G("y", ["insol"]), p=10)
F("keményito", "grain", "Kukorica- / burgonyakeményítő", "Corn / potato starch", ["corn starch", "cornflour", "potato starch", "Maisstärke", "étkezési keményítő", "solamyl", "módosított keményítő"],
  hTol(hu="A SIGHI a kukorica- és burgonyakeményítőt jól tolerálhatónak tartja.", en="SIGHI rates corn and potato starch as well tolerated."), sNone(), fNone(), G("g", ["bland"]), p=10)
F("muzli", "grain", "Müzli (gyümölcsös, mézes)", "Muesli (with fruit, honey)", ["muesli", "granola", "Müsli", "zabkeverék"],
  X("y", "hList", None, ("S5",), 4, "proc", hu="Diófélék, aszalt gyümölcs, kakaó lehet benne – összetevőfüggő.", en="May contain nuts, dried fruit, cocoa – depends on ingredients."),
  X("y", "sCheck", None, (), 4, hu="Aszalt szilva, sárgabarack, alma lehet benne (szorbit).", en="May contain prunes, apricots, apple (sorbitol)."),
  X("r", "fCheck", None, ("S7",), 3, hu="Méz, aszalt gyümölcs, gyümölcslé-sűrítmény, búza (fruktán) – a Monash szerint a búzás müzli magas FODMAP-tartalmú.", en="Honey, dried fruit, juice concentrate, wheat (fructans) – Monash rates wheat muesli as high FODMAP."),
  G("y", ["insol"]), p=50)

# ==================================================================== LEGUMES
def legume(id, hu, en, syn, v="n.d.", gr="r"):
    F(id, "legume", hu, en, syn,
      hLib(v=v, s=("S1", "S2", "S5", "S6"), hu="Mérések szerint nem kimutatható, de a SIGHI és a Balaicza-lista a hüvelyeseket kerülendőnek tartja (feltételezett felszabadító hatás, nem igazolt).", en="Not detected in measurements, but SIGHI and Balaicza list legumes to avoid (assumed liberator effect, unproven)."),
      sNone(), X("g", "fOtherFodmap", None, ("S7",), 3, hu="Szabad fruktózban nem jelentős; a Monash szerint galakto-oligoszacharidokban (GOS) gazdag – ez puffasztó, de nem fruktóz.", en="Not significant in free fructose; rich in GOS per Monash – gassy, but not fructose."),
      G(gr, ["gas", "ferm"], "Erősen puffasztó; konzervből, alaposan átöblítve kevésbé.", "Very gassy; less so canned and well rinsed."), p=150)
legume("lencse", "Lencse", "Lentils", ["lentils", "Linsen", "vöröslencse", "red lentils"])
legume("bab", "Szárazbab", "Dried beans", ["beans", "kidney beans", "Bohnen", "vesebab", "tarkabab", "fehérbab", "bableves"])
legume("csicseri", "Csicseriborsó", "Chickpeas", ["chickpeas", "garbanzo", "Kichererbsen", "csicseri"])
legume("szojabab", "Szójabab", "Soybeans", ["soybeans", "edamame", "Sojabohnen"], v="n.d. (n=5)")
F("tofu", "legume", "Tofu", "Tofu", ["tofu", "Tofu"],
  hLib(v="n.d.", s=("S1", "S5", "S6"), hu="Mérés szerint nem kimutatható; a SIGHI és a Balaicza-lista kerülendőnek tartja.", en="Not detected; SIGHI and Balaicza list it to avoid."),
  sNone(), X("g", "fMonLow", None, ("S7",), 3, hu="A Monash szerint a kemény tofu alacsony FODMAP-tartalmú.", en="Monash rates firm tofu as low FODMAP."), G("g", ["lean"]), p=100)
F("tempeh", "legume", "Tempeh", "Tempeh", ["tempeh"],
  X("r", "hFerm", "erjesztett szójatermékek: átlag 73.95 mg/kg (n.d.–730.06)", ("S2", "S5"), 1, "proc"), sNone(), X("g", "fMonLow", None, ("S7",), 3), G("y", []), p=100)
F("miso", "legume", "Miso", "Miso", ["miso", "Misopaste"], X("r", "hFerm", "erjesztett szójatermékek: átlag 73.95 mg/kg (n.d.–730.06)", ("S2", "S5"), 1, "proc"), sNone(), fNone(), G("y", []), p=15)

# ==================================================================== NUTS & SEEDS
NUT_V = "diófélék: átlag n.d. (n.d.–39.51 mg/kg; n=47)"
F("dio", "nut", "Dió", "Walnut", ["walnut", "walnuts", "Walnuss", "dióbél"],
  hLib(v=NUT_V, s=("S2", "S5", "S6"), hu="A diófélék átlagosan nem tartalmaznak kimutatható hisztamint, de egyes mintákban igen; a SIGHI a diót kerülendőnek tartja.", en="Nuts average no detectable histamine, though some samples do; SIGHI lists walnuts to avoid."),
  sNone(), X("g", "fMonLow", None, ("S7",), 3), G("y", ["fat"]), p=30)
F("foldimogyoro", "nut", "Földimogyoró", "Peanut", ["peanut", "peanuts", "Erdnuss", "mogyoróvaj", "peanut butter", "földimogyoró-krém"],
  hLib(v="n.d.; diófélék: n.d.–39.51 mg/kg", s=("S1", "S2", "S5", "S6")), sNone(), X("g", "fMonLow", None, ("S7",), 3), G("y", ["fat"]), p=30)
F("kesudio", "nut", "Kesudió", "Cashew", ["cashew", "cashews", "Cashew"], hList(s=("S5",)), sNone(), fFr(hu="A Monash szerint fruktánban és GOS-ban gazdag.", en="Rich in fructans and GOS per Monash."), G("y", ["fat", "gas"]), p=30)
F("pisztacia", "nut", "Pisztácia", "Pistachio", ["pistachio", "Pistazie"], hND(v="n.d.", hu="Mérés szerint nem kimutatható.", en="Not detected in measurements."), sNone(), fFr(), G("y", ["fat"]), p=30)
F("mandula", "nut", "Mandula", "Almond", ["almond", "almonds", "Mandel", "mandulaliszt", "mandulavaj"], hND(v="n.d."), sNone(), X("g", "fNone", None, (), 4, hu="Szabad fruktózban nem jelentős; nagyobb adagban GOS-tartalma miatt puffaszthat.", en="Not significant in free fructose; larger portions may be gassy due to GOS."), G("y", ["fat"]), p=30)
F("mogyoro", "nut", "Mogyoró (törökmogyoró)", "Hazelnut", ["hazelnut", "Haselnuss", "mogyoróbél"], hND(v="n.d."), sNone(), fNone(), G("y", ["fat"]), p=30)
F("makadamia", "nut", "Makadámdió", "Macadamia", ["macadamia"], hList(s=("S5",)), sNone(), X("g", "fMonLow", None, ("S7",), 3), G("y", ["fat"]), p=30)
F("gesztenye", "nut", "Gesztenye", "Chestnut", ["chestnut", "Maroni", "Esskastanie", "gesztenyepüré"], hLib(v="n.d.", s=("S1", "S5")), sNone(), fNone(), G("g", []), p=50)
F("napraforgomag", "nut", "Napraforgómag", "Sunflower seeds", ["sunflower seeds", "Sonnenblumenkerne"], hND(v="n.d."), sNone(), fNone(), G("y", ["fat"]), p=20)
F("tokmag", "nut", "Tökmag", "Pumpkin seeds", ["pumpkin seeds", "pepitas", "Kürbiskerne"], hU(), sNone(), X("g", "fMonLow", None, ("S7",), 3), G("y", ["fat"]), p=20)
F("lenmag", "nut", "Lenmag", "Flaxseed / linseed", ["flaxseed", "linseed", "Leinsamen"], hU(), sNone(), fNone(), G("y", ["insol"], "Rostja hashajtó hatású lehet; sok folyadékkal.", "Its fibre can be laxative; take with plenty of fluid."), p=10)
F("chia", "nut", "Chiamag", "Chia seeds", ["chia", "chia seeds", "aztékzsálya", "Chiasamen"], hU(), sNone(), fNone(), G("y", ["insol"]), p=10)
F("szezam", "nut", "Szezámmag / tahini", "Sesame / tahini", ["sesame", "tahini", "tahina", "Sesam"], hU(), sNone(), fNone(), G("y", ["fat"]), p=15)
F("mak", "nut", "Mák", "Poppy seed", ["poppy seed", "Mohn", "darált mák"], hU(), sNone(), fNone(), G("y", ["fat"]), p=20)

# ==================================================================== SPICES & HERBS, CONDIMENTS
F("so", "spice", "Só", "Salt", ["salt", "Salz", "tengeri só", "jódozott só"], hTol(), sNone(), fNone(), G("g", []), p=2)
F("fekete_bors", "spice", "Fekete bors", "Black pepper", ["black pepper", "pepper", "Pfeffer", "őrölt bors"],
  hList(s=("S5",), hu="A SIGHI a csípős fűszereket kerülendőnek tartja; a bors enyhébb, egyéni tolerancia.", en="SIGHI lists hot spices to avoid; pepper is milder – individual tolerance."), sNone(), fNone(), G("y", ["spicy"]), p=1)
F("pirospaprika", "spice", "Pirospaprika (édes, őrölt)", "Paprika powder (sweet)", ["paprika", "sweet paprika", "Paprikapulver", "édesnemes", "fűszerpaprika"],
  hTol(hu="A SIGHI az enyhe fűszereket jól tolerálhatónak tartja.", en="SIGHI rates mild spices as well tolerated."), sNone(), fNone(), G("g", []), p=2)
F("csipos_pirospaprika", "spice", "Csípős pirospaprika / chilipor / cayenne", "Hot paprika / chili powder / cayenne", ["hot paprika", "chili powder", "cayenne", "csípős őrölt paprika", "erős paprika"],
  hList(s=("S5", "S6")), sNone(), fNone(), G("r", ["spicy"]), p=1)
F("gyomber", "spice", "Gyömbér", "Ginger", ["ginger", "Ingwer"], hU(), sNone(), fNone(), G("y", ["spicy"], "Kis mennyiségben hányingert csillapíthat; nagyobb adagban csíp.", "Small amounts may ease nausea; larger amounts are pungent."), p=3)
F("fahej", "spice", "Fahéj", "Cinnamon", ["cinnamon", "Zimt"], hU(), sNone(), fNone(), G("g", []), p=1)
F("kurkuma", "spice", "Kurkuma", "Turmeric", ["turmeric", "Kurkuma", "curcuma"], hU(), sNone(), fNone(), G("g", []), p=1)
F("komeny", "spice", "Köménymag", "Caraway", ["caraway", "Kümmel", "kömény"], hTol(), sNone(), fNone(), G("g", [], "Hagyományosan szélhajtóként használják.", "Traditionally used to relieve gas."), p=1)
F("friss_fuszer", "spice", "Friss fűszernövények (petrezselyem, kapor, bazsalikom, oregánó, majoránna, kakukkfű)", "Fresh herbs (parsley, dill, basil, oregano, marjoram, thyme)", ["parsley", "dill", "basil", "oregano", "marjoram", "thyme", "petrezselyem", "kapor", "bazsalikom", "oregánó", "majoránna", "kakukkfű", "rozmaring", "rosemary", "Kräuter", "fűszernövények"],
  hTol(hu="A SIGHI a konyhai fűszernövényeket jól tolerálhatónak tartja.", en="SIGHI rates culinary herbs as well tolerated."), sNone(), fNone(), G("g", []), p=3)
F("menta", "spice", "Menta / borsmenta", "Mint / peppermint", ["mint", "peppermint", "Minze", "Pfefferminze", "borsmenta"], hTol(), sNone(), fNone(), G("y", [], "Reflux esetén ronthatja a panaszokat.", "May worsen symptoms in reflux."), p=3)
F("vanilia", "spice", "Vanília", "Vanilla", ["vanilla", "Vanille", "vaníliás cukor"], hU(), sNone(), fNone(), G("g", []), p=2)
F("husleveskocka", "spice", "Leveskocka / húsleves-alap", "Stock cube / bouillon", ["stock cube", "bouillon", "broth", "Brühwürfel", "leveskocka", "ételízesítő", "vegeta"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="A SIGHI kerülendőnek tartja: gyakran élesztőkivonatot és glutamátot tartalmaz.", en="SIGHI lists it to avoid: often contains yeast extract and glutamate."),
  sNone(), X("y", "fCheck", None, (), 4, hu="Hagyma-, fokhagymapor (fruktán), cukor lehet benne.", en="May contain onion/garlic powder (fructans), sugar."), G("y", []), p=5)
F("eleszto", "spice", "Élesztő", "Yeast", ["yeast", "Hefe", "sütőélesztő", "szárított élesztő"],
  hList(s=("S5", "S6"), hu="A SIGHI és a Balaicza-lista kerülendőnek tartja; sült kenyérben mért hisztamin nem volt kimutatható.", en="SIGHI and Balaicza list it to avoid; no histamine detected in baked bread."), sNone(), fNone(), G("y", ["gas"]), p=5)
F("eteleszet", "sauce", "Ételecet / szeszecet (10%)", "Spirit vinegar (distilled)", ["vinegar", "spirit vinegar", "distilled vinegar", "Branntweinessig", "ecet", "ételecet", "szeszecet"],
  hTol(hu="A SIGHI a desztillált (szesz-) ecetet és az almaecetet jól tolerálhatónak tartja.", en="SIGHI rates distilled (spirit) vinegar and apple cider vinegar as well tolerated."), sNone(), fNone(), G("y", ["acid"]), p=10)
F("borecet", "sauce", "Borecet / balzsamecet", "Wine vinegar / balsamic", ["wine vinegar", "balsamic", "Weinessig", "Balsamico", "balzsamecet", "borecet"],
  hList(s=("S5", "S6"), hu="Erjesztett, borból készült ecet – a SIGHI és a Balaicza-lista kerülendőnek tartja.", en="Fermented, wine-based vinegar – SIGHI and Balaicza list it to avoid."),
  sNone(), X("y", "fCheck", None, (), 4, hu="A balzsamecet szőlőmustot (fruktóz) tartalmaz.", en="Balsamic contains grape must (fructose)."), G("y", ["acid"]), p=10)
F("almaecet", "sauce", "Almaecet", "Apple cider vinegar", ["apple cider vinegar", "Apfelessig", "almaborecet"], hTol(), sNone(), fNone(), G("y", ["acid"]), p=10)
F("szojaszosz", "sauce", "Szójaszósz", "Soy sauce", ["soy sauce", "Sojasauce", "shoyu", "tamari"],
  X("r", "hFerm", "erjesztett szójatermékek: átlag 73.95 mg/kg (n.d.–730.06)", ("S2", "S5", "S6"), 1, "proc"), sNone(), fNone(), G("y", []), p=10)
F("worcester", "sauce", "Worcestershire-szósz", "Worcestershire sauce", ["worcestershire", "Worcestersauce"], X("r", "hList", None, ("S5",), 3, "proc"), sNone(), X("y", "fCheck", None, (), 4), G("y", ["acid"]), p=5)
F("mustar", "sauce", "Mustár", "Mustard", ["mustard", "Senf", "dijoni mustár", "plain mustard"],
  hList(s=("S6",), hu="A Balaicza-lista kerülendőként említi (ecet, fűszerek); mért adat nincs.", en="Mentioned to avoid in the Balaicza list (vinegar, spices); no measured data."),
  sNone(), X("g", "fSucrose", None, (), 4, hu="Kevés cukrot tartalmazhat – a szokásos mennyiségben nem jelentős.", en="May contain a little sugar – not significant in usual amounts."), G("y", ["acid", "spicy"]), p=10)
F("majonez", "sauce", "Majonéz", "Mayonnaise", ["mayonnaise", "mayo", "Mayonnaise", "tartármártás", "remoulade"],
  X("g", "hTol", None, ("S5",), 4, "proc", hu="Tojás, olaj, szeszecet – a SIGHI ezeket jól tolerálhatónak tartja. A mustártartalom miatt egyéni tolerancia.", en="Egg, oil, spirit vinegar – SIGHI rates these as tolerated. Individual tolerance due to mustard content."),
  sNone(), X("g", "fSucrose", None, (), 4), G("r", ["fat"], "Nagyon magas zsírtartalom (gyakran 40–80%).", "Very high fat (often 40–80%)."), p=15)
F("pesto", "sauce", "Pesto (bazsalikomos)", "Pesto (basil)", ["pesto", "Pesto"],
  X("r", "hFerm", None, ("S2", "S5"), 3, "proc", hu="Érlelt sajtot (parmezán) és dióféléket tartalmaz.", en="Contains aged cheese (parmesan) and nuts."), sNone(), fFr(hu="Fokhagymát tartalmaz (fruktán).", en="Contains garlic (fructans)."), G("y", ["fat"]), p=20)
F("bbq_szosz", "sauce", "BBQ szósz", "BBQ sauce", ["bbq sauce", "barbecue", "Grillsauce"],
  X("y", "hList", None, ("S5",), 4, "proc", hu="Paradicsom, ecet, gyakran Worcestershire-szósz.", en="Tomato, vinegar, often Worcestershire sauce."),
  X("y", "sCheck", None, (), 4), X("r", "fCheck", None, (), 4, hu="Gyakran fruktózszirupot, mézet, almalevet tartalmaz – nézd meg a címkét.", en="Often contains fructose syrup, honey, apple juice – check the label."), G("y", ["acid", "sugar"]), p=20)
F("salataontet", "sauce", "Salátaöntet (bolti)", "Salad dressing (bottled)", ["salad dressing", "Dressing", "öntet", "vinaigrette"],
  X("y", "hList", None, ("S5",), 4, "proc"), X("y", "sCheck", None, (), 4), X("y", "fCheck", None, (), 4), G("y", ["fat", "acid"]), p=20)
F("lekvar", "sauce", "Lekvár / dzsem (általános)", "Jam (general)", ["jam", "marmalade", "Marmelade", "Konfitüre", "dzsem", "lekvár", "baracklekvár", "eperlekvár"],
  X("u", "hFruit", None, (), 4, hu="A gyümölcs fajtájától függ – lásd az adott gyümölcsöt. A SIGHI az elfogadható gyümölcsből készült lekvárt jól tolerálhatónak tartja.", en="Depends on the fruit – see that fruit. SIGHI rates jam made from tolerated fruit as fine."),
  X("u", "sFruit", None, (), 4, hu="Szilva-, körte-, almalekvárban szorbit lehet; cukormentes változatban poliol.", en="Plum, pear, apple jam may contain sorbitol; sugar-free versions polyols."),
  X("y", "fCheck", None, (), 4, hu="Cukor + gyümölcs; gyakran glükóz-fruktóz szirup. Kis adagban (1 ek.) általában tűrhető.", en="Sugar + fruit; often glucose-fructose syrup. Small servings (1 tbsp) usually tolerated."), G("g", ["sugar"]), p=20)
F("mogyorokrem", "sauce", "Kakaós mogyorókrém", "Hazelnut cocoa spread", ["nutella", "hazelnut spread", "Nuss-Nougat-Creme", "kakaókrém"],
  X("y", "hList", None, ("S2", "S5"), 4, "proc", hu="Kakaó és dióféle – a SIGHI felszabadítóként jelöli; mért értékek alacsonyak.", en="Cocoa and nuts – SIGHI marks them as liberators; measured values are low."), sNone(), X("g", "fSucrose", None, (), 4), G("y", ["fat", "sugar"]), p=20)
F("humusz", "sauce", "Humusz", "Hummus", ["hummus", "houmous", "Hummus"],
  hLib(v="csicseriborsó: n.d.", s=("S1", "S5", "S6")), sNone(), fFr(hu="Fokhagymát tartalmaz (fruktán); a csicseriborsó GOS-ban gazdag.", en="Contains garlic (fructans); chickpeas are rich in GOS."), G("y", ["gas", "fat"]), p=50)
F("ajvar", "sauce", "Ajvár", "Ajvar", ["ajvar", "Ajvar", "paprikakrém"],
  X("r", "hHigh", "padlizsán: átlag 39.42 mg/kg", ("S1",), 3, "proc", hu="Paprika- és padlizsánkrém; a padlizsánban mért hisztamin magas.", en="Pepper and eggplant spread; eggplant has high measured histamine."),
  sNone(), X("y", "fCheck", None, ("S7",), 4), G("y", ["acid", "spicy"]), p=30)
F("paradicsomszosz", "sauce", "Paradicsomos tésztaszósz (bolti)", "Pasta sauce (tomato, jarred)", ["pasta sauce", "tomato sauce", "Tomatensauce", "bolognai alap", "napoli"],
  X("y", "hMod", "zúzott paradicsom: 1.22 mg/kg (n=3)", ("S1", "S5"), 4, "proc", hu="Paradicsomalapú; gyakran bort, sajtot is tartalmaz – nézd meg a címkét.", en="Tomato-based; often contains wine or cheese – check the label."),
  X("g", "sNone", None, (), 4), X("y", "fCheck", None, (), 4, hu="Hagyma, fokhagyma (fruktán), hozzáadott cukor.", en="Onion, garlic (fructans), added sugar."), G("y", ["acid"]), p=100)
F("sult_bab", "sauce", "Sült bab paradicsomszószban (konzerv)", "Baked beans (canned)", ["baked beans", "Baked Beans"],
  hLib(v="bab: n.d.", s=("S1", "S5")), sNone(), X("y", "fCheck", None, ("S7",), 3, hu="Hozzáadott cukor; a Monash szerint GOS-ban gazdag.", en="Added sugar; GOS-rich per Monash."), G("r", ["gas"]), p=150)
F("huskonzerv", "meat", "Húskonzerv (pl. löncshús)", "Canned meat (e.g. luncheon meat)", ["canned meat", "luncheon meat", "Dosenfleisch", "löncshús", "vagdalt"],
  X("r", "hList", None, ("S5",), 3, "proc", hu="A SIGHI a konzerv húsokat kerülendőnek tartja.", en="SIGHI lists canned meat to avoid."), sAnimal(), fAnimal(), G("y", ["fat"]), p=50)

# ==================================================================== OILS
F("napraforgoolaj", "oil", "Napraforgóolaj", "Sunflower oil", ["sunflower oil", "Sonnenblumenöl", "étolaj", "olaj"], X("g", "hTol", None, ("S5",), 4), sNone(), fNone(), G("y", ["fat"], "Kis mennyiségben főzéshez rendben; bő olajban sütve nem kímélő.", "Fine in small cooking amounts; deep-frying is not gentle."), p=10)
F("olivaolaj", "oil", "Olívaolaj", "Olive oil", ["olive oil", "Olivenöl", "extra szűz"], X("g", "hTol", None, ("S5",), 4), sNone(), fNone(), G("y", ["fat"]), p=10)
F("repceolaj", "oil", "Repceolaj", "Rapeseed / canola oil", ["rapeseed oil", "canola", "Rapsöl"], X("g", "hTol", None, ("S5",), 4), sNone(), fNone(), G("y", ["fat"]), p=10)
F("kokuszzsir", "oil", "Kókuszzsír / kókuszolaj", "Coconut oil", ["coconut oil", "Kokosöl"], hList(s=("S5",)), sNone(), fNone(), G("y", ["fat"]), p=10)
F("sertészsír", "oil", "Sertészsír", "Lard", ["lard", "Schmalz", "zsír"], X("g", "hTol", None, ("S5",), 4), sAnimal(), fAnimal(), G("y", ["fat"]), p=10)
F("margarin", "oil", "Margarin", "Margarine", ["margarine", "Margarine", "Rama"], X("g", "hTol", None, (), 4), sNone(), fNone(), G("y", ["fat"]), p=10)
F("dioolaj", "oil", "Dióolaj", "Walnut oil", ["walnut oil", "Walnussöl"], X("y", "hList", None, ("S5",), 3, hu="A SIGHI kockázatosnak jelöli.", en="SIGHI marks it as risky."), sNone(), fNone(), G("y", ["fat"]), p=10)
F("halolaj", "oil", "Halolaj", "Fish oil", ["fish oil", "Fischöl", "omega-3", "csukamájolaj"], X("y", "hList", None, ("S5",), 3, hu="A SIGHI kockázatosnak jelöli.", en="SIGHI marks it as risky."), sAnimal(), fAnimal(), G("y", ["fat"]), p=5)

# ==================================================================== SWEETENERS & SUGARS
F("cukor", "sweet", "Kristálycukor (szacharóz)", "Sugar (sucrose)", ["sugar", "sucrose", "Zucker", "Saccharose", "kristálycukor", "porcukor", "nádcukor", "cane sugar", "barna cukor"],
  hTol(hu="A SIGHI a cukrot jól tolerálhatónak tartja.", en="SIGHI rates sugar as well tolerated."), sNone(),
  X("g", "fSucrose", "50% fruktóz + 50% glükóz (kötött)", ("S16",), 2, hu="A szacharóz egyenlő arányban bomlik glükózra és fruktózra – a glükóz segíti a fruktóz felszívódását; kis mennyiségben (pl. sütemény) általában tűrhető.", en="Sucrose splits equally into glucose and fructose – glucose helps fructose absorption; small amounts (e.g. baked goods) are usually tolerated."),
  G("g", []), p=10)
F("szolocukor", "sweet", "Szőlőcukor (dextróz, glükóz)", "Dextrose (glucose)", ["dextrose", "glucose", "Traubenzucker", "dextróz", "glükóz"],
  hTol(), sNone(), X("g", "fGlucose", "0 g fruktóz", ("S15",), 2, hu="Nem tartalmaz fruktózt; a TUM klinikai útmutató szerint gyümölcsre szórva javíthatja a fruktóz tűrését.", en="Contains no fructose; per the TUM clinical guide, sprinkling it on fruit may improve fructose tolerance."), G("g", []), p=5)
F("mez", "sweet", "Méz", "Honey", ["honey", "Honig", "akácméz", "virágméz", "mézzel"],
  hTol(hu="A SIGHI a mézet jól tolerálhatónak tartja.", en="SIGHI rates honey as well tolerated."), sNone(),
  fFG(38.8, 33.9, r="r", s=("S17", "S7"), b="proc", hu="Szabad fruktóz 38,8 g, glükóz 33,9 g /100 g → kb. 4,9 g többletfruktóz; a Monash a magas FODMAP-tartalmú édesítők közé sorolja.", en="Free fructose 38.8 g, glucose 33.9 g /100 g → ~4.9 g excess fructose; Monash lists honey as a high-FODMAP sweetener."),
  G("y", ["sugar"]), p=20)
F("agave", "sweet", "Agávészirup", "Agave syrup", ["agave", "agave nectar", "Agavendicksaft", "agavé"],
  hTol(), sNone(), X("r", "fExcess", "szénhidrátjának ~90%-a fruktóz", ("S27",), 4, "proc", hu="Kifejezetten fruktózban gazdag (becslés szerint a szénhidrát ~90%-a); fruktóz-felszívódási zavarnál kerülendő.", en="Very fructose-rich (estimated ~90% of carbohydrate); avoid in fructose malabsorption."), G("y", ["sugar"]), p=15)
F("juharszirup", "sweet", "Juharszirup", "Maple syrup", ["maple syrup", "Ahornsirup"], hU(), sNone(), X("g", "fMonLow", None, ("S7",), 3, hu="A Monash alacsony FODMAP-tartalmú édesítőként sorolja.", en="Monash lists it as a low-FODMAP sweetener."), G("g", ["sugar"]), p=15)
F("rizsszirup", "sweet", "Rizsszirup (rizsmalátaszirup)", "Rice malt syrup", ["rice syrup", "rice malt syrup", "Reissirup"], hU(), sNone(), X("g", "fMonLow", None, ("S7",), 3), G("g", ["sugar"]), p=15)
F("fruktoz", "sweet", "Fruktóz (gyümölcscukor)", "Fructose (fruit sugar)", ["fructose", "Fruchtzucker", "Fruktose", "gyümölcscukor", "levulóz"],
  hTol(hu="Hisztamin szempontjából nem releváns.", en="Not relevant for histamine."), sNone(), X("r", "fPure", "100% fruktóz", (), 2, hu="Tiszta fruktóz – fruktóz-felszívódási zavarnál kerülendő.", en="Pure fructose – avoid in fructose malabsorption."), G("y", ["sugar"]), p=5)
F("glukoz_fruktoz_szirup", "sweet", "Glükóz-fruktóz szirup", "Glucose-fructose syrup", ["glucose-fructose syrup", "Glukose-Fruktose-Sirup", "glükóz-fruktózszörp", "izoglükóz"],
  hTol(hu="Hisztamin szempontjából nem releváns.", en="Not relevant for histamine."), sNone(),
  X("y", "fSyrupGF", "fruktóz: 5–50% (szárazanyag)", ("S22",), 2, hu="Az EU-szabály szerint ez a név azt jelzi, hogy a glükóz van túlsúlyban (a fruktóz legfeljebb 50%). Mennyiségtől függően terhelő lehet.", en="Under EU rules this name means glucose predominates (fructose at most 50%). Can be burdensome depending on amount."),
  G("y", ["sugar"]), p=10)
F("fruktoz_glukoz_szirup", "sweet", "Fruktóz-glükóz szirup", "Fructose-glucose syrup", ["fructose-glucose syrup", "Fruktose-Glukose-Sirup", "fruktóz-glükózszörp", "HFCS", "high fructose corn syrup", "kukoricaszirup"],
  hTol(hu="Hisztamin szempontjából nem releváns.", en="Not relevant for histamine."), sNone(),
  X("r", "fSyrupFG", "fruktóz: >50% (szárazanyag)", ("S22",), 2, hu="Az EU-szabály szerint ez a név azt jelzi, hogy a fruktóz van túlsúlyban – többletfruktózt jelent.", en="Under EU rules this name means fructose predominates – it supplies excess fructose."),
  G("y", ["sugar"]), p=10)
F("invertcukor", "sweet", "Invertcukor(szirup)", "Invert sugar (syrup)", ["invert sugar", "Invertzucker", "invertcukorszirup", "műméz"],
  hTol(), sNone(), X("g", "fBal", "fruktóz:glükóz ≈ 1:1", ("S22",), 2, hu="Szabad fruktóz és glükóz kb. 1:1 arányban – kis mennyiségben általában tűrhető.", en="Free fructose and glucose about 1:1 – usually tolerated in small amounts."), G("y", ["sugar"]), p=10)
F("stevia", "sweet", "Stevia (szteviol-glikozidok, E960)", "Stevia (steviol glycosides, E960)", ["stevia", "E960", "steviol"],
  hTol(hu="A SIGHI a steviát jól tolerálhatónak tartja.", en="SIGHI rates stevia as well tolerated."), sNone(hu="Nem poliol. Egyes asztali termékekben eritrittel keverik – nézd meg a címkét.", en="Not a polyol. Some tabletop products mix it with erythritol – check the label."), fNone(), G("g", []), p=1)
F("cukormentes_rago", "sweet", "Cukormentes rágógumi / cukorka", "Sugar-free gum / candy", ["sugar-free gum", "chewing gum", "Kaugummi", "rágó", "cukormentes cukorka", "mentolos cukorka"],
  X("g", "hNoRel", None, (), 4), X("r", "sAdded", "jellemzően 10% feletti poliol (szorbit, xilit, mannit, maltit)", ("S7", "S10", "S19"), 2, "proc", hu="Szorbitot, xilitet, mannitot tartalmaz – a Monash szerint a cukormentes édességek fő poliolforrások; 10% feletti poliol esetén kötelező a „túlzott fogyasztása hashajtó hatású lehet” figyelmeztetés.", en="Contains sorbitol, xylitol, mannitol – Monash names sugar-free sweets as main polyol sources; >10% polyols requires the 'may produce laxative effects' warning."),
  X("y", "fSorbitolWorse", None, ("S26",), 3, hu="Fruktózt általában nem tartalmaz, de a szorbit rontja a fruktóz felszívódását.", en="Usually no fructose, but sorbitol impairs fructose absorption."), G("y", ["ferm"], "Sok poliol hasmenést, puffadást okozhat.", "Lots of polyols can cause diarrhoea and bloating."), p=3)
F("csoki_tej", "sweet", "Tejcsokoládé", "Milk chocolate", ["milk chocolate", "Milchschokolade", "csoki", "csokoládé"],
  X("y", "hLib", "csokoládé/kakaó: átlag n.d. (n.d.–1.98 mg/kg)", ("S2", "S5", "S6"), 4, "proc", hu="Mért hisztamin alacsony; a kakaót a SIGHI és a Balaicza-lista felszabadítónak tartja – nem igazolt.", en="Measured histamine is low; SIGHI and Balaicza consider cocoa a liberator – unproven."),
  sNone(hu="Cukormentes (maltitos) változatban poliol!", en="Sugar-free (maltitol) versions contain polyols!"), X("g", "fSucrose", None, (), 4), G("y", ["fat", "sugar"]), p=25)
F("csoki_et", "sweet", "Étcsokoládé", "Dark chocolate", ["dark chocolate", "Zartbitterschokolade", "étcsoki", "keserű csokoládé"],
  X("y", "hLib", "csokoládé/kakaó: átlag n.d. (n.d.–1.98 mg/kg)", ("S2", "S5"), 4, "proc"), sNone(), X("g", "fMonLow", None, ("S7",), 3, hu="A Monash az étcsokoládét alacsony FODMAP-tartalmú édességként sorolja.", en="Monash lists dark chocolate as a low-FODMAP sweet."), G("y", ["fat", "caff"]), p=25)
F("csoki_feher", "sweet", "Fehér csokoládé", "White chocolate", ["white chocolate", "weiße Schokolade"], hTol(hu="A SIGHI a fehér csokoládét jól tolerálhatónak tartja (nincs benne kakaószárazanyag).", en="SIGHI rates white chocolate as well tolerated (no cocoa solids)."), sNone(), X("g", "fSucrose", None, (), 4), G("y", ["fat", "sugar"]), p=25)
F("cukormentes_csoki", "sweet", "Cukormentes csokoládé (maltittal)", "Sugar-free chocolate (maltitol)", ["sugar-free chocolate", "zuckerfreie Schokolade", "diabetikus csoki"],
  X("y", "hLib", None, ("S2", "S5"), 4, "proc"), X("r", "sAdded", None, ("S23", "S19"), 2, "proc", hu="Jellemzően maltit (E965) vagy más poliol az édesítő – nagyobb mennyiségben hasmenést okozhat.", en="Usually sweetened with maltitol (E965) or other polyols – larger amounts may cause diarrhoea."),
  X("g", "fNone", None, (), 4), G("y", ["fat", "ferm"]), p=25)
F("fagylalt", "sweet", "Fagylalt / jégkrém (vaníliás)", "Ice cream (vanilla)", ["ice cream", "Eis", "Speiseeis", "jégkrém"],
  X("g", "hTol", None, ("S5",), 4, "proc", hu="Vaníliás, tejes alapnál alacsony kockázat; kakaós, epres, diós ízeknél óvatosan.", en="Low risk for plain vanilla dairy; caution with cocoa, strawberry, nut flavours."),
  X("g", "sNone", None, (), 4, hu="Cukormentes/light változatokban poliol lehet.", en="Sugar-free/light versions may contain polyols."), X("y", "fCheck", None, (), 4, hu="Gyakran glükóz-fruktóz szirupot tartalmaz.", en="Often contains glucose-fructose syrup."), G("y", ["fat", "sugar"]), p=100)
F("muzliszelet", "sweet", "Müzliszelet / gabonaszelet", "Cereal / granola bar", ["cereal bar", "granola bar", "Müsliriegel", "zabszelet"],
  X("y", "hList", None, ("S5",), 4, "proc"), X("y", "sCheck", None, (), 4, hu="Gyakran tartalmaz szorbitot (nedvesítőszerként) vagy maltitot.", en="Often contains sorbitol (as humectant) or maltitol."),
  X("r", "fCheck", None, (), 4, hu="Gyakran fruktóz, fruktóz-glükóz szirup, méz, aszalt gyümölcs.", en="Often fructose, fructose-glucose syrup, honey, dried fruit."), G("y", ["sugar"]), p=25)

# ==================================================================== DRINKS
F("viz", "drink", "Víz (szénsavmentes)", "Water (still)", ["water", "Wasser", "ásványvíz", "csapvíz", "mineral water"], hTol(), sNone(), fNone(), G("g", ["bland"]), p=250)
F("szodaviz", "drink", "Szénsavas víz / szóda", "Sparkling water", ["sparkling water", "soda water", "Sprudel", "szóda", "buborékos víz"], hTol(), sNone(), fNone(), G("y", ["carb"]), p=250)
F("kave", "drink", "Kávé", "Coffee", ["coffee", "Kaffee", "espresso", "eszpresszó", "cappuccino", "latte"],
  X("y", "hList", None, ("S5",), 3, hu="A SIGHI kockázatosnak jelöli a kávét és eszpresszót.", en="SIGHI marks coffee and espresso as risky."), sNone(), fNone(),
  G("r", ["caff", "acid"], "Az irritált gyomrot és a refluxot gyakran rontja.", "Often worsens an irritated stomach and reflux."), p=150)
F("fekete_tea", "drink", "Fekete tea", "Black tea", ["black tea", "schwarzer Tee", "tea"], X("y", "hList", None, ("S5", "S6"), 3), sNone(), fNone(), G("y", ["caff"]), p=250)
F("zold_tea", "drink", "Zöld tea", "Green tea", ["green tea", "grüner Tee", "matcha"], X("y", "hList", None, ("S5",), 3), sNone(), fNone(), G("y", ["caff"]), p=250)
F("kamillatea", "drink", "Kamillatea", "Chamomile tea", ["chamomile", "Kamillentee", "kamilla", "gyógytea", "herbal tea"], hTol(hu="A SIGHI a gyógyteákat (a csalán kivételével) jól tolerálhatónak tartja.", en="SIGHI rates herbal teas (except nettle) as well tolerated."), sNone(), fNone(), G("g", ["bland"]), p=250)
F("rooibos", "drink", "Rooibos tea", "Rooibos tea", ["rooibos", "Rotbuschtee"], hTol(), sNone(), fNone(), G("g", []), p=250)
F("csalantea", "drink", "Csalántea", "Nettle tea", ["nettle tea", "Brennnesseltee", "csalán"], hList(s=("S5",)), sNone(), fNone(), G("g", []), p=250)
F("mate", "drink", "Mate tea", "Mate tea", ["mate", "yerba mate", "Matetee"], X("y", "hDAO", None, ("S5",), 4, hu="A SIGHI DAO-gátlónak tartja; nem kellően igazolt.", en="SIGHI regards it as a DAO blocker; not sufficiently proven."), sNone(), fNone(), G("y", ["caff"]), p=250)
F("narancsle", "drink", "Narancslé (100%)", "Orange juice (100%)", ["orange juice", "Orangensaft", "narancsital"],
  hLib(v="0.46 mg/kg (n.d.–1.32; n=11)", s=("S1", "S5", "S6"), hu="Mért szintje alacsony (valószínűleg feldolgozási higiénia miatt); a citrusféléket egyes listák felszabadítónak tartják.", en="Measured level is low (probably processing hygiene); some lists consider citrus a liberator."),
  sNone(), fFG(2.5, 2.6, s=("S17",), b="juice"), G("r", ["acid", "sugar"], "Savas – az irritált gyomrot és a refluxot gyakran rontja.", "Acidic – often worsens an irritated stomach and reflux."), p=200)
F("grapefruitle", "drink", "Grapefruitlé", "Grapefruit juice", ["grapefruit juice", "Grapefruitsaft"], hLib(v="0.31 mg/kg (n.d.–1.74; n=10)", s=("S1", "S5")), sNone(), fFG(2.1, 2.4, s=("S17",), b="juice"), G("r", ["acid"]), p=200)
F("ananaszle", "drink", "Ananászlé", "Pineapple juice", ["pineapple juice", "Ananassaft"], hLib(v="2.44 mg/kg (n.d.–4.61; n=12)", s=("S1", "S5")), sMonLow(), fFG(2.4, 2.1, r="y", b="juice", hu="Lében nagyobb adag fogy – a fruktóz összeadódik.", en="Juice servings are larger – fructose adds up."), G("y", ["acid"]), p=200)
F("szolole", "drink", "Szőlőlé", "Grape juice", ["grape juice", "Traubensaft", "szőlőital"], hU(), sU(), X("y", "fHighTot", None, ("S15",), 4, "juice", hu="A szőlőben a fruktóz és glükóz kiegyenlített (7,1/7,1 g), de lében nagy mennyiség fogy.", en="Grapes have balanced fructose and glucose (7.1/7.1 g), but juice servings are large."), G("y", ["sugar"]), p=200)
F("kola", "drink", "Kóla (cukros)", "Cola (sugared)", ["cola", "coke", "Cola", "coca-cola", "pepsi", "üdítő"],
  X("u", "hNoData", None, (), 5), sNone(), X("y", "fCheck", None, (), 4, hu="Cukrot vagy glükóz-fruktóz szirupot tartalmaz – az összetevőlistától függ.", en="Contains sugar or glucose-fructose syrup – depends on the ingredient list."),
  G("r", ["carb", "caff", "acid", "sugar"]), p=330)
F("kola_zero", "drink", "Kóla zero / light", "Cola zero / diet", ["cola zero", "diet coke", "cola light", "Freeway zero", "zero"],
  X("u", "hNoData", None, (), 5), X("g", "sNone", None, (), 4, hu="Általában nem poliollal, hanem intenzív édesítőkkel (aszpartám, aceszulfám-K, ciklamát) készül.", en="Usually sweetened with intense sweeteners (aspartame, acesulfame-K, cyclamate), not polyols."), fNone(),
  G("r", ["carb", "caff", "acid"]), p=330)
F("energiaital", "drink", "Energiaital", "Energy drink", ["energy drink", "Energydrink", "red bull", "energia ital"],
  X("y", "hList", None, ("S5",), 4, hu="A SIGHI a teobromin-tartalmú energiaitalokat kerülendőnek tartja.", en="SIGHI lists theobromine-containing energy drinks to avoid."), X("y", "sCheck", None, (), 4), X("y", "fCheck", None, (), 4), G("r", ["carb", "caff", "sugar"]), p=250)
F("sor", "drink", "Sör", "Beer", ["beer", "Bier", "lager", "IPA", "búzasör"],
  X("r", "hDAO", "átlag 1.23 mg/l (n.d.–21.60; n=176)", ("S2", "S5", "S6"), 1, "proc", hu="A mért átlag alacsony, de egyes mintákban magasabb; az alkohol szakmai ajánlások szerint gátolhatja a hisztaminlebontást (DAO).", en="Measured average is low but some samples are higher; per professional guidance alcohol may impair histamine breakdown (DAO)."),
  sNone(), X("g", "fNone", None, (), 4), G("r", ["alc", "carb"]), p=500)
F("alkoholmentes_sor", "drink", "Alkoholmentes sör", "Alcohol-free beer", ["alcohol-free beer", "non-alcoholic beer", "alkoholfreies Bier"],
  X("y", "hFerm", None, ("S2",), 4, "proc", hu="Erjesztett ital; alkohol nélkül, de hisztamin előfordulhat (sörre mért adat: átlag 1.23 mg/l).", en="Fermented drink; no alcohol, but histamine can occur (beer data: mean 1.23 mg/l)."), sNone(), X("y", "fCheck", None, (), 4, hu="Ízesített változatok gyümölcslevet, cukrot tartalmazhatnak.", en="Flavoured versions may contain juice, sugar."), G("y", ["carb"]), p=500)
F("voros_bor", "drink", "Vörösbor", "Red wine", ["red wine", "Rotwein", "bor", "wine"],
  X("r", "hDAO", "borok: átlag 3.63 mg/l (0.09–34.25; n=299)", ("S2", "S5", "S6"), 1, "proc", hu="Erjesztett ital + alkohol (DAO-gátlás). A szakmai listák a vörösbort különösen kerülendőnek tartják.", en="Fermented drink + alcohol (DAO inhibition). Professional lists single out red wine to avoid."),
  sNone(), X("y", "fCheck", None, (), 4, hu="Száraz borban kevés a maradék cukor; édes borokban több.", en="Dry wine has little residual sugar; sweet wines more."), G("r", ["alc", "acid"]), p=150)
F("feher_bor", "drink", "Fehérbor / rozé", "White / rosé wine", ["white wine", "Weißwein", "rosé", "fröccs"],
  X("r", "hDAO", "borok: átlag 3.63 mg/l (0.09–34.25; n=299)", ("S2", "S5"), 1, "proc"), sNone(), X("y", "fCheck", None, (), 4), G("r", ["alc", "acid"]), p=150)
F("pezsgo", "drink", "Pezsgő", "Sparkling wine", ["sparkling wine", "champagne", "prosecco", "Sekt", "cava"],
  X("r", "hDAO", "borok: átlag 3.63 mg/l", ("S2", "S6"), 3, "proc", hu="A Balaicza-lista a pezsgőt kifejezetten kerülendőnek tartja.", en="The Balaicza list specifically advises against sparkling wine."), sNone(), X("y", "fCheck", None, (), 4), G("r", ["alc", "carb", "acid"]), p=120)
F("palinka", "drink", "Pálinka / tiszta párlat (vodka, gin)", "Clear spirits (fruit brandy, vodka, gin)", ["spirits", "vodka", "gin", "pálinka", "brandy", "Schnaps", "rum", "whisky"],
  X("y", "hDAO", None, ("S5",), 3, hu="A SIGHI a tiszta párlatokat kockázatosnak (nem kerülendőnek) jelöli; az alkohol DAO-gátló hatású lehet.", en="SIGHI marks clear spirits as risky (not avoid); alcohol may inhibit DAO."), sNone(), X("g", "fNone", None, (), 4, hu="Lepárlás után cukor alig marad.", en="Hardly any sugar remains after distillation."), G("r", ["alc"]), p=40)
F("likor", "drink", "Likőr", "Liqueur", ["liqueur", "Likör", "krémlikőr"], X("r", "hDAO", None, ("S6", "S5"), 3), X("u", "sNoData", None, (), 5), X("y", "fCheck", None, (), 4), G("r", ["alc", "sugar"]), p=40)
F("kakao_ital", "drink", "Kakaó (ital)", "Hot chocolate / cocoa drink", ["cocoa", "hot chocolate", "Kakao", "kakaó", "kakaópor"],
  X("y", "hLib", "csokoládé/kakaó: n.d. (n.d.–1.98 mg/kg)", ("S2", "S5", "S6"), 4, "proc"), sNone(), X("g", "fSucrose", None, (), 4), G("y", ["fat"]), p=200)
F("kombucha", "drink", "Kombucha", "Kombucha", ["kombucha"], X("y", "hFerm", None, ("S5",), 4, "proc", hu="Erjesztett ital – a SIGHI az erjesztett termékeket kerülendőnek tartja; mért adat nincs.", en="Fermented drink – SIGHI lists fermented products to avoid; no measured data."), sNone(), fU(), G("y", ["acid", "carb"]), p=250)

# ==================================================================== READY MEALS
F("pizza", "ready", "Pizza (sajtos-paradicsomos)", "Pizza (cheese & tomato)", ["pizza", "margherita", "Pizza"],
  X("r", "hHigh", None, ("S1", "S2", "S5"), 3, "proc", hu="Paradicsom + érlelt sajt (+ gyakran szalámi) – több hisztaminforrás egyben.", en="Tomato + aged cheese (+ often salami) – several histamine sources together."),
  X("g", "sNone", None, (), 4), fFr(hu="Búzás tészta (fruktán), paradicsomszósz, néha hagyma/fokhagyma.", en="Wheat base (fructans), tomato sauce, sometimes onion/garlic."), G("r", ["fat", "acid"]), p=300)
F("lasagne", "ready", "Lasagne", "Lasagne", ["lasagne", "lasagna", "Lasagne"],
  X("r", "hHigh", None, ("S1", "S2", "S5"), 3, "proc", hu="Paradicsom, érlelt sajt, darált hús.", en="Tomato, aged cheese, minced meat."), X("g", "sNone", None, (), 4), fFr(), G("r", ["fat", "acid"]), p=300)
F("husleves", "ready", "Húsleves (házi, csirke)", "Chicken soup (homemade)", ["chicken soup", "Hühnersuppe", "erőleves", "broth", "tyúkhúsleves"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="A SIGHI a hosszan főzött alaplét/erőlevest kerülendőnek tartja; frissen, rövidebb főzéssel és azonnal fogyasztva kisebb a kockázat. Ne tárold napokig!", en="SIGHI lists long-cooked stock/broth to avoid; lower risk when fresh, shorter-cooked and eaten immediately. Don't keep for days!"),
  sNone(), X("y", "fFructan", None, (), 4, hu="A hagyma fruktánjai a lébe oldódnak.", en="Onion fructans dissolve into the broth."), G("g", ["bland", "cooked"], "Meleg, zsírszegény leves általában kíméletes.", "Warm, low-fat soup is usually gentle."), p=300)
F("fozelek", "ready", "Főzelék (tejfölös-rántásos)", "Hungarian vegetable stew (főzelék)", ["főzelék", "tökfőzelék", "krumplifőzelék", "zöldbabfőzelék", "vegetable stew"],
  X("y", "hList", None, ("S5",), 4, "proc", hu="Tejföl (savanyított), zöldségfüggő.", en="Sour cream (soured), depends on the vegetable."), sNone(), X("g", "fVegLow", None, ("S16",), 4), G("y", ["fat"], "A rántás és tejföl zsírtartalma miatt; habarás nélkül kíméletesebb.", "Due to roux and sour cream fat; gentler without them."), p=300)
F("rantott_hus", "ready", "Rántott hús", "Breaded fried cutlet (schnitzel)", ["schnitzel", "Wiener Schnitzel", "rántott csirke", "breaded"],
  X("g", "hFreshMeat", None, ("S2", "S5"), 3, "proc", hu="Friss húsból azonnal elkészítve alacsony kockázat.", en="Low risk when made from fresh meat and eaten right away."), sAnimal(), fFr(hu="Búzás panír (fruktán) – kis mennyiség.", en="Wheat breading (fructans) – small amount."), G("r", ["fried", "fat"]), p=150)
F("porkolt", "ready", "Pörkölt / paprikás", "Hungarian stew (pörkölt)", ["pörkölt", "paprikás", "goulash stew", "Gulasch"],
  X("y", "hList", None, ("S5",), 4, "proc", hu="Hosszú főzés, gyakran előző napi melegítés – a hisztamin nőhet; csípős fűszerek.", en="Long cooking, often reheated next day – histamine may rise; hot spices."), sNone(), fFr(hu="Sok hagyma (fruktán).", en="Lots of onion (fructans)."), G("r", ["fat", "spicy"]), p=300)
F("gulyas", "ready", "Gulyásleves", "Goulash soup", ["goulash", "gulyás", "Gulaschsuppe", "babgulyás"],
  X("y", "hList", None, ("S5",), 4, "proc"), sNone(), fFr(), G("y", ["spicy", "fat"]), p=300)
F("sult_krumpli", "ready", "Sült krumpli / hasábburgonya", "French fries", ["fries", "french fries", "chips", "Pommes", "hasábburgonya"],
  X("g", "hND", "burgonya: n.d.", ("S1",), 3, "proc"), sNone(), fNone(), G("r", ["fried", "fat"]), p=150)
F("chips", "ready", "Burgonyachips", "Potato crisps / chips", ["crisps", "potato chips", "Kartoffelchips", "chips"],
  X("g", "hND", "burgonya: n.d.", ("S1",), 4, "proc", hu="Ízesített változatokban élesztőkivonat, glutamát, hagymapor lehet.", en="Flavoured versions may contain yeast extract, glutamate, onion powder."), sNone(), X("g", "fNone", None, (), 4, hu="Natúr változatban nem jelentős.", en="Not significant in plain versions."), G("r", ["fried", "fat"]), p=30)
F("fagyasztott_zoldseg", "ready", "Fagyasztott zöldségkeverék", "Frozen mixed vegetables", ["frozen vegetables", "Tiefkühlgemüse", "mirelit zöldség", "zöldségkeverék"],
  hTol(hu="A SIGHI a frissen fagyasztott zöldségeket jól tolerálhatónak tartja (a nem felsoroltakat).", en="SIGHI rates frozen vegetables (not otherwise listed) as well tolerated."), sNone(), X("y", "fCheck", None, (), 4, hu="Borsó, hagyma lehet benne.", en="May contain peas, onion."), G("g", ["cooked"]), p=150)
F("instant_teszta", "ready", "Instant (zacskós) tésztaleves", "Instant noodle soup", ["instant noodles", "ramen", "Instantnudeln", "zacskós leves", "instant leves"],
  X("y", "hList", None, ("S5",), 3, "proc", hu="Gyakran élesztőkivonat, glutamát, szójaszósz.", en="Often yeast extract, glutamate, soy sauce."), sNone(), X("y", "fCheck", None, (), 4), G("y", ["fat"]), p=300)
F("szendvics", "ready", "Bolti szendvics (sonkás-sajtos)", "Shop sandwich (ham & cheese)", ["sandwich", "Sandwich", "melegszendvics", "toast"],
  X("y", "hList", None, ("S2", "S5"), 4, "proc", hu="Sajt (érettségtől függ) és sonka – összetevőfüggő.", en="Cheese (depends on maturity) and ham – ingredient-dependent."), sNone(), fFr(), G("y", ["fat"]), p=150)
F("protein_puding", "ready", "Protein puding (általános)", "Protein pudding (general)", ["protein pudding", "high protein", "fehérjepuding", "Proteinpudding"],
  X("g", "hND", "tej: n.d.", ("S2",), 4, "proc", hu="Tejalapú; kakaós változatban kakaó (feltételezett felszabadító).", en="Milk-based; cocoa versions contain cocoa (assumed liberator)."),
  X("y", "sCheck", None, (), 4, hu="Legtöbbször intenzív édesítőt (szukralóz, aceszulfám-K) tartalmaz, de egyes termékekben poliol is lehet – nézd meg a címkét.", en="Usually intense sweeteners (sucralose, acesulfame-K), but some contain polyols – check the label."),
  X("g", "fNone", None, (), 4), G("g", []), p=200)

# ==================================================================== ADDITIVES
ADD = []
def A(id, code, hu, en, syn, h, s, f, g, cls_hu, cls_en, nhu=None, nen=None):
    d = {"id": id, "cat": "additive", "code": code, "n": {"hu": hu, "en": en}, "syn": syn, "h": h, "s": s, "f": f, "g": g, "cls": {"hu": cls_hu, "en": cls_en}}
    if nhu: d["note"] = {"hu": nhu, "en": nen or nhu}
    ADD.append(d)

def hNR(): return X("g", "hNoRel", None, (), 4)
def sNR(): return X("g", "sNotPolyol", None, (), 4)
def fNR(): return X("g", "fNone", None, (), 4)
def gOK(tags=(), hu=None, en=None): return G("g", tags, hu, en)

def polyol(id, code, hu, en, syn, rating="r", lvl=2, src=("S23", "S7", "S19"), thu=None, ten=None, gnote_hu=None, gnote_en=None):
    A(id, code, hu, en, syn, hNR(),
      X(rating, "sPolyol", None, src, lvl, "proc", thu, ten),
      X("y", "fSorbitolWorse", None, ("S26",), 3, hu="Nem fruktóz, de a poliolok (főleg a szorbit) ronthatják a fruktóz felszívódását; örökletes fruktózintoleranciában (HFI) a szorbit is tilos.", en="Not fructose, but polyols (especially sorbitol) may impair fructose absorption; in hereditary fructose intolerance (HFI) sorbitol is also forbidden."),
      G("y", ["ferm"], gnote_hu or "Nagyobb mennyiségben puffadást, hasmenést okozhat.", gnote_en or "Larger amounts can cause bloating and diarrhoea."),
      "Édesítőszer / nedvesítőszer (poliol)", "Sweetener / humectant (polyol)")

polyol("e420", "E420", "Szorbit (szorbitol, szorbitszirup)", "Sorbitol (sorbitol syrup)", ["sorbitol", "szorbit", "szorbitol", "szorbitok", "sorbitols", "Sorbit", "glucitol", "E420i", "E420ii", "szorbitszirup", "D-szorbit"],
       src=("S10", "S23", "S7", "S19"), lvl=1,
       thu="Rosszul felszívódó poliol: a vizsgálatok szerint egészségesek és IBS-es betegek nagy része sem szívja fel teljesen; fermentálódik a vastagbélben. 10% feletti hozzáadott poliol esetén kötelező a hashajtó hatásra figyelmeztető felirat.",
       ten="Poorly absorbed polyol: most healthy people and IBS patients do not fully absorb it; it is fermented in the colon. Over 10% added polyols the laxative warning is mandatory.")
polyol("e421", "E421", "Mannit (mannitol)", "Mannitol", ["mannitol", "mannit", "Mannit", "mannite"], src=("S10", "S23", "S7"), lvl=1,
       thu="Rosszul felszívódó poliol; IBS-ben is gyakran malabszorbeálódik. Természetesen gombában, zellerben fordul elő.", ten="Poorly absorbed polyol; often malabsorbed in IBS. Occurs naturally in mushrooms and celery.")
polyol("e953", "E953", "Izomalt", "Isomalt", ["isomalt", "izomalt", "Isomalt"], thu="Gluko-szorbitból és gluko-mannitból álló poliol – rosszul szívódik fel.", ten="A polyol made of gluco-sorbitol and gluco-mannitol – poorly absorbed.")
polyol("e965", "E965", "Maltit (maltitol, maltitszirup)", "Maltitol (maltitol syrup)", ["maltitol", "maltit", "Maltit", "maltitszirup", "maltitol syrup", "maltitole", "maltitok"], thu="Cukormentes csokoládék, proteinszeletek gyakori édesítője – rosszul felszívódó poliol.", ten="Common sweetener in sugar-free chocolate and protein bars – a poorly absorbed polyol.")
polyol("e966", "E966", "Laktit (laktitol)", "Lactitol", ["lactitol", "laktit", "Lactit"])
polyol("e967", "E967", "Xilit (xilitol, nyírfacukor)", "Xylitol (birch sugar)", ["xylitol", "xilit", "xilitol", "Xylit", "nyírfacukor", "birch sugar"], thu="Poliol; a Monash a cukormentes termékekben található poliolok között említi.", ten="Polyol; Monash names it among polyols in sugar-free products.")
polyol("e964", "E964", "Poliglicitszirup", "Polyglycitol syrup", ["polyglycitol", "poliglicit", "hidrogénezett keményítő-hidrolizátum", "hydrogenated starch hydrolysate"])
A("e968", "E968", "Eritrit (eritritol)", "Erythritol", ["erythritol", "eritrit", "eritritol", "Erythrit"], hNR(),
  X("y", "sErythritol", "ADI: 0.5 g/ttkg/nap", ("S18", "S7"), 1, "proc", hu="Nagyrészt felszívódik és változatlanul ürül, ezért jobban tűrhető, mint a többi poliol – de nagyobb adagban hasmenést okozhat (EFSA 2023). A Monash a cukormentes termékek poliolja között említi.", en="Largely absorbed and excreted unchanged, so better tolerated than other polyols – but larger doses can cause diarrhoea (EFSA 2023). Monash names it among polyols in sugar-free products."),
  X("g", "fNone", None, (), 4), G("y", ["ferm"]), "Édesítőszer (poliol)", "Sweetener (polyol)")
A("e422", "E422", "Glicerin (glicerol)", "Glycerol (glycerine)", ["glycerol", "glicerin", "glycerin", "Glycerin", "nedvesítőszer"], hNR(),
  X("g", "sGlycerol", None, (), 4, hu="Bár kémiailag három hidroxilcsoportos alkohol, nem tartozik a FODMAP-poliolok (szorbit, mannit stb.) közé, jól felszívódik.", en="Although chemically a three-hydroxyl alcohol, it is not among the FODMAP polyols (sorbitol, mannitol, etc.) and is well absorbed."),
  fNR(), gOK(), "Nedvesítőszer / stabilizátor", "Humectant / stabiliser")
A("e1200", "E1200", "Polidextróz", "Polydextrose", ["polydextrose", "polidextróz", "Polydextrose", "térfogatnövelő szer"], hNR(), sNR(), fNR(),
  G("y", ["ferm"], "Fermentálható rost – nagyobb mennyiségben puffaszthat.", "Fermentable fibre – larger amounts may cause gas."), "Térfogatnövelő szer / rost", "Bulking agent / fibre")
A("inulin", "", "Inulin / cikóriarost", "Inulin / chicory fibre", ["inulin", "chicory fibre", "chicory root fiber", "cikória", "cikóriarost", "Inulin", "Chicorée-Faser", "Zichorienwurzelfaser"], hNR(), sNR(),
  X("y", "fFructan", None, ("S7", "S16"), 3, hu="Fruktózláncokból álló fruktán – nem szabad fruktóz, de fruktóz-felszívódási zavarban és IBS-ben gyakran panaszt okoz.", en="A fructan made of fructose chains – not free fructose, but often causes symptoms in fructose malabsorption and IBS."),
  G("y", ["gas", "ferm"]), "Élelmi rost (fruktán)", "Dietary fibre (fructan)")
A("fos", "", "Oligofruktóz / FOS (frukto-oligoszacharid)", "Oligofructose / FOS", ["oligofructose", "oligofruktóz", "FOS", "fructooligosaccharides", "frukto-oligoszacharid", "Oligofruktose"], hNR(), sNR(),
  X("y", "fFructan", None, ("S7",), 3), G("y", ["gas", "ferm"]), "Élelmi rost (fruktán)", "Dietary fibre (fructan)")
A("e200", "E200", "Szorbinsav", "Sorbic acid", ["sorbic acid", "szorbinsav", "Sorbinsäure"], hNR(),
  X("g", "sNotSorbitol", None, (), 2, hu="NEM szorbit! Tartósítószer, a neve hasonló, de nem poliol.", en="NOT sorbitol! A preservative with a similar name, but not a polyol."), fNR(), gOK(), "Tartósítószer", "Preservative")
A("e202", "E202", "Kálium-szorbát", "Potassium sorbate", ["potassium sorbate", "kálium-szorbát", "kaliumszorbat", "Kaliumsorbat", "szorbátok"], hNR(),
  X("g", "sNotSorbitol", None, (), 2, hu="NEM szorbit! A szorbinsav sója, tartósítószer – a szorbitintolerancia szempontjából nem releváns.", en="NOT sorbitol! A salt of sorbic acid used as a preservative – not relevant to sorbitol intolerance."), fNR(), gOK(), "Tartósítószer", "Preservative")
A("e211", "E211", "Nátrium-benzoát", "Sodium benzoate", ["sodium benzoate", "nátrium-benzoát", "Natriumbenzoat", "benzoesav", "E210"], X("g", "hNoRel", None, (), 5, hu="Egyes laikus listák említik, de hisztaminnal kapcsolatos hatása nem igazolt.", en="Mentioned by some lay lists, but no proven link to histamine."), sNR(), fNR(), gOK(), "Tartósítószer", "Preservative")
A("e282", "E282", "Kalcium-propionát", "Calcium propionate", ["calcium propionate", "kalcium-propionát", "Calciumpropionat", "propionsav"], hNR(), sNR(), fNR(), gOK(), "Tartósítószer", "Preservative")
A("e250", "E250", "Nátrium-nitrit", "Sodium nitrite", ["sodium nitrite", "nátrium-nitrit", "Natriumnitrit", "pácsó"], X("g", "hNoRel", None, (), 4, hu="Önmagában nem hisztaminforrás; pácolt húsok jelzője – a hústermék érettsége számít.", en="Not a histamine source itself; indicates cured meat – the product's maturity matters."), sNR(), fNR(), gOK(), "Tartósítószer (pácsó)", "Preservative (curing salt)")
A("e621", "E621", "Nátrium-glutamát", "Monosodium glutamate (MSG)", ["msg", "monosodium glutamate", "nátrium-glutamát", "glutamát", "Mononatriumglutamat", "ízfokozó", "E620", "E622"],
  X("y", "hList", None, ("S5",), 4, hu="A SIGHI kerülendőnek tartja; a hisztaminnal való összefüggés nem kellően igazolt.", en="SIGHI lists it to avoid; the link to histamine is not sufficiently proven."), sNR(), fNR(), gOK(), "Ízfokozó", "Flavour enhancer")
A("eleszto_kivonat", "", "Élesztőkivonat", "Yeast extract", ["yeast extract", "élesztőkivonat", "Hefeextrakt", "élesztő kivonat", "autolizált élesztő"],
  X("r", "hList", None, ("S5", "S6"), 3, "proc", hu="Erjesztésből származó koncentrátum – a SIGHI és a Balaicza-lista kerülendőnek tartja.", en="A fermentation-derived concentrate – SIGHI and Balaicza list it to avoid."), sNR(), fNR(), gOK(), "Ízesítő összetevő", "Flavouring ingredient")
A("e330", "E330", "Citromsav", "Citric acid", ["citric acid", "citromsav", "Citronensäure", "étkezési sav"],
  X("g", "hNoRel", None, (), 4, hu="NEM citrusgyümölcs: erjesztéssel előállított sav. A citrusfélékre vonatkozó „felszabadító” besorolás nem vonatkozik rá.", en="NOT citrus fruit: an acid made by fermentation. The 'liberator' label for citrus does not apply."), sNR(), fNR(), gOK(), "Savanyúságot szabályozó anyag", "Acidity regulator")
A("e296", "E296", "Almasav", "Malic acid", ["malic acid", "almasav", "Äpfelsäure"], X("g", "hNoRel", None, (), 4), X("g", "sNotPolyol", None, (), 4, hu="Neve ellenére nem almából származó cukor vagy szorbit.", en="Despite its name, not apple sugar or sorbitol."), fNR(), gOK(), "Savanyúságot szabályozó anyag", "Acidity regulator")
A("e260", "E260", "Ecetsav", "Acetic acid", ["acetic acid", "ecetsav", "Essigsäure"], hNR(), sNR(), fNR(), G("y", ["acid"]), "Savanyúságot szabályozó anyag", "Acidity regulator")
A("e270", "E270", "Tejsav", "Lactic acid", ["lactic acid", "tejsav", "Milchsäure"], hNR(), sNR(), fNR(), gOK(), "Savanyúságot szabályozó anyag", "Acidity regulator", "Nem tartalmaz laktózt.", "Contains no lactose.")
A("e338", "E338", "Foszforsav", "Phosphoric acid", ["phosphoric acid", "foszforsav", "Phosphorsäure"], hNR(), sNR(), fNR(), G("y", ["acid"]), "Savanyúságot szabályozó anyag", "Acidity regulator")
A("e290", "E290", "Szén-dioxid", "Carbon dioxide", ["carbon dioxide", "szén-dioxid", "szénsav", "Kohlensäure"], hNR(), sNR(), fNR(), G("y", ["carb"]), "Hajtógáz / szénsav", "Carbonation")
A("e300", "E300", "Aszkorbinsav (C-vitamin)", "Ascorbic acid (vitamin C)", ["ascorbic acid", "aszkorbinsav", "C-vitamin", "vitamin c", "Ascorbinsäure", "E301", "nátrium-aszkorbát"], hNR(), sNR(), fNR(), gOK(), "Antioxidáns", "Antioxidant")
A("e316", "E316", "Nátrium-eritroaszkorbát", "Sodium erythorbate", ["sodium erythorbate", "nátrium-eritroaszkorbát", "Natriumisoascorbat"], hNR(), X("g", "sNotPolyol", None, (), 4, hu="Neve ellenére nem eritrit/poliol, hanem antioxidáns.", en="Despite its name, not erythritol or a polyol – an antioxidant."), fNR(), gOK(), "Antioxidáns", "Antioxidant")
A("e322", "E322", "Lecitinek", "Lecithins", ["lecithin", "lecitin", "szójalecitin", "napraforgó-lecitin", "Lecithine"], hNR(), sNR(), fNR(), gOK(), "Emulgeálószer", "Emulsifier")
A("e471", "E471", "Zsírsavak mono- és digliceridjei", "Mono- and diglycerides of fatty acids", ["mono- and diglycerides", "mono- és digliceridek", "Mono- und Diglyceride", "E472e", "emulgeálószer"], hNR(), sNR(), fNR(), gOK(), "Emulgeálószer", "Emulsifier")
A("e407", "E407", "Karragén", "Carrageenan", ["carrageenan", "karragén", "Carrageen", "E407a", "Euchema moszat", "feldolgozott Euchema moszat"], hNR(), sNR(), fNR(),
  X("u", None, None, (), 5, hu="Bélrendszeri hatásáról az alkalmazásban nincs ellenőrzött adat.", en="No verified data on its gut effects in the app."), "Sűrítőanyag", "Thickener")
A("e412", "E412", "Guargumi", "Guar gum", ["guar gum", "guargumi", "Guarkernmehl"], hNR(), sNR(), fNR(), G("y", ["ferm"], "Fermentálható gumi – nagyobb mennyiségben puffaszthat.", "Fermentable gum – may cause gas in larger amounts."), "Sűrítőanyag", "Thickener")
A("e415", "E415", "Xantángumi", "Xanthan gum", ["xanthan", "xantán", "xantángumi", "Xanthan"], hNR(), sNR(), fNR(), gOK(), "Sűrítőanyag", "Thickener")
A("e410", "E410", "Szentjánoskenyérliszt", "Locust bean gum", ["locust bean gum", "carob gum", "szentjánoskenyérliszt", "Johannisbrotkernmehl"], hNR(), sNR(), fNR(), gOK(), "Sűrítőanyag", "Thickener")
A("e440", "E440", "Pektin", "Pectin", ["pectin", "pektin", "Pektine", "zselésítőanyag"], hNR(), sNR(), fNR(), G("g", ["sol"]), "Zselésítőanyag", "Gelling agent")
A("e466", "E466", "Nátrium-karboxi-metil-cellulóz", "Sodium carboxymethyl cellulose", ["carboxymethyl cellulose", "CMC", "nátrium-karboxi-metil-cellulóz", "Natriumcarboxymethylcellulose"], hNR(), sNR(), fNR(),
  X("u", None, None, (), 5, hu="Bélrendszeri hatásáról az alkalmazásban nincs ellenőrzött adat.", en="No verified data on its gut effects in the app."), "Sűrítőanyag", "Thickener")
A("e1442", "E1442", "Hidroxipropil-dikeményítő-foszfát (módosított keményítő)", "Hydroxypropyl distarch phosphate (modified starch)", ["modified starch", "módosított keményítő", "modifizierte Stärke", "E1422", "E1414", "E1404"], hNR(), sNR(), fNR(), gOK(), "Módosított keményítő", "Modified starch")
A("e150", "E150a–d", "Karamell (színezék)", "Caramel (colour)", ["caramel colour", "karamell", "E150a", "E150b", "E150c", "E150d", "Zuckerkulör", "ammónium-szulfitos karamell"], hNR(), sNR(), fNR(), gOK(), "Színezék", "Colour")
A("e160a", "E160a", "Karotinok (béta-karotin)", "Carotenes (beta-carotene)", ["beta-carotene", "béta-karotin", "karotinok", "Beta-Carotin"], hNR(), sNR(), fNR(), gOK(), "Színezék", "Colour")
A("e163", "E163", "Antociánok", "Anthocyanins", ["anthocyanins", "antociánok", "Anthocyane"], hNR(), sNR(), fNR(), gOK(), "Színezék", "Colour")
A("e171", "E171", "Titán-dioxid", "Titanium dioxide", ["titanium dioxide", "titán-dioxid", "Titandioxid"], hNR(), sNR(), fNR(), gOK(), "Színezék", "Colour",
  "Az EU-ban 2022 óta nem engedélyezett élelmiszer-adalékanyag.", "No longer authorised as a food additive in the EU since 2022.")
A("e170", "E170", "Kalcium-karbonát", "Calcium carbonate", ["calcium carbonate", "kalcium-karbonát", "Calciumcarbonat"], hNR(), sNR(), fNR(), gOK(), "Savanyúságot szabályozó / térfogatnövelő", "Acidity regulator / raising agent")
A("e500", "E500", "Nátrium-karbonátok (szódabikarbóna)", "Sodium carbonates (baking soda)", ["sodium carbonate", "baking soda", "nátrium-karbonát", "szódabikarbóna", "Natriumcarbonat", "térfogatnövelő szer"], hNR(), sNR(), fNR(), gOK(), "Térfogatnövelő szer", "Raising agent")
A("e450", "E450–452", "Difoszfátok / trifoszfátok / polifoszfátok", "Di-, tri-, polyphosphates", ["diphosphates", "triphosphates", "polyphosphates", "difoszfát", "trifoszfát", "polifoszfát", "E450", "E451", "E452", "nátrium-foszfátok", "E339"], hNR(), sNR(), fNR(), gOK(), "Stabilizátor / emulgeálósó", "Stabiliser")
A("e331", "E331", "Nátrium-citrátok", "Sodium citrates", ["sodium citrate", "nátrium-citrát", "Natriumcitrat"], X("g", "hNoRel", None, (), 4, hu="Nem citrusgyümölcs.", en="Not citrus fruit."), sNR(), fNR(), gOK(), "Savanyúságot szabályozó anyag", "Acidity regulator")
A("e920", "E920", "L-cisztein", "L-cysteine", ["l-cysteine", "l-cisztein", "lisztkezelő szer"], hNR(), sNR(), fNR(), gOK(), "Lisztkezelő szer", "Flour treatment agent")
A("e950", "E950", "Aceszulfám-K", "Acesulfame K", ["acesulfame", "aceszulfám", "aceszulfám-k", "Acesulfam K"], hNR(), sNR(), fNR(), gOK(), "Intenzív édesítőszer (nem poliol)", "Intense sweetener (not a polyol)")
A("e951", "E951", "Aszpartám", "Aspartame", ["aspartame", "aszpartám", "Aspartam"], hNR(), sNR(), fNR(), gOK(), "Intenzív édesítőszer (nem poliol)", "Intense sweetener (not a polyol)",
  "Fenilalanin-forrást tartalmaz (fenilketonúriában tilos).", "Contains a source of phenylalanine (not for phenylketonuria).")
A("e952", "E952", "Ciklamátok", "Cyclamates", ["cyclamate", "ciklamát", "nátrium-ciklamát", "Cyclamat"], hNR(), sNR(), fNR(), gOK(), "Intenzív édesítőszer (nem poliol)", "Intense sweetener (not a polyol)")
A("e954", "E954", "Szacharin", "Saccharin", ["saccharin", "szacharin", "Saccharin"], hNR(), sNR(), fNR(), gOK(), "Intenzív édesítőszer (nem poliol)", "Intense sweetener (not a polyol)")
A("e955", "E955", "Szukralóz", "Sucralose", ["sucralose", "szukralóz", "Sucralose"], hNR(), sNR(), fNR(), gOK(), "Intenzív édesítőszer (nem poliol)", "Intense sweetener (not a polyol)",
  "Neve ellenére nem szacharóz és nem tartalmaz fruktózt.", "Despite its name, not sucrose and contains no fructose.")
A("e960a", "E960", "Szteviol-glikozidok (stevia)", "Steviol glycosides (stevia)", ["steviol glycosides", "szteviol-glikozidok", "stevia", "Steviolglycoside"], hTol(), sNR(), fNR(), gOK(), "Intenzív édesítőszer (nem poliol)", "Intense sweetener (not a polyol)")
A("aroma", "", "Aroma / természetes aroma", "Flavouring / natural flavouring", ["flavouring", "flavoring", "aroma", "aromák", "természetes aroma", "Aroma", "natürliches Aroma"],
  X("u", "hNoData", None, (), 5, hu="Az aromák pontos összetétele nem kötelezően feltüntetett – nem ismert.", en="The exact composition of flavourings is not required on the label – unknown."), X("u", "sNoData", None, (), 5), X("u", "fNoData", None, (), 5), X("u", None, None, (), 5), "Aroma", "Flavouring")
A("koffein", "", "Koffein", "Caffeine", ["caffeine", "koffein", "Koffein"], X("g", "hNoRel", None, (), 4), sNR(), fNR(), G("y", ["caff"]), "Aroma / élénkítő", "Flavouring / stimulant")
A("e1520", "E1520", "Propilénglikol", "Propylene glycol", ["propylene glycol", "propilénglikol", "Propylenglykol"], hNR(), X("g", "sNotPolyol", None, (), 4, hu="Két hidroxilcsoportos alkohol – nem FODMAP-poliol.", en="A two-hydroxyl alcohol – not a FODMAP polyol."), fNR(), gOK(), "Hordozóanyag", "Carrier")
A("maltodextrin", "", "Maltodextrin", "Maltodextrin", ["maltodextrin", "Maltodextrin"], hNR(), sNR(), X("g", "fGlucose", None, (), 4, hu="Glükózegységekből áll – fruktózt nem tartalmaz.", en="Made of glucose units – no fructose."), gOK(), "Szénhidrát / hordozó", "Carbohydrate / carrier")
A("glukozszirup", "", "Glükózszirup", "Glucose syrup", ["glucose syrup", "glükózszirup", "Glukosesirup", "keményítőszirup", "maltózszirup"], hNR(), sNR(),
  X("g", "fGlucose", "fruktóz < 5% (szárazanyag)", ("S22",), 2, hu="Az EU-szabály szerint a „glükózszirup” név legfeljebb 5% fruktózt jelent – fruktóz szempontból kedvező.", en="Under EU rules 'glucose syrup' means at most 5% fructose – favourable for fructose."), gOK(), "Cukor / szirup", "Sugar / syrup")

# ==================================================================== STORE PRODUCTS (ingredient lists verbatim from the cited page)
PRODUCTS = [
 dict(id="lidl_protein_puding_vanilia", store="Lidl", brand="Milbona", n={"hu": "High Protein puding vaníliaízű", "en": "High Protein pudding, vanilla"}, qty="200 g", ean="4056489216155",
      lang="hu", ingr="Sovány tej, tejfehérje, tejszín, módosított keményítő, sűrítőanyagok (karragén, nátrium-karboxi-metil-cellulóz), színező hatású sáfrányosszeklice-kivonat, természetes aroma, édesítőszerek (aceszulfám K, szukralóz), laktáz enzim",
      nut={"carbs": 5.2, "sugars": 4, "fiber": 0.2, "protein": 10, "satfat": 1}, url="https://hu.openfoodfacts.org/term%C3%A9k/4056489216155/high-protein-pudding-van%C3%ADlia%C3%ADz%C5%B1-milbona"),
 dict(id="lidl_protein_puding_csoki", store="Lidl", brand="Milbona", n={"hu": "High Protein puding csokoládéízű", "en": "High Protein pudding, chocolate"}, qty="200 g", ean="4056489216162",
      lang="de", ingr="Magermilch, Milcheiweiß, Sahne, 2% fettarmes Kakaopulver, modifizierte Stärke, Verdickungsmittel: Carrageen, Natriumcarboxymethylcellulose, natürliches Aroma, Aroma, Süßungsmittel: Acesulfam K, Sucralose, Laktase",
      ingr_hu="Sovány tej, tejfehérje, tejszín, 2% zsírszegény kakaópor, módosított keményítő, sűrítőanyag: karragén, nátrium-karboxi-metil-cellulóz, természetes aroma, aroma, édesítőszerek: aceszulfám K, szukralóz, laktáz",
      nut={"fat": 1.5, "satfat": 1, "carbs": 5.2, "sugars": 4}, url="https://world-hu.openfoodfacts.org/term%C3%A9k/4056489216162/high-protein-chocolate-flavour-pudding-milbona"),
 dict(id="lidl_tortilla_classic", store="Lidl", brand="Snack Day", n={"hu": "Tortilla Wraps classic", "en": "Tortilla Wraps classic"}, qty="370 g", ean="0036595328366",
      lang="hu", ingr="69% búzaliszt, ivóvíz, repceolaj, stabilizátor: glicerin; búzaglutén, savanyúságot szabályozó anyag: almasav; étkezési só, emulgeálószer: zsírsavak mono- és digliceridjei; dextróz, térfogatnövelő szer: nátrium-karbonátok; tartósítószerek: kalcium-propionát, kálium-szorbát; lisztkezelő szer: L-cisztein",
      url="https://hu.openfoodfacts.org/term%C3%A9k/0036595328366/tortilla-wraps-classic-snack-day-lidl"),
 dict(id="lidl_tortilla_teljes", store="Lidl", brand="Snack Day", n={"hu": "Tortilla Wraps teljes kiőrlésű", "en": "Tortilla Wraps wholemeal"}, qty="370 g", ean="4056489018636",
      lang="hu", ingr="64% teljes kiőrlésű búzaliszt, ivóvíz, repceolaj, stabilizátor: glicerin, búzaglutén, savanyúságot szabályozó anyag: almasav; fermentált búzaliszt, emulgeálószer: zsírsavak mono- és digliceridjei; térfogatnövelő szer: nátrium-karbonátok; tartósítószerek: kalcium-propionát, kálium-szorbát; étkezési só, dextróz",
      url="https://hu.openfoodfacts.org/term%C3%A9k/4056489018636/tortilla-wraps-snack-day-lidl"),
 dict(id="lidl_kania_bio_ketchup", store="Lidl", brand="Kania", n={"hu": "Bio Organic Ketchup", "en": "Organic Ketchup"}, qty="500 ml", ean="4335619069961",
      lang="hu", ingr="79% sűrített paradicsomvelő, 6% nádcukor, ételecet, 5% almalé almalé-sűrítményből, citromlé-sűrítmény, tengeri só, fűszerek",
      url="https://hu.openfoodfacts.org/term%C3%A9k/4335619069961/bio-organic-ketchup-kania"),
 dict(id="lidl_kania_ketchup", store="Lidl", brand="Kania", n={"hu": "Ketchup", "en": "Ketchup"}, qty="500 ml", ean="4056489139393",
      lang="de", ingr="72 % Tomatenmark einfach konzentriert, Zucker, Branntweinessig, Speisesalz, Gewürze",
      ingr_hu="72% egyszeresen sűrített paradicsompüré, cukor, szeszecet, étkezési só, fűszerek", url="https://world.openfoodfacts.org/product/4056489139393/ketchup-kania"),
 dict(id="lidl_pilos_joghurt", store="Lidl", brand="Pilos", n={"hu": "Natúr joghurt 3,2%", "en": "Natural yogurt 3.2%"}, qty="900 g", ean="20684204",
      lang="en", ingr="milk, milk protein concentrate, lactic acid bacteria culture", ingr_hu="tej, tejfehérje-koncentrátum, tejsavbaktérium-kultúra",
      nut={"carbs": 4, "protein": 3.4}, url="https://world.openfoodfacts.org/product/20684204/natur-joghurt-3-2-pilos"),
 dict(id="lidl_pilos_gorog", store="Lidl", brand="Pilos", n={"hu": "Görögjoghurt", "en": "Greek yogurt"}, qty="400 g", ean="20761776",
      lang="hu", ingr="Tej, tejszín, tejfehérje, tejsavbaktériumok", url="https://hu.openfoodfacts.org/term%C3%A9k/20761776/g%C3%B6r%C3%B6gjoghurt-pilos"),
 dict(id="lidl_solevita_almale", store="Lidl", brand="Solevita", n={"hu": "Préselt almalé", "en": "Pressed apple juice"}, qty="1,5 l", ean="4304493270114",
      lang="hu", ingr="Almalé, antioxidáns: aszkorbinsav", url="https://hu.openfoodfacts.org/term%C3%A9k/4304493270114/pr%C3%A9selt-almal%C3%A9-solevita"),
 dict(id="lidl_freeway_cola_zero", store="Lidl", brand="Freeway", n={"hu": "Cola Zero", "en": "Cola Zero"}, qty="330 ml", ean="20514723",
      lang="en", ingr="carbonated water, colour (e150d), acidifier (phosphoric acid), sweeteners (sodium cyclamate, acesulfame k, aspartame), acidity regulator (sodium citrate), caffeine, natural flavour",
      ingr_hu="szénsavas víz, színezék (E150d), savanyító (foszforsav), édesítőszerek (nátrium-ciklamát, aceszulfám K, aszpartám), savanyúságot szabályozó anyag (nátrium-citrát), koffein, természetes aroma",
      nut={"kcal": 1, "fat": 0, "carbs": 0, "sugars": 0, "protein": 0.1}, url="https://world.openfoodfacts.org/product/20514723/freeway-cola-zero"),
 dict(id="lidl_crownfield_hoops", store="Lidl", brand="Crownfield", n={"hu": "High Protein Hoops (kakaós gabonakarika)", "en": "High Protein Hoops (cocoa)"}, qty="240 g", ean="4335619154414",
      lang="en", ingr="42% Wheat Flour, Sweeteners: Maltitol Syrup, Xylitol; 22% Wheat Gluten, 17% Fava Bean Flour, Fat Reduced Cocoa Powder, Raising Agent: Calcium Carbonates; Rapeseed Oil, Salt, Natural Flavourings, Vitamin D, Thiamin, Riboflavin, Niacin, Vitamin B6, Vitamin B12, Iron",
      ingr_hu="42% búzaliszt, édesítőszerek: maltitszirup, xilit; 22% búzaglutén, 17% lóbabliszt, zsírszegény kakaópor, térfogatnövelő szer: kalcium-karbonátok; repceolaj, só, természetes aromák, D-vitamin, tiamin, riboflavin, niacin, B6-vitamin, B12-vitamin, vas",
      url="https://world.openfoodfacts.org/product/4335619154414/high-protein-hoops-crownfield"),
 dict(id="lidl_protein_bar_peanut", store="Lidl", brand="Lidl (Sportsline)", n={"hu": "Protein Bar Peanut (fehérjeszelet, földimogyorós)", "en": "Protein Bar Peanut"}, qty="", ean="4056489724636",
      lang="cs", ingr="směs bílkovin (mléčné, sójové), sladidlo: maltitol; objemové činidlo: polydextróza; zvlhčující látka: glycerol; kakaové máslo, řepkový olej, sušené plnotučné mléko, kakaový prášek se sníženým obsahem tuku, 3% arašídy, hydrolyzovaný kolagen, sušená syrovátka, aromata, emulgátor: lecitiny; jádra lískových ořechů",
      ingr_hu="fehérjekeverék (tej-, szójafehérje), édesítőszer: maltit; térfogatnövelő szer: polidextróz; nedvesítőszer: glicerin; kakaóvaj, repceolaj, teljes tejpor, zsírszegény kakaópor, 3% földimogyoró, hidrolizált kollagén, savópor, aromák, emulgeálószer: lecitinek; mogyoróbél",
      url="https://world.openfoodfacts.org/product/4056489724636/protein-bar-peanut-lidl"),
 dict(id="lidl_crownfield_protein_muzli", store="Lidl", brand="Crownfield", n={"hu": "High Protein Müzli", "en": "High Protein Muesli"}, qty="500 g", ean="4056489030300", partial=True,
      lang="de", ingr="32 % Hafervollkornflocken, Sojaextrudat (Sojaeiweiß, Reismehl, Zucker, Speisesalz, Stabilisator: Calciumcarbonat), Sojaflakes (…), Oligofruktose, Sonnenblumenöl, 5 % Vollmilchschokoladenstückchen […], Butterkekse (Weizenmehl, Zucker, Butter, Weizenstärke, Glukose-Fruktose-Sirup, …), Getreideextrudat (…), Weizenkleber, Kakaopulver, Dinkelweizenvollkornflocken, Fruchtsaftkonzentrat (Traube, Apfel, Birne), Speisesalz, …",
      ingr_hu="32% teljes kiőrlésű zabpehely, szójaextrudátum (szójafehérje, rizsliszt, cukor, só, stabilizátor: kalcium-karbonát), szójapehely (…), oligofruktóz, napraforgóolaj, 5% tejcsokoládé-darabok […], vajas keksz (búzaliszt, cukor, vaj, búzakeményítő, glükóz-fruktóz szirup, …), gabonaextrudátum (…), búzaglutén, kakaópor, teljes kiőrlésű tönkölypehely, gyümölcslé-sűrítmény (szőlő, alma, körte), só, …",
      url="https://world.openfoodfacts.org/product/4056489030300/high-protein-musli-crownfield"),
 dict(id="lidl_crownfield_muzliszelet", store="Lidl", brand="Crownfield", n={"hu": "High Protein müzliszelet csokoládé-málna", "en": "High Protein muesli bar choco-raspberry"}, qty="", ean="4335619073494", partial=True,
      lang="es", ingr="… copos de avena, dextrosa, 6% semillas de calabaza, fructosa, jarabe de glucosa, trocitos crujientes de arroz y cacao (harina de arroz, azúcar, cacao, dextrosa), 1,0% frambuesas liofilizadas, humectante: sorbitoles; aceite de nabina, aceite de nabina totalmente hidrogenado, sal, aromas.",
      ingr_hu="… zabpehely, dextróz, 6% tökmag, fruktóz, glükózszirup, ropogós rizs-kakaó darabok (rizsliszt, cukor, kakaó, dextróz), 1,0% liofilizált málna, nedvesítőszer: szorbitok; repceolaj, teljesen hidrogénezett repceolaj, só, aromák.",
      url="https://world.openfoodfacts.org/product/4335619073494/high-protein-musli-bars-choco-raspberry-crownfield"),
 dict(id="spar_malna_szorp", store="SPAR", brand="SPAR", n={"hu": "Málna ízű szörp", "en": "Raspberry-flavoured syrup"}, qty="", ean="5999138200831", partial=True,
      lang="hu", ingr="Gyümölcslevek: almalé 49% (sűrítményből), málnalé 1% (sűrítményből), víz, fruktóz-glükózszörp, étkezési sav (citromsav), édesítőszerek (ciklamátok, aceszulfám K, szukralóz), színező élelmiszer (feketerépalé-sűrítmény), aromák, sűrítőanyag, kálium-szorbát …",
      url="https://hu.openfoodfacts.org/term%C3%A9k/5999138200831/spar-m%C3%A1lna-%C3%ADz%C5%B1-sz%C3%B6rp"),
 dict(id="spar_mustar", store="SPAR", brand="SPAR", n={"hu": "Mustár", "en": "Mustard"}, qty="350 g", ean="5999033866262",
      lang="hu", ingr="víz, mustármag, ételecet, cukor, jódozott étkezési só (étkezési só, kálium-jodát), fűszerek, tartósítószer (nátrium-benzoát), színezék (karamell)",
      url="https://hu.openfoodfacts.org/term%C3%A9k/5999033866262/must%C3%A1r-spar"),
 dict(id="spar_sbudget_majonez", store="SPAR", brand="S-Budget", n={"hu": "Majonéz", "en": "Mayonnaise"}, qty="480 g", ean="12943100",
      lang="hu", ingr="Finomított repce-étolaj (40%), víz, mustár (víz, ételecet, mustármag, cukor, só), cukor, ételecet, módosított keményítők, só, étkezési sav (tejsav), stabilizátor (xantángumi), teljes tojáspor (0,19%), tartósítószerek (nátrium-benzoát, kálium-szorbát), színezék (béta-karotin), antioxidáns (kalcium-dinátrium-EDTA)",
      nut={"kcal": 397, "fat": 40}, url="https://hu.openfoodfacts.org/term%C3%A9k/12943100/s-budget-majon%C3%A9z"),
 dict(id="spar_ketchup", store="SPAR", brand="SPAR", n={"hu": "Ketchup", "en": "Ketchup"}, qty="500 g", ean="",
      lang="hu", ingr="Paradicsom (160 g paradicsom 100 g ketchupban), ivóvíz, cukor, borecet, módosított kukoricakeményítő, étkezési só, fűszerkeverék, sűrítőanyag: xantángumi, étkezési sav: citromsav, tartósítószer: nátrium-benzoát",
      url="https://hazaimarket.hu/termek/spar-ketchup-500-g", srcname="hazaimarket.hu (webáruház)"),
 dict(id="spar_vitamin_drink", store="SPAR", brand="SPAR", n={"hu": "Vitamin drink (energiaszegény)", "en": "Vitamin drink (low calorie)"}, qty="0,75 l", ean="01721612",
      lang="hu", ingr="Ivóvíz, étkezési sav (citromsav), színező élelmiszer (feketerépa-sűrítmény), magnézium-karbonát, tartósítószer (kálium-szorbát), édesítőszerek (ciklamátok, szacharinok, aceszulfám K, aszpartám), aromák, vitaminok (niacin, B6-vitamin, tiamin …)",
      url="https://hu.openfoodfacts.org/term%C3%A9k/01721612/vitamin-drink-spar"),
 dict(id="spar_protein_bar", store="SPAR", brand="SPAR", n={"hu": "Protein Bar (fehérjeszelet)", "en": "Protein Bar"}, qty="", ean="5999033880862", partial=True,
      lang="hu", ingr="fehérjekeverék (savó- és tejfehérje-koncentrátum, szójafehérje-izolátum), maltózszirup, kakaós bevonat (növényi zsírok, zsírszegény kakaópor, emulgeálószer), természetes vanília aroma, nedvesítőszer …",
      url="https://hu.openfoodfacts.org/term%C3%A9k/5999033880862/protein-bar-spar"),
 dict(id="spar_rudi", store="SPAR", brand="SPAR", n={"hu": "Rudi (túródesszert kakaós bevonattal)", "en": "Rudi (quark bar with cocoa coating)"}, qty="51 g", ean="5999033865180", partial=True,
      lang="hu", ingr="zsírszegény savanyú tej alvadék 43% (pasztőrözött zsírszegény tej, sovány tejpor, baktériumkultúra), kakaós étbevonó massza 35% (cukor, teljes mértékben hidrogénezett pálmaolaj, zsírszegény kakaópor 11%, emulgeálószer: lecitinek (szója), aroma), cukor, növényi zsírkészítmény (pálmazsír, emulgeálószer: lecitinek, citromsav), módosított kukoricakeményítő, aroma, tartósítószer: kálium-szorbát",
      url="https://hu.openfoodfacts.org/term%C3%A9k/5999033865180/spar-rudi"),
 dict(id="aldi_csirkemell_sonka", store="ALDI", brand="ALDI", n={"hu": "Csirkemell sonka", "en": "Chicken breast ham"}, qty="100 g", ean="4061461078126",
      lang="hu", ingr="Csirkemell 68%, ivóvíz, étkezési só, módosított burgonyakeményítő, burgonyakeményítő, emulgeálószerek (trifoszfátok, polifoszfátok), sűrítőanyag (feldolgozott Euchema moszat), aroma, antioxidáns (nátrium-eritroaszkorbát), tartósítószer (nátrium-nitrit)",
      url="https://hu.openfoodfacts.org/term%C3%A9k/4061461078126/csirkemell-sonka-aldi"),
 dict(id="aldi_truffes", store="ALDI", brand="ALDI", n={"hu": "Truffes & Pralinés (bonbonválogatás)", "en": "Truffes & Pralinés (chocolate assortment)"}, qty="200 g", ean="4099200253657", partial=True,
      lang="hu", ingr="Cukor, kakaóvaj, kakaómassza, teljes tejpor, sűrített tej, vaj, nedvesítőszer (szorbitok), glükózszirup, tejsavókészítmény, tejcukor, emulgeálószer: lecitinek (szója), kókuszreszelék, invertcukorszirup, joghurtpor, almapüré, őszibarackpüré, aroma, túrópor, pörkölt kávé, maltodextrin, antioxidáns (aszkorbinsav), málnapor, rózsaszín grapefruitlé-sűrítmény, étkezési sav (citromsav), instant kávé, mandarinlé-sűrítmény, mogyoró, cseresznye-sűrítmény, … zselésítő anyag (pektinek), citromlé-sűrítmény, napraforgóolaj …",
      url="https://hu.openfoodfacts.org/term%C3%A9k/4099200253657/truffes-pralin%C3%A9s-aldi"),
 dict(id="aldi_szoloital", store="ALDI", brand="ALDI", n={"hu": "Szőlőital", "en": "Grape drink"}, qty="1 l", ean="4061459186765",
      lang="hu", ingr="Ivóvíz, 12% fehér szőlőlé sűrítményből, cukor, étkezési sav: citromsav; aroma, színezék: karamell",
      url="https://hu.openfoodfacts.org/term%C3%A9k/4061459186765/sz%C5%91l%C5%91ital-aldi"),
 dict(id="aldi_csevapcsicsa", store="ALDI", brand="ALDI", n={"hu": "Csevapcsicsa", "en": "Ćevapčići"}, qty="", ean="4099200702612",
      ov={"h": {"r": "y", "t": {"hu": "Darált nyers hús – a SIGHI kerülendőnek tartja (a darálás gyorsítja a hisztaminképződést). Frissen, a lejárat előtt jóval, azonnal megsütve kisebb a kockázat.", "en": "Minced raw meat – SIGHI lists it to avoid (mincing speeds histamine formation). Lower risk when very fresh and cooked straight away."}},
          "g": {"r": "y", "t": {"hu": "Zsíros darált hús és fűszerek; grillezve kevesebb zsírral kíméletesebb.", "en": "Fatty minced meat and spices; grilled with less fat is gentler."}}},
      lang="hu", ingr="sertéshús, marhahús, víz, só, savanyúságot szabályozó anyag (nátrium-diacetát), tartósítószer (nátrium-nitrit), fűszerek, antioxidáns (aszkorbinsav), szárított zöldségek, természetes aromák",
      url="https://hu.openfoodfacts.org/term%C3%A9k/4099200702612/csevapcsicsa-aldi"),
 dict(id="aldi_lencse", store="ALDI", brand="ALDI", n={"hu": "Étkezési lencse", "en": "Lentils"}, qty="500 g", ean="24028905",
      ov={"g": {"r": "r", "t": {"hu": "Hüvelyes – erősen puffasztó (GOS); alapos áztatással, főzéssel, kis adagban jobban tűrhető.", "en": "Legume – very gassy (GOS); better tolerated soaked, well cooked, in small portions."}}},
      lang="hu", ingr="lencse", nut={"kcal": 342, "fat": 1.9, "satfat": 0, "carbs": 53, "sugars": 0, "protein": 26},
      url="https://hu.openfoodfacts.org/term%C3%A9k/24028905/%C3%A9tkez%C3%A9si-lencse-aldi"),
 dict(id="aldi_afonyas_joghurt", store="ALDI", brand="ALDI", n={"hu": "Áfonyás gyümölcsjoghurt", "en": "Blueberry fruit yogurt"}, qty="150 g", ean="5998200565472",
      lang="hu", ingr="tej, tejfehérje-koncentrátum, áfonyás gyümölcskészítmény (13%; aprított áfonya és áfonyalé (40%), cukor, víz, glükóz-fruktóz szörp, sűrítőanyagok (hidroxipropil-dikeményítő-foszfát, szentjánoskenyérliszt), aroma, tartósítószer (kálium-szorbát), színezék (antociánok), savanyúságot szabályozó anyagok (citromsav, nátrium-citrátok)), fruktóz-glükóz szörp, tejszín, joghurtkultúra (tej)",
      url="https://hu.openfoodfacts.org/term%C3%A9k/5998200565472/%C3%A1fony%C3%A1s-gy%C3%BCm%C3%B6lcsjoghurt-aldi"),
 dict(id="aldi_rizsszelet", store="ALDI", brand="Enjoy Free!", n={"hu": "Natúr puffasztott rizsszelet", "en": "Plain puffed rice cakes"}, qty="100 g", ean="",
      lang="hu", ingr="barna rizs, fehér rizs", nut={"kcal": 377, "fat": 2.6, "satfat": 0.6, "carbs": 78, "sugars": 0.4, "fiber": 4.8, "protein": 8.1},
      url="https://shop.aldi.hu/termekek/sos/enjoy-free-puffasztott-rizsszelet-natur-100g", srcname="shop.aldi.hu"),
 dict(id="orbit_strawberry", store="Több üzlet / Multiple", brand="Orbit", n={"hu": "Orbit Strawberry rágógumi", "en": "Orbit Strawberry chewing gum"}, qty="14 g", ean="42070351",
      lang="hu", ingr="édesítőszerek: xilit, szorbit, mannit, aszpartám, aceszulfám K, gumialap, sűrítőanyag: gumiarábikum, nedvesítőszer: glicerin, aromák, étkezési sav: citromsav, emulgeálószer: szójalecitin, étkezési sav: almasav, színezék: E171, fényezőanyag: karnaubaviasz, antioxidáns: BHA",
      url="https://hu.openfoodfacts.org/term%C3%A9k/42070351/orbit-strawberry-x2-14g"),
]
for p in PRODUCTS:
    p.setdefault("srcname", "Open Food Facts")
    p["date"] = ACCESSED
    p.setdefault("partial", False)

exec(open("build_extra.py", encoding="utf-8").read())

# ---------------------------------------------------------------- checks
ids = set()
for coll in (FOODS, ADD, PRODUCTS):
    for d in coll:
        assert d["id"] not in ids, d["id"]
        ids.add(d["id"])
for d in FOODS + ADD:
    for k in ("h", "s", "f", "l", "g"):
        e = d[k]
        assert e["r"] in "gyoru", (d["id"], k)
        for s in e.get("src", []):
            assert s in SOURCES, (d["id"], s)


VTR = [
 ("egy friss lazacmintában","in one fresh salmon sample"),("füstölt/tartósított","smoked/preserved"),
 ("friss zsíros halak","fresh oily fish"),("friss fehér húsú halak","fresh white fish"),
 ("tartósított halak","preserved fish"),("egy konzervszardínia-mintában","in one canned sardine sample"),
 ("EU-határérték erjesztett halszószra","EU limit for fermented fish sauce"),
 ("sólében enzimesen érlelt halak EU-határértéke","EU limit for fish enzyme-matured in brine"),
 ("EU-határérték","EU limit"),("pácolt/érlelt húsok","cured/aged meats"),
 ("száraz-fermentált kolbászok","dry-fermented sausages"),
 ("érlelt, félérett és reszelt sajtok","cured, semi-cured and grated cheese"),
 ("erjesztett szójatermékek","fermented soy products"),("friss hús","fresh meat"),
 ("tenger gyümölcsei","seafood"),("csokoládé/kakaó","chocolate/cocoa"),("diófélék","nuts"),
 ("zúzott paradicsom","crushed tomato"),("padlizsán","eggplant"),("borok","wines"),
 ("csiperke","button mushroom"),("csicseriborsó","chickpeas"),("burgonya","potato"),
 ("borsó","peas"),("bab:","beans:"),("tej:","milk:"),("ananászlé","pineapple juice"),
 ("gabonatermékek","cereal products"),("kenyerek","breads"),("tészták","pasta"),("(rizs)","(rice)"),("(búza)","(wheat)"),
 ("egy másik vizsgálat","another study"),("másik vizsgálat","another study"),
 ("más vizsgálatok","other studies"),("más vizsgálat","another study"),(" és "," and "),
 ("átlag","mean"),("(1 fajta)","(1 cultivar)"),
 ("európai szilva, fajtafüggő","European plum, cultivar-dependent"),("japán szilva","Japanese plum"),
 ("a friss szilvánál koncentráltabb (friss:","more concentrated than fresh plum (fresh:"),
 ("0 g fruktóz","0 g fructose"),("100% fruktóz","100% fructose"),
 ("50% fruktóz + 50% glükóz (kötött)","50% fructose + 50% glucose (bound)"),
 ("ADI: 0.5 g/ttkg/nap","ADI: 0.5 g/kg bw/day"),("fruktóz:glükóz","fructose:glucose"),
 ("szénhidrátjának ~90%-a fruktóz","~90% of its carbohydrate is fructose"),
 ("fruktóz","fructose"),("(szárazanyag)","(dry matter)"),
 ("jellemzően 10% feletti poliol (szorbit, xilit, mannit, maltit)","typically over 10% polyols (sorbitol, xylitol, mannitol, maltitol)"),
 ("friss:","fresh:"),
]
HUCH = set("áéíóöőúüű")
def tr_en(v):
    e = v
    for a, b in VTR: e = e.replace(a, b)
    assert not (set(e.lower()) & HUCH), ("untranslated", v, e)
    return e
def tr_hu(v): return re.sub(r"(\d)\.(\d)", r"\1,\2", v)
for d in FOODS + ADD:
    for k in ("h", "s", "f"):
        v = d[k].get("v")
        if isinstance(v, str):
            d[k]["v"] = {"hu": tr_hu(v), "en": tr_en(v)}

out = {"version": ACCESSED, "sources": SOURCES, "foods": FOODS + ADD, "products": PRODUCTS, "einfo": EINFO}
with open("data.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
print("foods", len(FOODS), "additives", len(ADD), "products", len(PRODUCTS))
import os; print(os.path.getsize("data.json"), "bytes")
