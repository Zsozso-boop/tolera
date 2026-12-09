/* Tolera – ingredient-list analyser (HU / EN / DE / ES / CS keywords).
   Works on the visible label text; never invents amounts. */
(function (root) {
  'use strict';
  var ORDER = { u: 0, g: 1, y: 2, o: 3, r: 4 };

  function normChar(c) {
    var n = c.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
    if (n.length !== 1) n = n.charAt(0) || ' ';
    if (/[‐-―]/.test(n)) n = '-';
    return n;
  }
  function norm(s) {
    var out = '';
    for (var i = 0; i < s.length; i++) out += normChar(s[i]);
    return out;
  }
  // effects: h histamine, s sorbitol/polyols, f fructose, g stomach; value = rating.
  // info:true → shown as a note, never changes a rating.
  var L = '(?<![a-z])', R = '(?![a-z])';
  function rx(src) { return new RegExp(src, 'g'); }
  var RULES = [
    // --- neutralisers / look-alikes first (consume text so later rules don't misfire)
    { id: 'malic', re: rx('almasav|malic acid|apfelsaure|acido malico|kyselina jablecna'), info: true, link: 'e296',
      lab: { hu: 'Almasav (E296)', en: 'Malic acid (E296)' }, why: { hu: 'Savanyúságot szabályozó anyag – nem alma, nem szorbit.', en: 'Acidity regulator – not apple, not sorbitol.' } },
    { id: 'citric', re: rx('citromsav|citric acid|citronensaure|acido citrico|kyselina citronova|citrat|citrate'), info: true, link: 'e330',
      lab: { hu: 'Citromsav / citrátok', en: 'Citric acid / citrates' }, why: { hu: 'Erjesztéssel előállított sav – nem citrusgyümölcs.', en: 'Fermentation-made acid – not citrus fruit.' } },
    { id: 'sorbate', re: rx('kalium-?szorbat|szorbinsav|szorbatok|potassium sorbate|sorbic acid|kaliumsorbat|sorbinsaure|sorbato( potasico)?|sorban draselny|e ?-?20[0-3]' + R), info: true, link: 'e202',
      lab: { hu: 'Szorbinsav / kálium-szorbát', en: 'Sorbic acid / potassium sorbate' }, why: { hu: 'Tartósítószer – NEM szorbit, a szorbitintolerancia szempontjából nem releváns.', en: 'Preservative – NOT sorbitol; irrelevant for sorbitol intolerance.' } },
    { id: 'erythorbate', re: rx('eritroaszkorbat|erythorbate|isoascorbat|e ?-?316'), info: true, link: 'e316',
      lab: { hu: 'Nátrium-eritroaszkorbát', en: 'Sodium erythorbate' }, why: { hu: 'Antioxidáns – nem eritrit.', en: 'Antioxidant – not erythritol.' } },
    { id: 'soylec', re: rx('szojalecitin|lecitinek? \\(szoja[^)]*\\)|soy(a)? lecithin|sojalecithin|lecithine \\(soja\\)|lecitina de soja|sojovy lecitin'), info: true, link: 'e322',
      lab: { hu: 'Szójalecitin', en: 'Soy lecithin' }, why: { hu: 'Emulgeálószer, nagyon kis mennyiségben.', en: 'Emulsifier, in tiny amounts.' } },
    { id: 'cocoabutter', re: rx('kakaovaj|cocoa butter|kakaobutter|manteca de cacao|kakaove maslo'), info: true,
      lab: { hu: 'Kakaóvaj', en: 'Cocoa butter' }, why: { hu: 'Zsiradék – kakaó-szárazanyagot nem tartalmaz.', en: 'A fat – contains no cocoa solids.' } },
    { id: 'caramel', re: rx('karamell|zuckerkulor|caramel|e ?-?150 ?[a-d]?' + R), info: true, link: 'e150',
      lab: { hu: 'Karamell (színezék)', en: 'Caramel (colour)' }, why: { hu: 'Színezék – fruktóz szempontból nem jelentős.', en: 'Colour – not relevant for fructose.' } },
    { id: 'gluten', re: rx('buzaglutén|buzaglut[ae]n|wheat gluten|weizenkleber|weizengluten|gluten de trigo|vitalis buza'), info: true,
      lab: { hu: 'Búzaglutén', en: 'Wheat gluten' }, why: { hu: 'Fehérje – fruktánt alig tartalmaz.', en: 'Protein – contains hardly any fructans.' } },

    // --- fructose: syrups (order matters)
    { id: 'fgsyrup', re: rx('fruktoz[- ]?glukoz[- ]?(szirup|szorp)?|fructose[- ]glucose[- ]syrup|fruktose[- ]glukose[- ]sirup|jarabe de fructosa[- ]glucosa|high[- ]fructose corn syrup|' + L + 'hfcs' + R + '|izoglukoz'),
      eff: { f: 'r' }, link: 'fruktoz_glukoz_szirup', lab: { hu: 'Fruktóz-glükóz szirup', en: 'Fructose-glucose syrup' },
      why: { hu: 'Az elnevezés szerint a fruktóz van túlsúlyban (>50%) → többletfruktóz.', en: 'The name means fructose predominates (>50%) → excess fructose.' } },
    { id: 'gfsyrup', re: rx('glukoz[- ]?fruktoz[- ]?(szirup|szorp)?|glucose[- ]fructose[- ]syrup|glucose[- ]fructose|glukose[- ]fruktose[- ]?(sirup)?|jarabe de glucosa[- ]fructosa|glukozo-fruktozovy'),
      eff: { f: 'y' }, link: 'glukoz_fruktoz_szirup', lab: { hu: 'Glükóz-fruktóz szirup', en: 'Glucose-fructose syrup' },
      why: { hu: 'Fruktóz 5–50% – a glükóz van túlsúlyban, de mennyiségtől függően terhelő.', en: 'Fructose 5–50% – glucose predominates, but can be burdensome depending on amount.' } },
    { id: 'invert', re: rx('invert ?cukor ?(szirup)?|invert sugar( syrup)?|invertzucker(sirup)?|azucar invertido|invertni cukr|mumez'),
      eff: { f: 'g' }, link: 'invertcukor', lab: { hu: 'Invertcukor', en: 'Invert sugar' }, why: { hu: 'Fruktóz és glükóz ~1:1 – kis mennyiségben általában tűrhető.', en: 'Fructose and glucose ~1:1 – usually tolerated in small amounts.' } },
    { id: 'glusyr', re: rx('glukoz ?szirup|glucose syrup|glukosesirup|jarabe de glucosa|glukozovy sirup|maltoz ?szirup|maltose syrup|keményitoszirup|kemenyitoszirup'),
      info: true, link: 'glukozszirup', lab: { hu: 'Glükózszirup', en: 'Glucose syrup' }, why: { hu: 'Legfeljebb 5% fruktóz – fruktóz szempontból kedvező.', en: 'At most 5% fructose – favourable for fructose.' } },
    // --- polyols
    { id: 'sorbitol', re: rx('szorbit(ok|ol|szirup)?|sorbitol(es|e|y)?|' + L + 'sorbit' + R + '|glucitol|' + L + 'e ?-?420(i{1,2})?' + R),
      eff: { s: 'r', f: 'y', g: 'y' }, link: 'e420', lab: { hu: 'Szorbit (E420) – hozzáadott', en: 'Sorbitol (E420) – added' },
      why: { hu: 'Hozzáadott, rosszul felszívódó poliol; a fruktóz felszívódását is ronthatja.', en: 'Added, poorly absorbed polyol; may also impair fructose absorption.' } },
    { id: 'mannitol', re: rx('mannit(ol)?|' + L + 'e ?-?421' + R), eff: { s: 'r', g: 'y' }, link: 'e421', lab: { hu: 'Mannit (E421)', en: 'Mannitol (E421)' }, why: { hu: 'Rosszul felszívódó poliol.', en: 'Poorly absorbed polyol.' } },
    { id: 'xylitol', re: rx('xilit(ol)?|xylit(ol)?|' + L + 'e ?-?967' + R), eff: { s: 'r', g: 'y' }, link: 'e967', lab: { hu: 'Xilit (E967)', en: 'Xylitol (E967)' }, why: { hu: 'Poliol – nagyobb mennyiségben puffaszt, hashajtó.', en: 'Polyol – gassy and laxative in larger amounts.' } },
    { id: 'maltitol', re: rx('maltit(ol)?(e|ok|szirup| syrup|sirup)?|' + L + 'e ?-?965' + R), eff: { s: 'r', g: 'y' }, link: 'e965', lab: { hu: 'Maltit (E965)', en: 'Maltitol (E965)' }, why: { hu: 'Rosszul felszívódó poliol (proteinszeletek, cukormentes csoki).', en: 'Poorly absorbed polyol (protein bars, sugar-free chocolate).' } },
    { id: 'isomalt', re: rx('izomalt|isomalt|' + L + 'e ?-?953' + R), eff: { s: 'r', g: 'y' }, link: 'e953', lab: { hu: 'Izomalt (E953)', en: 'Isomalt (E953)' }, why: { hu: 'Szorbit- és mannit-származékokból álló poliol.', en: 'A polyol made of sorbitol/mannitol derivatives.' } },
    { id: 'lactitol', re: rx('laktit|lactit|' + L + 'e ?-?966' + R), eff: { s: 'r', g: 'y' }, link: 'e966', lab: { hu: 'Laktit (E966)', en: 'Lactitol (E966)' }, why: { hu: 'Rosszul felszívódó poliol.', en: 'Poorly absorbed polyol.' } },
    { id: 'polyglycitol', re: rx('poliglicit|polyglycitol|hidrogenezett kemenyito-hidrolizatum|hydrogenated starch hydrolysate|' + L + 'e ?-?964' + R), eff: { s: 'r', g: 'y' }, link: 'e964', lab: { hu: 'Poliglicitszirup (E964)', en: 'Polyglycitol (E964)' }, why: { hu: 'Poliol.', en: 'Polyol.' } },
    { id: 'erythritol', re: rx('eritrit(ol)?|erythrit(ol)?|' + L + 'e ?-?968' + R), eff: { s: 'y' }, link: 'e968', lab: { hu: 'Eritrit (E968)', en: 'Erythritol (E968)' }, why: { hu: 'Nagyrészt felszívódik – jobban tűrhető, de nagy adagban hasmenést okozhat.', en: 'Largely absorbed – better tolerated, but large doses can cause diarrhoea.' } },
    { id: 'glycerol', re: rx('glicerin|glycerol|glycerin|' + L + 'e ?-?422' + R), info: true, link: 'e422', lab: { hu: 'Glicerin (E422)', en: 'Glycerol (E422)' }, why: { hu: 'Jól felszívódik – nem FODMAP-poliol.', en: 'Well absorbed – not a FODMAP polyol.' } },
    { id: 'polydextrose', re: rx('polidextroz|polydextro[sz]|' + L + 'e ?-?1200' + R), eff: { g: 'y' }, link: 'e1200', lab: { hu: 'Polidextróz', en: 'Polydextrose' }, why: { hu: 'Fermentálható rost – puffaszthat.', en: 'Fermentable fibre – may cause gas.' } },
    // --- fructans
    { id: 'inulin', re: rx('inulin|cikoria|chicor|zichorie|cikorka'), eff: { f: 'y', g: 'y' }, link: 'inulin', lab: { hu: 'Inulin / cikóriarost', en: 'Inulin / chicory fibre' }, why: { hu: 'Fruktán – gyakran panaszt okoz fruktózérzékenységben, puffaszt.', en: 'Fructan – often troublesome in fructose sensitivity; gassy.' } },
    { id: 'fos', re: rx('oligofrukto[zs]e?|oligofructose|' + L + 'fos' + R + '|fruktooligo|fructooligo|fructo-oligo'), eff: { f: 'y', g: 'y' }, link: 'fos', lab: { hu: 'Oligofruktóz / FOS', en: 'Oligofructose / FOS' }, why: { hu: 'Fruktán.', en: 'Fructan.' } },
    // --- glucose / dextrose (positive)
    { id: 'dextrose', re: rx('szolocukor|dextroz|dextros[ae]?|glukoz' + R + '|glucose' + R + '|traubenzucker|glukoza|maltodextrin|maltodextrina'), info: true, link: 'szolocukor', lab: { hu: 'Szőlőcukor / dextróz / maltodextrin', en: 'Dextrose / glucose / maltodextrin' }, why: { hu: 'Fruktózt nem tartalmaz; a glükóz segíti a fruktóz felszívódását.', en: 'No fructose; glucose helps fructose absorption.' } },
    // --- pure fructose & honey & agave
    { id: 'fructose', re: rx('fruktoz|fructos[ae]|fruktose|fruchtzucker|gyumolcscukor|levuloz|fruktoza'), eff: { f: 'r' }, link: 'fruktoz', lab: { hu: 'Fruktóz', en: 'Fructose' }, why: { hu: 'Hozzáadott szabad fruktóz.', en: 'Added free fructose.' } },
    { id: 'honey', re: rx(L + '[a-z]*mez(es|zel|et|por)?' + R + '|' + L + 'honey|honig|' + L + 'miel' + R + '|' + L + 'med' + R), eff: { f: 'r' }, link: 'mez', lab: { hu: 'Méz', en: 'Honey' }, why: { hu: 'Többletfruktózt tartalmaz.', en: 'Contains excess fructose.' } },
    { id: 'agave', re: rx('agave|agavendicksaft'), eff: { f: 'r' }, link: 'agave', lab: { hu: 'Agávé', en: 'Agave' }, why: { hu: 'Nagyon fruktózgazdag.', en: 'Very fructose-rich.' } },
    // --- fruit ingredients
    { id: 'apple', re: rx('alma ?le|almale|alma-?suritmeny|almapure|almapor|' + L + 'alma' + R + '|' + L + 'apple|apfel(?!saure)|manzana|jablk|jablecn'), eff: { f: 'r', s: 'y' }, link: 'almale', lab: { hu: 'Alma / almalé', en: 'Apple / apple juice' }, why: { hu: 'Többletfruktóz és természetes eredetű szorbit.', en: 'Excess fructose and naturally occurring sorbitol.' } },
    { id: 'pear', re: rx(L + 'korte|' + L + 'pear' + R + '|' + L + 'pears' + R + '|birne|' + L + 'pera' + R + '|hrusk'), eff: { f: 'r', s: 'r' }, link: 'korte', lab: { hu: 'Körte', en: 'Pear' }, why: { hu: 'Többletfruktóz és sok természetes szorbit.', en: 'Excess fructose and lots of natural sorbitol.' } },
    { id: 'stonefruit', re: rx('cseresznye|meggy|' + L + 'cherr|kirsch|cerez|oszibarack|' + L + 'peach|pfirsich|melocoton|broskv|szilva|' + L + 'plum|pflaume|zwetschg|' + L + 'prune|ciruel|nektarin'), eff: { s: 'r', f: 'y' }, link: 'szilva', lab: { hu: 'Csonthéjas gyümölcs (cseresznye, őszibarack, szilva)', en: 'Stone fruit (cherry, peach, plum)' }, why: { hu: 'Jelentős természetes szorbitforrás.', en: 'Significant natural sorbitol source.' } },
    { id: 'apricot', re: rx('sargabarack|kajszi|apricot|aprikose|albaricoque|merunk'), eff: { s: 'y' }, link: 'sargabarack', lab: { hu: 'Sárgabarack', en: 'Apricot' }, why: { hu: 'Kevés szorbit; aszalva több.', en: 'Some sorbitol; more when dried.' } },
    { id: 'dried', re: rx('aszalt|mazsola|' + L + 'raisins?' + R + '|sultan|rosinen|pasas|rozink|datolya|' + L + 'dates?' + R + '|dattel|datil|' + L + 'fuge|' + L + 'figs?' + R + '|feige|' + L + 'higo'), eff: { f: 'r' }, link: 'mazsola', lab: { hu: 'Aszalt gyümölcs', en: 'Dried fruit' }, why: { hu: 'Koncentrált fruktóz; a Monash szerint magas FODMAP.', en: 'Concentrated fructose; high FODMAP per Monash.' } },
    { id: 'mango', re: rx(L + 'mango'), eff: { f: 'o' }, link: 'mango', lab: { hu: 'Mangó', en: 'Mango' }, why: { hu: 'Többletfruktóz.', en: 'Excess fructose.' } },
    { id: 'grape', re: rx('szolole|szolo-?suritmeny|' + L + 'szolo' + R + '|grape(?!fruit)|traube|' + L + 'uva' + R + '|hroznov'), eff: { f: 'y' }, link: 'szolole', lab: { hu: 'Szőlő / szőlőlé', en: 'Grape / grape juice' }, why: { hu: 'Kiegyenlített, de magas fruktóz.', en: 'Balanced but high fructose.' } },
    { id: 'juice', re: rx('gyumolcsle|gyumolcs-?suritmeny|fruit juice|fruchtsaft|zumo de fruta|ovocna stava|juice concentrate'), eff: { f: 'y' }, lab: { hu: 'Gyümölcslé(-sűrítmény)', en: 'Fruit juice (concentrate)' }, why: { hu: 'A gyümölcstől függően fruktózforrás.', en: 'A fructose source, depending on the fruit.' } },
    // --- sugar (after the more specific ones)
    { id: 'sugar', re: rx('nadcukor|cukor|cukrot|' + L + 'sugar|zucker|szacharoz|saccharose|sucrose|' + L + 'azucar|' + L + 'cukr'), info: true, link: 'cukor', lab: { hu: 'Cukor (szacharóz)', en: 'Sugar (sucrose)' }, why: { hu: '1:1 glükóz–fruktóz; kis mennyiségben általában tűrhető.', en: '1:1 glucose–fructose; usually tolerated in small amounts.' } },
    // --- histamine
    { id: 'yeastex', re: rx('elesztokivonat|eleszto ?kivonat|yeast extract|hefeextrakt|extracto de levadura|kvasnicovy extrakt'), eff: { h: 'o' }, link: 'eleszto_kivonat', lab: { hu: 'Élesztőkivonat', en: 'Yeast extract' }, why: { hu: 'A SIGHI és a Balaicza-lista kerülendőnek tartja.', en: 'Listed to avoid by SIGHI and Balaicza.' } },
    { id: 'yeast', re: rx(L + 'eleszto|' + L + 'yeast|' + L + 'hefe' + R + '|levadura|' + L + 'drozd'), eff: { h: 'y' }, link: 'eleszto', lab: { hu: 'Élesztő', en: 'Yeast' }, why: { hu: 'Szakmai listák kerülendőnek tartják (sült termékben nem mértek hisztamint).', en: 'Professional lists advise avoiding it (no histamine measured in baked bread).' } },
    { id: 'glutamate', re: rx('glutamat|glutamate|' + L + 'e ?-?62[0-5]' + R), eff: { h: 'y' }, link: 'e621', lab: { hu: 'Glutamát', en: 'Glutamate' }, why: { hu: 'A SIGHI kerülendőnek tartja (nem kellően igazolt).', en: 'SIGHI lists it to avoid (not sufficiently proven).' } },
    { id: 'soysauce', re: rx('szojaszosz|soy sauce|sojasauce|salsa de soja|tamari|shoyu'), eff: { h: 'r' }, link: 'szojaszosz', lab: { hu: 'Szójaszósz', en: 'Soy sauce' }, why: { hu: 'Erjesztett szójatermék – magas, ingadozó hisztamin.', en: 'Fermented soy – high, variable histamine.' } },
    { id: 'winevin', re: rx('borecet|wine vinegar|' + L + 'weinessig|balzsamecet|balsamic|balsamico|vinagre de vino|vinny ocet'), eff: { h: 'y', g: 'y' }, link: 'borecet', lab: { hu: 'Borecet / balzsamecet', en: 'Wine vinegar / balsamic' }, why: { hu: 'Erjesztett, borból készült ecet.', en: 'Fermented, wine-based vinegar.' } },
    { id: 'vinegar', re: rx('etelecet|szeszecet|branntweinessig|spirit vinegar|alcohol vinegar|vinagre de alcohol|lihovy ocet|essig|' + L + 'ecet|vinegar|vinagre|' + L + 'ocet'), eff: { g: 'y' }, link: 'eteleszet', lab: { hu: 'Ételecet', en: 'Vinegar' }, why: { hu: 'Savas; a desztillált ecetet a SIGHI tűrhetőnek tartja.', en: 'Acidic; SIGHI rates distilled vinegar as tolerated.' } },
    { id: 'tomato', re: rx('paradicsom|tomat|jitomate|rajcat'), eff: { h: 'y', g: 'y' }, link: 'paradicsom', lab: { hu: 'Paradicsom', en: 'Tomato' }, why: { hu: 'Szakmai listák kerülendőnek tartják; feldolgozva a mért hisztamin alacsony–közepes.', en: 'Professional lists advise avoiding it; processed it measures low–moderate.' } },
    { id: 'spinach', re: rx('spenot|spinach|spinat|espinaca'), eff: { h: 'r' }, link: 'spenot', lab: { hu: 'Spenót', en: 'Spinach' }, why: { hu: 'Mérten magas hisztamin.', en: 'Measured high histamine.' } },
    { id: 'eggplant', re: rx('padlizsan|eggplant|aubergine|berenjena|lilek'), eff: { h: 'r' }, link: 'padlizsan', lab: { hu: 'Padlizsán', en: 'Eggplant' }, why: { hu: 'Mérten magas hisztamin.', en: 'Measured high histamine.' } },
    { id: 'avocado', re: rx('avokado|avocado|aguacate'), eff: { h: 'y' }, link: 'avokado', lab: { hu: 'Avokádó', en: 'Avocado' }, why: { hu: 'Ellentmondásos mérések; a SIGHI kerülendőnek tartja.', en: 'Conflicting measurements; SIGHI lists it to avoid.' } },
    { id: 'fermveg', re: rx('savanyu ?kaposzta|sauerkraut|kimchi|kovaszos|kysane zeli'), eff: { h: 'r', g: 'y' }, link: 'savanyu_kaposzta', lab: { hu: 'Erjesztett zöldség', en: 'Fermented vegetable' }, why: { hu: 'Mérten magas hisztamin.', en: 'Measured high histamine.' } },
    { id: 'agedcheese', re: rx('parmezan|parmesan|parmigiano|grana padano|cheddar|ementali|emmental|gouda|trappista|camembert|' + L + 'brie' + R + '|gorgonzola|roquefort|erlelt sajt|sajtpor|cheese powder|kasepulver|queso curado'), eff: { h: 'r', g: 'y' }, link: 'parmezan', lab: { hu: 'Érlelt sajt', en: 'Aged cheese' }, why: { hu: 'Érlelt sajtokban a hisztamin magas lehet (átlag 33 mg/kg, max. 390).', en: 'Aged cheese can be high in histamine (mean 33 mg/kg, up to 390).' } },
    { id: 'cheese', re: rx(L + 'sajt|cheese|' + L + 'kase' + R + '|' + L + 'queso|' + L + 'syr' + R), eff: { h: 'y' }, link: 'trappista', lab: { hu: 'Sajt (érettség ismeretlen)', en: 'Cheese (ripeness unknown)' }, why: { hu: 'Az érlelés mértékétől függ.', en: 'Depends on ripeness.' } },
    { id: 'curedmeat', re: rx('szalami|salami|kolbasz|chorizo|' + L + 'pick' + R + '|salchichon|klobas'), eff: { h: 'r', g: 'o' }, link: 'szalami', lab: { hu: 'Szalámi / kolbász', en: 'Salami / sausage' }, why: { hu: 'Száraz-fermentált hús – mérten magas, ingadozó hisztamin.', en: 'Dry-fermented meat – measured high, variable histamine.' } },
    { id: 'smoked', re: rx('fustolt|smoked|gerauchert|ahumado|uzen|bacon|szalonna|' + L + 'speck|prosciutto|serrano|pacolt'), eff: { h: 'y' }, link: 'erlelt_sonka', lab: { hu: 'Füstölt / pácolt hús', en: 'Smoked / cured meat' }, why: { hu: 'Szakmai listák kerülendőnek tartják.', en: 'Professional lists advise avoiding it.' } },
    { id: 'minced', re: rx('daralt hus|daralthus|hackfleisch|minced|ground (beef|pork|meat)|carne picada|mlete maso|fasirt|csevap|cevap'), eff: { h: 'y' }, link: 'daralt_hus', lab: { hu: 'Darált hús', en: 'Minced meat' }, why: { hu: 'A SIGHI kerülendőnek tartja (gyorsabb hisztaminképződés).', en: 'SIGHI lists it to avoid (faster histamine formation).' } },
    { id: 'scombroid', re: rx('tonhal|' + L + 'tuna|thunfisch|' + L + 'atun' + R + '|makrela|mackerel|makrele|szardella|anchov|sardell|anchoa|szardinia|sardine|sardina|hering|herring|halszosz|fish sauce|fischsauce'), eff: { h: 'r' }, link: 'tonhal_konzerv', lab: { hu: 'Makrélaféle / tartósított hal', en: 'Scombroid / preserved fish' }, why: { hu: 'Magas hisztaminképződési kockázat.', en: 'High risk of histamine formation.' } },
    { id: 'fish', re: rx(L + 'hal(hus|filé|file|liszt)?' + R + '|' + L + 'fish' + R + '|' + L + 'fisch|' + L + 'pescado|' + L + 'ryb'), eff: { h: 'y' }, link: 'tokehal', lab: { hu: 'Hal', en: 'Fish' }, why: { hu: 'A frissességtől függ.', en: 'Depends on freshness.' } },
    { id: 'seafood', re: rx('garnela|shrimp|prawn|' + L + 'rak' + R + '|kagylo|mussel|garnelen|' + L + 'crab|tintahal|squid|calamar|tenger gyumolcs|seafood|meeresfr'), eff: { h: 'y' }, link: 'garnela', lab: { hu: 'Tenger gyümölcsei', en: 'Seafood' }, why: { hu: 'Mérten nem kimutatható, de listák „felszabadítónak” tartják.', en: 'Not detected in measurements, but lists call it a liberator.' } },
    { id: 'alcohol', re: rx(L + 'bor' + R + '|' + L + 'bort' + R + '|' + L + 'wine' + R + '|' + L + 'wein' + R + '|' + L + 'vino' + R + '|' + L + 'sor' + R + '|' + L + 'beer|' + L + 'bier' + R + '|alkohol|alcohol|' + L + 'rum' + R + '|likor|liqueur|likör|brandy|konyak|cognac|whisk(e)?y|vodka|' + L + 'gin' + R + '|palinka|pezsgo'), eff: { h: 'r', g: 'r' }, link: 'voros_bor', lab: { hu: 'Alkohol / bor / sör', en: 'Alcohol / wine / beer' }, why: { hu: 'Erjesztett ital, az alkohol DAO-gátló lehet; irritál.', en: 'Fermented drink; alcohol may inhibit DAO; irritating.' } },
    { id: 'cocoa', re: rx('kakao|cocoa|' + L + 'cacao|csokolade|chocolate|schokolade|cokolad'), eff: { h: 'y' }, link: 'csoki_et', lab: { hu: 'Kakaó / csokoládé', en: 'Cocoa / chocolate' }, why: { hu: 'Mérten alacsony, de listák felszabadítónak tartják (nem igazolt).', en: 'Low when measured, but lists call it a liberator (unproven).' } },
    { id: 'citrus', re: rx('citrom(?!sav)|' + L + 'lemon|zitrone(?!nsaure)|' + L + 'lime' + R + '|narancs|' + L + 'orange|grapefruit|grepfrut|mandarin|' + L + 'limon' + R + '|' + L + 'naranja|pomeranc'), eff: { h: 'y', g: 'y' }, link: 'narancs', lab: { hu: 'Citrusféle', en: 'Citrus fruit' }, why: { hu: 'Mérten nem tartalmaz hisztamint, de listák felszabadítónak tartják; savas.', en: 'No histamine measured, but lists call it a liberator; acidic.' } },
    { id: 'liberfruit', re: rx(L + 'eper' + R + '|' + L + 'eper(pure|le|velo|darab)|strawberr|erdbeer|' + L + 'fresa|malna|raspberr|himbeer|frambues|' + L + 'malin|' + L + 'kivi|' + L + 'kiwi|ananasz|pineapple|' + L + 'ananas|' + L + 'banan|papaya|papaja'), eff: { h: 'y' }, link: 'eper', lab: { hu: '„Felszabadító” gyümölcs (eper, málna, kivi, ananász, banán)', en: '"Liberator" fruit (strawberry, raspberry, kiwi, pineapple, banana)' }, why: { hu: 'Szakmai listák említik; mérésekkel nem igazolt.', en: 'Named by professional lists; not confirmed by measurement.' } },
    { id: 'nutsA', re: rx(L + 'dio' + R + '|diobel|walnut|walnuss|kesu|cashew|foldimogyoro|peanut|erdnuss|arasid|cacahuete|' + L + 'mani' + R + '|makadam|macadamia'), eff: { h: 'y', g: 'y' }, link: 'dio', lab: { hu: 'Dió / földimogyoró / kesudió', en: 'Walnut / peanut / cashew' }, why: { hu: 'A SIGHI kerülendőnek tartja; zsírban gazdag.', en: 'SIGHI lists it to avoid; fat-rich.' } },
    { id: 'nutsB', re: rx(L + 'mogyoro|hazelnut|haselnuss|avellana|lisk|mandula|almond|mandel|almendra|mandl|pisztacia|pistach|pistaz'), info: true, link: 'mogyoro', lab: { hu: 'Mogyoró / mandula / pisztácia', en: 'Hazelnut / almond / pistachio' }, why: { hu: 'Mérten nem kimutatható hisztamin.', en: 'No histamine detected in measurements.' } },
    { id: 'legume', re: rx('szoja|' + L + 'soy|' + L + 'soja|' + L + 'soj[ao]v|lencse|lentil|linse|csicseri|chickpea|kichererbse|garbanzo|' + L + 'bab' + R + '|' + L + 'beans?' + R + '|bohne|frijol|lobab|fava|lupin|csillagfurt|' + L + 'hrach'), eff: { h: 'y', g: 'y' }, link: 'lencse', lab: { hu: 'Szója / hüvelyes', en: 'Soy / legume' }, why: { hu: 'Mérten nem kimutatható, de listák kerülendőnek tartják; puffaszt.', en: 'Not detected in measurements, but lists advise avoiding; gassy.' } },
    { id: 'ferm', re: rx('fermental|fermented|fermentiert|erjesztett|kovasz|sourdough|sauerteig|masa madre|kultura|culture|cultivo|tejsav ?bakteri|lactic acid bacteria|milchsaurebakter|starterkult|kvasn'), eff: { h: 'y' }, lab: { hu: 'Erjesztett összetevő / élőflóra', en: 'Fermented ingredient / live cultures' }, why: { hu: 'Erjesztett termékeket a szakmai listák kerülendőnek tartják; mért érték termékfüggő.', en: 'Professional lists advise avoiding fermented products; measured values vary.' } },
    { id: 'sourdairy', re: rx('joghurt|yogh?urt|kefir|tejfol|sour cream|buttermilk|' + L + 'iro' + R + '|sauerrahm|joghurtpor|jogurt'), eff: { h: 'y' }, link: 'joghurt', lab: { hu: 'Joghurt / kefir / tejföl', en: 'Yogurt / kefir / sour cream' }, why: { hu: 'Erjesztett tejtermék – mérten alacsony, listák szerint kerülendő.', en: 'Fermented dairy – low when measured, lists advise avoiding.' } },
    { id: 'broth', re: rx('leveskocka|husleves|bouillon|broth|bruhe|alaple|caldo|vyvar'), eff: { h: 'y' }, link: 'husleveskocka', lab: { hu: 'Leveskocka / alaplé', en: 'Stock / broth' }, why: { hu: 'A SIGHI kerülendőnek tartja.', en: 'SIGHI lists it to avoid.' } },
    { id: 'hot', re: rx('chili|chilli|csipos|eros ?paprika|cayenne|jalapeno|tabasco|habanero|erospaprika'), eff: { h: 'y', g: 'r' }, link: 'chili', lab: { hu: 'Csípős fűszer (chili)', en: 'Hot spice (chili)' }, why: { hu: 'Irritálhatja az érzékeny gyomrot; a SIGHI kerülendőnek tartja.', en: 'May irritate a sensitive stomach; SIGHI lists it to avoid.' } },
    { id: 'pepper', re: rx(L + 'bors' + R + '|' + L + 'pepper' + R + '|pfeffer|pimienta|' + L + 'pepr'), eff: { h: 'y', g: 'y' }, link: 'fekete_bors', lab: { hu: 'Bors', en: 'Pepper' }, why: { hu: 'Csípős fűszer.', en: 'Pungent spice.' } },
    { id: 'mustard', re: rx('mustar|mustard|' + L + 'senf|mostaza|horcic'), eff: { h: 'y', g: 'y' }, link: 'mustar', lab: { hu: 'Mustár', en: 'Mustard' }, why: { hu: 'A Balaicza-lista kerülendőként említi; csíp, savas.', en: 'Balaicza list mentions it to avoid; pungent, acidic.' } },
    { id: 'horseradish', re: rx('torma|horseradish|meerrettich|' + L + 'kren' + R), eff: { h: 'y', g: 'r' }, link: 'torma', lab: { hu: 'Torma', en: 'Horseradish' }, why: { hu: 'Erősen csípős.', en: 'Very pungent.' } },
    { id: 'onion', re: rx('hagyma|onion|zwiebel|cebolla|cibul|' + L + 'ajo' + R + '|garlic|knoblauch|cesnek|' + L + 'pore|' + L + 'leek|' + L + 'lauch'), eff: { f: 'y', g: 'y' }, link: 'voroshagyma', lab: { hu: 'Hagyma / fokhagyma', en: 'Onion / garlic' }, why: { hu: 'Fruktánforrás; nyersen irritáló, puffasztó.', en: 'Fructan source; irritating and gassy raw.' } },
    { id: 'wholegrain', re: rx('teljes kiorles|wholemeal|whole ?grain|whole wheat|vollkorn|integral|celozrn|' + L + 'korpa|' + L + 'bran' + R + '|kleie|psyllium|utifu'), eff: { f: 'y', g: 'y' }, link: 'teljes_kiorlesu_kenyer', lab: { hu: 'Teljes kiőrlésű gabona / korpa', en: 'Wholegrain / bran' }, why: { hu: 'Fruktán és sok oldhatatlan rost.', en: 'Fructans and lots of insoluble fibre.' } },
    { id: 'wheat', re: rx(L + 'buza|wheat|weizen|' + L + 'trigo|psenic|tonkoly|' + L + 'spelt|dinkel|' + L + 'rozs(?!asz)|' + L + 'rye' + R + '|roggen|' + L + 'zito' + R + '|' + L + 'arpa' + R + '|barley|gerste|cebada|jecm'), eff: { f: 'y' }, link: 'feher_kenyer', lab: { hu: 'Búza / rozs / árpa', en: 'Wheat / rye / barley' }, why: { hu: 'Fruktánt tartalmaz (mennyiségfüggő).', en: 'Contains fructans (amount-dependent).' } },
    { id: 'coffee', re: rx(L + 'kave|coffee|kaffee|' + L + 'cafe' + R + '|espresso|kava' + R), eff: { h: 'y', g: 'y' }, link: 'kave', lab: { hu: 'Kávé', en: 'Coffee' }, why: { hu: 'Koffein, savasság; a SIGHI kockázatosnak jelöli.', en: 'Caffeine, acidity; SIGHI marks it as risky.' } },
    { id: 'caffeine', re: rx('koffein|caffeine|cafeina|kofein|guarana|taurin'), eff: { g: 'y' }, link: 'koffein', lab: { hu: 'Koffein / élénkítők', en: 'Caffeine / stimulants' }, why: { hu: 'Ingerelheti a gyomrot.', en: 'May irritate the stomach.' } },
    { id: 'carbon', re: rx('szen-?dioxid|szensav|carbon dioxide|carbonated|kohlensaure|kohlendioxid|' + L + 'e ?-?290' + R + '|' + L + 'co2' + R + '|oxid uhlicit|sycen'), eff: { g: 'y' }, link: 'e290', lab: { hu: 'Szénsav', en: 'Carbonation' }, why: { hu: 'Puffaszthat, refluxot ronthat.', en: 'May cause bloating and worsen reflux.' } },
    { id: 'phosacid', re: rx('foszforsav|phosphoric acid|phosphorsaure|acido fosforico|kyselina fosforecna|' + L + 'e ?-?338' + R), eff: { g: 'y' }, link: 'e338', lab: { hu: 'Foszforsav', en: 'Phosphoric acid' }, why: { hu: 'Savas (kólákban).', en: 'Acidic (in colas).' } },
    { id: 'guar', re: rx('guar'), eff: { g: 'y' }, link: 'e412', lab: { hu: 'Guargumi', en: 'Guar gum' }, why: { hu: 'Fermentálható – puffaszthat.', en: 'Fermentable – may cause gas.' } },
    { id: 'fiberseed', re: rx('lenmag|linseed|flaxseed|leinsamen|' + L + 'chia|aztekzsalya'), eff: { g: 'y' }, link: 'lenmag', lab: { hu: 'Lenmag / chia', en: 'Flax / chia' }, why: { hu: 'Sok rost – hashajtó lehet.', en: 'High fibre – may be laxative.' } },
    { id: 'sweetener', re: rx('aszpartam|aspartam[e]?|aceszulfam|acesulfam[e]?|ciklamat|cyclamat|szacharin|saccharin|sacarina|szukraloz|sucralos[ae]|sukraloz|steviol|stevia|neotam|advantam'), info: true, link: 'e955', lab: { hu: 'Intenzív édesítőszer (nem poliol)', en: 'Intense sweetener (not a polyol)' }, why: { hu: 'Nem szorbit és nem fruktóz – a három kategória szempontjából semleges.', en: 'Neither sorbitol nor fructose – neutral for the three categories.' } },
    { id: 'carrageenan', re: rx('karragen|carrageen|carragenan|carragenina|karagenan|euchema'), info: true, link: 'e407', lab: { hu: 'Karragén', en: 'Carrageenan' }, why: { hu: 'Bélhatásáról nincs ellenőrzött adat az alkalmazásban.', en: 'No verified data on its gut effects in the app.' } },
    { id: 'flavour', re: rx('aroma|flavou?r|aromen|aromat'), info: true, link: 'aroma', lab: { hu: 'Aroma', en: 'Flavouring' }, why: { hu: 'Pontos összetétele nem ismert.', en: 'Exact composition is unknown.' } },
  ];
  var FATWORDS = /(olaj|oil|ol$|zsir|fat|fett|vaj$|butter|tejszin|cream|sahne|nata|kakaovaj|palm|margarin|majonez)/;


  // ---------------------------------------------------------------- lactose (separate pass, own text copy)
  var MILKW = /(?<![a-z])(tej|milk|milch|leche|mleko|lait|latte|sajt|cheese|vaj|butter|savo|whey|laktoz|lactos)/;
  var LRULES = [
    { id: 'lfree', re: rx('laktozmentes|lactose[- ]free|laktosefrei|sin lactosa|bez laktozy|bezlaktozov|sans lactose|senza lattosio'), flag: 'free',
      lab: { hu: 'Laktózmentes jelölés', en: 'Lactose-free claim' }, why: { hu: 'Laktózmentesnek jelölt termék / összetevő (jellemzően <0,1 g/100 g).', en: 'Labelled lactose-free (typically <0.1 g/100 g).' } },
    { id: 'ltrace', re: rx('nyomokban[^.;|]*|tartalmazhat[^.;|]*|may contain[^.;|]*|kann spuren[^.;|]*|spuren von[^.;|]*|puede contener[^.;|]*|muze obsahovat[^.;|]*|traces? of[^.;|]*'), needs: MILKW, info: true,
      lab: { hu: 'Nyomokban tartalmazhat tejet', en: 'May contain traces of milk' }, why: { hu: 'Keresztszennyeződés – nyomnyi mennyiség, laktózérzékenységben általában nem jelentős (tejfehérje-allergiában igen).', en: 'Cross-contamination – trace amounts, usually insignificant for lactose intolerance (but relevant for milk allergy).' } },
    { id: 'lplant', re: rx('kokusztej|kokuszkrem|coconut (milk|cream)|kokosmilch|leche de coco|(zab|szoja|rizs|mandula|kesu|mogyoro|kokusz|borso)(tej|ital)|(oat|soy|soya|rice|almond|cashew|hazelnut|pea) (milk|drink)|(hafer|soja|reis|mandel)(milch|drink)|bebida de (avena|soja|arroz|almendra)'), info: true,
      lab: { hu: 'Növényi ital / kókusztej', en: 'Plant drink / coconut milk' }, why: { hu: 'Nem tejtermék – laktózt nem tartalmaz.', en: 'Not dairy – contains no lactose.' } },
    { id: 'lneutral', silent: true, re: rx('kakaovaj|cocoa butter|kakaobutter|manteca de cacao|kakaove maslo|shea ?(butter|vaj)|sheavaj|(mogyoro|mandula|kesu|foldimogyoro)vaj|(peanut|nut|almond|cashew) butter|erdnussbutter|tejsav ?bakter[a-z]*|tejsavbakter[a-z]*|lactic acid bacteria|milchsaurebakter[a-z]*|tejsav(?![a-z])|lactic acid|milchsaure|acido lactico|kyselina mlecna|laktat|lactate|laktit|lactit|vajsav|vaj ?aroma|butter ?(flavou?r|aroma)|butteraroma|tejszin ?aroma|cream flavou?r|kakaomassza|cocoa mass') },
    { id: 'lcasein', re: rx('kazein(at)?|casein(ate)?|caseinat|kasein|caseinato'), info: true,
      lab: { hu: 'Kazein / kazeinát', en: 'Casein / caseinate' }, why: { hu: 'Tejfehérje – laktózt alig tartalmaz; tejfehérje-allergiában viszont kerülendő.', en: 'Milk protein – hardly any lactose; but to avoid in milk-protein allergy.' } },
    { id: 'lwheyprot', re: rx('tejsavo[ -]?feherje[a-z-]*|savo[ -]?feherje[a-z-]*|whey protein[a-z ]*|molken(protein|eiweiss)[a-z]*|proteina de suero|syrovatkov[a-z]* (protein|bilkovin)[a-z]*'), eff: 'y', lead: 'y',
      lab: { hu: 'Tejsavófehérje', en: 'Whey protein' }, why: { hu: 'A koncentrátum kevés laktózt tartalmazhat, az izolátum alig – a mennyiség nem ismert.', en: 'Concentrate may contain some lactose, isolate hardly any – amount unknown.' } },
    { id: 'lmilkprot', re: rx('tejfeherje[a-z-]*|milk protein[a-z ]*|milch(eiweiss|protein)[a-z]*|proteinas? de leche|mlecn[a-z]* bilkovin[a-z]*'), eff: 'y', lead: 'y',
      lab: { hu: 'Tejfehérje', en: 'Milk protein' }, why: { hu: 'Tejből nyert fehérje – kevés laktóz lehet benne; mennyiség nem ismert.', en: 'Protein from milk – may contain some lactose; amount unknown.' } },
    { id: 'llactose', re: rx('tejcukor|laktoz(t|zal)?|lactos[ae]|milchzucker|laktoza|lattosio'), eff: 'o', lead: 'r', link: 'laktoz',
      lab: { hu: 'Laktóz (tejcukor) – hozzáadott', en: 'Lactose (milk sugar) – added' }, why: { hu: 'Közvetlenül hozzáadott laktóz.', en: 'Lactose added directly.' } },
    { id: 'lpowder', re: rx('(sovany |teljes |zsirszegeny |zsiros )?tej ?por|(skimmed |whole |full cream )?milk powder|milk solids|(mager|voll)?milchpulver|leche (desnatada )?en polvo|susene mleko|mleko v prasku|tej-?szarazanyag|tejtermek-?szarazanyag|edesitett suritett tej|sovany tejtermek ?por'), eff: 'o', lead: 'r', link: 'tejpor',
      lab: { hu: 'Tejpor', en: 'Milk powder' }, why: { hu: 'Koncentrált laktózforrás (sovány tejpor ~51 g/100 g).', en: 'Concentrated lactose source (skimmed milk powder ~51 g/100 g).' } },
    { id: 'lwhey', re: rx('tejsavo ?por|tejsavo|savo ?por|' + L + 'savo' + R + '|whey( powder)?|molke(npulver|nerzeugnis)?|suero (lacteo|de leche)|syrovatk[a-z]*'), eff: 'o', lead: 'r', link: 'savo',
      lab: { hu: 'Tejsavó (por)', en: 'Whey (powder)' }, why: { hu: 'A savópor nagyrészt laktózból áll.', en: 'Whey powder is mostly lactose.' } },
    { id: 'lcond', re: rx('suritett tej|condensed milk|evaporated milk|kondensmilch|leche condensada|kondenzovan[a-z]* mlek[a-z]*'), eff: 'o', lead: 'r',
      lab: { hu: 'Sűrített tej', en: 'Condensed milk' }, why: { hu: 'Bepárolt tej – laktózban koncentrált (9–13 g/100 g).', en: 'Evaporated milk – concentrated lactose (9–13 g/100 g).' } },
    { id: 'lice', re: rx('fagylalt|jegkrem|ice cream|speiseeis|helado'), eff: 'o', lead: 'r', link: 'fagylalt',
      lab: { hu: 'Fagylalt / jégkrém', en: 'Ice cream' }, why: { hu: '6–8 g laktóz / 100 g.', en: '6–8 g lactose / 100 g.' } },
    { id: 'lmilkchoc', re: rx('tejcsokolade|milk chocolate|(voll)?milchschokolade|chocolate con leche|mlecn[a-z]* cokolad[a-z]*|feher ?csokolade|white chocolate|weisse schokolade'), eff: 'y', lead: 'o', link: 'csoki_tej',
      lab: { hu: 'Tej- vagy fehér csokoládé', en: 'Milk or white chocolate' }, why: { hu: 'Tejport tartalmaz (tejcsokoládé ~6,5–13 g laktóz / 100 g).', en: 'Contains milk powder (milk chocolate ~6.5–13 g lactose / 100 g).' } },
    { id: 'lsour', re: rx('joghurt[a-z]*|yogh?urt[a-z]*|jogurt[a-z]*|kefir|tejfol[a-z]*|sour cream|sauerrahm|creme fraiche|' + L + 'iro' + R + '|buttermilk|buttermilch|suero de mantequilla|podmasli|aludttej|sour milk|dickmilch|skyr'), eff: 'y', lead: 'o', link: 'joghurt',
      lab: { hu: 'Joghurt / kefir / tejföl / író', en: 'Yogurt / kefir / sour cream / buttermilk' }, why: { hu: 'Savanyított tejtermék – 2,6–4,5 g laktóz / 100 g.', en: 'Fermented dairy – 2.6–4.5 g lactose / 100 g.' } },
    { id: 'lfresh', re: rx('(mozzarella|ricotta|mascarpone|cottage|krem ?sajt|cream cheese|frischkase|queso fresco|' + L + 'feta|omlesztett ?sajt|processed cheese|schmelzkase|' + L + 'turo' + R + '|' + L + 'quark|topfen|tvaroh)( ?sajt[a-z]*| cheese| ?kase)?'), eff: 'y', lead: 'o', link: 'turo',
      lab: { hu: 'Friss / ömlesztett sajt, túró', en: 'Fresh / processed cheese, quark' }, why: { hu: 'Friss sajtokban 0,7–3,5, ömlesztett sajtban 6–8 g laktóz / 100 g.', en: 'Fresh cheeses 0.7–3.5, processed cheese 6–8 g lactose / 100 g.' } },
    { id: 'laged', re: rx('(parmezan|parmesan|parmigiano|grana padano|pecorino|cheddar|ementali|emmental|gouda|edami?|trappista|gruyere|' + L + 'tilsit|camembert|' + L + 'brie' + R + '|gorgonzola|roquefort|kemeny ?sajt|hard cheese|hartkase|erlelt sajt|queso curado)( ?sajt[a-z]*| cheese| ?kase)?'), eff: 'g', lead: 'g', link: 'parmezan',
      lab: { hu: 'Érlelt / kemény sajt', en: 'Aged / hard cheese' }, why: { hu: 'Érlelés közben a laktóz lebomlik: <0,1 g/100 g.', en: 'Lactose breaks down during ripening: <0.1 g/100 g.' } },
    { id: 'lcream', re: rx('tejszin[a-z]*|' + L + 'cream' + R + '|sahne|' + L + 'rahm' + R + '|' + L + 'nata' + R + '|' + L + 'smetan[a-z]*'), eff: 'y', lead: 'o', link: 'tejszin',
      lab: { hu: 'Tejszín', en: 'Cream' }, why: { hu: '3,3–3,9 g laktóz / 100 g.', en: '3.3–3.9 g lactose / 100 g.' } },
    { id: 'lbutter', re: rx('vajzsir|butterfat|butter ?oil|milk ?fat|tejzsir|butterreinfett|butterschmalz|' + L + 'ghee|anhydrous milk fat|' + L + 'vaj(?!sav)[a-z]*|' + L + 'butter' + R + '|' + L + 'beurre|mantequilla|' + L + 'maslo' + R), eff: 'g', lead: 'g', link: 'vaj',
      lab: { hu: 'Vaj / tejzsír', en: 'Butter / milk fat' }, why: { hu: 'Kevés laktóz (vaj 0,5–1,1 g/100 g; vajzsír gyakorlatilag mentes).', en: 'Little lactose (butter 0.5–1.1 g/100 g; butter oil practically none).' } },
    { id: 'lcheese', re: rx(L + 'sajt[a-z]*|cheese|' + L + 'kase' + R + '|' + L + 'queso|' + L + 'syr' + R), eff: 'y', lead: 'o', link: 'trappista',
      lab: { hu: 'Sajt (fajta ismeretlen)', en: 'Cheese (type unknown)' }, why: { hu: 'Érlelt sajtban <0,1, friss/ömlesztett sajtban akár 6–8 g laktóz / 100 g.', en: 'Aged cheese <0.1, fresh/processed cheese up to 6–8 g lactose / 100 g.' } },
    { id: 'lmilk', re: rx(L + 'tej(et|bol|es|ben|eredetu|termek[a-z]*)?' + R + '|' + L + '(teljes|sovany|felzsiros|pasztorozott|uht) tej|' + L + 'milks?' + R + '|milch|' + L + 'leche' + R + '|' + L + 'mlek[oa]' + R + '|' + L + 'lait' + R + '|' + L + 'latte' + R), eff: 'y', lead: 'r', link: 'tej',
      lab: { hu: 'Tej / tejtermék', en: 'Milk / dairy' }, why: { hu: 'A tej 4,7–4,9 g laktózt tartalmaz 100 g-onként; a termékben lévő mennyiség nem ismert.', en: 'Milk contains 4.7–4.9 g lactose per 100 g; the amount in the product is unknown.' } }
  ];
  function lactosePass(n, res) {
    var work = n, free = null, cat = res.cats.l;
    var depth = [], firstEnd = n.length;
    (function () { var d = 0; for (var i = 0; i < n.length; i++) { var ch = n[i]; if (ch === '(' || ch === '[') d++; else if ((ch === ')' || ch === ']') && d) d--; else if (!d && firstEnd === n.length && (ch === ',' || ch === ';' || ch === '|' || ch === '.')) firstEnd = i; depth.push(d); } })();
    // skip a leading "Összetevők:" / "Ingredients:" label
    var lbl = /^\s*(osszetevok|ingredients|zutaten|ingredientes|slozeni)\s*:/.exec(n); var startAt = lbl ? lbl[0].length : 0;
    LRULES.forEach(function (rule) {
      rule.re.lastIndex = 0;
      var m, spans = [];
      while ((m = rule.re.exec(work)) !== null) { if (!m[0].length) { rule.re.lastIndex++; continue; } spans.push([m.index, m.index + m[0].length, m[0]]); }
      spans.forEach(function (sp) {
        work = work.slice(0, sp[0]) + ' '.repeat(sp[1] - sp[0]) + work.slice(sp[1]);
        if (rule.silent) return;
        if (rule.needs && !rule.needs.test(sp[2])) return;
        if (rule.flag === 'free') { free = rule; }
        var r = rule.eff ? (sp[0] >= startAt && sp[0] < firstEnd && !depth[sp[0]] && rule.lead ? rule.lead : rule.eff) : null;
        var eff = r ? { l: r } : {};
        res.hits.push({ rule: rule.id, start: sp[0], end: sp[1], text: res._src.slice(sp[0], sp[1]), lab: rule.lab, why: rule.why, link: rule.link || null, info: !r, eff: eff });
        if (!r) { if (!res.infos.some(function (x) { return x.rule === rule.id; })) res.infos.push(res.hits[res.hits.length - 1]); return; }
        if (cat.why.some(function (w) { return w.id === rule.id && ORDER[w.r] >= ORDER[r]; })) return;
        cat.r = cat.r ? worse(cat.r, r) : r;
        cat.why.push({ id: rule.id, r: r, lab: rule.lab, why: rule.why, link: rule.link || null });
      });
    });
    if (free) {
      cat.r = 'g';
      cat.why.unshift({ r: 'g', lab: free.lab, why: free.why });
    }
  }

  // ---------------------------------------------------------------- additives named in words (→ E number)
  var ENAMES = [
    ['tartrazin', 'E102'], ['kinolinsarga|quinoline yellow|chinolingelb', 'E104'], ['sunset yellow|narancssarga s' + R + '|gelborange', 'E110'],
    ['azorubin|carmoisin', 'E122'], ['neukokcin|ponceau 4r|cochenillerot', 'E124'], ['allura ?(red|voros)|alluravoros|allurarot', 'E129'],
    ['karminsav|' + L + 'karmin' + R + '|carmine|cochineal|karmin(?=[ ,.;)])', 'E120'], ['brillantkek|brilliant blue|brillantblau', 'E133'], ['patentkek|patent blue|patentblau', 'E131'],
    ['titan-?dioxid|titanium dioxide|titandioxid', 'E171'], ['kurkumin|curcumin', 'E100'], ['beta-?karotin|beta-?carotene?|beta-?carotin', 'E160A'],
    ['paprika-?kivonat|paprikaextrakt|paprika extract|kapszantin|capsanthin', 'E160C'], ['annatto|bixin', 'E160B'], ['ceklavoros|beetroot red|betanin', 'E162'],
    ['benzoesav|benzoic acid|benzoesaure', 'E210'], ['natrium-?benzoat|sodium benzoate|natriumbenzoat', 'E211'], ['kalium-?benzoat|potassium benzoate', 'E212'],
    ['szorbinsav|sorbic acid|sorbinsaure', 'E200'], ['kalium-?szorbat|potassium sorbate|kaliumsorbat', 'E202'],
    ['ken-?dioxid|sulph?fur dioxide|schwefeldioxid', 'E220'], ['natrium-?metabiszulfit|sodium metabisulph?fite|natriummetabisulfit|natriumdisulfit', 'E223'],
    ['kalium-?metabiszulfit|potassium metabisulph?fite|kaliummetabisulfit|kaliumdisulfit', 'E224'], ['szulfit[a-z]*|sulph?fites?' + R + '|sulfit[a-z]*', 'E220'],
    ['natrium-?nitrit|sodium nitrite|natriumnitrit|pacso|nitritpokelsalz|nitrite curing salt', 'E250'], ['kalium-?nitrit|potassium nitrite', 'E249'],
    ['natrium-?nitrat|sodium nitrate', 'E251'], ['kalium-?nitrat|potassium nitrate|kaliumnitrat', 'E252'],
    ['foszforsav|phosphoric acid|phosphorsaure', 'E338'], ['natrium-?foszfat[a-z]*|sodium phosphates?|natriumphosphat[a-z]*', 'E339'], ['kalium-?foszfat[a-z]*|potassium phosphates?|kaliumphosphat[a-z]*', 'E340'],
    ['kalcium-?foszfat[a-z]*|calcium phosphates?|calciumphosphat[a-z]*', 'E341'], ['difoszfat[a-z]*|diphosphates?|pyrophosphat[a-z]*|pirofoszfat[a-z]*', 'E450'],
    ['trifoszfat[a-z]*|triphosphates?', 'E451'], ['polifoszfat[a-z]*|polyphosphat[a-z]*', 'E452'],
    ['aszpartam|aspartam', 'E951'], ['aceszulfam|acesulfam', 'E950'], ['szukraloz|sukraloz|sucralos', 'E955'], ['szacharin|saccharin|sacarina', 'E954'],
    ['ciklamat|cyclamat|ciclamato', 'E952'], ['steviol|' + L + 'stevia', 'E960'], ['neotam', 'E961'],
    ['karragen|carrageen|carragenan|carragenina|karagenan', 'E407'], ['karboxi-?metil-?cellulo[a-z]*|carboxymethyl ?cellulose|carboxymethylcellulose|cellulose gum', 'E466'],
    ['poliszorbat ?80|polysorbate ?80|polysorbat ?80', 'E433'], ['poliszorbat|polysorbat', 'E432'],
    ['natrium-?glutamat|monosodium glutamate|mononatriumglutamat|' + L + 'msg' + R, 'E621'], ['glutaminsav|glutamic acid', 'E620'], ['kalium-?glutamat', 'E622'],
    ['inozinat|inosinate', 'E631'], ['guanilat|guanylate', 'E627'], ['ribonukleotid|ribonucleotide', 'E635'],
    ['butil-?hidroxi-?anizol|butylated hydroxyanisole|butylhydroxyanisol|' + L + 'bha' + R, 'E320'], ['butil-?hidroxi-?toluol|butylated hydroxytoluene|butylhydroxytoluol|' + L + 'bht' + R, 'E321'],
    ['szorbit(?!an)|sorbitol|' + L + 'sorbit' + R, 'E420'], ['mannit', 'E421'], ['izomalt|isomalt', 'E953'], ['maltit', 'E965'], ['laktit|lactit', 'E966'], ['xilit|xylit', 'E967'], ['eritrit|erythrit', 'E968'],
    ['lecitin|lecithin', 'E322'], ['mono- ?(es|and|und) diglicerid[a-z]*|mono- ?(es|and|und) diglycerid[a-z]*', 'E471'], ['guar', 'E412'], ['xantan|xanthan', 'E415'],
    ['szentjanoskenyer|locust bean|carob gum|johannisbrotkernmehl', 'E410'], ['pektin|pectin', 'E440'], ['gumiarabikum|gum arabic|acacia gum|gummi arabicum', 'E414'], ['agar-?agar', 'E406'],
    ['citromsav|citric acid|citronensaure', 'E330'], ['aszkorbinsav|ascorbic acid|ascorbinsaure', 'E300'], ['tejsav(?![a-z]|-?bakt| bakt)|lactic acid(?! bact)|milchsaure(?!bakt)', 'E270'],
    ['ecetsav|acetic acid|essigsaure', 'E260'], ['almasav|malic acid|apfelsaure', 'E296'], ['szen-?dioxid|carbon dioxide|kohlendioxid', 'E290'],
    ['szodabikarbona|natrium-?hidrogen-?karbonat|sodium (bi)?carbonate|natriumhydrogencarbonat|natrium-?karbonat', 'E500'], ['ammonium-?(hidrogen-?)?karbonat|ammonium (bi)?carbonate|ammoniumhydrogencarbonat|szalalkali', 'E503'],
    ['propilenglikol|propylene glycol|propylenglykol', 'E1520'], ['polidextroz|polydextros', 'E1200'], ['kalcium-?propionat|calcium propionate|calciumpropionat', 'E282'],
    ['natamicin|natamycin', 'E235'], ['nizin|nisin', 'E234'], ['karnaubaviasz|carnauba', 'E903'], ['mehviasz|beeswax|bienenwachs', 'E901'], ['sellak|shellac|schellack', 'E904'],
    ['szilicium-?dioxid|silicon dioxide|siliciumdioxid', 'E551'], ['tokoferol|tocopherol', 'E306'], ['rozmaring-?kivonat|rosemary extract|rosmarinextrakt', 'E392']
  ].map(function (x) { return [new RegExp(x[0], 'g'), x[1]]; });

  // E-number detector (links to the additive database)
  var ERE = /(?<![a-z0-9])e ?-?(\d{3,4})(?: ?([a-d]|i{1,3}))?(?![0-9])/g;

  function worse(a, b) { return ORDER[b] > ORDER[a] ? b : a; }

  function analyse(text, opts) {
    opts = opts || {};
    var lang = opts.lang || 'hu';
    var src = (text || '').trim();
    var res = { hits: [], infos: [], ecodes: [], cats: {}, partial: !!opts.partial, empty: !src };
    var cats = ['h', 's', 'f', 'l', 'g'];
    cats.forEach(function (c) { res.cats[c] = { r: null, why: [] }; });
    if (!src) {
      cats.forEach(function (c) { res.cats[c] = { r: 'u', why: [{ hu: 'Nincs összetevőlista – nem adható minősítés.', en: 'No ingredient list – no rating possible.' }] }; });
      return res;
    }
    var n = norm(src);
    var work = n;
    Object.defineProperty(res, '_src', { value: src, enumerable: false });
    RULES.forEach(function (rule) {
      rule.re.lastIndex = 0;
      var m, spans = [];
      while ((m = rule.re.exec(work)) !== null) {
        if (m[0].length === 0) { rule.re.lastIndex++; continue; }
        spans.push([m.index, m.index + m[0].length]);
      }
      if (!spans.length) return;
      spans.forEach(function (sp) {
        work = work.slice(0, sp[0]) + ' '.repeat(sp[1] - sp[0]) + work.slice(sp[1]);
        var hit = { rule: rule.id, start: sp[0], end: sp[1], text: src.slice(sp[0], sp[1]), lab: rule.lab, why: rule.why, link: rule.link || null, info: !!rule.info, eff: rule.eff || {} };
        res.hits.push(hit);
      });
      var first = res.hits.filter(function (h) { return h.rule === rule.id; })[0];
      if (rule.info) { res.infos.push(first); return; }
      Object.keys(rule.eff).forEach(function (c) {
        var cat = res.cats[c];
        cat.r = cat.r ? worse(cat.r, rule.eff[c]) : rule.eff[c];
        cat.why.push({ r: rule.eff[c], lab: rule.lab, why: rule.why, link: rule.link || null });
      });
    });
    // E-numbers
    var m2; ERE.lastIndex = 0;
    var seen = {};
    while ((m2 = ERE.exec(n)) !== null) {
      var code = 'E' + m2[1] + (m2[2] || '');
      if (!seen[code]) { seen[code] = 1; res.ecodes.push({ code: code, base: 'E' + m2[1], start: m2.index, end: m2.index + m2[0].length }); }
    }
    var seenBase = {}; res.ecodes.forEach(function (e) { seenBase[e.base] = 1; seenBase[e.code] = 1; });
    ENAMES.forEach(function (en) {
      en[0].lastIndex = 0; var mm = en[0].exec(n);
      if (mm && !seenBase[en[1]] && !seenBase[en[1].replace(/[A-Z]$/, '')]) { seenBase[en[1]] = 1; res.ecodes.push({ code: en[1], base: en[1].replace(/[A-Z]$/, ''), start: mm.index, end: mm.index + mm[0].length, byName: true }); }
    });
    lactosePass(n, res);
    // stomach from nutrition / ingredient order
    var fat = opts.fat;
    if (typeof fat === 'number' && !isNaN(fat)) {
      var gr = fat >= 20 ? 'r' : (fat >= 15 ? 'o' : (fat >= 10 ? 'y' : null));
      if (gr) {
        var gc = res.cats.g;
        gc.r = gc.r ? worse(gc.r, gr) : gr;
        gc.why.push({ r: gr, lab: { hu: 'Zsírtartalom ' + String(fat).replace('.', ',') + ' g/100 g', en: 'Fat ' + fat + ' g/100 g' }, why: { hu: fat >= 20 ? 'Magas zsírtartalom – lassítja a gyomorürülést, megterhelő.' : (fat >= 15 ? 'Jelentős zsírtartalom.' : 'Közepes zsírtartalom.'), en: fat >= 20 ? 'High fat – slows gastric emptying, burdensome.' : fat >= 15 ? 'Substantial fat.' : 'Moderate fat.' } });
      }
    } else {
      var items = n.split(/[,;(]/).slice(0, 2);
      if (items.some(function (it) { return FATWORDS.test(it.trim().split(/\s+/).slice(-1)[0] || '') || /olaj|oil|zsir|fett|vaj |butter|tejszin|cream|kakaovaj/.test(it); })) {
        var gc2 = res.cats.g;
        gc2.r = gc2.r ? worse(gc2.r, 'y') : 'y';
        gc2.why.push({ r: 'y', lab: { hu: 'Zsiradék az első összetevők között', en: 'Fat among the first ingredients' }, why: { hu: 'Az összetevők sorrendje alapján zsírban gazdag lehet (tápérték nem ismert).', en: 'Ingredient order suggests it may be fat-rich (nutrition unknown).' } });
      }
    }
    if (typeof opts.sugars === 'number' && opts.sugars >= 20) {
      var gs = res.cats.g; gs.r = gs.r ? worse(gs.r, 'y') : 'y';
      gs.why.push({ r: 'y', lab: { hu: 'Cukortartalom ' + opts.sugars + ' g/100 g', en: 'Sugars ' + opts.sugars + ' g/100 g' }, why: { hu: 'Magas cukortartalom.', en: 'High sugar content.' } });
    }
    // defaults
    cats.forEach(function (c) {
      var cat = res.cats[c];
      if (!cat.r) {
        if (res.partial) {
          cat.r = 'u';
          cat.why.push({ r: 'u', lab: { hu: 'Hiányos összetevőlista', en: 'Incomplete ingredient list' }, why: { hu: 'Nem adunk zöld minősítést, mert az összetevőlista nem teljes.', en: 'No green rating because the ingredient list is incomplete.' } });
        } else {
          cat.r = 'g';
          cat.why.push(c === 'l' ? { r: 'g', lab: { hu: 'Nem találtunk tejeredetű összetevőt', en: 'No dairy ingredient found' }, why: { hu: 'Csak a felsorolt összetevők alapján (tej, tejpor, savó, laktóz, tejszín, sajt, joghurt stb. nincs a listán).', en: 'Based on the listed ingredients only (no milk, milk powder, whey, lactose, cream, cheese, yogurt etc. listed).' } } : { r: 'g', lab: { hu: 'Nem találtunk ismert problémás összetevőt', en: 'No known problem ingredient found' }, why: { hu: 'Csak a felsorolt összetevők alapján; a mennyiségeket a címke általában nem adja meg.', en: 'Based on the listed ingredients only; labels usually do not give amounts.' } });
        }
      } else if (res.partial && cat.r === 'g') {
        cat.r = 'u';
      }
    });
    return res;
  }

  var api = { analyse: analyse, norm: norm, RULES: RULES, ORDER: ORDER };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.ToleraAnalyser = api;
})(this);
