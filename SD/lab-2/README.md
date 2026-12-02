
# Lucrare de laborator nr. 2

## Cuantificarea cererilor de citire ale Dashboard-ului

**Produs:** Personal Investment Dashboard

## Scopul lucrării

Scopul lucrării constă în definirea cerințelor măsurabile de calitate, estimarea volumului cererilor de citire pentru trei niveluri de utilizare, calcularea spațiului necesar pentru stocarea datelor financiare și identificarea potențialelor blocaje ale sistemului.

Lucrarea continuă definirea produsului realizată în laboratorul nr. 1 și utilizează metodologia prezentată în prelegerea nr. 3.

### Punctul de plecare

- Utilizatorul autentificat reprezintă actorul uman direct.
- Furnizorul de date de piață reprezintă sistemul extern.
- Produsul permite consultarea pieței, filtrarea, căutarea instrumentelor, consultarea prețurilor și a istoricului.
- Fiecare utilizator dispune de o listă privată de urmărire (Watchlist).
- Prețurile sunt însoțite de momentul actualizării.
- Un preț indisponibil nu este reprezentat prin valoarea zero.
- Utilizatorul nu poate consulta sau modifica lista altui utilizator.

---

## 1. Cerințe de calitate

Cerințele de calitate descriu nivelul de performanță pe care trebuie să îl atingă produsul în anumite condiții de funcționare.

Fiecare cerință este definită prin:

    Cerință de calitate = măsură + țintă + condiție de funcționare

Cele patru caracteristici analizate sunt:

- Latența (Latency).
- Disponibilitatea (Availability).
- Consistența (Consistency).
- Capacitatea de procesare (Throughput).

### 1.1. Latența

Latența reprezintă timpul dintre transmiterea cererii de către utilizator și primirea unui rezultat utilizabil.

Măsurarea începe în momentul transmiterii cererii și se încheie atunci când rezultatul este disponibil utilizatorului.

Pentru măsurare este utilizată percentila P95.

P95 = 2 secunde înseamnă că minimum 95% dintre cererile măsurate primesc rezultatul în maximum două secunde.

| Cerință | Măsură | Țintă | Condiție |
|---|---|---|---|
| Q1 – Consultarea datelor | Latența P95 a rezultatelor corecte | Maximum 2 secunde | În perioadele aglomerate, până la capacitatea calculată |
| Q2 – Consultarea prețului | Latența P95 | Maximum 500 ms | În condițiile volumului de trafic estimat |
| Q3 – Răspuns la depășirea limitei | Timp maxim de așteptare | 2 secunde | Atunci când rezultatul nu poate fi obținut |

Ținta de 500 ms pentru consultarea prețului reprezintă o ipoteză de produs, aleasă pentru a crea senzația unui răspuns imediat.

Dacă rezultatul nu poate fi obținut în două secunde, utilizatorul primește un mesaj de indisponibilitate temporară.

Un răspuns rapid care indică indisponibilitatea datelor nu este considerat o citire corectă a datelor.

Latența răspunsurilor și proporția rezultatelor corecte sunt măsurate separat.

### 1.2. Disponibilitatea

Disponibilitatea reprezintă procentul de timp în care produsul poate fi utilizat conform cerințelor sale.

Dashboard-ul este considerat disponibil dacă utilizatorii autorizați pot efectua cele șase operații principale de citire și pot gestiona lista personală de urmărire, primind rezultate corecte.

Un rezultat indisponibil pentru un instrument valid, din cauza unei defecțiuni, nu este considerat un rezultat corect.

Pentru piața americană este ales următorul program normal de tranzacționare:

- Luni – vineri.
- Ora 09:30 – 16:00.
- Fus orar: America/New_York.
- Durata unei sesiuni normale: 6,5 ore.

Zilele de sărbătoare bursieră și sesiunile speciale sunt tratate conform calendarului pieței.

#### Obiective de disponibilitate

| Perioadă | Disponibilitate | Număr de nouari |
|---|---|---|
| În timpul tranzacționării | 99,99% | Patru nouari |
| În afara orelor de tranzacționare | 99,9% | Trei nouari |

O disponibilitate mai ridicată este necesară în timpul sesiunii bursiere deoarece utilizatorii urmăresc mai frecvent schimbările prețurilor.

În afara sesiunii bursiere, activitatea este mai redusă, iar produsul poate accepta o perioadă puțin mai mare de indisponibilitate.

#### Calcularea timpului permis de indisponibilitate

Formula disponibilității:

    A = (Timp disponibil / Timp total) × 100%

