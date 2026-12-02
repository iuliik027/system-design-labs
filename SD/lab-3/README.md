
# Lucrare de laborator nr. 3

## Definirea limitelor și arhitecturii Dashboard-ului

**Produs:** Personal Investment Dashboard

## Scopul lucrării

Scopul lucrării constă în proiectarea arhitecturii conceptuale a produsului Personal Investment Dashboard, utilizând modelul C4 și diagramele de secvență realizate în Mermaid.

În cadrul lucrării sunt elaborate șase diagrame:

1. System Context Diagram.
2. Container Diagram.
3. Component Diagram.
4. Sequence Diagram – Sincronizarea datelor de piață.
5. Sequence Diagram – Citirea prețului unui Stock.
6. Sequence Diagram – Modificarea listei private Watchlist.

Lucrarea continuă rezultatele laboratoarelor nr. 1 și nr. 2 și utilizează metodologia prezentată în prelegerea nr. 4.

---

## Date inițiale

Utilizatorul autentificat poate efectua următoarele operații:

- Consultarea informațiilor generale despre piață.
- Filtrarea instrumentelor financiare.
- Căutarea acțiunilor.
- Consultarea prețurilor.
- Consultarea istoricului prețurilor.
- Gestionarea listei private Watchlist.

Furnizorul extern Market Data Provider oferă informații financiare cu o întârziere estimată de 15 minute.

Furnizorul poate transmite date invalide, poate limita numărul solicitărilor sau poate deveni temporar indisponibil.

### Rezultatele laboratorului nr. 2

| Indicator | 300 utilizatori | 3.000 utilizatori | 30.000 utilizatori |
|---|---:|---:|---:|
| Trafic constant (RPS) | 79,2 | 792 | 7920 |
| Trafic la deschiderea pieței | 93,6 | 936 | 9360 |
| Rezervă de capacitate | 9,36 | 93,6 | 936 |
| Capacitate finală (RPS) | 103 | 1030 | 10296 |

### Cerințe de calitate preluate

| Caracteristică | Obiectiv |
|---|---|
| Latența generală P95 | Maximum 2 secunde |
| Latența P95 pentru Stock price | Maximum 500 ms |
| Disponibilitate în timpul sesiunii bursiere | 99,99% |
| Disponibilitate în afara sesiunii | 99,9% |
| Întârzierea estimată a furnizorului | 15 minute |
| Vechimea maximă acceptată în timpul sesiunii | 30 de minute |
| Capacitatea maximă estimată | 10296 RPS |
| Consistența Watchlist | Următoarea citire reflectă modificarea confirmată |
| Instrumente financiare estimate | 4000 |
| Retenția istoricului | Un an |

Aceste valori reprezintă obiective de proiectare, care urmează să fie verificate prin teste de performanță.

---

## 1. Diagrama System Context

### 1.1. Descriere

Diagrama System Context reprezintă nivelul superior al modelului C4.

Aceasta evidențiază produsul analizat, actorii umani și sistemele externe care interacționează direct cu produsul.

La acest nivel nu sunt reprezentate aplicațiile interne, componentele sau bazele de date.

### 1.2. Elementele sistemului

| Element | Tip | Responsabilitate |
|---|---|---|
| User | Actor uman | Consultă informațiile financiare și gestionează lista personală Watchlist. |
| Personal Investment Dashboard | Sistem software | Monitorizează instrumentele financiare și gestionează datele personale de urmărire. |
| Market Data Provider | Sistem extern | Furnizează informații despre instrumentele financiare, prețuri și istoric. |

### 1.3. Reprezentarea grafică

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#000000", "primaryBorderColor": "#000000", "lineColor": "#000000", "edgeLabelBackground": "#ffffff"}}}%%
flowchart LR

    U["User<br/>Persoana autentificata"]

    D["Personal Investment Dashboard<br/>Sistem software"]

    P["Market Data Provider<br/>Sistem extern"]

    U -->|"Consulta piata si gestioneaza Watchlist"| D

    D -->|"Prezinta preturi, istoric si rezultate"| U

    D -->|"Solicita informatii financiare"| P

    P -->|"Furnizeaza date de piata"| D

    classDef bw fill:#ffffff,stroke:#000000,color:#000000,stroke-width:2px;
    class U,D,P bw;
    linkStyle default stroke:#000000,color:#000000;
