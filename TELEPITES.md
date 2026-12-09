# Tolera – telepítés iPhone-ra és Androidra

A Tolera egy **telepíthető webalkalmazás (PWA)**. Egyszer kell feltölteni egy ingyenes tárhelyre, utána a telefonon ikonként indul, számítógép nélkül.

## Miért PWA, és miért nem React Native / Expo?

- **iPhone-on App Store és fejlesztői fiók nélkül telepíthető** (Safari → Főképernyőhöz adás). Egy React Native/Expo alkalmazáshoz iPhone-on Apple fejlesztői fiók (évi díj) vagy az Expo Go alkalmazás kellene.
- **Frissítés:** az új fájlokat feltöltöd, a telefon a következő megnyitáskor magától frissít.
- **Kamera, vonalkód, szövegfelismerés, offline működés** böngészőben is elérhető.
- Egy kódbázis iPhone-ra, Androidra és számítógépre.

## 1. Feltöltés – Netlify Drop (ingyenes, a legegyszerűbb)

1. Csomagold ki a `Tolera-telefonos-alkalmazas.zip` fájlt egy számítógépen.
2. Nyisd meg: **https://app.netlify.com/drop**
3. Húzd rá a kicsomagolt `tolera` mappát (az `index.html` a mappa tetején legyen).
4. Kapsz egy címet, pl. `https://valami-nev-123.netlify.app`.
5. **Fontos:** regisztrálj ingyenesen és „claim”-eld (tartsd meg) az oldalt, különben a fiók nélküli feltöltés egy idő után törlődik.

Alternatíva: GitHub Pages vagy Cloudflare Pages (szintén ingyenes, statikus oldal – ugyanezeket a fájlokat kell feltölteni).

## 2. Telepítés iPhone-ra

1. Nyisd meg a kapott címet **Safariban** (más böngészőben nem minden funkció működik).
2. Koppints a **Megosztás** gombra (négyzet felfelé mutató nyíllal).
3. Válaszd: **„Főképernyőhöz adás”** → Hozzáadás.
4. Indítsd a főképernyőn lévő **Tolera** ikonról.
5. Az első indításkor **legyen internet**: ekkor tölti le a helyi adatbázist offline használatra.
6. A kamerát az első vonalkódolvasásnál engedélyezni kell.
7. A szövegfelismerő (OCR) az első használatkor kb. 10 MB-ot tölt le (magyar + angol nyelv), utána internet nélkül is működik.

## 3. Telepítés Androidra

Chrome-ban nyisd meg a címet → menü (⋮) → **„Alkalmazás telepítése”** vagy **„Hozzáadás a kezdőképernyőhöz”**.

## Mi működik internettel és mi nélküle?

| Funkció | Internettel | Internet nélkül |
|---|---|---|
| Ellenőrzött élelmiszer- és adalékanyag-adatbázis (330 tétel, forrásokkal) | ✓ | ✓ |
| Összetevőlista-elemzés (bemásolt szöveg) | ✓ | ✓ |
| Kedvencek, tiltólista, biztonságos lista, tányér | ✓ | ✓ |
| Online termékkeresés (Open Food Facts, több millió termék) | ✓ | – |
| Vonalkódos keresés | ✓ | csak korábban megnézett termékeknél |
| Korábban megnézett online termékek (max. 400) | ✓ | ✓ |
| Szövegfelismerés fotóról (OCR) | ✓ | ✓ az első letöltés után |
| Listák szinkronizálása más eszközre | csak a Claude-on belüli változatban | – |

## Az adatok megbízhatósága

- Az **Open Food Facts** közösségi adatbázis: a termékek összetevőlistáját adja, nem mért hisztamin-, szorbit- vagy fruktózértéket. Ezért az ezekből számolt értékelés **4. szintű (korlátozott bizonyíték)**, és soha nem írja felül az ellenőrzött, forrásolt adatokat.
- Ha egy terméknél nincs összetevőlista, az alkalmazás **nem ad zöld jelzést**, hanem „nincs adat”-ot mutat.
- A magyarországi termékek lefedettsége nem teljes. Ha egy termék hiányzik, fotózd le az összetevőket a **Címke** fülön, és mentsd saját termékként.
- Open Food Facts korlát: **percenként 10 keresés**, ezt az alkalmazás figyeli.

## Opcionális: USDA FoodData Central

Az USDA adatbázis ingyenes, de **API-kulcs** kell hozzá, ami nem kerülhet a telefonos kódba. Ha szeretnéd:

1. Kérj ingyenes kulcsot: https://fdc.nal.usda.gov/api-key-signup
2. Hozz létre egy ingyenes **Cloudflare Worker**-t, és másold bele a `usda-proxy/worker.js` tartalmát.
3. A Worker beállításainál add hozzá titkos változóként: `FDC_API_KEY` = a kulcsod.
4. Az alkalmazásban: **Beállítások → USDA proxy címe** → a Worker címe (pl. `https://tolera-usda.valami.workers.dev`).

Ezután az élelmiszerek adatlapján megjelenik az „USDA tápanyagadatok lekérése” gomb (fruktóz, glükóz, szacharóz, cukor, rost, zsír). Ezek is csak tájékoztató, 2. szintű adatok, és nem írják felül az ellenőrzött értékeket.

## Frissítés

Ha új verziót kapsz, húzd rá az új mappát a Netlify-oldalad „Deploys” lapjára. A telefonon a következő megnyitáskor (internettel) frissül.

## Az ellenőrzött adatbázis bővítése

A `forras/build_data.py` állítja elő a `data.json` fájlt. Új élelmiszert csak forrással, bizonyossági szinttel együtt érdemes felvenni. Ahol nincs megbízható szám, az érték maradjon üres – az alkalmazás ilyenkor a „Nincs megbízhatóan meghatározott adat” szöveget mutatja.

*Az alkalmazás tájékoztató jellegű, nem orvosi eszköz, és nem diagnosztizál.*
