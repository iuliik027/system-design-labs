
# Lucrare de laborator nr. 1

## Definirea produsului inițial

**Produs:** Personal Investment Dashboard – panou personal de monitorizare a investițiilor.

### Scopul lucrării

Definirea unui produs destinat monitorizării investițiilor personale, fără proiectarea arhitecturii interne și fără selectarea tehnologiilor de implementare.

Solicitarea inițială a clientului:

> Ajută-mă să îmi urmăresc investițiile.

Etapele de definire a produsului:

- Cercetarea produselor existente.
- Identificarea părților interesate și a actorilor.
- Formularea promisiunii produsului.
- Stabilirea obiectivelor și non-obiectivelor.
- Definirea cerințelor funcționale.
- Stabilirea limitelor sistemului.
- Elaborarea diagramei C4 System Context.

---

## 1. Cercetarea produselor

### Întrebarea de cercetare

Cum ajută produsele existente utilizatorul să urmărească informațiile de piață și care dintre funcționalitățile acestora trebuie incluse în prima versiune a produsului Personal Investment Dashboard?

### Analiza produselor existente

| Produs | Utilizator probabil și scop | Model reutilizabil |
|---|---|---|
| Yahoo Finance | Investitor individual care dorește să urmărească investițiile și informațiile financiare. | Separarea listei de urmărire de portofoliul personal și introducerea manuală a deținerilor. [2] |
| TradingView | Investitor sau trader care dorește să analizeze evoluția instrumentelor financiare. | Căutarea instrumentelor, afișarea prețurilor și variațiilor procentuale, gestionarea listei de urmărire. [3] |

### Yahoo Finance

Yahoo Finance este un produs destinat consultării informațiilor financiare și monitorizării instrumentelor de investiții.

Funcționalitățile relevante sunt:

- Consultarea cotațiilor instrumentelor financiare.
- Crearea listelor de urmărire.
- Monitorizarea portofoliului personal.
- Urmărirea evoluției prețurilor.
- Introducerea informațiilor despre investiții.

Pentru produsul nostru este utilă separarea instrumentelor urmărite de investițiile deținute efectiv.

### TradingView

TradingView este un produs destinat monitorizării și analizei piețelor financiare.

Funcționalitățile relevante sunt:

- Căutarea instrumentelor financiare.
- Monitorizarea prețurilor.
- Afișarea variațiilor absolute și procentuale.
- Organizarea instrumentelor în liste de urmărire.
- Analiza evoluției pieței.

Pentru prima versiune a produsului vor fi preluate funcționalitățile de monitorizare și identificare a instrumentelor financiare, fără analiza tehnică avansată.

### Concluzia cercetării

În urma analizei documentației publice a celor două produse, s-a stabilit că prima versiune a Personal Investment Dashboard trebuie să permită monitorizarea instrumentelor financiare, gestionarea investițiilor personale și calcularea valorii estimate a portofoliului.

Tranzacționarea, recomandările financiare și analiza tehnică avansată nu vor fi incluse în prima versiune.

---

## 2. Părți interesate și actori

O parte interesată reprezintă o persoană sau o organizație care este afectată de produs sau poate influența deciziile privind dezvoltarea acestuia.

Un actor reprezintă o persoană sau un sistem extern care interacționează direct cu produsul.

Clasificarea este realizată conform metodei de evaluare a motivației și influenței, prezentată în ghidul UK Government Analysis Function. [4]

### Identificarea părților interesate

| Parte interesată | Motivație | Influență | Motiv |
|---|---|---|---|
| Investitor individual | Ridicată | Scăzută | Utilizează produsul pentru monitorizarea investițiilor, dar nu stabilește singur direcția produsului. |
| Responsabil de produs | Ridicată | Ridicată | Stabilește obiectivele, prioritățile și limitele produsului. |
| Furnizor de date de piață | Scăzută | Ridicată | Disponibilitatea și corectitudinea datelor influențează funcționarea produsului. |
| Public neutilizator | Scăzută | Scăzută | Nu interacționează direct cu produsul și nu influențează deciziile acestuia. |

### Matricea motivației și influenței

