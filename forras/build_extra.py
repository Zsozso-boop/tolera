# -*- coding: utf-8 -*-
"""Executed from build_data.py (shares its globals).
Adds: lactose category ('l'), the orange level ('o'), and the E-number knowledge base (EINFO).
Lactose values come only from the cited sources; where none exists the app says so.
App-own lactose grading (documented in the app): grams of lactose in one typical serving
  green  <= 0.5 g (or <= 0.1 g/100 g, the usual "lactose-free" level)
  yellow <= 3 g, orange <= 6 g, red > 6 g
Background: EFSA 2010 – most lactose-intolerant people tolerate up to 12 g in one dose,
some report symptoms below 6 g; IQWiG – up to ~24 g spread over a day is usually tolerated.
"""
import copy

SOURCES.update({
 "S29": dict(t="Regulation (EC) No 1333/2008 on food additives – Annex V: warning for E102, E104, E110, E122, E124, E129", pub="EUR-Lex", y="2008", url="https://eur-lex.europa.eu/eli/reg/2008/1333/oj", l=2, kind="law"),
 "S30": dict(t="EFSA ANS Panel: Re-evaluation of potassium nitrite (E 249) and sodium nitrite (E 250) as food additives", pub="EFSA Journal 15(6):4786", y="2017", url="https://doi.org/10.2903/j.efsa.2017.4786", l=1, kind="efsa"),
 "S31": dict(t="EFSA FAF Panel: Follow-up of the re-evaluation of sulfur dioxide (E 220) and sulfites (E 221–228)", pub="EFSA Journal 20(11):7594", y="2022", url="https://doi.org/10.2903/j.efsa.2022.7594", l=1, kind="efsa"),
 "S32": dict(t="EFSA FAF Panel: Re-evaluation of phosphoric acid–phosphates (E 338–341, E 343, E 450–452)", pub="EFSA Journal 17(6):5674", y="2019", url="https://doi.org/10.2903/j.efsa.2019.5674", l=1, kind="efsa"),
 "S33": dict(t="WHO / IARC / JECFA: Aspartame hazard and risk assessment results released", pub="who.int", y="2023", url="https://www.who.int/news/item/14-07-2023-aspartame-hazard-and-risk-assessment-results-released", l=2, kind="who"),
 "S34": dict(t="EFSA ANS Panel: Re-evaluation of carrageenan (E 407) and processed Eucheuma seaweed (E 407a)", pub="EFSA Journal 16(4):5238", y="2018", url="https://doi.org/10.2903/j.efsa.2018.5238", l=1, kind="efsa"),
 "S35": dict(t="EFSA ANS Panel: Re-evaluation of glutamic acid (E 620) and glutamates (E 621–625)", pub="EFSA Journal 15(7):4910", y="2017", url="https://doi.org/10.2903/j.efsa.2017.4910", l=1, kind="efsa"),
 "S36": dict(t="Commission Regulation (EU) 2022/63 – titanium dioxide (E 171) no longer authorised", pub="EUR-Lex", y="2022", url="https://eur-lex.europa.eu/eli/reg/2022/63/oj", l=2, kind="law"),
 "S37": dict(t="EFSA FAF Panel: Re-evaluation of saccharin and its salts (E 954)", pub="EFSA Journal 22(11):e9044", y="2024", url="https://doi.org/10.2903/j.efsa.2024.9044", l=1, kind="efsa"),
 "S38": dict(t="U.S. FDA: Questions and Answers on the Occurrence of Benzene in Soft Drinks and Other Beverages", pub="fda.gov", y="", url="https://www.fda.gov/food/environmental-contaminants-food/questions-and-answers-occurrence-benzene-soft-drinks-and-other-beverages", l=2, kind="gov"),
 "S39": dict(t="EFSA ANS Panel: Re-evaluation of butylated hydroxyanisole – BHA (E 320)", pub="EFSA Journal 9(10):2392", y="2011", url="https://doi.org/10.2903/j.efsa.2011.2392", l=1, kind="efsa"),
 "S40": dict(t="Chassaing B. et al.: Dietary emulsifiers impact the mouse gut microbiota promoting colitis and metabolic syndrome", pub="Nature 519:92–96", y="2015", url="https://doi.org/10.1038/nature14232", l=4, kind="pubmed"),
 "S41": dict(t="Facioni M.S. et al.: Nutritional management of lactose intolerance: the importance of diet and food labelling – Table 1", pub="J Transl Med 18:260", y="2020", url="https://doi.org/10.1186/s12967-020-02429-2", l=1, kind="pubmed"),
 "S42": dict(t="R-Biopharm: Things to know when producing lactose-free foods (laktóztartalom-táblázat)", pub="food.r-biopharm.com", y="", url="https://food.r-biopharm.com/news/things-to-know-when-producing-lactose-free-foods/", l=2, kind="lab"),
 "S43": dict(t="IQWiG (InformedHealth.org): Shopping tips for lactose-intolerant people – laktóz adagonként", pub="informedhealth.org", y="2024", url="https://www.informedhealth.org/shopping-tips-for-lactose-intolerant-people.html", l=2, kind="gov"),
 "S44": dict(t="EFSA NDA Panel: Scientific Opinion on lactose thresholds in lactose intolerance and galactosaemia", pub="EFSA Journal 8(9):1777", y="2010", url="https://doi.org/10.2903/j.efsa.2010.1777", l=1, kind="efsa"),
 "S45": dict(t="Dekker P.J.T. et al.: Lactose-Free Dairy Products: Market Developments, Production, Nutrition and Health Benefits", pub="Nutrients 11(3):551", y="2019", url="https://doi.org/10.3390/nu11030551", l=1, kind="pubmed"),
})

def hc(v): return v.replace(".", ",")

# ------------------------------------------------------------------ lactose
def lacR(mx, p):
    if mx is None: return None
    g = mx * (p or 100) / 100.0
    if mx <= 0.1 or g <= 0.5: return "g"
    if g <= 3: return "y"
    if g <= 6: return "o"
    return "r"

def LV(lo, hi, src, lvl=1, b="proc", hu=None, en=None, r=None, c=None, p=None):
    """value range in g/100 g; rating from the serving size unless given."""
    return ("V", lo, hi, src, lvl, b, hu, en, r, c)

def LT(r, c, src=(), lvl=4, hu=None, en=None):
    return ("T", r, c, src, lvl, hu, en)