```

**Figura 1.** Diagrama System Context.

### 1.4. Limitele sistemului

În interiorul sistemului sunt incluse:

- Prezentarea informațiilor de piață.
- Identificarea utilizatorului.
- Verificarea drepturilor de acces.
- Gestionarea listei private Watchlist.
- Sincronizarea informațiilor financiare.
- Validarea și stocarea datelor acceptate.
- Tratarea rezultatelor indisponibile.

În exteriorul sistemului se află:

- Utilizatorul.
- Market Data Provider.
- Procesele externe de formare și actualizare a prețurilor bursiere.

Dashboard-ul nu controlează prețurile instrumentelor financiare și nu poate elimina întârzierea furnizorului.

---

## 2. Diagrama Container

### 2.1. Descompunerea sistemului

Diagrama Container prezintă aplicațiile și depozitele de date necesare funcționării produsului.

Pentru prima versiune sunt selectate patru containere.

| Container | Tip | Responsabilitate principală |
|---|---|---|
| Dashboard Application | Aplicație server | Procesează cererile utilizatorilor și prezintă rezultatele. |
| Market Data Collector | Aplicație de fundal | Sincronizează și validează datele furnizorului. |
| Market Data Store | Depozit de date | Păstrează informațiile financiare acceptate. |
| User Data Store | Depozit de date | Păstrează identitatea, sesiunile și listele private Watchlist. |

Dashboard Application oferă și interfața web a produsului, fără a introduce o aplicație client separată.

Nu sunt introduse containere suplimentare pentru fiecare funcționalitate.

### 2.2. Reprezentarea grafică

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#000000", "primaryBorderColor": "#000000", "lineColor": "#000000", "clusterBkg": "#ffffff", "clusterBorder": "#000000", "edgeLabelBackground": "#ffffff"}}}%%
flowchart LR

    U["User<br/>Actor uman"]

    P["Market Data Provider<br/>Sistem extern"]

    subgraph SYSTEM["Personal Investment Dashboard"]

        APP["Dashboard Application<br/>Aplicatie server"]

        COL["Market Data Collector<br/>Aplicatie de fundal"]

        MDS[("Market Data Store<br/>Date financiare acceptate")]

        UDS[("User Data Store<br/>Identitate si Watchlist")]

        APP -->|"Citeste datele financiare acceptate"| MDS

        APP -->|"Verifica identitatea si gestioneaza Watchlist"| UDS

        COL -->|"Citeste progresul si salveaza date validate"| MDS

    end

    U -->|"Trimite cereri autentificate"| APP

    APP -->|"Prezinta rezultatele"| U

    COL -->|"Solicita date cu acreditari server"| P

    P -->|"Returneaza date sau rezultate de eroare"| COL

    classDef bw fill:#ffffff,stroke:#000000,color:#000000,stroke-width:2px;
    class U,P,APP,COL,MDS,UDS bw;
    style SYSTEM fill:#ffffff,stroke:#000000,stroke-width:2px;
    linkStyle default stroke:#000000,color:#000000;
```

**Figura 2.** Diagrama Container.

### 2.3. Descrierea containerelor

#### Dashboard Application

Reprezintă aplicația principală utilizată pentru procesarea cererilor utilizatorilor.

Responsabilitățile sale sunt:

- Verificarea identității.
- Validarea cererilor.
- Consultarea datelor financiare.
- Gestionarea listei Watchlist.
- Prezentarea rezultatelor și mesajelor de eroare.

#### Market Data Collector

Reprezintă aplicația responsabilă pentru preluarea și sincronizarea informațiilor financiare.

Aceasta realizează:

- Pornirea operațiilor de sincronizare.
- Comunicarea cu Market Data Provider.
- Respectarea limitelor furnizorului.
- Validarea informațiilor primite.
- Salvarea datelor acceptate.
- Gestionarea erorilor de sincronizare.

Acreditările furnizorului sunt păstrate exclusiv în mediul server al colectorului.

#### Market Data Store

Păstrează următoarele informații:

- Identificatorii instrumentelor financiare.
- Simbolurile și denumirile companiilor.
- Bursa și moneda.
- Sectorul economic.
- Ultimele prețuri.
- Momentele cotațiilor.
- Istoricul prețurilor.
- Prețurile de închidere precedente.
- Progresul sincronizării.

Estimarea datelor brute de piață, realizată în laboratorul nr. 2, este de 20,90 MB pentru un an.

Metadatele suplimentare de sincronizare nu sunt incluse în această estimare.

#### User Data Store

Păstrează:

- Identificatorii utilizatorilor.
- Informațiile necesare verificării identității.
- Sesiunile utilizatorilor.
- Listele private Watchlist.
- Relațiile dintre proprietari și instrumentele urmărite.

Datele personale sunt separate logic de datele financiare publice.

### 2.4. Justificarea arhitecturii

În laboratorul nr. 2 a fost estimat un trafic constant de 7920 RPS pentru 30.000 de utilizatori simultani.

Dintre acestea, 6000 RPS sunt generate de consultarea prețurilor.