| Motivație | Influență scăzută | Influență ridicată |
|---|---|---|
| Ridicată | Investitor individual | Responsabil de produs |
| Scăzută | Public neutilizator | Furnizor de date de piață |

### Clasificarea actorilor

| Candidat | Clasificare |
|---|---|
| Investitor individual | Actor uman direct |
| Sistemul furnizorului de date de piață | Sistem extern |
| Responsabil de produs | Altă parte interesată |
| Organizația furnizoare de date | Altă parte interesată |
| Public neutilizator | Altă parte interesată |

În diagrama C4 System Context vor fi reprezentate numai entitățile care interacționează direct cu produsul:

- Investitorul individual.
- Sistemul furnizorului de date de piață.

---

## 3. Promisiunea și scopul produsului

### 3.1. Promisiunea produsului

Personal Investment Dashboard ajută investitorul individual să urmărească investițiile personale și informațiile de piață într-un singur loc, astfel încât să înțeleagă valoarea și evoluția portofoliului său.

### 3.2. Obiectivele produsului

1. **G1 – Identificarea instrumentelor financiare.**  
   Utilizatorul poate identifica acțiunile și ETF-urile acceptate după simbol și bursă.

2. **G2 – Monitorizarea instrumentelor financiare.**  
   Utilizatorul poate urmări instrumentele financiare de interes separat de investițiile deținute.

3. **G3 – Gestionarea investițiilor personale.**  
   Utilizatorul poate înregistra, modifica și elimina informațiile despre investițiile sale.

4. **G4 – Consultarea informațiilor de piață.**  
   Utilizatorul poate consulta ultimul preț disponibil, variația zilnică și momentul actualizării informațiilor.

5. **G5 – Evaluarea portofoliului.**  
   Utilizatorul poate determina valoarea estimată a portofoliului și câștigul sau pierderea nerealizată.

### 3.3. Non-obiectivele produsului

1. **N1 – Tranzacționarea instrumentelor financiare.**  
   Produsul nu permite executarea ordinelor de cumpărare sau vânzare și nici conectarea conturilor de brokeraj.

2. **N2 – Consultanța financiară.**  
   Produsul nu oferă recomandări personalizate, predicții financiare sau analiză tehnică avansată.

3. **N3 – Servicii financiare suplimentare.**  
   Produsul nu efectuează conversii valutare, calcule fiscale sau contabilizarea dividendelor și comisioanelor.

### 3.4. Limitările primei versiuni

Prima versiune a produsului acceptă numai acțiuni și ETF-uri cotate în dolari americani (USD).

Investițiile sunt introduse manual de către utilizator.

Informațiile financiare pot fi întârziate, iar produsul nu garantează disponibilitatea datelor în timp real.

Portofoliul personal poate fi consultat și modificat numai de proprietarul acestuia.

Costul introdus reprezintă costul mediu de achiziție pe unitate, fără comisioane.

### 3.5. Limitele sistemului

#### Responsabilități interne

- Gestionarea listei de urmărire.
- Gestionarea investițiilor personale.
- Validarea informațiilor introduse.
- Prezentarea informațiilor de piață.
- Calcularea valorii estimate a portofoliului.
- Informarea utilizatorului despre datele indisponibile sau întârziate.

#### Responsabilități externe

- Furnizarea prețurilor instrumentelor financiare.
- Furnizarea informațiilor de identificare a instrumentelor.
- Actualizarea informațiilor de piață la sursă.
- Furnizarea momentului cotațiilor.

Produsul nu execută tranzacții și nu verifică existența investițiilor în conturile de brokeraj.

---

## 4. Cerințe funcționale

Cerințele funcționale sunt formulate sub forma poveștilor de utilizator (User Stories), conform recomandărilor Agile Alliance. [5]

Este utilizată metoda Three Cs: [6]

- **Card** – formularea succintă a cerinței.
- **Conversation** – clarificarea situațiilor importante.
- **Confirmation** – confirmarea cerinței prin criterii observabile.

### DASH-1 – Identificarea instrumentelor financiare

**Actor:** Investitor individual.

**Obiectiv asociat:** G1.

**Scopul actorului:** Identificarea corectă a unui instrument financiar.