IQ, FA, RB = "S43", "S41", "S42"
MILKNOTE_HU = "Tejből készül; a pontos mennyiség receptfüggő."
LAC = {
 "tej": LV(4.7, 4.9, (FA, IQ), hu="Tehéntej: 4,9 g/100 g (Facioni 2020), 7,0 g / 150 ml (IQWiG). Egy pohár (200 ml) kb. 10 g laktóz – ez már sokaknál panaszt okoz.", en="Cow's milk: 4.9 g/100 g (Facioni 2020), 7.0 g per 150 ml (IQWiG). A glass (200 ml) is about 10 g lactose – enough to cause symptoms in many."),
 "laktozmentes_tej": LV(0.01, 0.1, (FA, IQ), hu="Laktázzal kezelt tej: 0,01–0,1 g/100 g. A <0,1 g/100 g szint a szokásos „laktózmentes” határ.", en="Lactase-treated milk: 0.01–0.1 g/100 g. <0.1 g/100 g is the usual “lactose-free” level."),
 "joghurt": LV(2.6, 3.2, (FA, IQ), hu="Natúr joghurt 2,6 g/100 g (Facioni), 4,8 g / 150 g (IQWiG). Az élő kultúrák részben lebontják a laktózt, ezért sokan jobban tűrik, mint a tejet.", en="Plain yogurt 2.6 g/100 g (Facioni), 4.8 g per 150 g (IQWiG). Live cultures break down part of the lactose, so many tolerate it better than milk."),
 "kefir": LV(3.6, 3.6, (IQ,), lvl=2, hu="Kefir: 5,4 g / 150 g (IQWiG) ≈ 3,6 g/100 g.", en="Kefir: 5.4 g per 150 g (IQWiG) ≈ 3.6 g/100 g."),
 "tejfol": LV(3.4, 3.6, (FA, IQ), hu="Tejföl 3,4 g/100 g (Facioni); 0,9 g / 25 g (IQWiG).", en="Sour cream 3.4 g/100 g (Facioni); 0.9 g per 25 g (IQWiG)."),
 "tejszin": LV(3.3, 3.9, (FA, IQ), hu="Főzőtejszín 3,9 g/100 g (Facioni); tejszín 0,5 g / 15 g (IQWiG).", en="Cooking cream 3.9 g/100 g (Facioni); cream 0.5 g per 15 g (IQWiG)."),
 "vaj": LV(0.5, 1.1, (FA, IQ, "S45"), hu="Vaj 1,1 g/100 g (Facioni), 0,1 g / 20 g (IQWiG); a vajkészítés során a laktóz nagy része a savóval távozik. Kenésnyi mennyiségben elhanyagolható.", en="Butter 1.1 g/100 g (Facioni), 0.1 g per 20 g (IQWiG); most lactose leaves with the buttermilk. Negligible in spreading amounts."),
 "turo": LV(3.3, 3.3, (IQ, RB), lvl=2, hu="Túró / quark: 1 g / 30 g (IQWiG); a túrófélék 2–3 g/100 g (R-Biopharm). Egy 125 g-os adag kb. 4 g.", en="Quark: 1 g per 30 g (IQWiG); curd cheeses 2–3 g/100 g (R-Biopharm). A 125 g serving is about 4 g."),
 "mozzarella": LV(0.7, 3.3, (FA, IQ), hu="Mozzarella 0,7 g/100 g (Facioni), de 3,3 g / 100 g is mérhető (IQWiG) – termékenként eltér.", en="Mozzarella 0.7 g/100 g (Facioni), but up to 3.3 g/100 g (IQWiG) – varies between products."),
 "mascarpone": LV(2.0, 3.3, (IQ, RB), lvl=2, hu="Mascarpone: 1 g / 30 g (IQWiG); 2–3 g/100 g (R-Biopharm).", en="Mascarpone: 1 g per 30 g (IQWiG); 2–3 g/100 g (R-Biopharm)."),
 "ricotta": LV(3.5, 3.5, (FA,), hu="Ricotta: 3,5 g/100 g (Facioni) – a savóból készül, ezért több laktóz marad benne.", en="Ricotta: 3.5 g/100 g (Facioni) – made from whey, so more lactose remains."),
 "kremsajt": LV(2.0, 3.0, (RB, IQ), lvl=2, hu="Krémsajt 2–3 g/100 g (R-Biopharm); 0,9 g / 30 g (IQWiG).", en="Cream cheese 2–3 g/100 g (R-Biopharm); 0.9 g per 30 g (IQWiG)."),
 "trappista": LV(0, 0.1, (RB, IQ), lvl=2, hu="Gouda, edami és a legtöbb szeletelt sajt: <0,1 g/100 g – érlelés közben a laktóz lebomlik (IQWiG: 30 g-ban 0 g).", en="Gouda, Edam and most sliced cheeses: <0.1 g/100 g – lactose breaks down during ripening (IQWiG: 0 g in 30 g)."),
 "parmezan": LV(0, 0.1, (RB, IQ), lvl=2, hu="Parmezán: <0,1 g/100 g (IQWiG: 30 g-ban 0 g).", en="Parmesan: <0.1 g/100 g (IQWiG: 0 g in 30 g)."),
 "cheddar": LV(0, 0.1, (RB,), lvl=2, hu="Cheddar: <0,1 g/100 g.", en="Cheddar: <0.1 g/100 g."),
 "ementali": LV(0, 0.1, (RB, IQ), lvl=2, hu="Ementáli és hegyi sajtok: <0,1 g/100 g.", en="Emmental and mountain cheeses: <0.1 g/100 g."),
 "camembert": LV(0, 1.0, (RB,), lvl=2, hu="Camembert, brie: 0–1 g/100 g.", en="Camembert, brie: 0–1 g/100 g."),
 "keksajt": LV(0, 0.1, (RB,), lvl=2, hu="Gorgonzola: <0,1 g/100 g.", en="Gorgonzola: <0.1 g/100 g."),
 "feta": LV(0, 1.4, (FA, RB), hu="Feta: 1,4 g/100 g (Facioni), 0–1 g/100 g (R-Biopharm).", en="Feta: 1.4 g/100 g (Facioni), 0–1 g/100 g (R-Biopharm)."),
 "omlesztett_sajt": LV(6, 8, (RB,), lvl=2, hu="Ömlesztett sajt: 6–8 g/100 g – tejport, savót adnak hozzá, ezért sokkal több, mint az érlelt sajtban.", en="Processed cheese: 6–8 g/100 g – milk powder and whey are added, so far more than in aged cheese."),
 "csoki_tej": LV(6.5, 13, (IQ, RB), lvl=2, hu="Tejcsokoládé: 9–13 g/100 g (R-Biopharm); 1,3 g / 20 g (IQWiG).", en="Milk chocolate: 9–13 g/100 g (R-Biopharm); 1.3 g per 20 g (IQWiG)."),
 "fagylalt": LV(6, 8, (RB, IQ), lvl=2, hu="Fagylalt: 6–8 g/100 g (R-Biopharm); 4,7 g / 75 g (IQWiG). A gyümölcssorbet 1,3 g / 75 g.", en="Ice cream: 6–8 g/100 g (R-Biopharm); 4.7 g per 75 g (IQWiG). Fruit sorbet 1.3 g per 75 g."),
 "croissant": LV(1.4, 1.4, (IQ,), lvl=2, hu="Croissant: 1 g / 70 g (IQWiG).", en="Croissant: 1 g per 70 g (IQWiG)."),
 # plant drinks
 "zabital": LT("g", "lNone", (IQ,), 2), "mandulaital": LT("g", "lNone", (IQ,), 2), "szojaital": LT("g", "lNone", (IQ,), 2), "rizsital": LT("g", "lNone", (IQ,), 2),
 "margarin": LT("g", "lNone", (IQ,), 2, "Az IQWiG szerint a margarin laktózmentes; egyes termékekhez mégis adnak savót vagy tejet – nézd meg a címkét.", "Per IQWiG margarine contains no lactose; some brands add whey or milk – check the label."),
 "kokuszzsir": LT("g", "lNone", (IQ,), 2),
 # milk-containing, no number
 "csoki_feher": LT("o", "lMilk", (), 4, "Tejport tartalmaz – jelentős laktózforrás. Saját mért érték az alkalmazás forrásaiban nincs (tejcsokoládé: 9–13 g/100 g).", "Contains milk powder – a significant lactose source. No own measured value in the app's sources (milk chocolate: 9–13 g/100 g)."),
 "csoki_et": LT("g", "lCheck", (), 4, "Az étcsokoládé általában nem tartalmaz tejet, de egyes termékekben tejzsír vagy tejpor is van – nézd meg a címkét.", "Dark chocolate usually contains no milk, but some products add milk fat or milk powder – check the label."),
 "cukormentes_csoki": LT("y", "lCheck", (), 4, "Gyakran tejcsokoládé-alapú – nézd meg a címkét.", "Often milk-chocolate based – check the label."),
 "mogyorokrem": LT("y", "lMilk", (), 4, "Általában sovány tejport tartalmaz; a mennyiség nem ismert.", "Usually contains skimmed milk powder; amount unknown."),
 "muzliszelet": LT("y", "lCheck", (), 4), "keksz": LT("y", "lCheck", (), 4), "kalacs": LT("y", "lMilk", (), 4, "Tejjel és vajjal készül; a pontos mennyiség receptfüggő.", "Made with milk and butter; exact amount depends on the recipe."),
 "kakao_ital": LT("r", "lMilk", (FA, IQ), 3, "Tejjel készül, így laktóztartalma a tejéhez hasonló (tej: 4,7–4,9 g/100 g). Növényi itallal laktózmentes.", "Made with milk, so its lactose is similar to milk (4.7–4.9 g/100 g). With a plant drink it is lactose-free."),
 "kave": LT("g", "lNone", (IQ,), 2, "A fekete kávé laktózmentes. Tejjel: cappuccino 2,9 g / 125 ml, latte macchiato 5,4 g / 125 ml, egy csepp tej (30 ml) 1,4 g (IQWiG).", "Black coffee is lactose-free. With milk: cappuccino 2.9 g per 125 ml, latte macchiato 5.4 g per 125 ml, a dash of milk (30 ml) 1.4 g (IQWiG)."),
 "likor": LT("g", "lCheck", (), 4, "Tiszta likőrök laktózmentesek; a tejszínes / tojáslikőrök tejet tartalmaznak.", "Clear liqueurs are lactose-free; cream and egg liqueurs contain milk."),
 "pizza": LT("y", "lMilk", (FA,), 4, "Mozzarellával készül (0,7–3,3 g/100 g) – a mennyiség receptfüggő.", "Made with mozzarella (0.7–3.3 g/100 g) – amount depends on the recipe."),
 "lasagne": LT("y", "lMilk", (), 4, "Besamellel (tej, vaj) és sajttal készül – a mennyiség receptfüggő, nagy adagban jelentős lehet.", "Made with béchamel (milk, butter) and cheese – amount depends on the recipe; can be significant in large servings."),
 "fozelek": LT("y", "lMilk", (), 4, "Tejföllel, néha tejjel sűrítik – receptfüggő.", "Thickened with sour cream, sometimes milk – recipe-dependent."),
 "szendvics": LT("y", "lMilk", (), 4, "Sajt, vaj, majonéz – a sajt fajtájától függ.", "Cheese, butter, mayonnaise – depends on the cheese."),
 "protein_puding": LT("y", "lMilk", (), 4, "Tejalapú; sok protein puding laktózmentes vagy laktózcsökkentett – nézd meg a címkét.", "Milk-based; many protein puddings are lactose-free or reduced – check the label."),
 "instant_teszta": LT("y", "lHidden", (IQ,), 4), "husleveskocka": LT("y", "lHidden", (IQ,), 4, "Leveskockákban hordozóként gyakran laktózt vagy tejport használnak – nézd meg a címkét.", "Stock cubes often use lactose or milk powder as a carrier – check the label."),
 "salataontet": LT("y", "lCheck", (), 4, "A joghurtos / tejfölös öntetek tartalmaznak laktózt, az ecetes-olajosak nem.", "Yogurt / sour-cream dressings contain lactose, vinaigrettes do not."),
 "fott_sonka": LT("y", "lHidden", (IQ,), 4), "szalami": LT("y", "lHidden", (IQ,), 4), "kolbasz": LT("y", "lHidden", (IQ,), 4), "virsli": LT("y", "lHidden", (IQ,), 4), "huskonzerv": LT("y", "lHidden", (IQ,), 4),
 "halrudacska": LT("y", "lHidden", (), 4, "A panírban tejpor lehet – nézd meg a címkét.", "The breading may contain milk powder – check the label."),
 "erlelt_sonka": LT("g", "lCheck", (), 4, "A hagyományos érlelt sonka csak húsból és sóból áll; ipari termékekben előfordul tejpor.", "Traditional dry-cured ham is just meat and salt; industrial products sometimes add milk powder."),
 "bacon": LT("g", "lCheck", (), 4), "chips": LT("g", "lCheck", (), 4, "A natúr sós chips laktózmentes; a sajtos, tejfölös ízesítésűekben tejpor van.", "Plain salted crisps are lactose-free; cheese or sour-cream flavours contain milk powder."),
 "rantott_hus": LT("g", "lCheck", (), 4), "porkolt": LT("g", "lCheck", (), 4, "A pörkölt laktózmentes; a paprikás tejföllel kevés laktózt kap.", "Stew is lactose-free; the paprikash version with sour cream gets a little."),
 "paradicsomszosz": LT("g", "lCheck", (), 4), "majonez": LT("g", "lCheck", (), 4), "pesto": LT("g", "lCheck", (RB,), 4, "Parmezánt tartalmaz, ami <0,1 g/100 g laktózt.", "Contains Parmesan, which has <0.1 g/100 g lactose."),
 "muzli": LT("g", "lCheck", (), 4), "feher_kenyer": LT("g", "lCheck", (), 4), "zsemle": LT("g", "lCheck", (), 4, "Általában tej nélkül készül, de egyes pékáruk (pl. tejes kifli) tejet tartalmaznak.", "Usually made without milk, but some (e.g. milk rolls) contain it."),
 "teljes_kiorlesu_kenyer": LT("g", "lCheck", (), 4), "rozskenyer": LT("g", "lCheck", (), 4), "kovaszos_tonkoly": LT("g", "lCheck", (), 4),
 "tortilla_buza": LT("g", "lCheck", (), 4), "tortilla_kukorica": LT("g", "lCheck", (), 4), "gm_kenyer": LT("g", "lCheck", (), 4), "rizsszelet": LT("g", "lCheck", (), 4),
 "aroma": LT("g", "lCheck", (), 4), "e966": LT("g", "lNotLactose", (), 2, "Tejcukorból állítják elő, de már nem laktóz, hanem poliol (lásd: szorbit/poliolok).", "Made from milk sugar but no longer lactose – it is a polyol (see sorbitol/polyols)."),
 "e270": LT("g", "lNotLactose", (), 2, "A tejsav neve ellenére nem tartalmaz laktózt.", "Despite its name lactic acid contains no lactose."),
}
NEUTRAL_CATS = {"fruit", "veg", "legume", "nut", "grain", "spice", "oil", "sweet", "drink", "sauce", "bakery", "ready", "additive"}