Formula timpului permis de indisponibilitate:

    D = T × (1 - A)

Unde:

- D – timpul permis de indisponibilitate;
- T – durata perioadei analizate;
- A – disponibilitatea exprimată ca număr zecimal.

Pentru o perioadă reprezentativă de 30 de zile se presupun 22 de sesiuni bursiere complete.

Numărul total de ore:

    T = 30 × 24 = 720 ore

Numărul de ore de tranzacționare:

    T1 = 22 × 6,5 = 143 ore

Numărul de ore în afara tranzacționării:

    T2 = 720 - 143 = 577 ore

Indisponibilitatea permisă în timpul tranzacționării:

    D1 = 143 × (1 - 0,9999)
    D1 = 0,0143 ore
    D1 = 0,858 minute
    D1 = 51,48 secunde

Indisponibilitatea permisă în afara tranzacționării:

    D2 = 577 × (1 - 0,999)
    D2 = 0,577 ore
    D2 = 34,62 minute

| Perioadă | Durată | Disponibilitate | Indisponibilitate permisă |
|---|---:|---:|---:|
| Ore de tranzacționare | 143 ore | 99,99% | 51,48 secunde |
| Restul perioadei | 577 ore | 99,9% | 34,62 minute |

Disponibilitatea este măsurată separat pentru cele două intervale, pe parcursul fiecărei perioade de 30 de zile.

Într-o perioadă reală, bugetul de indisponibilitate este recalculat conform calendarului bursier efectiv.

### 1.3. Consistența

Consistența garantează că informațiile prezentate utilizatorilor respectă starea cunoscută a datelor și modificările confirmate.

#### Consistența prețurilor

Furnizorul extern transmite informații financiare cu o întârziere estimată de aproximativ 15 minute.

Pentru prima versiune sunt stabilite următoarele limite:

| Vechimea cotației în timpul sesiunii | Comportamentul produsului |
|---|---|
| Maximum 15 minute | Preț disponibil, cu momentul cotației și indicația întârzierii |
| Peste 15 minute, maximum 30 de minute | Preț marcat vizibil ca întârziat suplimentar |
| Peste 30 de minute | Preț indisponibil |
| Preț lipsă | Rezultat indisponibil, nu zero |

Vechimea este calculată astfel:

    Vechimea = momentul curent - momentul cotației

În afara sesiunii bursiere poate fi afișat ultimul preț de închidere confirmat, însoțit de data și ora sa și de indicația că piața este închisă.

Un preț vechi de închidere nu este prezentat ca preț actual în timp real.

Limita de 30 de minute reprezintă o ipoteză de produs pentru tolerarea întârzierilor suplimentare.

#### Consistența listei Watchlist

După confirmarea adăugării unui instrument, următoarea citire efectuată de același utilizator trebuie să includă instrumentul respectiv.

După confirmarea eliminării unui instrument, următoarea citire nu trebuie să mai afișeze instrumentul eliminat.

Ținta este respectarea acestei reguli în 100% dintre modificările confirmate, în lipsa unei alte modificări ulterioare.

Modificările neconfirmate nu sunt prezentate ca fiind finalizate.

Utilizatorii nu pot consulta sau modifica listele altor utilizatori.

### 1.4. Capacitatea de procesare

Capacitatea de procesare reprezintă numărul de cereri pe care produsul le poate finaliza într-o secundă.

Unitatea de măsură este RPS (Requests Per Second).

Produsul trebuie să suporte următoarele niveluri de trafic:

- 300 utilizatori simultani;
- 3.000 utilizatori simultani;
- 30.000 utilizatori simultani.

La deschiderea pieței, pentru nivelul maxim de utilizare, produsul trebuie să suporte o capacitate de 10.297 RPS, respectând țintele de latență, disponibilitate și consistență.

Această capacitate este o țintă calculată, nu un rezultat demonstrat prin teste.

---

## 2. Estimarea traficului constant – Steady RPS

### 2.1. Formula de calcul

    RPS = N × P × A / T

Unde:

- N – numărul de utilizatori simultani;
- P – proporția utilizatorilor care efectuează operația;
- A – numărul de acțiuni ale unui utilizator;
- T – intervalul exprimat în secunde.

Se presupune că fiecare acțiune generează o singură cerere către Dashboard.

### 2.2. Comportamentul utilizatorilor

| Operație | Procentul utilizatorilor | Frecvență |
|---|---:|---|
| Overview | 70% | O cerere la 30 de secunde |
| Filter | 50% | 3 cereri pe minut |
| Stock price | 20% | O cerere pe secundă |
| History | 20% | O cerere la 5 minute |
| Watchlist | 60% | O cerere pe minut |
| Search | 10% | 3 cereri pe minut |