**Povestea utilizatorului:**

Ca investitor, vreau să caut un instrument financiar după simbol, astfel încât să identific activul pe care doresc să îl urmăresc.

**Criterii de finalizare (Definitions of Done):**

- [ ] O căutare validă returnează denumirea, simbolul, bursa și moneda instrumentului.
- [ ] Instrumentele cu simboluri identice, dar tranzacționate pe burse diferite, sunt diferențiate.
- [ ] Dacă instrumentul nu există, nu este acceptat sau informația lipsește, utilizatorul primește un mesaj corespunzător.

---

### DASH-2 – Gestionarea listei de urmărire

**Actor:** Investitor individual.

**Obiectiv asociat:** G2.

**Scopul actorului:** Organizarea instrumentelor financiare de interes.

**Povestea utilizatorului:**

Ca investitor, vreau să adaug și să elimin instrumente financiare din lista de urmărire, astfel încât să monitorizez activele care mă interesează.

**Criterii de finalizare (Definitions of Done):**

- [ ] Utilizatorul poate adăuga și elimina un instrument financiar acceptat.
- [ ] Adăugarea repetată a aceluiași instrument nu creează duplicate.
- [ ] Dacă lista este goală, utilizatorul este informat, iar adăugarea unui instrument în listă nu creează automat o deținere.

---

### DASH-3 – Gestionarea investițiilor personale

**Actor:** Investitor individual.

**Obiectiv asociat:** G3.

**Scopul actorului:** Menținerea unei evidențe corecte a investițiilor personale.

**Povestea utilizatorului:**

Ca investitor, vreau să înregistrez, să modific și să elimin investițiile personale, astfel încât portofoliul să reflecte deținerile mele.

**Criterii de finalizare (Definitions of Done):**

- [ ] Utilizatorul poate înregistra un instrument acceptat, cantitatea pozitivă și costul mediu nenegativ în USD.
- [ ] Cantitățile invalide și costurile negative sunt respinse, iar utilizatorul primește o explicație.
- [ ] Modificarea și eliminarea investițiilor actualizează evidența portofoliului, fără executarea unor tranzacții reale.
- [ ] Persoanele neautorizate nu pot consulta sau modifica portofoliul proprietarului.

---

### DASH-4 – Consultarea informațiilor de piață

**Actor:** Investitor individual.

**Obiectiv asociat:** G4.

**Scopul actorului:** Înțelegerea evoluției instrumentelor financiare și a actualității informațiilor.

**Povestea utilizatorului:**

Ca investitor, vreau să consult prețurile și variațiile instrumentelor financiare, astfel încât să înțeleg evoluția pieței.

**Criterii de finalizare (Definitions of Done):**

- [ ] Pentru informațiile disponibile sunt prezentate prețul, moneda, momentul cotației și variația față de închiderea precedentă, dacă aceasta există.
- [ ] Dacă prețul sau valoarea închiderii precedente lipsește, informația respectivă este marcată ca indisponibilă, nu ca zero.
- [ ] Informațiile marcate ca întârziate de furnizor sau mai vechi de 24 de ore sunt etichetate corespunzător, împreună cu momentul cotației.

---

### DASH-5 – Evaluarea portofoliului

**Actor:** Investitor individual.

**Obiectiv asociat:** G5.

**Scopul actorului:** Determinarea valorii investițiilor personale și a rezultatului financiar nerealizat.

**Povestea utilizatorului:**

Ca investitor, vreau să consult valoarea estimată a portofoliului și câștigul sau pierderea nerealizată, astfel încât să pot evalua evoluția investițiilor mele.

**Criterii de finalizare (Definitions of Done):**

- [ ] Valoarea fiecărei investiții și rezultatul financiar nerealizat sunt calculate conform formulelor stabilite.
- [ ] Valoarea totală este calculată prin însumarea deținerilor cu preț disponibil, iar portofoliul gol este indicat separat.
- [ ] Dacă lipsește prețul unui instrument, valoarea totală integrală este indisponibilă, iar subtotalul cunoscut este marcat ca parțial.
- [ ] Dacă informațiile financiare sunt întârziate, estimările individuale și valoarea totală sunt marcate corespunzător.