def lacEntry(d):
    spec = LAC.get(d["id"])
    if spec and spec[0] == "V":
        _, lo, hi, src, lvl, b, hu, en, r, c = spec
        r = r or lacR(hi, d.get("p"))
        c = c or ("lFree" if hi <= 0.1 else {"g": "lLow", "y": "lLow", "o": "lMod", "r": "lHigh"}[r])
        v = (f"{lo:g}–{hi:g} g/100 g" if lo != hi else f"{hi:g} g/100 g")
        return X(r, c, {"hu": hc(v), "en": v}, src, lvl, b, hu, en)
    if spec and spec[0] == "T":
        _, r, c, src, lvl, hu, en = spec
        return X(r, c, None, src, lvl, None, hu, en)
    if d["cat"] in ("meat", "fish") or d["id"] in ("tojas", "sertészsír", "halolaj"):
        return X("g", "lAnimal", None, (), 2)
    if d["cat"] == "dairy":
        return X("u", "lNoData", l=5)
    return X("g", "lNone", None, (), 2)

# ------------------------------------------------------------------ new dairy items
def clone(src_id, **kw):
    base = next(x for x in FOODS if x["id"] == src_id)
    return {k: copy.deepcopy(base[k]) for k in ("h", "s", "f", "g")}

c = clone("tej")
F("tejpor", "dairy", "Tejpor (sovány / teljes)", "Milk powder (skimmed / whole)", ["milk powder", "skimmed milk powder", "tejpor", "sovány tejpor", "teljes tejpor", "Milchpulver", "Magermilchpulver", "tej szárazanyag", "milk solids"],
  c["h"], c["s"], c["f"], G("g", []), p=10, nhu="Sok édesség, csokoládé, péksütemény, fűszerkeverék és húskészítmény rejtett laktózforrása.", nen="A hidden lactose source in many sweets, chocolates, baked goods, seasonings and meat products.")
LAC["tejpor"] = LV(35, 51, (IQ,), lvl=2, hu="Sovány tejpor 5,1 g / 10 g, teljes tejpor 3,5 g / 10 g (IQWiG) – azaz 35–51 g/100 g.", en="Skimmed milk powder 5.1 g per 10 g, whole milk powder 3.5 g per 10 g (IQWiG) – i.e. 35–51 g/100 g.")
F("laktoz", "sweet", "Laktóz (tejcukor)", "Lactose (milk sugar)", ["lactose", "laktóz", "tejcukor", "milk sugar", "Milchzucker", "laktóz-monohidrát", "lactose monohydrate"],
  X("g", "hNoRel", None, (), 4), X("g", "sNotPolyol", None, (), 4), X("g", "fGlucoseGal", None, (), 2, hu="Glükózból és galaktózból áll – fruktózt nem tartalmaz.", en="Made of glucose and galactose – no fructose."), G("y", ["ferm"], "Laktázhiányban a vastagbélben erjed: puffadás, hasmenés.", "In lactase deficiency it ferments in the colon: bloating, diarrhoea."), p=10,
  nhu="Gyógyszerekben is gyakori töltőanyag; a tablettákban lévő mennyiség általában kicsi.", nen="Also a common filler in medicines; amounts in tablets are usually small.")
LAC["laktoz"] = LV(100, 100, ("S44",), lvl=2, hu="Tiszta laktóz. Az EFSA szerint a laktózérzékenyek többsége egyszerre 12 g-ot tünetmentesen elfogyaszt, egyeseknél 6 g alatt is panasz jelentkezik.", en="Pure lactose. Per EFSA most lactose-intolerant people tolerate 12 g at once; some have symptoms below 6 g.")
c = clone("tej")
F("savo", "dairy", "Tejsavó (ital / savópor)", "Whey (drink / powder)", ["whey", "tejsavó", "savó", "savópor", "whey powder", "Molke", "Molkenpulver"], c["h"], c["s"], c["f"], G("g", []), p=150)
LAC["savo"] = LV(4.7, 4.7, (IQ,), lvl=2, hu="Savóital: 7,1 g / 150 ml (IQWiG). A szárított savópor ennél sokkal koncentráltabb.", en="Whey drink: 7.1 g per 150 ml (IQWiG). Dried whey powder is far more concentrated.")
c = clone("kefir")
F("iro", "dairy", "Író / aludttej", "Buttermilk / soured milk", ["buttermilk", "író", "aludttej", "sour milk", "Buttermilch", "Dickmilch"], c["h"], c["s"], c["f"], copy.deepcopy(c["g"]), p=150)
LAC["iro"] = LV(4.0, 4.5, (FA, IQ), hu="Író 4,5 g/100 g (Facioni); író és aludttej 6 g / 150 g (IQWiG).", en="Buttermilk 4.5 g/100 g (Facioni); buttermilk and soured milk 6 g per 150 g (IQWiG).")
c = clone("joghurt")
F("gorog_joghurt", "dairy", "Görög joghurt (szűrt)", "Greek yogurt (strained)", ["greek yogurt", "görög joghurt", "görög típusú joghurt", "griechischer Joghurt", "szűrt joghurt", "skyr"], c["h"], c["s"], c["f"], copy.deepcopy(c["g"]), p=150)
LAC["gorog_joghurt"] = LV(0.5, 0.5, (FA,), hu="Szűrt (görög) joghurt: 0,5 g/100 g – a savóval a laktóz nagy része eltávozik. A „görög típusú” (nem szűrt) termékekben több lehet.", en="Strained (Greek) yogurt: 0.5 g/100 g – most lactose leaves with the whey. “Greek-style” (unstrained) products may contain more.")
c = clone("tej")
F("kecsketej", "dairy", "Kecske- és juhtej", "Goat's and sheep's milk", ["goat milk", "kecsketej", "juhtej", "sheep milk", "Ziegenmilch", "Schafmilch"], c["h"], c["s"], c["f"], copy.deepcopy(c["g"]), p=200)
LAC["kecsketej"] = LV(4.2, 4.7, (FA, IQ), hu="Kecsketej 4,7 g/100 g (Facioni), 6,3 g / 150 ml; juhtej 6,6 g / 150 ml (IQWiG) – nem laktózszegényebb a tehéntejnél.", en="Goat's milk 4.7 g/100 g (Facioni), 6.3 g per 150 ml; sheep's milk 6.6 g per 150 ml (IQWiG) – not lower in lactose than cow's milk.")
k = clone("kave"); t = clone("tej")
F("tejes_kave", "drink", "Tejeskávé (cappuccino, latte)", "Milky coffee (cappuccino, latte)", ["cappuccino", "latte", "latte macchiato", "tejeskávé", "flat white", "Milchkaffee", "kapucsínó"],
  k["h"], t["s"], t["f"], copy.deepcopy(k["g"]), p=200)
LAC["tejes_kave"] = LV(2.3, 4.3, (IQ,), lvl=2, hu="Cappuccino 2,9 g / 125 ml, latte macchiato 5,4 g / 125 ml (IQWiG). Laktózmentes tejjel vagy növényi itallal kérve elhanyagolható.", en="Cappuccino 2.9 g per 125 ml, latte macchiato 5.4 g per 125 ml (IQWiG). Negligible when made with lactose-free milk or a plant drink.")

# ------------------------------------------------------------------ orange level
# 1) fructose: excess fructose 1–2 g/100 g → orange (≥2 stays red)
for d in FOODS:
    e = d["f"]
    if e.get("fg") and e["r"] == "r" and e.get("c") == "fExcess":
        ex = e["fg"][0] - e["fg"][1]
        if ex < 2.0: e["r"] = "o"
# 2) reviewed one by one: significant but portion-/freshness-dependent, or rated on list basis only
ORANGE = {
 "h": ["paradicsom", "tonhal_friss", "lazac_fustolt", "worcester", "pesto", "huskonzerv", "eleszto_kivonat", "sor", "pizza", "lasagne"],
 "s": ["oszibarack", "nektarin"],
 "f": ["muzli", "bbq_szosz", "muzliszelet"],
 "g": ["kave", "narancsle", "grapefruitle", "kola_zero", "mascarpone", "camembert", "keksajt", "cheddar", "croissant", "lencse", "bab", "csicseri", "szojabab", "sult_bab", "majonez", "kacsa", "pizza", "lasagne", "porkolt", "aszalt_szilva"],
}
_all = {d["id"]: d for d in FOODS + ADD}
for k, ids_ in ORANGE.items():
    for i in ids_:
        assert _all[i][k]["r"] == "r", (i, k, _all[i][k]["r"])
        _all[i][k]["r"] = "o"

