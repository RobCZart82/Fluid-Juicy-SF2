# Felhasználói kézikönyv

Fluid Juicy SF2 | Magyar | 1.0.0

## Kezdés előtt

A VST3 bővítmény és az önálló alkalmazás ugyanazt a hangmotort használja. Az első megszólaláshoz szükséged lesz egy saját SF2 vagy SF3 hangbankra. Telepítés előtt zárd be a hangprogramokat.

### Letöltés és bizalom

Kizárólag a github.com/RobCZart82/Fluid-Juicy-SF2 Releases oldaláról vagy a fejlesztő által hivatkozott tesztcsomagból tölts le. Apple Siliconhoz arm64, Intel Machez x86_64, Windowshoz x64 változat kell. A telepítők tartalma VST3 és standalone. SoundFont nincs mellékelve. A megfelelő forráscsomagot és licencanyagokat is őrizd meg.

### Miért jelenik meg figyelmeztetés?

A telepítőknek nincs ellenőrzött kiadói aláírásuk. A macOS programok helyi, ad-hoc aláírása nem igazolja a fejlesztő személyét; Apple-notarizáció nincs. A Windows programok aláíratlanok. Az ellenőrzőösszeg a közzétett értékhez képest észleli az eltérést, de nem bizonyítja a letöltés biztonságosságát.

### Váltás a 3.1.1 előzetesről

Mentsd el a projektek másolatát, majd zárd be a zenei alkalmazásokat. Az új verziószám alacsonyabb. Windows alatt távolítsd el a régi előzetest. Macen helyezd át a régi alkalmazást és a VST3 példányokat a telepítési és keresési mappákon kívülre. Őrizd meg a hangbankokat. A váltást először a projekt másolatával teszteld.

## macOS: a telepítő engedélyezése

1. Zárd be a REAPER-t és más hangprogramokat. Nyisd meg a letöltött PKG-t.
2. Ha a macOS az ellenőrizetlen fejlesztő miatt blokkolja, zárd be a figyelmeztetést.
3. Nyisd meg: Rendszerbeállítások > Adatvédelem és biztonság. A Biztonság résznél keresd a blokkolt fájlt, majd a Megnyitás mindenképpen / Open Anyway lehetőséget, ha elérhető.
4. Ellenőrizd a fájl nevét; csak megbízható letöltést engedélyezz. Kövesd a Telepítő lépéseit; a rendszerszintű telepítéshez rendszergazda kell. Régebbi macOS-en: Rendszerbeállítások > Biztonság és adatvédelem > Általános. A feliratok verziónként eltérhetnek.

### macOS: indítás és keresés

Telepítési helyek: /Applications/Fluid_Juicy_SF2.app és /Library/Audio/Plug-Ins/VST3/Fluid_Juicy_SF2.vst3. Az alkalmazást az Alkalmazások mappából indítsd. Első indításkor külön kivételre is szükség lehet. Indítsd újra a REAPER-t, szükség esetén keresd újra a VST3 plugineket. Név: Fluid Juicy SF2 (RobCZart82). Ne maradjon régi másolat a ~/Library/Audio/Plug-Ins/VST3/ mappában.

### Ha a macOS továbbra is blokkol

Plugin-kereséskor is megjelenhet tiltás: zárd be az üzenetet, nézd meg az adott fájlt az Adatvédelem és biztonság résznél, és csak elérhető kivétel után ismételd a keresést. Kártevőre vagy sérült fájlra utaló jelzésnél, illetve kivétel hiányában állj meg, és jelezd a pontos üzenetet. Ne kapcsold ki globálisan a Gatekeepert, a SIP-et vagy a vírusvédelmet. Terminálos karanténtörlés nem szükséges ehhez az útmutatóhoz.

## Windows telepítés

Windows x64 | EXE

### SmartScreen és rendszergazdai kérdés

