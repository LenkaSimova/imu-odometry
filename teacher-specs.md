## Detekce klidového stavu IMU a odometrie s korekcí nulové rychlosti (ZUPT)

Navrhněte, v Matlabu či Pythonu implementujte a vyhodnoťte algoritmus
pro detekci klidového stavu inerciální měřicí jednotky (IMU) umístěné na
obuvi (nebo kotníku) a pro následnou integraci prostorové trajektorie
chůze. Uvažujte binární klasifikaci došlapu s vhodnou časovou i
amplitudovou hysterezí kombinující data z tříosého akcelerometru a
gyroskopu. Celý algoritmus navrhujte tak, aby byl přímo přenositelný do
jednoduchého mikrokontroléru (MCU) s omezeným výpočetním výkonem a
pamětí - implementujte algoritmus jako striktně kauzální funkci s
minimalizovanou výpočetní náročností zpracovávající data vzorek po
vzorku (bez použití dávkových funkcí nad celým polem typu filtfilt či
movvar).
Využijte detekované klidové intervaly k průběžnému (online) odhadu biasu
gyroskopu a k výpočtu náklonu senzoru (pitch/roll) vůči vektoru tíhového
zrychlení. V dynamické fázi proveďte kauzální integraci pro zisk
rychlosti, odhadu délky a orientace kroku. Diagnostickým cílem je
analýza chyby inerciální navigace: porovnejte růst chyby (driftu)
odhadnuté rychlosti a ušlé vzdálenosti ve třech scénářích: 1) prostá
integrace bez detekce klidu, 2) integrace s pravidelným resetem
rychlosti v došlapu (ZUPT), 3) integrace se ZUPT a průběžnou kompenzací
gyroskopického biasu.
Algoritmus ověřte na dodaných datech zahrnujících různé rychlosti pohybu
a změny směru. Otestujte také citlivost změřené vzdálenosti na nastavení
rozhodovacího prahu ZUPT detektoru. Data pro ladění si můžete doplnit i
vlastním měřením pomocí chytrého telefonu připevněného na obuv (např.
aplikace Phyphox).

## Přehledně

- návrh, implementace, vyhodnocení
- **algoritmus pro**:
    - detekci klidového stavu inerciální měřicí jednotky (IMU) umístěné na
      obuvi (nebo kotníku)
    - následnou integraci prostorové (3D) trajektorie chůze
- uvažujme: binární klasifikaci došlapu s vhodnou časovou i amplitudovou hysterezí
- **data z**:
    - tříosý akcelerometr
    - gyroskop
- algoritmus přímo přenositelný do jednoduchého mikrokontroléru (MCU)
    - omezený výpočetní výkon a paměť
    - kauzální funkce s minimalizovanou výpočetní náročností zpracovávající data vzorek po vzorku (bez použití dávkových funkcí nad celým polem typu filtfilt či movvar).
- Postup:
    - detekce klidových intervalů
    - -> online odhad biasu gyroskopu + výpočet náklonu senzoru vůči vektoru tíhového zrychlení
    - **dynamická fáze**: kauzální integrace pro zisk rychlosti, odhadu délky a orientace kroku
- Diagnostika
    - analýza chyby inerciální navigace - porovnání růstu chyby (driftu)
      odhadnuté rychlosti a ušlé vzdálenosti ve třech scénářích
        1. prostá integrace bez detekce klidu
        2. integrace s pravidelným resetem rychlosti v došlapu (ZUPT)
        3. integrace se ZUPT a průběžnou kompenzací gyroskopického biasu.

TODO:

- co je to časová a amplitudová hysterze
- jak funguje tříosý akcelerometr a gyroskop - vztah k IMU??
- jak nás omezuje implementace pro jednoduchý mikrokontrolér? co to znamená? ůže to být všechno v pythonu?
- teoretické pochopení postupu
- pochopení diagnostickýxhnkroků