# ------------------------------------------------------------------ E-number knowledge base
CL = {
 "col": ("Színezék", "Colour", "Az élelmiszer színét adja vagy állítja helyre.", "Gives or restores the colour of food."),
 "pres": ("Tartósítószer", "Preservative", "Lassítja a mikrobák (baktériumok, penész, élesztő) szaporodását, így nő az eltarthatóság.", "Slows the growth of microbes (bacteria, mould, yeast), extending shelf life."),
 "aox": ("Antioxidáns", "Antioxidant", "Megakadályozza az avasodást, elszíneződést (oxidációt).", "Prevents rancidity and discolouration (oxidation)."),
 "acid": ("Étkezési sav / savanyúságot szabályozó anyag", "Food acid / acidity regulator", "Savanyú ízt ad, vagy beállítja a termék savasságát.", "Adds sourness or adjusts the acidity of the product."),
 "salt": ("Stabilizátor / emulgeálósó", "Stabiliser / emulsifying salt", "Megköti a vizet, stabilizálja az állagot (pl. húskészítmény, ömlesztett sajt).", "Binds water and stabilises texture (e.g. meat products, processed cheese)."),
 "thick": ("Sűrítő- / zselésítőanyag", "Thickener / gelling agent", "Sűríti, zselésíti vagy stabilizálja a terméket.", "Thickens, gels or stabilises the product."),
 "emul": ("Emulgeálószer", "Emulsifier", "Segít elkeveredni a zsírt és a vizet.", "Helps fat and water mix."),
 "sweet": ("Intenzív édesítőszer", "Intense sweetener", "Cukornál sokszor édesebb, energiát alig ad. Nem poliol.", "Many times sweeter than sugar, almost no energy. Not a polyol."),
 "polyol": ("Édesítőszer (poliol / cukoralkohol)", "Sweetener (polyol / sugar alcohol)", "Cukorhelyettesítő, nedvesítőszer; a vékonybélben rosszul szívódik fel.", "Sugar replacer and humectant; poorly absorbed in the small intestine."),
 "enh": ("Ízfokozó", "Flavour enhancer", "Felerősíti a sós, „umami” ízt.", "Enhances savoury “umami” taste."),
 "raise": ("Térfogatnövelő szer", "Raising agent", "Gázt fejleszt, a tészta megkel tőle.", "Releases gas so the dough rises."),
 "glaze": ("Fényezőanyag", "Glazing agent", "Fényes bevonatot ad (cukorkák, gyümölcsök).", "Gives a shiny coating (sweets, fruit)."),
 "gas": ("Csomagológáz / hajtógáz", "Packaging gas / propellant", "Védőatmoszféra a csomagolásban vagy szórófejes hajtógáz.", "Protective atmosphere in packs or propellant in spray cans."),
 "anti": ("Csomósodást gátló anyag", "Anti-caking agent", "Megakadályozza, hogy a por összeálljon.", "Stops powders from clumping."),
 "flour": ("Lisztkezelő szer", "Flour treatment agent", "A tészta kezelhetőségét javítja.", "Improves dough handling."),
 "starch": ("Módosított keményítő", "Modified starch", "Kémiailag vagy fizikailag módosított keményítő: sűrít, stabilizál.", "Chemically or physically modified starch: thickens and stabilises."),
 "carrier": ("Hordozóanyag / nedvesítőszer", "Carrier / humectant", "Aromák, színezékek oldására, nedvesen tartásra.", "Dissolves flavourings or colours, keeps products moist."),
 "enz": ("Enzim", "Enzyme", "Feldolgozási segédanyag.", "Processing aid."),
 "firm": ("Szilárdító anyag", "Firming agent", "Feszesen tartja a gyümölcs- és zöldségdarabokat.", "Keeps fruit and vegetable pieces firm."),
 "foam": ("Habzásgátló", "Antifoaming agent", "Megakadályozza a habképződést (pl. sütőolajban).", "Prevents foaming (e.g. in frying oil)."),
}
R_DEF = ("Az EU-ban engedélyezett adalékanyag. Az alkalmazás forrásaiban erre az anyagra nincs külön egészségügyi figyelmeztetés.",
         "Authorised EU additive. The app's sources contain no specific health warning for this substance.")