### 2.3. Calcul pentru 300 de utilizatori

#### Overview

    RPS = 300 × 0,70 × 1 / 30
    RPS = 7

#### Filter

    RPS = 300 × 0,50 × 3 / 60
    RPS = 7,5

#### Stock price

    RPS = 300 × 0,20 × 1 / 1
    RPS = 60

#### History

    RPS = 300 × 0,20 × 1 / 300
    RPS = 0,2

#### Watchlist

    RPS = 300 × 0,60 × 1 / 60
    RPS = 3

#### Search

    RPS = 300 × 0,10 × 3 / 60
    RPS = 1,5

#### Total

    RPS = 7 + 7,5 + 60 + 0,2 + 3 + 1,5
    RPS = 79,2

### 2.4. Calcul pentru 3.000 de utilizatori

#### Overview

    RPS = 3000 × 0,70 × 1 / 30
    RPS = 70

#### Filter

    RPS = 3000 × 0,50 × 3 / 60
    RPS = 75

#### Stock price

    RPS = 3000 × 0,20 × 1 / 1
    RPS = 600

#### History

    RPS = 3000 × 0,20 × 1 / 300
    RPS = 2

#### Watchlist

    RPS = 3000 × 0,60 × 1 / 60
    RPS = 30

#### Search

    RPS = 3000 × 0,10 × 3 / 60
    RPS = 15

#### Total

    RPS = 70 + 75 + 600 + 2 + 30 + 15
    RPS = 792

### 2.5. Calcul pentru 30.000 de utilizatori

#### Overview

    RPS = 30000 × 0,70 × 1 / 30
    RPS = 700

#### Filter

    RPS = 30000 × 0,50 × 3 / 60
    RPS = 750

#### Stock price

    RPS = 30000 × 0,20 × 1 / 1
    RPS = 6000

#### History

    RPS = 30000 × 0,20 × 1 / 300
    RPS = 20

#### Watchlist

    RPS = 30000 × 0,60 × 1 / 60
    RPS = 300

#### Search

    RPS = 30000 × 0,10 × 3 / 60
    RPS = 150

#### Total

    RPS = 700 + 750 + 6000 + 20 + 300 + 150
    RPS = 7920

### 2.6. Tabelul rezultatelor

Toate valorile sunt exprimate în cereri pe secundă (RPS).

| Operație | 300 utilizatori | 3.000 utilizatori | 30.000 utilizatori |
|---|---:|---:|---:|
| Overview | 7 | 70 | 700 |
| Filter | 7,5 | 75 | 750 |
| Stock price | 60 | 600 | 6000 |
| History | 0,2 | 2 | 20 |
| Watchlist | 3 | 30 | 300 |
| Search | 1,5 | 15 | 150 |
| **Total Steady RPS** | **79,2** | **792** | **7920** |

### 2.7. Interpretarea rezultatelor

Creșterea numărului de utilizatori de zece ori determină creșterea volumului estimat de cereri de zece ori, deoarece comportamentul utilizatorilor rămâne identic.

Operația Stock price generează cel mai mare volum de cereri.

Ponderea acesteia în traficul total este:

    P = 6000 / 7920 × 100
    P ≈ 75,76%

Prin urmare, consultarea prețurilor reprezintă principala cale de citire care trebuie investigată din perspectiva performanței.

Acest rezultat nu demonstrează că operația constituie deja un blocaj.

---

## 3. Estimarea traficului la deschiderea pieței

La deschiderea pieței se presupune că:

- 30% dintre utilizatori actualizează Overview în 10 secunde.
- 60% dintre utilizatorii din acest grup actualizează și Watchlist.
- Traficul suplimentar este adăugat traficului constant.
- Se aplică o rezervă de capacitate de 10%.
- Se rotunjește în sus numai rezultatul final.

### 3.1. Formule

Trafic suplimentar Overview:

    RO = N × 0,30 / 10

Trafic suplimentar Watchlist:

    RW = N × 0,30 × 0,60 / 10

Trafic total fără rezervă:

    RT = RPS steady + RO + RW

Rezerva de capacitate:

    RC = RT × 0,10

Capacitatea finală:

    RF = ceil(RT + RC)

Funcția ceil reprezintă rotunjirea în sus la următorul număr întreg.