1. Zárd be a REAPER-t és más hangprogramokat; indítsd el a letöltött EXE-t.
2. A Microsoft Defender SmartScreen Windows protected your PC jelzésénél válaszd a További információ / More info lehetőséget. Ha van Futtatás mindenképpen / Run anyway, csak a fájlnév és a megbízható forrás ellenőrzése után használd.
3. A felhasználói fiókok felügyelete Ismeretlen kiadót jelezhet. Csak a várt telepítő számára engedélyezd a folytatást.
4. A telepítő a VST3 bővítményt és az önálló alkalmazást is telepíti.

### Ha nincs folytatási lehetőség

A Smart App Control, rendszergazdai házirend, Windows S mód vagy kártevővédelem megakadályozhatja a futtatást. Nem mindig van Run anyway gomb. A telepítéshez ne kapcsold ki a Defendert, a SmartScreent vagy a Smart App Controlt; kérj segítséget a gép rendszergazdájától, vagy jelezd a tiltást. A kártevőriasztás nem azonos az ismeretlen kiadó jelzésével.

### Telepítés után

A VST3 helye: C:\Program Files\Common Files\VST3\Fluid_Juicy_SF2.vst3. Az önálló alkalmazást a Start menüből indíthatod. Indítsd újra a REAPER-t, és keresd újra a VST3 plugineket. Ha Visual C++ futtatókörnyezet kell, kizárólag a Microsoft hivatalos x64 csomagját használd; ne tölts le külön DLL-eket ismeretlen oldalakról.

### Gyors ellenőrzés

Indítsd el az önálló alkalmazást a Start menüből. Ha a VST3 nem jelenik meg a REAPER-ben, ellenőrizd a bővítmény helyét, majd indíts új keresést.

## Az első hang és a bankok

![Hangszínválasztó](images/browser.png)

### Önálló alkalmazás vagy VST3
Az önálló alkalmazásban az Options → Audio/MIDI settings ablakban válassz hangkimenetet és MIDI-bemenetet. A REAPER-ben a hangszer sávjának FX ablakában nyisd meg a Fluid Juicy SF2 (RobCZart82) bővítményt. Kezdd alacsony hangerőn.

### Hangbank betöltése
Húzz egy SF2 vagy SF3 fájlt a felső mezőbe, vagy kattints a három pontra. Válassz szólamot (Part), bankot és hangszínt, majd kattints a képernyőbillentyűzetre. A képen szereplő Example.sf2 tesztfájl. A telepítő nem tartalmaz hangbankot.

### Hol keres a Banks gomb?
macOS • ~/Library/Audio/Sounds/Banks/ és /Library/Audio/Sounds/Banks/

Windows • Dokumentumok\SoundFonts\ és %ProgramData%\Fluid Juicy SF2\SoundFonts\

Az Add folder... további mappát jegyez meg. A Refresh újraolvassa a mappák közvetlen tartalmát. Az almappákat külön add hozzá. A Remove folder csak a hivatkozást távolítja el.

## Legacy omni és hangszínszerkesztés

![Omni üzemmód](images/omni.png)

### Egy hangszer az összes MIDI-csatornán
A 16-part MIDI gombbal válts Legacy omni módra. Mind a 16 csatorna az első szólamot vezérli, így a különböző csatornákon érkező hangerőparancsok is ugyanarra a hangszerre hatnak. A Part választó és a Mixer ilyenkor inaktív.

### Visszatérés több szólamhoz
Állítsd le a lejátszást, majd kattints a Legacy omni gombra. A módváltás megszakítja a kitartott hangokat. A régi, módbeállítást nem tartalmazó projektek omni módban nyílnak meg. Átváltás után ments új projektmásolatot.

### Burkológörbe és szűrő
Az Envelope négy szabályzója a felfutást (A), a lecsengést (D), a kitartási szintet (S) és a felengedést (R) alakítja. A Cut a szűrő vágási frekvenciáját, a Res a rezonanciát módosítja. A hallható változás hangszínenként eltérhet.

## REAPER • 16 MIDI-sáv, egy hangszer

### 1   Hangszer az első sávon
Az első sávra egyetlen VST3 példányt tegyél. Válaszd a 16-part MIDI módot. Tölts be egy közös hangbankot. Ha lecseréled a fájlt, az összes szólam hangkészlete változik.