RK = {
 "south": (2, "Az EU-ban kötelező a figyelmeztetés az ezt tartalmazó élelmiszereken: gyermekek aktivitására és figyelmére kedvezőtlen hatással lehet (a southamptoni vizsgálat nyomán).",
           "In the EU foods containing it must carry a warning: may have an adverse effect on activity and attention in children (after the Southampton study).", ("S29",)),
 "tio2": (3, "2022 óta az EU-ban élelmiszerben NEM engedélyezett: az EFSA nem tudta kizárni a genotoxicitás (DNS-károsítás) lehetőségét. Uniós friss gyártású élelmiszeren nem szerepelhet.",
          "NOT authorised in food in the EU since 2022: EFSA could not rule out genotoxicity (DNA damage). It must not appear on newly produced EU food.", ("S36",)),
 "nitrite": (2, "EFSA (2017): a megengedett szinteken biztonságos (ADI 0,07 mg/ttkg/nap). Húsban és a szervezetben nitrozaminok keletkezhetnek, amelyek közül több rákkeltő; vizsgálatok összefüggést jeleznek a feldolgozott hús fogyasztása és a vastagbélrák között. Mértékkel fogyaszd.",
             "EFSA (2017): safe at permitted levels (ADI 0.07 mg/kg bw/day). Nitrosamines – several of them carcinogenic – can form in meat and in the body; studies link processed meat intake with colorectal cancer. Eat in moderation.", ("S30",)),
 "nitrate": (2, "EFSA (2017): ADI 3,7 mg/ttkg/nap. A szervezetben részben nitritté alakul (lásd E249–E250).",
             "EFSA (2017): ADI 3.7 mg/kg bw/day. Partly converted to nitrite in the body (see E249–E250).", ("S30",)),
 "sulf": (2, "EFSA (2022): nagy mennyiségben fogyasztóknál biztonsági aggály áll fenn, biztonságos napi beviteli értéket (ADI) nem tudtak megállapítani. Érzékeny – főleg asztmás – személyeknél túlérzékenységi tüneteket okozhat. 10 mg/kg felett allergénként kötelező feltüntetni.",
          "EFSA (2022): safety concern for high consumers; no acceptable daily intake (ADI) could be set. May trigger hypersensitivity in sensitive – especially asthmatic – people. Above 10 mg/kg it must be labelled as an allergen.", ("S31", "S19")),
 "phos": (1, "EFSA (2019): csoportos ADI 40 mg foszfor/ttkg/nap (minden forrásból). Vesebetegségben ez az érték nem érvényes – vesebetegeknek a foszfátadalékok kerülése javasolt lehet (kezelőorvossal egyeztetve). Gyermekeknél a becsült bevitel meghaladhatja az ADI-t.",
          "EFSA (2019): group ADI 40 mg phosphorus/kg bw/day (all sources). Not applicable in kidney disease – people with kidney disease may need to avoid phosphate additives (ask your doctor). Children's estimated intake can exceed the ADI.", ("S32",)),
 "asp": (2, "Az IARC 2023-ban korlátozott bizonyíték alapján a „lehetségesen rákkeltő” (2B) csoportba sorolta; a JECFA az elfogadható napi bevitelt (40 mg/ttkg) változatlanul hagyta. Fenilalanin-forrás: fenilketonuriában (PKU) tilos, a címkén kötelező jelölni.",
         "IARC classified it in 2023 as “possibly carcinogenic” (2B) on limited evidence; JECFA kept the acceptable daily intake (40 mg/kg bw). A source of phenylalanine: forbidden in phenylketonuria (PKU), labelling is mandatory.", ("S33", "S19")),
 "aspsalt": (2, "Aszpartámot tartalmaz (lásd E951): fenilalanin-forrás, fenilketonuriában (PKU) tilos; az IARC 2B besorolása az aszpartámra vonatkozik.",
             "Contains aspartame (see E951): a source of phenylalanine, forbidden in PKU; IARC's 2B classification concerns aspartame.", ("S33", "S19")),
 "carr": (1, "EFSA (2018): adathiány miatt ideiglenes csoport-ADI (75 mg/ttkg/nap); genotoxikus vagy rákkeltő hatásra nem talált aggályt. Bélhatásairól emberben kevés az adat.",
          "EFSA (2018): temporary group ADI (75 mg/kg bw/day) due to data gaps; no concern for genotoxicity or carcinogenicity. Few human data on gut effects.", ("S34",)),
 "glu": (1, "EFSA (2017): csoport-ADI 30 mg/ttkg/nap (glutaminsavban); nagy fogyasztóknál a becsült bevitel ezt meghaladhatja. Az ADI-t jóval meghaladó adagoknál fejfájást, vérnyomás- és inzulinszint-emelkedést figyeltek meg. Hisztaminintoleranciában a SIGHI-lista kerülendőnek tartja.",
         "EFSA (2017): group ADI 30 mg/kg bw/day (as glutamic acid); high consumers may exceed it. Doses far above the ADI were associated with headache and raised blood pressure and insulin. SIGHI lists it to avoid in histamine intolerance.", ("S35", "S5")),
 "sacc": (0, "EFSA (2024): ADI 9 mg/ttkg/nap; a becsült bevitel ez alatt marad.", "EFSA (2024): ADI 9 mg/kg bw/day; estimated intake stays below it.", ("S37",)),
 "benz": (1, "Aszkorbinsavval (C-vitamin, E300) együtt üdítőkben kis mennyiségű benzol képződhet, főleg hő és fény hatására (FDA).",
          "Together with ascorbic acid (vitamin C, E300) small amounts of benzene can form in soft drinks, especially with heat and light (FDA).", ("S38",)),
 "bha": (2, "Az IARC a „lehetségesen rákkeltő” (2B) csoportba sorolja. EFSA (2011): ADI 1,0 mg/ttkg/nap.", "IARC classifies it as “possibly carcinogenic” (2B). EFSA (2011): ADI 1.0 mg/kg bw/day.", ("S39",)),
 "emu": (1, "Egérkísérletben (Nature, 2015) a bélflóra megváltozását, enyhe bélgyulladást és anyagcsere-eltéréseket okozott; emberre vonatkozó jelentősége nem tisztázott (4. szint).",
         "In a mouse study (Nature, 2015) it altered the gut microbiota and promoted low-grade gut inflammation and metabolic changes; relevance to humans is unclear (level 4).", ("S40",)),
 "poly": (1, "10% feletti hozzáadott poliol esetén kötelező a figyelmeztetés: túlzott fogyasztása hashajtó hatású lehet. Szorbit-/fruktózérzékenységben és IBS-ben gyakran okoz puffadást, hasmenést.",
          "Above 10% added polyols a warning is mandatory: excessive consumption may produce laxative effects. Often causes bloating and diarrhoea in sorbitol/fructose sensitivity and IBS.", ("S19", "S23")),
 "ery": (1, "Nagyrészt felszívódik és változatlanul ürül, ezért jobban tűrhető a többi poliolnál; nagy adagban hashajtó hatású lehet. Az EFSA 2023-ban újraértékelte.",
         "Largely absorbed and excreted unchanged, so better tolerated than other polyols; large doses can be laxative. EFSA re-evaluated it in 2023.", ("S18",)),
 "lyso": (1, "Tojásfehérjéből nyerik – tojásallergiában kerülendő; allergénként jelölni kell.", "Obtained from egg white – avoid in egg allergy; must be labelled as an allergen.", ("S19",)),
 "lec": (0, "Szójából vagy tojásból nyert változatát allergénként kell jelölni (szója-, tojásallergia).", "Soy- or egg-derived versions must be labelled as allergens (soy, egg allergy).", ("S19",)),
 "notsorb": (0, "Neve ellenére nem szorbit: a szorbitintolerancia szempontjából nem releváns.", "Despite its name, not sorbitol: irrelevant for sorbitol intolerance.", ()),
 "lacfree": (0, "Neve ellenére laktózt nem tartalmaz.", "Despite its name, contains no lactose.", ()),
}
# key, hu, en, class, what (hu, en), risk key
E = [
 ("E100", "Kurkumin", "Curcumin", "col", "Kurkumagyökérből nyert sárga színezék.", "Yellow colour from turmeric root.", None),
 ("E101", "Riboflavinok (B2-vitamin)", "Riboflavins (vitamin B2)", "col", "Sárga színű vitamin.", "A yellow vitamin.", None),
 ("E102", "Tartrazin", "Tartrazine", "col", "Mesterséges sárga azoszínezék.", "Synthetic yellow azo dye.", "south"),
 ("E104", "Kinolinsárga", "Quinoline yellow", "col", "Mesterséges sárga színezék.", "Synthetic yellow dye.", "south"),
 ("E110", "Narancssárga S (sunset yellow FCF)", "Sunset yellow FCF", "col", "Mesterséges narancssárga azoszínezék.", "Synthetic orange azo dye.", "south"),
 ("E120", "Kárminsav, kármin", "Carminic acid, carmine", "col", "Kárminpajzstetűből nyert vörös színezék (állati eredetű – nem vegán).", "Red colour from cochineal insects (animal origin – not vegan).", None),
 ("E122", "Azorubin (karmazsin)", "Azorubine (carmoisine)", "col", "Mesterséges vörös azoszínezék.", "Synthetic red azo dye.", "south"),
 ("E124", "Neukokcin (Ponceau 4R)", "Ponceau 4R", "col", "Mesterséges vörös azoszínezék.", "Synthetic red azo dye.", "south"),
 ("E129", "Alluravörös AC", "Allura red AC", "col", "Mesterséges vörös azoszínezék.", "Synthetic red azo dye.", "south"),
 ("E131", "Patentkék V", "Patent blue V", "col", "Mesterséges kék színezék.", "Synthetic blue dye.", None),
 ("E132", "Indigókármin", "Indigo carmine", "col", "Mesterséges kék színezék.", "Synthetic blue dye.", None),
 ("E133", "Brillantkék FCF", "Brilliant blue FCF", "col", "Mesterséges kék színezék.", "Synthetic blue dye.", None),
 ("E140", "Klorofillok", "Chlorophylls", "col", "Növényekből nyert zöld színezék.", "Green colour from plants.", None),
 ("E141", "Klorofillok rézkomplexei", "Copper complexes of chlorophylls", "col", "Klorofillból rézzel stabilizált zöld színezék.", "Green colour from chlorophyll stabilised with copper.", None),
 ("E150A", "Karamell (egyszerű)", "Plain caramel", "col", "Cukor hevítésével készült barna színezék.", "Brown colour made by heating sugar.", None),
 ("E150B", "Kausztikus szulfitos karamell", "Caustic sulphite caramel", "col", "Cukor hevítésével, szulfitvegyületekkel készült barna színezék.", "Brown colour made by heating sugar with sulphite compounds.", None),
 ("E150C", "Ammóniás karamell", "Ammonia caramel", "col", "Cukor hevítésével, ammóniumvegyületekkel készült barna színezék.", "Brown colour made by heating sugar with ammonium compounds.", None),
 ("E150D", "Szulfitos-ammóniás karamell", "Sulphite ammonia caramel", "col", "Cukor hevítésével, szulfit- és ammóniumvegyületekkel készült barna színezék (pl. kólákban).", "Brown colour made by heating sugar with sulphite and ammonium compounds (e.g. in colas).", None),
 ("E151", "Brillantfekete BN", "Brilliant black BN", "col", "Mesterséges fekete azoszínezék.", "Synthetic black azo dye.", None),
 ("E153", "Növényi szén", "Vegetable carbon", "col", "Elszenesített növényi anyagból készült fekete színezék.", "Black colour from charred plant material.", None),
 ("E155", "Barna HT", "Brown HT", "col", "Mesterséges barna azoszínezék.", "Synthetic brown azo dye.", None),
 ("E160A", "Karotinok (béta-karotin)", "Carotenes (beta-carotene)", "col", "Narancssárga színezék, A-vitamin-előanyag (sárgarépa, alga, szintetikus).", "Orange colour, provitamin A (carrot, algae, synthetic).", None),
 ("E160B", "Annatto (bixin, norbixin)", "Annatto (bixin, norbixin)", "col", "Az annattócserje magjából nyert narancssárga színezék.", "Orange colour from annatto seeds.", None),
 ("E160C", "Paprikakivonat (kapszantin)", "Paprika extract (capsanthin)", "col", "Pirospaprikából nyert vörös színezék.", "Red colour from paprika.", None),
 ("E160D", "Likopin", "Lycopene", "col", "Paradicsomból nyert vörös színezék.", "Red colour from tomatoes.", None),
 ("E161B", "Lutein", "Lutein", "col", "Sárga növényi színezék (pl. bársonyvirág).", "Yellow plant colour (e.g. marigold).", None),
 ("E162", "Céklavörös (betanin)", "Beetroot red (betanin)", "col", "Céklából nyert vörös színezék.", "Red colour from beetroot.", None),
 ("E163", "Antociánok", "Anthocyanins", "col", "Bogyós gyümölcsökből, lila zöldségekből nyert vörös–lila színezék.", "Red–purple colour from berries and purple vegetables.", None),
 ("E170", "Kalcium-karbonát", "Calcium carbonate", "col", "Ásványi anyag (mészkő); fehér színezék és savanyúságot szabályozó anyag.", "Mineral (limestone); white colour and acidity regulator.", None),
 ("E171", "Titán-dioxid", "Titanium dioxide", "col", "Fehér ásványi pigment.", "White mineral pigment.", "tio2"),
 ("E172", "Vas-oxidok és -hidroxidok", "Iron oxides and hydroxides", "col", "Ásványi vörös, sárga, fekete pigmentek.", "Mineral red, yellow and black pigments.", None),
 ("E200", "Szorbinsav", "Sorbic acid", "pres", "Penész és élesztő elleni szerves sav.", "Organic acid against mould and yeast.", "notsorb"),
 ("E202", "Kálium-szorbát", "Potassium sorbate", "pres", "A szorbinsav káliumsója; penész és élesztő ellen.", "Potassium salt of sorbic acid; against mould and yeast.", "notsorb"),
 ("E210", "Benzoesav", "Benzoic acid", "pres", "Savas termékek (üdítők, szószok, savanyúság) tartósítója.", "Preservative for acidic products (soft drinks, sauces, pickles).", "benz"),
 ("E211", "Nátrium-benzoát", "Sodium benzoate", "pres", "A benzoesav nátriumsója; üdítők, szószok tartósítója.", "Sodium salt of benzoic acid; preserves soft drinks and sauces.", "benz"),
 ("E212", "Kálium-benzoát", "Potassium benzoate", "pres", "A benzoesav káliumsója.", "Potassium salt of benzoic acid.", "benz"),
 ("E213", "Kalcium-benzoát", "Calcium benzoate", "pres", "A benzoesav kalciumsója.", "Calcium salt of benzoic acid.", "benz"),
 ("E220", "Kén-dioxid", "Sulphur dioxide", "pres", "Tartósítószer és antioxidáns: bor, aszalt gyümölcs, gyümölcslé, burgonyatermékek.", "Preservative and antioxidant: wine, dried fruit, juice, potato products.", "sulf"),
 ("E221", "Nátrium-szulfit", "Sodium sulphite", "pres", "Szulfit: tartósítószer és antioxidáns.", "Sulphite: preservative and antioxidant.", "sulf"),
 ("E222", "Nátrium-hidrogén-szulfit", "Sodium bisulphite", "pres", "Szulfit: tartósítószer és antioxidáns.", "Sulphite: preservative and antioxidant.", "sulf"),
 ("E223", "Nátrium-metabiszulfit", "Sodium metabisulphite", "pres", "Szulfit: tartósítószer és antioxidáns (pl. aszalt gyümölcs).", "Sulphite: preservative and antioxidant (e.g. dried fruit).", "sulf"),
 ("E224", "Kálium-metabiszulfit", "Potassium metabisulphite", "pres", "Szulfit: borok, gyümölcslevek tartósítója.", "Sulphite: preserves wine and fruit juice.", "sulf"),
 ("E226", "Kalcium-szulfit", "Calcium sulphite", "pres", "Szulfit: tartósítószer.", "Sulphite: preservative.", "sulf"),
 ("E227", "Kalcium-hidrogén-szulfit", "Calcium bisulphite", "pres", "Szulfit: tartósítószer.", "Sulphite: preservative.", "sulf"),
 ("E228", "Kálium-hidrogén-szulfit", "Potassium bisulphite", "pres", "Szulfit: tartósítószer.", "Sulphite: preservative.", "sulf"),
 ("E234", "Nizin", "Nisin", "pres", "Baktériumok által termelt fehérjeszerű anyag; sajtok, desszertek tartósítója.", "Peptide produced by bacteria; preserves cheese and desserts.", None),
 ("E235", "Natamicin", "Natamycin", "pres", "Gombaellenes anyag sajtok és szárazkolbászok felületén.", "Antifungal used on cheese and dry-sausage surfaces.", None),
 ("E249", "Kálium-nitrit", "Potassium nitrite", "pres", "Pácsó: a hús piros színét őrzi és a botulizmust okozó baktérium ellen véd.", "Curing salt: keeps meat pink and protects against botulism bacteria.", "nitrite"),
 ("E250", "Nátrium-nitrit", "Sodium nitrite", "pres", "Pácsó: a hús piros színét őrzi és a botulizmust okozó baktérium ellen véd.", "Curing salt: keeps meat pink and protects against botulism bacteria.", "nitrite"),
 ("E251", "Nátrium-nitrát", "Sodium nitrate", "pres", "Pácolt húsok, egyes sajtok tartósítója.", "Preservative for cured meats and some cheeses.", "nitrate"),
 ("E252", "Kálium-nitrát (salétrom)", "Potassium nitrate (saltpetre)", "pres", "Pácolt húsok, egyes sajtok tartósítója.", "Preservative for cured meats and some cheeses.", "nitrate"),
 ("E260", "Ecetsav", "Acetic acid", "acid", "Az ecet savas összetevője.", "The acid in vinegar.", None),
 ("E261", "Kálium-acetát", "Potassium acetate", "acid", "Az ecetsav káliumsója.", "Potassium salt of acetic acid.", None),
 ("E262", "Nátrium-acetátok", "Sodium acetates", "acid", "Az ecetsav nátriumsói (pl. chips ecetes íze).", "Sodium salts of acetic acid (e.g. salt & vinegar crisps).", None),
 ("E263", "Kalcium-acetát", "Calcium acetate", "acid", "Az ecetsav kalciumsója.", "Calcium salt of acetic acid.", None),
 ("E270", "Tejsav", "Lactic acid", "acid", "Erjesztéssel előállított sav.", "Acid made by fermentation.", "lacfree"),
 ("E280", "Propionsav", "Propionic acid", "pres", "Kenyér, péksütemény penészedés elleni tartósítója.", "Anti-mould preservative for bread and baked goods.", None),
 ("E281", "Nátrium-propionát", "Sodium propionate", "pres", "Kenyér penészedés elleni tartósítója.", "Anti-mould preservative for bread.", None),
 ("E282", "Kalcium-propionát", "Calcium propionate", "pres", "Kenyér, péksütemény penészedés elleni tartósítója.", "Anti-mould preservative for bread and baked goods.", None),
 ("E290", "Szén-dioxid", "Carbon dioxide", "gas", "Szénsav az italokban, védőgáz a csomagolásban.", "Fizz in drinks, protective gas in packaging.", None),
 ("E296", "Almasav", "Malic acid", "acid", "Gyümölcsökben is előforduló sav – nem alma, nem szorbit.", "Acid also found in fruit – not apple, not sorbitol.", None),
 ("E300", "Aszkorbinsav (C-vitamin)", "Ascorbic acid (vitamin C)", "aox", "C-vitamin; antioxidáns, lisztjavító.", "Vitamin C; antioxidant, flour improver.", None),
 ("E301", "Nátrium-aszkorbát", "Sodium ascorbate", "aox", "A C-vitamin nátriumsója (pl. húskészítményekben).", "Sodium salt of vitamin C (e.g. in meat products).", None),
 ("E302", "Kalcium-aszkorbát", "Calcium ascorbate", "aox", "A C-vitamin kalciumsója.", "Calcium salt of vitamin C.", None),
 ("E304", "Aszkorbil-palmitát", "Ascorbyl palmitate", "aox", "Zsírban oldódó C-vitamin-származék.", "Fat-soluble vitamin C derivative.", None),
 ("E306", "Tokoferolban gazdag kivonat (E-vitamin)", "Tocopherol-rich extract (vitamin E)", "aox", "Növényi olajokból nyert E-vitamin.", "Vitamin E from vegetable oils.", None),
 ("E307", "Alfa-tokoferol", "Alpha-tocopherol", "aox", "E-vitamin.", "Vitamin E.", None),
 ("E310", "Propil-gallát", "Propyl gallate", "aox", "Mesterséges antioxidáns zsiradékokban.", "Synthetic antioxidant in fats.", None),
 ("E315", "Eritorbinsav", "Erythorbic acid", "aox", "A C-vitaminhoz hasonló antioxidáns (húskészítmények) – nem eritrit.", "Vitamin C-like antioxidant (meat products) – not erythritol.", None),
 ("E316", "Nátrium-eritroaszkorbát", "Sodium erythorbate", "aox", "Húskészítmények antioxidánsa – nem eritrit.", "Antioxidant in meat products – not erythritol.", None),
 ("E319", "Terc-butil-hidrokinon (TBHQ)", "Tertiary-butyl hydroquinone (TBHQ)", "aox", "Mesterséges antioxidáns zsiradékokban.", "Synthetic antioxidant in fats.", None),
 ("E320", "Butil-hidroxi-anizol (BHA)", "Butylated hydroxyanisole (BHA)", "aox", "Mesterséges antioxidáns zsiradékokban, rágógumiban.", "Synthetic antioxidant in fats and chewing gum.", "bha"),
 ("E321", "Butil-hidroxi-toluol (BHT)", "Butylated hydroxytoluene (BHT)", "aox", "Mesterséges antioxidáns zsiradékokban, rágógumiban.", "Synthetic antioxidant in fats and chewing gum.", None),
 ("E322", "Lecitinek", "Lecithins", "emul", "Szójából, napraforgóból vagy tojásból nyert emulgeálószer.", "Emulsifier from soy, sunflower or egg.", "lec"),
 ("E325", "Nátrium-laktát", "Sodium lactate", "acid", "A tejsav nátriumsója (húskészítmények).", "Sodium salt of lactic acid (meat products).", "lacfree"),
 ("E326", "Kálium-laktát", "Potassium lactate", "acid", "A tejsav káliumsója.", "Potassium salt of lactic acid.", "lacfree"),
 ("E327", "Kalcium-laktát", "Calcium lactate", "acid", "A tejsav kalciumsója.", "Calcium salt of lactic acid.", "lacfree"),
 ("E330", "Citromsav", "Citric acid", "acid", "Erjesztéssel előállított sav – nem citrusgyümölcs.", "Acid made by fermentation – not citrus fruit.", None),
 ("E331", "Nátrium-citrátok", "Sodium citrates", "acid", "A citromsav nátriumsói.", "Sodium salts of citric acid.", None),
 ("E332", "Kálium-citrátok", "Potassium citrates", "acid", "A citromsav káliumsói.", "Potassium salts of citric acid.", None),
 ("E333", "Kalcium-citrátok", "Calcium citrates", "acid", "A citromsav kalciumsói.", "Calcium salts of citric acid.", None),
 ("E334", "Borkősav", "Tartaric acid", "acid", "Szőlőben is előforduló sav.", "Acid also found in grapes.", None),
 ("E338", "Foszforsav", "Phosphoric acid", "acid", "Savanyító (pl. kólákban).", "Acidulant (e.g. in colas).", "phos"),
 ("E339", "Nátrium-foszfátok", "Sodium phosphates", "salt", "Vízmegkötő, emulgeálósó (húskészítmény, ömlesztett sajt).", "Water binder, emulsifying salt (meat products, processed cheese).", "phos"),
 ("E340", "Kálium-foszfátok", "Potassium phosphates", "salt", "Vízmegkötő, savanyúságot szabályozó anyag.", "Water binder, acidity regulator.", "phos"),
 ("E341", "Kalcium-foszfátok", "Calcium phosphates", "salt", "Csomósodásgátló, térfogatnövelő, kalciumforrás.", "Anti-caking agent, raising agent, calcium source.", "phos"),
 ("E343", "Magnézium-foszfátok", "Magnesium phosphates", "salt", "Csomósodásgátló, savanyúságot szabályozó anyag.", "Anti-caking agent, acidity regulator.", "phos"),
 ("E392", "Rozmaringkivonat", "Extracts of rosemary", "aox", "Rozmaringból nyert természetes antioxidáns.", "Natural antioxidant from rosemary.", None),
 ("E400", "Alginsav", "Alginic acid", "thick", "Barna algából nyert sűrítőanyag.", "Thickener from brown seaweed.", None),
 ("E401", "Nátrium-alginát", "Sodium alginate", "thick", "Barna algából nyert sűrítő- és zselésítőanyag.", "Thickener and gelling agent from brown seaweed.", None),
 ("E406", "Agar-agar", "Agar", "thick", "Vörös algából nyert zselésítőanyag.", "Gelling agent from red seaweed.", None),
 ("E407", "Karragén", "Carrageenan", "thick", "Vörös algából nyert sűrítő- és zselésítőanyag (tejtermékek, desszertek, húskészítmények).", "Thickener and gelling agent from red seaweed (dairy, desserts, meat products).", "carr"),
 ("E407A", "Feldolgozott Eucheuma-moszat", "Processed Eucheuma seaweed", "thick", "Karragénben gazdag, kevésbé tisztított algaliszt.", "Less refined, carrageenan-rich seaweed flour.", "carr"),
 ("E410", "Szentjánoskenyérmag-liszt", "Locust bean gum", "thick", "A szentjánoskenyérfa magjából nyert sűrítőanyag.", "Thickener from carob tree seeds.", None),
 ("E412", "Guargumi", "Guar gum", "thick", "A guarbab magjából nyert sűrítőanyag; a bélben erjed, puffaszthat.", "Thickener from guar beans; fermented in the gut, may cause gas.", None),
 ("E414", "Gumiarábikum (akácmézga)", "Gum arabic (acacia gum)", "thick", "Akácfafélék mézgája; sűrítő, stabilizátor.", "Acacia tree gum; thickener, stabiliser.", None),
 ("E415", "Xantángumi", "Xanthan gum", "thick", "Baktériumos erjesztéssel előállított sűrítőanyag.", "Thickener made by bacterial fermentation.", None),
 ("E418", "Gellángumi", "Gellan gum", "thick", "Baktériumos erjesztéssel előállított zselésítőanyag.", "Gelling agent made by bacterial fermentation.", None),
 ("E420", "Szorbit (szorbitol, szorbitszirup)", "Sorbitol (sorbitol syrup)", "polyol", "Cukoralkohol: édesítő, nedvesítőszer.", "Sugar alcohol: sweetener, humectant.", "poly"),
 ("E421", "Mannit (mannitol)", "Mannitol", "polyol", "Cukoralkohol: édesítő, csomósodásgátló.", "Sugar alcohol: sweetener, anti-caking agent.", "poly"),
 ("E422", "Glicerin (glicerol)", "Glycerol", "carrier", "Nedvesítőszer; jól felszívódik, nem FODMAP-poliol.", "Humectant; well absorbed, not a FODMAP polyol.", None),
 ("E425", "Konjak", "Konjac", "thick", "A konjak gumójából nyert sűrítőanyag (glükomannán).", "Thickener from konjac tuber (glucomannan).", None),
 ("E432", "Poliszorbát 20", "Polysorbate 20", "emul", "Mesterséges emulgeálószer.", "Synthetic emulsifier.", None),
 ("E433", "Poliszorbát 80", "Polysorbate 80", "emul", "Mesterséges emulgeálószer (fagylalt, szószok).", "Synthetic emulsifier (ice cream, sauces).", "emu"),
 ("E435", "Poliszorbát 60", "Polysorbate 60", "emul", "Mesterséges emulgeálószer.", "Synthetic emulsifier.", None),
 ("E440", "Pektinek", "Pectins", "thick", "Gyümölcsökből (alma, citrus) nyert zselésítőanyag.", "Gelling agent from fruit (apple, citrus).", None),
 ("E450", "Difoszfátok", "Diphosphates", "salt", "Vízmegkötő, sütőpor-összetevő, emulgeálósó.", "Water binder, baking-powder component, emulsifying salt.", "phos"),
 ("E451", "Trifoszfátok", "Triphosphates", "salt", "Vízmegkötő (húskészítmények, hal).", "Water binder (meat products, fish).", "phos"),
 ("E452", "Polifoszfátok", "Polyphosphates", "salt", "Vízmegkötő, emulgeálósó.", "Water binder, emulsifying salt.", "phos"),
 ("E460", "Cellulóz", "Cellulose", "thick", "Növényi rost; csomósodásgátló, töltőanyag (pl. reszelt sajt).", "Plant fibre; anti-caking agent, bulking agent (e.g. grated cheese).", None),
 ("E461", "Metil-cellulóz", "Methyl cellulose", "thick", "Cellulózból előállított sűrítőanyag.", "Thickener made from cellulose.", None),
 ("E464", "Hidroxipropil-metil-cellulóz", "Hydroxypropyl methyl cellulose", "thick", "Cellulózból előállított sűrítőanyag (gluténmentes pékáru, kapszulák).", "Thickener made from cellulose (gluten-free bakery, capsules).", None),
 ("E466", "Nátrium-karboxi-metil-cellulóz (CMC)", "Sodium carboxymethyl cellulose (CMC)", "thick", "Cellulózból előállított sűrítőanyag.", "Thickener made from cellulose.", "emu"),
 ("E471", "Zsírsavak mono- és digliceridjei", "Mono- and diglycerides of fatty acids", "emul", "Zsírokból előállított emulgeálószer (pékáru, margarin, fagylalt).", "Emulsifier made from fats (bakery, margarine, ice cream).", None),
 ("E472A", "Zsírsav-mono- és -digliceridek ecetsav-észterei", "Acetic acid esters of mono- and diglycerides", "emul", "Emulgeálószer.", "Emulsifier.", None),
 ("E472B", "Zsírsav-mono- és -digliceridek tejsav-észterei", "Lactic acid esters of mono- and diglycerides", "emul", "Emulgeálószer – laktózt nem tartalmaz.", "Emulsifier – contains no lactose.", None),
 ("E472C", "Zsírsav-mono- és -digliceridek citromsav-észterei", "Citric acid esters of mono- and diglycerides", "emul", "Emulgeálószer.", "Emulsifier.", None),
 ("E472E", "Zsírsav-mono- és -digliceridek mono- és diacetil-borkősav-észterei (DATEM)", "Mono- and diacetyl tartaric acid esters (DATEM)", "emul", "Lisztjavító emulgeálószer kenyerekben.", "Dough-improving emulsifier in bread.", None),
 ("E475", "Zsírsavak poliglicerin-észterei", "Polyglycerol esters of fatty acids", "emul", "Emulgeálószer (sütemények).", "Emulsifier (cakes).", None),
 ("E476", "Poliglicerin-poliricinoleát (PGPR)", "Polyglycerol polyricinoleate (PGPR)", "emul", "Emulgeálószer csokoládéban (folyékonyabbá teszi).", "Emulsifier in chocolate (makes it flow).", None),
 ("E481", "Nátrium-sztearoil-2-laktilát", "Sodium stearoyl-2-lactylate", "emul", "Lisztjavító emulgeálószer – laktózt nem tartalmaz.", "Dough-improving emulsifier – contains no lactose.", None),
 ("E491", "Szorbitán-monosztearát", "Sorbitan monostearate", "emul", "Szorbitból előállított emulgeálószer (élesztő, bevonatok); szabad szorbitot nem jelent.", "Emulsifier made from sorbitol (yeast, coatings); not free sorbitol.", None),
 ("E500", "Nátrium-karbonátok (szódabikarbóna)", "Sodium carbonates (baking soda)", "raise", "Sütőpor-összetevő, savanyúságot szabályozó anyag.", "Baking-powder component, acidity regulator.", None),
 ("E501", "Kálium-karbonátok", "Potassium carbonates", "raise", "Térfogatnövelő (mézeskalács), savanyúságot szabályozó anyag.", "Raising agent (gingerbread), acidity regulator.", None),
 ("E503", "Ammónium-karbonátok (szalalkáli)", "Ammonium carbonates", "raise", "Térfogatnövelő lapos sütemények, kekszek tésztájában.", "Raising agent in flat biscuits.", None),
 ("E504", "Magnézium-karbonátok", "Magnesium carbonates", "anti", "Csomósodásgátló, savanyúságot szabályozó anyag.", "Anti-caking agent, acidity regulator.", None),
 ("E508", "Kálium-klorid", "Potassium chloride", "salt", "Sócsökkentett termékekben a konyhasó részleges helyettesítője.", "Partial salt replacer in reduced-salt products.", None),
 ("E509", "Kalcium-klorid", "Calcium chloride", "firm", "Szilárdító anyag (konzerv zöldség, sajtgyártás).", "Firming agent (canned vegetables, cheese making).", None),
 ("E516", "Kalcium-szulfát", "Calcium sulphate", "firm", "Tofu alvasztószere, lisztkezelő szer – nem szulfit.", "Tofu coagulant, flour treatment agent – not a sulphite.", None),
 ("E524", "Nátrium-hidroxid", "Sodium hydroxide", "acid", "Lúg; pl. a perec (lúgos pékáru) felületkezelésére.", "Lye; e.g. for pretzel surfaces.", None),
 ("E551", "Szilícium-dioxid", "Silicon dioxide", "anti", "Csomósodásgátló porokban, fűszerekben.", "Anti-caking agent in powders and spices.", None),
 ("E553B", "Talkum", "Talc", "anti", "Csomósodásgátló, fényezőanyag.", "Anti-caking and glazing agent.", None),
 ("E570", "Zsírsavak", "Fatty acids", "anti", "Csomósodásgátló, fényezőanyag.", "Anti-caking and glazing agent.", None),
 ("E575", "Glükono-delta-lakton", "Glucono-delta-lactone", "acid", "Enyhe savanyító (tofu, szalámi, sütőpor).", "Mild acidulant (tofu, salami, baking powder).", None),
 ("E620", "Glutaminsav", "Glutamic acid", "enh", "Aminosav; umami ízfokozó.", "Amino acid; umami flavour enhancer.", "glu"),
 ("E621", "Nátrium-glutamát (MSG)", "Monosodium glutamate (MSG)", "enh", "A glutaminsav nátriumsója; leveskockák, chips, fűszerkeverékek.", "Sodium salt of glutamic acid; stock cubes, crisps, seasonings.", "glu"),
 ("E622", "Kálium-glutamát", "Monopotassium glutamate", "enh", "Glutamát ízfokozó.", "Glutamate flavour enhancer.", "glu"),
 ("E623", "Kalcium-diglutamát", "Calcium diglutamate", "enh", "Glutamát ízfokozó.", "Glutamate flavour enhancer.", "glu"),
 ("E624", "Monoammónium-glutamát", "Monoammonium glutamate", "enh", "Glutamát ízfokozó.", "Glutamate flavour enhancer.", "glu"),
 ("E625", "Magnézium-diglutamát", "Magnesium diglutamate", "enh", "Glutamát ízfokozó.", "Glutamate flavour enhancer.", "glu"),
 ("E627", "Dinátrium-guanilát", "Disodium guanylate", "enh", "Ízfokozó, gyakran glutamáttal együtt.", "Flavour enhancer, often used with glutamate.", None),
 ("E631", "Dinátrium-inozinát", "Disodium inosinate", "enh", "Ízfokozó, gyakran glutamáttal együtt.", "Flavour enhancer, often used with glutamate.", None),
 ("E635", "Dinátrium-5'-ribonukleotidok", "Disodium 5'-ribonucleotides", "enh", "Ízfokozó (E627 + E631 keveréke).", "Flavour enhancer (mix of E627 and E631).", None),
 ("E900", "Dimetil-polisziloxán", "Dimethyl polysiloxane", "foam", "Szilikonalapú habzásgátló (sütőolaj, italok).", "Silicone antifoaming agent (frying oil, drinks).", None),
 ("E901", "Méhviasz", "Beeswax", "glaze", "Fényezőanyag (cukorkák, gyümölcsök).", "Glazing agent (sweets, fruit).", None),
 ("E903", "Karnaubaviasz", "Carnauba wax", "glaze", "Pálmalevélből nyert fényezőanyag (drazsék).", "Glazing agent from palm leaves (coated sweets).", None),
 ("E904", "Sellak", "Shellac", "glaze", "Rovarok váladékából nyert fényezőanyag (állati eredetű).", "Glazing agent from insect secretion (animal origin).", None),
 ("E920", "L-cisztein", "L-cysteine", "flour", "Aminosav; lisztkezelő szer.", "Amino acid; flour treatment agent.", None),
 ("E938", "Argon", "Argon", "gas", "Csomagológáz.", "Packaging gas.", None),
 ("E941", "Nitrogén", "Nitrogen", "gas", "Csomagológáz (pl. chipses zacskó).", "Packaging gas (e.g. crisp bags).", None),
 ("E942", "Dinitrogén-oxid", "Nitrous oxide", "gas", "Hajtógáz (szórófejes tejszínhab).", "Propellant (spray cream).", None),
 ("E948", "Oxigén", "Oxygen", "gas", "Csomagológáz (pl. friss hús).", "Packaging gas (e.g. fresh meat).", None),
 ("E950", "Aceszulfám-K", "Acesulfame K", "sweet", "Mesterséges édesítőszer, kb. 200-szor édesebb a cukornál.", "Synthetic sweetener, about 200 times sweeter than sugar.", None),
 ("E951", "Aszpartám", "Aspartame", "sweet", "Két aminosavból (fenilalanin, aszparaginsav) álló édesítőszer.", "Sweetener made of two amino acids (phenylalanine, aspartic acid).", "asp"),
 ("E952", "Ciklaminsav és sói (ciklamát)", "Cyclamic acid and its salts (cyclamate)", "sweet", "Mesterséges édesítőszer.", "Synthetic sweetener.", None),
 ("E953", "Izomalt", "Isomalt", "polyol", "Cukoralkohol (gluko-szorbit és gluko-mannit keveréke).", "Sugar alcohol (mix of gluco-sorbitol and gluco-mannitol).", "poly"),
 ("E954", "Szacharin és sói", "Saccharin and its salts", "sweet", "A legrégebbi mesterséges édesítőszer.", "The oldest synthetic sweetener.", "sacc"),
 ("E955", "Szukralóz", "Sucralose", "sweet", "Cukorból klórozással előállított édesítőszer, kb. 600-szor édesebb.", "Sweetener made from sugar by chlorination, about 600 times sweeter.", None),
 ("E957", "Taumatin", "Thaumatin", "sweet", "Egy afrikai gyümölcsből nyert édes fehérje.", "Sweet protein from an African fruit.", None),
 ("E959", "Neoheszperidin-dihidrokalkon", "Neohesperidine DC", "sweet", "Citrusfélékből előállított édesítőszer.", "Sweetener derived from citrus.", None),
 ("E960", "Szteviol-glikozidok (stevia)", "Steviol glycosides (stevia)", "sweet", "A sztívia növény leveléből nyert édesítőszer.", "Sweetener from the leaves of the stevia plant.", None),
 ("E961", "Neotám", "Neotame", "sweet", "Az aszpartámból származtatott, rendkívül édes édesítőszer.", "Extremely sweet sweetener derived from aspartame.", None),
 ("E962", "Aszpartám-aceszulfám só", "Salt of aspartame-acesulfame", "sweet", "Aszpartám és aceszulfám vegyülete.", "A compound of aspartame and acesulfame.", "aspsalt"),
 ("E964", "Poliglicitszirup", "Polyglycitol syrup", "polyol", "Cukoralkohol-keverék (hidrogénezett keményítő-hidrolizátum).", "Sugar-alcohol mix (hydrogenated starch hydrolysate).", "poly"),
 ("E965", "Maltit (maltitszirup)", "Maltitol (maltitol syrup)", "polyol", "Cukoralkohol – cukormentes csokoládé, proteinszelet.", "Sugar alcohol – sugar-free chocolate, protein bars.", "poly"),
 ("E966", "Laktit", "Lactitol", "polyol", "Tejcukorból előállított cukoralkohol (már nem laktóz).", "Sugar alcohol made from milk sugar (no longer lactose).", "poly"),
 ("E967", "Xilit (nyírfacukor)", "Xylitol (birch sugar)", "polyol", "Cukoralkohol – rágógumi, cukorkák.", "Sugar alcohol – chewing gum, sweets.", "poly"),
 ("E968", "Eritrit", "Erythritol", "polyol", "Cukoralkohol, szinte energiamentes.", "Sugar alcohol, almost calorie-free.", "ery"),
 ("E969", "Advantám", "Advantame", "sweet", "Aszpartámból származtatott, rendkívül édes édesítőszer.", "Extremely sweet sweetener derived from aspartame.", None),
 ("E1103", "Invertáz", "Invertase", "enz", "Enzim: a cukrot glükózra és fruktózra bontja (pl. folyékony töltelékek).", "Enzyme that splits sugar into glucose and fructose (e.g. liquid fillings).", None),
 ("E1105", "Lizozim", "Lysozyme", "pres", "Tojásfehérjéből nyert enzim; sajtok tartósítója.", "Enzyme from egg white; preserves cheese.", "lyso"),
 ("E1200", "Polidextróz", "Polydextrose", "carrier", "Glükózból előállított, oldható rostként viselkedő töltőanyag; puffaszthat.", "Bulking agent made from glucose, acts as soluble fibre; may cause gas.", None),
 ("E1404", "Oxidált keményítő", "Oxidised starch", "starch", "Módosított keményítő.", "Modified starch.", None),
 ("E1410", "Monokeményítő-foszfát", "Monostarch phosphate", "starch", "Módosított keményítő.", "Modified starch.", None),
 ("E1412", "Dikeményítő-foszfát", "Distarch phosphate", "starch", "Módosított keményítő.", "Modified starch.", None),
 ("E1414", "Acetilezett dikeményítő-foszfát", "Acetylated distarch phosphate", "starch", "Módosított keményítő.", "Modified starch.", None),
 ("E1420", "Acetilezett keményítő", "Acetylated starch", "starch", "Módosított keményítő.", "Modified starch.", None),
 ("E1422", "Acetilezett dikeményítő-adipát", "Acetylated distarch adipate", "starch", "Módosított keményítő (puding, szószok).", "Modified starch (pudding, sauces).", None),
 ("E1440", "Hidroxipropil-keményítő", "Hydroxypropyl starch", "starch", "Módosított keményítő.", "Modified starch.", None),
 ("E1442", "Hidroxipropil-dikeményítő-foszfát", "Hydroxypropyl distarch phosphate", "starch", "Módosított keményítő (tejtermékek, desszertek).", "Modified starch (dairy, desserts).", None),
 ("E1450", "Keményítő-nátrium-oktenil-szukcinát", "Starch sodium octenyl succinate", "starch", "Módosított keményítő – emulgeál is.", "Modified starch – also emulsifies.", None),
 ("E1505", "Trietil-citrát", "Triethyl citrate", "carrier", "Hordozóanyag (tojásfehérjepor, aromák).", "Carrier (egg-white powder, flavourings).", None),
 ("E1518", "Glicerin-triacetát (triacetin)", "Glyceryl triacetate (triacetin)", "carrier", "Hordozóanyag aromákban, nedvesítőszer.", "Carrier for flavourings, humectant.", None),
 ("E1520", "Propilénglikol", "Propylene glycol", "carrier", "Hordozóanyag aromákban – nem FODMAP-poliol.", "Carrier for flavourings – not a FODMAP polyol.", None),
]
EINFO = {}
for k, hu, en, cl, whu, wen, rk in E:
    assert k not in EINFO, k
    c4 = CL[cl]
    if rk:
        rl, rhu, ren, rs = RK[rk]
    else:
        rl, (rhu, ren), rs = 0, R_DEF, ("S29",)
    if rk in ("notsorb", "lacfree", "lec") or not rk:
        rs = tuple(rs) or ("S29",)
    EINFO[k] = {"n": {"hu": hu, "en": en}, "cls": {"hu": c4[0], "en": c4[1]}, "d": {"hu": whu + " " + c4[2], "en": wen + " " + c4[3]},
                "risk": {"hu": rhu, "en": ren}, "rl": rl, "src": list(rs)}
    for s_ in rs: assert s_ in SOURCES, (k, s_)