### 3.2. Calcul pentru 300 de utilizatori

    RO = 300 × 0,30 / 10 = 9 RPS

    RW = 300 × 0,30 × 0,60 / 10 = 5,4 RPS

    RT = 79,2 + 9 + 5,4 = 93,6 RPS

    RC = 93,6 × 0,10 = 9,36 RPS

    RF = ceil(93,6 + 9,36)
    RF = ceil(102,96)
    RF = 103 RPS

### 3.3. Calcul pentru 3.000 de utilizatori

    RO = 3000 × 0,30 / 10 = 90 RPS

    RW = 3000 × 0,30 × 0,60 / 10 = 54 RPS

    RT = 792 + 90 + 54 = 936 RPS

    RC = 936 × 0,10 = 93,6 RPS

    RF = ceil(936 + 93,6)
    RF = ceil(1029,6)
    RF = 1030 RPS

### 3.4. Calcul pentru 30.000 de utilizatori

    RO = 30000 × 0,30 / 10 = 900 RPS

    RW = 30000 × 0,30 × 0,60 / 10 = 540 RPS

    RT = 7920 + 900 + 540 = 9360 RPS

    RC = 9360 × 0,10 = 936 RPS

    RF = ceil(9360 + 936)
    RF = 10296 RPS

### 3.5. Tabelul traficului la deschiderea pieței

| Calcul | 300 utilizatori | 3.000 utilizatori | 30.000 utilizatori |
|---|---:|---:|---:|
| Trafic constant | 79,2 | 792 | 7920 |
| Overview suplimentar | 9 | 90 | 900 |
| Watchlist suplimentar | 5,4 | 54 | 540 |
| **Subtotal** | **93,6** | **936** | **9360** |
| Rezervă de 10% | 9,36 | 93,6 | 936 |
| Total înainte de rotunjire | 102,96 | 1029,6 | 10296 |
| **Capacitate finală RPS** | **103** | **1030** | **10296** |

### 3.6. Reprezentarea rezultatelor

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#000000", "primaryBorderColor": "#000000", "lineColor": "#000000"}}}%%
flowchart TD

    A["Utilizatori simultani"]

    A --> B["300 utilizatori"]
    A --> C["3.000 utilizatori"]
    A --> D["30.000 utilizatori"]

    B --> E["Trafic constant: 79,2 RPS"]
    C --> F["Trafic constant: 792 RPS"]
    D --> G["Trafic constant: 7920 RPS"]

    E --> H["Capacitate: 103 RPS"]
    F --> I["Capacitate: 1030 RPS"]
    G --> J["Capacitate: 10296 RPS"]

    classDef bw fill:#ffffff,stroke:#000000,color:#000000;
    class A,B,C,D,E,F,G,H,I,J bw;
    linkStyle default stroke:#000000,color:#000000;
