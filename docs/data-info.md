Pro úlohu můžete využít jednak vlastní naměřená data s vlastní IMU nebo
náš dataset - posílám data z hasičské obuvi, ve které máme nad patou
zašitou IMU s magnetometrem. Naměřená data jsem rozdělil na 2
experimenty:

1. chodba - šel jsem normální chůzí rovně dlouhou chodbou z FEL na
   strojárnu, na chvíli se zastavil, pak se chvíli hýbal na místě (kde by
   žádná změna v došlapu být neměla) a následně šel stejnou chodbou zpět.
2. schody - šel jsem nejprve 4 patra nahoru, následně pomalou rovnou
   chůzí chodbou na strojárnu, pak 4 patra po schodech dolů, následně
   chvíli chodil náhodně s různými zatáčkami apod. a nakonec jsem (pomalu)
   běžel chodbou zpět na FEL.

Jednotlivé druhy pohybů jsou vždy oddělené krátkými úseky v klidu, což
je v datech jasně patrné. Na chodbě jsem ušel vždy cca 120 metrů, od
jednoho vchodu k druhému (viz https://mapy.com/s/hobenepufo).

Data jsou zde, pod FEL účtem se k nim dostanete:
https://drive.google.com/drive/folders/1nmKi549UVZWs4xkz6ziAYDVx6VzmbEZe?usp=sharing

Jsou tam pro oba experimenty jednak hrubá data v txt z levé i pravé body
a mat soubor, kde už jsou data z obou bot naimportována do Matlabu.
Kromě toho jsou tam i kalibrační matice pro obě boty - MAG je matice
mezi magnetometrem a IMU, IMU je mezi IMU a body (tělesovým) souřadným
systémem boty. Data jsou měřena s IMU SM330DHCX od firmy ST
Microelectronics a s magnetometrem MMC5983MA od firmy Memsic, datasheety
k těmto senzorům jsou volně dostupné.​

Pro každou botu je zde 10 sloupců dat - 3x magnetometr, 3x gyra (ve
stupních), 3x akcelerometry (v g) a výstup z našeho algoritmu na detekci
došlapu, který ale zatím nemáme odladěný (nepoužívejte to jako
referenci). Snímací frekvence dat je 200 Hz, výstup nás zajímá v reálném
čase pro každou botu a pro každý vzorek dat (čili výsledný výpočet v MCU
v botě musí trvat výrazně méně než 5 ms). Data z jedné a druhé boty
nejsou mezi sebou časově synchronizovány, používejte to tedy nezávisle
na sobě - nicméně ušlá vzdálenost i počet došlapů z jedné a druhé boty
by měl být z logiky věci stejný (rozdílný max. o 1).