# link existing additive items to EINFO keys, create items for the remaining codes
def codes_of(code, syn):
    out = set()
    for s_ in [code] + list(syn):
        m = re.match(r"^E(\d{3,4})([a-d])?(?:–(\d{3,4}|[a-d]))?$", str(s_).strip(), re.I)
        if not m: continue
        num_, let, rng = m.group(1), (m.group(2) or "").upper(), m.group(3)
        if rng and rng.isdigit():
            for k in range(int(num_), int(rng) + 1): out.add(f"E{k}")
        elif rng:
            for L_ in "ABCD"[: "abcd".index(rng.lower()) + 1]: out.add(f"E{num_}{L_}")
        else:
            out.add(f"E{num_}{let}")
    return out

covered = {}
for d in ADD:
    ks = sorted(k for k in codes_of(d.get("code", ""), d.get("syn", [])) if k in EINFO or k + "A" in EINFO)
    ks = [k if k in EINFO else k + "A" for k in ks]
    if ks:
        d["ek"] = ks
        for k in ks: covered.setdefault(k, d["id"])

HU_CLS = {"col", "pres", "aox", "enh", "sweet"}
for k, v in EINFO.items():
    if k in covered: continue
    base = k.rstrip("ABCD") if k[-1] in "ABCD" else k
    if base in covered and base != k: continue
    iid = k.lower()
    assert iid not in {x["id"] for x in FOODS + ADD}, iid
    cl = next(x[3] for x in E if x[0] == k)
    h = X("u", "hNoData", l=5) if cl in HU_CLS else X("g", "hNoRel", None, (), 4)
    if k in ("E620", "E622", "E623", "E624", "E625"):
        h = X("y", "hList", None, ("S5",), 4, hu="A SIGHI kerülendőnek tartja (nem kellően igazolt).", en="SIGHI lists it to avoid (not sufficiently proven).")
    s = X("g", "sNotPolyol", None, (), 4)
    if cl == "polyol":
        s = X("r", "sPolyol", None, ("S23", "S19"), 2, "proc")
    g = G("g", [])
    if k in ("E1200", "E412"):
        g = G("y", ["ferm"])
    syn = [k, k.replace("E", "E ", 1), v["n"]["hu"], v["n"]["en"]]
    A(iid, k[:-1] + k[-1].lower() if k[-1] in "ABCD" else k, v["n"]["hu"], v["n"]["en"], syn, h, s, X("g", "fNone", None, (), 4), g, v["cls"]["hu"], v["cls"]["en"])
    ADD[-1]["ek"] = [k]
    covered[k] = iid

# lactose for every food / additive (after the new items exist)
for d in FOODS + ADD:
    d["l"] = lacEntry(d)
unused = set(LAC) - {d["id"] for d in FOODS + ADD}
assert not unused, unused