```

Calculele reprezintă exclusiv cererile primite de Dashboard.

Nu se presupune că fiecare cerere a utilizatorului generează o cerere către furnizorul extern de date.

Traficul către furnizor necesită un model separat, bazat pe frecvența sincronizării și condițiile furnizorului.

---

## 4. Estimarea spațiului de stocare

### 4.1. Cercetarea și definirea conceptului Stock

Conform portalului Investor.gov, administrat de autoritățile americane de reglementare a pieței de capital, acțiunile reprezintă instrumente financiare care oferă investitorilor o participație la proprietatea unei companii.

Există două categorii principale:

- Acțiuni ordinare (Common Stock).
- Acțiuni preferențiale (Preferred Stock).

Sursa:

https://www.investor.gov/introduction-investing/investing-basics/investment-products/stocks

Data consultării: 02.12.2026.

Pentru Personal Investment Dashboard, un Stock este definit ca o acțiune ordinară activă, identificabilă prin simbol și bursă, cotată în dolari americani.

### 4.2. Stabilirea piețelor acceptate

Prima versiune este limitată la companiile americane listate pe bursele din Statele Unite, în principal:

- New York Stock Exchange (NYSE).
- Nasdaq.

Această alegere simplifică gestionarea programului bursier, verificarea instrumentelor și prezentarea prețurilor într-o singură monedă.

| Tip de instrument | Acceptat | Justificare |
|---|---|---|
| Acțiuni ordinare | Da | Reprezintă principalul instrument urmărit |
| Acțiuni preferențiale | Nu | Au caracteristici financiare diferite |
| ADR | Nu | Extind produsul către companii străine |
| ETF | Nu | Sunt fonduri, nu acțiuni individuale |
| Fonduri de investiții | Nu | Necesită reguli suplimentare |
| Obligațiuni | Nu | Reprezintă instrumente de datorie |
| Criptomonede | Nu | Aparțin unei piețe diferite |

Restrângerea la acțiuni ordinare reprezintă o decizie pentru versiunea revizuită a produsului din laboratorul nr. 2.

Instrumentele delistate sunt eliminate din căutarea activă, dar datele istorice deja sincronizate rămân disponibile până la expirarea perioadei de retenție.

Dacă un astfel de instrument se află într-o listă personală, acesta este marcat ca inactiv și nu primește un preț curent artificial.

### 4.3. Estimarea numărului de instrumente

Conform statisticilor Băncii Mondiale, bazate pe World Federation of Exchanges, în Statele Unite existau 3.908 companii autohtone listate în anul 2025.

Sursa:

https://data.worldbank.org/indicator/CM.MKT.LDOM.NO?locations=US

Anul statisticii: 2025.

Data consultării: 02.12.2026.

Pentru calculele de capacitate se utilizează o estimare de:

    N = 4.000 Stocks

Numărul de 4.000 reprezintă o ipoteză rotunjită pentru planificare, nu numărul exact al simbolurilor acceptate.

Numărul companiilor nu este identic cu numărul instrumentelor financiare, deoarece o companie poate avea mai multe clase de acțiuni.

Pentru stabilirea numărului exact trebuie analizat catalogul furnizorului ales.

### 4.4. Decizia confirmată prin cercetare

Cercetarea a confirmat diferența dintre acțiuni ordinare și celelalte tipuri de instrumente financiare.

Pentru a limita complexitatea produsului, s-a decis monitorizarea acțiunilor ordinare americane și utilizarea unui volum estimativ de 4.000 de instrumente pentru calculele de stocare.

### 4.5. Datele sincronizate

Dashboard-ul trebuie să sincronizeze informațiile necesare operațiilor definite în cadrul produsului.

| Câmp sau set de date | Necesitate |
|---|---|
| Identificator Stock | Identificarea unică a instrumentului |
| Simbol | Căutarea instrumentului |
| Denumirea companiei | Identificare și căutare |
| Bursa | Diferențiere și filtrare |
| Moneda | Prezentarea corectă a prețului |
| Sectorul economic | Filtrarea instrumentelor |
| Tipul instrumentului | Verificarea limitelor produsului |
| Starea instrumentului | Identificarea instrumentelor inactive |
| Ultimul preț | Overview, Stock price și Watchlist |
| Momentul cotației | Verificarea actualității prețului |
| Prețul închiderii precedente | Calcularea variației zilnice |
| Istoricul prețurilor | Consultarea evoluției instrumentului |

### 4.6. Frecvența sincronizării

Pentru prima versiune sunt formulate următoarele ipoteze:

| Set de date | Frecvență de sincronizare | Retenție |
|---|---|---|
| Date de referință Stock | O dată pe zi | Starea curentă și referințele inactive necesare |
| Ultimele prețuri | O dată pe minut în timpul sesiunii | Ultima valoare disponibilă |
| Istoric zilnic | După închiderea fiecărei sesiuni | Un an |
| Prețul închiderii precedente | O dată pe sesiune | Ultima valoare necesară |

Sincronizarea frecventă nu elimină întârzierea de aproximativ 15 minute a furnizorului.

Nu se estimează aici numărul cererilor transmise furnizorului extern.

### 4.7. Exemple de înregistrări

Exemplele următoare sunt fictive și sunt utilizate numai pentru estimarea dimensiunilor datelor.

#### Date de referință

```json
{
  "id": 1,
  "symbol": "ABC",
  "name": "Example Corporation",
  "exchange": "NYSE",
  "currency": "USD",
  "sector": "Technology",
  "type": "Common Stock",
  "active": true
}
```

#### Ultimul preț

```json
{
  "stock_id": 1,
  "price": 150.25,
  "provider_time": "2026-12-01T20:45:00Z",
  "status": "delayed"
}
```

#### Istoricul prețurilor

```json
{
  "stock_id": 1,
  "date": "2026-12-01",
  "close": 150.25
}
```

#### Prețul închiderii precedente

```json
{
  "stock_id": 1,
  "previous_close": 148.70,
  "date": "2026-11-30"
}
```

Formatul exemplelor este utilizat numai pentru explicarea câmpurilor, fără selectarea unei tehnologii de stocare.

### 4.8. Estimarea dimensiunii înregistrărilor

Se estimează dimensiunea logică a valorilor stocate, nu dimensiunea textuală a exemplelor JSON.

#### Date de referință Stock

| Câmp | Dimensiune medie |
|---|---:|
| Identificator | 8 B |
| Simbol | 12 B |
| Denumire | 64 B |
| Bursa | 12 B |
| Moneda | 3 B |
| Sector | 24 B |
| Tip | 16 B |
| Stare | 1 B |
| **Total** | **140 B** |

#### Ultimele prețuri

| Câmp | Dimensiune |
|---|---:|
| Identificator Stock | 8 B |
| Preț | 8 B |
| Momentul cotației | 8 B |
| Stare | 1 B |
| **Total** | **25 B** |

#### Istoric zilnic

| Câmp | Dimensiune |
|---|---:|
| Identificator Stock | 8 B |
| Data sesiunii | 4 B |
| Preț de închidere | 8 B |
| **Total** | **20 B** |

#### Închiderea precedentă

| Câmp | Dimensiune |
|---|---:|
| Identificator Stock | 8 B |
| Preț | 8 B |
| Data sesiunii | 4 B |
| **Total** | **20 B** |

Dimensiunile reprezintă ipoteze pentru valorile brute.

Dimensiunile reale pot varia în funcție de reprezentarea datelor.

### 4.9. Calcularea spațiului de stocare

Formula de bază:

    S = N × B

Unde:

- S – spațiul necesar în octeți;
- N – numărul de înregistrări;
- B – dimensiunea medie a unei înregistrări.

Pentru calcule se utilizează:

    1 KB = 1000 B
    1 MB = 1000000 B
    1 GB = 1000000000 B

#### Date de referință

    S = 4000 × 140
    S = 560000 B
    S = 0,56 MB

#### Ultimele prețuri

    S = 4000 × 25
    S = 100000 B
    S = 0,10 MB

Ultimul preț este actualizat prin înlocuirea valorii precedente.

Prin urmare, fiecare sincronizare nu adaugă automat o nouă înregistrare permanentă.

#### Istoricul prețurilor

Se presupun:

- 4.000 de instrumente financiare;
- un punct istoric pentru fiecare sesiune;
- 252 de sesiuni bursiere pe an;
- retenție de un an.

Numărul înregistrărilor:

    N = 4000 × 1 × 252
    N = 1008000 înregistrări

Spațiul necesar:

    S = 1008000 × 20
    S = 20160000 B
    S = 20,16 MB

#### Prețul închiderii precedente

    S = 4000 × 20
    S = 80000 B
    S = 0,08 MB

### 4.10. Tabelul estimărilor de stocare

| Set de date | Retenție | Număr de înregistrări | B/înregistrare | Spațiu brut |
|---|---|---:|---:|---:|
| Date de referință | Starea curentă | 4000 | 140 | 0,56 MB |
| Ultimele prețuri | Ultima valoare | 4000 | 25 | 0,10 MB |
| Istoric prețuri | 252 sesiuni | 1008000 | 20 | 20,16 MB |
| Închiderea precedentă | Ultima sesiune necesară | 4000 | 20 | 0,08 MB |
| **Total** | **Un an** | **1020000** | — | **20,90 MB** |

### 4.11. Spațiul inițial

Se presupune că la lansare sunt sincronizate datele de referință, ultimele prețuri și închiderea precedentă, fără importarea imediată a unui an de istoric.

    S_initial = 0,56 + 0,10 + 0,08

    S_initial = 0,74 MB

Dacă produsul importă un an de istoric încă de la lansare, spațiul inițial estimat devine 20,90 MB.

### 4.12. Creșterea zilnică

În fiecare sesiune bursieră sunt adăugate 4.000 de înregistrări istorice.

    S_zi = 4000 × 20

    S_zi = 80000 B

    S_zi = 0,08 MB

În zilele în care piața este închisă nu se adaugă puncte istorice zilnice.

### 4.13. Spațiul după un an

    S_an = S_initial + S_zi × 252

    S_an = 0,74 + 0,08 × 252

    S_an = 0,74 + 20,16

    S_an = 20,90 MB

| Perioadă | Spațiu brut |
|---|---:|
| Inițial, fără import istoric | 0,74 MB |
| Creștere per sesiune | 0,08 MB |
| După un an | 20,90 MB |

După atingerea limitei de retenție, punctele istorice expirate sunt eliminate.

Estimarea presupune un număr stabil de aproximativ 4.000 de instrumente și nu include o rezervă separată pentru instrumentele delistate păstrate temporar.

### 4.14. Limitările estimării

Spațiul calculat reprezintă exclusiv datele brute de piață.

Nu sunt incluse:

- Conturile utilizatorilor.
- Listele personale Watchlist.
- Copiile de siguranță.
- Jurnalele de activitate.
- Metadatele tehnice.
- Datele redundante.
- Costurile administrative ale stocării.

Spațiul real de stocare poate fi mai mare decât valoarea estimată.

---

## 5. Identificarea și analiza potențialelor blocaje

Un blocaj (Bottleneck) reprezintă o limitare care poate reduce performanța sau capacitatea produsului de a respecta cerințele de calitate.

În această etapă sunt formulate ipoteze care trebuie verificate ulterior prin măsurători.

### 5.1. Diagrama contextului sistemului

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#000000", "primaryBorderColor": "#000000", "lineColor": "#000000"}}}%%
flowchart TB

    U["Utilizator autentificat\nActor uman"]

    D["Personal Investment Dashboard\nSistem central"]

    M["Market Data Provider\nSistem extern"]

    U -->|"Consultă piața și gestionează Watchlist"| D

    D -->|"Prezintă informațiile financiare"| U

    D -->|"Solicită date financiare"| M

    M -->|"Furnizează prețuri și istoric"| D

    classDef bw fill:#ffffff,stroke:#000000,color:#000000;
    class U,D,M bw;
    linkStyle default stroke:#000000,color:#000000;
```