Pentru a evita transmiterea fiecărei cereri către furnizor, a fost selectată sincronizarea datelor în fundal.

Fluxul de citire este separat de fluxul de sincronizare.

Avantajele acestei decizii:

- Reducerea dependenței directe de timpul de răspuns al furnizorului.
- Reutilizarea informațiilor deja acceptate.
- Evitarea generării unei cereri externe pentru fiecare citire.
- Separarea erorilor furnizorului de procesarea cererilor utilizatorilor.

Dezavantajul principal este faptul că informațiile pot deveni învechite între operațiile de sincronizare.

În prima versiune nu se declanșează sincronizări la cererea utilizatorului.

Aceasta este o variantă mai simplă decât modelul combinat de sincronizare periodică și la cerere prezentat în prelegerea nr. 4.

Dacă datele lipsesc sau sunt prea vechi, utilizatorul primește un rezultat de indisponibilitate.

Alegerea minimizează influența furnizorului asupra latenței citirilor, dar poate reduce disponibilitatea datelor actualizate.

Nu se afirmă că arhitectura poate suporta deja 10296 RPS. Această capacitate trebuie demonstrată ulterior.

---

## 3. Diagrama Component

### 3.1. Descompunerea Dashboard Application

Diagrama Component deschide exclusiv containerul Dashboard Application.

Celelalte containere rămân reprezentate ca entități separate.

Componentele nu reprezintă aplicații independente și nu sunt proiectate ca servicii separate.

### 3.2. Componentele aplicației

| Componentă | Responsabilitate |
|---|---|
| Request Handler | Primește cererile și coordonează răspunsurile către utilizator. |
| Identity Component | Verifică identitatea și validitatea sesiunii utilizatorului. |
| Market Browse Component | Procesează Overview, Filter și Search. |
| Stock Price Component | Citește prețurile și verifică actualitatea acestora. |
| History Component | Returnează istoricul instrumentelor financiare. |
| Watchlist Component | Verifică proprietarul și gestionează lista privată. |

### 3.3. Reprezentarea grafică

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#000000", "primaryBorderColor": "#000000", "lineColor": "#000000", "clusterBkg": "#ffffff", "clusterBorder": "#000000", "edgeLabelBackground": "#ffffff"}}}%%
flowchart LR

    U["User"]

    MDS[("Market Data Store")]

    UDS[("User Data Store")]

    subgraph APP["Dashboard Application"]

        R["Request Handler"]

        I["Identity Component"]

        B["Market Browse Component"]

        S["Stock Price Component"]

        H["History Component"]

        W["Watchlist Component"]

        R -->|"Verifica sesiunea"| I

        R -->|"Directioneaza Overview, Filter si Search"| B

        R -->|"Directioneaza citirea pretului"| S

        R -->|"Directioneaza citirea istoricului"| H

        R -->|"Directioneaza operatiile Watchlist"| W

    end

    U -->|"Trimite cereri"| R

    R -->|"Returneaza rezultate"| U

    I -->|"Citeste identitatea si sesiunea"| UDS

    B -->|"Citeste catalogul si cotatiile"| MDS

    S -->|"Citeste pretul si momentul cotatiei"| MDS

    H -->|"Citeste istoricul disponibil"| MDS

    W -->|"Verifica instrumentele acceptate si citeste preturi"| MDS

    W -->|"Verifica proprietarul si modifica lista"| UDS

    classDef bw fill:#ffffff,stroke:#000000,color:#000000,stroke-width:2px;
    class U,MDS,UDS,R,I,B,S,H,W bw;
    style APP fill:#ffffff,stroke:#000000,stroke-width:2px;
    linkStyle default stroke:#000000,color:#000000;