### Formulele de calcul

**Valoarea unei investiții:**

    V = Q × P

Unde:

- V – valoarea investiției;
- Q – cantitatea de instrumente deținute;
- P – ultimul preț disponibil.

**Câștigul sau pierderea nerealizată:**

    R = Q × (P - C)

Unde:

- R – rezultatul financiar nerealizat;
- Q – cantitatea de instrumente;
- P – prețul actual disponibil;
- C – costul mediu de achiziție.

**Valoarea totală a portofoliului:**

    VT = V1 + V2 + ... + Vn

### Exemplu de calcul

Un investitor deține două acțiuni, achiziționate la un cost mediu de 100 USD pe acțiune.

Ultimul preț disponibil este de 120 USD.

    V = 2 × 120 = 240 USD

    R = 2 × (120 - 100) = 40 USD

Valoarea estimată a investiției este de 240 USD, iar câștigul nerealizat este de 40 USD.

Exemplul prezentat este fictiv.

---

## 5. Diagrama C4 System Context

Diagrama C4 System Context reprezintă produsul la nivel general, evidențiind actorii umani și sistemele externe care interacționează direct cu acesta. [7]

### 5.1. Reprezentarea sistemului

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#ffffff", "primaryTextColor": "#000000", "primaryBorderColor": "#000000", "lineColor": "#000000", "secondaryColor": "#ffffff", "tertiaryColor": "#ffffff", "edgeLabelBackground": "#ffffff", "fontFamily": "Arial"}}}%%
flowchart TB

    U["Investitor individual<br/>[Persoană]<br/>Monitorizează investițiile personale"]

    D["Personal Investment Dashboard<br/>[Sistem software]<br/>Gestionează și evaluează investițiile"]

    M["Furnizor de date de piață<br/>[Sistem extern]<br/>Furnizează informații financiare"]

    U -->|"Urmărește instrumentele și gestionează investițiile"| D

    D -->|"Prezintă cotațiile și valoarea portofoliului"| U

    D -->|"Solicită informații despre instrumente"| M

    M -->|"Furnizează prețuri și informații de piață"| D

    classDef monochrome fill:#ffffff,stroke:#000000,color:#000000,stroke-width:2px;

    class U,D,M monochrome;

    linkStyle default stroke:#000000,stroke-width:1.5px,color:#000000;