Diagrama prezintă numai actorul uman, produsul central și sistemul extern.

### 5.2. Tabelul potențialelor blocaje

| Calitate | Blocaj potențial | Dovezi din laborator | Efect posibil | Ce trebuie măsurat |
|---|---|---|---|---|
| Latență | Procesarea cererilor de preț | 6000 RPS pentru 30.000 de utilizatori | Depășirea țintei de 500 ms sau 2 secunde | Latența P50, P95 și P99 |
| Consistență | Întârzierea sincronizării și actualizarea Watchlist | Furnizorul are o întârziere estimată de 15 minute | Prețuri învechite sau liste neactualizate | Vechimea cotațiilor și rezultatul primei citiri după modificare |
| Throughput | Creșterea traficului la deschiderea pieței | Capacitate necesară de 10296 RPS | Acumularea cererilor și scăderea capacității de procesare | RPS primite, RPS finalizate și rata erorilor |
| Disponibilitate | Indisponibilitatea furnizorului extern | Dependența de datele furnizorului și ținta de 99,99% | Imposibilitatea furnizării informațiilor actuale | Durata întreruperilor și disponibilitatea datelor |

### 5.3. Blocajul de latență

Operația Stock price generează aproximativ 75,76% din traficul constant.

Pentru 30.000 de utilizatori, această operație poate genera 6.000 de cereri pe secundă.