```

**Figura 3.** Diagrama Component.

### 3.4. Descrierea componentelor

#### Request Handler

Primește cererile utilizatorului și asigură transmiterea acestora către componenta responsabilă.

Returnează rezultate normale, mesaje de respingere sau mesaje de indisponibilitate.

#### Identity Component

Verifică identitatea utilizatorului și validitatea sesiunii.

O cerere neautentificată nu este transmisă către componentele care gestionează operațiile protejate.

#### Market Browse Component

Permite:

- Consultarea informațiilor generale despre piață.
- Filtrarea instrumentelor.
- Căutarea după simbol și denumire.

Utilizează informațiile financiare acceptate din Market Data Store.

#### Stock Price Component

Permite consultarea ultimului preț disponibil al unui instrument.

Verifică:

- Validitatea identificatorului Stock.
- Existența instrumentului.
- Starea instrumentului.
- Disponibilitatea prețului.
- Momentul cotației.
- Limitele de actualitate.

#### History Component

Gestionează consultarea istoricului prețurilor.

Verifică intervalul solicitat și returnează datele disponibile pentru perioada de retenție.

#### Watchlist Component

Gestionează lista privată a utilizatorului.

Verifică identitatea transmisă de Request Handler, proprietarul resursei și validitatea instrumentului.

Permisiunea este verificată înainte de efectuarea modificării.

Succesul este confirmat numai după salvarea persistentă a modificării.

---

## 4. Diagrame de secvență

Diagramele de secvență reprezintă ordinea interacțiunilor dintre actorii, containerele și componentele sistemului.

Sunt utilizate blocuri alt pentru reprezentarea comportamentului normal și a situațiilor alternative.

---

## 4.A. Sincronizarea datelor de piață

### Scop

Preluarea, validarea și salvarea informațiilor financiare furnizate de Market Data Provider.

Sincronizarea este realizată independent de cererile utilizatorilor.

### Diagrama de secvență

```mermaid
%%{init: {"theme": "base", "themeVariables": {"actorBkg": "#ffffff", "actorBorder": "#000000", "actorTextColor": "#000000", "actorLineColor": "#000000", "signalColor": "#000000", "signalTextColor": "#000000", "labelBoxBkgColor": "#ffffff", "labelBoxBorderColor": "#000000", "labelTextColor": "#000000", "loopTextColor": "#000000", "noteBkgColor": "#ffffff", "noteBorderColor": "#000000", "noteTextColor": "#000000", "activationBkgColor": "#ffffff", "activationBorderColor": "#000000"}}}%%
sequenceDiagram

    participant C as Market Data Collector
    participant P as Market Data Provider
    participant M as Market Data Store

    Note over C: Declansare periodica a sincronizarii

    C->>M: Citeste starea si progresul sincronizarii

    M-->>C: Ultimul progres sau eroare

    alt Starea poate fi citita si sincronizarea este permisa

        C->>C: Rezerva executia pentru lotul solicitat

        Note over C: Acreditarile furnizorului raman pe server

        C->>P: Solicita un lot de date financiare

        alt Furnizorul returneaza date

            P-->>C: Date financiare si momentele cotatiilor

            C->>C: Valideaza instrumentele, valorile si timpul

            alt Lot valid

                C->>M: Salveaza atomic datele acceptate si progresul

                alt Salvare confirmata

                    M-->>C: Date si progres salvate

                    Note over C,M: Datele devin disponibile pentru citirile ulterioare

                else Salvare esuata

                    M-->>C: Eroare de stocare

                    C->>C: Inregistreaza esecul si planifica reincercarea

                    Note over M: Datele acceptate anterior sunt pastrate

                end

            else Lot invalid

                C->>C: Respinge lotul si inregistreaza motivul

                Note over C,M: Datele anterioare nu sunt suprascrise

            end

        else Limita de cereri depasita

            P-->>C: Rate limit si timpul permis pentru reluare

            C->>C: Amana urmatoarea incercare

            Note over M: Pastreaza datele acceptate anterior

        else Timeout sau furnizor indisponibil

            Note over C,P: Nu exista un rezultat valid in timpul permis

            C->>C: Inregistreaza esecul si aplica o pauza

            Note over M: Pastreaza datele acceptate anterior

        end

        C->>C: Elibereaza rezervarea sincronizarii

    else Sincronizare deja activa sau amanata

        Note over C: Nu porneste o sincronizare duplicata

    else Starea sincronizarii nu poate fi citita

        C->>C: Amana sincronizarea si inregistreaza eroarea

    end
