# **Návrh projektu: Detekce klidového stavu IMU a odometrie s korekcí nulové rychlosti (ZUPT)**

Lenka Šimová, 8\. 11\. 2026

## **1\. Definice problému**

Cílem je nejdříve získat kauzální algoritmus, který z IMU (ST ISM330DHCX, 200 Hz) nad patou hasičské boty vzorek po vzorku detekuje klid došlapu, využije ho k odhadu biasu gyroskopu a náklonu a integruje trajektorii chůze (délka a směr kroku). Výpočet musí být přenositelný do MCU, každá bota se zpracovává zvlášť. Prostá dvojitá integrace zrychlení vede k rychle rostoucímu driftu polohy, který ZUPT omezuje. Následným krokem je porovnat drift rychlosti a vzdálenosti pro (1) prostou integraci, (2) ZUPT a (3) ZUPT s kompenzací gyroskopického biasu a otestovat citlivost vzdálenosti na práh detektoru.

## **2\. Současný stav**

Inerciální navigace s IMU na noze a resetem rychlosti v došlapu (ZUPT) je standardním přístupem, chyba je zhruba 0,1–1 % vzdálenosti i na MCU. Hlavní přístupy se dělí: detekce klidu pevným prahem, nebo adaptivně či strojovým učením; využití klidu prostým resetem, nebo Kalmanovým filtrem; alternativou jsou méně přesné krokové modely bez integrace.

## **3\. Metody**

Python, jedna kauzální funkce (vzorek \+ stav), vše online s pamětí O(1). Vstupem jsou pouze gyroskop a akcelerometr; magnetometr, kterým je bota rovněž vybavena, zůstává možným rozšířením pro korekci driftu kurzu.

- **Předzpracování:** kalibrační matice IMU→bota, převod na rad/s a m/s².

- **Detektor:** energie gyroskopu a odchylka \|a\| od g (exponenciální průměry), hystereze amplitudová (2 prahy) a časová (min. délka stoje a švihu).

- **V klidu:** odhad biasu gyroskopu, velikosti g a náklonu z akcelerometru; reset rychlosti.

- **V pohybu:** integrace orientace z gyroskopu, odečtení g, integrace rychlosti a polohy; délka a směr kroku mezi dvěma klidy.

- Scénáře 1–3 jako přepínače, citlivost jako sweep prahu.

##

## **4\. Způsob vyhodnocení**

Data obsahují dva experimenty: (1) chůze tam a zpět chodbou dlouhou přibližně 120 m se zastavením a přešlapováním na místě, (2) schody 4 patra nahoru, pomalá chůze chodbou, schody dolů, náhodná chůze se zatáčkami a pomalý běh chodbou zpět.

Skutečný pohyb nebyl nezávisle měřen, výsledek se proto ověří nepřímo: ušlá vzdálenost vs. délka chodby při třech rychlostech, shoda levé a pravé boty (počet kroků ±1, vzdálenost), návrat do výchozího bodu po cestě tam a zpět, nulový posun při přešlapování na místě, výšková změna na schodech vs. změřená výška pater, drift v čase pro scénáře 1–3, vzdálenost v závislosti na prahu (chůze vs. běh) a počet operací na vzorek vs. limit 5 ms.

## **5\. Časový plán**

**8.–9. týden:** načtená a zkalibrovaná data, funkční detektor klidu

**10\. týden:** funkční integrace trajektorie, implementované scénáře 1–3

**11\. týden:** dokončené vyhodnocení a analýza citlivosti na obou experimentech

**12\. týden:** odevzdaná zpráva

**Literatura**

1. E. Foxlin, Pedestrian tracking with shoe-mounted inertial sensors, _IEEE CG\&A_, 2005\.

2. J. Wahlström, I. Skog, Fifteen Years of Progress at Zero Velocity: A Review, _IEEE Sensors J._, 2021\.

3. I. Skog a kol., Evaluation of zero-velocity detectors for foot-mounted INS, IPIN 2010\.

4. J.-O. Nilsson a kol., Foot-mounted INS for everybody – an open-source embedded implementation, PLANS 2012\.