Volumul ridicat poate determina creșterea timpului de răspuns.

Dacă timpul P95 depășește 500 ms, obiectivul specific consultării prețurilor nu mai este respectat.

Dacă timpul P95 depășește două secunde, nici obiectivul general de latență nu mai este respectat.

Pentru confirmarea ipotezei trebuie măsurate:

- Latența P50.
- Latența P95.
- Latența P99.
- Numărul cererilor care depășesc două secunde.
- Proporția rezultatelor corecte.

### 5.4. Blocajul de consistență

Dashboard-ul depinde de datele financiare furnizate de un sistem extern.

Întârzierea normală a acestora este estimată la 15 minute.

Dacă sincronizarea întârzie suplimentar, informațiile pot depăși limita maximă de 30 de minute.

În această situație, produsul trebuie să marcheze prețul ca indisponibil.

Un alt risc este reprezentat de modificările listei Watchlist.

Dacă după confirmarea unei modificări următoarea citire afișează starea anterioară, cerința de consistență este încălcată.

Pentru verificare trebuie măsurate:

- Vechimea cotațiilor.
- Întârzierea sincronizării.
- Procentul instrumentelor cu preț indisponibil.
- Corectitudinea citirilor după modificări confirmate.

### 5.5. Blocajul capacității de procesare

La deschiderea pieței, traficul crește de la 7920 RPS la 9360 RPS, pentru 30.000 de utilizatori.

După adăugarea rezervei de 10%, capacitatea necesară este de 10296 RPS.

Creșterea rapidă a volumului poate determina acumularea cererilor și reducerea numărului de operații finalizate corect.

Pentru verificarea ipotezei trebuie măsurate:

- Numărul cererilor primite pe secundă.
- Numărul cererilor finalizate corect pe secundă.
- Numărul cererilor respinse.
- Rata erorilor.
- Latența în timpul creșterii traficului.

Testele trebuie să reproducă toate cele șase tipuri de citiri în proporțiile estimate.

### 5.6. Blocajul de disponibilitate