```

**Figura 4.** Diagrama sincronizării datelor de piață.

### Ipoteze inițiale

- Există un singur proces activ Market Data Collector.
- Ultimele prețuri sunt sincronizate o dată pe minut în timpul sesiunii, dacă limitele furnizorului permit.
- Datele de referință sunt sincronizate zilnic.
- Istoricul zilnic este sincronizat după închiderea sesiunii.
- Fiecare lot are o identitate determinată de furnizor, tipul datelor și intervalul solicitat.
- Pentru același lot nu se pornesc sincronizări simultane duplicate.
- Acreditările furnizorului nu sunt transmise utilizatorului.

### Validarea datelor

Înainte de salvare sunt efectuate următoarele verificări:

| Verificare | Condiție |
|---|---|
| Instrument financiar | Aparține catalogului acceptat sau este o referință nouă validă din piața acceptată. |
| Simbol | Este prezent și identificabil. |
| Monedă | Este USD. |
| Preț | Este numeric, finit și strict pozitiv. |
| Momentul cotației | Este valid și nu depășește toleranța de timp acceptată. |
| Ordinea actualizărilor | O cotație mai veche nu suprascrie una mai nouă. |
| Câmpuri obligatorii | Sunt prezente și respectă formatul așteptat. |

Un lot invalid este respins integral în această versiune.

Această decizie simplifică tratarea progresului, dar poate întârzia actualizarea unor înregistrări valide din același lot.

### Tratarea erorilor

| Situație | Comportament |
|---|---|
| Date valide | Sunt salvate împreună cu progresul sincronizării. |
| Date invalide | Lotul este respins. |
| Rate limit | Următoarea cerere este amânată conform limitei comunicate. |
| Timeout | Operația este întreruptă și reprogramată. |
| Eroare de stocare | Salvarea neconfirmată nu este declarată reușită. |
| Sincronizare duplicată | Nu este pornită a doua execuție pentru același lot. |

Datele acceptate anterior rămân disponibile în limitele de actualitate definite.

Eșecul sincronizării nu modifică artificial momentul cotației.

Dacă datele depășesc limita de 30 de minute în timpul sesiunii bursiere, acestea sunt considerate indisponibile pentru citirile de preț curent.

---

## 4.B. Citirea prețului unui Stock

### Scop

Prezentarea ultimului preț acceptat al instrumentului financiar solicitat de utilizator.

Fluxul trebuie să verifice identitatea, validitatea cererii și actualitatea informațiilor.

### Diagrama de secvență

```mermaid
%%{init: {"theme": "base", "themeVariables": {"actorBkg": "#ffffff", "actorBorder": "#000000", "actorTextColor": "#000000", "actorLineColor": "#000000", "signalColor": "#000000", "signalTextColor": "#000000", "labelBoxBkgColor": "#ffffff", "labelBoxBorderColor": "#000000", "labelTextColor": "#000000", "loopTextColor": "#000000", "noteBkgColor": "#ffffff", "noteBorderColor": "#000000", "noteTextColor": "#000000"}}}%%
sequenceDiagram

    actor U as User
    participant R as Request Handler
    participant I as Identity Component
    participant D as User Data Store
    participant S as Stock Price Component
    participant M as Market Data Store

    U->>R: Solicita pretul unui Stock

    R->>I: Verifica identitatea si sesiunea

    I->>D: Citeste informatiile sesiunii

    D-->>I: Sesiune valida, invalida sau eroare

    I-->>R: Rezultatul autentificarii

    alt Identitate valida

        R->>S: Solicita pretul instrumentului

        S->>S: Valideaza identificatorul Stock

        alt Identificator valid

            S->>M: Citeste instrumentul, pretul si timpul cotatiei

            M-->>S: Date acceptate, rezultat lipsa sau eroare

            alt Instrument inexistent sau neacceptat

                S-->>R: Instrument indisponibil sau neacceptat

            else Pret lipsa

                S-->>R: Pret indisponibil, nu zero

            else Eroare de stocare

                S-->>R: Date temporar indisponibile

            else Pret disponibil

                S->>S: Verifica vechimea si starea pietei

                alt Piata deschisa si vechime peste 30 minute

                    S-->>R: Pret indisponibil din cauza vechimii

                else Piata deschisa si vechime intre 15 si 30 minute

                    S-->>R: Pret cu avertizare de intarziere suplimentara

                else Piata deschisa si vechime de maximum 15 minute

                    S-->>R: Pret si momentul cotatiei

                else Piata inchisa si inchidere confirmata

                    S-->>R: Ultimul pret de inchidere si data

                else Actualitatea nu poate fi confirmata

                    S-->>R: Pret indisponibil

                end

            end

        else Identificator invalid

            S-->>R: Cerere respinsa

        end

        R-->>U: Afiseaza rezultatul sau mesajul corespunzator

    else Identitate invalida

        R-->>U: Autentificare necesara

    else Verificarea identitatii indisponibila

        R-->>U: Operatie temporar indisponibila

    end

    Note over U,M: Citirea nu genereaza o cerere catre furnizor