### 2   MIDI küldése a 2–17. sávról
Hozz létre 16 további sávot. A második sáv Route ablakában adj hozzá küldést az első sávra. Állítsd az Audio értékét None-ra, a MIDI küldést All → 1-re. A következő sávokon növeld a célcsatornát egyesével.

2. sáv   →   MIDI 1   →   Part 1   •   például zongora

3. sáv   →   MIDI 2   →   Part 2   •   például basszus

11. sáv  →   MIDI 10  →   Part 10   •   dobkészlet

17. sáv  →   MIDI 16  →   Part 16   •   például vonósok

### 3   Szólamonkénti próba
A Part menüben minden szólamnak válassz hangszínt. A 10. csatorna alaphelyzetben a 128-as bank 0-s programját keresi. Ha néma, ellenőrizd, van-e dobkészlet a fájlban. Élő játékhoz kapcsold be a kívánt sáv bemenetfigyelését.

Indíts két különböző szólamot. Némítsd el az egyik MIDI-sávot a következő hangok előtt. A másik szólamnak tovább kell szólnia. Ha mindkét sáv ugyanazt a hangszínt játssza, ellenőrizd a célcsatornákat és az omni módot.

## Keverés és kimeneti szint

![Szólamkeverő](images/mixer.png)

### Mixer
A Mixer gombbal válthatsz a hangszínlista és a görgethető keverő között. A sor elején a szólam száma kijelöli a szerkesztett hangszert. A billentyűzet ezt szólaltatja meg.

Vol (CC7) • A szólam alaphangereje. Pan (CC10) • Bal és jobb oldal közötti helyzet, középen 64. Expr (CC11) • A szólam pillanatnyi dinamikája. A hangerő így a hangok leütési erősségének átírása nélkül változtatható.

### Egy közös sztereó kimenet
A MIDI-sávok vezérlőüzenetei lejátszás közben módosíthatják a keverőt. A hangszer sávján az összes szólam együtt szól. A közös hangszintet az Output szabályozza, új példánynál az alapérték −12 dB.

Az OVER túlvezérlést jelez. Csökkentsd az Output értékét vagy a szólamok hangerejét. Kattints a mérőre, majd játszd újra a leghangosabb részt. A mérő nem korlátozza a jelszintet.

## Mentés és hibaelhárítás

### Projekt újranyitása
Mentsd el a projektet, zárd be, majd nyisd meg újra. Ellenőrizd a hangbankot, a módot, a szólamok programját, panorámáját és hangerejét. A projekt a fájl elérési útját tárolja. A hangmintákról külön készíts biztonsági másolatot.

### Elköltözött a hangbank
A Locate... gombbal keresd meg az eredeti fájlt az új helyén. Ellenőrizd a hangszíneket, majd mentsd el újra a projektet. Ha megosztod a projektet, a tárolt útvonal személyes mappaneveket is tartalmazhat.

### Nincs hang
Próbáld ki először a képernyőbillentyűzetet. Ha az szól, vizsgáld meg a MIDI-bemenetet, a sávfigyelést és a célcsatornát. Ha az is néma, ellenőrizd a hangkimenetet, a betöltött hangszínt, a Vol, az Expr és az Output értékét.

### Megváltozik a hangszín vagy a hangerő
Nézd meg a MIDI-elemek Bank Select, Program Change, CC7 és CC11 eseményeit, valamint az automatizálást. A fájlból érkező üzenetek felülírhatják a kézi beállításokat. A hangbank programkiosztása eltérhet más bankokétól.

### Hibajelzés és korlátok

Add meg az operációs rendszert, processzorarchitektúrát, REAPER-verziót, pontos buildet/commitot és a teljes hibaüzenetet a repositoryban. Jelszót és privát fájlt ne küldj. A tiszta gépes telepítés, frissítés és régebbi macOS-ek támogatása még tesztelendő. Nem garantálható az aláíratlan szoftver futása minden felügyelt gépen.

### Hivatalos források

Apple: https://support.apple.com/en-us/102445
Microsoft: https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation
Projekt: https://github.com/RobCZart82/Fluid-Juicy-SF2