```

**Figura 1.** Diagrama C4 System Context a produsului Personal Investment Dashboard.

### 5.2. Descrierea elementelor

#### Investitor individual

Reprezintă actorul uman principal al produsului.

Acesta poate:

- Căuta instrumente financiare.
- Gestiona lista de urmărire.
- Înregistra investițiile personale.
- Consulta informațiile de piață.
- Evalua valoarea portofoliului.

#### Personal Investment Dashboard

Reprezintă sistemul central analizat în cadrul lucrării.

Responsabilitățile sale sunt gestionarea informațiilor despre investițiile personale, prezentarea informațiilor financiare și calcularea valorii estimate a portofoliului.

#### Furnizor de date de piață

Reprezintă sistemul extern care furnizează informațiile necesare monitorizării instrumentelor financiare.

Acesta oferă:

- Denumirea instrumentelor financiare.
- Simbolurile instrumentelor.
- Bursa și moneda de tranzacționare.
- Prețurile disponibile.
- Momentul cotațiilor.
- Valoarea închiderii precedente, dacă este disponibilă.

### 5.3. Relațiile dintre actori și sistem

| Sursă | Destinație | Scopul relației |
|---|---|---|
| Investitor individual | Personal Investment Dashboard | Gestionarea investițiilor și monitorizarea instrumentelor financiare. |
| Personal Investment Dashboard | Investitor individual | Prezentarea informațiilor financiare și a valorii estimate a portofoliului. |
| Personal Investment Dashboard | Furnizor de date de piață | Solicitarea informațiilor despre instrumentele financiare. |
| Furnizor de date de piață | Personal Investment Dashboard | Furnizarea informațiilor de piață disponibile. |

### 5.4. Dependențele externe

| Sistem extern | Responsabilitatea Dashboard-ului | Rezultatul furnizat |
|---|---|---|
| Furnizor de date de piață | Identificarea instrumentelor financiare. | Denumire, simbol, bursă și monedă. |
| Furnizor de date de piață | Monitorizarea informațiilor financiare. | Prețul, momentul cotației și închiderea precedentă. |
| Furnizor de date de piață | Evaluarea portofoliului. | Ultimul preț disponibil al instrumentelor financiare. |

### 5.5. Tratarea situațiilor alternative

| Situație | Comportamentul produsului |
|---|---|
| Informații indisponibile | Utilizatorul este informat că datele nu sunt disponibile. |
| Informații întârziate | Produsul indică întârzierea și momentul ultimei cotații. |
| Instrument financiar neacceptat | Utilizatorul primește un mesaj care explică faptul că instrumentul nu este acceptat. |
| Lipsa prețului unei investiții | Valoarea totală integrală este indisponibilă, iar subtotalul cunoscut este marcat ca parțial. |
| Acces neautorizat | Accesul la investițiile personale este refuzat. |

Furnizorul extern este responsabil pentru informațiile furnizate la sursă.

Personal Investment Dashboard este responsabil pentru interpretarea, prezentarea și utilizarea corectă a acestor informații, fără a induce utilizatorul în eroare.

---

## 6. Concluzie

În cadrul acestei lucrări de laborator a fost definit produsul Personal Investment Dashboard, pornind de la solicitarea generală a clientului privind monitorizarea investițiilor personale.

Prin analizarea produselor Yahoo Finance și TradingView au fost identificate funcționalitățile relevante pentru prima versiune.

Au fost stabilite părțile interesate, actorii direcți, promisiunea produsului, obiectivele și non-obiectivele acestuia.

Cerințele funcționale au fost formulate sub forma a cinci povești de utilizator, fiecare fiind însoțită de criterii de finalizare observabile.

Diagrama C4 System Context evidențiază limitele produsului și relațiile dintre investitor, sistemul central și furnizorul extern de date financiare.

Rezultatul lucrării reprezintă un contract de produs coerent, care poate constitui baza etapelor ulterioare de proiectare și dezvoltare, fără a impune o arhitectură internă sau anumite tehnologii de implementare.

---

## 7. Lista de verificare

- [x] Au fost cercetate cel puțin două produse existente.
- [x] Au fost indicate surse pentru modelele selectate.
- [x] Cercetarea a confirmat deciziile privind scopul produsului.
- [x] Au fost evaluate motivația și influența părților interesate.
- [x] Au fost diferențiați actorii direcți și sistemele externe.
- [x] Promisiunea produsului este formulată într-o singură propoziție.
- [x] Au fost definite cinci obiective.
- [x] Au fost definite trei non-obiective.
- [x] Au fost formulate cinci povești de utilizator.
- [x] Fiecare poveste conține între două și patru criterii de finalizare.
- [x] Cel puțin două povești includ situații alternative.
- [x] Au fost analizate informațiile lipsă, întârziate și neacceptate.
- [x] A fost elaborată diagrama C4 System Context.
- [x] Nu au fost selectate tehnologii de implementare.

---

## 8. Bibliografie

1. [Lecture 2 – Product Scope and System Boundaries](https://github.com/metreniuk/system-design-labs/blob/main/lectures/lecture-02-product-scope-and-system-boundaries.md)

2. [Yahoo Finance – Understanding the difference between Portfolios and Watchlists](https://help.yahoo.com/kb/SLN37390.html)

3. [TradingView – Mastering the TradingView Watchlists](https://www.tradingview.com/support/solutions/43000745825-mastering-the-tradingview-watchlists/)

4. [UK Government Analysis Function – Stakeholder Mapping](https://analysisfunction.civilservice.gov.uk/policy-store/stakeholder-mapping/)

5. [Agile Alliance – User Stories](https://agilealliance.org/glossary/user-stories/)

6. [Agile Alliance – Three Cs](https://agilealliance.org/glossary/three-cs/)

7. [C4 Model – System Context Diagram](https://c4model.com/diagrams/system-context)