```

**Figura 5.** Diagrama citirii prețului unui Stock.

### Ipoteze inițiale

- Utilizatorul transmite o cerere care conține identificatorul instrumentului.
- Market Data Collector sincronizează informațiile independent.
- Dashboard Application citește numai datele acceptate.
- O cerere de citire nu declanșează o nouă cerere către Market Data Provider.
- Limita generală de așteptare este de două secunde.
- Ținta P95 pentru Stock price este de 500 ms.

### Reguli privind actualitatea datelor

Formula utilizată:

    Vechime = momentul curent - momentul cotatiei furnizorului

| Vechimea datelor | Rezultatul prezentat în timpul sesiunii |
|---|---|
| Maximum 15 minute | Preț cu momentul cotației și întârzierea disponibilă. |
| Peste 15 și maximum 30 minute | Preț marcat vizibil ca întârziat suplimentar. |
| Peste 30 minute | Preț indisponibil. |
| Preț lipsă | Preț indisponibil, nu zero. |
| Eroare de stocare | Informație temporar indisponibilă. |

În afara orelor de tranzacționare poate fi prezentată ultima închidere confirmată, împreună cu starea pieței și data sesiunii.

Dacă nu poate fi confirmată ultima închidere necesară, rezultatul este marcat ca indisponibil.

### Justificarea fluxului

Separarea citirilor de sincronizare permite reutilizarea unui rezultat financiar de către mai mulți utilizatori.

În cazul a 30.000 de utilizatori simultani, operația Stock price generează aproximativ 6000 RPS.

Aceste cereri sunt procesate folosind Market Data Store, fără a presupune existența a 6000 de cereri externe pe secundă.

În cazul depășirii limitei generale de două secunde, utilizatorul primește un mesaj de indisponibilitate temporară.

Un răspuns rapid cu eroare nu este contabilizat ca o citire corectă a prețului.

---

## 4.C. Modificarea listei private Watchlist

### Scop

Permiterea adăugării și eliminării instrumentelor financiare din lista personală Watchlist.

Modificările trebuie efectuate numai de proprietarul listei.

### Diagrama de secvență

```mermaid
%%{init: {"theme": "base", "themeVariables": {"actorBkg": "#ffffff", "actorBorder": "#000000", "actorTextColor": "#000000", "actorLineColor": "#000000", "signalColor": "#000000", "signalTextColor": "#000000", "labelBoxBkgColor": "#ffffff", "labelBoxBorderColor": "#000000", "labelTextColor": "#000000", "loopTextColor": "#000000", "noteBkgColor": "#ffffff", "noteBorderColor": "#000000", "noteTextColor": "#000000"}}}%%
sequenceDiagram

    actor U as User
    participant R as Request Handler
    participant I as Identity Component
    participant W as Watchlist Component
    participant D as User Data Store
    participant M as Market Data Store

    U->>R: Solicita adaugarea sau eliminarea unui Stock

    R->>I: Verifica identitatea utilizatorului

    I->>D: Verifica sesiunea

    D-->>I: Identitate valida, invalida sau eroare

    I-->>R: Rezultatul verificarii

    alt Identitate valida

        R->>W: Transmite identitatea verificata si actiunea

        W->>W: Valideaza actiunea si identificatorii

        alt Cerere valida

            W->>D: Verifica proprietarul listei

            D-->>W: Proprietar sau rezultat de eroare

            alt Utilizatorul este proprietarul

                opt Actiunea este adaugarea unui Stock

                    W->>M: Verifica instrumentul acceptat

                    M-->>W: Valid, neacceptat sau indisponibil

                end

                alt Instrument valid sau actiune de eliminare

                    W->>D: Salveaza modificarea conditionat de proprietar

                    alt Salvare confirmata

                        D-->>W: Modificare persistenta confirmata

                        Note over W,D: Punctul de confirmare a succesului

                        W-->>R: Modificare reusita

                        R-->>U: Afiseaza confirmarea

                        U->>R: Solicita din nou lista Watchlist

                        R->>I: Verifica din nou sesiunea

                        I->>D: Citeste sesiunea

                        D-->>I: Rezultatul sesiunii

                        I-->>R: Rezultatul autentificarii

                        alt Sesiune valida

                            R->>W: Solicita lista utilizatorului verificat

                            W->>D: Citeste lista dupa salvarea confirmata

                            alt Citire reusita

                                D-->>W: Lista actualizata

                                W-->>R: Lista actualizata

                                R-->>U: Afiseaza modificarea confirmata

                            else Citirea esueaza

                                D-->>W: Eroare de stocare

                                W-->>R: Lista temporar indisponibila

                                R-->>U: Afiseaza indisponibilitatea

                            end

                        else Sesiune invalida sau indisponibila

                            R-->>U: Respinge citirea protejata

                        end

                    else Salvare esuata sau neconfirmata

                        D-->>W: Eroare sau rezultat necunoscut

                        W-->>R: Modificare neconfirmata

                        R-->>U: Succesul nu poate fi confirmat

                    end

                else Instrument neacceptat

                    W-->>R: Respinge instrumentul

                    R-->>U: Afiseaza motivul respingerii

                else Verificarea instrumentului indisponibila

                    W-->>R: Modificare temporar indisponibila

                    R-->>U: Afiseaza eroarea temporara

                end

            else Utilizatorul nu este proprietarul

                W-->>R: Acces neautorizat

                R-->>U: Modificare respinsa

            else Proprietarul nu poate fi verificat

                W-->>R: Verificare indisponibila

                R-->>U: Modificare temporar indisponibila

            end

        else Cerere invalida

            W-->>R: Date invalide

            R-->>U: Afiseaza motivul respingerii

        end

    else Identitate invalida

        R-->>U: Autentificare necesara

    else Verificarea identitatii indisponibila

        R-->>U: Operatie temporar indisponibila

    end