Furnizorul Market Data Provider reprezintă o dependență externă importantă.

În cazul unei întreruperi, produsul poate să nu mai primească informații actualizate.

Dashboard-ul poate afișa ultimul rezultat cunoscut numai în limitele de actualitate stabilite.

După depășirea limitei, prețurile devin indisponibile.

Mesajul de indisponibilitate informează corect utilizatorul, dar nu înseamnă că operația de obținere a prețului a reușit.

Ținta de disponibilitate de 99,99% permite numai 51,48 secunde de indisponibilitate în cele 143 de ore bursiere estimate.

Pentru verificarea ipotezei trebuie măsurate:

- Durata întreruperilor furnizorului.
- Durata indisponibilității Dashboard-ului.
- Proporția instrumentelor afectate.
- Disponibilitatea în timpul și în afara sesiunilor.
- Timpul necesar revenirii la funcționarea normală.

### 5.7. Concluzia analizei blocajelor

Rezultatele indică mai multe riscuri potențiale:

- Consultarea frecventă a prețurilor.
- Creșterea traficului la deschiderea pieței.
- Întârzierile furnizorului extern.
- Necesitatea respectării consistenței datelor personale.

Aceste riscuri trebuie verificate prin teste și măsurători înainte de selectarea arhitecturii interne.

Estimările nu demonstrează existența unor blocaje reale și nu impun utilizarea unor tehnologii specifice.

---

## 6. Concluzie generală

În cadrul lucrării de laborator nr. 2 au fost definite cerințele măsurabile de calitate pentru Personal Investment Dashboard.

Au fost analizate latența, disponibilitatea, consistența și capacitatea de procesare.

Au fost calculate volumele de trafic pentru trei niveluri de utilizare, atât în condiții normale, cât și la deschiderea pieței financiare.

Rezultatele sunt:

| Indicator | Valoare |
|---|---:|
| Trafic constant – 300 utilizatori | 79,2 RPS |
| Trafic constant – 3.000 utilizatori | 792 RPS |
| Trafic constant – 30.000 utilizatori | 7920 RPS |
| Capacitate maximă – 300 utilizatori | 103 RPS |
| Capacitate maximă – 3.000 utilizatori | 1030 RPS |
| Capacitate maximă – 30.000 utilizatori | 10296 RPS |
| Instrumente financiare estimate | 4000 |
| Spațiu brut inițial | 0,74 MB |
| Creștere per sesiune bursieră | 0,08 MB |
| Spațiu brut după un an | 20,90 MB |

Cercetarea produselor financiare și a statisticilor de piață a permis definirea instrumentelor acceptate și estimarea volumului de date necesar produsului.

Rezultatele obținute constituie baza pentru etapele ulterioare de proiectare, dimensionare și verificare a sistemului.

---

## 7. Lista de verificare

- [x] Au fost definite cerințe măsurabile pentru toate cele patru caracteristici de calitate.
- [x] Au fost stabilite și justificate obiectivele de disponibilitate.
- [x] A fost calculat timpul permis de indisponibilitate.
- [x] Au fost calculate valorile Steady RPS pentru toate cele trei niveluri.
- [x] Au fost calculate valorile Market-open RPS.
- [x] A fost aplicată rezerva de capacitate de 10%.
- [x] A fost rotunjită numai capacitatea finală.
- [x] A fost definit conceptul Stock.
- [x] Au fost indicate sursele cercetării.
- [x] A fost estimat numărul de instrumente financiare.
- [x] Au fost estimate dimensiunile înregistrărilor.
- [x] A fost calculat spațiul inițial, zilnic și anual.
- [x] Au fost analizate blocajele potențiale pentru fiecare caracteristică de calitate.
- [x] Au fost precizate ipotezele și limitările.
- [x] Nu a fost selectată arhitectura internă a sistemului.
- [ ] Cercetarea a fost demonstrată prin capturi de ecran sau live.

---

## 8. Bibliografie

1. [Lecture 3 – Quality Requirements, Workload and Capacity](https://github.com/iuliik027/system-design-labs/blob/main/lectures/lecture-03-quality-requirements-workload-and-capacity.md)

2. [Investor.gov – Stocks](https://www.investor.gov/introduction-investing/investing-basics/investment-products/stocks)

3. [World Bank – Listed domestic companies, United States](https://data.worldbank.org/indicator/CM.MKT.LDOM.NO?locations=US)

4. [NYSE – Hours and Calendars](https://www.nyse.com/markets/hours-calendars)

5. [C4 Model – System Context Diagram](https://c4model.com/diagrams/system-context)