```

**Figura 6.** Diagrama modificării listei private Watchlist.

### Ipoteze inițiale

- Fiecare utilizator dispune de o listă privată.
- Identitatea este stabilită prin verificarea sesiunii.
- Identitatea transmisă direct de utilizator nu este considerată o dovadă de autorizare.
- Modificările sunt permise numai proprietarului listei.
- Verificarea proprietarului este efectuată înaintea modificării.
- Operația de salvare verifică din nou condiția de proprietate.
- Adăugarea repetată a aceluiași instrument nu creează duplicate.
- Eliminarea unui instrument deja absent nu modifică alte elemente ale listei.

### Reguli de securitate

| Verificare | Comportament |
|---|---|
| Identitate validă | Cererea poate fi analizată în continuare. |
| Identitate invalidă | Cererea este respinsă. |
| Proprietar valid | Modificarea este permisă. |
| Proprietar diferit | Modificarea este respinsă. |
| Instrument neacceptat | Adăugarea este respinsă. |
| Eroare de stocare | Succesul nu este confirmat. |

Autentificarea stabilește cine este utilizatorul.

Autorizarea stabilește dacă utilizatorul are dreptul să modifice resursa solicitată.

Autentificarea reușită nu garantează automat accesul la orice listă Watchlist.

### Punctul de confirmare a succesului

Modificarea este considerată reușită exclusiv după confirmarea salvării persistente în User Data Store.

Dacă sistemul de stocare nu confirmă rezultatul, Dashboard Application nu transmite un mesaj de succes.

O eroare de comunicare poate însemna că rezultatul salvării este necunoscut.

În această situație, utilizatorul este informat că modificarea nu a putut fi confirmată și poate reciti lista pentru verificare.

### Consistența după modificare

După adăugarea confirmată a unui Stock, următoarea citire reușită trebuie să conțină instrumentul respectiv.

După eliminarea confirmată a unui Stock, următoarea citire reușită nu trebuie să mai conțină instrumentul eliminat.

Această regulă este aplicabilă în lipsa unei modificări ulterioare.

Lista trebuie citită dintr-o stare care include modificarea confirmată, nu dintr-o copie depășită.

Dacă citirea eșuează, produsul afișează indisponibilitatea și nu prezintă o listă veche ca fiind actuală.

---

## 5. Verificarea arhitecturii

### 5.1. Asocierea cerințelor cu elementele arhitecturii

| Cerință | Element responsabil |
|---|---|
| Verificarea identității | Identity Component |
| Consultarea pieței | Market Browse Component |
| Filtrarea instrumentelor | Market Browse Component |
| Căutarea instrumentelor | Market Browse Component |
| Consultarea prețurilor | Stock Price Component |
| Consultarea istoricului | History Component |
| Gestionarea listei private | Watchlist Component |
| Sincronizarea datelor | Market Data Collector |
| Stocarea datelor financiare | Market Data Store |
| Stocarea datelor personale | User Data Store |
| Returnarea rezultatelor | Request Handler |

### 5.2. Verificarea scenariilor

| Nr. | Scenariu | Rezultat așteptat |
|---|---|---|
| 1 | Furnizorul transmite date valide | Datele sunt salvate și devin disponibile. |
| 2 | Furnizorul transmite date invalide | Lotul este respins. |
| 3 | Furnizorul limitează cererile | Sincronizarea este amânată. |
| 4 | Furnizorul nu răspunde | Datele acceptate anterior sunt păstrate. |
| 5 | Salvarea datelor financiare eșuează | Sincronizarea nu este declarată reușită. |
| 6 | Utilizatorul solicită un preț valid | Este prezentat prețul și momentul cotației. |
| 7 | Prețul lipsește | Este afișat mesajul de indisponibilitate. |
| 8 | Prețul depășește limita de actualitate | Prețul curent este indisponibil. |
| 9 | Market Data Store este indisponibil | Cererea primește un rezultat de eroare. |
| 10 | Sesiunea utilizatorului este invalidă | Cererea protejată este respinsă. |
| 11 | Utilizatorul modifică propria listă | Modificarea este salvată și confirmată. |
| 12 | Utilizatorul încearcă să modifice altă listă | Accesul este refuzat. |
| 13 | Salvarea listei eșuează | Succesul nu este confirmat. |
| 14 | Utilizatorul recitește lista după modificare | Este afișată starea actualizată sau indisponibilitatea. |

Aceste scenarii reprezintă verificări conceptuale ale proiectului, nu rezultate ale unor teste executate.

### 5.3. Relația cu obiectivele de calitate

| Calitate | Decizie arhitecturală | Verificare ulterioară |
|---|---|---|
| Latență | Citirea datelor locale acceptate, fără solicitări externe directe. | Măsurarea P95 și P99. |
| Consistență | Validarea cotațiilor și confirmarea modificărilor persistente. | Testarea actualității și a citirilor după scriere. |
| Throughput | Separarea sincronizării de cererile utilizatorilor. | Testarea capacității de 103, 1030 și 10296 RPS. |
| Disponibilitate | Păstrarea datelor acceptate și tratarea explicită a eșecurilor. | Măsurarea disponibilității în intervalele definite. |
| Securitate | Verificarea identității și proprietarului înaintea accesului. | Testarea cererilor neautorizate. |

### 5.4. Avantajele arhitecturii propuse

- Separarea responsabilităților.
- Structură relativ simplă.
- Reutilizarea datelor financiare acceptate.
- Reducerea dependenței directe a citirilor de furnizor.
- Protejarea datelor personale.
- Gestionarea explicită a situațiilor de eroare.
- Posibilitatea analizării independente a citirilor și sincronizărilor.

### 5.5. Limitările arhitecturii propuse

- Sistemul depinde de disponibilitatea depozitelor de date.
- Furnizorul poate transmite informații cu întârziere.
- Sincronizarea periodică nu garantează date în timp real.
- Un singur colector poate deveni un punct de limitare.
- Datele indisponibile nu sunt actualizate imediat la cererea utilizatorului.
- Capacitatea de 10296 RPS nu a fost demonstrată prin teste.
- Obiectivele de disponibilitate nu sunt garantate doar prin descompunerea conceptuală.

Aceste limitări trebuie analizate în etapele ulterioare de proiectare.

---

## 6. Concluzie

În cadrul lucrării de laborator nr. 3 a fost elaborată arhitectura conceptuală a produsului Personal Investment Dashboard.

Utilizând modelul C4, au fost identificate limitele sistemului, containerele principale și componentele Dashboard Application.

Arhitectura propusă conține două aplicații și două depozite de date, fiecare având o responsabilitate clară.

Au fost elaborate trei diagrame structurale și trei diagrame de secvență.

Diagramele de secvență descriu sincronizarea informațiilor financiare, consultarea prețurilor și modificarea listei private Watchlist.

Au fost analizate atât fluxurile normale, cât și situațiile alternative, precum datele invalide, întârzierile furnizorului, accesul neautorizat și erorile de stocare.

Separarea sincronizării de cererile utilizatorilor reprezintă principala decizie arhitecturală a acestei lucrări.

Rezultatele obținute constituie baza etapelor ulterioare de implementare, testare și îmbunătățire a produsului.

---

## 7. Lista de verificare

- [x] A fost elaborată diagrama System Context.
- [x] A fost elaborată diagrama Container.
- [x] A fost elaborată diagrama Component.
- [x] A fost elaborată diagrama de sincronizare a datelor.
- [x] A fost elaborată diagrama de citire a prețului.
- [x] A fost elaborată diagrama de modificare a listei Watchlist.
- [x] Toate cele șase diagrame sunt păstrate în blocuri Mermaid.
- [ ] Toate diagramele au fost previzualizate și validate pe GitHub.
- [x] Diagrama Component deschide numai Dashboard Application.
- [x] Au fost reprezentate rezultatele normale și alternative.
- [x] Au fost reprezentate erorile furnizorului.
- [x] Au fost reprezentate erorile de stocare.
- [x] Au fost reprezentate verificările de identitate și autorizare.
- [x] Au fost păstrate obiectivele de capacitate din laboratorul nr. 2.
- [x] A fost identificat punctul de confirmare a modificărilor.
- [x] Au fost precizate ipotezele și limitările arhitecturii.

---

## 8. Bibliografie

1. [Lecture 4 – Architecture Decomposition and Data Flows](https://github.com/iuliik027/system-design-labs/blob/main/lectures/lecture-04-architecture-decomposition-and-data-flows.md)

2. [C4 Model – System Context Diagram](https://c4model.com/diagrams/system-context)

3. [C4 Model – Container Diagram](https://c4model.com/diagrams/container)

4. [C4 Model – Component Diagram](https://c4model.com/diagrams/component)

5. [Mermaid – Flowcharts](https://mermaid.js.org/syntax/flowchart.html)

6. [Mermaid – Sequence Diagrams](https://mermaid.js.org/syntax/sequenceDiagram.html)

7. [Laboratorul nr. 1 – Definirea produsului initial](../lab-1/)

8. [Laboratorul nr. 2 – Cuantificarea cererilor de citire](../lab-2/)
